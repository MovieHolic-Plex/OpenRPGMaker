#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel Art Generator — G06 (farm-valley Fences, Vehicles & Hay).

Target batch: `tiledata/farm-valley/ogv2-w12` (ONLY 6 sprites)
Palette lock: `harness/object-gen-v2/palettes/farm-valley.json`
  - palette_violations == 0
  - alpha_violations == 0 (strictly binary alpha 0 or 255)
  - pure_black_pixels == 0 (no #000000; material-colored dark contours)

Gold Standard Anchors:
  - `harness/object-gen-v2/SKILL.md`
  - `harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png` (5x2 3/4 vehicle)
  - `harness/object-gen-v2/references/mc-c-campus-bench.png` (wood plank & metal detail)

Generated Sprites (1x native pixel art):
  1. `fm-fence-wood-h.png`       (4x2 = 64x32px) — Seamless horizontal 2-rail split-cedar fence
  2. `fm-fence-wood-gate.png`    (4x2 = 64x32px) — Ranch gateway w/ arch, horseshoe, lantern & open wings
  3. `fm-fence-wood-v.png`       (1x4 = 16x64px) — Seamless vertical ranch post-and-rail run
  4. `fm-veh-farm-tractor.png`   (4x2 = 64x32px) — Emerald & yellow 3/4 tractor (`--urban-class car-side`)
  5. `fm-veh-harvest-pickup.png` (5x2 = 80x32px) — Warm-red 3/4 harvest pickup (`--urban-class truck-side`)
  6. `fm-prop-hay-bale-stack.png`(3x2 = 48x32px) — Pyramid of 3 spiral round bales, rect bales & pitchfork
"""

from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

from PIL import Image

Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)

REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g06"


# =============================================================================
# Locked Palette Loader & Ramp Accessors
# =============================================================================


class FablePalette:
    """Strictly locked color lookup against `palettes/farm-valley.json`."""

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

    def c(self, ramp: str, idx: int) -> Color:
        """Return RGBA color `(r, g, b, 255)` from named ramp and step index."""
        arr = self.ramps[ramp]
        if idx < 0 or idx >= len(arr):
            raise IndexError(f"Ramp {ramp!r} index {idx} out of range 0..{len(arr) - 1}")
        return arr[idx]

    def ramp(self, name: str) -> list[Color]:
        """Return full list of RGBA steps for a named material ramp."""
        return list(self.ramps[name])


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
        """Fill inclusive rectangle `[x0..x1] x [y0..y1]`."""
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, color)

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Stroke 1px inclusive border of `[x0..x1] x [y0..y1]`."""
        self.hline(x0, x1, y0, color)
        self.hline(x0, x1, y1, color)
        self.vline(x0, y0, y1, color)
        self.vline(x1, y0, y1, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: Color) -> None:
        """Integer Bresenham line with zero anti-aliasing."""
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

    def plot_points(self, pts: Iterable[tuple[int, int]], color: Color) -> None:
        for x, y in pts:
            self.put(x, y, color)

    def paint_pattern(
        self,
        ox: int,
        oy: int,
        rows: Sequence[str],
        legend: dict[str, Color | None],
    ) -> None:
        """Stamp an ASCII pixel art micro-map onto `(ox, oy)`."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                col = legend.get(ch)
                if col is not None:
                    self.put(ox + dx, oy + dy, col)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: list[Color] = [px for row in self.px for px in row]
        im.putdata(flat)
        return im

    def save(self, path: Path, also_x4: bool = False) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = self.to_image()
        im.save(path, format="PNG")
        if also_x4:
            x4 = im.resize((self.w * 4, self.h * 4), resample=Image.Resampling.NEAREST)
            x4.save(path.with_name(f"{path.stem}-x4.png"), format="PNG")


# =============================================================================
# Shared Ranch Woodwork, Foliage Tuft & Vehicle Component Helpers
# =============================================================================


def draw_two_tone_shadow_span(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y_core_top: int,
    y_core_bot: int,
    *,
    fringe_top: bool = True,
    fringe_bot: bool = True,
    right_cast: int = 1,
) -> None:
    """Paint Porter-style 2-tone ground contact shadow (`asphalt[0]` core + `asphalt[1]` rim)."""
    p = cv.pal
    core = p.c("asphalt", 0)
    rim = p.c("asphalt", 1)

    if fringe_top:
        cv.hline_under(x0 + 1, x1 - 1 + right_cast, y_core_top - 1, rim)
    for y in range(y_core_top, y_core_bot + 1):
        inset = 1 if y == y_core_bot and y_core_bot > y_core_top else 0
        cv.hline_under(x0 + inset, x1 - inset, y, core)
        for rx in range(1, right_cast + 1):
            cv.put_under(x1 - inset + rx, y, rim)
        cv.put_under(x0 + inset - 1, y, rim)
    if fringe_bot:
        cv.hline_under(x0 + 2, x1 - 1 + right_cast, y_core_bot + 1, rim)


def draw_grass_tuft(cv: PixelCanvas, cx: int, by: int, variant: int = 0) -> None:
    """Sculpt a tiny multi-blade pasture grass tuft hugging a fencepost base."""
    p = cv.pal
    f1 = p.c("foliage", 1)
    f2 = p.c("foliage", 2)
    f3 = p.c("foliage", 3)
    f4 = p.c("foliage", 4)
    f5 = p.c("foliage", 5)
    l4 = p.c("lawn", 4)

    if variant % 3 == 0:
        cv.put(cx - 1, by, f1)
        cv.put(cx, by, f2)
        cv.put(cx + 1, by, f1)
        cv.put(cx - 2, by - 1, f3)
        cv.put(cx - 1, by - 1, f4)
        cv.put(cx, by - 1, l4)
        cv.put(cx + 1, by - 1, f3)
        cv.put(cx - 1, by - 2, f5)
        cv.put(cx + 1, by - 2, f4)
    elif variant % 3 == 1:
        cv.put(cx - 1, by, f2)
        cv.put(cx, by, f1)
        cv.put(cx + 1, by, f2)
        cv.put(cx - 1, by - 1, f4)
        cv.put(cx, by - 1, f3)
        cv.put(cx + 1, by - 1, f5)
        cv.put(cx + 2, by - 1, f3)
        cv.put(cx, by - 2, f5)
    else:
        cv.put(cx, by, f1)
        cv.put(cx + 1, by, f2)
        cv.put(cx - 1, by - 1, f3)
        cv.put(cx, by - 1, f5)
        cv.put(cx + 1, by - 1, l4)
        cv.put(cx - 1, by - 2, f4)


def draw_split_cedar_rail_segment(
    cv: PixelCanvas,
    x0: int,
    x1: int,
    y_top: int,
    *,
    seed_shift: int = 0,
    lower_rail: bool = False,
) -> None:
    """Draw a 5px-tall (`y_top .. y_top+4`) 3/4 split-cedar horizontal fence rail.

    Row anatomy:
      - `y_top + 0`: `wood[0]` dark upper contour
      - `y_top + 1`: sunlit 3/4 top plank thickness plane (`cedar[6]` / `cedar[5]`)
      - `y_top + 2`: upper split-cedar front face (`cedar[4]` / `cedar[5]` + grain)
      - `y_top + 3`: shaded lower split face (`cedar[2]` / `wood[4]` / `wood[3]`)
      - `y_top + 4`: `wood[0]` dark underside contour
     Periodic modulo-16 grain guarantees exact horizontal wrap across `x=63 -> x=0`.
    """
    p = cv.pal
    w0 = p.c("wood", 0)
    w2 = p.c("wood", 2)
    w3 = p.c("wood", 3)
    w4 = p.c("wood", 4)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    c6 = p.c("cedar", 6)

    for x in range(x0, x1 + 1):
        xm = (x + seed_shift) % 16
        # Row 0: crisp wood[0] top contour
        cv.put(x, y_top, w0)

        # Row 1: sunlit 3/4 top plane of split rail
        if lower_rail:
            top_col = c6 if xm in (2, 3, 12, 13) else (c4 if xm in (7, 15) else c5)
        else:
            top_col = c6 if xm in (1, 2, 3, 11, 12, 13) else (c4 if xm == 8 else c5)
        cv.put(x, y_top + 1, top_col)

        # Row 2: upper front face with hand-split longitudinal wood grain
        if xm in (3, 4):
            mid_col = c5 if not lower_rail else c4
        elif xm in (8, 9):
            mid_col = c3  # natural split wood check / knot streak
        elif xm == 14:
            mid_col = c5
        else:
            mid_col = c4 if not lower_rail else c3
        cv.put(x, y_top + 2, mid_col)

        # Row 3: lower bevel / split belly shadow
        if xm in (5, 6):
            bot_col = w3 if lower_rail else w4
        elif xm == 9:
            bot_col = w2  # deep split grain shadow
        else:
            bot_col = w3 if lower_rail else c2
        cv.put(x, y_top + 3, bot_col)

        # Row 4: crisp wood[0] underside contour
        cv.put(x, y_top + 4, w0)


def draw_ranch_post_3q(
    cv: PixelCanvas,
    px0: int,
    width: int,
    y_cap: int,
    y_bot: int,
    *,
    nail_rows: Sequence[int] = (16, 23),
    post_idx: int = 0,
) -> None:
    """Draw a sturdy vertical ranch timber post (`width` = 6 or 8px) with 3/4 square beveled cap.

    Top cap anatomy (`y_cap .. y_cap+4`):
      - `y_cap + 0`: chamfered `wood[0]` back edge (`px0+1 .. px1-1`)
      - `y_cap + 1`: bright 3/4 square top plane (`cedar[6]` / `cedar[5]`)
      - `y_cap + 2`: 3/4 square top plane mid-depth (`cedar[5]` / `cedar[4]`)
      - `y_cap + 3`: sunlit front bevel lip (`cedar[6]` left-center, `cedar[4]` right)
      - `y_cap + 4`: crisp horizontal under-cap shadow groove (`wood[1]` / `wood[2]`)
    Vertical timber shaft (`y_cap+5 .. y_bot`):
      - Lit from top-left (`cedar[5]` -> `cedar[4]` -> `cedar[3]` -> `wood[3]` -> `wood[2]`)
      - Material-colored `wood[0]` left/right/bottom contours
      - Forged iron nail heads (`steel[5]` glint + `kuro[1]` head) at rail intersections
    """
    p = cv.pal
    px1 = px0 + width - 1
    w0 = p.c("wood", 0)
    w1 = p.c("wood", 1)
    w2 = p.c("wood", 2)
    w3 = p.c("wood", 3)
    w4 = p.c("wood", 4)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    c6 = p.c("cedar", 6)
    st5 = p.c("steel", 5)
    st3 = p.c("steel", 3)
    ku1 = p.c("kuro", 1)

    # 1. Beveled 3/4 square post cap
    cv.hline(px0 + 1, px1 - 1, y_cap, w0)

    cv.put(px0, y_cap + 1, w0)
    cv.put(px1, y_cap + 1, w0)
    for x in range(px0 + 1, px1):
        cv.put(x, y_cap + 1, c6 if x < px1 - 1 else c5)

    cv.put(px0, y_cap + 2, w0)
    cv.put(px1, y_cap + 2, w0)
    for x in range(px0 + 1, px1):
        if x == px0 + 1:
            cv.put(x, y_cap + 2, c6)
        elif x < px1 - 1:
            cv.put(x, y_cap + 2, c5)
        else:
            cv.put(x, y_cap + 2, c4)

    cv.put(px0, y_cap + 3, w0)
    cv.put(px1, y_cap + 3, w0)
    for x in range(px0 + 1, px1):
        cv.put(x, y_cap + 3, c6 if x <= px0 + (width // 2) else c4)

    # Under-cap bevel shadow collar
    cv.put(px0, y_cap + 4, w0)
    cv.put(px1, y_cap + 4, w0)
    for x in range(px0 + 1, px1):
        cv.put(x, y_cap + 4, w2 if x <= px0 + 2 else w1)

    # 2. Vertical split-timber shaft
    inner_w = width - 2
    for y in range(y_cap + 5, y_bot):
        cv.put(px0, y, w0)
        cv.put(px1, y, w0)
        for dx in range(inner_w):
            x = px0 + 1 + dx
            frac = dx / max(1, inner_w - 1)
            if frac < 0.26:
                col = c5 if (y + post_idx) % 5 != 0 else c4
            elif frac < 0.55:
                col = c4 if (y + dx + post_idx) % 6 != 0 else c3
            elif frac < 0.80:
                col = c3 if (y + post_idx) % 4 != 0 else w4
            else:
                col = w2 if y < y_bot - 3 else w1

            # Subtle wood knot every ~9px
            if dx == inner_w // 2 and (y + post_idx * 3) % 9 == 0:
                col = w3
            # Darken bottom 2px slightly for ground moisture / ambient occlusion
            if y >= y_bot - 2 and col in (c5, c4):
                col = c3
            cv.put(x, y, col)

    # Bottom contour
    cv.hline(px0, px1, y_bot, w0)

    # 3. Forged iron nail heads where split rails fasten to post
    for ny in nail_rows:
        if y_cap + 5 <= ny <= y_bot - 2:
            if width >= 8:
                cv.put(px0 + 2, ny, st5)
                cv.put(px0 + 3, ny, ku1)
                cv.put(px1 - 3, ny, st3)
                cv.put(px1 - 2, ny, ku1)
            else:
                cv.put(px0 + 2, ny, st5)
                cv.put(px0 + 3, ny, ku1)
                cv.put(px0 + 2, ny + 1, w2)


# =============================================================================
# Sprite 1: `fm-fence-wood-h.png` (4x2 = 64x32px)
# Seamless horizontal 2-rail split-cedar ranch fence
# =============================================================================


def build_fm_fence_wood_h(pal: FablePalette) -> PixelCanvas:
    """Build `fm-fence-wood-h.png` (64x32px).

    Craftsmanship highlights:
      - Edge-to-edge horizontal seamless tiling (`x=0..63`): both split-cedar rails
        (`y=14..18` and `y=21..25`) span `x=0..63` uninterrupted so `x=63 -> x=0`
        joins pasture runs with zero gaps and continuous 16px-periodic wood grain.
      - 4 sturdy 6px square cedar posts (`x=5..10, 21..26, 37..42, 53..58`) spaced
        at exact 16px cadence (`5px` rail left of post 0 + `5px` rail right of post 3
        = `10px` rail span across the tile seam, identical to the `10px` inner spans!).
      - Crisp 3/4 square beveled post caps (`y=9..13`), forged iron nail heads,
        post-side rail mortise shadows, 2-tone ground contact shadows, and emerald
        grass tufts hugging each post base while keeping open pasture air under rails.
    """
    cv = PixelCanvas(64, 32, pal)
    p = pal

    post_xs = [5, 21, 37, 53]
    post_w = 6

    # 1. Post base 2-tone ground contact shadows (drawn first so posts & tufts sit cleanly on top)
    for px0 in post_xs:
        draw_two_tone_shadow_span(
            cv,
            px0 - 1,
            px0 + post_w,
            y_core_top=29,
            y_core_bot=29,
            fringe_top=True,
            fringe_bot=True,
            right_cast=2,
        )

    # 2. Continuous seamless upper (`y=14..18`) and lower (`y=21..25`) split-cedar rails (`x=0..63`)
    draw_split_cedar_rail_segment(cv, 0, 63, 14, seed_shift=0, lower_rail=False)
    draw_split_cedar_rail_segment(cv, 0, 63, 21, seed_shift=5, lower_rail=True)

    # 3. Cast mortise / contact shadow where rails tuck into both sides of each post
    w1 = p.c("wood", 1)
    w2 = p.c("wood", 2)
    c3 = p.c("cedar", 3)
    for px0 in post_xs:
        lx = px0 - 1
        rx = px0 + post_w
        # Left side of post: slight ambient darkening on rail end
        for ry in (15, 16, 17, 22, 23, 24):
            if cv.in_bounds(lx, ry):
                cv.put(lx, ry, c3 if ry in (15, 22) else w2)
        # Right side of post: stronger top-left light cast shadow from post onto rail
        for ry in (15, 16, 17, 22, 23, 24):
            if cv.in_bounds(rx, ry):
                cv.put(rx, ry, w2 if ry in (15, 22) else w1)
            if cv.in_bounds(rx + 1, ry) and ry in (16, 17, 23, 24):
                cv.put(rx + 1, ry, w2)

    # 4. 4 beveled 3/4 square ranch posts (`y=9..29`) with forged iron nails
    for idx, px0 in enumerate(post_xs):
        draw_ranch_post_3q(
            cv,
            px0,
            post_w,
            y_cap=9,
            y_bot=29,
            nail_rows=(16, 23),
            post_idx=idx,
        )

    # 5. Organic emerald grass tufts sprouting at each post base
    tuft_Specs = [
        (5, 29, 0),
        (11, 29, 2),
        (21, 29, 1),
        (27, 29, 0),
        (37, 29, 2),
        (43, 29, 1),
        (53, 29, 0),
        (59, 29, 2),
    ]
    for tx, ty, tvar in tuft_Specs:
        draw_grass_tuft(cv, tx, ty, variant=tvar)

    return cv


# =============================================================================
# Sprite 2: `fm-fence-wood-gate.png` (4x2 = 64x32px)
# Matching 4-tile ranch gateway w/ arch beam, iron horseshoe, brass lantern & open wings
# =============================================================================


def _draw_gate_arch_beam(cv: PixelCanvas) -> None:
    """Sculpt the overhead cambered 3/4 timber arch beam (`x=6..57, y=1..9`)."""
    p = cv.pal
    w0 = p.c("wood", 0)
    w1 = p.c("wood", 1)
    w2 = p.c("wood", 2)
    w3 = p.c("wood", 3)
    w4 = p.c("wood", 4)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    c6 = p.c("cedar", 6)
    st4 = p.c("steel", 4)
    ku1 = p.c("kuro", 1)

    # Cambered arch top profile `y_arch(x)` across `x=6..57`:
    #   Outer beam ends (`x=6..11`, `52..57`): `y_top = 4`, `y_bot = 8`
    #   Shoulder step (`x=12..20`, `43..51`): `y_top = 3`, `y_bot = 7`
    #   Upper arch (`x=21..26`, `37..42`):   `y_top = 2`, `y_bot = 6`
    #   Crown crest (`x=27..36`):             `y_top = 1`, `y_bot = 6`
    for x in range(6, 58):
        dist = min(abs(x - 31), abs(x - 32))
        if dist <= 5:
            yt, yb = 1, 6
        elif dist <= 11:
            yt, yb = 2, 6
        elif dist <= 20:
            yt, yb = 3, 7
        else:
            yt, yb = 4, 8

        # Left & right vertical beam end caps
        if x in (6, 57):
            cv.vline(x, yt, yb, w0)
            continue

        cv.put(x, yt, w0)
        # 3/4 sunlit top plane of overhead timber arch (2px deep!)
        cv.put(x, yt + 1, c6 if (x % 5 != 0 and x < 50) else c5)
        cv.put(x, yt + 2, c5 if x < 48 else c4)
        # Front vertical beam face + grain
        for y in range(yt + 3, yb):
            if y == yt + 3:
                cv.put(x, y, c4 if (x % 6) not in (0, 1) else c3)
            else:
                cv.put(x, y, w3 if x > 32 else c2)
        cv.put(x, yb, w0)

    # Clean 1px step-corner outlines where arch camber rises
    for sx in (11, 12, 20, 21, 26, 27, 36, 37, 42, 43, 51, 52):
        for y in range(1, 9):
            if cv.is_opaque(sx, y):
                if not cv.is_opaque(sx - 1, y) or not cv.is_opaque(sx + 1, y):
                    if y in (1, 2, 3, 4, 6, 7, 8):
                        cv.put(sx, y, w0)

    # Diagonal mortised timber knee-braces under the arch (`x=17..22` & `x=41..46`)
    for step in range(5):
        # Left knee brace: `(17, 12)` up-right to `(21, 8)`
        lx, ly = 17 + step, 11 - step
        cv.put(lx, ly - 1, w0)
        cv.put(lx, ly, c5 if step >= 2 else c4)
        cv.put(lx, ly + 1, w3)
        cv.put(lx, ly + 2, w0)

        # Right knee brace: `(46, 12)` up-left to `(42, 8)`
        rx, ry = 46 - step, 11 - step
        cv.put(rx, ry - 1, w0)
        cv.put(rx, ry, c4 if step >= 2 else c3)
        cv.put(rx, ry + 1, w2)
        cv.put(rx, ry + 2, w0)

    # Forged iron corner gusset plates where tall posts meet the overhead beam (`x=11..15` & `x=48..52`)
    for bx in (12, 14, 49, 51):
        cv.put(bx, 6, st4)
        cv.put(bx, 7, ku1)


def _draw_horseshoe_and_lantern(cv: PixelCanvas) -> None:
    """Mount forged iron horseshoe emblem on arch crown + hanging warm brass lantern below."""
    p = cv.pal
    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    st2 = p.c("steel", 2)
    st4 = p.c("steel", 4)
    st5 = p.c("steel", 5)
    st6 = p.c("steel", 6)
    y2 = p.c("yellow", 2)
    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    o3 = p.c("orange", 3)
    o4 = p.c("orange", 4)
    cr6 = p.c("cream", 6)
    w1 = p.c("wood", 1)

    # Dark carved wooden escutcheon backing plate on arch keystone (`x=28..35, y=1..6`)
    for y in range(2, 6):
        for x in range(28, 36):
            cv.put(x, y, w1)

    # Upward lucky forged-iron horseshoe (`x=29..34, y=1..6`, classic U shape)
    # Tips at top (`y=1..2`), curved iron arms (`y=2..5`), thick bottom toe-clip (`y=5..6`)
    horseshoe_map = [
        "H....h",  # y=1: heel calks jutting proudly at crown
        "SH..hD",  # y=2: upper iron shanks w/ nail glints
        "GS..SD",  # y=3: mid shanks
        "DS..SD",  # y=4: lower curve
        ".GHHh.",  # y=5: forged toe arch
        "..DD..",  # y=6: cast shadow under horseshoe toe
    ]
    cv.paint_pattern(
        29,
        1,
        horseshoe_map,
        {
            "H": st6,
            "S": st5,
            "h": st4,
            "G": y4,   # brass horseshoe nail glint
            "D": ku1,
        },
    )

    # Hanging brass ranch lantern suspended from center arch hook (`x=30..33, y=7..13`)
    # Leaves full 18px vertical headroom (`y=14..31`) in center walkway!
    cv.put(31, 7, ku0)
    cv.put(32, 7, st4)  # iron suspension ring
    # Brass pagoda hood (`y=8..9`)
    cv.hline(30, 33, 8, y3)
    cv.put(31, 8, y5)
    cv.hline(29, 34, 9, ku1)
    cv.put(30, 9, y4)
    cv.put(31, 9, y5)
    cv.put(32, 9, y4)
    cv.put(33, 9, y2)
    # Glowing warm lantern glass globe (`y=10..12`)
    for gy in (10, 11):
        cv.put(29, gy, ku1)
        cv.put(30, gy, o4 if gy == 11 else y5)
        cv.put(31, gy, cr6 if gy == 10 else y5)
        cv.put(32, gy, y5 if gy == 10 else o4)
        cv.put(33, gy, o3)
        cv.put(34, gy, ku1)
    # Brass lantern base pan (`y=12..13`)
    cv.put(30, 12, ku1)
    cv.put(31, 12, y4)
    cv.put(32, 12, y3)
    cv.put(33, 12, ku1)
    cv.put(31, 13, ku1)
    cv.put(32, 13, ku1)


def _draw_swung_open_gate_wing(cv: PixelCanvas, side: str) -> None:
    """Draw a 3/4 foreshortened swung-open cedar gate leaf angled back into the ranch.

    Left wing (`x=17..23, y=13..28`) & right wing (`x=40..46, y=13..28`) leave
    `x=24..39` (a full 16px center tile!) completely open & passable!
    """
    p = cv.pal
    w0 = p.c("wood", 0)
    w2 = p.c("wood", 2)
    w3 = p.c("wood", 3)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    c6 = p.c("cedar", 6)
    st3 = p.c("steel", 3)
    st5 = p.c("steel", 5)
    ku1 = p.c("kuro", 1)

    if side == "left":
        # Swung inward-north from left gatepost (`x=17` hinge -> `x=23` free stile angled up 2px!)
        draw_two_tone_shadow_span(
            cv, 17, 23, y_core_top=28, y_core_bot=28, fringe_top=False, fringe_bot=True, right_cast=1
        )
        # Foreshortened upper & lower horizontal gate rails stepping up-right (`dx=0..6`)
        for dx in range(7):
            x = 17 + dx
            shift = dx // 2  # rises 3px as wing swings back into 3/4 depth!
            for base_y in (15, 22):
                ry = base_y - shift
                cv.put(x, ry, w0)
                cv.put(x, ry + 1, c6 if dx < 4 else c5)
                cv.put(x, ry + 2, c4 if dx % 2 == 0 else c3)
                cv.put(x, ry + 3, w3)
                cv.put(x, ry + 4, w0)

        # Free inner vertical wooden stile (`x=22..23, y=11..25`) with 3/4 cap
        cv.hline(22, 23, 11, w0)
        cv.put(22, 12, c6)
        cv.put(23, 12, c5)
        for y in range(13, 26):
            cv.put(21, y, w0 if y in (13, 25) else cv.get(21, y))
            cv.put(22, y, c5 if y < 20 else c4)
            cv.put(23, y, c3 if y < 20 else w3)
            cv.put(24, y, w0)
        cv.hline(22, 24, 26, w0)

        # Diagonal cedar brace + twin forged iron strap hinges on post (`x=16..19`)
        for s in range(5):
            cv.put(18 + s, 23 - s * 2, c4)
            cv.put(18 + s, 24 - s * 2, w2)
        for hy in (16, 23):
            cv.put(16, hy, ku1)
            cv.put(17, hy, st5)
            cv.put(18, hy, st3)
            cv.put(19, hy, ku1)
        # Iron latch bolt on open tip
        cv.put(23, 18, st5)
        cv.put(24, 18, ku1)

    else:
        # Swung inward-north from right gatepost (`x=46` hinge -> `x=40` free stile angled up 2px!)
        draw_two_tone_shadow_span(
            cv, 40, 46, y_core_top=28, y_core_bot=28, fringe_top=False, fringe_bot=True, right_cast=1
        )
        for dx in range(7):
            x = 46 - dx
            shift = dx // 2
            for base_y in (15, 22):
                ry = base_y - shift
                cv.put(x, ry, w0)
                cv.put(x, ry + 1, c5 if dx < 4 else c4)
                cv.put(x, ry + 2, c3)
                cv.put(x, ry + 3, c2 if dx < 3 else w2)
                cv.put(x, ry + 4, w0)

        # Free inner vertical wooden stile (`x=40..41, y=11..25`)
        cv.hline(40, 41, 11, w0)
        cv.put(40, 12, c6)
        cv.put(41, 12, c4)
        for y in range(13, 26):
            cv.put(39, y, w0)
            cv.put(40, y, c5 if y < 20 else c4)
            cv.put(41, y, w3 if y >= 19 else c3)
        cv.hline(39, 41, 26, w0)

        # Diagonal cedar brace + forged iron strap hinges (`x=44..47`)
        for s in range(5):
            cv.put(45 - s, 23 - s * 2, c3)
            cv.put(45 - s, 24 - s * 2, w2)
        for hy in (16, 23):
            cv.put(47, hy, ku1)
            cv.put(46, hy, st5)
            cv.put(45, hy, st3)
            cv.put(44, hy, ku1)
        # Iron latch catch on open tip
        cv.put(39, 18, ku1)
        cv.put(40, 18, st3)


def build_fm_fence_wood_gate(pal: FablePalette) -> PixelCanvas:
    """Build `fm-fence-wood-gate.png` (64x32px).

    Connects seamlessly at `x=0` and `x=63` with `fm-fence-wood-h.png` (`y=14..18` & `y=21..25`),
    flanked by tall 7px ranch gateposts (`x=10..16` & `x=47..53`), cambered timber arch beam,
    upward forged-iron horseshoe emblem, glowing hanging brass lantern, and swung-open double
    cedar gate wings framing a clear 16px-wide passable center gateway (`x=24..39`).
    """
    cv = PixelCanvas(64, 32, pal)
    p = pal

    # 1. Ground contact shadows under tall gateposts (`x=10..16`, `x=47..53`)
    draw_two_tone_shadow_span(cv, 9, 17, y_core_top=29, y_core_bot=29, right_cast=2)
    draw_two_tone_shadow_span(cv, 46, 54, y_core_top=29, y_core_bot=29, right_cast=2)

    # 2. Left (`x=0..10`) and right (`x=53..63`) seamless fence rail wings matching `fm-fence-wood-h`!
    draw_split_cedar_rail_segment(cv, 0, 10, 14, seed_shift=0, lower_rail=False)
    draw_split_cedar_rail_segment(cv, 0, 10, 21, seed_shift=5, lower_rail=True)
    draw_split_cedar_rail_segment(cv, 53, 63, 14, seed_shift=0, lower_rail=False)
    draw_split_cedar_rail_segment(cv, 53, 63, 21, seed_shift=5, lower_rail=True)

    # Mortise shadow where outer rails meet the tall gateposts
    w1 = p.c("wood", 1)
    w2 = p.c("wood", 2)
    for ry in (15, 16, 17, 22, 23, 24):
        cv.put(9, ry, w2)
        cv.put(54, ry, w1)
        cv.put(55, ry, w2)

    # 3. Swung-open foreshortened left & right gate leaves (center `x=24..39` stays wide open!)
    _draw_swung_open_gate_wing(cv, "left")
    _draw_swung_open_gate_wing(cv, "right")

    # 4. Tall square timber gateposts (`x=10..16` and `x=47..53`, `y=7..29`)
    w0 = p.c("wood", 0)
    w3 = p.c("wood", 3)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    st5 = p.c("steel", 5)
    ku1 = p.c("kuro", 1)

    for post_idx, px0 in enumerate((10, 47)):
        px1 = px0 + 6  # 7px wide heavy gatepost!
        for y in range(7, 29):
            cv.put(px0, y, w0)
            cv.put(px1, y, w0)
            for dx in range(5):
                x = px0 + 1 + dx
                if y in (7, 8):
                    # Under-beam deep shadow collar
                    col = w1 if y == 7 else w2
                elif dx == 0:
                    col = c5
                elif dx in (1, 2):
                    col = c4 if (y + post_idx + dx) % 6 != 0 else c3
                elif dx == 3:
                    col = c3 if y % 5 != 0 else w3
                else:
                    col = w2 if y < 26 else w1
                cv.put(x, y, col)
        cv.hline(px0, px1, 29, w0)
        # Iron bolt heads on front face of tall gateposts
        for ny in (16, 23):
            cv.put(px0 + 2, ny, st5)
            cv.put(px0 + 3, ny, ku1)

    # 5. Overhead cambered 3/4 timber arch beam + forged horseshoe + hanging brass lantern
    _draw_gate_arch_beam(cv)
    _draw_horseshoe_and_lantern(cv)

    # 6. Pasture grass tufts hugging outer & inner gatepost bases (leaving center path clear!)
    draw_grass_tuft(cv, 9, 29, variant=0)
    draw_grass_tuft(cv, 16, 29, variant=2)
    draw_grass_tuft(cv, 47, 29, variant=1)
    draw_grass_tuft(cv, 54, 29, variant=0)

    return cv


# =============================================================================
# Sprite 3: `fm-fence-wood-v.png` (1x4 = 16x64px)
# Seamless vertical ranch fence post-and-rail run (`x=4..11`)
# =============================================================================


def build_fm_fence_wood_v(pal: FablePalette) -> PixelCanvas:
    """Build `fm-fence-wood-v.png` (16x64px).

    Craftsmanship & corner-alignment design:
      - Centered in `x=4..11` (`8px` wide post caps; `x=5..10` `6px` wide recessed
        split-cedar vertical rail planks + `x=11..12` soft 3/4 right-side cast shadow).
      - Strictly vertical-seamless across `y=0..63`:
          * 4 square 3/4 ranch posts at `y = 4..11, 20..27, 36..43, 52..59` (`16px` pitch).
          * 4 recessed split-cedar vertical rail spans at `y = 12..19, 28..35, 44..51`,
            and `y = 60..63` + `y = 0..3` (`4 + 4 = 8px` seamless span across `y=63 -> y=0`!).
      - Every post displays a crisp `8x4px` sunlit 3/4 square beveled cap (`cedar[6]`/`cedar[5]`)
        and `8x4px` front face with forged iron bolt head (`steel[5]`/`kuro[1]`), so vertical
        runs read unmistakably as 3/4 post-and-rail ranch fencing (never flat twin pipes) and
        meet `fm-fence-wood-h` cleanly at corners!
    """
    cv = PixelCanvas(16, 64, pal)
    p = pal

    w0 = p.c("wood", 0)
    w1 = p.c("wood", 1)
    w2 = p.c("wood", 2)
    w3 = p.c("wood", 3)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    c6 = p.c("cedar", 6)
    st5 = p.c("steel", 5)
    ku1 = p.c("kuro", 1)
    sh0 = p.c("asphalt", 0)
    sh1 = p.c("asphalt", 1)

    # 1. Continuous 16px-periodic vertical split-cedar rail backbone (`y=0..63`)
    #    Centered at `x=5..10` (6px wide) with 1px soft ground shadow at `x=11`
    for y in range(64):
        ym = y % 16
        cv.put(5, y, w0)
        # Left-center sunlit top edge of upper vertical cedar rail (`x=6..7`)
        cv.put(6, y, c6 if ym in (1, 2, 13, 14) else c5)
        cv.put(7, y, c5 if ym != 0 else c4)
        # Mid split grain bevel (`x=8`)
        cv.put(8, y, c4 if ym % 3 != 0 else c3)
        # Shaded right vertical face + lower-rail peek (`x=9`)
        cv.put(9, y, w3 if ym % 2 == 0 else c2)
        cv.put(10, y, w0)
        # Continuous subtle right-side ground shadow (`x=11`) — seamless at y=0 & y=63!
        cv.put(11, y, sh1)

    # 2. 4 beveled 3/4 square ranch posts at `y = 4..11, 20..27, 36..43, 52..59` (`x=4..11`)
    post_ys = [4, 20, 36, 52]
    for idx, py0 in enumerate(post_ys):
        # Shadow cast onto vertical rail immediately north/south of post (strictly inside x=5..11)
        for sy in (py0 - 1, py0 + 8):
            if 0 <= sy < 64:
                cv.put(6, sy, c4)
                cv.put(7, sy, c3)
                cv.put(8, sy, w3)
                cv.put(9, sy, w1)
                cv.put(11, sy, sh0)

        # Row `py0 + 0`: chamfered top-north contour (`x=4..11`)
        cv.hline(4, 11, py0, w0)

        # Rows `py0 + 1 .. py0 + 3`: sunlit 3/4 square top cap (`8px` wide!)
        for dy in (1, 2, 3):
            y = py0 + dy
            cv.put(4, y, w0)
            cv.put(11, y, w0)
            for x in range(5, 11):
                if dy == 1:
                    col = c6 if x <= 9 else c5
                elif dy == 2:
                    col = c6 if x == 5 else (c5 if x <= 8 else c4)
                else:
                    # Front lip highlight of square cap
                    col = c6 if x <= 8 else c4
                cv.put(x, y, col)

        # Row `py0 + 4`: crisp under-cap bevel shadow (`w2` / `w1`)
        cv.put(4, py0 + 4, w0)
        cv.put(11, py0 + 4, w0)
        for x in range(5, 11):
            cv.put(x, py0 + 4, w2 if x <= 7 else w1)

        # Rows `py0 + 5 .. py0 + 6`: visible south-facing post shaft + iron nail head
        for dy in (5, 6):
            y = py0 + dy
            cv.put(4, y, w0)
            cv.put(5, y, c5)
            cv.put(6, y, c4)
            cv.put(7, y, c4 if (dy + idx) % 2 == 0 else c3)
            cv.put(8, y, c3)
            cv.put(9, y, w3)
            cv.put(10, y, w2)
            cv.put(11, y, w0)

        # Forged iron bolt/nail head on post front
        cv.put(7, py0 + 5, st5)
        cv.put(8, py0 + 5, ku1)

        # Row `py0 + 7`: south base contour of post
        cv.hline(4, 11, py0 + 7, w0)

        # Tiny emerald pasture grass blades tucked cleanly inside `x=4..11` at post bases!
        f2 = p.c("foliage", 2)
        f4 = p.c("foliage", 4)
        f5 = p.c("foliage", 5)
        if idx % 2 == 0:
            cv.put(4, py0 + 7, f2)
            cv.put(5, py0 + 7, f4)
            cv.put(5, py0 + 6, f5)
        else:
            cv.put(10, py0 + 7, f4)
            cv.put(11, py0 + 7, f2)
            cv.put(10, py0 + 6, f5)

    return cv


# =============================================================================
# Sprite 4: `fm-veh-farm-tractor.png` (4x2 = 64x32px, `--urban-class car-side`)
# Classic emerald-green & yellow 3/4 farm tractor
# =============================================================================


def _draw_tractor_rear_wheel(cv: PixelCanvas, cx: int, cy: int) -> None:
    """Sculpt an oversized lugged 3/4 rear tractor tire (`15x14px`) with golden-yellow dish rim."""
    p = cv.pal
    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    ku2 = p.c("kuro", 2)
    ku3 = p.c("kuro", 3)
    y1 = p.c("yellow", 1)
    y2 = p.c("yellow", 2)
    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    st3 = p.c("steel", 3)
    st5 = p.c("steel", 5)

    # Hand-crafted 15x14 pixel map (`ox = cx - 7`, `oy = cy - 7`) with prominent chevron tractor lugs!
    # Legend:
    #   0: kuro[0] deep lug recess / outer shadow
    #   1: kuro[1] dark rubber tire carcass
    #   2: kuro[2] sunlit rubber lug / sidewall highlight
    #   3: kuro[3] top-left chevron lug highlight
    #   Y: yellow[5] bright rim lip
    #   y: yellow[4] sunlit yellow wheel dish
    #   m: yellow[3] mid yellow wheel dish
    #   d: yellow[2] shaded inner rim recess
    #   b: yellow[1] rim shadow ring
    #   S: steel[5] planetary axle cap highlight
    #   s: steel[3] planetary hub / lug bolts
    wheel_rows = [
        "....030.020....",  # y+0: chunky top chevron rubber lugs!
        "..03211011220..",  # y+1
        ".0311222221120.",  # y+2: thick upper tire sidewall
        ".211dYYYYYd110.",  # y+3: golden-yellow rim top edge
        "031dYyyyyym1120",  # y+4
        "012Yyysssyym110",  # y+5
        "212yyysSsybm120",  # y+6: central steel planetary hub & lug bolts
        "012yyysSsybm110",  # y+7
        "021dyysssymd120",  # y+8
        "011ddyyyyydd110",  # y+9
        ".011dbmmmbb110.",  # y+10: deep yellow dish rim bottom
        ".0211111111120.",  # y+11: thick lower tire carcass
        "..01211011210..",  # y+12
        "....000.000....",  # y+13: bottom ground-biting lugs
    ]
    cv.paint_pattern(
        cx - 7,
        cy - 7,
        wheel_rows,
        {
            "0": ku0,
            "1": ku1,
            "2": ku2,
            "3": ku3,
            "Y": y5,
            "y": y4,
            "m": y3,
            "d": y2,
            "b": y1,
            "S": st5,
            "s": st3,
        },
    )


def _draw_tractor_front_wheel(cv: PixelCanvas, cx: int, cy: int) -> None:
    """Sculpt a smaller steered 3/4 front tractor tire (`11x10px`) with golden-yellow wheel rim."""
    p = cv.pal
    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    ku2 = p.c("kuro", 2)
    ku3 = p.c("kuro", 3)
    y2 = p.c("yellow", 2)
    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    st3 = p.c("steel", 3)
    st5 = p.c("steel", 5)

    front_rows = [
        "...03020...",  # y+0: knobby top lugs
        ".032111220.",  # y+1
        "031dYYYd120",  # y+2
        "012Yyysym10",  # y+3
        "212yySsym20",  # y+4: steered hub center
        "012yyssdm10",  # y+5
        "021dyymdd10",  # y+6
        "0111dbb1120",  # y+7
        ".012111210.",  # y+8
        "...00.00...",  # y+9: bottom tread
    ]
    cv.paint_pattern(
        cx - 5,
        cy - 5,
        front_rows,
        {
            "0": ku0,
            "1": ku1,
            "2": ku2,
            "3": ku3,
            "Y": y5,
            "y": y4,
            "m": y3,
            "d": y2,
            "b": p.c("yellow", 1),
            "S": st5,
            "s": st3,
        },
    )


def build_fm_veh_farm_tractor(pal: FablePalette) -> PixelCanvas:
    """Build `fm-veh-farm-tractor.png` (64x32px, `--urban-class car-side`).

    Anchored directly to `mc-prop-kr-porter-blue-r.png`'s 3/4 vehicle craftsmanship:
      - Footprint: `x=3..60` (`58px` body length inside `64x32`), facing right.
      - 32% visible 3/4 top planes:
          * Emerald-green cab roof (`x=9..29, y=3..9`) with stamped ribs & amber beacon (`y=2..4`).
          * Sculpted 3/4 emerald engine hood top (`x=29..56, y=11..15`).
      - Enclosed tinted glass operator cab (`x=10..30, y=10..17`) with crisp diagonal
        `glass[6]`/`glass[5]` reflections, interior steering wheel & tan seat, and wing mirror.
      - Tall vertical steel exhaust stack (`x=38..42, y=2..14`) with rain-cap & perforated muffler.
      - Classic golden-yellow hood stripe (`y=16`), louvered engine block, front cast-iron grille
        with twin round headlights, rear curved fender with taillight & 3-point hitch,
        oversized lugged rear tire (`15x14`), smaller steered front tire (`11x10`), and
        Porter-standard 2-tone `asphalt[0..1]` ground contact shadow.
    """
    cv = PixelCanvas(64, 32, pal)
    p = pal

    f0 = p.c("foliage", 0)
    f1 = p.c("foliage", 1)
    f2 = p.c("foliage", 2)
    f3 = p.c("foliage", 3)
    f4 = p.c("foliage", 4)
    f5 = p.c("foliage", 5)
    f6 = p.c("foliage", 6)
    lw4 = p.c("lawn", 4)
    lw5 = p.c("lawn", 5)

    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    ku2 = p.c("kuro", 2)
    ku3 = p.c("kuro", 3)
    st2 = p.c("steel", 2)
    st3 = p.c("steel", 3)
    st4 = p.c("steel", 4)
    st5 = p.c("steel", 5)
    st6 = p.c("steel", 6)

    gl1 = p.c("glass", 1)
    gl2 = p.c("glass", 2)
    gl4 = p.c("glass", 4)
    gl5 = p.c("glass", 5)
    gl6 = p.c("glass", 6)

    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    o3 = p.c("orange", 3)
    o4 = p.c("orange", 4)
    r4 = p.c("red", 4)
    cw5 = p.c("coolwhite", 5)
    wh6 = p.c("white", 6)

    # 1. Porter-grade 2-tone ground contact shadow (`x=5..60, y=27..30`)
    draw_two_tone_shadow_span(
        cv, 6, 59, y_core_top=28, y_core_bot=29, fringe_top=True, fringe_bot=True, right_cast=2
    )

    # 2. Dark cast-iron undercarriage frame, front axle bolster & rear 3-point hitch (`y=20..25`)
    cv.fill_rect(23, 20, 46, 23, ku1)
    cv.hline(24, 45, 21, st2)
    cv.hline(24, 44, 24, ku0)
    # Engine oil sump & hydraulic lines between wheels (`x=31..42, y=21..24`)
    for vx in range(31, 42, 2):
        cv.put(vx, 21, st3)
        cv.put(vx, 22, ku2)
    # Rear 3-point steel hitch drawbar (`x=3..8, y=21..24`)
    cv.fill_rect(3, 22, 8, 24, ku0)
    cv.hline(4, 8, 22, st4)
    cv.hline(4, 7, 23, st2)
    cv.put(3, 21, st5)  # hitch pin

    # 3. Enclosed Glass Tractor Cab (`x=9..31, y=3..19`)
    # 3a. 3/4 Emerald-Green Cab Roof Top Plane (`x=9..29, y=3..9` — 7px tall 3/4 roof!)
    cv.hline(11, 27, 3, f0)
    cv.hline(10, 28, 4, f0)
    cv.hline(11, 27, 4, f6)  # sunlit far-left crown rim
    for ry in range(5, 9):
        cv.put(9, ry, f0)
        cv.put(29, ry, f0)
        for rx in range(10, 29):
            if ry in (6, 8) and 12 <= rx <= 26 and rx % 2 == 0:
                # Stamped 3/4 roof ribs (just like Porter roof!)
                cv.put(rx, ry, lw4)
            elif rx <= 14 and ry == 5:
                cv.put(rx, ry, f6)
            else:
                cv.put(rx, ry, lw5 if ry <= 7 else f4)
    # Crisp roof overhang brow (`y=9`)
    cv.put(9, 9, f0)
    cv.hline(10, 28, 9, f6)
    cv.put(28, 9, f4)
    cv.put(29, 9, f0)

    # Amber rotary warning beacon on cab roof (`x=18..21, y=2..4`)
    cv.hline(18, 21, 2, o3)
    cv.put(19, 2, y5)
    cv.put(18, 3, o4)
    cv.put(19, 3, wh6)
    cv.put(20, 3, y5)
    cv.put(21, 3, o3)
    cv.hline(18, 21, 4, ku1)

    # 3b. Glass Cab Windows, ROPS Pillars, Interior Seat/Wheel & Diagonal Glare (`y=10..17`)
    for wy in range(10, 18):
        # Sloped front windshield steps forward (`x=29` at y=10 -> `x=31` at y=14..17)
        front_x = 29 + min(2, (wy - 10) // 2)
        cv.put(10, wy, ku0)  # rear ROPS pillar outer
        cv.put(11, wy, f2 if wy >= 15 else ku1)  # rear ROPS pillar inner
        for wx in range(12, front_x):
            if wx == 20:
                # Center cab door mullions
                cv.put(wx, wy, ku0)
                continue
            # Interior details visible behind dark glass (`tan operator seat` + `steering wheel`)
            if 13 <= wx <= 16 and 14 <= wy <= 16:
                col = o3 if wy == 14 else p.c("cedar", 3)
            elif wx in (24, 25) and wy in (14, 15):
                col = ku2  # angled tractor steering wheel
            else:
                # Crisp diagonal glass reflection bands (`wx + wy` constant, Porter standard!)
                diag = wx + wy
                if diag in (27, 28):
                    col = gl6 if diag == 27 else gl5
                elif diag == 31:
                    col = gl4
                elif wy <= 12:
                    col = gl2
                else:
                    col = gl1
            cv.put(wx, wy, col)
        # Sloped front 3/4 windshield pane (`front_x - 1 .. front_x`) + outer frame
        cv.put(front_x - 1, wy, gl6 if wy in (11, 12) else gl4)
        cv.put(front_x, wy, gl2 if wy <= 14 else ku1)
        cv.put(front_x + 1, wy, ku0)

    # Side wing mirror mounted on front cab pillar (`x=31..32, y=11..13`)
    cv.put(31, 11, ku0)
    cv.put(32, 11, ku2)
    cv.put(32, 12, st5)
    cv.put(32, 13, ku0)

    # 4. Sculpted 3/4 Emerald Engine Hood & Front Cast-Iron Grille (`x=30..59, y=11..21`)
    # 4a. 3/4 Hood Top Plane (`y=11..15` — 5px wide sunlit emerald top surface!)
    cv.hline(31, 55, 11, f0)
    cv.hline(31, 56, 12, f6)  # bright top-left hood crown
    cv.hline(31, 57, 13, lw5)
    cv.hline(31, 57, 14, f5)
    # Hood shoulder highlight crease (`y=15`)
    cv.hline(30, 56, 15, f6)

    # 4b. Hood Side Body, Lower Cab Cowling, Golden-Yellow Trim Stripe & Engine Louvers (`y=16..20`)
    cv.fill_rect(25, 18, 30, 20, f3)   # seal lower cab cowling behind front fender/steps
    cv.hline(25, 29, 20, f1)
    cv.hline(30, 56, 16, y5)   # bright yellow racing stripe!
    cv.hline(30, 56, 17, y3)   # warm lower bevel of yellow stripe
    for hy in (18, 19):
        for hx in range(30, 56):
            if 33 <= hx <= 51 and hx % 3 != 0:
                # Recessed dark engine cooling louvers
                cv.put(hx, hy, f1 if hy == 18 else ku1)
            else:
                cv.put(hx, hy, f4 if hy == 18 else f3)
    cv.hline(30, 56, 20, f1)
    cv.hline(30, 44, 21, f0)

    # 4c. Tall Vertical Exhaust Stack & Muffler (`x=38..42, y=2..14`)
    # Curved rain-cap tip (`y=2..4`) + thick cylindrical heat-shield muffler (`y=6..12`)
    cv.hline(39, 42, 2, st5)
    cv.put(42, 2, st6)
    cv.put(39, 3, ku1)
    cv.put(40, 3, st4)
    cv.put(41, 3, ku0)
    for ey in (4, 5):
        cv.put(39, ey, ku0)
        cv.put(40, ey, st4)
        cv.put(41, ey, ku1)
    for my in range(6, 13):
        cv.put(38, my, ku0)
        cv.put(39, my, st5 if my % 2 == 0 else st3)
        cv.put(40, my, ku2 if my % 2 == 1 else ku1)
        cv.put(41, my, ku0)
    # Exhaust pipe base collar entering hood (`y=13..14`)
    cv.hline(38, 41, 13, ku1)
    cv.put(39, 13, st3)
    cv.hline(39, 41, 14, f2)  # subtle hood reflection/shadow around stack base

    # 4d. Angled 3/4 Cast-Iron Front Grille, Twin Headlights & Counterweight Bumper (`x=56..60`)
    for gy in range(12, 21):
        cv.put(56, gy, ku0)
        cv.put(57, gy, st3 if gy % 2 == 0 else ku1)
        cv.put(58, gy, st4 if gy % 2 == 0 else ku1)
        cv.put(59, gy, ku0)
    # Upper & lower bright twin round tractor headlights framed flush in grille (`y=14..15` & `y=18..19`)
    for ly in (14, 18):
        cv.put(57, ly, y5)
        cv.put(58, ly, wh6)
        cv.put(59, ly, cw5)
        cv.put(60, ly, ku0)
        cv.put(57, ly + 1, y4)
        cv.put(58, ly + 1, cw5)
        cv.put(59, ly + 1, gl6)
        cv.put(60, ly + 1, ku0)
    # Heavy front cast-iron counterweight slab (`x=56..60, y=21..23`)
    cv.fill_rect(56, 21, 60, 23, ku1)
    cv.hline(57, 60, 21, st4)
    cv.hline(57, 59, 22, st2)
    cv.hline(56, 60, 23, ku0)

    # 5. Curved Emerald Rear Wheel Fender, Safety Taillight & Cab Boarding Steps
    # Arching emerald fender (`x=6..26, y=14..20`) wrapping cleanly around the rear tire
    cv.hline(11, 22, 14, f0)
    cv.hline(9, 24, 15, f6)
    cv.put(9, 15, f0)
    cv.put(24, 15, f0)
    cv.hline(8, 25, 16, lw5)
    cv.put(8, 16, f0)
    cv.put(25, 16, f0)
    for fy, lx, rx in ((17, 7, 26), (18, 6, 27), (19, 6, 27)):
        cv.put(lx, fy, f0)
        cv.put(lx + 1, fy, f5)
        cv.put(lx + 2, fy, f4)
        cv.put(rx - 2, fy, f4)
        cv.put(rx - 1, fy, f3)
        cv.put(rx, fy, f0)
    # Rear taillight & amber hazard blinker on fender (`x=6..7, y=17..19`)
    cv.put(6, 17, o4)
    cv.put(7, 17, y5)
    cv.put(6, 18, r4)
    cv.put(7, 18, r4)

    # Steel cab boarding step-ladder between rear fender and front wheel (`x=26..29, y=21..25`)
    cv.vline(26, 21, 25, ku0)
    cv.vline(29, 21, 25, ku0)
    cv.hline(27, 28, 22, st5)
    cv.hline(27, 28, 24, st5)
    cv.hline(26, 29, 25, ku1)

    # 6. Oversized Lugged Rear Tire (`cx=16, cy=23`) & Smaller Steered Front Tire (`cx=49, cy=24`)
    _draw_tractor_rear_wheel(cv, cx=16, cy=23)
    _draw_tractor_front_wheel(cv, cx=49, cy=24)

    return cv


# =============================================================================
# Sprite 5: `fm-veh-harvest-pickup.png` (5x2 = 80x32px, `--urban-class truck-side`)
# Vintage warm-red 3/4 farm pickup truck w/ cedar stake rails & abundant harvest cargo
# =============================================================================


def _draw_porter_grade_truck_wheel(cv: PixelCanvas, cx: int, cy: int) -> None:
    """Sculpt Porter-standard `11x10px` wheel arch + rubber tire + 5x5 chrome lug rim."""
    p = cv.pal
    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    ku2 = p.c("kuro", 2)
    st2 = p.c("steel", 2)
    st3 = p.c("steel", 3)
    st5 = p.c("steel", 5)
    st6 = p.c("steel", 6)

    wheel_map = [
        "..0000000..",  # y-5: deep wheel-arch cutout shadow
        ".002211100.",  # y-4: upper rubber tire shoulder
        "0022SSs1100",  # y-3: top of 5x5 chrome rim
        "022SSCSs110",  # y-2
        "021SC0CS110",  # y-1: center lug hub
        "011SsCSs110",  # y+0
        "0011sss2100",  # y+1: lower metallic rim bevel
        ".001222100.",  # y+2: lower tire tread
        "..0000000..",  # y+3: road contact patch
    ]
    cv.paint_pattern(
        cx - 5,
        cy - 5,
        wheel_map,
        {
            "0": ku0,
            "1": ku1,
            "2": ku2,
            "S": st6,
            "C": st5,
            "s": st3,
            "d": st2,
        },
    )


def _draw_pickup_harvest_cargo(cv: PixelCanvas) -> None:
    """Pack open 3/4 pickup bed (`x=5..45, y=3..16`) with hay bales, pumpkins & apple crates!"""
    p = cv.pal
    w0 = p.c("wood", 0)
    w1 = p.c("wood", 1)
    w2 = p.c("wood", 2)
    w3 = p.c("wood", 3)
    c3 = p.c("cedar", 3)
    c4 = p.c("cedar", 4)
    c5 = p.c("cedar", 5)
    c6 = p.c("cedar", 6)

    sw1 = p.c("straw", 1)
    sw2 = p.c("straw", 2)
    sw3 = p.c("straw", 3)
    sw4 = p.c("straw", 4)
    sw5 = p.c("straw", 5)
    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)

    o1 = p.c("orange", 1)
    o2 = p.c("orange", 2)
    o3 = p.c("orange", 3)
    o4 = p.c("orange", 4)
    o5 = p.c("orange", 5)

    r1 = p.c("red", 1)
    r3 = p.c("red", 3)
    r4 = p.c("red", 4)
    r5 = p.c("red", 5)
    wh6 = p.c("white", 6)
    f2 = p.c("foliage", 2)
    f4 = p.c("foliage", 4)
    f5 = p.c("foliage", 5)
    st4 = p.c("steel", 4)

    # 1. Far-side wooden stake-bed rail peeking behind cargo (`x=6..45, y=7..12`)
    cv.hline(6, 45, 7, w0)
    cv.hline(6, 45, 8, c3)
    cv.hline(6, 45, 9, w2)
    cv.hline(6, 45, 10, w1)

    # 2. Cargo Zone A (Left/Rear `x=6..18, y=5..15`): Slatted Cedar Crate Overflowing w/ Red & Green Apples!
    # Wooden orchard crate box (`x=6..18, y=8..15`)
    cv.stroke_rect(6, 9, 18, 15, w0)
    cv.hline(7, 17, 10, c5)
    cv.hline(7, 17, 11, w2)
    cv.hline(7, 17, 12, c4)
    cv.hline(7, 17, 13, c3)
    cv.hline(7, 17, 14, w2)
    # Mound of glossy red & green orchard apples heaped on top (`x=7..17, y=5..9`)
    apple_map = [
        "..lRR.gGl..",  # y=5: leafy stems & top apples
        ".RWRrRGWgr.",  # y=6: specular white pips on crisp red & green apples!
        "rRrrdrggGrd",  # y=7
        "lRWRrRWRrrl",  # y=8
        ".rdrdrdrdr.",  # y=9: tucked into crate rim
    ]
    cv.paint_pattern(
        7,
        5,
        apple_map,
        {
            "R": r4,
            "W": wh6,
            "r": r3,
            "d": r1,
            "G": f5,
            "g": f4,
            "l": f2,
        },
    )

    # 3. Cargo Zone B (Center `x=19..31, y=3..15`): Trio of Plump Ribbed Harvest Pumpkins!
    # Rear-left tall pumpkin (`x=19..26, y=4..12`) + front-right plump pumpkin (`x=24..31, y=6..14`)
    pumpkin_map = [
        "...ss........",  # y=3: curly green vine stem
        "..sdd..ss....",  # y=4
        ".dO54O3sdd...",  # y=5: bright ribbed orange crown
        "dO5O4O3O54O2.",  # y=6
        "d5O4O3dO5O4O2",  # y=7: overlapping front pumpkin ribs
        "d4O3O2d5O4O32",  # y=8
        ".d3O21d4O3O21",  # y=9
        "..dddd.d3221.",  # y=10
    ]
    cv.paint_pattern(
        19,
        3,
        pumpkin_map,
        {
            "s": f4,
            "d": o1,
            "5": o5,
            "O": o4,
            "4": o4,
            "3": o3,
            "2": o2,
            "1": o1,
        },
    )
    # Bed crate / straw bedding beneath pumpkins (`x=19..31, y=11..15`)
    cv.fill_rect(19, 11, 31, 15, sw3)
    cv.hline(19, 31, 11, sw5)

    # 4. Cargo Zone C (Right/Cab-side `x=32..45, y=4..15`): Stacked Golden Twine-Tied Hay Bales!
    # Upper & lower 3/4 rectangular golden hay bales packed snugly against cab headache rack
    cv.stroke_rect(32, 4, 44, 11, sw1)
    # 3/4 sunlit top plane of hay bale (`y=5..7`)
    cv.hline(33, 43, 5, y5)
    cv.hline(33, 43, 6, sw5)
    cv.hline(33, 43, 7, y4)
    # Front textured straw face (`y=8..11`)
    for hy in range(8, 15):
        for hx in range(32, 45):
            col = sw4 if (hx + hy) % 2 == 0 else y3
            if hx in (35, 41):
                col = o3 if hy <= 8 else c3  # twin sisal twine straps!
            cv.put(hx, hy, col)
    cv.vline(32, 5, 14, sw1)
    cv.vline(44, 5, 14, sw1)

    # 5. Near-Side Cedar Wooden Stake-Bed Side-Rails (`x=4..45, y=11..16`)
    #    Two horizontal cedar slats (`y=11..12` and `y=14..15`) with a 1px peek-gap (`y=13`)
    #    so the apples, pumpkins, and golden hay glow right through the stake rack!
    cv.hline(4, 45, 11, w0)
    for x in range(5, 45):
        cv.put(x, 12, c6 if x % 7 in (1, 2, 3) else c5)
    cv.hline(4, 45, 14, c5)
    cv.hline(4, 45, 15, c3)
    cv.hline(4, 45, 16, w0)

    # 4 vertical cedar stake posts bolted through the slats (`x=6, 18, 31, 43`)
    for sx in (6, 18, 31, 43):
        cv.put(sx, 10, w0)
        cv.put(sx + 1, 10, w0)
        for sy in range(11, 17):
            cv.put(sx, sy, c5 if sy < 15 else c4)
            cv.put(sx + 1, sy, w3)
        cv.put(sx, 12, st4)      # upper steel stake bolt
        cv.put(sx, 15, st4)      # lower steel stake bolt


def build_fm_veh_harvest_pickup(pal: FablePalette) -> PixelCanvas:
    """Build `fm-veh-harvest-pickup.png` (80x32px, `--urban-class truck-side`).

    Directly anchored to `mc-prop-kr-porter-blue-r.png`'s exact `80x32` 3/4 vehicle craftsmanship:
      - Footprint: `x=3..78, y=3..30` (`76px` vehicle + shadow span).
      - 32% visible 3/4 top planes:
          * Warm-red vintage cab roof (`x=46..61, y=4..10`) with stamped roof ribs.
          * Sculpted 3/4 rounded vintage engine hood (`x=62..75, y=12..16`).
          * Open 3/4 cedar stake-side cargo bed (`x=4..45, y=4..16`) brimming with
            golden twine-tied hay bales, plump ribbed pumpkins, and red/green apple crates!
      - Sloped 3/4 front windshield (`x=60..67, y=5..12`) & cab door window (`x=48..59, y=11..16`)
        with diagonal `glass[6]`/`glass[5]` glare streaks, chrome wing mirror, vintage `cream[5]`
        beltline trim, gleaming chrome grille & bumpers, multi-pixel headlights & taillights,
        Porter-standard `11x10` wheel arches + 5x5 chrome lug rims, and 2-tone contact shadow.
    """
    cv = PixelCanvas(80, 32, pal)
    p = pal

    m0 = p.c("maple", 0)
    m1 = p.c("maple", 1)
    m2 = p.c("maple", 2)
    m3 = p.c("maple", 3)
    m4 = p.c("maple", 4)
    r0 = p.c("red", 0)
    r2 = p.c("red", 2)
    r3 = p.c("red", 3)
    r4 = p.c("red", 4)
    r5 = p.c("red", 5)

    cr4 = p.c("cream", 4)
    cr5 = p.c("cream", 5)
    cr6 = p.c("cream", 6)

    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    ku2 = p.c("kuro", 2)
    st2 = p.c("steel", 2)
    st3 = p.c("steel", 3)
    st4 = p.c("steel", 4)
    st5 = p.c("steel", 5)
    st6 = p.c("steel", 6)

    gl1 = p.c("glass", 1)
    gl2 = p.c("glass", 2)
    gl4 = p.c("glass", 4)
    gl5 = p.c("glass", 5)
    gl6 = p.c("glass", 6)

    o4 = p.c("orange", 4)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    cw5 = p.c("coolwhite", 5)
    wh6 = p.c("white", 6)

    # 1. Exact Porter-style 2-tone ground contact shadow (`x=5..78, y=26..30`)
    draw_two_tone_shadow_span(
        cv, 6, 76, y_core_top=27, y_core_bot=29, fringe_top=True, fringe_bot=True, right_cast=2
    )

    # 2. Steel chassis frame, fuel tank & exhaust pipe between axles (`x=25..56, y=24..25`)
    cv.fill_rect(26, 24, 55, 25, ku1)
    cv.fill_rect(29, 24, 39, 25, st3)  # brushed steel saddle fuel tank
    cv.hline(30, 38, 24, st4)
    cv.put(34, 25, ku0)

    # 3. Harvest Cargo & Cedar Stake Side-Rails (`x=4..45, y=3..16`)
    _draw_pickup_harvest_cargo(cv)

    # 4. Vintage Warm-Red Pickup Cab Roof, Windows & Rounded Hood (`x=46..77, y=4..24`)
    # 4a. 3/4 Cab Roof Top Plane (`x=46..61, y=4..10` — 7px tall 3/4 roof!)
    cv.hline(47, 59, 4, m0)
    cv.put(46, 5, m0)
    cv.hline(47, 60, 5, r5)  # sunlit top-left roof crown
    for ry in range(6, 10):
        cv.put(46, ry, m0)
        for rx in range(47, 61):
            if ry in (7, 9) and 49 <= rx <= 58:
                cv.put(rx, ry, r3)  # vintage stamped cab roof ribs!
            else:
                cv.put(rx, ry, r4 if ry >= 8 else r5)
    # Cab roof front/side brow (`y=10`)
    cv.put(46, 10, m0)
    cv.hline(47, 61, 10, r5)

    # 4b. Sloped 3/4 Front Windshield (`x=60..69, y=5..12`, stepping right 1px/row like Porter!)
    for wy in range(5, 13):
        step = wy - 5
        wx0 = 60 + (step // 3)
        wx1 = 62 + step
        # Seal painted A-pillar strip between side window (`x=60`) and sloped windshield (`wx0`)
        for px in range(60, wx0):
            cv.put(px, wy, r5 if wy <= 10 else r4)
        for wx in range(wx0, wx1):
            diag = wx + wy
            if diag in (68, 69):
                wcol = gl6
            elif diag == 70:
                wcol = gl5
            elif diag == 72:
                wcol = gl4
            else:
                wcol = gl2 if wy <= 9 else gl1
            cv.put(wx, wy, wcol)
        cv.put(wx1, wy, ku0)  # outer windshield rubber seal

    # 4c. Cab Side Door Window (`x=46..61, y=11..16`) with Diagonal Glare & Chrome Mirror
    cv.put(46, 11, m0)
    cv.put(47, 11, r4)
    cv.hline(48, 60, 11, ku1)
    cv.put(61, 11, r4)
    for wy in range(12, 17):
        cv.put(46, wy, m0)
        cv.put(47, wy, r4)  # rear cab B-pillar
        cv.put(48, wy, ku1)
        for wx in range(49, 60):
            diag = wx + wy
            if diag in (64, 65):
                gcol = gl6 if diag == 64 else gl5
            elif diag == 68:
                gcol = gl4
            else:
                gcol = gl2 if wy <= 13 else gl1
            cv.put(wx, wy, gcol)
        cv.put(60, wy, ku0)  # A-pillar post
        cv.put(61, wy, r4)

    # Vintage chrome wing mirror (`x=60..62, y=13..16`)
    cv.put(60, 13, ku0)
    cv.put(61, 13, st6)
    cv.put(62, 13, ku0)
    cv.put(61, 14, st5)
    cv.put(62, 14, ku1)
    cv.put(61, 15, ku0)

    # 4d. Sculpted 3/4 Vintage Rounded Engine Hood (`x=62..76, y=12..16` — 5px visible hood top!)
    cv.hline(64, 74, 12, m0)
    cv.hline(63, 75, 13, r5)  # bright sunlit hood dome
    cv.hline(62, 76, 14, r5)
    cv.hline(62, 76, 15, r4)
    cv.put(76, 14, m0)
    cv.put(76, 15, m0)
    cv.hline(62, 75, 16, r5)  # crisp hood shoulder crease

    # 5. Full-Length Warm-Red Steel Body, Vintage Cream Trim Stripe & Ribbed Bed (`x=3..76, y=17..24`)
    # Cab-to-bed vertical seam at `x=45..46`
    # Row 17: signature two-tone vintage cream/ivory spear trim (`cream[6]`/`cream[5]`)
    cv.put(3, 17, m0)
    cv.hline(4, 44, 17, cr5)
    cv.put(45, 17, m0)
    cv.put(46, 17, m1)
    cv.hline(47, 74, 17, cr6)
    cv.put(75, 17, r4)

    # Rows 18..23: sculpted red pickup bed (`x=3..45`) + cab door & front fender (`x=46..75`)
    for by in range(18, 24):
        cv.put(3, by, m0)
        for bx in range(4, 75):
            if bx == 45:
                col = m0  # crisp bed/cab shadow gap!
            elif bx == 46:
                col = m2
            elif bx == 60 and by <= 22:
                col = m2  # cab front door shut-line
            elif bx < 45:
                # Pickup bed side panels with horizontal stamped ribs & stake pocket lines
                if by in (19, 21) and bx not in (6, 18, 31, 43):
                    col = r3 if by == 19 else m3
                elif by == 18:
                    col = r4
                elif by == 20:
                    col = r4
                elif by == 22:
                    col = m3
                else:
                    col = m1
            else:
                # Cab door & front fender sculpting
                if by == 18:
                    col = r5 if bx >= 62 else r4
                elif by in (19, 20):
                    col = r4
                elif by in (21, 22):
                    col = m4 if bx < 62 else r3
                else:
                    col = m1
            cv.put(bx, by, col)
        cv.put(75, by, m0)

    # Lower rocker skirt (`y=24`) between wheel wells
    cv.hline(6, 13, 24, m0)
    cv.hline(25, 56, 24, m0)
    cv.hline(68, 74, 24, m0)

    # Chrome vintage door handle (`x=49..51, y=19`)
    cv.put(49, 19, st6)
    cv.put(50, 19, st5)
    cv.put(51, 19, ku1)

    # 6. Gleaming Chrome Front Grille, Multi-Pixel Headlight, Turn Signal & Bumpers (`x=73..78`)
    # 3/4 Front Chrome Grille (`x=74..77, y=16..21`)
    for gy in range(16, 22):
        cv.put(74, gy, st5 if gy % 2 == 0 else ku1)
        cv.put(75, gy, st6 if gy % 2 == 0 else st3)
        cv.put(76, gy, st5 if gy % 2 == 0 else ku1)
        cv.put(77, gy, ku0)
    # Bright multi-pixel round headlight (`x=74..76, y=17..19`) + amber parking lamp (`x=71..72, y=20`)
    cv.put(74, 17, cw5)
    cv.put(75, 17, wh6)
    cv.put(76, 17, gl6)
    cv.put(74, 18, cw5)
    cv.put(75, 18, gl6)
    cv.put(76, 18, cw5)
    cv.put(71, 20, o4)
    cv.put(72, 20, y5)

    # Heavy wrap-around chrome front bumper (`x=73..78, y=22..24`)
    cv.fill_rect(73, 22, 77, 24, ku1)
    cv.hline(73, 77, 22, st6)
    cv.hline(73, 76, 23, st4)
    cv.put(75, 23, y4)  # small yellow fog lamp glint
    cv.put(78, 23, ku0)

    # Rear taillight (`x=3..4, y=19..21`) & chrome rear step bumper (`x=2..5, y=22..24`)
    cv.put(3, 19, o4)
    cv.put(4, 19, y4)
    cv.put(3, 20, r5)
    cv.put(4, 20, r4)
    cv.put(3, 21, r2)
    cv.fill_rect(2, 22, 5, 24, ku1)
    cv.hline(2, 5, 22, st6)
    cv.hline(2, 4, 23, st3)

    # 7. Porter-Grade Wheel Arches + Tires + 5x5 Chrome Lug Rims (`cx=19` rear, `cx=62` front)
    _draw_porter_grade_truck_wheel(cv, cx=19, cy=24)
    _draw_porter_grade_truck_wheel(cv, cx=62, cy=24)

    return cv


# =============================================================================
# Sprite 6: `fm-prop-hay-bale-stack.png` (3x2 = 48x32px)
# Pyramid of 3 cylindrical spiral-wound straw bales, rect twine bales & leaning pitchfork
# =============================================================================


def _draw_spiral_round_bale(
    cv: PixelCanvas,
    bx: int,
    by: int,
    *,
    barrel_len: int = 10,
    face_rx: int = 5,
    face_ry: int = 6,
) -> None:
    """Sculpt a 3/4 cylindrical golden straw roll bale with twine wraps & spiral end-face.

    Geometry:
      - Barrel extends up-left from the front-right oval face (`cx = bx + barrel_len`, `cy = by + face_ry`)
        to `(bx, by)` so the sunlit 3/4 cylindrical top plane (~40% visible!) and two tight
        `cedar`/`orange` sisal twine bands read unmistakably.
      - Front-right circular/oval face displays concentric golden straw rings spiraling into
        a tight 2x2 dark straw core (zero blocky black squares!).
    """
    p = cv.pal
    sw0 = p.c("straw", 0)
    sw1 = p.c("straw", 1)
    sw2 = p.c("straw", 2)
    sw3 = p.c("straw", 3)
    sw4 = p.c("straw", 4)
    sw5 = p.c("straw", 5)
    y2 = p.c("yellow", 2)
    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    o3 = p.c("orange", 3)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)

    # 1. Sweep elliptical slices from back-left (`s = barrel_len`) to front-right (`s = 0`)
    #    Each slice shifts slightly up-left (`dx = -s`, `dy = -(s // 3)`) for authentic 3/4 cylinder!
    twine_slices = {barrel_len * 2 // 3, barrel_len // 3}
    for s in range(barrel_len, 0, -1):
        scx = bx + barrel_len - s
        scy = by + face_ry - (s // 3)
        is_back_edge = s == barrel_len
        is_twine = s in twine_slices

        for dy in range(-face_ry, face_ry + 1):
            ny = dy / (face_ry + 0.35)
            span_sq = 1.0 - ny * ny
            if span_sq <= 0:
                continue
            hw = int(math.floor((face_rx + 0.35) * math.sqrt(span_sq)))
            for dx in range(-hw, hw + 1):
                px = scx + dx
                py = scy + dy
                on_rim = abs(dx) == hw or abs(dy) == face_ry or (
                    1.0 - ((dy - (1 if dy < 0 else -1)) / (face_ry + 0.35)) ** 2 <= 0
                )
                if is_back_edge and (dx <= -hw + 1 or abs(dy) == face_ry):
                    col = sw0
                elif dy == -face_ry or (dy == -face_ry + 1 and abs(dx) == hw):
                    col = sw0
                elif dy == face_ry:
                    col = sw0
                elif is_twine:
                    # Tight sisal twine strap wrapping around the cylindrical barrel!
                    if dy <= -2:
                        col = o3
                    elif dy <= 2:
                        col = c3
                    else:
                        col = c2
                else:
                    # Cylindrical top-left sunlight shading + longitudinal straw fiber texture
                    straw_hash = (s * 3 + dy * 5 + dx) % 5
                    if dy <= -face_ry + 2:
                        col = y5 if straw_hash in (0, 1, 2) else sw5
                    elif dy <= -1:
                        col = sw5 if straw_hash in (0, 2) else (y4 if straw_hash == 1 else sw4)
                    elif dy <= 2:
                        col = sw4 if straw_hash in (0, 1, 3) else y3
                    elif dy <= face_ry - 2:
                        col = sw3 if straw_hash % 2 == 0 else sw2
                    else:
                        col = sw1
                    if on_rim and dx == -hw and s >= barrel_len - 1:
                        col = sw0
                cv.put(px, py, col)

    # 2. Front-Right Spiral-Wound Circular Straw End Face (`fcx = bx + barrel_len`, `fcy = by + face_ry`)
    fcx = bx + barrel_len
    fcy = by + face_ry
    for dy in range(-face_ry, face_ry + 1):
        for dx in range(-face_rx, face_rx + 1):
            nx = dx / (face_rx + 0.45)
            ny = dy / (face_ry + 0.45)
            r2_dist = nx * nx + ny * ny
            if r2_dist > 1.0:
                continue
            r = math.sqrt(r2_dist)
            px = fcx + dx
            py = fcy + dy

            if r > 0.83:
                # Crisp material-colored dark straw border around circular face
                col = sw0 if (dx >= 0 or dy >= 0) else sw1
            elif r < 0.19:
                # Tight 2px wound center core (warm dark straw, NOT a big black box!)
                col = sw1 if (dx + dy >= 0) else sw2
            else:
                # Archimedean spiral `theta + k * r` creates authentic coiled hay layers!
                theta = math.atan2(dy, dx)  # -pi .. pi
                spiral_phase = (theta / (2.0 * math.pi) + r * 2.15) % 1.0
                top_lit = (dx + dy) <= 0
                if spiral_phase < 0.28:
                    # Darker crease between coiled straw layers
                    col = sw3 if top_lit else sw2
                elif spiral_phase < 0.68:
                    col = sw5 if top_lit else sw4
                else:
                    col = y5 if (top_lit and r < 0.62) else (y4 if top_lit else y3)
                # Subtle golden seed-head flecks
                if (dx * 3 - dy * 2) % 7 == 0 and 0.30 < r < 0.75:
                    col = y4 if top_lit else y2
            cv.put(px, py, col)


def _draw_rect_twine_bale(
    cv: PixelCanvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
) -> None:
    """Sculpt a crisp 3/4 rectangular twine-tied golden straw bale (`[x0..x0+w-1] x [y0..y0+h-1]`)."""
    p = cv.pal
    sw0 = p.c("straw", 0)
    sw1 = p.c("straw", 1)
    sw2 = p.c("straw", 2)
    sw3 = p.c("straw", 3)
    sw4 = p.c("straw", 4)
    sw5 = p.c("straw", 5)
    y3 = p.c("yellow", 3)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    o3 = p.c("orange", 3)
    c2 = p.c("cedar", 2)
    c3 = p.c("cedar", 3)

    x1 = x0 + w - 1
    y1 = y0 + h - 1
    top_h = max(3, int(round(h * 0.38)))  # ~38% visible 3/4 top plane!
    side_x = x1 - 3                        # 3/4 right end-face crease

    tw1 = x0 + max(2, w // 4)
    tw2 = x0 + max(5, (w * 2) // 3 - 1)

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            # Chamfer top-left and top-right extreme corners by 1px for organic bale silhouette
            if y == y0 and x in (x0, x1):
                continue
            if y == y0 or (y == y0 + 1 and x in (x0, x1)):
                cv.put(x, y, sw0)
                continue
            if y == y1 or x in (x0, x1):
                cv.put(x, y, sw0)
                continue

            is_twine = x in (tw1, tw2)
            if y < y0 + top_h:
                # Sunlit 3/4 top plane of rectangular bale
                if is_twine:
                    col = o3
                else:
                    col = y5 if (x + y) % 3 != 0 else sw5
            elif y == y0 + top_h:
                # Crisp 3/4 front-edge shoulder highlight
                col = c3 if is_twine else (y5 if x < side_x else sw4)
            elif x >= side_x:
                # Shaded right end-cut face of bale
                col = sw2 if (x + y) % 2 == 0 else sw1
            else:
                # Front cut-straw face with textured stalks & twin twine cords
                if is_twine:
                    col = c3 if y < y1 - 2 else c2
                else:
                    col = sw4 if (x * 2 + y) % 3 == 0 else (y4 if y == y0 + top_h + 1 else y3)
                    if y >= y1 - 2 and (x + y) % 2 == 0:
                        col = sw3
            cv.put(x, y, col)


def _draw_leaning_pitchfork(cv: PixelCanvas) -> None:
    """Sculpt a classic 4-tine forged steel farm pitchfork w/ cedar D-handle leaning at right (`x=35..46`)."""
    p = cv.pal
    w0 = p.c("wood", 0)
    w2 = p.c("wood", 2)
    c4 = p.c("cedar", 4)
    c6 = p.c("cedar", 6)
    ku0 = p.c("kuro", 0)
    ku1 = p.c("kuro", 1)
    st2 = p.c("steel", 2)
    st3 = p.c("steel", 3)
    st5 = p.c("steel", 5)
    st6 = p.c("steel", 6)

    # 1. Cedar D-grip wooden top handle (`x=42..46, y=2..6`)
    d_grip = [
        ".wwww",  # y=2: top crossbar
        "wCCcw",  # y=3: sunlit cedar D-grip bar
        "w.w.w",  # y=4: open D-loop
        ".www.",  # y=5: lower yoke
    ]
    cv.paint_pattern(
        42,
        2,
        d_grip,
        {
            "w": w0,
            "C": c6,
            "c": c4,
        },
    )

    # 2. Smooth diagonal ash/cedar wooden shaft (`y=6..18`, leaning from `x=43` down-left to `x=39`)
    for y in range(6, 19):
        sx = 43 - ((y - 6) // 3)
        cv.put(sx - 1, y, w0)
        cv.put(sx, y, c6 if y < 13 else c4)
        cv.put(sx + 1, y, w2 if y % 2 == 0 else w0)

    # 3. Forged steel socket ferrule & curved shoulder bar (`x=36..43, y=18..20`)
    cv.hline(38, 41, 18, st5)
    cv.put(39, 18, st6)
    cv.put(36, 19, ku0)
    cv.hline(37, 42, 19, st6)
    cv.put(43, 19, ku0)
    cv.hline(36, 43, 20, ku1)

    # 4. 4 gleaming curved forged-steel tines (`x=36, 38, 40, 42`, `y=20..28`)
    #    Backed by `kuro[1]` shadow pixels so every single tine pops crisply at 1x against golden hay!
    for tx in (36, 38, 40, 42):
        for ty in range(20, 29):
            # Subtle 1px curve left near bottom (`ty >= 26`)
            cx = tx - (1 if ty >= 26 else 0)
            if ty == 28:
                cv.put(cx, ty, st3)  # sharp tine point embedded in stray hay
            elif ty <= 23:
                cv.put(cx, ty, st6)
                cv.put(cx + 1, ty, ku1)
            else:
                cv.put(cx, ty, st5)
                cv.put(cx + 1, ty, st2 if ty == 24 else ku1)


def build_fm_prop_hay_bale_stack(pal: FablePalette) -> PixelCanvas:
    """Build `fm-prop-hay-bale-stack.png` (48x32px).

    Composition:
      - 2-tone ground contact shadow (`asphalt[0..1]`) + loose golden hay wisps (`y=27..30`).
      - Bottom-center/right cylindrical spiral-wound straw roll bale (`bx=17, by=14`).
      - Bottom-left cylindrical spiral-wound straw roll bale (`bx=2, by=13`).
      - Top pyramid cylindrical spiral-wound straw roll bale (`bx=9, by=3`) nestled in the saddle!
      - Stepped pair of twine-tied 3/4 rectangular straw bales on the right (`x=30..43, y=15..28`).
      - Forged 4-tine steel & cedar D-handle pitchfork leaning cleanly against the right side.
    """
    cv = PixelCanvas(48, 32, pal)
    p = pal

    # 1. 2-tone ground contact shadow (`x=3..44, y=27..30`)
    draw_two_tone_shadow_span(
        cv, 4, 43, y_core_top=28, y_core_bot=29, fringe_top=True, fringe_bot=True, right_cast=2
    )

    # 2. Rear/right stepped rectangular twine-tied bale (`x=29..41, y=14..23`)
    _draw_rect_twine_bale(cv, x0=29, y0=14, w=12, h=9)

    # 3. Bottom-center cylindrical spiral roll bale (`bx=18, by=15`, barrel=8, rx=5, ry=6 -> y=13..27)
    _draw_spiral_round_bale(cv, bx=18, by=15, barrel_len=8, face_rx=5, face_ry=6)

    # 4. Bottom-left cylindrical spiral roll bale (`bx=6, by=15`, barrel=8, rx=5, ry=6 -> x=1..19, y=13..27)
    _draw_spiral_round_bale(cv, bx=6, by=15, barrel_len=8, face_rx=5, face_ry=6)

    # 5. Foreground-right twine-tied 3/4 rectangular straw bale (`x=30..43, y=19..28`)
    _draw_rect_twine_bale(cv, x0=30, y0=19, w=14, h=10)

    # 6. Ambient contact shadow saddle before placing the top pyramid roll bale (`x=11..27, y=15..17`)
    sw0 = p.c("straw", 0)
    sw1 = p.c("straw", 1)
    for sx in range(11, 27):
        if cv.is_opaque(sx, 16):
            cv.put(sx, 16, sw1)
        if cv.is_opaque(sx, 17):
            cv.put(sx, 17, sw0)

    # 7. Crown pyramid cylindrical spiral-wound straw roll bale (`bx=11, by=4`, barrel=9, rx=5, ry=6 -> y=1..16)
    _draw_spiral_round_bale(cv, bx=11, by=4, barrel_len=9, face_rx=5, face_ry=6)

    # 8. Leaning 4-tine forged steel & cedar pitchfork (`x=35..46, y=2..28`)
    _draw_leaning_pitchfork(cv)

    # 9. Scattered loose golden hay wisps & stray stalks around base (`y=27..30`)
    y4 = p.c("yellow", 4)
    y5 = p.c("yellow", 5)
    sw3 = p.c("straw", 3)
    sw5 = p.c("straw", 5)
    straw_wisps = [
        (2, 27, sw5), (3, 28, y4), (4, 28, sw3),
        (14, 29, y5), (15, 29, sw5), (16, 30, sw3),
        (27, 29, sw5), (28, 28, y4), (29, 29, sw3),
        (35, 29, y5), (36, 29, y4), (43, 28, sw5), (44, 29, y4), (45, 29, sw3),
    ]
    for wx, wy, wcol in straw_wisps:
        cv.put(wx, wy, wcol)

    return cv


# =============================================================================
# Programmatic Self-Verification (Seamless Edges + Locked Palette + Binary Alpha)
# =============================================================================


@dataclass(frozen=True)
class BuiltSpriteSpec:
    filename: str
    expected_w: int
    expected_h: int
    urban_class: str | None
    seamless_h: bool = False
    seamless_v: bool = False


SPRITE_MANIFEST: tuple[BuiltSpriteSpec, ...] = (
    BuiltSpriteSpec("fm-fence-wood-h.png", 64, 32, None, seamless_h=True),
    BuiltSpriteSpec("fm-fence-wood-gate.png", 64, 32, None),
    BuiltSpriteSpec("fm-fence-wood-v.png", 16, 64, None, seamless_v=True),
    BuiltSpriteSpec("fm-veh-farm-tractor.png", 64, 32, "car-side"),
    BuiltSpriteSpec("fm-veh-harvest-pickup.png", 80, 32, "truck-side"),
    BuiltSpriteSpec("fm-prop-hay-bale-stack.png", 48, 32, None),
)


def assert_seamless_invariants(
    built: dict[str, PixelCanvas],
) -> None:
    """Verify mathematical edge-to-edge seamlessness on fences and gate-to-fence rail alignment."""
    fence_h = built["fm-fence-wood-h.png"]
    gate = built["fm-fence-wood-gate.png"]
    fence_v = built["fm-fence-wood-v.png"]

    # 1. `fm-fence-wood-h.png`: rails `y=14..18` and `y=21..25` must be opaque at `x=0` & `x=63`
    for ry in (*range(14, 19), *range(21, 26)):
        if not fence_h.is_opaque(0, ry) or not fence_h.is_opaque(63, ry):
            raise AssertionError(f"fm-fence-wood-h.png gap at rail row y={ry} on x=0 or x=63")
        if not gate.is_opaque(0, ry) or not gate.is_opaque(63, ry):
            raise AssertionError(f"fm-fence-wood-gate.png fails rail alignment at y={ry} on x=0 or x=63")

    # 2. `fm-fence-wood-v.png`: rail columns `x=5..10` must be opaque at `y=0` & `y=63`
    for rx in range(5, 11):
        if not fence_v.is_opaque(rx, 0) or not fence_v.is_opaque(rx, 63):
            raise AssertionError(f"fm-fence-wood-v.png vertical gap at x={rx} on y=0 or y=63")


def assert_canvas_clean(name: str, cv: PixelCanvas, spec: BuiltSpriteSpec, pal: FablePalette) -> None:
    """Verify dimensions, non-empty opacity, zero palette violations, zero alpha violations, zero #000000."""
    if (cv.w, cv.h) != (spec.expected_w, spec.expected_h):
        raise AssertionError(f"{name}: expected {spec.expected_w}x{spec.expected_h}, got {cv.w}x{cv.h}")

    opaque = 0
    for y in range(cv.h):
        for x in range(cv.w):
            r, g, b, a = cv.px[y][x]
            if a not in (0, 255):
                raise AssertionError(f"{name}: alpha violation a={a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"{name}: pure black #000000 at ({x}, {y})")
                if (r, g, b) not in pal.allowed_rgb:
                    raise AssertionError(f"{name}: palette violation {(r, g, b)} at ({x}, {y})")
    if opaque == 0:
        raise AssertionError(f"{name}: empty sprite")


def generate_all(out_dir: Path, palette_path: Path, emit_x4: bool = False) -> list[Path]:
    """Generate all 6 Gold Standard G06 PNGs, run strict assertions, and write to `out_dir`."""
    pal = FablePalette(palette_path)
    builders = {
        "fm-fence-wood-h.png": build_fm_fence_wood_h,
        "fm-fence-wood-gate.png": build_fm_fence_wood_gate,
        "fm-fence-wood-v.png": build_fm_fence_wood_v,
        "fm-veh-farm-tractor.png": build_fm_veh_farm_tractor,
        "fm-veh-harvest-pickup.png": build_fm_veh_harvest_pickup,
        "fm-prop-hay-bale-stack.png": build_fm_prop_hay_bale_stack,
    }

    built: dict[str, PixelCanvas] = {}
    for spec in SPRITE_MANIFEST:
        cv = builders[spec.filename](pal)
        assert_canvas_clean(spec.filename, cv, spec, pal)
        built[spec.filename] = cv

    assert_seamless_invariants(built)

    written: list[Path] = []
    out_dir.mkdir(parents=True, exist_ok=True)
    for spec in SPRITE_MANIFEST:
        dst = out_dir / spec.filename
        built[spec.filename].save(dst, also_x4=emit_x4)
        written.append(dst)
        print(f"[G06] Wrote {dst} ({spec.expected_w}x{spec.expected_h})")
    return written


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate Gold Standard G06 farm-valley fences, vehicles & hay sprites (6 PNGs)."
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Destination directory for generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=DEFAULT_PALETTE_PATH,
        help="Path to locked farm-valley.json palette",
    )
    parser.add_argument(
        "--x4",
        action="store_true",
        help="Also write nearest-neighbor 4x preview PNGs (*-x4.png)",
    )
    args = parser.parse_args()
    generate_all(args.out_dir, args.palette, emit_x4=args.x4)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
