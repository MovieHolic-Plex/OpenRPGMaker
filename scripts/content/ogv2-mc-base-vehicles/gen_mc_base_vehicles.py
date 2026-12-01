#!/usr/bin/env python3
"""Generate all 191 unified 3/4 top-down `mc-veh-*` vehicle sprites for Modern City.

Reads the exact 191 `mc-veh-*` `structureKits` and `(width, height)` from
`src/assets/modernCityTileset.json` and writes crisp, palette-locked 3/4 pixel-art PNGs to
`tiledata/modern-city/ogv2-mc-base-vehicles/pieces/<kit_id>.png`, plus a 2x visual QA sheet
at `.cache/ogv2-mc-base-vehicles/qa_mc_base_34.png`.

Strict guarantees:
  - 100% locked to `harness/object-gen-v2/palettes/fable-city.json` (`pv=0`)
  - Strict binary alpha (`av=0`: alpha in {0, 255})
  - Zero `#000000` pixels (`pure_black=0`; darkest darks use `kuro[0]`, `ink[0]`, `navy[0]`)
  - Zero ASCII letters inside sprites
  - True top-left (NW) directional lighting across ALL 4 directions (Right, Left, South front, North back)
"""
from __future__ import annotations

import json
import sys
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import SpriteReport, load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
TS_PATH = ROOT / "src" / "assets" / "modernCityTileset.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-mc-base-vehicles" / "pieces"
QA_PATH = ROOT / ".cache" / "ogv2-mc-base-vehicles" / "qa_mc_base_34.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)
TILE = 16


# ===========================================================================
# Palette Bank & 7 Automotive Body Color Ramps
# ===========================================================================

class PaletteBank:
    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            cols: list[RGBA] = []
            for hx in hex_list:
                h = hx.lstrip("#")
                rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
                assert rgb != (0, 0, 0), f"Pure black in {name}"
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = cols

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


PB = PaletteBank(PALETTE_PATH)
ALLOWED_RGB = load_palette(PALETTE_PATH)


@dataclass(frozen=True)
class PaintRamp:
    name: str
    outline: RGBA
    deep: RGBA
    dark: RGBA
    mid: RGBA
    light: RGBA
    bright: RGBA
    spec: RGBA


PAINT_RAMPS: dict[str, PaintRamp] = {
    "default": PaintRamp(
        name="default",
        outline=PB.c("kuro", 0),
        deep=PB.c("steel", 1),
        dark=PB.c("kawara", 3),
        mid=PB.c("kawara", 5),
        light=PB.c("kawara", 6),
        bright=PB.c("steel", 6),
        spec=PB.c("white", 6),
    ),
    "black": PaintRamp(
        name="black",
        outline=PB.c("kuro", 0),
        deep=PB.c("ink", 0),
        dark=PB.c("kuro", 1),
        mid=PB.c("kuro", 2),
        light=PB.c("kuro", 3),
        bright=PB.c("kuro", 4),
        spec=PB.c("kawara", 5),
    ),
    "navy": PaintRamp(
        name="navy",
        outline=PB.c("navy", 0),
        deep=PB.c("navy", 1),
        dark=PB.c("navy", 2),
        mid=PB.c("blue", 2),
        light=PB.c("blue", 3),
        bright=PB.c("blue", 4),
        spec=PB.c("blue", 5),
    ),
    "red": PaintRamp(
        name="red",
        outline=PB.c("maple", 0),
        deep=PB.c("red", 1),
        dark=PB.c("red", 2),
        mid=PB.c("red", 3),
        light=PB.c("red", 4),
        bright=PB.c("red", 5),
        spec=PB.c("pink", 5),
    ),
    "white": PaintRamp(
        name="white",
        outline=PB.c("kuro", 0),
        deep=PB.c("coolwhite", 1),
        dark=PB.c("coolwhite", 2),
        mid=PB.c("coolwhite", 4),
        light=PB.c("coolwhite", 5),
        bright=PB.c("white", 5),
        spec=PB.c("white", 6),
    ),
    "beige": PaintRamp(
        name="beige",
        outline=PB.c("stone", 0),
        deep=PB.c("stone", 2),
        dark=PB.c("kinari", 1),
        mid=PB.c("kinari", 2),
        light=PB.c("kinari", 3),
        bright=PB.c("stone", 6),
        spec=PB.c("kinari", 5),
    ),
    "green": PaintRamp(
        name="green",
        outline=PB.c("green", 0),
        deep=PB.c("midori", 1),
        dark=PB.c("green", 1),
        mid=PB.c("green", 2),
        light=PB.c("green", 3),
        bright=PB.c("green", 4),
        spec=PB.c("teal", 5),
    ),
}


# ===========================================================================
# Canvas & Directional SideCanvas (Flips Geometry, Preserves NW Sun Lighting!)
# ===========================================================================

class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = col

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)


class SideCanvas(Canvas):
    """Canonical longitudinal coordinate `u` (`0`=tail .. `w-1`=nose) -> screen `x`.

    Geometry flips cleanly via `sx(u)` when `facing_right=False`, while all screen-space
    lighting helpers (shadows, bevels, glass sky glints, wheel highlights) stay strictly
    anchored to top-left (NW) directional sunlight!
    """

    def __init__(self, w: int, h: int, facing_right: bool) -> None:
        super().__init__(w, h)
        self.facing_right = facing_right

    def sx(self, u: int) -> int:
        return u if self.facing_right else (self.w - 1 - u)

    def uspan(self, u0: int, u1: int) -> tuple[int, int]:
        a, b = self.sx(u0), self.sx(u1)
        return (a, b) if a <= b else (b, a)

    def uset(self, u: int, y: int, col: RGBA) -> None:
        self.set(self.sx(u), y, col)

    def uhline(self, u0: int, u1: int, y: int, col: RGBA) -> None:
        lx, rx = self.uspan(u0, u1)
        self.hline(lx, rx, y, col)

    def uvline(self, u: int, y0: int, y1: int, col: RGBA) -> None:
        self.vline(self.sx(u), y0, y1, col)

    def urect(self, u0: int, y0: int, u1: int, y1: int, col: RGBA) -> None:
        lx, rx = self.uspan(u0, u1)
        self.rect(lx, y0, rx, y1, col)

    def uframe(self, u0: int, y0: int, u1: int, y1: int, col: RGBA) -> None:
        lx, rx = self.uspan(u0, u1)
        self.frame(lx, y0, rx, y1, col)


# ===========================================================================
# Shared NW-Lit Shadow, Wheel, Glass & Sculpted Automotive Cabin Primitives
# ===========================================================================

def draw_side_shadow(cv: SideCanvas, u0: int, u1: int, y_top: int, y_bot: int) -> None:
    """Two-step `asphalt[0..1]` contact & cast shadow ALWAYS shifted +1..+2px bottom-right."""
    lx, rx = cv.uspan(u0, u1)
    cv.hline(lx + 2, rx, y_top, PB.c("asphalt", 1))
    cv.rect(lx + 1, y_top + 1, rx + 1, y_bot - 1, PB.c("asphalt", 0))
    cv.set(lx, y_top + 2, PB.c("asphalt", 1))
    cv.vline(rx + 2, y_top + 1, y_bot - 1, PB.c("asphalt", 1))
    cv.hline(lx + 2, rx + 1, y_bot, PB.c("asphalt", 1))


def draw_vert_shadow(cv: Canvas, x_left: int, x_right: int, y_top: int, y_bot_tire: int) -> None:
    """Right (+2px) and bottom (+1px) 2-step `asphalt[0..1]` shadow for vertical 3x3 cars."""
    for y in range(y_top, y_bot_tire + 1):
        cv.set(x_right + 1, y, PB.c("asphalt", 0))
        if y >= y_top + 2:
            cv.set(x_right + 2, y, PB.c("asphalt", 1))
    cv.hline(x_left + 1, x_right + 1, y_bot_tire, PB.c("asphalt", 0))
    cv.hline(x_left + 2, x_right + 2, y_bot_tire + 1, PB.c("asphalt", 1))


def draw_car_wheel_8px(
    cv: SideCanvas,
    cu: int,
    y_top: int,
    *,
    rim_style: str = "alloy5",
    arch_mode: str = "painted",
    pr: PaintRamp | None = None,
) -> None:
    """Crisp 8x8 tire (`y_top .. y_top+7`) + 4x4 alloy rim with screen-space NW lighting."""
    cx = cv.sx(cu)
    x0 = cx - 3 if cv.facing_right else cx - 4
    if arch_mode == "suv":
        cv.hline(x0 - 1, x0 + 8, y_top - 2, PB.c("asphalt", 2))
        cv.hline(x0 - 2, x0 + 9, y_top - 1, PB.c("asphalt", 1))
        cv.hline(x0 - 1, x0 + 8, y_top - 1, PB.c("kuro", 0))
        for wy in range(y_top, y_top + 4):
            cv.set(x0 - 2, wy, PB.c("asphalt", 1))
            cv.set(x0 - 1, wy, PB.c("kuro", 0))
            cv.set(x0 + 8, wy, PB.c("kuro", 0))
            cv.set(x0 + 9, wy, PB.c("asphalt", 0))
    else:
        lip_lt = pr.bright if pr is not None else PB.c("steel", 5)
        lip_dk = pr.dark if pr is not None else PB.c("steel", 3)
        cv.hline(x0, x0 + 7, y_top - 2, lip_lt)
        cv.set(x0 - 1, y_top - 1, lip_lt)
        cv.set(x0 + 8, y_top - 1, lip_dk)
        cv.hline(x0, x0 + 7, y_top - 1, PB.c("kuro", 0))
        for wy in range(y_top, y_top + 4):
            cv.set(x0 - 1, wy, PB.c("kuro", 0))
            cv.set(x0 + 8, wy, PB.c("kuro", 0))

    spans = {
        0: (x0 + 2, x0 + 5),
        1: (x0 + 1, x0 + 6),
        2: (x0, x0 + 7),
        3: (x0, x0 + 7),
        4: (x0, x0 + 7),
        5: (x0, x0 + 7),
        6: (x0 + 1, x0 + 6),
        7: (x0 + 2, x0 + 5),
    }
    for dy, (lx, rx) in spans.items():
        wy = y_top + dy
        for wx in range(lx, rx + 1):
            if dy <= 1 and wx <= x0 + 4:
                cv.set(wx, wy, PB.c("kuro", 2))
            elif dy == 2 and wx == lx + 1:
                cv.set(wx, wy, PB.c("kuro", 2))
            elif dy >= 6 or wx in (lx, rx):
                cv.set(wx, wy, PB.c("kuro", 0))
            else:
                cv.set(wx, wy, PB.c("kuro", 1))

    if rim_style == "turbine":
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("kuro", 2), PB.c("white", 5), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 1), PB.c("steel", 4)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 5), PB.c("steel", 2)),
        ]
    elif rim_style == "sport_dark":
        rim = [
            (PB.c("steel", 5), PB.c("steel", 3), PB.c("steel", 4), PB.c("kuro", 2)),
            (PB.c("steel", 4), PB.c("red", 4), PB.c("steel", 5), PB.c("kuro", 2)),
            (PB.c("steel", 3), PB.c("steel", 5), PB.c("kuro", 1), PB.c("steel", 2)),
            (PB.c("kuro", 2), PB.c("steel", 3), PB.c("kuro", 2), PB.c("kuro", 1)),
        ]
    elif rim_style == "dish":
        rim = [
            (PB.c("white", 6), PB.c("coolwhite", 5), PB.c("steel", 6), PB.c("steel", 4)),
            (PB.c("coolwhite", 5), PB.c("steel", 6), PB.c("steel", 5), PB.c("steel", 4)),
            (PB.c("steel", 6), PB.c("steel", 5), PB.c("kuro", 2), PB.c("steel", 3)),
            (PB.c("steel", 4), PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 2)),
        ]
    else:
        rim = [
            (PB.c("white", 6), PB.c("steel", 5), PB.c("steel", 5), PB.c("steel", 4)),
            (PB.c("steel", 5), PB.c("steel", 6), PB.c("kuro", 2), PB.c("steel", 3)),
            (PB.c("steel", 5), PB.c("kuro", 2), PB.c("steel", 4), PB.c("steel", 3)),
            (PB.c("steel", 4), PB.c("steel", 3), PB.c("steel", 3), PB.c("steel", 2)),
        ]
    for dy, row in enumerate(rim):
        for dx, col in enumerate(row):
            cv.set(x0 + 2 + dx, y_top + 2 + dy, col)


def draw_heavy_wheel_9px(
    cv: SideCanvas,
    cu: int,
    y_top: int = 35,
    *,
    style: str = "truck",
    dual: bool = False,
    arch_lt: RGBA | None = None,
    arch_dk: RGBA | None = None,
) -> None:
    """Crisp 9x9 commercial/bus/fire wheel (`cx-4..cx+4, y_top..y_top+8`, ground at `y_top+8=43`)."""
    cx = cv.sx(cu)
    lt = arch_lt if arch_lt is not None else PB.c("steel", 5)
    dk = arch_dk if arch_dk is not None else PB.c("steel", 2)
    cv.hline(cx - 4, cx + 4, y_top - 1, lt)
    cv.vline(cx - 5, y_top, y_top + 4, lt)
    cv.vline(cx + 5, y_top, y_top + 4, dk)
    if dual:
        cv.vline(cx - 5, y_top + 2, y_top + 6, PB.c("kuro", 1))
    for dy in range(9):
        for dx in range(-4, 5):
            r2 = dx * dx + (dy - 4) * (dy - 4)
            if r2 > 18:
                continue
            wx, wy = cx + dx, y_top + dy
            if r2 >= 10:
                if dy <= 2 and dx <= 0:
                    col = PB.c("kuro", 2)
                elif dy >= 6 or r2 >= 15:
                    col = PB.c("kuro", 0)
                else:
                    col = PB.c("kuro", 1)
            elif r2 >= 4:
                if dual and abs(dx) + abs(dy - 4) == 2:
                    col = PB.c("kuro", 1)
                else:
                    col = PB.c("steel", 6 if (dx <= 0 and dy <= 4) else (5 if (dx + dy) % 2 == 0 else 3))
            else:
                if style == "fire":
                    col = PB.c("red", 4) if (dx == 0 and dy == 4) else PB.c("steel", 5)
                elif dual:
                    col = PB.c("steel", 5) if (dx <= 0 and dy <= 4) else PB.c("kuro", 2)
                else:
                    col = PB.c("white", 6) if (dx <= 0 and dy <= 4) else PB.c("kuro", 1)
            cv.set(wx, wy, col)


def paint_side_glass(
    cv: SideCanvas,
    u0: int,
    u1: int,
    y0: int,
    y1: int,
    *,
    headrest_u: tuple[int, ...] = (),
    lace_cover: bool = False,
    frosted_y: int | None = None,
) -> None:
    """Paint dark-tinted automotive side window with NW (`\\`) sky reflections & interior headrests."""
    lx, rx = cv.uspan(u0, u1)
    if rx < lx or y1 < y0:
        return
    hr_xs = {cv.sx(hu) for hu in headrest_u}
    gleam_x = lx + max(1, (rx - lx) // 4)
    gleam_x2 = lx + max(4, (rx - lx) * 2 // 3)
    for y in range(y0, y1 + 1):
        dy = y - y0
        for x in range(lx, rx + 1):
            if y == y0:
                col = PB.c("glass", 2)
            elif y == y1:
                col = PB.c("navy", 0)
            else:
                col = PB.c("glass", 1 if dy <= 1 else 0)

            for hx in hr_xs:
                if abs(x - hx) <= 1 and y1 - y in (1, 2):
                    if y == y1 - 2:
                        col = PB.c("white", 6) if lace_cover else PB.c("coolwhite", 3)
                    else:
                        col = PB.c("navy", 2)

            if frosted_y is not None and y == frosted_y:
                col = PB.c("white", 6) if (x % 3 != 0) else PB.c("glass", 6)
            else:
                rel1 = (x - gleam_x) + dy
                rel2 = (x - gleam_x2) + dy
                if rel1 in (0, 1):
                    col = PB.c("glass", 6 if (rel1 == 0 and dy <= 2) else 5)
                elif rel1 == 2:
                    col = PB.c("glass", 3)
                elif (rx - lx) >= 12 and rel2 == 0 and dy <= (y1 - y0 - 1):
                    col = PB.c("glass", 4)
            cv.set(x, y, col)


def paint_roof_plane_side(
    cv: SideCanvas,
    u0: int,
    u1: int,
    y0: int,
    y1: int,
    pr: PaintRamp,
    *,
    sunroof: str = "single",
    roof_rails: bool = False,
    taper_ends: bool = False,
) -> None:
    """Paint sculpted cylindrical 3/4 roof top plane (`y0..y1`) with NW lighting + sunroof/ribs."""
    h = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        dy = y - y0
        if taper_ends:
            # Smooth automotive roof flare from far edge `y0` out to near cant-rail `y1`!
            flare = (h - 1 - dy + 1) // 2
            ua, ub = u0 + flare, u1 - flare
        else:
            taper = 2 if dy == 0 else (1 if dy == 1 else 0)
            ua, ub = u0 + taper, u1 - taper
        lx, rx = cv.uspan(ua, ub)
        span = max(1, rx - lx)
        for x in range(lx, rx + 1):
            if dy == 0:
                col = pr.deep if x < lx + span // 2 else pr.outline
            elif x == lx:
                col = pr.mid
            elif x == rx:
                col = pr.outline
            elif dy == 1:
                col = pr.spec if x < lx + (span * 2) // 3 else pr.bright
            elif dy == h - 1:
                col = pr.spec if x < lx + (span * 3) // 4 else pr.bright
            elif dy == h - 2:
                col = pr.bright if x < lx + span // 2 else pr.light
            else:
                frac = (x - lx) / span
                if sunroof == "ribs" and dy in (h // 3, (h * 2) // 3):
                    col = pr.mid if frac < 0.6 else pr.dark
                elif frac < 0.35 and dy <= h // 2:
                    col = pr.bright
                elif frac < 0.72:
                    col = pr.light
                else:
                    col = pr.mid
            cv.set(x, y, col)

    lx, rx = cv.uspan(u0, u1)
    sy0 = y0 + 2
    sy1 = max(sy0 + 2, y1 - 2)
    if sunroof == "single" and (rx - lx) >= 18:
        su0 = u0 + (u1 - u0) * 2 // 5
        su1 = u0 + (u1 - u0) * 4 // 5 - (2 if taper_ends else 0)
        slx, srx = cv.uspan(su0, su1)
        if srx - slx >= 5:
            cv.frame(slx, sy0, srx, sy1, PB.c("kuro", 0))
            for y in range(sy0 + 1, sy1):
                for x in range(slx + 1, srx):
                    rel = (x - slx) + (y - sy0)
                    col = PB.c("glass", 5 if rel == 3 else (3 if rel == 4 else (1 if y == sy0 + 1 else 0)))
                    cv.set(x, y, col)
    elif sunroof == "panoramic" and (rx - lx) >= 22:
        su0 = u0 + 6
        su1 = u1 - 6
        slx, srx = cv.uspan(su0, su1)
        mid_x = (slx + srx) // 2
        if srx - slx >= 8:
            cv.frame(slx, sy0, srx, sy1, PB.c("kuro", 0))
            for y in range(sy0 + 1, sy1):
                for x in range(slx + 1, srx):
                    if x == mid_x:
                        col = PB.c("kuro", 1)
                    else:
                        rel = ((x - slx) % 9) + (y - sy0)
                        col = PB.c("glass", 5 if rel == 3 else (3 if rel == 4 else 0))
                    cv.set(x, y, col)

    if roof_rails:
        rlx, rrx = cv.uspan(u0 + 4, u1 - 4)
        for rx_pos in range(rlx, rrx + 1):
            mount = (rx_pos - rlx) in (1, (rrx - rlx) // 2, rrx - rlx - 1)
            cv.set(rx_pos, y0 + 1, PB.c("kuro", 1) if mount else PB.c("white", 6))
            cv.set(rx_pos, y1 - 1, PB.c("steel", 3) if mount else PB.c("steel", 6))


def paint_car_greenhouse(
    cv: SideCanvas,
    *,
    r0: int,
    r1: int,
    c_base: int,
    a_base: int,
    y_roof_top: int,
    y_roof_bot: int,
    y_belt: int,
    pr: PaintRamp,
    sunroof: str = "single",
    roof_rails: bool = False,
    wagon: bool = False,
    sport_coupe: bool = False,
    chrome_frame: bool = False,
    lace_cover: bool = False,
    partition_bar: bool = False,
    vacant_led: bool = False,
) -> None:
    """Integrated 3/4 passenger-car cabin: flared roof + raked 3/4 front/rear windshields + pillars!"""
    # 1. Flared 3/4 roof top plane (`y_roof_top .. y_roof_bot`)
    paint_roof_plane_side(
        cv, r0, r1, y_roof_top, y_roof_bot, pr,
        sunroof=sunroof, roof_rails=roof_rails, taper_ends=not wagon,
    )

    # 2. Raked 3/4 Front Windshield (`y = y_roof_top+1 .. y_belt-1`) wrapping ahead of A-pillar!
    h_roof = y_roof_bot - y_roof_top + 1
    h_win = y_belt - (y_roof_bot + 1)
    total_dy = max(1, y_belt - (y_roof_top + 1))
    for y in range(y_roof_top + 1, y_belt):
        dy = y - (y_roof_top + 1)
        if y <= y_roof_bot:
            flare = (h_roof - 1 - (y - y_roof_top) + 1) // 2 if not wagon else 1
            u_a_in = r1 - flare
        else:
            t_side = (y - (y_roof_bot + 1)) / max(1, h_win)
            u_a_in = round(r1 + (a_base - 4 - r1) * t_side)
        u_ws_out = round((r1 - (h_roof // 2) + 2) + (a_base - (r1 - (h_roof // 2) + 2)) * (dy / total_dy))
        if u_ws_out < u_a_in + 2:
            u_ws_out = u_a_in + 2
        # Painted A-pillar (2px wide: `u_a_in-1 .. u_a_in`) + 3/4 windshield glass (`u_a_in+1 .. u_ws_out-1`)
        cv.uset(u_a_in - 1, y, PB.c("steel", 6) if chrome_frame else pr.bright)
        cv.uset(u_a_in, y, pr.mid)
        if u_ws_out > u_a_in + 1:
            wlx, wrx = cv.uspan(u_a_in + 1, u_ws_out - 1)
            for x in range(wlx, wrx + 1):
                gleam = (x - wlx) + (dy % 4)
                cv.set(x, y, PB.c("glass", 6 if gleam == 1 else (4 if gleam == 2 else 2)))
        cv.uset(u_ws_out, y, PB.c("kuro", 0))

    # 3. Raked C-Pillar (or D-Pillar on wagon) & 3/4 Rear Backlight Sliver
    for y in range(y_roof_top + 1, y_belt):
        dy = y - (y_roof_top + 1)
        if wagon:
            u_c_in = r0 + 1
            u_rw_out = max(c_base, r0 - (dy // 3))
        else:
            if y <= y_roof_bot:
                flare = (h_roof - 1 - (y - y_roof_top) + 1) // 2
                u_c_in = r0 + flare
            else:
                t_side = (y - (y_roof_bot + 1)) / max(1, h_win)
                u_c_in = round(r0 - (r0 - (c_base + 4)) * t_side)
            u_rw_out = round((r0 + (h_roof // 2) - 2) - ((r0 + (h_roof // 2) - 2) - c_base) * (dy / total_dy))
            if u_rw_out > u_c_in - 2:
                u_rw_out = u_c_in - 2
        # Sculpted C-pillar (`u_c_in .. u_c_in+2`) + rear glass peek (`u_rw_out+1 .. u_c_in-1`)
        cv.uset(u_c_in + 1, y, PB.c("steel", 5) if chrome_frame else pr.light)
        cv.uset(u_c_in, y, pr.mid)
        if u_c_in - 1 > u_rw_out:
            cv.uhline(u_rw_out + 1, u_c_in - 1, y, PB.c("glass", 3 if dy <= total_dy // 2 else 1))
        cv.uset(u_rw_out, y, pr.dark if y > y_roof_bot else PB.c("kuro", 0))

    # 4. Side Cabin Windows (`y = y_roof_bot+1 .. y_belt`) with raked ends!
    wy0 = y_roof_bot + 1
    wy1 = y_belt - 1
    w_u0 = (r0 + 2) if wagon else (c_base + 5)
    w_u1 = a_base - 5
    # Fill raked window frame trapezoid first
    for y in range(wy0, y_belt + 1):
        t_side = (y - wy0) / max(1, y_belt - wy0)
        u_l = (r0 + 1) if wagon else round(r0 - (r0 - (c_base + 3)) * t_side)
        u_r = round(r1 + ((a_base - 3) - r1) * t_side)
        cv.uhline(u_l, u_r, y, PB.c("kuro", 0))
    if chrome_frame:
        cv.uhline(r0, r1, wy0, PB.c("steel", 6))

    if wagon and wy1 >= wy0:
        b1 = w_u0 + (w_u1 - w_u0) // 3
        b2 = w_u0 + (w_u1 - w_u0) * 2 // 3
        paint_side_glass(cv, w_u0, b1 - 1, wy0, wy1)
        paint_side_glass(cv, b1 + 2, b2 - 1, wy0, wy1, headrest_u=(b1 + 5,))
        paint_side_glass(cv, b2 + 2, w_u1, wy0, wy1, headrest_u=(b2 + 5,))
    elif sport_coupe and wy1 >= wy0:
        mid_u = w_u0 + 7
        paint_side_glass(cv, w_u0, mid_u - 1, wy0, wy1)
        paint_side_glass(cv, mid_u + 2, w_u1, wy0, wy1, headrest_u=(mid_u + 6,))
    elif wy1 >= wy0:
        mid_u = (w_u0 + w_u1) // 2
        paint_side_glass(cv, w_u0, mid_u - 1, wy0, wy1, headrest_u=(w_u0 + 4,), lace_cover=lace_cover)
        paint_side_glass(cv, mid_u + 2, w_u1, wy0, wy1, headrest_u=(mid_u + 5,), lace_cover=lace_cover)
        if partition_bar:
            cv.uvline(mid_u - 1, wy0, wy1, PB.c("steel", 4))
        if vacant_led:
            cv.uset(w_u1 - 1, wy1, PB.c("green", 4))

    # Beltline trim (`y_belt`) & sculpted A-pillar side mirror
    belt_col = PB.c("steel", 6) if (chrome_frame or lace_cover) else (PB.c("kuro", 1) if sport_coupe else PB.c("steel", 5))
    cv.uhline(c_base + 3 if not wagon else r0 + 1, a_base - 3, y_belt, belt_col)
    mlx, mrx = cv.uspan(a_base - 6, a_base - 3)
    cv.hline(mlx, mrx, y_belt - 1, pr.spec)
    cv.hline(mlx, mrx, y_belt, pr.dark)
    cv.set(mrx if cv.facing_right else mlx, y_belt - 1, PB.c("orange", 4))


def paint_hood_or_trunk_plane(
    cv: SideCanvas,
    u0: int,
    u1: int,
    y0: int,
    y1: int,
    pr: PaintRamp,
    *,
    is_hood: bool = True,
    sport_vents: bool = False,
) -> None:
    """Paint 5-6px 3/4 foreshortened hood or trunk top plane (`y0..y1`) with power-dome crease!"""
    h = y1 - y0 + 1
    for y in range(y0, y1 + 1):
        dy = y - y0
        tip_taper = 2 if dy == 0 else (1 if dy == 1 else 0)
        ua = u0 + (0 if is_hood else tip_taper)
        ub = u1 - (tip_taper if is_hood else 0)
        lx, rx = cv.uspan(ua, ub)
        span = max(1, rx - lx)
        for x in range(lx, rx + 1):
            if dy == 0:
                col = pr.deep if x < lx + span // 2 else pr.outline
            elif x in (lx, rx):
                col = pr.dark if x == lx else pr.outline
            elif dy == h - 1:
                col = pr.spec if x < lx + (span * 3) // 4 else pr.bright
            elif dy == 1:
                col = pr.bright if x < lx + (span * 2) // 3 else pr.light
            elif dy == h // 2:
                col = pr.bright if x < lx + span // 2 else pr.mid
            else:
                col = pr.light if x < lx + (span * 2) // 3 else pr.mid
            cv.set(x, y, col)

    if sport_vents and is_hood and h >= 5:
        vu0 = u0 + (u1 - u0) // 3
        vlx, vrx = cv.uspan(vu0, vu0 + 4)
        cv.hline(vlx, vrx, y0 + 2, PB.c("kuro", 1))
        cv.hline(vlx, vrx, y0 + 3, pr.dark)


# ===========================================================================
# 1. `5x3` (`80x48`) Sedans (`sedan-a..e`, `car2-b`, `taxi-a`)
# ===========================================================================

def build_sedan_5x3(style: str, color_name: str, facing_right: bool) -> Image.Image:
    """Unified 80x48 (5x3) 3/4 passenger car (`sedan-a..e`, `car2-b`, `taxi-a`)."""
    cv = SideCanvas(80, 48, facing_right)
    pr = PAINT_RAMPS[color_name]

    is_taxi = style == "taxi-a"
    if is_taxi:
        pr = PaintRamp(
            name="taxi_amber",
            outline=PB.c("kuro", 0),
            deep=PB.c("orange", 1),
            dark=PB.c("yellow", 2),
            mid=PB.c("yellow", 3),
            light=PB.c("yellow", 4),
            bright=PB.c("yellow", 5),
            spec=PB.c("white", 6),
        )

    cfg = {
        "a":      dict(u_tail=6, u_nose=73, r0=21, r1=49, y_r0=13, c_base=14, a_base=59, sun="single",    rim="alloy5",     wagon=False, fast=False, sport=False),
        "b":      dict(u_tail=4, u_nose=75, r0=18, r1=51, y_r0=12, c_base=12, a_base=60, sun="panoramic", rim="turbine",    wagon=False, fast=False, sport=False),
        "c":      dict(u_tail=5, u_nose=74, r0=19, r1=48, y_r0=14, c_base=9,  a_base=59, sun="single",    rim="turbine",    wagon=False, fast=True,  sport=False),
        "d":      dict(u_tail=7, u_nose=72, r0=22, r1=47, y_r0=14, c_base=12, a_base=58, sun="ribs",      rim="sport_dark", wagon=False, fast=True,  sport=True),
        "e":      dict(u_tail=6, u_nose=73, r0=10, r1=50, y_r0=12, c_base=7,  a_base=59, sun="panoramic", rim="alloy5",     wagon=True,  fast=False, sport=False),
        "car2-b": dict(u_tail=5, u_nose=74, r0=19, r1=50, y_r0=13, c_base=13, a_base=59, sun="ribs",      rim="dish",       wagon=False, fast=False, sport=False),
        "taxi-a": dict(u_tail=5, u_nose=74, r0=20, r1=50, y_r0=13, c_base=13, a_base=59, sun="ribs",      rim="alloy5",     wagon=False, fast=False, sport=False),
    }[style]

    u_tail = int(cfg["u_tail"])
    u_nose = int(cfg["u_nose"])
    r0 = int(cfg["r0"])
    r1 = int(cfg["r1"])
    y_r0 = int(cfg["y_r0"])
    c_base = int(cfg["c_base"])
    a_base = int(cfg["a_base"])

    # 1. Grounded road contact shadow (`y=42..45`)
    draw_side_shadow(cv, u_tail, u_nose, 42, 45)

    # 2. 6px 3/4 Trunk (`y=23..28`) & 6px 3/4 Hood (`y=23..28`)
    if not cfg["wagon"]:
        paint_hood_or_trunk_plane(cv, u_tail, c_base + 3, 23, 28, pr, is_hood=False)
    paint_hood_or_trunk_plane(
        cv, a_base - 3, u_nose, 23, 28, pr, is_hood=True, sport_vents=bool(cfg["sport"])
    )

    # 3. Integrated 3/4 Cabin Greenhouse + 10px Roof (`y=y_r0..22`) + Raked Windshields (`y=14..28`)
    paint_car_greenhouse(
        cv,
        r0=r0,
        r1=r1,
        c_base=c_base,
        a_base=a_base,
        y_roof_top=y_r0,
        y_roof_bot=22,
        y_belt=28,
        pr=pr,
        sunroof=str(cfg["sun"]),
        roof_rails=bool(cfg["wagon"]),
        wagon=bool(cfg["wagon"]),
        sport_coupe=bool(cfg["sport"]),
        chrome_frame=(style == "b"),
        vacant_led=is_taxi,
    )

    # Shark-fin GPS antenna on rear roof
    ant_u = r0 + 5
    cv.uset(ant_u, y_r0 - 1, pr.bright)
    cv.uhline(ant_u - 1, ant_u + 1, y_r0, pr.mid)

    # 3D Glowing Rooftop Taxi Lantern on `taxi-a` (`y=9..14`)
    if is_taxi:
        tlx, trx = cv.uspan(32, 41)
        cv.rect(tlx + 1, 11, trx + 1, 15, pr.dark)
        cv.hline(tlx, trx, 14, PB.c("kuro", 1))
        cv.frame(tlx, 9, trx, 13, PB.c("kuro", 0))
        cv.hline(tlx + 1, trx - 1, 9, PB.c("white", 6))
        cv.rect(tlx + 1, 10, trx - 1, 12, PB.c("yellow", 5))
        cv.hline(tlx + 2, trx - 2, 11, PB.c("orange", 4))
        cv.vline(trx - 1, 10, 12, PB.c("yellow", 3))

    if cfg["sport"]:
        cv.uvline(u_tail + 2, 20, 23, PB.c("kuro", 1))
        cv.uhline(u_tail, u_tail + 4, 20, PB.c("kuro", 3))
        cv.uhline(u_tail, u_tail + 4, 21, PB.c("kuro", 0))
    elif cfg["fast"]:
        cv.uhline(u_tail, u_tail + 3, 23, PB.c("kuro", 1))

    # 4. Sculpted Side Doors, Character Crease & Bumpers (`y=29..39`)
    lx_body, rx_body = cv.uspan(u_tail, u_nose)
    for y in range(29, 40):
        for x in range(lx_body, rx_body + 1):
            if x == lx_body:
                col = pr.dark if y <= 36 else pr.outline
            elif x == rx_body or y == 39:
                col = pr.outline
            elif y == 29:
                col = pr.spec if x < lx_body + (rx_body - lx_body) * 3 // 4 else pr.bright
            elif y in (30, 31):
                col = pr.light
            elif y in (32, 33):
                col = pr.mid
            elif y == 34:
                col = pr.dark
            elif y == 35:
                col = pr.bright if (lx_body + 8 <= x <= rx_body - 8) else pr.mid
            elif y in (36, 37):
                col = pr.mid if x < (lx_body + rx_body) // 2 else pr.dark
            else:
                if style == "car2-b":
                    col = PB.c("steel", 5)
                elif cfg["wagon"]:
                    col = PB.c("asphalt", 1)
                else:
                    col = pr.deep
            cv.set(x, y, col)

    if style == "c":
        for dy in range(5):
            su = 28 + dy * 4
            cv.uhline(su, su + 3, 30 + dy, pr.dark)
            cv.uhline(su, su + 3, 31 + dy, pr.bright)

    if is_taxi:
        clx, crx = cv.uspan(u_tail + 8, u_nose - 8)
        for x in range(clx, crx + 1):
            bit = ((x - clx) // 2) % 2 == 0
            cv.set(x, 30, PB.c("kuro", 0) if bit else PB.c("white", 6))
            cv.set(x, 31, PB.c("white", 6) if bit else PB.c("kuro", 0))

    mid_door = (c_base + a_base) // 2
    seams = (c_base + 5, mid_door, a_base - 3) if not cfg["sport"] else (c_base + 9, a_base - 3)
    for su in seams:
        cv.vline(cv.sx(su), 29, 37, pr.deep)
    handle_us = (c_base + 8, mid_door + 4) if not cfg["sport"] else (c_base + 12,)
    for hu in handle_us:
        hlx, hrx = cv.uspan(hu, hu + 3)
        cv.hline(hlx, hrx, 31 if not is_taxi else 32, PB.c("steel", 6))
        cv.hline(hlx + 1, hrx - 1, 32 if not is_taxi else 33, pr.dark)

    # 5. Headlamps, Grille Corner, Plate & Ruby LED Tail-Lamps
    cv.urect(u_tail, 29, u_tail + 4, 32, PB.c("red", 3))
    cv.uhline(u_tail, u_tail + 3, 29, PB.c("red", 5))
    cv.uhline(u_tail + 1, u_tail + 4, 30, PB.c("pink", 4) if style in ("b", "c") else PB.c("red", 5))
    cv.uhline(u_tail, u_tail + 2, 31, PB.c("orange", 3))
    cv.uset(u_tail + 1, 32, PB.c("white", 6))
    cv.urect(u_tail, 37, u_tail + 4, 39, PB.c("kuro", 0))
    cv.uhline(u_tail + 1, u_tail + 3, 38, PB.c("steel", 5))

    cv.urect(u_nose - 5, 29, u_nose, 31, PB.c("kuro", 0))
    cv.uhline(u_nose - 4, u_nose, 29, PB.c("white", 6))
    cv.uhline(u_nose - 4, u_nose - 1, 30, PB.c("glass", 6))
    cv.uset(u_nose - 5, 30, PB.c("orange", 4))
    cv.urect(u_nose - 4, 35, u_nose, 38, PB.c("kuro", 0))
    cv.uhline(u_nose - 3, u_nose - 1, 36, PB.c("steel", 5))
    cv.urect(u_nose - 1, 33, u_nose, 34, PB.c("yellow", 4) if is_taxi else PB.c("white", 6))

    # 6. 8x8 Multi-Spoke Wheels (`y=36..43`)
    draw_car_wheel_8px(
        cv, u_tail + 12, 36,
        rim_style=str(cfg["rim"]),
        arch_mode="suv" if cfg["wagon"] else "painted",
        pr=pr,
    )
    draw_car_wheel_8px(
        cv, u_nose - 12, 36,
        rim_style=str(cfg["rim"]),
        arch_mode="suv" if cfg["wagon"] else "painted",
        pr=pr,
    )
    return cv.img


# ===========================================================================
# 2. `5x2` (`80x32`) Low-Roof Cars, Police Cruisers & Tokyo Taxi
# ===========================================================================

def build_lowcar_5x2(kind: str, color_name: str, facing_right: bool) -> Image.Image:
    """Unified 80x32 (5x2) low-roof 3/4 cars (`car2-a`, `car2-c`, `police-a..c`, `taxi-b`)."""
    cv = SideCanvas(80, 32, facing_right)
    is_police = kind.startswith("police-")
    is_taxi_b = kind == "taxi-b"
    is_sport = kind in ("car2-c", "police-b")

    if is_police:
        pr = PAINT_RAMPS["white"]
        pr_dark = PAINT_RAMPS["black"]
    elif is_taxi_b:
        pr = PaintRamp(
            name="tokyo_taxi",
            outline=PB.c("kuro", 0),
            deep=PB.c("navy", 0),
            dark=PB.c("kuro", 1),
            mid=PB.c("navy", 1),
            light=PB.c("kuro", 3),
            bright=PB.c("kawara", 4),
            spec=PB.c("kawara", 6),
        )
        pr_dark = pr
    else:
        pr = PAINT_RAMPS[color_name]
        pr_dark = pr

    u_tail, u_nose = (6, 73) if is_sport else (5, 74)
    r0, r1 = (20, 48) if is_sport else (20, 50)
    c_base = 11 if is_sport else 14
    a_base = 58 if is_sport else 59

    draw_side_shadow(cv, u_tail, u_nose, 27, 30)

    # 5px 3/4 Trunk (`y=11..15`) & 5px 3/4 Hood (`y=11..15`)
    hood_pr = pr_dark if kind == "police-b" else pr
    trunk_pr = pr_dark if kind == "police-b" else pr
    paint_hood_or_trunk_plane(cv, u_tail, c_base + 3, 11, 15, trunk_pr, is_hood=False)
    paint_hood_or_trunk_plane(cv, a_base - 3, u_nose, 11, 15, hood_pr, is_hood=True, sport_vents=(kind == "car2-c"))

    # Integrated 8px 3/4 Roof (`y=3..10`) + Raked Windshields + Side Windows (`y=11..15`)
    sun_mode = "ribs" if (is_police or is_taxi_b or kind == "car2-c") else "single"
    paint_car_greenhouse(
        cv,
        r0=r0,
        r1=r1,
        c_base=c_base,
        a_base=a_base,
        y_roof_top=3,
        y_roof_bot=10,
        y_belt=15,
        pr=pr,
        sunroof=sun_mode,
        sport_coupe=(kind == "car2-c"),
        lace_cover=is_taxi_b,
        partition_bar=is_police,
        vacant_led=is_taxi_b,
    )

    if kind == "car2-c":
        cv.uhline(u_tail, u_tail + 3, 10, PB.c("kuro", 2))
        cv.uhline(u_tail, u_tail + 3, 11, PB.c("kuro", 0))

    # 3D Red/Blue V-Lightbars on `police-a..c` (`y=1..5` perched on `y=3..10` roof!)
    if is_police:
        blx, brx = cv.uspan(30, 42)
        cv.rect(blx + 1, 3, brx + 1, 6, PB.c("coolwhite", 2))
        if kind == "police-a":
            cv.rect(blx + 2, 4, brx - 2, 5, PB.c("white", 6))
            cv.frame(blx + 1, 4, brx - 1, 5, PB.c("kuro", 1))
        else:
            cv.hline(blx + 1, brx - 1, 5, PB.c("kuro", 0))
        mid_b = (blx + brx) // 2
        cv.rect(blx, 1, mid_b - 2, 4, PB.c("red", 4))
        cv.hline(blx, mid_b - 2, 1, PB.c("red", 5))
        cv.set(blx + 1, 2, PB.c("pink", 4))
        cv.rect(mid_b - 1, 1, mid_b + 1, 4, PB.c("white", 6))
        cv.set(mid_b, 3, PB.c("steel", 4))
        cv.rect(mid_b + 2, 1, brx, 4, PB.c("blue", 4))
        cv.hline(mid_b + 2, brx, 1, PB.c("blue", 5))
        cv.set(brx - 1, 2, PB.c("glass", 6))
        if kind == "police-c":
            alx, arx = cv.uspan(22, 25)
            cv.rect(alx, 2, arx, 4, PB.c("red", 5))
            cv.set(alx, 2, PB.c("white", 6))

    # 3D Glowing Rooftop Taxi Lantern on `taxi-b` (`y=1..5`)
    if is_taxi_b:
        tlx, trx = cv.uspan(32, 40)
        cv.rect(tlx + 1, 3, trx + 1, 6, PB.c("kuro", 0))
        cv.frame(tlx, 1, trx, 5, PB.c("kuro", 0))
        cv.hline(tlx + 1, trx - 1, 1, PB.c("white", 6))
        cv.rect(tlx + 1, 2, trx - 1, 4, PB.c("yellow", 5))
        cv.hline(tlx + 2, trx - 2, 3, PB.c("orange", 4))

    # Sculpted Lower Body (`y=16..24`) & Liveries
    lx_b, rx_b = cv.uspan(u_tail, u_nose)
    door_lx, door_rx = cv.uspan(20, 54)
    for y in range(16, 25):
        for x in range(lx_b, rx_b + 1):
            if x in (lx_b, rx_b) or y == 24:
                col = PB.c("kuro", 0)
            elif is_police:
                if kind == "police-a":
                    if y <= 19:
                        col = PB.c("white", 6) if y == 16 else PB.c("coolwhite", 5 if y <= 18 else 4)
                    else:
                        col = PB.c("kuro", 2 if y == 20 else 1)
                elif kind == "police-b":
                    if door_lx <= x <= door_rx:
                        col = PB.c("blue", 4) if y == 20 else (PB.c("white", 6) if y == 16 else PB.c("coolwhite", 5))
                    else:
                        col = PB.c("kuro", 3 if y == 16 else (2 if y <= 19 else 1))
                else:
                    if y <= 18:
                        col = PB.c("white", 6) if y == 16 else PB.c("coolwhite", 5)
                    elif y == 19:
                        col = PB.c("blue", 4) if (x // 3) % 2 == 0 else PB.c("white", 6)
                    else:
                        col = PB.c("navy", 1 if y <= 21 else 0)
            elif is_taxi_b:
                if y == 16:
                    col = pr.bright
                elif y == 17:
                    col = PB.c("yellow", 4)
                elif y == 18 and door_lx <= x <= door_lx + 10:
                    col = PB.c("white", 6) if (x % 2 == 0) else PB.c("yellow", 3)
                elif y <= 20:
                    col = pr.mid
                elif y == 21:
                    col = pr.light
                else:
                    col = pr.dark
            else:
                if y == 16:
                    col = pr.spec if x < lx_b + (rx_b - lx_b) * 3 // 4 else pr.bright
                elif y in (17, 18):
                    col = pr.light
                elif y == 19:
                    col = pr.mid
                elif y == 20:
                    col = pr.dark
                elif y == 21:
                    col = pr.bright if (lx_b + 8 <= x <= rx_b - 8) else pr.mid
                else:
                    col = pr.mid if y == 22 else pr.deep
            cv.set(x, y, col)

    if is_police:
        bu = 41
        cv.urect(bu - 1, 17, bu + 1, 19, PB.c("yellow", 4))
        cv.uset(bu, 18, PB.c("white", 6))
        if kind in ("police-b", "police-c"):
            cv.uvline(u_nose + 1, 17, 23, PB.c("kuro", 1))
            cv.uset(u_nose + 1, 17, PB.c("steel", 5))

    mid_u = (c_base + a_base) // 2
    for su in (c_base + 5, mid_u, a_base - 3):
        cv.vline(cv.sx(su), 16, 23, PB.c("kuro", 1) if (is_police or is_taxi_b) else pr.deep)
    for hu in (c_base + 8, mid_u + 4):
        hlx, hrx = cv.uspan(hu, hu + 2)
        cv.hline(hlx, hrx, 18, PB.c("steel", 6))

    cv.urect(u_tail, 16, u_tail + 4, 18, PB.c("red", 4))
    cv.uhline(u_tail, u_tail + 3, 16, PB.c("red", 5))
    cv.uset(u_tail + 1, 18, PB.c("orange", 3))

    cv.urect(u_nose - 5, 16, u_nose, 18, PB.c("kuro", 0))
    cv.uhline(u_nose - 4, u_nose, 16, PB.c("white", 6))
    cv.uhline(u_nose - 4, u_nose - 1, 17, PB.c("glass", 6))
    cv.uset(u_nose - 5, 17, PB.c("orange", 4))
    if is_police:
        cv.uset(u_nose - 2, 20, PB.c("red", 5))
        cv.uset(u_nose - 1, 20, PB.c("blue", 5))
    cv.urect(u_nose - 1, 20, u_nose, 21, PB.c("green", 2) if is_taxi_b else PB.c("white", 6))

    rim = "dish" if is_taxi_b else ("sport_dark" if kind == "car2-c" else "alloy5")
    draw_car_wheel_8px(cv, u_tail + 12, 22, rim_style=rim, pr=pr)
    draw_car_wheel_8px(cv, u_nose - 12, 22, rim_style=rim, pr=pr)
    return cv.img


# ===========================================================================
# 3. `3x3` (`48x48`) Vertical Cars (`car-front-a/c` South, `car-back-a/b/c` North)
# ===========================================================================

def _draw_vertical_car_roof(
    cv: Canvas,
    pr: PaintRamp,
    y0: int,
    y1: int,
    *,
    front_south: bool,
    roof_rails: bool = False,
    sport_ribs: bool = False,
) -> None:
    """Shared 30px-wide (`x=9..38`) x 18px-tall (`y=5..22`) 3/4 car roof matching `5x3`/`5x2`!"""
    for y in range(y0, y1 + 1):
        dy_far = (y - y0) if front_south else (y - y0)
        taper = 2 if (y == y0) else (1 if (y == y0 + 1) else 0)
        lx, rx = 9 + taper, 38 - taper
        for x in range(lx, rx + 1):
            if x == rx or y == y0:
                col = pr.outline if x > 23 else pr.deep
            elif x == lx:
                col = pr.dark
            elif not front_south and y in (y0 + 1, y0 + 2, y0 + 3):
                # Subtle north-facing hood & arched front windshield crown (`y=6..8`) ahead of cabin roof!
                if y == y0 + 3 and 12 <= x <= 35:
                    col = PB.c("glass", 4 if x < 20 else 2)
                elif x < 24:
                    col = pr.bright if y == y0 + 1 else pr.light
                else:
                    col = pr.mid
            elif x == lx + 1:
                col = PB.c("glass", 2)
            elif x == rx - 1:
                col = PB.c("glass", 1)
            elif x == lx + 2:
                col = pr.spec if y < y1 - 2 else pr.bright
            elif x == rx - 2:
                col = pr.dark
            elif (front_south and y == y1) or (not front_south and y in (y0 + 4, y1)):
                col = pr.spec if x < 26 else pr.bright
            elif sport_ribs and x in (17, 30):
                col = pr.dark
            else:
                shade = (x - 12) + dy_far // 2
                if shade <= 8:
                    col = pr.bright
                elif shade <= 16:
                    col = pr.light
                else:
                    col = pr.mid
            cv.set(x, y, col)

    # Dark panoramic sunroof inset (`x=14..33`) with diagonal sky reflection
    sy0 = (y0 + 4) if front_south else (y0 + 6)
    sy1 = (sy0 + 7) if (front_south and sport_ribs) else (sy0 + 5)
    cv.frame(14, sy0, 33, sy1, PB.c("kuro", 0))
    for y in range(sy0 + 1, sy1):
        for x in range(15, 33):
            diag = (x - 15) + (y - sy0)
            if diag in (3, 4):
                col = PB.c("glass", 5 if diag == 3 else 4)
            elif diag in (11, 12):
                col = PB.c("glass", 3)
            else:
                col = PB.c("glass", 1 if y <= sy0 + 2 else 0)
            cv.set(x, y, col)

    if roof_rails:
        r_start = y0 + 1 if front_south else y0 + 4
        for y in range(r_start, y1):
            mount = y in (r_start + 1, (r_start + y1) // 2, y1 - 1)
            cv.set(11, y, PB.c("kuro", 1) if mount else PB.c("white", 6))
            cv.set(12, y, PB.c("steel", 4) if mount else PB.c("steel", 6))
            cv.set(35, y, PB.c("steel", 5) if not mount else PB.c("steel", 3))
            cv.set(36, y, PB.c("kuro", 1) if mount else PB.c("steel", 4))


def _draw_plate_horiz(cv: Canvas, x0: int, y0: int, x1: int) -> None:
    """Crisp white rectangular license plate (`x0..x1, y0..y0+1`) with blue hologram tag."""
    cv.frame(x0 - 1, y0 - 1, x1 + 1, y0 + 2, PB.c("kuro", 0))
    cv.hline(x0, x1, y0, PB.c("white", 6))
    cv.hline(x0, x1, y0 + 1, PB.c("coolwhite", 5))
    cv.set(x0, y0, PB.c("blue", 4))
    cv.set(x0, y0 + 1, PB.c("blue", 3))
    for px in range(x0 + 2, x1, 2):
        cv.set(px, y0 + 1, PB.c("kuro", 1))


def build_car_front_3x3(style: str, color_name: str) -> Image.Image:
    """48x48 (`3x3`) South-facing 3/4 front car (`car-front-a` classic, `car-front-c` sport mesh)."""
    cv = Canvas(48, 48)
    pr = PAINT_RAMPS[color_name]
    is_sport = style == "c"

    draw_vert_shadow(cv, 9, 38, 8, 44)

    cv.hline(14, 33, 4, pr.deep)
    cv.vline(23, 3 if is_sport else 4, 5, pr.spec)
    cv.vline(24, 4, 5, pr.outline)

    # 1. 18px 3/4 Roof Top Plane (`y=5..22`)
    _draw_vertical_car_roof(cv, pr, 5, 22, front_south=True, sport_ribs=is_sport)

    # 2. Panoramic Front Windshield (`y=23..30, x=9..38`) + Side Mirrors (`x=6..8, 39..41`)
    for y in range(23, 31):
        dy = y - 23
        for x in range(9, 39):
            if x == 9:
                col = pr.bright if y >= 25 else pr.mid
            elif x == 38:
                col = pr.outline
            elif x == 10:
                col = pr.spec if y >= 26 else pr.light
            elif x == 37:
                col = pr.dark
            elif y == 23:
                col = PB.c("kuro", 0)
            elif y == 30:
                col = PB.c("steel", 3) if x in (13, 14, 15, 25, 26, 27) else PB.c("kuro", 0)
            else:
                diag = (x - 11) + dy * 2
                if y == 24 and 22 <= x <= 25:
                    col = PB.c("kuro", 2)
                elif y >= 28 and 25 <= x <= 32:
                    col = PB.c("steel", 4) if (y == 28 and 27 <= x <= 30) else PB.c("navy", 0)
                elif diag in (5, 6, 7):
                    col = PB.c("glass", 6 if diag == 6 else 5)
                elif diag in (14, 15):
                    col = PB.c("glass", 5 if diag == 14 else 4)
                else:
                    col = PB.c("glass", 2 if y <= 26 else 1)
            cv.set(x, y, col)

    cv.rect(6, 26, 8, 28, pr.mid)
    cv.hline(6, 8, 26, pr.spec)
    cv.set(6, 27, PB.c("orange", 4))
    cv.hline(7, 9, 28, PB.c("kuro", 0))

    cv.rect(39, 26, 41, 28, pr.dark)
    cv.hline(39, 41, 26, pr.light)
    cv.set(41, 27, PB.c("orange", 4))
    cv.hline(38, 40, 28, PB.c("kuro", 0))

    # 3. 7px 3/4 Hood Top Plane (`y=31..37, x=9..38`)
    for y in range(31, 38):
        dy = y - 31
        for x in range(9, 39):
            if x == 9:
                col = pr.mid
            elif x == 38:
                col = pr.outline
            elif y == 31 and 10 <= x <= 37:
                col = pr.spec if x < 26 else pr.bright
            elif x == 14:
                col = pr.spec if dy <= 4 else pr.bright
            elif x == 15:
                col = pr.bright
            elif x == 33:
                col = pr.dark
            else:
                shade = (x - 10) + dy * 2
                if shade <= 12:
                    col = pr.bright
                elif shade <= 22:
                    col = pr.light
                else:
                    col = pr.mid
            cv.set(x, y, col)

    if is_sport:
        cv.rect(16, 33, 19, 34, PB.c("kuro", 1))
        cv.rect(28, 33, 31, 34, PB.c("kuro", 1))
        cv.hline(16, 19, 35, pr.bright)
    cv.hline(22, 25, 36, PB.c("steel", 6))

    # 4. Headlamps, Grille, License Plate & Front Tires (`y=38..44`)
    for y in range(38, 43):
        for x in range(9, 39):
            if x in (9, 38):
                col = pr.outline
            elif x < 24:
                col = pr.mid if y <= 40 else pr.dark
            else:
                col = pr.dark if y <= 40 else pr.deep
            cv.set(x, y, col)

    for hx0, hx1, is_left in ((10, 15, True), (32, 37, False)):
        cv.frame(hx0, 38, hx1, 40, PB.c("kuro", 0))
        cv.hline(hx0 + 1, hx1 - 1, 38, PB.c("white", 6))
        cv.hline(hx0 + 1, hx1 - 1, 39, PB.c("glass", 6))
        cv.set(hx0 if is_left else hx1, 39, PB.c("orange", 4))
        if is_sport:
            cv.set(hx0 + 1 if is_left else hx1 - 1, 40, PB.c("white", 6))

    if not is_sport:
        cv.frame(16, 38, 31, 41, PB.c("kuro", 0))
        for y in (38, 40):
            cv.hline(17, 30, y, PB.c("steel", 5 if y == 38 else 4))
        cv.hline(17, 30, 39, PB.c("kuro", 1))
        cv.hline(22, 25, 39, PB.c("white", 6))
        cv.hline(12, 35, 42, PB.c("steel", 5))
    else:
        cv.frame(16, 38, 31, 42, PB.c("kuro", 0))
        for y in range(39, 42):
            for x in range(17, 31):
                col = PB.c("steel", 3) if (x + y) % 2 == 0 else PB.c("kuro", 0)
                cv.set(x, y, col)
        cv.set(28, 39, PB.c("red", 5))
        cv.rect(10, 41, 14, 42, PB.c("kuro", 0))
        cv.rect(33, 41, 37, 42, PB.c("kuro", 0))
        cv.hline(10, 37, 42, PB.c("kuro", 2))

    _draw_plate_horiz(cv, 19, 40, 28)

    for tx0, tx1 in ((9, 14), (33, 38)):
        cv.rect(tx0, 42, tx1, 44, PB.c("kuro", 0))
        cv.rect(tx0 + 1, 42, tx1 - 1, 43, PB.c("kuro", 2 if tx0 == 9 else 1))
    cv.hline(15, 32, 43, PB.c("kuro", 0))
    return cv.img


def build_car_back_3x3(style: str, color_name: str) -> Image.Image:
    """48x48 (`3x3`) North-facing 3/4 rear car (`a` sedan trunk, `b` SUV hatch, `c` fastback)."""
    cv = Canvas(48, 48)
    pr = PAINT_RAMPS[color_name]
    is_suv = style == "b"
    is_fast = style == "c"

    draw_vert_shadow(cv, 9, 38, 8, 44)

    # North nose tip (`y=4`) + forward mirrors (`y=8..10`)
    cv.hline(14, 33, 4, pr.deep)
    cv.rect(6, 8, 8, 10, pr.light)
    cv.set(6, 8, pr.spec)
    cv.rect(39, 8, 41, 10, pr.dark)
    cv.set(40, 8, pr.mid)

    # 1. 18px 3/4 Roof Top Plane (`y=5..22`) + Rear Shark-Fin Antenna (`y=19..21`)
    _draw_vertical_car_roof(
        cv, pr, 5, 22, front_south=False, roof_rails=is_suv, sport_ribs=is_fast
    )
    cv.vline(23, 19, 21, pr.spec)
    cv.vline(24, 19, 21, pr.dark)

    # 2. Sloped Rear Window (`y=23..29, x=9..38`)
    for y in range(23, 30):
        dy = y - 23
        for x in range(9, 39):
            if x == 9:
                col = pr.mid
            elif x == 38:
                col = pr.outline
            elif x in (10, 11):
                col = pr.bright if x == 10 else pr.light
            elif x in (36, 37):
                col = pr.dark
            elif y in (23, 29):
                col = PB.c("kuro", 0)
            else:
                diag = (x - 12) + dy * 2
                if diag in (5, 6, 7):
                    col = PB.c("glass", 6 if diag == 6 else 5)
                elif diag in (13, 14):
                    col = PB.c("glass", 4)
                elif y in (25, 27):
                    col = PB.c("tile", 2 if x < 25 else 1)
                else:
                    col = PB.c("glass", 2 if y <= 26 else 1)
            cv.set(x, y, col)
    cv.hline(19, 28, 23, PB.c("red", 4))
    cv.hline(21, 26, 24, PB.c("red", 5))
    if is_suv:
        cv.hline(23, 31, 28, PB.c("kuro", 0))
        cv.set(23, 27, PB.c("steel", 4))

    # 3. 6px 3/4 Trunk / Hatch / Fastback Top Deck (`y=30..35, x=9..38`)
    for y in range(30, 36):
        for x in range(9, 39):
            if x == 9:
                col = pr.dark
            elif x == 38:
                col = pr.outline
            elif is_fast and y in (34, 35) and 10 <= x <= 37:
                col = pr.spec if y == 34 and x < 26 else (PB.c("kuro", 1) if y == 35 else pr.bright)
            elif y == 35 and 11 <= x <= 36:
                col = pr.spec if x < 26 else pr.bright
            elif x in (13, 34):
                col = pr.dark if x == 13 else pr.deep
            elif x < 20:
                col = pr.bright if y <= 32 else pr.light
            elif x < 29:
                col = pr.light
            else:
                col = pr.mid
            cv.set(x, y, col)
    cv.hline(23, 24, 33 if is_fast else 34, PB.c("steel", 6))

    # 4. Crisp Red LED Tail-Lamps, Rear Bumper, Plate & Rear Tires (`y=36..44`)
    for y in range(36, 43):
        for x in range(9, 39):
            if x in (9, 38):
                col = pr.outline
            elif is_suv and y >= 40:
                col = PB.c("asphalt", 1)
            elif y <= 39:
                col = pr.mid if x < 24 else pr.dark
            else:
                col = PB.c("kuro", 1 if x < 24 else 0)
            cv.set(x, y, col)

    if is_fast:
        cv.rect(10, 36, 37, 38, PB.c("red", 3))
        cv.hline(10, 37, 36, PB.c("red", 5))
        cv.hline(11, 16, 37, PB.c("pink", 4))
        cv.hline(31, 36, 37, PB.c("pink", 4))
        cv.hline(12, 15, 38, PB.c("white", 6))
        cv.hline(32, 35, 38, PB.c("white", 6))
    else:
        ty_top = 35 if is_suv else 36
        for tx0, tx1 in ((10, 17), (30, 37)):
            cv.frame(tx0, ty_top, tx1, 38, PB.c("maple", 0))
            cv.hline(tx0 + 1, tx1 - 1, ty_top, PB.c("red", 5))
            cv.hline(tx0 + 1, tx1 - 1, 37, PB.c("pink", 4) if tx0 == 10 else PB.c("red", 5))
            cv.hline(tx0 + 1, tx0 + 3, 38, PB.c("orange", 3))
            cv.hline(tx1 - 3, tx1 - 1, 38, PB.c("white", 6))

    _draw_plate_horiz(cv, 19, 39, 28)

    if is_suv:
        cv.rect(15, 41, 32, 42, PB.c("steel", 5))
        for fx in (18, 22, 25, 29):
            cv.set(fx, 42, PB.c("kuro", 1))
    elif is_fast:
        for ex in (11, 14, 32, 35):
            cv.rect(ex, 41, ex + 1, 42, PB.c("steel", 6))
    else:
        cv.rect(12, 41, 14, 42, PB.c("steel", 5))
        cv.rect(33, 41, 35, 42, PB.c("steel", 4))

    for tx0, tx1 in ((9, 14), (33, 38)):
        cv.rect(tx0, 42, tx1, 44, PB.c("kuro", 0))
        cv.rect(tx0 + 1, 42, tx1 - 1, 43, PB.c("kuro", 2 if tx0 == 9 else 1))
    cv.hline(15, 32, 43, PB.c("kuro", 0))
    return cv.img


# ===========================================================================
# 4. `5x3` (`80x48`) Vans (`van-a` silver MPV, `van-b` white/teal shuttle, `van-c` navy cargo)
# ===========================================================================

def build_van_5x3(style: str, facing_right: bool) -> Image.Image:
    """80x48 (`5x3`) 3/4 mono-volume vans with smooth nose & `13px` ribbed roof (`y=10..22`)."""
    cv = SideCanvas(80, 48, facing_right)
    pr = PAINT_RAMPS["default" if style == "a" else ("white" if style == "b" else "navy")]

    u_tail, u_nose = 5, 74
    draw_side_shadow(cv, u_tail, u_nose, 42, 45)

    # 1. 13px 3/4 Ribbed Van Roof Top Plane (`y=10..22, u=5..62` with smooth front slope!)
    for y in range(10, 23):
        dy = y - 10
        ua = 7 if dy == 0 else (6 if dy == 1 else 5)
        ub = (58 + dy // 2) if dy <= 4 else (60 + (dy - 4) * 2 // 3)
        lx, rx = cv.uspan(ua, ub)
        span = max(1, rx - lx)
        for x in range(lx, rx + 1):
            if dy == 0 or x == rx:
                col = pr.outline
            elif x == lx:
                col = pr.mid
            elif dy in (1, 12):
                col = pr.spec if x < lx + span * 3 // 4 else pr.bright
            elif (x - lx) % 12 == 0 and 2 <= dy <= 10:
                col = pr.mid if style != "b" else PB.c("coolwhite", 3)
            elif x < lx + span // 2:
                col = pr.bright if dy <= 5 else pr.light
            else:
                col = pr.light if dy <= 5 else pr.mid
            cv.set(x, y, col)

    if style == "a":
        # Passenger MPV panoramic sunroof + silver roof rails
        slx, srx = cv.uspan(30, 50)
        cv.frame(slx, 12, srx, 19, PB.c("kuro", 0))
        for y in range(13, 19):
            for x in range(slx + 1, srx):
                cv.set(x, y, PB.c("glass", 5 if (x - slx + y - 12) == 4 else 1))
        cv.uhline(9, 57, 11, PB.c("white", 6))
        cv.uhline(9, 57, 21, PB.c("steel", 6))
    elif style == "b":
        plx, prx = cv.uspan(24, 42)
        cv.rect(plx + 1, 10, prx + 1, 15, PB.c("coolwhite", 2))
        cv.frame(plx, 8, prx, 14, PB.c("steel", 3))
        cv.hline(plx + 1, prx - 1, 8, PB.c("white", 6))
        cv.rect(plx + 1, 9, prx - 1, 12, PB.c("coolwhite", 5))
        cv.hline(plx + 1, prx - 1, 13, PB.c("teal", 4))
        for fx in (plx + 3, plx + 11):
            cv.rect(fx, 10, fx + 3, 11, PB.c("kuro", 1))
    else:
        for ru in (15, 33, 51):
            rx_bar = cv.sx(ru)
            cv.vline(rx_bar, 9, 21, PB.c("white", 6))
            cv.vline(rx_bar + 1, 10, 21, PB.c("steel", 3))
        cv.uhline(13, 53, 11, PB.c("steel", 5))
        cv.uhline(13, 53, 19, PB.c("steel", 5))

    # 2. Sloped 3/4 Mono-Volume Windshield (`y=12..28`) + Short Sloped Hood (`u=68..74, y=25..29`)
    for y in range(12, 29):
        dy = y - 12
        u_in = 59 + dy * 7 // 16
        u_out = min(72, 61 + dy * 11 // 16)
        cv.uset(u_in - 1, y, pr.bright)
        if u_out > u_in:
            wlx, wrx = cv.uspan(u_in, u_out - 1)
            for x in range(wlx, wrx + 1):
                cv.set(x, y, PB.c("glass", 6 if (x - wlx + dy % 3) == 1 else 2))
        cv.uset(u_out, y, PB.c("kuro", 0))
    paint_hood_or_trunk_plane(cv, 68, 74, 25, 29, pr, is_hood=True)

    # 3. Mono-Volume Van Body (`y=23..39`)
    for y in range(23, 40):
        nose_u = min(u_nose, 66 + (y - 23) * 3 // 4) if y <= 28 else u_nose
        lx, rx = cv.uspan(u_tail, nose_u)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 39:
                col = pr.outline
            elif style == "b" and y in (30, 31):
                col = PB.c("teal", 4 if y == 30 else 3)
            elif style == "b" and y == 32:
                col = PB.c("blue", 4)
            elif y == 23:
                col = pr.spec
            elif y <= 29:
                col = pr.light
            elif y <= 34:
                col = pr.mid
            elif y == 35:
                col = pr.bright
            else:
                col = pr.dark if y <= 37 else pr.deep
            cv.set(x, y, col)

    # Side Windows (`y=23..29`) & Sliding Door
    if style in ("a", "b"):
        cv.urect(8, 23, 63, 29, PB.c("kuro", 0))
        paint_side_glass(cv, 9, 26, 24, 28, headrest_u=(14, 22))
        paint_side_glass(cv, 29, 46, 24, 28, headrest_u=(35, 42))
        paint_side_glass(cv, 49, 62, 24, 28, headrest_u=(54,))
    else:
        cv.urect(30, 23, 63, 29, PB.c("kuro", 0))
        paint_side_glass(cv, 31, 46, 24, 28, headrest_u=(36,))
        paint_side_glass(cv, 49, 62, 24, 28, headrest_u=(54,))
        cv.uframe(9, 24, 27, 29, pr.dark)
        cv.uhline(10, 26, 25, pr.bright)

    for su in (28, 47, 63):
        cv.vline(cv.sx(su), 23, 38, pr.deep)
    cv.uhline(10, 28, 31, PB.c("kuro", 1))
    for hu in (43, 51):
        hlx, hrx = cv.uspan(hu, hu + 2)
        cv.hline(hlx, hrx, 31, PB.c("steel", 6))
    mlx, mrx = cv.uspan(61, 64)
    cv.hline(mlx, mrx, 27, pr.spec)
    cv.hline(mlx, mrx, 28, PB.c("kuro", 0))

    cv.urect(u_tail, 25, u_tail + 1, 31, PB.c("red", 5))
    cv.uset(u_tail + 1, 32, PB.c("orange", 3))
    cv.uset(u_tail + 1, 33, PB.c("white", 6))

    cv.urect(u_nose - 4, 31, u_nose, 33, PB.c("white", 6))
    cv.uhline(u_nose - 3, u_nose, 32, PB.c("glass", 6))
    cv.uset(u_nose - 4, 32, PB.c("orange", 4))
    cv.urect(u_nose - 3, 36, u_nose, 38, PB.c("kuro", 0))

    draw_car_wheel_8px(cv, 19, 36, rim_style="alloy5" if style != "c" else "dish", pr=pr)
    draw_car_wheel_8px(cv, 60, 36, rim_style="alloy5" if style != "c" else "dish", pr=pr)
    return cv.img


# ===========================================================================
# 5. `6x3` (`96x48`) Box Trucks (`truck-a..c` × R/L)
# ===========================================================================

def build_truck_6x3(style: str, facing_right: bool) -> Image.Image:
    """96x48 (`6x3`) 3/4 box trucks: `14px` cargo roof (`y=7..20`) + `10px` cab roof (`y=11..20`)."""
    cv = SideCanvas(96, 48, facing_right)
    draw_side_shadow(cv, 4, 91, 42, 45)

    if style == "a":
        box_pr = PAINT_RAMPS["default"]
        cab_pr = PAINT_RAMPS["white"]
        stripe_hi, stripe_lo = PB.c("blue", 4), PB.c("blue", 3)
    elif style == "b":
        box_pr = PAINT_RAMPS["white"]
        cab_pr = PAINT_RAMPS["white"]
        stripe_hi, stripe_lo = PB.c("green", 4), PB.c("teal", 3)
    else:
        box_pr = PAINT_RAMPS["black"]
        cab_pr = PAINT_RAMPS["black"]
        stripe_hi, stripe_lo = PB.c("yellow", 4), PB.c("orange", 3)

    # 1. 14px 3/4 Corrugated Cargo Box Roof Top Plane (`y=7..20, u=4..66`)
    blx, brx = cv.uspan(4, 66)
    for y in range(7, 21):
        for x in range(blx, brx + 1):
            if x in (blx, brx) or y == 7:
                col = box_pr.outline
            elif y == 8:
                col = PB.c("white", 6) if style != "c" else box_pr.spec
            elif y == 20:
                col = PB.c("white", 6) if style != "c" else PB.c("steel", 5)
            elif (x - blx) % 8 == 0:
                col = box_pr.mid if style != "c" else box_pr.dark
            elif y <= 13:
                col = box_pr.bright if style != "c" else box_pr.light
            else:
                col = box_pr.light if style != "c" else box_pr.mid
            cv.set(x, y, col)
    for cu in (4, 65):
        cv.urect(cu, 7, cu + 1, 9, PB.c("steel", 6))
        cv.urect(cu, 19, cu + 1, 20, PB.c("steel", 6))

    # 2. Cargo Box Side Wall (`y=21..37, u=4..66`)
    for y in range(21, 38):
        for x in range(blx, brx + 1):
            if x in (blx, brx) or y == 37:
                col = box_pr.outline
            elif y in (28, 29):
                col = stripe_hi
            elif y == 30:
                col = stripe_lo
            elif style == "a" and (x - blx) % 4 == 0:
                col = PB.c("steel", 4)
            elif y == 21:
                col = box_pr.spec
            elif y <= 27:
                col = box_pr.light
            else:
                col = box_pr.mid if y <= 34 else box_pr.dark
            cv.set(x, y, col)

    if style == "b":
        eu = 34
        cv.uhline(eu - 1, eu + 1, 24, PB.c("teal", 4))
        cv.uhline(eu - 2, eu + 2, 25, PB.c("glass", 6))
        cv.uhline(eu - 1, eu + 1, 26, PB.c("blue", 4))
    elif style == "c":
        for dy in range(6):
            for off in (0, 6):
                su = 16 + off + dy * 2
                cv.uhline(su, su + 2, 24 + dy, PB.c("yellow", 4) if off == 0 else PB.c("orange", 4))

    cv.uset(5, 22, PB.c("red", 5))
    cv.uset(65, 22, PB.c("orange", 4))
    cv.urect(4, 34, 6, 37, PB.c("red", 5))

    # 3. Slightly Lower 3/4 Cab Roof (`y=11..20, u=68..90`) with rounded front brow
    paint_roof_plane_side(cv, 68, 90, 11, 20, cab_pr, sunroof="ribs")
    if style == "b":
        rlx, rrx = cv.uspan(66, 73)
        cv.frame(rlx, 8, rrx, 16, PB.c("kuro", 0))
        cv.hline(rlx + 1, rrx - 1, 9, PB.c("white", 6))
        cv.rect(rlx + 1, 10, rrx - 1, 15, PB.c("coolwhite", 4))
        cv.rect(rlx + 2, 11, rrx - 2, 14, PB.c("kuro", 1))
        cv.set(rlx + 3, 12, PB.c("teal", 4))
    else:
        for y in range(8, 15):
            fu1 = 68 + (y - 8) * 2
            cv.uhline(67, min(79, fu1), y, stripe_hi if y <= 10 else cab_pr.light)

    clx, crx = cv.uspan(68, 91)
    for y in range(21, 40):
        for x in range(clx, crx + 1):
            if x in (clx, crx) or y == 39:
                col = cab_pr.outline
            elif y == 21:
                col = cab_pr.spec
            elif y in (30, 31) and style != "b":
                col = stripe_hi
            elif y <= 29:
                col = cab_pr.light
            elif y <= 35:
                col = cab_pr.mid
            else:
                col = PB.c("steel", 4) if y >= 37 else cab_pr.dark
            cv.set(x, y, col)

    cv.urect(70, 22, 83, 28, PB.c("kuro", 0))
    paint_side_glass(cv, 71, 82, 23, 27, headrest_u=(74,))
    cv.urect(85, 21, 91, 29, PB.c("kuro", 0))
    paint_side_glass(cv, 86, 90, 22, 28)
    cv.uhline(90, 93, 22, PB.c("steel", 5))
    cv.uvline(93, 23, 26, PB.c("kuro", 0))
    cv.uhline(72, 74, 31, PB.c("steel", 6))

    cv.urect(89, 32, 91, 35, PB.c("white", 6))
    cv.uset(89, 32, PB.c("orange", 4))
    cv.uset(90, 34, PB.c("glass", 6))
    cv.urect(35, 38, 46, 40, PB.c("steel", 4))
    cv.uframe(35, 38, 46, 40, PB.c("kuro", 0))
    cv.urect(49, 38, 60, 40, PB.c("kuro", 2))
    cv.uhline(28, 64, 36, PB.c("steel", 5))

    draw_heavy_wheel_9px(cv, 20, 35, dual=True)
    draw_heavy_wheel_9px(cv, 79, 35, dual=False)
    return cv.img


# ===========================================================================
# 6. `6x3` (`96x48`) Ambulances (`ambulance-a..c` × R/L)
# ===========================================================================

def build_ambulance_6x3(style: str, facing_right: bool) -> Image.Image:
    """96x48 (`6x3`) high-roof 3/4 ambulances (`y=8..20` = 13px medical roof with cross & beacons)."""
    cv = SideCanvas(96, 48, facing_right)
    pr = PAINT_RAMPS["white"]
    draw_side_shadow(cv, 5, 90, 42, 45)

    # 1. 13px 3/4 High-Roof Medical Module Top Plane (`y=8..20, u=5..77` with smooth aero nose!)
    for y in range(8, 21):
        dy = y - 8
        ua = 7 if dy == 0 else (6 if dy == 1 else 5)
        ub = (73 + dy // 2) if dy <= 4 else (75 + (dy - 4) // 3)
        lx, rx = cv.uspan(ua, ub)
        for x in range(lx, rx + 1):
            if dy == 0 or x == rx:
                col = pr.outline
            elif x == lx:
                col = pr.mid
            elif dy in (1, 12):
                col = PB.c("white", 6)
            elif (x - lx) % 14 == 0 and 2 <= dy <= 10:
                col = PB.c("coolwhite", 3)
            elif y <= 13:
                col = pr.bright
            else:
                col = pr.light
            cv.set(x, y, col)

    # Foreshortened 3/4 Medical Cross / Star-of-Life (`9x5` wide-flat 3/4 proportion!) on Roof
    rc_col = PB.c("blue", 4) if style == "b" else PB.c("red", 5)
    rc_sh = PB.c("blue", 3) if style == "b" else PB.c("red", 3)
    cv.urect(32, 12, 34, 16, rc_col)
    cv.urect(29, 13, 37, 15, rc_col)
    cv.uhline(29, 37, 15, rc_sh)
    if style == "b":
        cv.uset(33, 14, PB.c("white", 6))

    # Rooftop ventilator hatch (`u=48..55, y=11..16`) + 3D Front Aero Lightbar & Rear Beacons
    hlx, hrx = cv.uspan(48, 55)
    cv.rect(hlx + 1, 12, hrx + 1, 17, PB.c("coolwhite", 2))
    cv.frame(hlx, 11, hrx, 16, PB.c("steel", 3))
    cv.rect(hlx + 1, 12, hrx - 1, 15, PB.c("white", 6))

    flx, frx = cv.uspan(67, 76)
    fmid = (flx + frx) // 2
    cv.rect(flx, 6, fmid - 1, 9, PB.c("red", 5))
    cv.rect(fmid, 6, fmid + 1, 9, PB.c("white", 6))
    cv.rect(fmid + 2, 6, frx, 9, PB.c("blue", 4) if style != "a" else PB.c("red", 4))
    cv.hline(flx, frx, 10, PB.c("kuro", 0))

    rlx, rrx = cv.uspan(7, 12)
    cv.rect(rlx, 6, rlx + 2, 9, PB.c("red", 5))
    cv.rect(rrx - 2, 6, rrx, 9, PB.c("blue", 4))

    # Sloped 3/4 Cab Windshield (`y=12..28`) + Short Sloped Hood (`u=83..90, y=25..29`)
    for y in range(12, 29):
        dy = y - 12
        u_in = 75 + dy * 6 // 16
        u_out = min(87, 77 + dy * 10 // 16)
        cv.uset(u_in - 1, y, PB.c("white", 6))
        if u_out > u_in:
            wlx, wrx = cv.uspan(u_in, u_out - 1)
            for x in range(wlx, wrx + 1):
                cv.set(x, y, PB.c("glass", 6 if (x - wlx + dy % 3) == 1 else 2))
        cv.uset(u_out, y, PB.c("kuro", 0))
    paint_hood_or_trunk_plane(cv, 83, 90, 25, 29, pr, is_hood=True)

    # 2. High-Roof Medical Box & Sloped Cab Nose (`y=21..39, u=5..90`)
    for y in range(21, 40):
        nose_u = min(90, 81 + (y - 21) * 4 // 5) if y <= 28 else 90
        lx, rx = cv.uspan(5, nose_u)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 39:
                col = pr.outline
            elif style == "a" and y in (30, 31):
                col = PB.c("red", 5 if y == 30 else 4)
            elif style == "b" and y in (30, 31):
                col = PB.c("red", 5) if y == 30 else PB.c("blue", 4)
            elif style == "b" and y == 37:
                col = PB.c("red", 4) if ((x // 4) % 2 == 0) else PB.c("blue", 4)
            elif style == "c" and y in (30, 31, 32):
                col = PB.c("orange", 4) if ((x + y) % 5 != 0) else PB.c("red", 5)
            elif y == 21:
                col = PB.c("white", 6)
            elif y <= 29:
                col = pr.bright
            elif y <= 35:
                col = pr.light
            else:
                col = pr.mid
            cv.set(x, y, col)

    cv.urect(34, 22, 54, 28, PB.c("kuro", 0))
    paint_side_glass(cv, 35, 53, 23, 27, frosted_y=25)
    cv.urect(62, 22, 76, 28, PB.c("kuro", 0))
    paint_side_glass(cv, 63, 75, 23, 27, headrest_u=(67,))

    emb_col = PB.c("blue", 4) if style == "b" else PB.c("red", 5)
    cv.urect(18, 22, 20, 28, emb_col)
    cv.urect(16, 24, 22, 26, emb_col)
    if style == "b":
        cv.uvline(19, 23, 27, PB.c("white", 6))
    for fu in (27, 56):
        cv.urect(fu, 19, fu + 3, 20, PB.c("glass", 6))

    for su in (32, 56, 61, 77):
        cv.vline(cv.sx(su), 21, 38, PB.c("steel", 3))
    cv.uframe(11, 32, 22, 37, PB.c("steel", 3))
    cv.urect(86, 31, 90, 33, PB.c("white", 6))
    cv.uset(88, 34, PB.c("red", 5))
    cv.uset(89, 34, PB.c("blue", 5))
    cv.urect(5, 24, 6, 34, PB.c("red", 5))

    draw_heavy_wheel_9px(cv, 24, 35, arch_lt=PB.c("white", 6), arch_dk=PB.c("steel", 4))
    draw_heavy_wheel_9px(cv, 74, 35, arch_lt=PB.c("white", 6), arch_dk=PB.c("steel", 4))
    return cv.img


# ===========================================================================
# 7. `7x3` (`112x48`) Fire Engines (`firetruck-a..c` × R/L)
# ===========================================================================

def build_firetruck_7x3(style: str, facing_right: bool) -> Image.Image:
    """112x48 (`7x3`) crimson 3/4 fire engines (`y=8..20` top deck, 3D ladder rack, hose bed, tandem rear)."""
    cv = SideCanvas(112, 48, facing_right)
    pr = PAINT_RAMPS["red"]
    draw_side_shadow(cv, 4, 107, 42, 45)

    dlx, drx = cv.uspan(5, 74)
    for y in range(8, 21):
        for x in range(dlx, drx + 1):
            if x in (dlx, drx) or y == 8:
                col = PB.c("kuro", 0)
            elif y in (9, 20):
                col = PB.c("white", 6)
            elif 11 <= y <= 14:
                col = PB.c("straw", 4 if y == 12 else 3) if (dlx + 6 <= x <= drx - 10) else PB.c("kuro", 1)
            else:
                col = PB.c("steel", 6 if (x + y) % 3 == 0 else 4)
            cv.set(x, y, col)

    # Double Crew Cab 3/4 Crimson Roof (`u=76..106, y=9..20`) + Red/Blue Lightbar (`u=92..103, y=6..10`)
    paint_roof_plane_side(cv, 76, 106, 9, 20, pr, sunroof="ribs")
    llx, lrx = cv.uspan(92, 103)
    lmid = (llx + lrx) // 2
    cv.rect(llx, 6, lmid - 1, 9, PB.c("red", 5))
    cv.rect(lmid, 6, lmid + 1, 9, PB.c("white", 6))
    cv.rect(lmid + 2, 6, lrx, 9, PB.c("blue", 4))
    cv.hline(llx, lrx, 10, PB.c("kuro", 0))

    if style == "c":
        cv.urect(8, 14, 24, 20, PB.c("steel", 3))
        alx, arx = cv.uspan(10, 106)
        cv.rect(alx + 1, 14, arx, 16, PB.c("kuro", 1))
        cv.hline(alx, arx, 5, PB.c("white", 6))
        cv.hline(alx, arx, 8, PB.c("steel", 5))
        cv.hline(alx, arx, 13, PB.c("steel", 6))
        for rx_pos in range(alx + 2, arx - 2, 4):
            cv.vline(rx_pos, 6, 12, PB.c("steel", 5))
            cv.vline(rx_pos + 1, 9, 12, PB.c("kuro", 1))
        cv.uframe(102, 5, 108, 13, PB.c("white", 6))
        cv.urect(103, 11, 107, 12, PB.c("red", 5))
    else:
        rlx, rrx = cv.uspan(7, 56)
        cv.hline(rlx + 1, rrx + 1, 19, PB.c("kuro", 1))
        cv.hline(rlx, rrx, 14, PB.c("white", 6))
        cv.hline(rlx, rrx, 18, PB.c("steel", 6))
        for rx_pos in range(rlx + 2, rrx - 1, 4):
            cv.vline(rx_pos, 15, 17, PB.c("steel", 5))
            cv.vline(rx_pos + 1, 15, 17, PB.c("kuro", 1))
        cv.urect(7, 14, 9, 18, PB.c("red", 5))
        if style == "a":
            cv.urect(60, 10, 65, 14, PB.c("steel", 4))
            cv.uhline(64, 71, 7, PB.c("white", 6))
            cv.uhline(64, 71, 8, PB.c("steel", 5))
            cv.uvline(72, 7, 8, PB.c("yellow", 4))
        else:
            cv.urect(61, 10, 69, 14, PB.c("steel", 5))
            cv.urect(63, 6, 68, 9, PB.c("white", 6))
            cv.uhline(64, 67, 7, PB.c("glass", 6))

    blx2, brx2 = cv.uspan(5, 107)
    cab_sep_x = cv.sx(75)
    stripe_col = PB.c("yellow", 4) if style == "b" else PB.c("white", 6)
    for y in range(21, 40):
        for x in range(blx2, brx2 + 1):
            if x in (blx2, brx2, cab_sep_x) or y == 39:
                col = PB.c("kuro", 0)
            elif y in (30, 31):
                col = stripe_col if y == 30 else PB.c("coolwhite", 5)
            elif y == 21:
                col = pr.spec
            elif y <= 28:
                col = pr.light
            elif y <= 35:
                col = pr.mid
            else:
                col = pr.dark
            cv.set(x, y, col)

    shutters = (
        ((8, 22), (25, 39), (42, 56))
        if style == "a"
        else (((8, 22), (24, 38), (40, 54), (56, 71)) if style == "b" else ((8, 24), (44, 60)))
    )
    for su0, su1 in shutters:
        slx, srx = cv.uspan(su0, su1)
        cv.frame(slx, 23, srx, 35, PB.c("kuro", 0))
        for sy in range(24, 34):
            slat = PB.c("steel", 6) if sy % 2 == 0 else PB.c("coolwhite", 3)
            cv.hline(slx + 1, srx - 2, sy, slat)
            cv.set(srx - 1, sy, PB.c("steel", 3))
        cv.hline(slx + 1, srx - 1, 34, PB.c("yellow", 4))

    if style == "a":
        cv.uframe(59, 23, 72, 35, PB.c("kuro", 0))
        cv.urect(60, 24, 71, 34, PB.c("kuro", 1))
        for gu, gc in ((62, PB.c("white", 6)), (65, PB.c("teal", 4)), (68, PB.c("red", 5))):
            cv.uset(gu, 26, gc)
        cv.urect(62, 30, 65, 32, PB.c("steel", 6))
        cv.urect(67, 30, 70, 32, PB.c("blue", 4))
    elif style == "c":
        cv.uframe(63, 25, 71, 39, PB.c("kuro", 0))
        cv.urect(64, 26, 70, 38, PB.c("steel", 4))
        cv.uhline(64, 70, 37, PB.c("yellow", 4))

    for wu0, wu1 in ((78, 88), (91, 100)):
        cv.urect(wu0, 22, wu1, 28, PB.c("kuro", 0))
        paint_side_glass(cv, wu0 + 1, wu1 - 1, 23, 27)
    cv.urect(102, 21, 107, 29, PB.c("kuro", 0))
    paint_side_glass(cv, 103, 106, 22, 28)
    cv.uhline(106, 109, 22, PB.c("steel", 5))
    cv.uvline(109, 23, 26, PB.c("kuro", 0))

    cv.urect(104, 32, 107, 35, PB.c("white", 6))
    cv.urect(105, 36, 108, 39, PB.c("steel", 5))
    for ry in range(23, 37, 2):
        cv.uset(5, ry, PB.c("white", 6))
        cv.uset(5, ry + 1, PB.c("red", 5))

    draw_heavy_wheel_9px(cv, 19, 35, style="fire", dual=True, arch_lt=PB.c("white", 6), arch_dk=PB.c("steel", 4))
    draw_heavy_wheel_9px(cv, 31, 35, style="fire", dual=True, arch_lt=PB.c("white", 6), arch_dk=PB.c("steel", 4))
    draw_heavy_wheel_9px(cv, 94, 35, style="fire", dual=False, arch_lt=PB.c("white", 6), arch_dk=PB.c("steel", 4))
    return cv.img


# ===========================================================================
# 8. `8x3` (`128x48`) Transit & Express Coaches (`bus-a`, `bus-c` × R/L)
# ===========================================================================

def _draw_bus_hvac_pod(cv: SideCanvas, u0: int, u1: int, accent: RGBA) -> None:
    """3D rooftop 3-louver HVAC/CNG pod (`y=6..15`) with NW shadow on `128x48` bus roof."""
    lx, rx = cv.uspan(u0, u1)
    cv.rect(lx + 1, 8, rx + 1, 16, PB.c("coolwhite", 2))
    cv.frame(lx, 6, rx, 15, PB.c("steel", 2))
    cv.hline(lx + 1, rx - 1, 7, PB.c("white", 6))
    cv.rect(lx + 1, 8, rx - 1, 12, PB.c("coolwhite", 5))
    step = max(5, (rx - lx - 4) // 3)
    for k in range(3):
        fx = lx + 2 + k * step
        if fx + 3 <= rx - 1:
            cv.rect(fx, 8, fx + 3, 11, PB.c("navy", 1))
            cv.hline(fx, fx + 2, 9, PB.c("steel", 4))
            cv.set(fx + 1, 10, PB.c("kuro", 1))
    cv.hline(lx + 1, rx - 1, 13, accent)
    cv.hline(lx + 1, rx - 1, 14, PB.c("coolwhite", 3))


def build_bus_8x3(style: str, facing_right: bool) -> Image.Image:
    """128x48 (`8x3`) grand 3/4 transit coaches (`bus-a` crimson/gold, `bus-c` cobalt/teal)."""
    cv = SideCanvas(128, 48, facing_right)
    is_metro = style == "a"
    c_main = PB.c("red", 4) if is_metro else PB.c("blue", 4)
    c_main_dk = PB.c("red", 3) if is_metro else PB.c("blue", 3)
    c_sec = PB.c("yellow", 4) if is_metro else PB.c("teal", 4)
    c_low = PB.c("maple", 1) if is_metro else PB.c("navy", 1)

    draw_side_shadow(cv, 4, 123, 42, 45)

    for y in range(7, 20):
        taper = 3 if y in (7, 8) else (1 if y in (9, 10) else 0)
        lx, rx = cv.uspan(5 + taper, 122 - taper)
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 7:
                col = PB.c("kuro", 0)
            elif y == 8:
                col = c_main
            elif y == 9:
                col = PB.c("white", 6)
            elif y in (10, 11):
                col = PB.c("coolwhite", 5)
            elif y in (12, 13, 14):
                col = PB.c("coolwhite", 4) if ((x - lx) % 20 != 0) else PB.c("coolwhite", 3)
            elif y in (15, 16):
                col = PB.c("coolwhite", 3)
            elif y == 17:
                col = c_sec
            elif y == 18:
                col = c_main if x < 96 else c_main_dk
            else:
                col = PB.c("white", 6)
            cv.set(x, y, col)

    for pu0, pu1 in ((18, 37), (53, 72), (88, 107)):
        _draw_bus_hvac_pod(cv, pu0, pu1, c_main)
    for hu in (42, 77):
        hlx, hrx = cv.uspan(hu, hu + 6)
        cv.rect(hlx + 1, 10, hrx + 1, 14, PB.c("coolwhite", 2))
        cv.frame(hlx, 9, hrx, 13, PB.c("steel", 3))
        cv.rect(hlx + 1, 10, hrx - 1, 12, PB.c("white", 6))

    lx_w, rx_w = cv.uspan(4, 123)
    for y in range(20, 41):
        for x in range(lx_w, rx_w + 1):
            if x in (lx_w, rx_w) or y == 40:
                col = PB.c("kuro", 0)
            elif y <= 28:
                col = c_main_dk
            elif y == 29:
                col = PB.c("steel", 6)
            elif is_metro:
                if y in (30, 31):
                    col = PB.c("white", 6) if y == 30 else PB.c("coolwhite", 5)
                elif y == 32:
                    col = c_sec
                elif y <= 37:
                    col = c_main if y <= 35 else c_main_dk
                else:
                    col = c_low
            else:
                sw = ((x - lx_w) // 3) + (y - 30) * 2
                if 14 <= sw <= 20:
                    col = c_sec
                elif 21 <= sw <= 28 or y in (34, 35):
                    col = c_main if y <= 34 else c_main_dk
                elif y <= 32:
                    col = PB.c("white", 6) if y == 30 else PB.c("coolwhite", 5)
                elif y <= 37:
                    col = PB.c("coolwhite", 4)
                else:
                    col = c_low
            cv.set(x, y, col)

    cv.urect(116, 19, 123, 29, PB.c("kuro", 0))
    paint_side_glass(cv, 117, 122, 22, 28)
    for du, dc in ((118, c_sec), (120, PB.c("white", 6)), (121, c_main)):
        cv.uset(du, 20, dc)
    cv.uhline(123, 125, 20, PB.c("white", 6))
    cv.uvline(125, 21, 24, PB.c("kuro", 0))
    cv.uvline(124, 21, 23, c_main)

    for du0, du1 in ((62, 71), (107, 114)):
        dlx, drx = cv.uspan(du0, du1)
        cv.frame(dlx, 20, drx, 39, PB.c("kuro", 0))
        mid = (dlx + drx) // 2
        for y in range(21, 39):
            for x in range(dlx + 1, drx):
                if x == mid:
                    col = PB.c("kuro", 1)
                elif y == 29:
                    col = PB.c("steel", 5)
                elif y < 29:
                    col = PB.c("glass", 5 if (x + y) % 6 == 0 else 2)
                else:
                    col = PB.c("glass", 1) if y <= 36 else c_sec
                cv.set(x, y, col)

    for wu0, wu1 in ((9, 60), (73, 105)):
        cv.urect(wu0, 20, wu1, 28, PB.c("kuro", 0))
        step = 13
        cur = wu0 + 1
        while cur + 4 <= wu1 - 1:
            nxt = min(wu1 - 1, cur + step - 2)
            paint_side_glass(cv, cur, nxt, 21, 27, headrest_u=(cur + 3, max(cur + 3, nxt - 3)))
            cur += step

    if not is_metro:
        for bu0, bu1 in ((35, 46), (48, 59), (75, 88)):
            blx3, brx3 = cv.uspan(bu0, bu1)
            cv.frame(blx3, 31, brx3, 38, PB.c("steel", 2))
            cv.set((blx3 + brx3) // 2, 36, PB.c("white", 6))

    for ly in (32, 34, 36):
        cv.uhline(7, 12, ly, PB.c("kuro", 1))
    cv.uvline(5, 31, 36, PB.c("red", 5))
    cv.uset(5, 34, PB.c("orange", 3))
    cv.urect(120, 33, 122, 35, PB.c("white", 6))
    cv.uset(121, 34, PB.c("glass", 6))

    if is_metro:
        draw_heavy_wheel_9px(cv, 26, 35, dual=True, arch_lt=c_main, arch_dk=c_low)
    else:
        draw_heavy_wheel_9px(cv, 21, 35, dual=True, arch_lt=c_main, arch_dk=c_low)
        draw_heavy_wheel_9px(cv, 31, 35, dual=True, arch_lt=c_main, arch_dk=c_low)
    draw_heavy_wheel_9px(cv, 98, 35, dual=False, arch_lt=c_main, arch_dk=c_low)
    return cv.img


# ===========================================================================
# 9. `2x2` (`32x32`) Scooters (`scooter-a..c` × R/L)
# ===========================================================================

def _draw_scooter_wheel(cv: SideCanvas, cu: int, y_top: int = 22) -> None:
    """Crisp 6x6 scooter tire (`y=22..27`) + 2x2 silver alloy hub."""
    cx = cv.sx(cu)
    x0 = cx - 2 if cv.facing_right else cx - 3
    spans = {0: (1, 4), 1: (0, 5), 2: (0, 5), 3: (0, 5), 4: (0, 5), 5: (1, 4)}
    for dy, (a, b) in spans.items():
        for dx in range(a, b + 1):
            if 2 <= dx <= 3 and 2 <= dy <= 3:
                col = PB.c("white", 6) if (dx == 2 and dy == 2) else PB.c("steel", 5)
            elif dy <= 1 and dx <= 2:
                col = PB.c("kuro", 2)
            else:
                col = PB.c("kuro", 0)
            cv.set(x0 + dx, y_top + dy, col)


def build_scooter_2x2(style: str, facing_right: bool) -> Image.Image:
    """32x32 (`2x2`) crisp 3/4 scooters (`a` white commuter, `b` delivery box, `c` cobalt/red sport)."""
    cv = SideCanvas(32, 32, facing_right)
    draw_side_shadow(cv, 4, 27, 26, 29)

    pr = PAINT_RAMPS["white"] if style in ("a", "b") else PAINT_RAMPS["navy"]

    # Wheels (`u=8` rear, `u=24` front, `y=22..27`) + center stand (`u=15, y=25..27`)
    _draw_scooter_wheel(cv, 8, 22)
    _draw_scooter_wheel(cv, 24, 22)
    cv.uvline(15, 25, 27, PB.c("kuro", 1))

    # Front fender (`u=22..27, y=19..22`) & framed step-through floorboard (`u=11..22, y=21..24`)
    cv.uframe(22, 19, 27, 21, PB.c("kuro", 0))
    cv.uhline(22, 26, 20, pr.spec if style != "c" else PB.c("red", 5))
    cv.uframe(11, 21, 22, 24, PB.c("kuro", 0))
    cv.uhline(12, 21, 22, PB.c("steel", 5))  # 3/4 sunlit foot-deck top plane!
    cv.uhline(12, 21, 23, PB.c("kuro", 2))

    # Sculpted rear engine cowling (`u=4..16, y=17..23`) with crisp dark contour + ruby taillight
    cv.uframe(5, 17, 16, 23, PB.c("kuro", 0))
    cv.urect(6, 18, 15, 22, pr.light)
    cv.uhline(6, 15, 18, pr.spec)
    cv.uhline(6, 15, 22, pr.mid)
    if style == "b":
        cv.uhline(7, 15, 20, PB.c("teal", 4))
    elif style == "c":
        cv.uhline(7, 15, 20, PB.c("red", 5))
        cv.uhline(3, 7, 16, PB.c("red", 4))
    cv.urect(4, 18, 5, 20, PB.c("red", 5))
    cv.uset(5, 20, PB.c("orange", 4))

    # Broad 3/4 Stepped Saddle Seat Top Plane (`u=8..17, y=14..17`)!
    seat_hi = PB.c("cedar", 5) if style == "a" else PB.c("kuro", 4)
    seat_mid = PB.c("cedar", 4) if style == "a" else PB.c("kuro", 3)
    seat_lo = PB.c("cedar", 2) if style == "a" else PB.c("kuro", 1)
    cv.uframe(8, 14, 17, 17, PB.c("kuro", 0))
    cv.uhline(9, 16, 14, seat_hi)
    cv.uhline(9, 16, 15, seat_mid)
    cv.uhline(9, 16, 16, seat_lo)
    if style == "c":
        cv.uhline(10, 12, 15, PB.c("red", 4))

    if style == "a":
        cv.uhline(5, 8, 15, PB.c("white", 6))
        cv.uset(5, 16, PB.c("steel", 4))
    elif style == "b":
        # Prominent 3D Insulated Delivery Top Box (`u=3..11, y=8..16`) with visible 3/4 top lid!
        blx, brx = cv.uspan(3, 11)
        cv.frame(blx, 8, brx, 16, PB.c("kuro", 0))
        cv.hline(blx + 1, brx - 1, 9, PB.c("white", 6))       # Sunlit 3/4 top lid
        cv.hline(blx + 1, brx - 1, 10, PB.c("teal", 5))       # Teal lid center
        cv.hline(blx + 1, brx - 1, 11, PB.c("white", 6))      # Near lid bevel
        cv.rect(blx + 1, 12, brx - 1, 15, PB.c("teal", 3))    # Side wall
        cv.hline(blx + 1, brx - 1, 13, PB.c("white", 6))      # Reflective delivery stripe
        cv.set((blx + brx) // 2, 14, PB.c("yellow", 4))

    # Front leg-shield fairing & steering column (`u=20..26, y=11..21`) with crisp dark outline
    for y in range(11, 22):
        fu = 20 + (21 - y) // 4
        cv.uset(fu - 1, y, PB.c("kuro", 0))
        cv.uhline(fu, fu + 3, y, pr.spec if y <= 14 else pr.light)
        cv.uset(fu + 4, y, PB.c("kuro", 0))
    # Bright halo headlamp (`u=25..27, y=12..14`) + amber turn dot
    cv.urect(25, 12, 27, 13, PB.c("white", 6))
    cv.uset(26, 13, PB.c("glass", 6))
    cv.uset(25, 15, PB.c("orange", 4))
    # Handlebar grip (`u=19..22, y=10`) + mirror stalk (`u=21, y=7..9`) + windscreen
    cv.uhline(19, 22, 10, PB.c("kuro", 0))
    cv.uvline(21, 7, 9, PB.c("steel", 5))
    cv.uset(21, 7, PB.c("white", 6))
    if style == "c":
        cv.uhline(22, 24, 8, PB.c("glass", 5))
        cv.uhline(23, 25, 9, PB.c("glass", 2))
        cv.uhline(23, 25, 10, PB.c("kuro", 1))
    else:
        cv.uvline(23, 8, 10, PB.c("glass", 5))

    return cv.img


# ===========================================================================
# Kit ID Dispatcher & QA Sheet Builder
# ===========================================================================

def parse_and_build(kit_id: str, w: int, h: int) -> Image.Image:
    """Dispatch any of the 191 `mc-veh-*` kit IDs to its exact unified 3/4 builder."""
    assert kit_id.startswith("mc-veh-"), kit_id
    rest = kit_id[len("mc-veh-"):]

    facing_right = True
    if rest.endswith("-l"):
        facing_right = False
        rest = rest[:-2]

    color_name = "default"
    for cname in ("black", "navy", "red", "white", "beige", "green"):
        suf = f"-{cname}"
        if rest.endswith(suf):
            color_name = cname
            rest = rest[: -len(suf)]
            break

    if rest.startswith("sedan-"):
        style = rest.split("-")[1]
        im = build_sedan_5x3(style, color_name, facing_right)
    elif rest == "car2-b":
        im = build_sedan_5x3("car2-b", color_name, facing_right)
    elif rest == "taxi-a":
        im = build_sedan_5x3("taxi-a", "default", facing_right)
    elif rest in ("car2-a", "car2-c", "police-a", "police-b", "police-c", "taxi-b"):
        im = build_lowcar_5x2(rest, color_name, facing_right)
    elif rest.startswith("car-front-"):
        style = rest.split("-")[-1]
        im = build_car_front_3x3(style, color_name)
    elif rest.startswith("car-back-"):
        style = rest.split("-")[-1]
        im = build_car_back_3x3(style, color_name)
    elif rest.startswith("van-"):
        style = rest.split("-")[1]
        im = build_van_5x3(style, facing_right)
    elif rest.startswith("truck-"):
        style = rest.split("-")[1]
        im = build_truck_6x3(style, facing_right)
    elif rest.startswith("ambulance-"):
        style = rest.split("-")[1]
        im = build_ambulance_6x3(style, facing_right)
    elif rest.startswith("firetruck-"):
        style = rest.split("-")[1]
        im = build_firetruck_7x3(style, facing_right)
    elif rest.startswith("bus-"):
        style = rest.split("-")[1]
        im = build_bus_8x3(style, facing_right)
    elif rest.startswith("scooter-"):
        style = rest.split("-")[1]
        im = build_scooter_2x2(style, facing_right)
    else:
        raise ValueError(f"Unhandled mc-veh-* kit ID: {kit_id} (base={rest!r})")

    assert im.size == (w * TILE, h * TILE), f"{kit_id}: expected {(w * TILE, h * TILE)}, got {im.size}"
    return im


def build_qa_showcase(rendered: dict[str, Image.Image]) -> None:
    """Render a crisp 2x visual QA sheet covering all base archetypes, 7 colors, front/back & R/L."""
    sections: list[tuple[str, list[str]]] = [
        ("1. 5x3 Sedans (sedan-a..e, car2-b, taxi-a) - Base R & Sample L", [
            "mc-veh-sedan-a", "mc-veh-sedan-a-l", "mc-veh-sedan-b", "mc-veh-sedan-c",
            "mc-veh-sedan-d", "mc-veh-sedan-e", "mc-veh-car2-b", "mc-veh-taxi-a", "mc-veh-taxi-a-l",
        ]),
        ("2. 7 Body Color Ramps Showcase (sedan-a R)", [
            "mc-veh-sedan-a", "mc-veh-sedan-a-black", "mc-veh-sedan-a-navy", "mc-veh-sedan-a-red",
            "mc-veh-sedan-a-white", "mc-veh-sedan-a-beige", "mc-veh-sedan-a-green",
        ]),
        ("3. 5x2 Low-Roof Cars, Police Cruisers & Tokyo Taxi (R & L)", [
            "mc-veh-car2-a", "mc-veh-car2-a-red-l", "mc-veh-car2-c", "mc-veh-car2-c-navy-l",
            "mc-veh-police-a", "mc-veh-police-a-l", "mc-veh-police-b", "mc-veh-police-c",
            "mc-veh-taxi-b", "mc-veh-taxi-b-l",
        ]),
        ("4. 3x3 Unified Vertical Cars (South Front a/c & North Back a/b/c across colors)", [
            "mc-veh-car-front-a", "mc-veh-car-front-a-black", "mc-veh-car-front-a-red", "mc-veh-car-front-a-white",
            "mc-veh-car-front-c", "mc-veh-car-front-c-navy", "mc-veh-car-front-c-green",
            "mc-veh-car-back-a", "mc-veh-car-back-a-white", "mc-veh-car-back-b", "mc-veh-car-back-b-navy",
            "mc-veh-car-back-c", "mc-veh-car-back-c-red", "mc-veh-car-back-c-beige",
        ]),
        ("5. 5x3 Vans & 6x3 Box Trucks (R & L)", [
            "mc-veh-van-a", "mc-veh-van-a-l", "mc-veh-van-b", "mc-veh-van-c",
            "mc-veh-truck-a", "mc-veh-truck-a-l", "mc-veh-truck-b", "mc-veh-truck-c",
        ]),
        ("6. 6x3 Ambulances & 7x3 Fire Engines (R & L)", [
            "mc-veh-ambulance-a", "mc-veh-ambulance-a-l", "mc-veh-ambulance-b", "mc-veh-ambulance-c",
            "mc-veh-firetruck-a", "mc-veh-firetruck-a-l", "mc-veh-firetruck-b", "mc-veh-firetruck-c",
        ]),
        ("7. 8x3 Grand Transit Coaches & 2x2 Scooters (R & L)", [
            "mc-veh-bus-a", "mc-veh-bus-a-l", "mc-veh-bus-c", "mc-veh-bus-c-l",
            "mc-veh-scooter-a", "mc-veh-scooter-a-l", "mc-veh-scooter-b", "mc-veh-scooter-b-l",
            "mc-veh-scooter-c", "mc-veh-scooter-c-l",
        ]),
    ]

    scale = 2
    max_w = 1360
    placements: list[tuple[str, int, int, Image.Image | None]] = []
    cur_y = 16
    for title, ids in sections:
        placements.append((title, 16, cur_y, None))
        cur_y += 20
        x = 16
        row_h = 0
        for kid in ids:
            im = rendered[kid]
            s = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
            cell_w = max(s.width, len(kid[7:]) * 6 + 8)
            if x + cell_w > max_w - 16:
                x = 16
                cur_y += row_h + 26
                row_h = 0
            placements.append((kid[7:], x, cur_y, s))
            x += cell_w + 18
            row_h = max(row_h, s.height + 16)
        cur_y += row_h + 22

    sheet = Image.new("RGBA", (max_w, cur_y + 12), (48, 48, 63, 255))
    draw = ImageDraw.Draw(sheet)
    for label, px_x, px_y, sim in placements:
        if sim is None:
            draw.text((px_x, px_y), label, fill=(238, 242, 242, 255))
        else:
            draw.text((px_x, px_y), label, fill=(196, 202, 214, 255))
            sheet.paste(sim, (px_x, px_y + 14), sim)

    QA_PATH.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(QA_PATH)
    print(f"Saved 2x QA showcase sheet ({sheet.width}x{sheet.height}) -> {QA_PATH}")


def main() -> None:
    ts = json.loads(TS_PATH.read_text(encoding="utf-8"))
    kits = [k for k in ts["structureKits"] if k["id"].startswith("mc-veh-")]
    assert len(kits) == 191, f"Expected 191 mc-veh-* kits, got {len(kits)}"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rendered: dict[str, Image.Image] = {}
    reports: list[SpriteReport] = []
    seen_hashes: dict[str, str] = {}

    for k in kits:
        kid = k["id"]
        w, h = int(k["width"]), int(k["height"])
        im = parse_and_build(kid, w, h)
        out_path = OUT_DIR / f"{kid}.png"
        im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, ALLOWED_RGB, forbid_pure_black=True)
        if not rep.ok:
            raise AssertionError(f"{kid} FAILED verify_sprite: {rep.errors}")
        if rep.pixel_sha256 in seen_hashes:
            raise AssertionError(f"Duplicate pixel_sha256 between {kid} and {seen_hashes[rep.pixel_sha256]}")
        seen_hashes[rep.pixel_sha256] = kid
        rendered[kid] = im
        reports.append(rep)

    assert len(reports) == 191
    min_cols = min(r.unique_colors for r in reports)
    max_cols = max(r.unique_colors for r in reports)
    print(
        f"VERIFIED ALL {len(reports)}/191 mc-veh-* sprites: "
        f"pv=0, av=0, pure_black=0, unique_hashes={len(seen_hashes)}, "
        f"colors_range={min_cols}..{max_cols}"
    )
    build_qa_showcase(rendered)


if __name__ == "__main__":
    main()
