#!/usr/bin/env python3
"""G29 — Authentic object-gen-v2 Gold Standard Jianghu Market Stalls & Arena Props.

Produces ONLY these 6 strict 3/4 top-down pixel-art sprites for `murim-wuxia`:
  1. mu-w12-spectator-stand-n.png     (6x4 = 96x64px)
     Martial Tournament VIP Viewing Dais (`비무대회 귀빈 관람 단상`):
     crimson-and-gold silk canopy (`red`/`yellow`) on lacquered pillars, raised
     stone-and-wood 3/4 platform with carved armchair seats, tea table, martial
     alliance banners & bronze incense burners.
  2. mu-w12-tea-stall-canopy.png      (4x3 = 64x48px)
     Mountain-Pass Jianghu Roadside Tea Stall (`강호 고갯길 차막 노점`):
     slanted bamboo-and-indigo cloth awning (`straw`/`navy`/`wood`) with
     fluttering `茶` pennant, brick stove boiling brass kettle, stacked celadon
     teabowls (`teal`), wooden table & stools.
  3. mu-w12-diviner-stall.png         (3x3 = 48x48px)
     Fortune-Teller & Physiognomist Booth (`강호 산명가 점술 좌판`):
     tall bamboo pole flying white cloth banner (`white`/`navy` Bagua trigram
     emblem, NO fake squiggles!), cloth-draped 3/4 table with bamboo divination
     stick cylinder, tortoise shell, inkbrush & scroll.
  4. mu-w12-weapon-rack-outdoor.png   (4x2 = 64x32px)
     Eighteen-Arms Martial Weapon Rack (`연무장 야외 십팔반병기 거치대`):
     carved heavy darkwood stand (`darkwood`/`wood`) holding upright gleaming
     polearms — crescent guandao, red-tasseled spear, monk spade, halberd &
     broadswords (`steel`/`red`/`yellow`).
  5. mu-w12-wine-jar-pyramid.png      (3x2 = 48x32px)
     Stacked Shaoxing Wine Jars (`소흥주 붉은 봉인 술독 더미`):
     6 plump glazed brown earthenware wine amphorae (`brick`/`earth`/`cha` with
     specular ceramic highlights) tied at the neck with pleated crimson cloth
     seals (`red`) & red diamond `酒` labels on wooden pallet.
  6. mu-w12-horse-tethering-post.png  (4x2 = 64x32px)
     Inn Hitching Post & Water Trough (`객잔 앞 여물통과 말뚝`):
     carved stone dragon/lion-head hitching pillars (`stone`) with timber
     tie-rail & hemp reins beside a hollowed wooden water trough (`wood`/`teal`
     water) & golden fodder basket (`straw`).

Strict Art Rules Enforced:
  - Locked palette (`harness/object-gen-v2/palettes/murim-wuxia.json`), pv=0, av=0, #000000=0.
  - Material-specific [0] ramp outlines (`darkwood[0]`, `wood[0]`, `stone[0]`, `red[0]`,
    `navy[0]`, `steel[0]`, `straw[0]`, `brick[0]`, `cha[0]`).
  - Unmistakable 3/4 top planes (25-45% top visibility), zero empty interior pinholes,
    zero fake squiggle text, and grounded 2-tone contact shadows (`asphalt[0]` + `pavement[1]`).
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
DEFAULT_STAGE_DIR = REPO_ROOT / "tiledata" / "murim-wuxia" / "ogv2-w12" / "_stage_g29"

if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def det_hash(x: int, y: int, seed: int = 17) -> int:
    """Deterministic integer hash for subtle surface grain without random drift."""
    n = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0x7FFFFFFF


# ===========================================================================
# Locked Palette Bank & Strict Binary-Alpha Pixel Canvas
# ===========================================================================


class PaletteBank:
    """Typed ramp lookup around murim-wuxia.json returning exact opaque RGBA colors."""

    def __init__(self, json_path: Path) -> None:
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            self.ramps[name] = [self._hex_to_rgba(h) for h in hex_list]

    @staticmethod
    def _hex_to_rgba(h: str) -> RGBA:
        s = h.strip().lstrip("#")
        return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> list[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Integer-grid RGBA pixel canvas with crisp 3/4 geometry & shading helpers."""

    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.buf: list[RGBA] = [CLEAR] * (width * height)

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def get(self, x: int, y: int) -> RGBA:
        if not self.in_bounds(x, y):
            return CLEAR
        return self.buf[y * self.w + x]

    def is_opaque(self, x: int, y: int) -> bool:
        return self.get(x, y)[3] == 255

    def px(self, x: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if not self.in_bounds(x, y):
            return
        idx = y * self.w + x
        if only_empty and self.buf[idx][3] != 0:
            return
        self.buf[idx] = color

    def hline(self, x0: int, x1: int, y: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def vline(self, x: int, y0: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color, only_empty=only_empty)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color, only_empty=only_empty)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: RGBA,
        fill: RGBA | None = None,
    ) -> None:
        if fill is not None and x1 - x0 >= 2 and y1 - y0 >= 2:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA, *, only_empty: bool = False) -> None:
        """Crisp integer Bresenham line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, color, only_empty=only_empty)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_polygon(
        self,
        pts: list[tuple[float, float]],
        shader: Callable[[int, int], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        """Scanline polygon fill with custom pixel shader."""
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            sy = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= sy < y2) or (y2 <= sy < y1):
                    t = (sy - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] + 0.5)))
                for x in range(xa, xb + 1):
                    col = shader(x, y)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def fill_ellipse(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        shader: Callable[[int, int, float, float], RGBA | None],
        *,
        only_empty: bool = False,
    ) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            ny = (y - cy) / max(0.001, ry)
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.001, rx)
                if nx * nx + ny * ny <= 1.0:
                    col = shader(x, y, nx, ny)
                    if col is not None:
                        self.px(x, y, col, only_empty=only_empty)

    def contact_shadow_rounded_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        inner: RGBA,
        outer: RGBA,
    ) -> None:
        """2-tone rounded-corner contact shadow band beneath structures & stalls."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx_edge = min(x - x0, x1 - x)
                dy_edge = min(y - y0, y1 - y)
                if dx_edge == 0 and dy_edge == 0:
                    continue
                if dx_edge + dy_edge <= 1 and (y1 - y0) >= 3:
                    continue
                is_rim = dx_edge <= 1 or dy_edge == 0
                self.px(x, y, outer if is_rim else inner, only_empty=True)

    def stamp_pattern(
        self,
        ox: int,
        oy: int,
        rows: list[str],
        legend: dict[str, RGBA],
    ) -> None:
        """Stamp an ASCII pixel glyph/pattern using exact palette colors."""
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                col = legend.get(ch)
                if col is not None:
                    self.px(ox + dx, oy + dy, col)

    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img


# ===========================================================================
# 1. mu-w12-spectator-stand-n.png (6x4 = 96x64px)
#    Martial Tournament VIP Viewing Dais (`비무대회 귀빈 관람 단상`):
#    crimson-and-gold silk canopy (`red`/`yellow`) on lacquered pillars, raised
#    stone-and-wood 3/4 platform with carved armchair seats, tea table, martial
#    alliance banners & bronze incense burners.
# ===========================================================================


def _draw_martial_alliance_banner(
    cv: PixelCanvas,
    pal: PaletteBank,
    px0: int,
    *,
    facing_right: bool,
) -> None:
    """Tall flanking martial alliance banner (`무림맹 깃발`) with stone base & spear finial."""
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    yellow = pal.ramp("yellow")
    navy = pal.ramp("navy")
    wood = pal.ramp("wood")
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")

    pole_x = px0 + (1 if facing_right else 5)
    bx0 = px0 + (2 if facing_right else 0)
    bx1 = bx0 + 4

    # Carved stone banner drum pedestal (y=52..58)
    sx0 = pole_x - 2
    sx1 = pole_x + 2
    cv.hline(sx0 + 1, sx1 - 1, 52, stone[0])
    for y in range(53, 58):
        cv.px(sx0, y, stone[0])
        cv.px(sx1, y, stone[0])
        for x in range(sx0 + 1, sx1):
            if y == 53:
                cv.px(x, y, stone[6] if x <= pole_x else stone[4])
            elif y == 57:
                cv.px(x, y, stone[1])
            else:
                cv.px(x, y, stone[5] if x < pole_x else (stone[3] if x == pole_x else stone[2]))
    cv.hline(sx0, sx1, 58, stone[0])

    # Lacquered banner pole (y=13..52) + gleaming spearhead finial (y=9..13)
    for y in range(13, 53):
        cv.px(pole_x, y, wood[4] if y % 5 != 0 else yellow[4])
        side_outline = pole_x - 1 if facing_right else pole_x + 1
        cv.px(side_outline, y, wood[0], only_empty=True)

    # Spear finial + crimson horsehair tuft
    cv.px(pole_x, 9, steel[6])
    cv.px(pole_x - 1, 10, steel[0])
    cv.px(pole_x, 10, steel[5])
    cv.px(pole_x + 1, 10, steel[0])
    cv.px(pole_x - 1, 11, yellow[3])
    cv.px(pole_x, 11, yellow[5])
    cv.px(pole_x + 1, 11, yellow[2])
    cv.px(pole_x - 1, 12, red[4])
    cv.px(pole_x, 12, red[3])
    cv.px(pole_x + 1, 12, red[2])

    # Horizontal gilded banner arm (y=14..15)
    arm_l = min(pole_x - 1, bx0)
    arm_r = max(pole_x + 1, bx1 + 1)
    cv.hline(arm_l, arm_r, 14, wood[0])
    cv.hline(arm_l, arm_r, 15, yellow[4])
    cv.px(arm_l, 15, yellow[5])
    cv.px(arm_r, 15, yellow[2])

    # Vertical swallowtail silk banner (bx0..bx1, y=16..48)
    for y in range(16, 49):
        for x in range(bx0, bx1 + 1):
            dx = x - bx0  # 0..4
            # Swallowtail notch at bottom (y=45..48)
            if y >= 45 and dx == 2:
                continue
            if y >= 47 and dx in (1, 3):
                continue

            if x in (bx0, bx1) or y == 16 or (y == 44 and dx == 2) or y == 48:
                cv.px(x, y, navy[0] if x == bx1 else red[0])
                continue

            # Gold brocade top/bottom trim bands
            if y in (17, 18, 42, 43):
                cv.px(x, y, yellow[5] if dx == 1 else (yellow[4] if dx == 2 else yellow[3]))
                continue

            # Central navy geometric diamond-and-sword emblem panel (y=23..35, NO squiggles!)
            if 23 <= y <= 35:
                cy_d = abs(y - 29)
                if cy_d <= 5 and dx in (1, 2, 3):
                    if cy_d in (0, 5) and dx == 2:
                        cv.px(x, y, yellow[5])
                    elif cy_d in (2, 3) and dx in (1, 3):
                        cv.px(x, y, yellow[4])
                    elif dx == 2 and 1 <= cy_d <= 4:
                        cv.px(x, y, yellow[5] if cy_d <= 2 else yellow[3])
                    else:
                        cv.px(x, y, navy[2] if dx == 1 else navy[1])
                    continue

            # Lush crimson silk body with fold shading
            if dx == 1:
                cv.px(x, y, red[4] if (y % 6 < 4) else red[3])
            elif dx == 2:
                cv.px(x, y, red[3] if (y % 5 < 3) else maple[3])
            else:
                cv.px(x, y, maple[2])


def _draw_dais_stone_plinth_and_stairs(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Raised cut-stone dais foundation (y=46..60) with central crimson carpet stairs."""
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    yellow = pal.ramp("yellow")
    moss = pal.ramp("moss")

    # Main raised ashlar granite plinth (x=7..88, y=46..60)
    cv.hline(7, 88, 46, stone[0])
    # Sunlit molded stone cornice lip (y=47..48) + under-lip shadow (y=49)
    for x in range(7, 89):
        if x in (7, 88):
            cv.px(x, 47, stone[0])
            cv.px(x, 48, stone[0])
            cv.px(x, 49, stone[0])
        else:
            lit = 1 if x < 44 else (0 if x < 72 else -1)
            cv.px(x, 47, stone[min(6, 6 + min(0, lit))])
            cv.px(x, 48, stone[max(3, 5 + lit)])
            cv.px(x, 49, stone[1] if x > 48 else stone[2])

    # Staggered ashlar granite courses (y=50..59) + carved corner pilasters
    for y in range(50, 60):
        course = (y - 50) // 3
        in_c = (y - 50) % 3
        stagger = (course % 2) * 5
        for x in range(7, 89):
            if x in (7, 88):
                cv.px(x, y, stone[0])
                continue
            # Corner carved granite pilasters (x=8..12 and x=83..87)
            if 8 <= x <= 12 or 83 <= x <= 87:
                is_left = x <= 12
                lx = (x - 8) if is_left else (x - 83)
                if lx in (0, 4):
                    cv.px(x, y, stone[1])
                elif y in (50, 58):
                    cv.px(x, y, stone[5] if is_left else stone[4])
                else:
                    base_idx = 5 if (is_left and lx == 1) else (4 if lx <= 2 else 2)
                    cv.px(x, y, stone[base_idx])
                continue

            # Horizontal & vertical mortar lines (subtle 1-2 step difference)
            if in_c == 0:
                cv.px(x, y, stone[2] if x < 48 else stone[1])
                continue
            if (x + stagger) % 9 == 0:
                cv.px(x, y, stone[1])
                continue

            block_id = (x + stagger) // 9
            h = det_hash(block_id, course, 29)
            # Subtle mossy crevice near lower plinth
            if y >= 57 and (h % 13 == 0) and in_c == 2:
                cv.px(x, y, moss[2])
                continue

            lit = 1 if x < 36 else (0 if x < 64 else -1)
            if in_c == 1:
                idx = max(2, min(6, 4 + lit + (h % 2)))
                cv.px(x, y, stone[idx] if (h % 3 != 0) else flag[min(5, idx)])
            else:
                idx = max(2, min(5, 3 + lit + (h % 2)))
                cv.px(x, y, flag[min(5, idx)] if (h % 2 == 0) else stone[idx])

    # Bottom molded stone base sill (y=60)
    cv.hline(6, 89, 59, stone[2])
    cv.px(6, 59, stone[0])
    cv.px(89, 59, stone[0])
    cv.hline(6, 89, 60, stone[0])

    # Central Grand Stone Staircase (x=37..58, y=46..61) + Crimson & Gold Brocade Runner
    # Stone step-cheek walls (x=37..40 and x=55..58)
    for y in range(46, 62):
        step_out = (y - 46) // 5  # widens slightly by 1px toward bottom
        lx0 = 38 - min(1, step_out)
        rx1 = 57 + min(1, step_out)
        for x in range(lx0, 41):
            if x == lx0 or y == 61:
                cv.px(x, y, stone[0])
            elif y in (46, 50, 54, 58):
                cv.px(x, y, stone[6])
            else:
                cv.px(x, y, stone[4] if x < 40 else stone[2])
        for x in range(55, rx1 + 1):
            if x == rx1 or y == 61:
                cv.px(x, y, stone[0])
            elif y in (46, 50, 54, 58):
                cv.px(x, y, stone[5])
            else:
                cv.px(x, y, stone[3] if x < 57 else stone[2])

    # Stepped treads & risers (x=41..54, y=46..61): stone margins + central crimson/gold carpet
    for y in range(46, 61):
        step_phase = (y - 46) % 3  # 0,1 = sunlit tread, 2 = shaded riser
        for x in range(41, 55):
            if x in (41, 54):
                # Exposed cut-stone step margin
                cv.px(x, y, stone[5] if step_phase == 0 else (stone[4] if step_phase == 1 else stone[1]))
            elif x in (42, 53):
                # Golden brocade carpet border
                cv.px(x, y, yellow[5] if step_phase == 0 else (yellow[4] if step_phase == 1 else yellow[2]))
            else:
                # Imperial crimson silk runner with subtle center medallion weave
                center_weave = (x in (47, 48)) and (step_phase == 1)
                if step_phase == 0:
                    cv.px(x, y, red[4] if x < 49 else red[3])
                elif step_phase == 1:
                    cv.px(x, y, yellow[3] if center_weave else (red[3] if x < 49 else maple[3]))
                else:
                    cv.px(x, y, red[1] if x < 49 else maple[1])
    cv.hline(37, 58, 61, stone[0])


def _draw_bronze_incense_burner(cv: PixelCanvas, pal: PaletteBank, cx: int, by: int) -> None:
    """Sculpted tripod bronze incense burner (`청동 삼족 향로`) on stone plinth + smoke wisps."""
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    straw = pal.ramp("straw")
    red = pal.ramp("red")
    wood = pal.ramp("wood")
    stone = pal.ramp("stone")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")

    # Small carved stone pedestal block (by-2 .. by)
    cv.hline(cx - 3, cx + 3, by - 2, stone[5])
    cv.px(cx - 3, by - 2, stone[0])
    cv.px(cx + 3, by - 2, stone[0])
    cv.hline(cx - 3, cx + 3, by - 1, stone[3])
    cv.px(cx - 3, by - 1, stone[0])
    cv.px(cx + 3, by - 1, stone[0])
    cv.hline(cx - 3, cx + 3, by, stone[0])

    # Three bronze tripod legs (by-4 .. by-2)
    for lx in (cx - 2, cx, cx + 2):
        cv.px(lx, by - 3, wood[0] if lx == cx + 2 else yellow[1])
        cv.px(lx, by - 4, yellow[3] if lx < cx else yellow[2])

    # Plump bronze cauldron belly + twin lion-ear loop handles (by-8 .. by-5)
    for dy, hw in ((-5, 2), (-6, 3), (-7, 3), (-8, 2)):
        y = by + dy
        cv.px(cx - hw - 1, y, yellow[0])
        cv.px(cx + hw + 1, y, yellow[0])
        for x in range(cx - hw, cx + hw + 1):
            rel = x - cx
            if dy == -8:
                # Open incense ash & glowing ember rim!
                cv.px(x, y, red[4] if rel == 0 else (straw[4] if rel < 0 else yellow[2]))
            else:
                if rel <= -2:
                    cv.px(x, y, yellow[5])
                elif rel == -1:
                    cv.px(x, y, yellow[4])
                elif rel == 0:
                    cv.px(x, y, orange[3] if dy == -6 else yellow[3])
                elif rel == 1:
                    cv.px(x, y, yellow[2])
                else:
                    cv.px(x, y, yellow[1])

    # Lion-ear side handles at by-7..by-8
    cv.px(cx - 4, by - 7, yellow[4])
    cv.px(cx - 4, by - 8, yellow[5])
    cv.px(cx + 4, by - 7, yellow[2])
    cv.px(cx + 4, by - 8, yellow[3])

    # Pierced bronze dome lid + lotus knob (by-10 .. by-9)
    cv.hline(cx - 2, cx + 2, by - 9, yellow[4])
    cv.px(cx - 2, by - 9, yellow[0])
    cv.px(cx + 2, by - 9, yellow[0])
    cv.px(cx - 1, by - 9, yellow[5])
    cv.px(cx, by - 10, yellow[5])

    # Delicate opaque incense smoke wisps curling upward
    cv.px(cx, by - 12, white[5])
    cv.px(cx + 1, by - 13, cwhite[4])
    cv.px(cx, by - 15, cwhite[5])


def _draw_dais_34_deck_and_interior(cv: PixelCanvas, pal: PaletteBank) -> None:
    """True 3/4 recessed wooden deck, shaded canopy backdrop, VIP armchairs, tea table & drum/gong."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    fwood = pal.ramp("floorwood")
    cedar = pal.ramp("cedar")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    teal = pal.ramp("teal")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    ink = pal.ramp("ink")

    # 1) Deep shaded back silk curtain & coffered under-canopy backdrop (x=12..83, y=20..35)
    # Eliminates any hollow white holes inside the pavilion!
    for y in range(20, 36):
        for x in range(12, 84):
            if y <= 22:
                # Deep coffered beam shadow beneath valance
                cv.px(x, y, dwood[0] if y == 20 else dwood[1])
                continue
            # Draped imperial plum-crimson back tapestry panels separated by darkwood mullions
            if x in (12, 33, 62, 83):
                cv.px(x, y, dwood[2] if x < 50 else dwood[1])
            elif 34 <= x <= 61:
                # Central honor screen behind Grandmaster throne: dark lacquer + gold lattice border
                if x in (35, 60) or y in (23, 34):
                    cv.px(x, y, yellow[2] if (x + y) % 2 == 0 else dwood[3])
                else:
                    pleat = (x % 4 == 0)
                    cv.px(x, y, maple[2] if not pleat else maple[1])
            else:
                # Side silk curtain panels with vertical folds
                fold = (x % 3)
                cv.px(x, y, maple[1] if fold == 0 else (ink[1] if y < 26 else dwood[2]))

    # 2) True 3/4 Foreshortened Stage Plank Floor (y=34..45, widening from x=12..83 to x=8..87)
    for y in range(34, 46):
        t = (y - 34) / 11.0
        xl = int(round(12 - 4 * t))
        xr = int(round(83 + 4 * t))
        board_row = (y - 34) % 3
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.px(x, y, dwood[0])
                continue
            # Central crimson-and-gold aisle carpet leading to stairs (x=41..54)
            if 41 <= x <= 54 and y >= 36:
                if x in (41, 54):
                    cv.px(x, y, yellow[4] if y > 38 else yellow[3])
                else:
                    cv.px(x, y, red[3] if (x < 49 and y > 38) else maple[3])
                continue

            # Sunlit 3/4 floorboards with plank seams & under-roof depth gradient
            seam = (board_row == 0) or ((x + (y // 3) * 7) % 12 == 0)
            if y <= 36:
                cv.px(x, y, dwood[2] if seam else dwood[3])
            elif y <= 40:
                cv.px(x, y, dwood[3] if seam else wood[3])
            else:
                lit = 1 if x < 42 else 0
                cv.px(x, y, wood[2] if seam else fwood[min(4, 2 + lit)])

    # 3) Ceremonial Tournament War Drum (left, x=14..21, y=27..38) & Bronze Gong (right, x=74..81, y=26..38)
    # Left Crimson War Drum (`전투 북`) on carved stand
    cv.vline(15, 34, 38, dwood[0])
    cv.vline(20, 34, 38, dwood[0])
    cv.hline(14, 21, 38, dwood[2])
    # 3/4 drum barrel (crimson body at left + taut cream rawhide head facing right-front)
    for y in range(28, 36):
        for x in range(14, 22):
            dx = x - 18.0
            dy = y - 31.5
            if dx * dx / 15.0 + dy * dy / 13.5 <= 1.0:
                if x <= 16:
                    cv.px(x, y, red[4] if y < 32 else red[2])
                else:
                    hd = math.hypot((x - 18.5) / 2.6, (y - 31.5) / 3.2)
                    if hd > 0.82:
                        cv.px(x, y, red[1] if y > 31 else yellow[4])
                    elif hd < 0.32:
                        cv.px(x, y, red[3])
                    else:
                        cv.px(x, y, cream[6] if y < 32 else cream[4])

    # Right Golden Bronze Tournament Gong (`동징`) in timber frame (x=74..81, y=26..38)
    cv.hline(73, 82, 26, dwood[0])
    cv.hline(73, 82, 27, wood[4])
    cv.vline(74, 27, 38, wood[2])
    cv.vline(81, 27, 38, dwood[1])
    cv.px(76, 28, red[3])
    cv.px(79, 28, red[3])
    for y in range(29, 36):
        for x in range(75, 81):
            d = math.hypot(x - 77.5, y - 32.0)
            if d <= 3.0:
                if d >= 2.3:
                    cv.px(x, y, yellow[1])
                elif d <= 0.9:
                    cv.px(x, y, orange[4])
                else:
                    cv.px(x, y, yellow[5] if (x + y) < 109 else yellow[3])

    # 4) Three Carved VIP Armchairs (`태사의`): Left Elder, Center Grandmaster, Right Elder
    def draw_vip_chair(cx0: int, cy0: int, cw: int, *, is_grandmaster: bool) -> None:
        cx1 = cx0 + cw - 1
        cush = yellow if is_grandmaster else red
        # Carved top crest rail
        cv.hline(cx0, cx1, cy0, dwood[0])
        cv.hline(cx0 + 1, cx1 - 1, cy0 + 1, yellow[4] if is_grandmaster else wood[4])
        if is_grandmaster:
            cv.px((cx0 + cx1) // 2, cy0 - 1, yellow[5])
            cv.px((cx0 + cx1) // 2 + 1, cy0 - 1, yellow[4])
        # Backrest frame + brocade splat cushion
        for y in range(cy0 + 2, cy0 + 8):
            cv.px(cx0 + 1, y, dwood[0])
            cv.px(cx1 - 1, y, dwood[0])
            for x in range(cx0 + 2, cx1 - 1):
                if x in (cx0 + 2, cx1 - 2):
                    cv.px(x, y, wood[3] if x == cx0 + 2 else dwood[2])
                else:
                    is_medallion = (y == cy0 + 4) and (abs(x - (cx0 + cx1) // 2) <= 1)
                    if is_grandmaster:
                        cv.px(x, y, red[3] if is_medallion else (cush[5] if y < cy0 + 5 else cush[3]))
                    else:
                        cv.px(x, y, yellow[4] if is_medallion else (cush[4] if y < cy0 + 5 else cush[2]))
        # Sweeping 3/4 armrests + plush seat cushion (cy0+8 .. cy0+10)
        cv.hline(cx0, cx0 + 2, cy0 + 7, wood[4])
        cv.hline(cx1 - 2, cx1, cy0 + 7, wood[3])
        for y in range(cy0 + 8, cy0 + 11):
            cv.px(cx0, y, dwood[0])
            cv.px(cx1, y, dwood[0])
            for x in range(cx0 + 1, cx1):
                if y == cy0 + 10:
                    cv.px(x, y, wood[3])
                else:
                    cv.px(x, y, cush[4] if x < (cx0 + cx1) // 2 else cush[3])
        # Chair legs (cy0+11 .. cy0+13)
        for y in range(cy0 + 11, cy0 + 14):
            cv.px(cx0 + 1, y, dwood[0])
            cv.px(cx0 + 2, y, wood[3])
            cv.px(cx1 - 2, y, wood[2])
            cv.px(cx1 - 1, y, dwood[0])

    draw_vip_chair(23, 24, 9, is_grandmaster=False)
    draw_vip_chair(42, 22, 12, is_grandmaster=True)
    draw_vip_chair(64, 24, 9, is_grandmaster=False)

    # 5) Foreground 3/4 Rosewood VIP Tea & Decree Table (x=36..59, y=32..41)
    # Unmistakable 3/4 tabletop plane (y=32..35)
    cv.hline(37, 58, 32, dwood[0])
    for y in range(33, 36):
        xl = 37 - (1 if y >= 34 else 0)
        xr = 58 + (1 if y >= 34 else 0)
        cv.px(xl, y, dwood[0])
        cv.px(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            if 45 <= x <= 50:
                # Crimson silk table runner
                cv.px(x, y, red[4] if y == 33 else red[3])
            else:
                cv.px(x, y, cedar[5] if (y == 33 and x < 48) else wood[4 if x < 50 else 3])
    cv.hline(36, 59, 36, dwood[0])
    # Carved front table apron + corner legs (y=37..41)
    for x in range(37, 59):
        cv.px(x, 37, wood[3] if x < 49 else wood[2])
        cv.px(x, 38, dwood[1] if (41 <= x <= 54) else wood[2])
    for lx in (37, 38, 57, 58):
        for y in range(37, 42):
            cv.px(lx, y, dwood[0] if lx in (37, 58) else wood[3])

    # Props on VIP Tea Table: Celadon Teapot (x=40..43), Teacups (x=45, 49), Golden Scroll (x=52..56)
    cv.hline(40, 42, 31, teal[5])
    cv.px(41, 30, yellow[4])  # Teapot knob
    cv.hline(39, 43, 32, teal[4])
    cv.px(39, 32, teal[2])
    cv.px(43, 32, white[5])  # Spout tip
    cv.hline(40, 42, 33, teal[3])
    # Twin celadon teacups
    cv.px(45, 33, white[6])
    cv.px(45, 34, teal[4])
    cv.px(49, 33, white[6])
    cv.px(49, 34, teal[4])
    # Golden tournament decree scroll & jade seal
    cv.hline(52, 56, 33, cream[6])
    cv.hline(52, 56, 34, yellow[4])
    cv.px(51, 33, red[3])
    cv.px(57, 33, red[3])


def _draw_dais_balustrades_and_pillars(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Crimson-lacquered pillars & ornate carved 3/4 red-and-gold balustrades."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    yellow = pal.ramp("yellow")
    stone = pal.ramp("stone")

    # Recessed back pillars (x=15..17 and x=78..80, y=20..35)
    for px0 in (15, 78):
        for y in range(20, 36):
            cv.px(px0, y, dwood[0])
            cv.px(px0 + 1, y, red[2] if y > 23 else maple[1])
            cv.px(px0 + 2, y, dwood[1])

    # 3/4 Side Return Balustrades (left x=8..12, right x=83..87, y=35..45)
    for step in range(4):
        ly = 36 + step * 2
        lx = 11 - step
        rx = 84 + step
        cv.vline(lx, ly, ly + 4, red[3])
        cv.px(lx, ly - 1, yellow[4])
        cv.vline(rx, ly, ly + 4, maple[2])
        cv.px(rx, ly - 1, yellow[3])

    # Heavy Front Lacquered Pillars (left x=9..12, right x=83..86, y=20..46)
    for px0, is_left in ((9, True), (83, False)):
        # Carved stone pillar drum base at y=44..46
        cv.hline(px0 - 1, px0 + 4, 45, stone[5 if is_left else 4])
        cv.px(px0 - 1, 45, stone[0])
        cv.px(px0 + 4, 45, stone[0])
        cv.hline(px0 - 1, px0 + 4, 46, stone[2])
        for y in range(20, 45):
            cv.px(px0, y, red[0])
            cv.px(px0 + 3, y, red[0])
            if y in (23, 31, 39):
                # Gilded dragon-band rings
                cv.px(px0 + 1, y, yellow[5] if is_left else yellow[4])
                cv.px(px0 + 2, y, yellow[3])
            elif y <= 21:
                cv.px(px0 + 1, y, maple[1])
                cv.px(px0 + 2, y, red[0])
            else:
                cv.px(px0 + 1, y, red[4] if is_left else red[3])
                cv.px(px0 + 2, y, red[2] if is_left else maple[2])

    # Ornate Front Carved Red-and-Gold Balustrades (left x=12..38, right x=57..83, y=40..46)
    for seg_x0, seg_x1 in ((12, 38), (57, 83)):
        # Top handrail (3/4 sunlit gold/crimson cap at y=40..41)
        cv.hline(seg_x0, seg_x1, 40, dwood[0])
        cv.hline(seg_x0, seg_x1, 41, red[4] if seg_x0 < 50 else red[3])
        # Bottom rail (y=45)
        cv.hline(seg_x0, seg_x1, 45, maple[2])
        # Finial posts every 6px + carved lattice panels in between
        for x in range(seg_x0, seg_x1 + 1):
            rel = (x - seg_x0) % 6
            if rel == 0 or x == seg_x1:
                cv.px(x, 39, yellow[5] if x < 50 else yellow[4])
                cv.px(x, 40, yellow[3])
                for y in range(41, 46):
                    cv.px(x, y, red[3] if x < 50 else red[2])
            else:
                for y in range(42, 45):
                    # Openwork diamond lattice with golden center boss
                    if y == 43 and rel == 3:
                        cv.px(x, y, yellow[4])
                    elif (rel in (2, 4) and y in (42, 44)) or (rel == 3 and y in (42, 44)):
                        cv.px(x, y, red[3] if y == 42 else maple[2])
                    else:
                        cv.px(x, y, dwood[1])


def _draw_crimson_gold_silk_canopy(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Sweeping 3/4 crimson-and-gold silk pavilion canopy with dragon ridge & palace lanterns."""
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    dwood = pal.ramp("darkwood")

    # 1) Sloped 3/4 Silk Canopy Roof Plane (y=4..17, widening from x=16..79 to x=5..90)
    for y in range(4, 18):
        t = (y - 4) / 13.0
        # Gentle concave Chinese pavilion curve flaring at the eaves
        flare = int(round(9.0 * t + 2.5 * (t * t)))
        xl = 16 - flare
        xr = 79 + flare
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                # Upturned golden eave trim at lower corners
                cv.px(x, y, yellow[4] if y >= 15 else red[0])
                continue
            if x in (xl + 1, xr - 1) and y >= 13:
                cv.px(x, y, yellow[5] if x < 48 else yellow[3])
                continue

            # Crisp 1px perspective radial silk ribs fanning out from ridge to eaves
            span = max(1, xr - xl)
            is_gold_rib = False
            for k in range(1, 10):
                rx_rib = xl + int(round(k * span / 10.0))
                if x == rx_rib:
                    is_gold_rib = True
                    break

            # Horizontal purlin/brocade seam midway down canopy
            is_mid_purlin = y in (9, 13)
            panel_pos = ((x - xl) * 10.0) / float(span)

            sun = 1 if (x < 44 and y < 12) else (0 if (x < 68 and y < 15) else -1)
            if is_gold_rib:
                cv.px(x, y, yellow[max(2, min(5, 4 + sun))])
            elif is_mid_purlin:
                cv.px(x, y, maple[2] if sun < 0 else red[2])
            else:
                # Convex silk panel shading between golden ribs
                panel_lit = 1 if (panel_pos - math.floor(panel_pos)) < 0.48 else 0
                tone = max(2, min(5, 3 + sun + panel_lit))
                if tone >= 4:
                    cv.px(x, y, red[tone])
                else:
                    cv.px(x, y, red[tone] if x < 56 else maple[min(4, tone + 1)])

    # Upturned flying-eave dragon horns at left/right eaves (y=14..16)
    cv.px(4, 15, yellow[5])
    cv.px(4, 16, red[0])
    cv.px(5, 14, yellow[4])
    cv.px(91, 15, yellow[4])
    cv.px(91, 16, red[0])
    cv.px(90, 14, yellow[3])

    # 2) Golden Ridge Crest Bar (x=15..80, y=3..4) + Central Flame/Lotus Finial (x=45..50, y=0..3)
    cv.hline(16, 79, 2, yellow[1])
    for x in range(15, 81):
        if x in (15, 80):
            cv.px(x, 3, yellow[5] if x == 15 else yellow[4])
            cv.px(x, 2, yellow[4])
        else:
            cv.px(x, 3, yellow[5] if x < 48 else yellow[4])
            cv.px(x, 4, yellow[3] if (x % 3 != 0) else orange[3])

    # Central gilded lotus/flame finial
    cv.hline(47, 48, 0, yellow[5])
    cv.hline(46, 49, 1, yellow[5])
    cv.px(46, 1, yellow[3])
    cv.px(49, 1, yellow[3])
    cv.hline(45, 50, 2, yellow[4])
    cv.px(47, 2, orange[4])
    cv.px(48, 2, yellow[5])

    # 3) Gilded Eave Beam (y=18) + Scalloped Silk Valance & Golden Tassels (y=19..22)
    cv.hline(5, 90, 18, yellow[4])
    for x in range(6, 90):
        if x % 2 == 0 and x < 52:
            cv.px(x, 18, yellow[5])
    cv.px(5, 18, red[0])
    cv.px(90, 18, red[0])

    # Scalloped crimson & gold pelmet (6px period)
    for x in range(6, 90):
        phase = (x - 6) % 6
        if phase in (0, 5):
            # Golden tassel cord between scallops
            cv.px(x, 19, red[1])
            cv.px(x, 20, yellow[4])
            if phase == 0:
                cv.px(x, 21, yellow[5])
                cv.px(x, 22, orange[3])
        else:
            cv.px(x, 19, red[4] if x < 50 else red[3])
            cv.px(x, 20, red[3] if phase in (1, 2) else maple[2])
            cv.px(x, 21, yellow[4] if phase in (2, 3) else red[0])

    # 4) Twin Hanging Palace Silk Lanterns under Front Eaves (x=15..19 and x=76..80, y=21..26)
    for lcx in (17, 78):
        cv.px(lcx, 21, yellow[4])
        cv.hline(lcx - 1, lcx + 1, 22, dwood[0])
        for ly in (23, 24):
            cv.px(lcx - 2, ly, red[0])
            cv.px(lcx - 1, ly, orange[5] if ly == 23 else orange[4])
            cv.px(lcx, ly, yellow[5])
            cv.px(lcx + 1, ly, red[4])
            cv.px(lcx + 2, ly, red[0])
        cv.hline(lcx - 1, lcx + 1, 25, yellow[3])
        cv.px(lcx, 26, red[4])
        cv.px(lcx, 27, yellow[4])


def build_spectator_stand_n(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(96, 64)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1) Grounded 2-step contact shadow across full dais & banners
    cv.contact_shadow_rounded_rect(3, 58, 93, 62, asphalt[0], pave[1])

    # 2) Flanking Martial Alliance Swallowtail Banners
    _draw_martial_alliance_banner(cv, pal, 1, facing_right=True)
    _draw_martial_alliance_banner(cv, pal, 88, facing_right=False)

    # 3) Interior 3/4 Deck, Shaded Backdrop, VIP Chairs, Tea Table & Drum/Gong
    _draw_dais_34_deck_and_interior(cv, pal)

    # 4) Raised Stone Dais Plinth & Central Ceremonial Carpet Stairs
    _draw_dais_stone_plinth_and_stairs(cv, pal)

    # 5) Lacquered Pillars & Carved Red-and-Gold 3/4 Balustrades
    _draw_dais_balustrades_and_pillars(cv, pal)

    # 6) Twin Sculpted Bronze Tripod Incense Burners Flanking Stairs
    _draw_bronze_incense_burner(cv, pal, 33, 60)
    _draw_bronze_incense_burner(cv, pal, 62, 60)

    # 7) Crimson-and-Gold Silk Pavilion Canopy & Palace Lanterns
    _draw_crimson_gold_silk_canopy(cv, pal)

    return cv.to_image()


# ===========================================================================
# 2. mu-w12-tea-stall-canopy.png (4x3 = 64x48px)
#    Mountain-Pass Jianghu Roadside Tea Stall (`강호 고갯길 차막 노점`):
#    slanted bamboo-and-indigo cloth awning (`straw`/`navy`/`wood`) with
#    fluttering `茶` pennant, brick stove boiling brass kettle, stacked celadon
#    teabowls (`teal`), wooden table & stools.
# ===========================================================================


def _draw_bamboo_pole(cv: PixelCanvas, pal: PaletteBank, x0: int, y0: int, y1: int) -> None:
    """Segmented green-gold Jianghu bamboo support culm (`straw` + `moss` nodes)."""
    straw = pal.ramp("straw")
    moss = pal.ramp("moss")
    wood = pal.ramp("wood")

    for y in range(y0, y1 + 1):
        is_node = (y - y0) % 6 == 3
        cv.px(x0 - 1, y, wood[0], only_empty=True)
        if is_node:
            cv.px(x0, y, moss[2])
            cv.px(x0 + 1, y, straw[1])
        else:
            cv.px(x0, y, straw[5] if (y % 6 < 3) else straw[4])
            cv.px(x0 + 1, y, moss[3] if (y % 6 == 1) else straw[2])
        cv.px(x0 + 2, y, wood[0], only_empty=True)


def _draw_tea_stall_interior_and_counter(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Cozy shaded stall interior backdrop, service counter & stacked celadon teabowls."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    teal = pal.ramp("teal")
    cha = pal.ramp("cha")
    red = pal.ramp("red")
    white = pal.ramp("white")

    # 1) Shaded bamboo-screen & rafter interior (x=7..45, y=18..33) so there is zero empty hole!
    for y in range(18, 34):
        for x in range(7, 46):
            if y <= 20:
                cv.px(x, y, dwood[0] if y == 18 else dwood[1])
            elif x <= 29:
                # Woven split-bamboo back screen behind tea counter
                weave = (x + y) % 2 == 0
                cv.px(x, y, straw[1] if weave else dwood[2])
            else:
                # Shaded vertical bamboo-slat windbreak behind stove so brass kettle & white steam pop!
                if y == 25:
                    cv.px(x, y, dwood[2])
                elif x % 3 == 0:
                    cv.px(x, y, wood[1] if y < 28 else dwood[1])
                else:
                    cv.px(x, y, dwood[1] if y < 26 else dwood[0])

    # Hanging Jianghu conical straw hat (`삿갓`) on the bamboo screen (x=23..29, y=21..26)
    cv.px(26, 21, straw[4])
    cv.hline(25, 27, 22, straw[5])
    cv.hline(24, 28, 23, straw[4])
    cv.hline(23, 29, 24, straw[3])
    cv.px(23, 24, straw[5])
    cv.hline(24, 28, 25, wood[0])

    # Back tea shelf (x=8..22, y=22..29) holding tea jars & stacked celadon bowls
    cv.hline(8, 22, 25, wood[0])
    cv.hline(8, 22, 26, cedar[4])
    # Two glazed stoneware tea caddies (`차통`, x=9..12 and x=14..17, y=21..25)
    for jx in (9, 14):
        cv.hline(jx + 1, jx + 2, 21, red[3])
        for jy in range(22, 25):
            cv.px(jx, jy, cha[5] if jy == 22 else cha[4])
            cv.px(jx + 1, jy, cha[6] if jy == 22 else cha[4])
            cv.px(jx + 2, jy, cha[2])
            cv.px(jx + 3, jy, cha[0])

    # Stacked celadon teabowls (`청자 찻사발 더미`) on shelf & counter!
    def draw_celadon_stack(sx: int, sy_bottom: int, count: int) -> None:
        for i in range(count):
            by = sy_bottom - i * 2
            cv.px(sx - 1, by - 1, teal[0])
            cv.px(sx + 3, by - 1, teal[0])
            cv.px(sx, by - 1, white[5])
            cv.px(sx + 1, by - 1, teal[5])
            cv.px(sx + 2, by - 1, teal[3])
            cv.px(sx, by, teal[4])
            cv.px(sx + 1, by, teal[3])
            cv.px(sx + 2, by, teal[1])

    draw_celadon_stack(19, 25, 2)


def _draw_tea_table_and_stools(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Foreground 3/4 wooden tea table, stacked celadon bowls, snacks & 2 traveler stools."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    teal = pal.ramp("teal")
    cream = pal.ramp("cream")
    white = pal.ramp("white")

    # 1) Left traveler wooden stool (3/4 beveled top, x=2..8, y=35..43)
    cv.hline(3, 7, 35, wood[0])
    cv.hline(2, 8, 36, cedar[5])
    cv.px(2, 36, wood[0])
    cv.px(8, 36, wood[0])
    cv.hline(2, 8, 37, cedar[4])
    cv.px(2, 37, wood[0])
    cv.px(8, 37, wood[0])
    cv.hline(2, 8, 38, wood[1])
    for y in range(39, 44):
        cv.px(3, y, wood[0])
        cv.px(4, y, wood[3])
        cv.px(6, y, wood[2])
        cv.px(7, y, wood[0])
    cv.hline(4, 6, 41, wood[1])

    # 2) Main 3/4 Wooden Tea Table & Counter (x=8..31, y=28..43)
    # Generous 3/4 plank tabletop (y=28..33)
    cv.hline(9, 30, 28, wood[0])
    for y in range(29, 34):
        xl = 9 - (1 if y >= 31 else 0)
        xr = 30 + (1 if y >= 31 else 0)
        cv.px(xl, y, wood[0])
        cv.px(xr, y, wood[0])
        for x in range(xl + 1, xr):
            plank_seam = (y == 31)
            if plank_seam:
                cv.px(x, y, wood[2])
            else:
                lit = 1 if (x < 22 and y <= 30) else 0
                cv.px(x, y, cedar[4 + lit] if (x % 7 != 0) else wood[3])
    cv.hline(8, 31, 34, wood[0])

    # Woven bamboo front apron & sturdy timber legs (y=35..43)
    for y in range(35, 39):
        cv.px(8, y, wood[0])
        cv.px(31, y, wood[0])
        for x in range(9, 31):
            if y == 38:
                cv.px(x, y, dwood[1])
            elif x in (9, 19, 20, 30):
                cv.px(x, y, wood[3] if x < 21 else wood[2])
            else:
                cv.px(x, y, straw[4] if (x + y) % 2 == 0 else straw[2])
    for lx in (9, 10, 19, 20, 29, 30):
        for y in range(39, 44):
            cv.px(lx, y, wood[0] if lx in (9, 20, 30) else wood[3])

    # Props on 3/4 Tabletop: Tall stack of celadon teabowls (x=10..13), darkwood tray + 2 filled bowls + baozi plate
    # Nested celadon bowl stack (3 high at left corner of table)
    for idx_b, by in enumerate((31, 29, 27)):
        cv.px(10, by, teal[0])
        cv.px(11, by, white[6] if idx_b == 2 else teal[5])
        cv.px(12, by, teal[4])
        cv.px(13, by, teal[2])
        cv.px(14, by, teal[0])
        cv.hline(11, 13, by + 1, teal[3] if idx_b < 2 else teal[2])

    # Darkwood serving tray (x=16..24, y=30..33) with two steaming celadon tea bowls
    cv.rect(16, 30, 24, 32, dwood[1])
    for bx in (17, 21):
        cv.px(bx, 30, white[5])
        cv.px(bx + 1, 30, teal[5])
        cv.px(bx + 2, 30, teal[3])
        cv.px(bx, 31, teal[4])
        cv.px(bx + 1, 31, teal[3])
        cv.px(bx + 2, 31, teal[1])

    # Small ceramic dish of steamed buns (`만두`, x=26..29, y=30..32)
    cv.hline(26, 29, 32, teal[2])
    cv.px(26, 31, cream[6])
    cv.px(27, 30, white[6])
    cv.px(27, 31, cream[5])
    cv.px(28, 31, cream[6])
    cv.px(29, 31, cream[4])

    # 3) Foreground low wooden stool tucked in front of table (x=18..25, y=38..45)
    cv.hline(19, 24, 38, wood[0])
    cv.hline(18, 25, 39, cedar[5])
    cv.px(18, 39, wood[0])
    cv.px(25, 39, wood[0])
    cv.hline(18, 25, 40, cedar[3])
    cv.px(18, 40, wood[0])
    cv.px(25, 40, wood[0])
    cv.hline(18, 25, 41, dwood[0])
    for y in range(42, 46):
        cv.px(19, y, dwood[0])
        cv.px(20, y, wood[3])
        cv.px(23, y, wood[2])
        cv.px(24, y, dwood[0])


def _draw_brick_stove_and_brass_kettle(cv: PixelCanvas, pal: PaletteBank) -> None:
    """3/4 red-brick roadside stove with live fire, firewood & boiling brass kettle."""
    brick = pal.ramp("brick")
    stone = pal.ramp("stone")
    yellow = pal.ramp("yellow")
    orange = pal.ramp("orange")
    red = pal.ramp("red")
    steel = pal.ramp("steel")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    ink = pal.ramp("ink")

    # 1) 3/4 Red-Brick Stove Body (x=33..45, y=31..44)
    # Stone/clay top hearth slab (y=31..33) with dark iron burner ring
    cv.hline(34, 44, 31, stone[0])
    for y in (32, 33):
        cv.px(33, y, stone[0])
        cv.px(45, y, stone[0])
        for x in range(34, 45):
            if 36 <= x <= 42 and y == 32:
                cv.px(x, y, steel[1])
            else:
                cv.px(x, y, stone[5] if (x < 40 and y == 32) else stone[3])
    cv.hline(33, 45, 34, brick[0])

    # Staggered red-brick courses (y=35..43)
    for y in range(35, 44):
        course = (y - 35) // 2
        is_mortar = (y - 35) % 2 == 1
        stagger = (course % 2) * 3
        cv.px(33, y, brick[0])
        cv.px(45, y, brick[0])
        for x in range(34, 45):
            if is_mortar or (x + stagger) % 5 == 0:
                cv.px(x, y, brick[1])
            else:
                lit = 1 if x < 39 else (0 if x < 43 else -1)
                cv.px(x, y, brick[max(2, min(5, 4 + lit))])
    cv.hline(33, 45, 44, brick[0])

    # Arched firebox opening with glowing coals & golden flame (x=36..42, y=38..43)
    cv.hline(37, 41, 38, brick[0])
    for y in range(39, 44):
        cv.px(36, y, brick[0])
        cv.px(42, y, brick[0])
        for x in range(37, 42):
            if y == 39:
                cv.px(x, y, ink[0] if x in (37, 41) else red[3])
            elif y == 40:
                cv.px(x, y, orange[4] if x == 39 else red[4])
            elif y in (41, 42):
                cv.px(x, y, yellow[5] if x == 39 else (orange[5] if x in (38, 40) else red[3]))
            else:
                cv.px(x, y, red[2] if x in (37, 41) else orange[3])

    # Small stack of split firewood logs beside right post (x=48..54, y=39..44)
    for lx, ly in ((49, 42), (52, 42), (50, 40)):
        cv.hline(lx, lx + 2, ly, wood[0])
        cv.px(lx, ly + 1, cream[5])
        cv.px(lx + 1, ly + 1, cedar[4])
        cv.px(lx + 2, ly + 1, wood[2])
        cv.hline(lx, lx + 2, ly + 2, wood[0])

    # 2) Gleaming Domed Brass Tea Kettle (`놋쇠 주전자`, x=35..44, y=22..32)
    # Arched forged-iron bail handle (y=21..25)
    cv.hline(37, 41, 21, steel[1])
    cv.px(36, 22, steel[2])
    cv.px(42, 22, steel[0])
    cv.vline(36, 23, 25, steel[1])
    cv.vline(42, 23, 25, steel[0])

    # Brass lid + finial knob (y=24..25)
    cv.px(39, 23, yellow[5])
    cv.hline(37, 41, 24, yellow[0])
    cv.px(37, 25, yellow[0])
    cv.px(38, 25, yellow[5])
    cv.px(39, 25, yellow[4])
    cv.px(40, 25, yellow[3])
    cv.px(41, 25, yellow[0])

    # Plump burnished brass kettle belly (y=26..31)
    for y in range(26, 32):
        hw = 3 if y in (26, 31) else 4
        cv.px(39 - hw, y, yellow[0])
        cv.px(39 + hw, y, yellow[0])
        for x in range(39 - hw + 1, 39 + hw):
            dx = x - 39
            if dx == -2 and y in (27, 28):
                cv.px(x, y, white[6] if y == 27 else yellow[5])
            elif dx <= -1:
                cv.px(x, y, yellow[5] if y < 30 else yellow[4])
            elif dx == 0:
                cv.px(x, y, yellow[4] if y < 29 else orange[3])
            elif dx == 1:
                cv.px(x, y, orange[3] if y < 30 else yellow[2])
            else:
                cv.px(x, y, yellow[1])

    # Curved brass kettle spout jutting right + white boiling steam puffs!
    cv.px(43, 28, yellow[4])
    cv.px(44, 27, yellow[5])
    cv.px(45, 26, yellow[4])
    cv.px(44, 28, yellow[1])
    # Crisp white steam puffs rising above spout (x=45..48, y=20..25)
    cv.px(46, 24, white[6])
    cv.px(47, 23, white[5])
    cv.px(46, 23, cwhite[5])
    cv.px(47, 21, white[6])
    cv.px(48, 20, cwhite[4])


def _draw_tea_stall_awning_and_pennant(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Slanted bamboo-and-indigo cloth 3/4 awning (`straw`/`navy`/`wood`) + fluttering `茶` pennant."""
    straw = pal.ramp("straw")
    moss = pal.ramp("moss")
    navy = pal.ramp("navy")
    tile = pal.ramp("tile")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    cream = pal.ramp("cream")
    red = pal.ramp("red")

    # 1) Slanted 3/4 Bamboo & Indigo Homespun Cloth Awning (x=3..49, y=2..19)
    # Bamboo ridge pole at top (x=7..45, y=2..3)
    cv.hline(7, 45, 2, wood[0])
    for x in range(7, 46):
        cv.px(x, 3, moss[2] if (x % 7 == 0) else straw[5])

    # 3/4 Sloped Canopy Surface (y=4..16): golden split-bamboo mat frame (`straw`)
    # draped over the center/left with weathered indigo cloth (`navy`/`tile`) + lashed purlins!
    for y in range(4, 17):
        t = (y - 4) / 12.0
        xl = int(round(7 - 4 * t))
        xr = int(round(45 + 4 * t))
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                cv.px(x, y, wood[0])
                continue
            # Exposed split-bamboo mat rafters along outer margins & bottom purlin
            in_cloth = (xl + 3 <= x <= xr - 5) and (4 <= y <= 15)
            # Weathered diagonal overlap notch on right edge of indigo tarp
            if x >= xr - 9 and y <= 8 and (x - (xr - 9)) > (y - 4):
                in_cloth = False

            if in_cloth:
                # Indigo-dyed homespun cloth tarp with ridge-to-eave drape folds & sun fade
                if x == xl + 3 or x == xr - 5 or y == 4:
                    cv.px(x, y, navy[1])
                elif y == 10 and (x % 6 != 0):
                    # Bamboo tie-cord seam across tarp
                    cv.px(x, y, straw[4] if x % 6 == 1 else navy[2])
                else:
                    fold = (x + (y // 3)) % 5
                    sun = 1 if (x < 26 and y < 11) else (0 if x < 36 else -1)
                    if fold == 0:
                        cv.px(x, y, navy[max(1, 2 + sun)])
                    elif fold in (1, 2):
                        cv.px(x, y, navy[max(2, min(5, 4 + sun))])
                    else:
                        cv.px(x, y, tile[max(2, min(4, 3 + sun))])
            else:
                # Woven golden bamboo-slat awning frame (`straw`/`moss`/`wood`)
                if y in (8, 13):
                    cv.px(x, y, wood[2] if (x % 4 != 0) else cedar[5])
                else:
                    slat = (x % 3)
                    sun = 1 if x < 28 else 0
                    if slat == 0:
                        cv.px(x, y, straw[2])
                    elif slat == 1:
                        cv.px(x, y, straw[min(5, 4 + sun)])
                    else:
                        cv.px(x, y, straw[3 + sun] if y > 6 else moss[3])

    # Front indigo valance + jagged bamboo eave fringe (y=17..19)
    for x in range(3, 50):
        if x in (3, 49):
            cv.px(x, 17, wood[0])
            cv.px(x, 18, straw[3])
            continue
        if 7 <= x <= 43:
            scallop = (x % 4)
            cv.px(x, 17, navy[3] if x < 28 else navy[2])
            cv.px(x, 18, cream[5] if scallop in (1, 2) else navy[1])
            if scallop in (1, 2):
                cv.px(x, 19, navy[0])
        else:
            cv.px(x, 17, straw[4])
            if x % 2 == 1:
                cv.px(x, 18, straw[3])
                cv.px(x, 19, wood[0])

    # 2) Fluttering Roadside `茶` Pennant Banner (`x=47..62, y=6..28`)
    # Bamboo crossbar jutting right from front bamboo post + crimson tie cord
    cv.hline(47, 62, 6, wood[0])
    cv.hline(47, 62, 7, straw[5])
    cv.px(48, 6, red[4])
    cv.px(48, 7, red[3])
    cv.px(51, 8, red[3])
    cv.px(59, 8, red[3])

    # Banner cloth with crisp indigo frame & twin swallowtail tails (x=50..60, y=8..28)
    for y in range(8, 29):
        bx0 = 50
        bx1 = 60
        for x in range(bx0, bx1 + 1):
            dx = x - bx0  # 0..10
            # Clean V-swallowtail cut at bottom (y=25..28)
            if y == 25 and dx == 5:
                continue
            if y == 26 and 4 <= dx <= 6:
                continue
            if y >= 27 and 3 <= dx <= 7:
                continue

            if x in (bx0, bx1) or y == 8:
                cv.px(x, y, navy[0])
            elif (y == 24 and dx == 5) or (y == 25 and dx in (4, 6)) or (y == 26 and dx in (3, 7)) or (y == 28 and dx in (1, 2, 8, 9)):
                cv.px(x, y, navy[0])
            elif dx in (1, 9) or y == 9 or y >= 23:
                cv.px(x, y, navy[3] if x < 56 else navy[2])
            else:
                cv.px(x, y, cream[6] if (dx < 5 and y < 19) else (cream[5] if dx < 7 else cream[4]))

    # Crisp Steaming Celadon Teacup & Green Tea Leaf Pictogram (9x12px at ox=51, oy=10)
    teal = pal.ramp("teal")
    white = pal.ramp("white")
    teacup_emblem = [
        "...s..s..",  # y=10: curling steam wisps
        "..S..S...",  # y=11: steam curls
        "...s..s..",  # y=12: rising tea vapor
        ".........",  # y=13: 1px clean air gap
        ".nWWWWWWn",  # y=14: sunlit porcelain/celadon cup rim
        ".nTTTTtTn",  # y=15: celadon teacup upper wall
        ".ntTFFtTn",  # y=16: emerald tea leaf motif on cup belly
        "..nTTTtn.",  # y=17: rounded celadon cup taper
        "...nTTn..",  # y=18: cup foot
        ".rrrrrrrr",  # y=19: crimson lacquered tea saucer!
        "..nnnnnn.",  # y=20: saucer base shadow
    ]
    cv.stamp_pattern(
        51,
        10,
        teacup_emblem,
        {
            "s": navy[3],
            "S": navy[1],
            "n": teal[0],
            "W": white[6],
            "T": teal[4],
            "t": teal[2],
            "F": pal.c("foliage", 5),
            "r": red[3],
        },
    )


def build_tea_stall_canopy(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1) Grounded 2-tone contact shadow
    cv.contact_shadow_rounded_rect(2, 42, 57, 46, asphalt[0], pave[1])

    # 2) Shaded interior bamboo screen, tea jars & shelf
    _draw_tea_stall_interior_and_counter(cv, pal)

    # 3) Front bamboo support poles (x=5..6 and x=46..47, y=18..43)
    _draw_bamboo_pole(cv, pal, 5, 18, 43)
    _draw_bamboo_pole(cv, pal, 46, 18, 43)

    # 4) Foreground 3/4 wooden tea table, stacked celadon teabowls & traveler stools
    _draw_tea_table_and_stools(cv, pal)

    # 5) Roadside red-brick stove, firewood & boiling brass kettle with steam
    _draw_brick_stove_and_brass_kettle(cv, pal)

    # 6) Slanted bamboo-and-indigo cloth awning & fluttering `茶` pennant
    _draw_tea_stall_awning_and_pennant(cv, pal)

    return cv.to_image()


# ===========================================================================
# 3. mu-w12-diviner-stall.png (3x3 = 48x48px)
#    Fortune-Teller & Physiognomist Booth (`강호 산명가 점술 좌판`):
#    tall bamboo pole flying white cloth banner (`white`/`navy` Bagua trigram
#    emblem, NO fake squiggles!), cloth-draped 3/4 table with bamboo divination
#    stick cylinder, tortoise shell, inkbrush & scroll.
# ===========================================================================


def _draw_diviner_pole_and_bagua_banner(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Tall bamboo pole & crisp white/navy Bagua emblem banner (ZERO fake squiggles!)."""
    straw = pal.ramp("straw")
    moss = pal.ramp("moss")
    wood = pal.ramp("wood")
    stone = pal.ramp("stone")
    white = pal.ramp("white")
    cwhite = pal.ramp("coolwhite")
    navy = pal.ramp("navy")
    yellow = pal.ramp("yellow")
    red = pal.ramp("red")

    # 1) Carved stone pole socket block (x=30..36, y=39..44)
    cv.hline(31, 35, 39, stone[0])
    for y in range(40, 44):
        cv.px(30, y, stone[0])
        cv.px(36, y, stone[0])
        for x in range(31, 36):
            if y == 40:
                cv.px(x, y, stone[6] if x <= 33 else stone[4])
            else:
                cv.px(x, y, stone[4] if x <= 32 else (stone[3] if x == 33 else stone[2]))
    cv.hline(30, 36, 44, stone[0])

    # 2) Tall segmented bamboo pole (x=32..33, y=3..39) + brass gourd finial (y=0..3)
    cv.px(33, 0, yellow[5])
    cv.hline(32, 34, 1, yellow[4])
    cv.px(32, 1, yellow[5])
    cv.hline(32, 34, 2, yellow[2])
    cv.px(31, 3, red[4])  # Auspicious crimson silk tassel knot
    cv.px(31, 4, red[3])
    _draw_bamboo_pole(cv, pal, 32, 3, 39)

    # Horizontal bamboo banner arm (x=31..46, y=4..5)
    cv.hline(31, 46, 4, wood[0])
    cv.hline(31, 46, 5, straw[5])
    cv.px(36, 6, navy[2])
    cv.px(44, 6, navy[2])

    # 3) Crisp White & Navy Cloth Divination Banner (x=35..46, y=6..39)
    for y in range(6, 40):
        for x in range(35, 47):
            dx = x - 35  # 0..11
            # Twin swallowtail streamers at bottom (y=35..39)
            if y >= 35 and 4 <= dx <= 7:
                continue
            if y >= 37 and dx in (3, 8):
                continue

            if x in (35, 46) or y == 6:
                cv.px(x, y, navy[0])
            elif dx in (1, 10) or y == 7 or y >= 34:
                cv.px(x, y, navy[2] if x < 41 else navy[1])
            else:
                # Pure crisp woven white/coolwhite cloth field
                fold = (x + y // 5) % 4
                if dx < 5 and y < 24:
                    cv.px(x, y, white[6] if fold != 0 else white[5])
                else:
                    cv.px(x, y, white[5] if fold != 0 else cwhite[4])

    # Golden corner weights on swallowtail tips
    cv.px(36, 39, yellow[4])
    cv.px(45, 39, yellow[3])

    # Upper Banner Icon: Crisp 8x10 Octagonal Bagua & Yin-Yang Taiji Crest (x=37..44, y=8..17)
    taiji_rows = [
        "..GGGG..",  # y=8: gilded octagonal Bagua top rim
        ".GNNNNg.",  # y=9: upper trigram bezel
        "GNWWWWNG",  # y=10: Yang white swirl
        "GWWNNWWg",  # y=11: Yin eye in Yang
        "GWWWWWNg",  # y=12: S-curve Taiji division
        "GWNNNNNg",  # y=13: S-curve Taiji division
        "gNNNWWNG",  # y=14: Yang eye in Yin
        ".gNNNNg.",  # y=15: lower trigram bezel
        "..gggg..",  # y=16: gilded octagonal Bagua bottom rim
    ]
    cv.stamp_pattern(
        37,
        8,
        taiji_rows,
        {
            "N": navy[0],
            "W": white[6],
            "G": pal.c("orange", 4),
            "g": pal.c("cha", 5),
        },
    )

    # Clean geometric divider diamond (NO squiggles!) at y=18..19
    cv.px(40, 18, yellow[4])
    cv.px(41, 18, red[3])
    cv.px(40, 19, red[3])
    cv.px(41, 19, yellow[4])

    # Lower Banner Iconography: Authentic I-Ching Bagua Trigrams (`☰` Qian & `☷` Kun, x=38..43, y=21..32)
    # Qian `☰` (Heaven: 3 unbroken navy bars, 6px wide, 1px crisp white spacing)
    for ty in (21, 23, 25):
        cv.hline(38, 43, ty, navy[0])
        cv.px(38, ty, navy[2])

    # Auspicious crimson diamond knot between Heaven and Earth trigrams
    cv.hline(40, 41, 27, red[4])

    # Kun `☷` (Earth: 3 broken navy bars with clean 2px center gap!)
    for ty in (29, 31, 33):
        cv.hline(38, 39, ty, navy[0])
        cv.hline(42, 43, ty, navy[0])


def _draw_diviner_table_and_props(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Cloth-draped 3/4 fortune-telling table, Bagua front cloth & 4 divination props."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    navy = pal.ramp("navy")
    yellow = pal.ramp("yellow")
    straw = pal.ramp("straw")
    moss = pal.ramp("moss")
    cha = pal.ramp("cha")
    cream = pal.ramp("cream")
    white = pal.ramp("white")
    red = pal.ramp("red")
    teal = pal.ramp("teal")
    kuro = pal.ramp("kuro")

    # 1) Diviner's carved wooden stool peeking behind desk (x=13..21, y=17..22) for 3/4 depth
    cv.hline(14, 20, 17, dwood[0])
    cv.hline(13, 21, 18, wood[4])
    cv.px(13, 18, dwood[0])
    cv.px(21, 18, dwood[0])
    cv.hline(13, 21, 19, dwood[2])
    cv.vline(14, 20, 21, dwood[1])
    cv.vline(20, 20, 21, dwood[1])

    # 2) Rich 3/4 Rosewood & Indigo-Draped Divination Table (x=3..31, y=21..44)
    # 3/4 Tabletop plane (y=21..29): rosewood side wings + central indigo altar cloth
    cv.hline(4, 30, 21, dwood[0])
    for y in range(22, 30):
        xl = 4 - (1 if y >= 25 else 0)
        xr = 30 + (1 if y >= 25 else 0)
        cv.px(xl, y, dwood[0])
        cv.px(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            if 8 <= x <= 26:
                if x in (8, 26):
                    cv.px(x, y, yellow[4] if y < 27 else yellow[3])
                else:
                    cv.px(x, y, navy[3] if (x < 18 and y < 26) else navy[2])
            else:
                cv.px(x, y, cedar[4] if (x < 8 and y < 26) else wood[3 if x < 8 else 2])
    cv.hline(3, 31, 30, dwood[0])

    # Carved darkwood table apron, corner legs & stretcher (y=31..44)
    for y in range(31, 45):
        for lx, col in ((4, dwood[0]), (5, wood[3]), (6, dwood[2]), (28, dwood[2]), (29, wood[2]), (30, dwood[0])):
            cv.px(lx, y, col)
    cv.hline(6, 28, 31, wood[2])
    cv.hline(6, 28, 41, dwood[1])
    cv.hline(6, 28, 42, dwood[0])

    # Front Draped Indigo & Gold Bagua Altar Skirt (x=8..26, y=30..42)
    for y in range(30, 42):
        for x in range(8, 27):
            if x in (8, 26) or y == 41:
                cv.px(x, y, yellow[4] if (x == 8 or y == 30) else yellow[3])
            elif x in (9, 25) or y == 30:
                cv.px(x, y, yellow[2] if y == 40 else navy[0])
            else:
                cv.px(x, y, navy[2] if x < 17 else navy[1])
    # Golden tassels along bottom of altar cloth
    for tx in range(9, 26, 4):
        cv.px(tx, 42, yellow[4])

    # Crisp Golden Octagonal Taiji Medallion on front altar skirt (cx=17, cy=35)
    medallion = [
        "..YYYY..",
        ".YWWWWY.",
        "YWWNWWWY",
        "YWWWWWNY",
        "YWNNNNNY",
        ".YNNWWY.",
        "..YYYY..",
    ]
    cv.stamp_pattern(
        13,
        32,
        medallion,
        {"Y": yellow[4], "W": white[6], "N": navy[0]},
    )

    # 3) Four Signature Divination Tabletop Props (y=13..28)
    # Prop A: Bamboo Divination Stick Cylinder (`산통`, x=5..10, y=13..25) with red-tipped sticks!
    stick_tips = [(6, 14), (7, 13), (8, 14), (9, 13), (10, 15)]
    for sx, sy in stick_tips:
        cv.px(sx, sy, red[4])
        for by in range(sy + 1, 18):
            cv.px(sx, by, cream[6] if sx <= 7 else straw[4])
    cv.hline(6, 9, 17, wood[0])
    for y in range(18, 25):
        cv.px(5, y, wood[0])
        cv.px(10, y, wood[0])
        if y in (19, 23):
            cv.hline(6, 9, y, wood[3])
        else:
            cv.px(6, y, straw[5])
            cv.px(7, y, straw[4])
            cv.px(8, y, straw[3])
            cv.px(9, y, straw[2])
    cv.hline(6, 9, 25, wood[0])

    # Prop B: Domed Oracle Tortoise Shell (`구갑`, x=11..17, y=23..28) + 3 Brass I-Ching Coins
    for y in range(23, 29):
        for x in range(11, 18):
            dx = (x - 14.0) / 3.2
            dy = (y - 25.5) / 2.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.72:
                    cv.px(x, y, cha[0] if y >= 27 else moss[1])
                elif (x + y) % 2 == 0:
                    cv.px(x, y, cha[5] if x <= 14 else cha[3])
                else:
                    cv.px(x, y, straw[4] if (x == 13 and y == 24) else moss[2])
    # 3 cast brass I-Ching coins beside the shell
    cv.px(16, 28, yellow[5])
    cv.px(18, 27, yellow[4])
    cv.px(17, 29, yellow[5])

    # Prop C: Open Fortune Scroll (`산명 두루마리`, x=19..25, y=22..28) with cinnabar seal
    cv.hline(19, 25, 22, red[3])  # Top roller rod
    cv.px(18, 22, yellow[4])
    cv.px(26, 22, yellow[3])
    for y in range(23, 28):
        cv.px(19, y, cream[3])
        for x in range(20, 25):
            cv.px(x, y, cream[6] if x < 23 else cream[5])
        cv.px(25, y, cream[2])
    # Crisp cinnabar square seal stamp (`인장`, NOT squiggle lines!)
    cv.rect(22, 25, 23, 26, red[4])
    cv.hline(19, 25, 28, red[2])  # Bottom roller rod
    cv.px(18, 28, yellow[4])
    cv.px(26, 28, yellow[3])

    # Prop D: Slate Inkstone & Upright Bamboo Inkbrush (`벼루와 붓`, x=26..30, y=15..27)
    # Slate inkstone (x=26..29, y=25..28)
    cv.box(26, 25, 29, 28, kuro[0], fill=kuro[2])
    cv.px(27, 26, kuro[0])  # Glossy black liquid ink pool
    cv.px(28, 26, white[5])  # Specular ink glint
    # Celadon porcelain brush holder + upright bamboo calligraphy brush (x=27..29, y=15..24)
    cv.hline(27, 29, 22, teal[5])
    cv.hline(27, 29, 23, teal[3])
    cv.hline(27, 29, 24, teal[1])
    for y in range(17, 22):
        cv.px(28, y, straw[5] if y < 20 else straw[3])
    # Pointed goat-hair & sumi-ink brush tip at top (y=14..16)
    cv.px(28, 14, kuro[0])
    cv.px(28, 15, kuro[1])
    cv.px(28, 16, cream[5])


def build_diviner_stall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1) Grounded 2-step contact shadow
    cv.contact_shadow_rounded_rect(3, 41, 41, 45, asphalt[0], pave[1])

    # 2) Tall bamboo pole & crisp white/navy Bagua trigram banner
    _draw_diviner_pole_and_bagua_banner(cv, pal)

    # 3) Cloth-draped 3/4 fortune-telling table & divination props
    _draw_diviner_table_and_props(cv, pal)

    return cv.to_image()


# ===========================================================================
# 4. mu-w12-weapon-rack-outdoor.png (4x2 = 64x32px)
#    Eighteen-Arms Martial Weapon Rack (`연무장 야외 십팔반병기 거치대`):
#    carved heavy darkwood stand (`darkwood`/`wood`) holding upright gleaming
#    polearms — crescent guandao, red-tasseled spear, monk spade, halberd &
#    broadswords (`steel`/`red`/`yellow`).
# ===========================================================================


def _draw_weapon_rack_frame_back(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Heavy 3/4 darkwood base plinths, slotted lower butt-rest plank & upright posts."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    yellow = pal.ramp("yellow")

    # 1) Twin 3/4 Shoe-Feet Timber Plinths (`좌우 괴목 받침대`, left x=5..13, right x=50..58, y=22..29)
    for px0, is_left in ((5, True), (50, False)):
        px1 = px0 + 8
        # Sunlit 3/4 receding top bevel (y=22..24)
        cv.hline(px0 + 1, px1 - 1, 22, dwood[0])
        cv.hline(px0, px1, 23, wood[4] if is_left else wood[3])
        cv.px(px0, 23, dwood[0])
        cv.px(px1, 23, dwood[0])
        cv.hline(px0, px1, 24, cedar[4] if is_left else wood[4])
        cv.px(px0, 24, dwood[0])
        cv.px(px1, 24, dwood[0])
        # Carved darkwood front plinth block + brass bracket corners (y=25..29)
        for y in range(25, 29):
            cv.px(px0, y, dwood[0])
            cv.px(px1, y, dwood[0])
            for x in range(px0 + 1, px1):
                if y == 25 and x in (px0 + 1, px1 - 1):
                    cv.px(x, y, yellow[4])
                elif y == 27 and (px0 + 3 <= x <= px1 - 3):
                    cv.px(x, y, dwood[1])  # Carved scroll recess
                else:
                    cv.px(x, y, dwood[4] if y == 25 else dwood[3 if x < (px0 + px1) // 2 else 2])
        cv.hline(px0 + 1, px1 - 1, 29, dwood[0])

    # 2) Lower 3/4 Slotted Butt-Rest Trough Plank (`x=11..52, y=22..26`)
    cv.hline(11, 52, 22, dwood[0])
    # Visible 2px sunlit 3/4 top surface cradling weapon butts (y=23..24)
    for x in range(11, 53):
        cv.px(x, 23, wood[4] if x < 36 else wood[3])
        cv.px(x, 24, cedar[4] if (x % 8 not in (0, 1)) else wood[2])
    # Carved darkwood front apron (y=25..26)
    for x in range(11, 53):
        cv.px(x, 25, dwood[3] if (x % 4 != 0) else yellow[3])
        cv.px(x, 26, dwood[0])

    # 3) Heavy Upright Carved Side Pillars (left x=8..11, right x=52..55, y=9..25)
    for ux0, is_left in ((8, True), (52, False)):
        # Gilded lotus finial cap (y=9..11)
        cv.hline(ux0 + 1, ux0 + 2, 9, yellow[5] if is_left else yellow[4])
        cv.hline(ux0, ux0 + 3, 10, yellow[4])
        cv.px(ux0, 10, dwood[0])
        cv.px(ux0 + 3, 10, dwood[0])
        cv.hline(ux0, ux0 + 3, 11, yellow[2])
        for y in range(12, 25):
            cv.px(ux0, y, dwood[0])
            cv.px(ux0 + 1, y, wood[4] if is_left else wood[3])
            cv.px(ux0 + 2, y, dwood[3] if is_left else dwood[2])
            cv.px(ux0 + 3, y, dwood[0])

    # 4) Back edge of upper 3/4 cross-beam (y=13..14, behind weapon shafts)
    cv.hline(7, 56, 13, dwood[0])
    for x in range(8, 56):
        cv.px(x, 14, cedar[5] if x < 36 else wood[4])
    cv.px(7, 14, dwood[0])
    cv.px(56, 14, dwood[0])


def _draw_weapon_rack_front_bar(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Front locking rail of the upper 3/4 cross-beam overlapping the weapon shafts (y=15..16)."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    yellow = pal.ramp("yellow")

    # Overlaps across shafts at y=15..16 with brass stud pins so weapons sit INSIDE 3/4 notches!
    for x in range(7, 57):
        if x in (7, 56):
            cv.px(x, 15, dwood[0])
            cv.px(x, 16, dwood[0])
            continue
        is_stud = x in (11, 20, 27, 35, 43, 52)
        cv.px(x, 15, yellow[4] if is_stud else (wood[3] if x < 36 else dwood[4]))
        cv.px(x, 16, dwood[0])


def _draw_eighteen_arms_polearms(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Crescent Guandao, Red-Tasseled Spear, Monk Spade, Halberd & Twin Broadswords."""
    steel = pal.ramp("steel")
    cwhite = pal.ramp("coolwhite")
    white = pal.ramp("white")
    red = pal.ramp("red")
    yellow = pal.ramp("yellow")
    brick = pal.ramp("brick")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")
    dwood = pal.ramp("darkwood")
    teal = pal.ramp("teal")

    # --- Weapon 1: Green-Dragon Crescent Guandao (`청룡언월도`, x=13..19, y=1..27) ---
    # Crimson-lacquered shaft + iron butt spike
    for y in range(11, 26):
        cv.px(15, y, brick[4])
        cv.px(16, y, brick[2])
        cv.px(17, y, dwood[0])
    cv.px(15, 26, steel[5])
    cv.px(16, 26, steel[2])
    # Golden dragon-mouth blade collar (y=9..11) + crimson tassel (x=13..14, y=10..12)
    cv.hline(14, 17, 9, yellow[5])
    cv.hline(14, 17, 10, yellow[4])
    cv.px(17, 10, yellow[2])
    cv.px(13, 10, red[4])
    cv.px(13, 11, red[3])
    cv.px(14, 11, red[2])
    # Sweeping curved heavy Guandao blade (y=1..8, x=13..19)
    guandao_rows = [
        ".SS...",  # y=1: hooked tip
        ".WSSS.",  # y=2
        "..WSSS",  # y=3
        "...WSS",  # y=4: notched back + broad belly
        "..CWSS",  # y=5
        "..CWSM",  # y=6
        "..CSMM",  # y=7
        "...SM.",  # y=8
    ]
    cv.stamp_pattern(
        13,
        1,
        guandao_rows,
        {"W": white[6], "C": cwhite[5], "S": steel[5], "M": steel[2]},
    )
    # Material steel[0] soft contour along right/back spine of Guandao
    for gx, gy in ((16, 1), (18, 2), (19, 3), (19, 4), (19, 5), (19, 6), (18, 7), (17, 8)):
        cv.px(gx, gy, steel[0])

    # --- Weapon 2: Red-Tasseled Jianghu Long Spear (`홍영창`, x=21..26, y=0..27) ---
    # Waxed ash shaft
    for y in range(10, 26):
        cv.px(23, y, cedar[5])
        cv.px(24, y, wood[3])
        cv.px(25, y, wood[0], only_empty=True)
    cv.px(23, 26, steel[4])
    cv.px(24, 26, steel[1])
    # Diamond steel spearhead (y=0..6, tightly connected silhouette!)
    cv.px(23, 0, white[6])
    cv.px(23, 1, white[6])
    cv.px(24, 1, steel[4])
    cv.px(22, 2, cwhite[5])
    cv.px(23, 2, white[6])
    cv.px(24, 2, steel[4])
    cv.px(25, 2, steel[0])
    for y in (3, 4):
        cv.px(22, y, cwhite[5] if y == 3 else steel[4])
        cv.px(23, y, white[6] if y == 3 else steel[5])
        cv.px(24, y, steel[3])
        cv.px(25, y, steel[0])
    cv.px(23, 5, steel[5])
    cv.px(24, 5, steel[2])
    cv.hline(23, 24, 6, yellow[4])
    # Flaring crimson horsehair tassel (`홍영`, y=7..9)
    cv.hline(22, 25, 7, red[4])
    cv.hline(21, 26, 8, red[3])
    cv.px(22, 8, red[5])
    cv.px(21, 9, red[4])
    cv.px(22, 9, red[3])
    cv.px(25, 9, red[2])
    cv.px(26, 9, red[1])

    # --- Weapon 3: Shaolin Crescent Monk Spade (`월아산`, x=28..34, y=2..27) ---
    for y in range(8, 25):
        cv.px(31, y, wood[4] if y % 4 != 0 else yellow[4])
        cv.px(32, y, dwood[2])
    # Flat flared steel spade heel at bottom (y=24..26)
    cv.hline(30, 33, 25, steel[4])
    cv.hline(30, 33, 26, steel[2])
    # Upward gleaming steel crescent moon horns at top (x=28..34, y=2..7)
    spade_crescent = [
        "W.....S",  # y=2: twin crescent horn tips
        "WS...SM",  # y=3
        ".WSSSM.",  # y=4
        "..WSM..",  # y=5
        "..YYY..",  # y=6: brass ring collar
        "...Y...",  # y=7
    ]
    cv.stamp_pattern(
        28,
        2,
        spade_crescent,
        {"W": white[6], "S": steel[5], "M": steel[2], "Y": yellow[4]},
    )
    cv.px(29, 5, steel[0])
    cv.px(33, 5, steel[0])

    # --- Weapon 4: Fangtian Crescent Halberd (`방천화극`, x=36..42, y=1..27) ---
    for y in range(10, 26):
        cv.px(38, y, dwood[4])
        cv.px(39, y, dwood[1])
    cv.px(38, 26, steel[4])
    # Central needle spearhead (x=38..39, y=1..8)
    cv.px(38, 1, white[6])
    for y in range(2, 9):
        cv.px(38, y, cwhite[5] if y < 6 else steel[5])
        cv.px(39, y, steel[2] if y < 7 else yellow[4])
    # Connected symmetric twin crescent halberd ears (x=36..42, y=3..7)
    cv.px(36, 3, white[6])
    cv.px(41, 3, cwhite[5])
    cv.px(36, 4, cwhite[5])
    cv.px(37, 5, yellow[4])
    cv.px(36, 5, steel[5])
    cv.px(36, 6, steel[4])
    cv.px(36, 7, steel[2])
    cv.px(41, 4, steel[5])
    cv.px(40, 5, yellow[4])
    cv.px(41, 5, steel[4])
    cv.px(42, 5, steel[0])
    cv.px(41, 6, steel[5])
    cv.px(42, 6, steel[0])
    cv.px(41, 7, steel[3])
    # Crimson silk halberd knot (y=9..10)
    cv.hline(37, 40, 9, red[4])
    cv.px(37, 10, red[3])
    cv.px(40, 10, red[2])

    # --- Weapon 5: Nine-Ring Broadsword (`구환대도`) & Jade-Scabbard Jian (`보검`, x=44..51, y=3..26) ---
    # Broad curved saber blade standing blade-up (x=44..48, y=3..13)
    saber_rows = [
        "..WS",  # y=3: swept saber point
        ".WSS",  # y=4
        ".WSY",  # y=5: golden spine ring 1
        ".WSM",  # y=6
        ".WSY",  # y=7: golden spine ring 2
        ".CSM",  # y=8
        ".CSY",  # y=9: golden spine ring 3
        ".CSM",  # y=10
        ".CSY",  # y=11: golden spine ring 4
        "..SM",  # y=12
    ]
    cv.stamp_pattern(
        44,
        3,
        saber_rows,
        {"W": white[6], "C": cwhite[5], "S": steel[5], "M": steel[2], "Y": yellow[4]},
    )
    # Brass S-guard (y=13) + cord-wrapped long hilt & crimson pommel ring (y=14..24)
    cv.hline(44, 48, 13, yellow[5])
    cv.px(48, 13, yellow[3])
    for y in range(14, 24):
        cv.px(46, y, red[3] if y % 2 == 0 else dwood[3])
        cv.px(47, y, dwood[1])
    cv.px(46, 24, yellow[4])
    cv.px(45, 25, red[4])

    # Companion Jade-Green Scabbarded Jian Sword (`청옥 보검`, x=49..51, y=7..25)
    cv.px(50, 7, yellow[5])  # Pommel
    for y in range(8, 12):
        cv.px(50, y, wood[4])
    cv.hline(49, 51, 12, yellow[4])  # Guard
    for y in range(13, 25):
        if y in (17, 21):
            cv.px(49, y, yellow[4])
            cv.px(50, y, yellow[3])
        else:
            cv.px(49, y, teal[4])
            cv.px(50, y, teal[2])
        cv.px(51, y, teal[0], only_empty=True)
    cv.px(49, 25, yellow[5])  # Scabbard chape
    cv.px(50, 25, yellow[3])


def build_weapon_rack_outdoor(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1) Grounded 2-tone contact shadow (y=27..30, row 31 clean)
    cv.contact_shadow_rounded_rect(4, 27, 60, 30, asphalt[0], pave[1])

    # 2) Heavy 3/4 darkwood base plinths, butt-rest plank & side posts
    _draw_weapon_rack_frame_back(cv, pal)

    # 3) Upright gleaming polearms & broadswords
    _draw_eighteen_arms_polearms(cv, pal)

    # 4) Front locking bar of the 3/4 notched cross-beam
    _draw_weapon_rack_front_bar(cv, pal)

    return cv.to_image()


# ===========================================================================
# 5. mu-w12-wine-jar-pyramid.png (3x2 = 48x32px)
#    Stacked Shaoxing Wine Jars (`소흥주 붉은 봉인 술독 더미`):
#    6 plump glazed brown earthenware wine amphorae (`brick`/`earth`/`cha` with
#    specular ceramic highlights) tied at the neck with pleated crimson cloth
#    seals (`red`) & red diamond `酒` labels on wooden pallet.
# ===========================================================================


def _draw_wooden_wine_pallet(cv: PixelCanvas, pal: PaletteBank) -> None:
    """3/4 slatted heavy oak/cedar tavern pallet (`목재 깔판`, x=4..44, y=21..29)."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    straw = pal.ramp("straw")
    asphalt = pal.ramp("asphalt")

    # 3/4 receding top deck slats (y=21..25, widening from x=6..41 to x=4..43)
    cv.hline(6, 41, 21, wood[0])
    for y in range(22, 26):
        xl = 5 if y <= 23 else 4
        xr = 42 if y <= 23 else 43
        cv.px(xl, y, wood[0])
        cv.px(xr, y, wood[0])
        for x in range(xl + 1, xr):
            if y == 23:
                # Slat gap line
                cv.px(x, y, wood[2])
            else:
                cv.px(x, y, cedar[5] if (x < 26 and y == 22) else cedar[4 if x < 34 else 3])

    # Front pallet fascia beam + 3 sleeper blocks & carry slots (y=26..28)
    cv.hline(4, 43, 26, wood[3])
    cv.px(4, 26, wood[0])
    cv.px(43, 26, wood[0])
    for x in range(4, 44):
        in_block = (4 <= x <= 10) or (21 <= x <= 26) or (37 <= x <= 43)
        if in_block:
            is_edge = x in (4, 10, 21, 26, 37, 43)
            cv.px(x, 27, wood[0] if is_edge else wood[2])
            cv.px(x, 28, dwood[0])
        else:
            # Recessed dark pallet forklift/carry slot
            cv.px(x, 27, dwood[0])
            cv.px(x, 28, asphalt[0])

    # Woven golden straw stabilizing rings (`짚단 받침`) on pallet under the 3 bottom jars
    for rcx in (10, 23, 36):
        cv.hline(rcx - 4, rcx + 4, 25, straw[4])
        cv.px(rcx - 5, 25, straw[2])
        cv.px(rcx + 5, 25, straw[2])


def _draw_shaoxing_wine_amphora(
    cv: PixelCanvas,
    pal: PaletteBank,
    cx: int,
    top_y: int,
    *,
    full_label: bool,
) -> None:
    """Single plump glazed brown Shaoxing wine amphora with pleated crimson seal & `酒` diamond."""
    cha = pal.ramp("cha")
    brick = pal.ramp("brick")
    earth = pal.ramp("earth")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")

    # Amphora total height = 14px (top_y .. top_y+13), max width = 13px (cx-6 .. cx+6)
    # Row widths from mouth seal (dy=0..3) through plump shoulder/belly (dy=4..10) to tapered base (dy=11..13)
    half_widths = [
        2,  # dy=0: domed crimson cloth top
        4,  # dy=1: cloth cap shoulder
        4,  # dy=2: corded neck cinch
        5,  # dy=3: ruffled crimson cloth skirt pleats!
        6,  # dy=4: upper ceramic shoulder (specular glaze highlight!)
        6,  # dy=5: upper-mid plump belly
        6,  # dy=6: widest amphora belly + braided hemp waist cord
        6,  # dy=7: mid-lower belly
        6,  # dy=8: lower belly
        5,  # dy=9: lower taper
        5,  # dy=10: lower taper
        4,  # dy=11: foot taper
        3,  # dy=12: glazed foot ring
    ]

    for dy, hw in enumerate(half_widths):
        y = top_y + dy
        xl = cx - hw
        xr = cx + hw
        for x in range(xl, xr + 1):
            dx = x - cx

            # 1) Pleated Crimson Cloth Seal & Golden Hemp Neck Cord (dy=0..3)
            if dy <= 3:
                if dy == 0:
                    if abs(dx) == hw:
                        cv.px(x, y, red[0])
                    else:
                        cv.px(x, y, red[5] if dx <= 0 else red[4])
                elif dy == 1:
                    if abs(dx) == hw:
                        cv.px(x, y, red[0])
                    else:
                        cv.px(x, y, red[5] if dx < 0 else (red[4] if dx <= 1 else red[2]))
                elif dy == 2:
                    # Cinched golden hemp cord tied tight around jar neck
                    if abs(dx) == hw:
                        cv.px(x, y, cha[0])
                    else:
                        cv.px(x, y, yellow[5] if dx < 0 else (straw[4] if dx <= 1 else straw[2]))
                else:
                    # dy == 3: Pleated crimson cloth seal skirt (`주름진 붉은 봉인포`)
                    if abs(dx) == hw:
                        cv.px(x, y, red[0])
                    else:
                        pleat = (dx + 5) % 2 == 0
                        if dx < 0:
                            cv.px(x, y, red[4] if pleat else red[2])
                        else:
                            cv.px(x, y, red[3] if pleat else maple[1])
                continue

            # 2) Plump Glazed Brown Earthenware Body (`cha`/`brick`/`earth` + specular highlight)
            if abs(dx) == hw or dy == 12:
                # Material-colored ceramic dark contour (`cha[0]` / `brick[0]`)
                cv.px(x, y, cha[0] if dx >= 0 else brick[0])
                continue

            # Braided hemp carrying/reinforcing waist cord at dy=6 (flanking diamond label)
            if dy == 6 and abs(dx) >= 3:
                cv.px(x, y, straw[5] if dx < 0 else straw[3])
                continue

            # Crisp 2x2 glossy ceramic specular highlight on upper-left shoulder (dy=4..5, dx=-4..-2)
            if dy == 4 and dx in (-4, -3):
                cv.px(x, y, cream[6] if dx == -3 else cha[7])
                continue
            if dy == 5 and dx == -4:
                cv.px(x, y, cha[7])
                continue
            if dy == 5 and dx == -3:
                cv.px(x, y, cha[6])
                continue

            # Spherical 3D warm brown-red earthenware glaze shading
            nx = dx / max(1.0, float(hw))
            ny = (dy - 7.0) / 5.5
            light = -0.65 * nx - 0.45 * ny
            if light > 0.32:
                cv.px(x, y, cha[5])
            elif light > 0.10:
                cv.px(x, y, brick[4] if (dx + dy) % 3 == 0 else cha[4])
            elif light > -0.14:
                cv.px(x, y, earth[2] if dy <= 7 else cha[3])
            elif light > -0.36:
                cv.px(x, y, brick[2] if dy <= 8 else cha[2])
            else:
                cv.px(x, y, cha[1])

    # 3) Crisp Rotated Crimson Diamond Wine-Gourd Seal Emblem (zero text glyphs, centered at cx, top_y+7)
    ly_c = top_y + 7
    max_r = 3 if full_label else 2
    for ldy in range(-max_r, max_r + 1):
        rem = max_r - abs(ldy)
        y = ly_c + ldy
        for ldx in range(-rem, rem + 1):
            x = cx + ldx
            md = abs(ldx) + abs(ldy)
            if md == max_r:
                cv.px(x, y, red[4] if (ldx + ldy) <= 0 else red[2])
            else:
                # Tiny golden gourd-pearl emblem centered inside crimson diamond
                is_gem = (ldx == 0 and ldy in (-1, 0, 1)) if full_label else (ldx == 0 and ldy == 0)
                if is_gem:
                    cv.px(x, y, pal.c("orange", 5) if ldy <= 0 else pal.c("cha", 6))
                else:
                    cv.px(x, y, red[3] if ldx <= 0 else maple[2])


def build_wine_jar_pyramid(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 32)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    cha = pal.ramp("cha")
    cream = pal.ramp("cream")
    red = pal.ramp("red")

    # 1) Grounded 2-step contact shadow (y=27..30, row 31 clean)
    cv.contact_shadow_rounded_rect(3, 27, 45, 30, asphalt[0], pave[1])

    # 2) Heavy 3/4 slatted wooden pallet & straw cushion rings
    _draw_wooden_wine_pallet(cv, pal)

    # 3) 6 Plump Glazed Brown Earthenware Amphorae in a True 1 + 2 + 3 = 6 Pyramid!
    #    Painted back/top-to-front so lower tiers overlap naturally in 3/4 perspective:
    #    - Jar #6 (Tier 3 apex): cx=23, top_y=1
    _draw_shaoxing_wine_amphora(cv, pal, 23, 1, full_label=False)

    #    - Jars #4 & #5 (Tier 2 middle pair): cx=16 & cx=30, top_y=7
    _draw_shaoxing_wine_amphora(cv, pal, 16, 7, full_label=False)
    _draw_shaoxing_wine_amphora(cv, pal, 30, 7, full_label=False)

    #    - Jars #1, #2, #3 (Tier 1 front pallet row): cx=10, cx=23, cx=36, top_y=13
    _draw_shaoxing_wine_amphora(cv, pal, 10, 13, full_label=True)
    _draw_shaoxing_wine_amphora(cv, pal, 23, 13, full_label=True)
    _draw_shaoxing_wine_amphora(cv, pal, 36, 13, full_label=True)

    # 4) Compact glazed ceramic pouring flask (`소흥주 주병`) nestled on right pallet corner (x=42..45, y=20..25)
    cv.hline(43, 44, 20, red[4])  # Red stopper
    cv.hline(43, 44, 21, cha[5])
    for y in (22, 23, 24):
        cv.px(42, y, cream[6] if y == 22 else cha[5])
        cv.px(43, y, cha[4])
        cv.px(44, y, cha[2])
        cv.px(45, y, cha[0])
    cv.hline(42, 45, 25, cha[0])

    return cv.to_image()


# ===========================================================================
# 6. mu-w12-horse-tethering-post.png (4x2 = 64x32px)
#    Inn Hitching Post & Water Trough (`객잔 앞 여물통과 말뚝`):
#    carved stone dragon/lion-head hitching pillars (`stone`) with timber
#    tie-rail & hemp reins beside a hollowed wooden water trough (`wood`/`teal`
#    water) & golden fodder basket (`straw`).
# ===========================================================================


def _draw_carved_stone_hitching_pillar(cv: PixelCanvas, pal: PaletteBank, cx: int) -> None:
    """Carved stone lion/dragon-head hitching pillar (`석조 사자두/용두 말뚝`, y=2..28)."""
    stone = pal.ramp("stone")
    flag = pal.ramp("flagstone")
    yellow = pal.ramp("yellow")
    moss = pal.ramp("moss")

    # 1) Molded square granite pedestal base firmly planted on ground (cx-4..cx+4, y=23..28)
    cv.hline(cx - 3, cx + 3, 23, stone[0])
    cv.hline(cx - 4, cx + 4, 24, stone[6])
    cv.px(cx - 4, 24, stone[0])
    cv.px(cx + 4, 24, stone[0])
    for y in range(25, 28):
        cv.px(cx - 4, y, stone[0])
        cv.px(cx + 4, y, stone[0])
        for x in range(cx - 3, cx + 4):
            if y == 27 and x in (cx - 2, cx + 2):
                cv.px(x, y, moss[2])
            else:
                cv.px(x, y, stone[5] if x < cx else (stone[3] if x <= cx + 1 else stone[2]))
    cv.hline(cx - 4, cx + 4, 28, stone[0])

    # 2) Chamfered stone shaft (cx-2..cx+2, y=10..23)
    for y in range(10, 24):
        cv.px(cx - 3, y, stone[0])
        cv.px(cx + 3, y, stone[0])
        if y == 10:
            # Carved lotus necking collar beneath lion/dragon head
            cv.hline(cx - 2, cx + 2, y, stone[6])
            cv.px(cx + 2, y, stone[3])
        elif y == 22:
            cv.hline(cx - 2, cx + 2, y, stone[2])
        else:
            cv.px(cx - 2, y, stone[6] if y < 18 else stone[5])
            cv.px(cx - 1, y, stone[5])
            cv.px(cx, y, flag[4] if y % 3 != 0 else stone[4])
            cv.px(cx + 1, y, stone[3])
            cv.px(cx + 2, y, stone[2])

    # 3) Sculpted 3/4 Stone Guardian Lion / Dragon Head Finial (`사자두/용두`, cx-3..cx+3, y=2..9)
    #    Features curled mane/horns at left, fierce brow, dark eye socket, projecting snout at right & brass ring!
    head_rows = [
        "..SSSS..",  # y=2: sculpted crown & horn/mane crest
        ".SHHHMS.",  # y=3: sunlit forehead & mane curls
        "SHHHDMMS",  # y=4: brow ridge + deep carved eye ('D')
        "SHMDDHHS",  # y=5: flared dragon/lion snout jutting right
        "SMMHHMMS",  # y=6: open jaw & carved cheek curls
        ".SMYYMS.",  # y=7: gleaming brass hitching ring ('Y') in jaws!
        "..SYYS..",  # y=8: lower brass ring + carved beard
        ".SHHHMS.",  # y=9: lotus pedestal collar
    ]
    cv.stamp_pattern(
        cx - 4,
        2,
        head_rows,
        {
            "S": stone[0],
            "H": stone[6],
            "M": stone[4],
            "D": stone[1],
            "Y": yellow[4],
        },
    )
    cv.px(cx - 2, 3, stone[6])
    cv.px(cx, 7, yellow[5])


def _draw_timber_tie_rail_and_reins(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Heavy seasoned 3/4 timber tie-rail (`x=2..34, y=11..14`) + looped braided hemp reins."""
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    dwood = pal.ramp("darkwood")
    straw = pal.ramp("straw")
    red = pal.ramp("red")
    steel = pal.ramp("steel")

    # Projecting left tenon (x=2..4), central rail span (x=11..24), and right tenon (x=31..34)
    for x0, x1 in ((2, 4), (11, 24), (31, 34)):
        cv.hline(x0, x1, 11, wood[0])
        for x in range(x0, x1 + 1):
            if x in (2, 34):
                cv.px(x, 12, wood[0])
                cv.px(x, 13, wood[0])
            else:
                cv.px(x, 12, cedar[5] if x < 24 else cedar[4])
                cv.px(x, 13, wood[3] if x < 24 else wood[2])
        cv.hline(x0, x1, 14, dwood[0])

    # Mortise shadow collars where timber passes through the stone pillars
    for mx in (5, 10, 25, 30):
        cv.vline(mx, 11, 14, dwood[0])

    # Braided Hemp Horse Reins & Crimson Martial Bridle Tassel (`삼베 고삐`, x=14..22, y=11..23)
    # Three tight rope wraps over the timber rail (x=15..18, y=11..14)
    for rx in (15, 16, 17, 18):
        cv.px(rx, 11, straw[5] if rx % 2 == 1 else straw[3])
        cv.px(rx, 12, straw[5] if rx % 2 == 1 else straw[4])
        cv.px(rx, 13, straw[3] if rx % 2 == 1 else straw[2])
        cv.px(rx, 14, straw[1])

    # Hanging braided rein loop + iron bit ring & crimson tassel knot (y=15..22, clean 2px rope!)
    cv.px(16, 15, red[4])  # Crimson bridle knot
    cv.px(17, 15, red[3])
    cv.px(15, 16, red[3])
    loop_pts = [
        (15, 17, straw[5], straw[2]),
        (15, 18, straw[5], straw[2]),
        (16, 19, straw[4], straw[2]),
        (17, 20, straw[4], straw[1]),
        (18, 20, straw[4], straw[1]),
        (19, 19, straw[4], straw[1]),
        (19, 18, straw[3], straw[1]),
        (19, 17, straw[3], straw[1]),
        (18, 16, straw[4], straw[2]),
    ]
    for lx, ly, c_hi, c_lo in loop_pts:
        cv.px(lx, ly, c_hi)
        cv.px(lx + 1, ly, c_lo, only_empty=True)
    # Trailing braided rope tail + brass/iron bit ring (`재갈 고리`)
    for ty in (21, 22):
        cv.px(16, ty, straw[4])
        cv.px(17, ty, straw[1])
    cv.px(19, 15, steel[5])
    cv.px(20, 15, steel[2])


def _draw_hollowed_water_trough(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Hollowed 3/4 wooden livestock water trough (`통나무 여물/물통`, x=29..50, y=14..29)."""
    dwood = pal.ramp("darkwood")
    wood = pal.ramp("wood")
    cedar = pal.ramp("cedar")
    steel = pal.ramp("steel")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")
    white = pal.ramp("white")

    # 1) Twin notched cross-log cradle feet (x=31..35 and x=44..48, y=26..29)
    for fx0 in (31, 44):
        cv.rect(fx0, 26, fx0 + 3, 28, dwood[2])
        cv.vline(fx0, 26, 28, dwood[0])
        cv.vline(fx0 + 3, 26, 28, dwood[0])
        cv.hline(fx0, fx0 + 3, 29, dwood[0])
        cv.px(fx0 + 1, 27, wood[3])

    # 2) Generous 3/4 Top Rim & Shimmering `teal` Water Basin (x=29..50, y=14..20)
    # Back timber wall rim (y=14..15)
    cv.hline(30, 49, 14, dwood[0])
    cv.hline(29, 50, 15, cedar[5])
    cv.px(29, 15, dwood[0])
    cv.px(50, 15, dwood[0])

    # Clear rippling `teal` water interior (x=31..48, y=16..19) + thick side timber walls
    for y in range(16, 20):
        cv.px(29, y, dwood[0])
        cv.px(30, y, cedar[4] if y < 18 else wood[3])
        cv.px(49, y, wood[3] if y < 18 else wood[2])
        cv.px(50, y, dwood[0])
        for x in range(31, 49):
            if y == 16:
                # Shaded inner timber back wall wet-line just above water
                cv.px(x, y, teal[1] if x > 33 else teal[2])
            elif y == 17:
                cv.px(x, y, white[6] if x in (34, 35, 42) else (teal[5] if x < 41 else teal[4]))
            elif y == 18:
                cv.px(x, y, glass[6] if x in (37, 38, 39) else (teal[4] if x < 43 else teal[3]))
            else:
                cv.px(x, y, teal[5] if x in (33, 44, 45) else teal[2])

    # Front sunlit timber lip (y=20)
    cv.hline(29, 50, 20, cedar[5])
    cv.px(29, 20, dwood[0])
    cv.px(50, 20, dwood[0])
    for x in range(44, 50):
        cv.px(x, 20, cedar[4])

    # 3) Hewn Timber Front Trough Face & Forged Iron Corner Bands (y=21..26)
    for y in range(21, 27):
        cv.px(29, y, dwood[0])
        cv.px(50, y, dwood[0])
        for x in range(30, 50):
            if y == 26:
                cv.px(x, y, dwood[0])
                continue
            # Forged iron reinforcing straps near left & right ends (x=31, x=48)
            if x in (31, 48):
                cv.px(x, y, steel[5] if y == 22 else (steel[3] if y < 25 else steel[1]))
                continue
            if y == 21:
                cv.px(x, y, wood[4] if x < 42 else wood[3])
            elif y == 23:
                # Natural hewn-log adze groove
                cv.px(x, y, dwood[2] if (x % 5 != 0) else wood[2])
            elif y == 24:
                cv.px(x, y, wood[3] if x < 41 else wood[2])
            else:
                cv.px(x, y, dwood[3] if y == 22 else dwood[2])


def _draw_golden_fodder_basket(cv: PixelCanvas, pal: PaletteBank) -> None:
    """Round 3/4 woven bamboo/straw basket overflowing with golden hay fodder (`x=50..62, y=12..29`)."""
    straw = pal.ramp("straw")
    yellow = pal.ramp("yellow")
    cream = pal.ramp("cream")
    moss = pal.ramp("moss")
    cedar = pal.ramp("cedar")
    wood = pal.ramp("wood")

    # 1) Mound of golden cut straw & fodder stalks spilling above rim (x=51..61, y=12..19)
    hay_rows = [
        "...YS.Y...",  # y=12: crisp straw blade tips
        ".YSSWYSS..",  # y=13
        "SWYSYYSMY.",  # y=14: sunlit golden hay + fresh green clover sprig ('M')
        "YSWYYSSWYS",  # y=15
        "SSYYMSYYSD",  # y=16
        "YSSWYYYSSD",  # y=17
        ".SSYYYYSD.",  # y=18
    ]
    cv.stamp_pattern(
        51,
        12,
        hay_rows,
        {
            "W": cream[6],
            "Y": yellow[5],
            "S": straw[4],
            "D": straw[2],
            "M": moss[4],
        },
    )
    # Soft straw[0] outer wisps only where needed for crisp silhouette
    cv.px(50, 15, straw[0], only_empty=True)
    cv.px(61, 15, straw[0], only_empty=True)
    cv.px(50, 16, straw[0], only_empty=True)
    cv.px(61, 16, straw[0], only_empty=True)

    # 2) Rolled bamboo/rattan basket rim + side rope ear-handles (y=18..20)
    cv.hline(51, 60, 18, wood[0])
    for x in range(51, 61):
        cv.px(x, 19, straw[5] if x % 2 == 0 else cedar[4])
    cv.px(50, 19, wood[0])
    cv.px(61, 19, wood[0])
    # Side ear handles at y=20..21
    cv.px(50, 20, straw[4])
    cv.px(49, 20, wood[0], only_empty=True)
    cv.px(61, 20, straw[2])
    cv.px(62, 20, wood[0], only_empty=True)

    # 3) Woven cross-hatch round basket belly tapering to foot ring (y=20..28)
    for y in range(20, 29):
        shrink = 0 if y <= 24 else (1 if y <= 26 else 2)
        xl = 51 + shrink
        xr = 60 - shrink
        if y == 28:
            cv.hline(xl, xr, y, wood[0])
            continue
        cv.px(xl - 1, y, wood[0])
        cv.px(xr + 1, y, wood[0])
        for x in range(xl, xr + 1):
            weave = (x + y) % 2 == 0
            if y == 23:
                # Horizontal rattan belly band
                cv.px(x, y, cedar[4] if x < 56 else wood[3])
            elif x <= 54:
                cv.px(x, y, straw[5] if weave else straw[3])
            elif x <= 57:
                cv.px(x, y, straw[4] if weave else cedar[3])
            else:
                cv.px(x, y, straw[2] if weave else wood[2])


def build_horse_tethering_post(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    asphalt = pal.ramp("asphalt")
    pave = pal.ramp("pavement")

    # 1) Grounded 2-step contact shadow across hitching posts, trough & fodder basket
    cv.contact_shadow_rounded_rect(3, 26, 61, 30, asphalt[0], pave[1])

    # 2) Twin carved stone lion/dragon-head hitching pillars (left cx=8, right cx=28)
    _draw_carved_stone_hitching_pillar(cv, pal, 8)
    _draw_carved_stone_hitching_pillar(cv, pal, 28)

    # 3) Seasoned 3/4 timber tie-rail & coiled braided hemp reins
    _draw_timber_tie_rail_and_reins(cv, pal)

    # 4) Hollowed 3/4 wooden livestock water trough brimming with `teal` water
    _draw_hollowed_water_trough(cv, pal)

    # 5) Overflowing woven golden straw fodder basket
    _draw_golden_fodder_basket(cv, pal)

    return cv.to_image()


# ===========================================================================
# Batch Registry, CLI Runner & Strict Palette/Alpha Verification
# ===========================================================================

SPRITE_BUILDERS: list[tuple[str, tuple[int, int], Callable[[PaletteBank], Image.Image]]] = [
    ("mu-w12-spectator-stand-n.png", (96, 64), build_spectator_stand_n),
    ("mu-w12-tea-stall-canopy.png", (64, 48), build_tea_stall_canopy),
    ("mu-w12-diviner-stall.png", (48, 48), build_diviner_stall),
    ("mu-w12-weapon-rack-outdoor.png", (64, 32), build_weapon_rack_outdoor),
    ("mu-w12-wine-jar-pyramid.png", (48, 32), build_wine_jar_pyramid),
    ("mu-w12-horse-tethering-post.png", (64, 32), build_horse_tethering_post),
]


def generate_all(out_dir: Path, palette_path: Path = PALETTE_PATH) -> int:
    """Render all 6 G29 Gold Standard sprites and verify locked-palette & alpha compliance."""
    out_dir.mkdir(parents=True, exist_ok=True)
    pal = PaletteBank(palette_path)
    allowed_rgb = load_palette(palette_path)

    import shutil
    import tempfile

    failed = 0
    with tempfile.TemporaryDirectory(prefix="stage_g29_") as tmp_s:
        stage_dir = Path(tmp_s)
        staged: list[tuple[Path, Path]] = []
        for filename, expected_size, builder in SPRITE_BUILDERS:
            img = builder(pal)
            if img.size != expected_size:
                raise ValueError(f"{filename}: expected {expected_size}, got {img.size}")
            stg_path = stage_dir / filename
            img.save(stg_path, format="PNG")

            rep = verify_sprite(stg_path, allowed_rgb, forbid_pure_black=True)
            status = "PASS" if rep.ok else "FAIL"
            if not rep.ok:
                failed += 1
            else:
                staged.append((stg_path, out_dir / filename))
            err_s = f" | {'; '.join(rep.errors)}" if rep.errors else ""
            print(
                f"[{status}] {filename:36s} {rep.width:3d}x{rep.height:<3d} "
                f"colors={rep.unique_colors:2d} dL={rep.oklab_dl_span:4.1f} adj={rep.adj_oklab_dl:4.2f} "
                f"pv={rep.palette_violations} av={rep.alpha_violations} "
                f"sha={rep.pixel_sha256[:12]}{err_s}"
            )

        if failed == 0:
            for stg_path, dest_path in staged:
                shutil.copy2(stg_path, dest_path)

    print(f"G29 Summary: {len(SPRITE_BUILDERS) - failed}/{len(SPRITE_BUILDERS)} PASS -> {out_dir}")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate G29 Gold Standard murim-wuxia market & arena sprites (6 PNGs)"
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Target staging directory for the 6 generated 1x PNGs",
    )
    parser.add_argument(
        "--palette",
        type=Path,
        default=PALETTE_PATH,
        help="Locked JSON palette path",
    )
    args = parser.parse_args(argv)
    return generate_all(args.out, args.palette)


if __name__ == "__main__":
    raise SystemExit(main())
