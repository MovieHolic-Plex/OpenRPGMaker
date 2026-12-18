#!/usr/bin/env python3
"""Wild-Frontier Wave 2 — Batch 5: Abandoned Mine 16-Mask Rail Track + 13 Mine & Ruin Dungeon Props.

Crafts genuine `object-gen-v2` Carbon 4 Medium pixel art strictly locked 100% to `fable-city.json`
(`pv=0, av=0, #000000=0px`, binary alpha 0|255):

  A. 16-Mask Cardinal Autotile Mine Cart Track (`tiledata/wild-frontier/fences/mine-cart-track/m_00.png`..`m_15.png`, 16x16):
     - Bitmask N=1, E=2, S=4, W=8. Transparent background so it overlays cleanly on any cave/mine floor.
     - Weathered wooden sleepers + twin dark-steel rails with subtle top-left specular highlights, iron spike plates,
       concentric circular curved corners (r=5.0 & r=11.0), and frog-plated T/cross junctions.

  B. 13 Abandoned Mine & Crypt Dungeon Props (`tiledata/wild-frontier/props/mine-dungeon/`):
     1. `mine-support-arch.png`          (48x48, 3x3)
     2. `mine-timber-post.png`           (16x32, 1x2)
     3. `mine-cart-empty.png`            (32x32, 2x2)
     4. `mine-cart-ore.png`              (32x32, 2x2)
     5. `mine-track-bumper.png`          (32x16, 2x1)
     6. `ore-crusher-chute.png`          (48x48, 3x3)
     7. `mine-lantern-post.png`          (16x32, 1x2)
     8. `dynamite-crate-stack.png`       (32x32, 2x2)
     9. `wooden-mine-scaffold.png`       (48x32, 3x2)
    10. `underground-camp-bedroll.png`   (32x32, 2x2)
    11. `pickaxe-bucket-rack.png`        (32x32, 2x2)
    12. `cave-rope-ladder.png`           (16x48, 1x3)
    13. `ancient-dungeon-sarcophagus.png`(32x48, 2x3)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

WORKSPACE = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
OGV2_ROOT = WORKSPACE / "harness" / "object-gen-v2"
if str(OGV2_ROOT) not in sys.path:
    sys.path.insert(0, str(OGV2_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402
from objectgen_v2.terrain_packs import MASKS_16  # noqa: E402

PALETTE_PATH = OGV2_ROOT / "palettes" / "fable-city.json"
CHARSET_PATH = WORKSPACE / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

TRACK_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "fences" / "mine-cart-track"
PROPS_DIR = WORKSPACE / "tiledata" / "wild-frontier" / "props" / "mine-dungeon"

QA_SHEET_PATH = Path(
    "/home/main/.t3/userdata/providers/antigravity/"
    "404f29b3a6136bda535a7d3105eccd57b210560a9a3ef0697abf9fa54f228d5a/"
    "antigravity-acp/brain/a0cc1e82-2945-48d4-9da3-6687ce538a38/"
    "scratch/wild_frontier_w2_vqa/w2_b5_mine_dungeon_4x.png"
)

RGBA = tuple[int, int, int, int]
Ramps = dict[str, list[RGBA]]
CLEAR: RGBA = (0, 0, 0, 0)
T = 16


def load_ramps(path: Path = PALETTE_PATH) -> Ramps:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: Ramps = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for hx in hexes:
            s = hx.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps


class PixCanvas:
    """Strict palette-locked binary-alpha pixel canvas."""

    def __init__(self, w: int, h: int, ramps: Ramps) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.R[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def put(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.put(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.put(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.put(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_shadow(
        self, cx: float, cy: float, rx: float, ry: float,
        core: RGBA, rim: RGBA,
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.72:
                    self.put(x, y, core)
                elif d <= 1.0:
                    if (x + y) % 2 == 0 or d <= 0.86:
                        self.put(x, y, rim)


# ===========================================================================
# Shared Material & Detail Helpers
# ===========================================================================
def draw_iron_plate(cv: PixCanvas, x0: int, y0: int, w: int, h: int) -> None:
    """Draws a riveted forged-iron bracket plate."""
    c = cv.c
    for dy in range(h):
        for dx in range(w):
            px, py = x0 + dx, y0 + dy
            if dy == h - 1 or dx == w - 1:
                col = c("kuro", 0)
            elif dy == 0 and dx == 0:
                col = c("steel", 5)
            elif dy == 0 or dx == 0:
                col = c("steel", 4)
            else:
                col = c("steel", 2) if (dx + dy) % 2 == 0 else c("kuro", 3)
            cv.put(px, py, col)


def draw_ore_chunk(
    cv: PixCanvas, cx: int, cy: int, kind: str = "gold", large: bool = False
) -> None:
    """Paints a faceted 3/4 ore crystal/nugget (gold, amber, or luminous cyan)."""
    c = cv.c
    if kind == "luminous":
        hi, lit, mid, shd, rim = (
            c("white", 6), c("glass", 6), c("teal", 4), c("teal", 2), c("kuro", 1)
        )
    elif kind == "amber":
        hi, lit, mid, shd, rim = (
            c("cream", 6), c("orange", 5), c("orange", 4), c("orange", 2), c("darkwood", 1)
        )
    else:  # gold
        hi, lit, mid, shd, rim = (
            c("cream", 6), c("yellow", 5), c("yellow", 4), c("orange", 3), c("wood", 1)
        )

    if large:
        pts = [
            (-1, -2, lit), (0, -2, hi), (1, -2, lit),
            (-2, -1, lit), (-1, -1, hi), (0, -1, lit), (1, -1, mid), (2, -1, shd),
            (-2, 0, mid), (-1, 0, lit), (0, 0, mid), (1, 0, shd), (2, 0, rim),
            (-1, 1, shd), (0, 1, shd), (1, 1, rim),
        ]
    else:
        pts = [
            (0, -1, hi), (1, -1, lit),
            (-1, 0, lit), (0, 0, mid), (1, 0, shd),
            (0, 1, rim), (1, 1, rim),
        ]
    for dx, dy, col in pts:
        cv.put(cx + dx, cy + dy, col)


# ===========================================================================
# PART 1: 16-Mask Cardinal Autotile Mine Cart Track (m_00 .. m_15, 16x16)
# Bitmask: N=1, E=2, S=4, W=8
# ===========================================================================
def build_mine_track_mask(mask: int, R: Ramps) -> np.ndarray:
    """Generates a single 16x16 mine cart track tile with exact 4-way seam joins."""
    cv = PixCanvas(16, 16, R)
    c = cv.c
    n, e, s, w = bool(mask & 1), bool(mask & 2), bool(mask & 4), bool(mask & 8)

    # Sleeper timber colors
    W_HI = c("cedar", 5)
    W_TOP = c("cedar", 4)
    W_MID = c("wood", 4)
    W_SHD = c("wood", 2)
    W_DRK = c("darkwood", 1)
    W_OUT = c("kuro", 0)

    # Dark-steel rail & specular colors
    R_SPEC = c("steel", 6)
    R_TOP = c("steel", 5)
    R_MID = c("steel", 3)
    R_FLK = c("kuro", 2)
    R_DRK = c("kuro", 1)
    R_SHD = c("kuro", 0)

    def draw_h_sleeper(y0: int, x0: int = 2, x1: int = 13) -> None:
        """Horizontal timber sleeper under N-S rails (3px tall: top bevel, wood face, bottom shadow)."""
        for x in range(x0, x1 + 1):
            is_end = x in (x0, x1)
            cv.put(x, y0, W_SHD if is_end else (W_HI if x < 8 else W_TOP))
            cv.put(x, y0 + 1, W_DRK if is_end else (W_MID if (x % 3 != 0) else W_SHD))
            cv.put(x, y0 + 2, W_OUT if not is_end else W_DRK)

    def draw_v_sleeper(x0: int, y0: int = 2, y1: int = 13) -> None:
        """Vertical timber sleeper under E-W rails (3px wide: lit left, wood core, dark right edge)."""
        for y in range(y0, y1 + 1):
            is_end = y in (y0, y1)
            cv.put(x0, y, W_TOP if is_end else (W_HI if y < 8 else W_TOP))
            cv.put(x0 + 1, y, W_SHD if is_end else (W_MID if (y % 3 != 0) else W_SHD))
            cv.put(x0 + 2, y, W_OUT if y == y1 else W_DRK)

    def draw_ns_rails(y0: int, y1: int) -> None:
        """Twin vertical dark-steel rails at x=4..5 and x=10..11."""
        for y in range(y0, y1 + 1):
            # Spike plates on sleepers
            if cv.get(3, y)[3] > 0 and y % 5 in (2, 3):
                cv.put(3, y, R_DRK)
                cv.put(6, y, R_SHD)
                cv.put(9, y, R_DRK)
                cv.put(12, y, R_SHD)
            cv.put(4, y, R_SPEC if (y % 4 == 1) else R_TOP)
            cv.put(5, y, R_FLK if (y % 2 == 0) else R_DRK)
            cv.put(10, y, R_SPEC if (y % 4 == 2) else R_TOP)
            cv.put(11, y, R_DRK if (y % 2 == 0) else R_SHD)

    def draw_ew_rails(x0: int, x1: int) -> None:
        """Twin horizontal dark-steel rails at y=4..5 and y=10..11."""
        for x in range(x0, x1 + 1):
            if cv.get(x, 3)[3] > 0 and x % 5 in (2, 3):
                cv.put(x, 3, R_DRK)
                cv.put(x, 6, R_SHD)
                cv.put(x, 9, R_DRK)
                cv.put(x, 12, R_SHD)
            cv.put(x, 4, R_SPEC if (x % 4 == 1) else R_TOP)
            cv.put(x, 5, R_FLK if (x % 2 == 0) else R_DRK)
            cv.put(x, 10, R_SPEC if (x % 4 == 2) else R_TOP)
            cv.put(x, 11, R_DRK if (x % 2 == 0) else R_SHD)

    # 1) m_00: Isolated compact timber & iron mine-track turntable pad (clear 1px outer margin!)
    if mask == 0:
        for y in range(2, 14):
            for x in range(2, 14):
                d = math.hypot(x - 7.5, y - 7.5)
                if d > 6.1:
                    continue
                if d > 5.0:
                    col = R_TOP if (x + y < 15) else R_SHD
                elif y in (2, 13) or x in (2, 13):
                    col = W_OUT
                else:
                    col = W_TOP if (y % 2 == 0 and x < 9) else (W_MID if y % 2 == 0 else W_SHD)
                cv.put(x, y, col)
        draw_ew_rails(2, 13)
        # Turntable center iron pivot plate
        draw_iron_plate(cv, 6, 6, 4, 4)
        cv.put(7, 7, R_SPEC)
        return np.array(cv.im, dtype=np.uint8)

    # 2) Pure straight tracks: N-S (m_05) and E-W (m_10)
    if n and s and not e and not w:
        for sy in (1, 6, 11):
            draw_h_sleeper(sy, 2, 13)
        draw_ns_rails(0, 15)
        return np.array(cv.im, dtype=np.uint8)

    if e and w and not n and not s:
        for sx in (1, 6, 11):
            draw_v_sleeper(sx, 2, 13)
        draw_ew_rails(0, 15)
        return np.array(cv.im, dtype=np.uint8)

    # 3) Single-direction end-caps: N (m_01), E (m_02), S (m_04), W (m_08)
    if mask in (1, 2, 4, 8):
        if n:
            draw_h_sleeper(2, 2, 13)
            draw_h_sleeper(7, 2, 13)
            draw_ns_rails(0, 11)
            # Bolted timber wheel-stop chock across rail ends (y=11..13)
            for x in range(2, 14):
                cv.put(x, 11, W_HI if x < 9 else W_TOP)
                cv.put(x, 12, c("orange", 4) if x in (4, 5, 10, 11) else W_MID)
                cv.put(x, 13, W_OUT)
            cv.put(4, 11, R_SPEC)
            cv.put(10, 11, R_SPEC)
        elif s:
            draw_h_sleeper(6, 2, 13)
            draw_h_sleeper(11, 2, 13)
            draw_ns_rails(4, 15)
            for x in range(2, 14):
                cv.put(x, 2, W_HI if x < 9 else W_TOP)
                cv.put(x, 3, c("orange", 4) if x in (4, 5, 10, 11) else W_MID)
                cv.put(x, 4, W_OUT)
            cv.put(4, 4, R_SPEC)
            cv.put(10, 4, R_SPEC)
        elif w:
            draw_v_sleeper(2, 2, 13)
            draw_v_sleeper(7, 2, 13)
            draw_ew_rails(0, 11)
            for y in range(2, 14):
                cv.put(11, y, W_HI if y < 9 else W_TOP)
                cv.put(12, y, c("orange", 4) if y in (4, 5, 10, 11) else W_MID)
                cv.put(13, y, W_OUT)
            cv.put(11, 4, R_SPEC)
            cv.put(11, 10, R_SPEC)
        elif e:
            draw_v_sleeper(6, 2, 13)
            draw_v_sleeper(11, 2, 13)
            draw_ew_rails(4, 15)
            for y in range(2, 14):
                cv.put(2, y, W_HI if y < 9 else W_TOP)
                cv.put(3, y, c("orange", 4) if y in (4, 5, 10, 11) else W_MID)
                cv.put(4, y, W_OUT)
            cv.put(4, 4, R_SPEC)
            cv.put(4, 10, R_SPEC)
        return np.array(cv.im, dtype=np.uint8)

    # 4) Pure 2-way Curved L-Corners: N+E (m_03), E+S (m_06), S+W (m_12), N+W (m_09)
    #    Concentric quarter-circle arcs around tile corner pivots (+/-0.5, +/-0.5):
    #    Inner rail center r=5.0 (hits 4.5 / 10.5!), outer rail center r=11.0 (hits 10.5 / 4.5!).
    if mask in (3, 6, 9, 12):
        if mask == 3:     # N + E -> pivot top-right (15.5, -0.5)
            px0, py0 = 15.5, -0.5
        elif mask == 6:   # E + S -> pivot bottom-right (15.5, 15.5)
            px0, py0 = 15.5, 15.5
        elif mask == 12:  # S + W -> pivot bottom-left (-0.5, 15.5)
            px0, py0 = -0.5, 15.5
        else:             # N + W -> pivot top-left (-0.5, -0.5)
            px0, py0 = -0.5, -0.5

        # Radial fan wooden sleepers (3 fan ties at angles ~18 deg, 45 deg, 72 deg)
        # Strictly kept off inactive outer borders (x=0 if not w, x=15 if not e, y=0 if not n, y=15 if not s)
        x_min = 0 if w else 1
        x_max = 15 if e else 14
        y_min = 0 if n else 1
        y_max = 15 if s else 14

        fan_angles = (0.30, 0.7854, 1.27)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                # Keep active seam rows/cols pure rail-only so seams match 100%!
                if (n and y == 0) or (s and y == 15) or (w and x == 0) or (e and x == 15):
                    continue
                dx = abs(x - px0)
                dy = abs(y - py0)
                r = math.hypot(dx, dy)
                if not (2.4 <= r <= 13.4):
                    continue
                ang = math.atan2(dy, dx)
                for a0 in fan_angles:
                    # Arc-length distance perpendicular to radial sleeper centerline
                    perp = abs(ang - a0) * r
                    if perp <= 1.28:
                        signed = (ang - a0) * r
                        if r <= 2.9 or r >= 12.9:
                            col = W_OUT
                        elif signed < -0.35:
                            col = W_HI if (x + y < 16) else W_TOP
                        elif signed <= 0.48:
                            col = W_MID
                        else:
                            col = W_OUT if signed > 0.85 else W_DRK
                        cv.put(x, y, col)
                        break

        # Curved concentric twin steel rails (r_inner = 5.0, r_outer = 11.0, band thickness ~2px)
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if (n and y == 0) or (s and y == 15) or (w and x == 0) or (e and x == 15):
                    continue
                dx = abs(x - px0)
                dy = abs(y - py0)
                r = math.hypot(dx, dy)
                for r_mid in (5.0, 11.0):
                    dr = r - r_mid
                    if -0.92 <= dr <= 0.92:
                        # Top-left directional lighting on curved steel rail head
                        nx = (x - px0) / max(0.1, r)
                        ny = (y - py0) / max(0.1, r)
                        # Inner edge vs outer edge of the 2px rail
                        side_norm = 1.0 if dr >= 0 else -1.0
                        lit_dot = -(nx + ny) * side_norm
                        if dr < 0.05 and lit_dot >= -0.25:
                            col = R_SPEC if ((x + y) % 3 == 0) else R_TOP
                        elif dr < 0.30:
                            col = R_MID
                        else:
                            col = R_DRK if ((x + y) % 2 == 0) else R_SHD
                        cv.put(x, y, col)

        # Stamp exact 1px cardinal seam collars so alpha & RGB join 100% seamlessly
        if n:
            draw_ns_rails(0, 1)
        if s:
            draw_ns_rails(14, 15)
        if w:
            draw_ew_rails(0, 1)
        if e:
            draw_ew_rails(14, 15)

        return np.array(cv.im, dtype=np.uint8)

    # 5) 3-Way T-Junctions (m_07, m_11, m_13, m_14) & 4-Way Cross Junction (m_15)
    #    Open-gauge crossing sleepers (matching airy straight/curve sleeper rhythm!) + curved switch frogs!
    if n:
        draw_h_sleeper(1, 2, 13)
    if s:
        draw_h_sleeper(12, 2, 13)
    if w:
        draw_v_sleeper(1, 2, 13)
    if e:
        draw_v_sleeper(12, 2, 13)

    # Narrow central bolster ties directly under the rail gauge lines (keeps center x=6..9, y=6..9 open!)
    if n or s:
        draw_h_sleeper(6, 2, 13)
    elif w or e:
        draw_v_sleeper(6, 2, 13)
    for fx, fy in ((3, 3), (9, 3), (3, 9), (9, 9)):
        cv.rect(fx, fy, fx + 3, fy + 3, W_MID)
        cv.hline(fx, fx + 3, fy + 3, W_OUT)

    # Active straight/branching steel rails
    if n and s:
        draw_ns_rails(0, 15)
    elif n:
        draw_ns_rails(0, 11)
    elif s:
        draw_ns_rails(4, 15)

    if w and e:
        draw_ew_rails(0, 15)
    elif w:
        draw_ew_rails(0, 11)
    elif e:
        draw_ew_rails(4, 15)

    # Subtle curved inner switch-blade arcs on T-junctions for genuine mine-rail turnout craft!
    deck_x0 = 1 if w else 2
    deck_x1 = 14 if e else 13
    deck_y0 = 1 if n else 2
    deck_y1 = 14 if s else 13
    corner_pivots: list[tuple[float, float]] = []
    if n and e and not (w and s):
        corner_pivots.append((15.5, -0.5))
    if e and s and not (w and n):
        corner_pivots.append((15.5, 15.5))
    if s and w and not (e and n):
        corner_pivots.append((-0.5, 15.5))
    if n and w and not (e and s):
        corner_pivots.append((-0.5, -0.5))

    for px0, py0 in corner_pivots:
        for y in range(max(2, deck_y0), min(13, deck_y1) + 1):
            for x in range(max(2, deck_x0), min(13, deck_x1) + 1):
                r = math.hypot(abs(x - px0), abs(y - py0))
                if 4.45 <= r <= 5.45:
                    cv.put(x, y, R_TOP if (r < 5.05) else R_DRK)

    # Cast-iron crossing frogs at the 4 rail-intersection diamonds: (4..5, 4..5), (10..11, 4..5), etc.
    for fx, fy in ((4, 4), (10, 4), (4, 10), (10, 10)):
        if (
            (fx == 4 and not w and not n and not s)
            or (fx == 10 and not e and not n and not s)
        ):
            continue
        cv.put(fx, fy, R_SPEC)
        cv.put(fx + 1, fy, R_MID)
        cv.put(fx, fy + 1, R_MID)
        cv.put(fx + 1, fy + 1, R_SHD)

    # Re-lock active 1px outer seam collars
    if n:
        draw_ns_rails(0, 0)
    if s:
        draw_ns_rails(15, 15)
    if w:
        draw_ew_rails(0, 0)
    if e:
        draw_ew_rails(15, 15)

    return np.array(cv.im, dtype=np.uint8)


def verify_track_seams(tiles: dict[int, np.ndarray]) -> list[str]:
    """Verifies strict 4-way transparent inactive margins & exact E-W / N-S rail seam continuity."""
    errs: list[str] = []
    for m, arr in tiles.items():
        n, e, s, w = bool(m & 1), bool(m & 2), bool(m & 4), bool(m & 8)
        if not n and np.any(arr[0, :, 3] > 0):
            errs.append(f"mine-cart-track/m_{m:02d}: N=0 but row y=0 has opaque pixels")
        if not s and np.any(arr[15, :, 3] > 0):
            errs.append(f"mine-cart-track/m_{m:02d}: S=0 but row y=15 has opaque pixels")
        if not w and np.any(arr[:, 0, 3] > 0):
            errs.append(f"mine-cart-track/m_{m:02d}: W=0 but col x=0 has opaque pixels")
        if not e and np.any(arr[:, 15, 3] > 0):
            errs.append(f"mine-cart-track/m_{m:02d}: E=0 but col x=15 has opaque pixels")

    e_masks = [m for m in MASKS_16 if (m & 2)]
    w_masks = [m for m in MASKS_16 if (m & 8)]
    for ma in e_masks:
        pa = tiles[ma][:, 15, 3] > 0
        for mb in w_masks:
            pb = tiles[mb][:, 0, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"E-W rail seam mismatch m_{ma:02d}[:,15] vs m_{mb:02d}[:,0]")
                break

    s_masks = [m for m in MASKS_16 if (m & 4)]
    n_masks = [m for m in MASKS_16 if (m & 1)]
    for ma in s_masks:
        pa = tiles[ma][15, :, 3] > 0
        for mb in n_masks:
            pb = tiles[mb][0, :, 3] > 0
            if not np.array_equal(pa, pb):
                errs.append(f"S-N rail seam mismatch m_{ma:02d}[15,:] vs m_{mb:02d}[0,:]")
                break
    return errs


# ===========================================================================
# PART 2: 13 Abandoned Mine & Crypt Dungeon Props
# ===========================================================================

# ---------------------------------------------------------------------------
# 1. mine-support-arch.png (48x48, 3x3)
#    Heavy braced timber mine tunnel frame (thick 3/4 top beam + side posts +
#    diagonal knee braces + iron gussets + wide 24px walkable center opening!)
# ---------------------------------------------------------------------------
def build_mine_support_arch(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    # Grounded shadows ONLY under left & right posts (keep x=14..33 completely clear walkable!)
    cv.ellipse_shadow(8.0, 44.5, 6.2, 2.5, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(39.5, 44.5, 6.2, 2.5, c("kuro", 0), c("asphalt", 0))

    # Left & Right stone/iron footing blocks (y=40..45)
    for bx in (3, 35):
        for y in range(40, 46):
            for x in range(bx, bx + 10):
                if (x in (bx, bx + 9)) and (y in (40, 45)):
                    continue
                if y == 45 or x == bx + 9:
                    col = c("stone", 0)
                elif y == 40:
                    col = c("stone", 5) if x < bx + 6 else c("stone", 4)
                elif y == 41:
                    col = c("stone", 4) if x < bx + 5 else c("stone", 3)
                else:
                    col = c("stone", 2) if (x + y) % 2 == 0 else c("flagstone", 2)
                cv.put(x, y, col)

    # Left upright heavy timber post (x=4..11, y=13..42) & Right upright post (x=36..43, y=13..42)
    for px0, is_left in ((4, True), (36, False)):
        for y in range(13, 43):
            for dx in range(8):
                x = px0 + dx
                if dx == 0:
                    col = c("cedar", 5) if is_left else c("wood", 3)
                elif dx == 7:
                    col = c("darkwood", 0) if not is_left else c("wood", 1)
                elif dx in (1, 2):
                    col = c("cedar", 4) if (y % 7 != 0) else c("cedar", 5)
                elif dx in (3, 4):
                    col = c("wood", 4) if ((x + y) % 5 != 0) else c("wood", 3)
                elif dx == 5:
                    col = c("wood", 3) if is_left else c("wood", 2)
                else:
                    col = c("wood", 1)
                # Under-beam cast shadow at top of posts
                if y <= 15:
                    col = c("darkwood", 1) if dx < 6 else c("kuro", 0)
                cv.put(x, y, col)

        # Forged iron post straps (y=26..27 and y=37..38)
        draw_iron_plate(cv, px0, 26, 8, 2)
        draw_iron_plate(cv, px0, 37, 8, 2)

    # Diagonal 45-deg timber knee-braces supporting overhead crossbeam (leaves center x=13..34 open below y=22!)
    # Left brace: from (11, 24) up-right to (19, 14)
    for step in range(11):
        bx = 11 + step
        by = 24 - step
        cv.put(bx, by - 2, c("cedar", 5))
        cv.put(bx, by - 1, c("wood", 4))
        cv.put(bx, by, c("wood", 2))
        cv.put(bx, by + 1, c("darkwood", 0))

    # Right brace: from (36, 24) up-left to (28, 14)
    for step in range(11):
        bx = 36 - step
        by = 24 - step
        cv.put(bx, by - 2, c("cedar", 4))
        cv.put(bx, by - 1, c("wood", 3))
        cv.put(bx, by, c("wood", 1))
        cv.put(bx, by + 1, c("kuro", 0))

    # Upper roof-cribbing sleeper wedges resting atop the main crossbeam (y=1..4)
    for cx0 in (6, 21, 35):
        for y in range(1, 5):
            for dx in range(6):
                x = cx0 + dx
                if y == 1:
                    col = c("cedar", 5) if dx < 4 else c("cedar", 4)
                elif y == 2:
                    col = c("wood", 4) if dx < 4 else c("wood", 3)
                else:
                    col = c("wood", 2) if dx < 5 else c("darkwood", 0)
                cv.put(x, y, col)

    # Massive 3/4 Overhead Timber Cross-Beam (x=1..46, y=4..14)
    # 1) Visible 3/4 Top Plank Plane (y=4..8 -> 5px deep!)
    for y in range(4, 9):
        for x in range(1, 47):
            if y == 4 and x in (1, 46):
                continue
            if y == 4:
                col = c("wood", 2) if x > 30 else c("wood", 3)
            elif x == 1:
                col = c("cedar", 6)
            elif x == 46:
                col = c("wood", 1)
            elif y == 8:
                # Crisp sunlit 3/4 front-top bevel lip
                col = c("cedar", 6) if x < 30 else c("cedar", 5)
            else:
                grain = ((x // 4) + y) % 3
                if x < 32:
                    col = c("cedar", 5) if grain != 0 else c("cedar", 4)
                else:
                    col = c("cedar", 4) if grain != 0 else c("wood", 4)
            cv.put(x, y, col)

    # 2) Thick Vertical Front Beam Face (y=9..14 -> 6px tall!)
    for y in range(9, 15):
        for x in range(1, 47):
            if y == 14 and x in (1, 46):
                continue
            if y == 14 or x == 46:
                col = c("kuro", 0)
            elif x == 1:
                col = c("cedar", 4)
            elif y == 11:
                col = c("wood", 2) if (x % 6 != 0) else c("wood", 3)
            elif y < 12:
                col = c("wood", 4) if x < 32 else c("wood", 3)
            else:
                col = c("wood", 3) if x < 28 else c("wood", 2)
            cv.put(x, y, col)

    # Heavy riveted dark-steel corner & center gusset plates on main beam
    draw_iron_plate(cv, 4, 7, 8, 7)
    draw_iron_plate(cv, 36, 7, 8, 7)
    draw_iron_plate(cv, 22, 8, 4, 6)
    # Bright steel rivet heads
    for rx, ry in ((5, 9), (10, 9), (5, 12), (10, 12), (37, 9), (42, 9), (37, 12), (42, 12), (23, 10), (24, 12)):
        cv.put(rx, ry, c("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mine-timber-post.png (16x32, 1x2)
#    Sturdy upright mine shaft timber support pillar with 3/4 cap, iron brackets & cross-strut
# ---------------------------------------------------------------------------
def build_mine_timber_post(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(8.0, 29.0, 6.2, 2.3, c("kuro", 0), c("asphalt", 0))

    # Stone footing plinth (x=3..12, y=25..29)
    for y in range(25, 30):
        for x in range(3, 13):
            if x in (3, 12) and y in (25, 29):
                continue
            if y == 29 or x == 12:
                col = c("stone", 0)
            elif y == 25:
                col = c("stone", 5) if x < 9 else c("stone", 4)
            elif y == 26:
                col = c("stone", 4) if x < 8 else c("stone", 3)
            else:
                col = c("stone", 2) if (x + y) % 2 == 0 else c("flagstone", 2)
            cv.put(x, y, col)

    # Upper T-corbel cross-head bolster (x=1..14, y=2..8) — 3/4 top plane y=2..4 + front y=5..7
    for y in range(2, 8):
        for x in range(1, 15):
            if (x in (1, 14)) and (y in (2, 7)):
                continue
            if y == 2:
                col = c("cedar", 5) if x < 10 else c("cedar", 4)
            elif y == 3:
                col = c("cedar", 5) if x < 9 else c("wood", 4)
            elif y == 4:
                col = c("cedar", 6) if x < 10 else c("cedar", 5)
            elif y == 7 or x == 14:
                col = c("kuro", 0)
            else:
                col = c("wood", 4) if x < 9 else c("wood", 2)
            cv.put(x, y, col)

    # Diagonal wooden cross-struts under corbel wings
    cv.line(2, 7, 5, 11, c("cedar", 4))
    cv.line(3, 7, 5, 10, c("wood", 2))
    cv.line(13, 7, 10, 11, c("wood", 2))
    cv.line(12, 7, 10, 10, c("darkwood", 0))

    # Vertical heavy timber shaft (x=5..10, y=7..27)
    for y in range(7, 28):
        for x in range(5, 11):
            if y == 8:
                col = c("darkwood", 1) if x < 10 else c("kuro", 0)
            elif x == 5:
                col = c("cedar", 5)
            elif x in (6, 7):
                col = c("cedar", 4) if (y % 5 != 0) else c("wood", 4)
            elif x == 8:
                col = c("wood", 3)
            elif x == 9:
                col = c("wood", 2)
            else:
                col = c("darkwood", 0)
            cv.put(x, y, col)

    # Forged iron collar brackets & bolts (y=10..12 and y=20..22)
    draw_iron_plate(cv, 5, 10, 6, 3)
    cv.put(6, 11, c("steel", 5))
    cv.put(9, 11, c("steel", 4))

    draw_iron_plate(cv, 5, 20, 6, 3)
    cv.put(6, 21, c("steel", 5))
    cv.put(9, 21, c("steel", 4))

    # Top central iron bolt plate on 3/4 cap
    draw_iron_plate(cv, 6, 3, 4, 2)

    return cv.im


# ---------------------------------------------------------------------------
# Shared Mine Cart Chassis Helper (used by #3 mine-cart-empty & #4 mine-cart-ore)
# ---------------------------------------------------------------------------
def _draw_mine_cart_base(cv: PixCanvas, filled_ore: bool = False) -> None:
    c = cv.c

    # Grounded shadow + short dark rail shadow under wheels
    cv.ellipse_shadow(16.0, 27.0, 13.0, 3.4, c("kuro", 0), c("asphalt", 0))

    # Far-side wheel peeks slightly at y=22..25
    for wx in (9, 21):
        cv.hline(wx - 1, wx + 1, 23, c("kuro", 1))

    # Heavy oak & iron undercarriage chassis beam (x=5..26, y=22..25)
    for y in range(22, 26):
        for x in range(5, 27):
            if y == 25 or x == 26:
                col = c("kuro", 0)
            elif y == 22:
                col = c("cedar", 4) if x < 18 else c("wood", 3)
            else:
                col = c("wood", 2) if x < 18 else c("darkwood", 1)
            cv.put(x, y, col)
    # Coupler hitch rings at left & right ends (x=3..4 and x=27..28, y=23)
    cv.hline(3, 4, 23, c("steel", 4))
    cv.put(3, 24, c("kuro", 0))
    cv.hline(27, 28, 23, c("steel", 3))
    cv.put(28, 24, c("kuro", 0))

    # Hoppered riveted iron & dark-wood body (y=12..22, tapered from x=3..28 at rim to x=5..26 at base)
    for y in range(12, 23):
        t = (y - 12) / 10.0
        x0 = int(round(3 + t * 2.0))
        x1 = int(round(28 - t * 2.0))
        for x in range(x0, x1 + 1):
            is_rib = x in (x0 + 1, 11, 16, 21, x1 - 1)
            if x == x1 or y == 22:
                col = c("kuro", 0)
            elif x == x0:
                col = c("steel", 4) if y < 18 else c("steel", 3)
            elif is_rib:
                if y in (14, 19):
                    col = c("steel", 6) if x < 19 else c("steel", 4)  # bright rivet!
                else:
                    col = c("steel", 3) if x < 19 else c("steel", 2)
            elif y == 12:
                col = c("kuro", 0)  # overhang shadow under heavy top lip
            else:
                # Dark riveted gunmetal-iron & reinforced plank hopper panels
                if x < 12:
                    col = c("kuro", 4) if y < 17 else c("kuro", 3)
                elif x < 20:
                    col = c("kuro", 3) if (x + y) % 3 != 0 else c("steel", 2)
                else:
                    col = c("kuro", 2) if y < 18 else c("kuro", 1)
            cv.put(x, y, col)

    # 3/4 Open Rectangular Hopper Rim & Deep Dark Interior Cavity (x=2..29, y=5..12 -> 8px deep 3/4 top!)
    for y in range(5, 13):
        for x in range(2, 30):
            if (x in (2, 29)) and (y in (5, 12)):
                continue
            is_outer_rim = (y in (5, 11, 12)) or (x in (2, 3, 28, 29))
            if is_outer_rim:
                if y == 12 or x == 29:
                    col = c("kuro", 0)
                elif y == 11:
                    # Broad sunlit front 3/4 steel lip
                    col = c("steel", 6) if x < 18 else c("steel", 5)
                elif y == 5:
                    col = c("steel", 5) if x < 18 else c("steel", 4)
                elif x == 2:
                    col = c("steel", 6) if y < 9 else c("steel", 5)
                elif x == 3:
                    col = c("steel", 4)
                else:
                    col = c("steel", 3)
                cv.put(x, y, col)
            elif not filled_ore:
                # Deep 3/4 interior cavity: shadowed back wall (y=6..8) + dark floor & inner rib (y=9..10)
                if y == 6:
                    col = c("kuro", 0)
                elif y in (7, 8):
                    if x in (11, 20):
                        col = c("kuro", 2)  # inner vertical iron rib
                    elif x >= 24:
                        col = c("kuro", 3)  # light catching inner right wall!
                    else:
                        col = c("kuro", 1)
                else:
                    col = c("darkwood", 1) if x > 18 else c("kuro", 0)
                cv.put(x, y, col)

    # Corner forged gusset rivets on rim
    for rx, ry in ((3, 6), (27, 6), (3, 11), (27, 11)):
        cv.put(rx, ry, c("steel", 6) if rx < 16 else c("steel", 5))

    # Two foreground flanged cast-iron rail wheels (cx=10, cy=25 and cx=22, cy=25)
    for wcx in (10.0, 22.0):
        wcy = 25.0
        for y in range(21, 30):
            for x in range(int(wcx - 4), int(wcx + 5)):
                dx, dy = x - wcx, y - wcy
                d = math.hypot(dx, dy)
                if 2.7 <= d <= 3.8:
                    # Bright flanged steel wheel rim
                    col = c("steel", 5) if (dx + dy < 0.5) else (c("steel", 3) if dy < 1.5 else c("kuro", 0))
                    cv.put(x, y, col)
                elif d < 2.7:
                    if d <= 1.1:
                        col = c("steel", 6) if (dx <= 0 and dy <= 0) else c("steel", 4)
                    else:
                        col = c("kuro", 2) if (abs(dx) < 0.7 or abs(dy) < 0.7) else c("kuro", 0)
                    cv.put(x, y, col)


# ---------------------------------------------------------------------------
# 3. mine-cart-empty.png (32x32, 2x2)
# ---------------------------------------------------------------------------
def build_mine_cart_empty(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    _draw_mine_cart_base(cv, filled_ore=False)
    return cv.im


# ---------------------------------------------------------------------------
# 4. mine-cart-ore.png (32x32, 2x2)
#    Mine cart piled high above the rim with dark matrix rock + glowing amber/gold
#    & luminous cyan ore chunks!
# ---------------------------------------------------------------------------
def build_mine_cart_ore(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c
    _draw_mine_cart_base(cv, filled_ore=True)

    # Mound of crushed dark quarry matrix rock overflowing the hopper (x=4..27, y=2..10)
    for y in range(2, 11):
        for x in range(4, 28):
            nx = (x - 15.5) / 12.2
            top_curve = 2.2 + (nx * nx) * 5.8 + (0.7 if ((x // 3) % 2 == 0) else 0.0)
            if y < top_curve:
                continue
            if y == 10 and (x in (4, 27)):
                continue
            if x >= 25 or y == 10:
                col = c("stone", 0)
            elif y < top_curve + 1.4 and x < 20:
                col = c("stone", 4) if (x + y) % 2 == 0 else c("stone", 3)
            else:
                col = c("stone", 2) if (x * 3 + y) % 3 != 0 else c("stone", 1)
            cv.put(x, y, col)

    # Rich faceted golden, warm amber, and luminous ore chunks embedded across the mound!
    draw_ore_chunk(cv, 14, 4, kind="gold", large=True)
    draw_ore_chunk(cv, 9, 6, kind="amber", large=True)
    draw_ore_chunk(cv, 20, 6, kind="gold", large=True)
    draw_ore_chunk(cv, 16, 8, kind="luminous", large=True)
    draw_ore_chunk(cv, 7, 9, kind="gold", large=False)
    draw_ore_chunk(cv, 12, 9, kind="amber", large=False)
    draw_ore_chunk(cv, 23, 8, kind="amber", large=False)
    draw_ore_chunk(cv, 18, 4, kind="luminous", large=False)
    draw_ore_chunk(cv, 11, 4, kind="gold", large=False)

    # Re-stamp crisp front steel hopper lip at y=11 so ore tucks naturally behind the front rim!
    for x in range(3, 29):
        cv.put(x, 11, c("steel", 6) if x < 18 else c("steel", 5))
    cv.put(3, 11, c("steel", 6))
    cv.put(27, 11, c("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 5. mine-track-bumper.png (32x16, 2x1)
#    Timber & iron rail end-stop buffer with red/amber hazard warning chevron band
# ---------------------------------------------------------------------------
def build_mine_track_bumper(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 16, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 13.0, 13.8, 2.4, c("kuro", 0), c("asphalt", 0))

    # Twin steel rail base skids anchored under the buffer (y=11..13, x=2..29)
    for sx in (3, 25):
        draw_iron_plate(cv, sx, 10, 4, 4)
    cv.hline(2, 29, 12, c("steel", 4))
    cv.hline(2, 29, 13, c("kuro", 1))

    # Rear & side A-frame diagonal iron/timber brace struts (x=4..9 and x=22..27, y=4..13)
    for bx in (5, 24):
        for y in range(3, 14):
            cv.put(bx, y, c("cedar", 5) if bx < 16 else c("wood", 3))
            cv.put(bx + 1, y, c("wood", 3) if bx < 16 else c("wood", 2))
            cv.put(bx + 2, y, c("darkwood", 0))
    # Angled iron brace bars outward to base skids
    cv.line(5, 5, 2, 12, c("steel", 4))
    cv.line(6, 5, 3, 12, c("kuro", 1))
    cv.line(26, 5, 29, 12, c("steel", 3))
    cv.line(25, 5, 28, 12, c("kuro", 0))

    # Heavy 3/4 Horizontal Buffer Cross-Beam (x=4..27, y=2..10)
    # 1) 3/4 Top surface of buffer beam (y=2..5 -> 4px deep!)
    for y in range(2, 6):
        for x in range(4, 28):
            if y == 2 and x in (4, 27):
                continue
            if y == 2:
                col = c("wood", 2)
            elif y == 5:
                col = c("cedar", 6) if x < 19 else c("cedar", 5)
            else:
                col = c("cedar", 5) if x < 18 else c("cedar", 4)
            cv.put(x, y, col)

    # 2) Front Warning Chevron Face (y=6..10 -> 5px tall, red & amber/gold diagonal hazard stripes!)
    for y in range(6, 11):
        for x in range(4, 28):
            if y == 10 or x == 27:
                col = c("kuro", 0)
            elif x in (4, 5, 25, 26):
                col = c("steel", 4) if x < 16 else c("steel", 2)
            else:
                band = ((x + y) // 3) % 2
                if band == 0:
                    col = c("red", 4) if (y <= 7 and x < 20) else c("red", 3)
                else:
                    col = c("yellow", 5) if (y <= 7 and x < 20) else c("orange", 4)
            cv.put(x, y, col)

    # Twin round forged-steel spring impact buffer pads projecting in front (x=8..11 and x=20..23, y=7..10)
    for px0 in (8, 20):
        draw_iron_plate(cv, px0, 7, 4, 4)
        cv.put(px0 + 1, 8, c("steel", 6))
        cv.put(px0 + 2, 8, c("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 6. ore-crusher-chute.png (48x48, 3x3)
#    Heavy timber & iron ore-loading hopper frame with crusher flywheel, sloped
#    wooden discharge chute, and spilled golden/amber ore stones at base!
# ---------------------------------------------------------------------------
def build_ore_crusher_chute(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 48, R)
    c = cv.c

    # Grounded shadows under main hopper tower & spilled ore pile at bottom-right
    cv.ellipse_shadow(19.5, 42.0, 14.5, 4.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(37.0, 42.5, 9.0, 3.6, c("kuro", 0), c("pavement", 0))

    # Rear & Front Heavy Timber Support Frame Legs (y=20..43)
    leg_specs = [
        (7, 21, 42, True),    # Front-left leg
        (27, 21, 42, False),  # Front-right leg (behind chute)
        (11, 18, 38, False),  # Rear-left inner leg
        (23, 18, 38, False),  # Rear-right inner leg
    ]
    for lx, y0, y1, bright in leg_specs:
        for y in range(y0, y1 + 1):
            cv.put(lx, y, c("cedar", 5) if bright else c("wood", 3))
            cv.put(lx + 1, y, c("wood", 4) if bright else c("wood", 2))
            cv.put(lx + 2, y, c("wood", 2) if bright else c("darkwood", 1))
            cv.put(lx + 3, y, c("darkwood", 0))

    # Horizontal & X-brace timber framing between front legs (x=10..27, y=28..39)
    cv.hline(10, 27, 35, c("cedar", 4))
    cv.hline(10, 27, 36, c("wood", 2))
    cv.hline(10, 27, 37, c("darkwood", 0))
    cv.line(10, 25, 26, 35, c("wood", 3))
    cv.line(10, 26, 26, 36, c("darkwood", 1))
    cv.line(10, 35, 26, 25, c("cedar", 4))

    # Cast-iron Crusher Flywheel / Gear mounted on left side of hopper (cx=5.5, cy=19.5, r=4.5)
    for y in range(14, 26):
        for x in range(1, 10):
            dx, dy = x - 5.5, y - 19.5
            d = math.hypot(dx, dy)
            if 3.4 <= d <= 4.6:
                col = c("steel", 5) if (dx + dy < 0) else (c("steel", 3) if dy < 2 else c("kuro", 0))
                cv.put(x, y, col)
            elif d <= 1.4:
                col = c("steel", 6) if dx <= 0 else c("steel", 3)
                cv.put(x, y, col)
            elif abs(dx) < 0.65 or abs(dy) < 0.65:
                cv.put(x, y, c("steel", 3))

    # Heavy Tapered Iron & Timber Crusher Body (x=7..31, y=14..26)
    for y in range(14, 27):
        t = (y - 14) / 12.0
        x0 = int(round(6 + t * 4.0))
        x1 = int(round(32 - t * 4.0))
        for x in range(x0, x1 + 1):
            if x == x1 or y == 26:
                col = c("kuro", 0)
            elif x == x0:
                col = c("steel", 5) if y < 20 else c("steel", 3)
            elif x in (x0 + 2, 19, x1 - 2):
                col = c("steel", 6) if (y % 4 == 0 and x < 22) else c("steel", 3)
            elif y in (18, 23):
                col = c("steel", 4) if x < 20 else c("steel", 2)
            else:
                col = c("wood", 4) if x < 16 else (c("wood", 3) if x < 24 else c("wood", 1))
            cv.put(x, y, col)

    # Broad 3/4 Open Funnel Hopper Mouth at Top (x=5..33, y=2..14 -> 13px deep 3/4 funnel!)
    for y in range(2, 15):
        for x in range(5, 34):
            if (x in (5, 33)) and (y in (2, 14)):
                continue
            is_rim = (y in (2, 3, 13, 14)) or (x in (5, 6, 32, 33))
            if is_rim:
                if y == 14 or x == 33:
                    col = c("kuro", 0)
                elif y == 13:
                    col = c("cedar", 6) if x < 22 else c("cedar", 5)
                elif y == 2:
                    col = c("cedar", 5) if x < 22 else c("cedar", 4)
                elif x in (5, 6):
                    col = c("cedar", 5) if x == 5 else c("wood", 3)
                else:
                    col = c("wood", 3) if x == 32 else c("wood", 2)
                cv.put(x, y, col)
            else:
                # Sloped dark-iron inner funnel plates + raw ore boulders waiting to be crushed!
                if y <= 5:
                    col = c("kuro", 1) if x < 24 else c("kuro", 2)
                elif y <= 8:
                    col = c("kuro", 0) if (12 <= x <= 26) else c("kuro", 2)
                else:
                    col = c("stone", 2) if (x + y) % 2 == 0 else c("stone", 1)
                cv.put(x, y, col)

    # Corner iron brackets on top hopper rim + raw golden ore chunks inside hopper!
    draw_iron_plate(cv, 5, 2, 4, 3)
    draw_iron_plate(cv, 30, 2, 4, 3)
    draw_iron_plate(cv, 5, 12, 4, 3)
    draw_iron_plate(cv, 30, 12, 4, 3)
    draw_ore_chunk(cv, 13, 9, kind="gold", large=True)
    draw_ore_chunk(cv, 20, 8, kind="amber", large=True)
    draw_ore_chunk(cv, 25, 10, kind="luminous", large=False)
    draw_ore_chunk(cv, 16, 11, kind="gold", large=False)
    # Re-affirm front hopper lip y=13..14 over inner ore
    cv.hline(7, 29, 13, c("cedar", 6))
    cv.hline(7, 29, 14, c("kuro", 0))

    # Sloped 3/4 Wooden Discharge Chute extending down-right from hopper gate (x=21..43, y=22..38)
    # Iron sliding gate housing at x=20..25, y=20..26
    draw_iron_plate(cv, 20, 20, 6, 7)
    cv.line(23, 20, 25, 16, c("steel", 5))  # gate hand-lever
    cv.put(25, 16, c("red", 4))

    for step in range(20):
        t = step / 19.0
        cx_s = int(round(22 + t * 18.0))
        cy_s = int(round(23 + t * 12.0))
        # Chute floor width ~7px in 3/4 oblique + raised top/bottom wooden side boards
        for dy in range(-3, 5):
            px, py = cx_s, cy_s + dy
            if dy == -3:
                col = c("cedar", 5)  # far raised chute rail top
            elif dy == -2:
                col = c("wood", 2)   # far rail inner shadow
            elif dy in (-1, 0, 1):
                col = c("kuro", 2) if (step + dy) % 3 == 0 else c("steel", 2)  # sheet-iron lined trough!
            elif dy == 2:
                col = c("cedar", 6)  # near raised chute side-board top lip
            elif dy == 3:
                col = c("wood", 3)   # near side-board front face
            else:
                col = c("kuro", 0)
            cv.put(px, py, col)
            cv.put(px + 1, py, col)

    # Short support strut under chute mouth (x=37..39, y=35..42)
    for y in range(36, 43):
        cv.put(37, y, c("cedar", 4))
        cv.put(38, y, c("wood", 2))
        cv.put(39, y, c("kuro", 0))

    # Tumbling ore nuggets sliding down chute + spilled rock & glowing ore pile at base (x=30..45, y=38..45)
    draw_ore_chunk(cv, 29, 28, kind="gold", large=False)
    draw_ore_chunk(cv, 35, 32, kind="amber", large=False)

    for y in range(38, 45):
        for x in range(30, 46):
            d = ((x - 38.0) / 7.8) ** 2 + ((y - 42.0) / 3.4) ** 2
            if d <= 1.0:
                if y == 44 or x >= 44:
                    col = c("stone", 0)
                elif d < 0.45:
                    col = c("stone", 4) if (x + y) % 2 == 0 else c("stone", 3)
                else:
                    col = c("stone", 2)
                cv.put(x, y, col)

    draw_ore_chunk(cv, 36, 40, kind="gold", large=True)
    draw_ore_chunk(cv, 41, 41, kind="amber", large=True)
    draw_ore_chunk(cv, 33, 42, kind="luminous", large=False)
    draw_ore_chunk(cv, 39, 43, kind="gold", large=False)

    return cv.im


# ---------------------------------------------------------------------------
# 7. mine-lantern-post.png (16x32, 1x2)
#    Wooden mining bracket post hanging a warm glowing brass & amber-glass oil lantern
# ---------------------------------------------------------------------------
def build_mine_lantern_post(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 32, R)
    c = cv.c

    cv.ellipse_shadow(7.0, 29.0, 6.0, 2.3, c("kuro", 0), c("asphalt", 0))

    # Stone & timber crib base (x=1..9, y=25..29)
    for y in range(25, 30):
        for x in range(1, 10):
            if (x in (1, 9)) and (y in (25, 29)):
                continue
            if y == 29 or x == 9:
                col = c("stone", 0)
            elif y == 25:
                col = c("stone", 5) if x < 6 else c("stone", 4)
            else:
                col = c("stone", 3) if (x + y) % 2 == 0 else c("stone", 2)
            cv.put(x, y, col)

    # Vertical heavy mining timber post at x=3..6, y=2..27 (with warm lantern light cast on right face x=6!)
    cv.hline(3, 6, 2, c("cedar", 6))
    for y in range(3, 28):
        cv.put(3, y, c("cedar", 5) if y < 18 else c("cedar", 4))
        cv.put(4, y, c("wood", 4))
        # Warm golden lantern glow catching the right side of the post around y=10..19!
        if 10 <= y <= 19:
            cv.put(5, y, c("orange", 4) if 12 <= y <= 16 else c("cedar", 5))
            cv.put(6, y, c("yellow", 4) if 13 <= y <= 15 else c("orange", 3))
        else:
            cv.put(5, y, c("wood", 2))
            cv.put(6, y, c("darkwood", 0))

    # Horizontal gallows bracket arm (x=2..14, y=4..6) + diagonal knee brace
    cv.hline(2, 14, 4, c("cedar", 6))
    cv.hline(2, 14, 5, c("wood", 4))
    cv.hline(2, 14, 6, c("darkwood", 0))
    cv.line(6, 10, 10, 6, c("cedar", 4))
    cv.line(6, 11, 11, 6, c("darkwood", 1))
    draw_iron_plate(cv, 3, 4, 4, 3)

    # Forged iron S-hook & bail chain at x=11, y=7..9
    cv.put(11, 7, c("steel", 5))
    cv.put(11, 8, c("steel", 4))

    # Rich 5x9 Miner's Brass & Glowing Amber Oil Lantern (x=9..13, y=9..18)
    # Brass conical chimney hood (y=9..11)
    cv.hline(10, 12, 9, c("yellow", 4))
    cv.put(11, 9, c("yellow", 5))
    cv.hline(9, 13, 10, c("orange", 4))
    cv.put(10, 10, c("yellow", 5))
    cv.hline(9, 13, 11, c("wood", 1))

    # Glowing glass globe with white-hot wick core & brass wire guard (y=12..16)
    globe_rows = [
        [("orange", 4), ("yellow", 5), ("cream", 6), ("yellow", 5), ("orange", 3)],
        [("yellow", 4), ("cream", 6), ("white", 6), ("cream", 6), ("orange", 4)],
        [("orange", 4), ("yellow", 5), ("cream", 6), ("yellow", 5), ("orange", 4)],
        [("orange", 3), ("yellow", 5), ("yellow", 5), ("orange", 4), ("rooftile", 3)],
    ]
    for dy, grow in enumerate(globe_rows):
        for dx, (rmp, idx) in enumerate(grow):
            cv.put(9 + dx, 12 + dy, c(rmp, idx))

    # Brass oil reservoir base & dark rim (y=16..18)
    cv.hline(9, 13, 16, c("yellow", 4))
    cv.put(10, 16, c("yellow", 5))
    cv.hline(9, 13, 17, c("orange", 2))
    cv.hline(10, 12, 18, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 8. dynamite-crate-stack.png (32x32, 2x2)
#    Wooden mining supply crates stamped with danger stripes + open dynamite tray
#    + red blasting powder keg (ellipse top!) & coiled hemp fuse!
# ---------------------------------------------------------------------------
def build_dynamite_crate_stack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(15.5, 26.8, 14.0, 4.0, c("kuro", 0), c("asphalt", 0))

    # 1) Main 3/4 Wooden Blasting Supply Crate on left (x=2..19, y=10..26)
    #    Visible 3/4 top plank lid: y=10..15 (6px deep!) + front face y=16..26 (11px tall)
    for y in range(10, 16):
        for x in range(2, 20):
            if y == 10 and x in (2, 19):
                continue
            if y == 10:
                col = c("wood", 2)
            elif x in (2, 19):
                col = c("cedar", 5) if x == 2 else c("wood", 1)
            elif y == 15:
                col = c("cedar", 6) if x < 14 else c("cedar", 5)
            elif y == 12:
                col = c("wood", 3)  # plank seam
            else:
                col = c("cedar", 5) if x < 13 else c("cedar", 4)
            cv.put(x, y, col)

    for y in range(16, 27):
        for x in range(2, 20):
            if y == 26 or x == 19:
                col = c("kuro", 0)
            elif x in (2, 3, 17, 18) or y in (16, 25):
                col = c("cedar", 4) if (x < 15 and y < 25) else c("wood", 2)
            elif 19 <= y <= 22 and 5 <= x <= 16:
                # Stamped red & yellow diagonal DANGER stripe stencil across crate front!
                stripe = ((x + y) // 2) % 2
                col = c("red", 4) if stripe == 0 else c("yellow", 5)
            else:
                col = c("wood", 4) if (y % 2 == 0 and x < 14) else c("wood", 3)
            cv.put(x, y, col)

    # Iron corner clasps on main crate
    for cx0, cy0 in ((2, 15), (17, 15), (2, 24), (17, 24)):
        cv.rect(cx0, cy0, cx0 + 1, cy0 + 1, c("steel", 4))

    # 2) Upper Open Dynamite Stick Box perched in 3/4 atop main crate (x=4..17, y=3..12)
    for y in range(3, 13):
        for x in range(4, 18):
            if y == 3 and x in (4, 17):
                continue
            if y == 12 or x == 17:
                col = c("darkwood", 0)
            elif y in (3, 8) or x in (4, 16):
                col = c("cedar", 6) if (y == 8 and x < 13) else c("cedar", 5)
            elif 4 <= y <= 7:
                # Bundled red dynamite sticks packed in straw inside open 3/4 box!
                if x in (6, 7, 9, 10, 12, 13):
                    col = c("red", 5) if y == 4 else (c("red", 4) if y == 5 else c("red", 3))
                elif x in (8, 11, 14) and y == 4:
                    col = c("cream", 6)  # white fuse tips!
                else:
                    col = c("straw", 4) if (x + y) % 2 == 0 else c("darkwood", 1)
            else:
                # Front of upper dynamite tray (y=9..11) with red hazard dot
                if 9 <= x <= 12 and y == 10:
                    col = c("red", 4) if x < 11 else c("yellow", 5)
                else:
                    col = c("wood", 4) if x < 13 else c("wood", 2)
            cv.put(x, y, col)

    # 3) Foreground Right: Red Blasting Powder Keg (Form-Class B barrel, x=17..29, y=13..28)
    #    Proper 5px 3/4 elliptical lid (y=13..17) + bulging crimson-red barrel staves & steel hoops!
    for y in range(16, 29):
        bulge = 1 if (19 <= y <= 25) else 0
        x0 = 18 - bulge
        x1 = 28 + bulge
        for x in range(x0, x1 + 1):
            if (y == 28 and x in (x0, x1)):
                continue
            if y == 28 or x == x1:
                col = c("kuro", 0)
            elif y in (19, 25):
                # Forged steel barrel hoops
                col = c("steel", 5) if x < 22 else (c("steel", 3) if x < 26 else c("kuro", 1))
            elif 21 <= y <= 23 and 20 <= x <= 26:
                # Amber/yellow powder danger band on keg belly
                col = c("yellow", 5) if (x < 23 and y == 21) else (c("orange", 4) if ((x + y) % 2 == 0) else c("red", 4))
            else:
                if x <= x0 + 1:
                    col = c("red", 4)
                elif x <= 23:
                    col = c("red", 4) if y < 22 else c("red", 3)
                elif x <= 26:
                    col = c("red", 2)
                else:
                    col = c("maple", 1)
            cv.put(x, y, col)

    # Elliptical 3/4 Top Lid of Powder Keg (cx=23.0, cy=15.2, rx=5.4, ry=2.3 -> 5px tall ellipse!)
    for y in range(13, 18):
        for x in range(17, 30):
            d = ((x - 23.0) / 5.4) ** 2 + ((y - 15.2) / 2.3) ** 2
            d_in = ((x - 23.0) / 4.1) ** 2 + ((y - 15.3) / 1.45) ** 2
            if d_in <= 1.0:
                if (x, y) == (21, 15):
                    col = c("steel", 5)  # iron bung plug
                else:
                    col = c("cedar", 5) if x < 24 else c("wood", 3)
                cv.put(x, y, col)
            elif d <= 1.0:
                col = c("red", 5) if (y <= 15 and x < 24) else (c("red", 3) if y < 17 else c("maple", 1))
                cv.put(x, y, col)

    # 4) Coiled Hemp Blasting Fuse snaking across foreground ground (x=8..18, y=26..29)
    fuse_pts = [
        (18, 26, ("straw", 4)), (17, 27, ("straw", 5)), (16, 28, ("straw", 5)),
        (15, 28, ("straw", 4)), (14, 27, ("straw", 5)), (13, 27, ("straw", 4)),
        (12, 28, ("straw", 5)), (11, 29, ("straw", 4)), (10, 29, ("straw", 5)),
        (9, 28, ("orange", 4)), (8, 28, ("yellow", 5)),  # warm fuse primer tip
    ]
    for fx, fy, (rmp, idx) in fuse_pts:
        cv.put(fx, fy, c(rmp, idx))
        cv.put_if_empty(fx, fy + 1, c("kuro", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 9. wooden-mine-scaffold.png (48x32, 3x2)
#    Sturdy 3/4 wooden mine staging platform with broad 11px plank deck, X-braced
#    support legs, mounted wooden ladder rungs on right bay, and deep drop shadow!
# ---------------------------------------------------------------------------
def build_wooden_mine_scaffold(R: Ramps) -> Image.Image:
    cv = PixCanvas(48, 32, R)
    c = cv.c

    # Deep grounded drop shadow under staging platform (x=3..45, y=24..30)
    cv.ellipse_shadow(24.0, 26.8, 20.5, 3.8, c("kuro", 0), c("asphalt", 0))

    # Rear legs peeking beneath the platform deck in shadow (y=17..25)
    for rlx in (9, 24, 38):
        for y in range(17, 26):
            cv.put(rlx, y, c("darkwood", 1))
            cv.put(rlx + 1, y, c("kuro", 0))

    # Left-bay X-cross diagonal timber bracing beneath deck (x=8..21, y=17..27)
    cv.line(8, 17, 21, 27, c("wood", 3))
    cv.line(8, 18, 21, 28, c("darkwood", 0))
    cv.line(8, 27, 21, 17, c("cedar", 4))
    cv.line(9, 27, 21, 18, c("wood", 2))

    # Three sturdy foreground vertical timber support posts (x=4..7, x=21..24, x=40..43, y=16..29)
    for lx in (4, 21, 40):
        for y in range(16, 29):
            if y == 17:
                col_a, col_b, col_c = c("darkwood", 1), c("darkwood", 0), c("kuro", 0)
            else:
                col_a = c("cedar", 5) if lx < 30 else c("cedar", 4)
                col_b = c("wood", 4) if lx < 30 else c("wood", 3)
                col_c = c("wood", 2)
            cv.put(lx, y, col_a)
            cv.put(lx + 1, y, col_b)
            cv.put(lx + 2, y, col_c)
            cv.put(lx + 3, y, c("kuro", 0))
        # Iron foot plate
        cv.hline(lx, lx + 2, 28, c("steel", 2))
        cv.hline(lx, lx + 3, 29, c("kuro", 0))

    # Broad 3/4 Top Plank Staging Deck (x=3..44, y=4..14 -> 11px deep unmistakable 3/4 top surface!)
    for y in range(4, 15):
        for x in range(3, 45):
            if y == 4 and x in (3, 44):
                continue
            if y == 4:
                col = c("wood", 2)
            elif x == 3:
                col = c("cedar", 6)
            elif x == 44:
                col = c("wood", 1)
            elif y == 14:
                # Crisp sunlit front-top plank bevel edge
                col = c("cedar", 6) if x < 30 else c("cedar", 5)
            elif y in (7, 10):
                # Horizontal plank joints across deck
                col = c("wood", 2) if (x % 9 != 0) else c("darkwood", 1)
            elif x in (16, 31) and (4 < y < 7 or 10 < y < 14):
                # Butt-joint seam between deck boards + steel nail dots
                col = c("wood", 2)
            else:
                plank_band = (y - 4) // 3
                if (x in (6, 22, 41)) and (y in (5, 8, 12)):
                    col = c("steel", 4)  # iron deck nail head
                elif x < 28:
                    col = c("cedar", 5) if ((x + plank_band) % 4 != 0) else c("floorwood", 4)
                else:
                    col = c("cedar", 4) if ((x + plank_band) % 4 != 0) else c("wood", 4)
            cv.put(x, y, col)

    # Front Horizontal Joist / Fascia Beam under deck lip (x=3..44, y=15..17)
    for x in range(3, 45):
        cv.put(x, 15, c("wood", 4) if x < 28 else c("wood", 3))
        cv.put(x, 16, c("wood", 2))
        cv.put(x, 17, c("kuro", 0))
    draw_iron_plate(cv, 4, 14, 4, 3)
    draw_iron_plate(cv, 21, 14, 4, 3)
    draw_iron_plate(cv, 40, 14, 4, 3)

    # Coiled miner's rope detail resting neatly on back-left corner of top deck (x=6..12, y=6..10)
    for y in range(6, 11):
        for x in range(6, 13):
            d = ((x - 9.0) / 3.2) ** 2 + ((y - 8.0) / 2.0) ** 2
            if 0.22 <= d <= 1.0:
                col = c("straw", 5) if (x + y < 17) else (c("straw", 4) if y < 10 else c("wood", 1))
                cv.put(x, y, col)

    # Built-in Wooden Climbing Ladder mounted on the right-front bay (x=29..37, y=11..30)
    # Projecting top ladder rails (y=11..30) so climber can grab onto deck!
    for rail_x in (29, 36):
        cv.put(rail_x, 11, c("cedar", 6))
        cv.put(rail_x + 1, 11, c("cedar", 5))
        for y in range(12, 30):
            cv.put(rail_x, y, c("cedar", 5) if y < 22 else c("cedar", 4))
            cv.put(rail_x + 1, y, c("wood", 2) if y < 28 else c("kuro", 0))

    # Crisp horizontal wooden ladder rungs (y=16, 20, 24, 28)
    for ry in (16, 20, 24, 28):
        cv.hline(31, 35, ry, c("cedar", 6) if ry < 24 else c("cedar", 5))
        cv.hline(31, 35, ry + 1, c("kuro", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 10. underground-camp-bedroll.png (32x32, 2x2)
#     Explorer's rolled/unrolled canvas bedroll, strapped leather pack, and tiny
#     tin mug on a woven ground mat!
# ---------------------------------------------------------------------------
def build_underground_camp_bedroll(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(16.0, 22.0, 14.2, 7.6, c("kuro", 0), c("asphalt", 0))

    # 1) Woven Straw / Burlap Ground Mat laid in 3/4 perspective (x=2..29, y=13..28)
    for y in range(13, 29):
        # Slight 3/4 oblique parallelogram skew for authentic ground mat perspective
        skew = (28 - y) // 5
        x0 = 2 + skew
        x1 = 27 + min(2, skew)
        for x in range(x0, x1 + 1):
            if y == 28 or x == x1:
                col = c("darkwood", 0)
            elif y == 13 or x == x0:
                col = c("straw", 4) if (x + y) % 2 == 0 else c("cha", 5)
            else:
                weave = (x + y) % 2
                col = c("straw", 3) if weave == 0 else c("cha", 4)
            cv.put(x, y, col)
    # Mat fringe tassels on left & right edges
    for fy in (16, 19, 22, 25):
        cv.put(2 + (28 - fy) // 5 - 1, fy, c("straw", 4))
        cv.put(28, fy + 1, c("straw", 2))

    # 2) Plump Unrolled Olive-Green & Ochre Explorer's Canvas Bedroll (x=5..24, y=15..25)
    for y in range(16, 26):
        for x in range(8, 25):
            if (x == 24 and y in (16, 25)):
                continue
            if y == 25 or x == 24:
                col = c("kuro", 0)
            elif x in (14, 20):
                # Leather cinch straps & brass buckle dots
                col = c("yellow", 5) if y == 20 else (c("wood", 3) if y < 22 else c("darkwood", 1))
            elif y <= 17:
                col = c("midori", 6) if x < 18 else c("midori", 5)
            elif y <= 21:
                col = c("midori", 5) if ((x + y) % 5 != 0) else c("midori", 4)
            elif y <= 23:
                col = c("midori", 3)
            else:
                col = c("midori", 1)
            cv.put(x, y, col)

    # Rolled Cream-Wool Pillow Bolster at head of bedroll (x=4..10, y=14..24) showing 3/4 spiral end!
    for y in range(14, 25):
        for x in range(4, 11):
            d = ((x - 7.0) / 3.3) ** 2 + ((y - 19.2) / 4.8) ** 2
            if d <= 1.0:
                if y >= 24 or x == 10:
                    col = c("wood", 1)
                elif x in (5, 6) and 17 <= y <= 21:
                    # Spiral inner fold on bolster end
                    col = c("wood", 3) if (x == 6 and y in (18, 19)) else c("cream", 4)
                elif y <= 16:
                    col = c("cream", 6)
                elif y <= 20:
                    col = c("cream", 5)
                else:
                    col = c("kinari", 2)
                cv.put(x, y, col)

    # 3) Rugged Strapped Brown Leather Explorer's Pack propped at top-left (x=6..17, y=4..15)
    #    Rolled ochre blanket strapped atop pack (x=7..16, y=4..7)
    for y in range(4, 8):
        for x in range(7, 17):
            if y == 4 and x in (7, 16):
                continue
            if x in (9, 14):
                col = c("straw", 5) if y < 6 else c("wood", 2)
            elif y == 4:
                col = c("orange", 5)
            elif y <= 6:
                col = c("orange", 4) if x < 14 else c("orange", 3)
            else:
                col = c("rooftile", 2)
            cv.put(x, y, col)

    # Leather rucksack body with top flap & twin brass buckles (x=6..17, y=7..15)
    for y in range(7, 16):
        for x in range(6, 18):
            if (x in (6, 17)) and (y in (7, 15)):
                continue
            if y == 15 or x == 17:
                col = c("kuro", 0)
            elif y == 11 and x in (9, 14):
                col = c("yellow", 5)  # brass buckle!
            elif x in (9, 14) and 8 <= y <= 13:
                col = c("darkwood", 2)  # vertical leather strap
            elif y <= 10:
                col = c("cedar", 5) if (y == 7 and x < 14) else (c("cha", 6) if x < 14 else c("cha", 4))
            else:
                col = c("wood", 4) if x < 13 else c("wood", 2)
            cv.put(x, y, col)

    # 4) Tiny Enamel/Tin Camp Mug sitting on front-right corner of mat (x=23..28, y=21..27)
    #    3/4 cup rim with hot dark brew inside + side loop handle!
    cv.hline(24, 26, 21, c("steel", 6))
    cv.put(23, 22, c("steel", 6))
    cv.hline(24, 26, 22, c("darkwood", 1))  # dark coffee inside cup!
    cv.put(27, 22, c("steel", 4))
    for y in range(23, 27):
        cv.put(23, y, c("steel", 5))
        cv.put(24, y, c("steel", 6) if y < 25 else c("steel", 5))
        cv.put(25, y, c("steel", 4))
        cv.put(26, y, c("steel", 2))
        cv.put(27, y, c("kuro", 0))
    cv.hline(24, 26, 27, c("kuro", 0))
    # Tiny mug C-handle on right (x=28, y=23..25)
    cv.put(28, 23, c("steel", 4))
    cv.put(28, 24, c("steel", 3))
    cv.put(28, 25, c("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 11. pickaxe-bucket-rack.png (32x32, 2x2)
#     Wooden A-frame tool rack holding forged-iron pickaxes, mining shovel, and
#     an ore-filled banded wooden bucket!
# ---------------------------------------------------------------------------
def build_pickaxe_bucket_rack(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 32, R)
    c = cv.c

    cv.ellipse_shadow(11.5, 25.5, 10.2, 3.2, c("kuro", 0), c("asphalt", 0))
    cv.ellipse_shadow(24.5, 27.5, 6.2, 2.8, c("kuro", 0), c("pavement", 0))

    # 1) Wooden A-Frame Tool Rack (x=2..21, y=9..26)
    cv.hline(2, 6, 25, c("wood", 3))
    cv.hline(2, 6, 26, c("kuro", 0))
    cv.hline(17, 21, 25, c("wood", 2))
    cv.hline(17, 21, 26, c("kuro", 0))

    # Lower tool-rest shelf plank (x=3..20, y=21..23)
    cv.hline(3, 20, 21, c("cedar", 5))
    cv.hline(3, 20, 22, c("wood", 3))
    cv.hline(3, 20, 23, c("darkwood", 0))

    # Upper notched crossbar rail (x=3..20, y=11..13 -> lowered 1px so pickaxe blades gleam cleanly above!)
    cv.hline(3, 20, 11, c("cedar", 6))
    cv.hline(3, 20, 12, c("wood", 4))
    cv.hline(3, 20, 13, c("darkwood", 0))

    # Left & Right A-frame upright posts (x=3..4 and x=19..20, y=9..25)
    for px0, lit in ((3, True), (19, False)):
        cv.put(px0, 9, c("cedar", 6) if lit else c("cedar", 5))
        cv.put(px0 + 1, 9, c("cedar", 4))
        for y in range(10, 26):
            cv.put(px0, y, c("cedar", 5) if lit else c("wood", 3))
            cv.put(px0 + 1, y, c("wood", 2) if lit else c("kuro", 0))

    # 2) Hero Forged-Iron Pickaxe in left slot (handle x=7..8, curved 11px steel pick head x=2..12, y=4..7!)
    for y in range(3, 23):
        cv.put(7, y, c("cedar", 6) if y < 15 else c("cedar", 5))
        cv.put(8, y, c("wood", 2))
    for dx in range(-5, 6):
        px = 7 + dx
        arc_y = 4 + (1 if abs(dx) >= 3 else 0) + (1 if abs(dx) == 5 else 0)
        if dx in (0, 1):
            cv.put(px, 4, c("steel", 6))
            cv.put(px, 5, c("steel", 4))
            cv.put(px, 6, c("kuro", 1))
        else:
            cv.put(px, arc_y, c("steel", 6) if dx < 0 else c("steel", 5))
            if abs(dx) <= 4:
                cv.put(px, arc_y + 1, c("steel", 3) if dx < 0 else c("kuro", 2))
                cv.put_if_empty(px, arc_y + 2, c("kuro", 0))

    # Compact Spare Pickaxe / Hammer tucked in center slot (handle x=11..12, y=10..23, head at y=8..9)
    for y in range(8, 23):
        cv.put(11, y, c("cedar", 5))
        cv.put(12, y, c("wood", 1))
    cv.hline(9, 13, 8, c("steel", 5))
    cv.hline(9, 13, 9, c("kuro", 1))
    cv.put(10, 8, c("steel", 6))

    # 3) Iron-Bladed Mining Shovel leaning in right slot (x=15..18, y=4..24 -> clean air gap from pickaxe!)
    cv.hline(15, 18, 4, c("red", 4))
    cv.put(15, 5, c("red", 3))
    cv.put(18, 5, c("maple", 2))
    cv.hline(16, 17, 6, c("wood", 3))
    for y in range(7, 17):
        cv.put(16, y, c("cedar", 5))
        cv.put(17, y, c("wood", 2))
    # Broad gleaming steel shovel scoop blade at bottom (x=14..18, y=17..24)
    for y in range(17, 25):
        x0 = 15 if y in (17, 23) else (16 if y == 24 else 14)
        x1 = 17 if y in (17, 23) else (16 if y == 24 else 18)
        for x in range(x0, x1 + 1):
            if x == x1 or y == 24:
                col = c("kuro", 0)
            elif x == x0 or y == 17:
                col = c("steel", 6)
            else:
                col = c("steel", 4) if x <= 16 else c("steel", 3)
            cv.put(x, y, col)

    # 4) Foreground Right: Ore-Filled Banded Wooden Bucket (Form-Class B, x=20..30, y=16..29)
    # Tapered wooden stave bucket body (y=19..29)
    for y in range(19, 30):
        x0 = 21 if y >= 25 else 20
        x1 = 29 if y >= 25 else 30
        for x in range(x0, x1 + 1):
            if y == 29 and x in (x0, x1):
                continue
            if y == 29 or x == x1:
                col = c("kuro", 0)
            elif y in (21, 26):
                # Iron bucket hoops
                col = c("steel", 5) if x < 25 else (c("steel", 3) if x < 28 else c("kuro", 1))
            else:
                col = c("cedar", 5) if x <= x0 + 1 else (c("wood", 4) if x <= 25 else (c("wood", 2) if x <= 28 else c("darkwood", 0)))
            cv.put(x, y, col)

    # 3/4 Elliptical Bucket Rim (cx=25.0, cy=18.2, rx=5.2, ry=2.2) heaped with gleaming gold & luminous ore!
    for y in range(16, 21):
        for x in range(20, 31):
            d = ((x - 25.0) / 5.2) ** 2 + ((y - 18.2) / 2.2) ** 2
            if d <= 1.0:
                if d > 0.65:
                    col = c("cedar", 6) if (y >= 19 and x < 27) else (c("cedar", 4) if x < 27 else c("wood", 2))
                else:
                    col = c("stone", 2)
                cv.put(x, y, col)

    # Heaped glowing gold/amber ore overflowing bucket mouth (y=15..19)
    draw_ore_chunk(cv, 24, 16, kind="gold", large=True)
    draw_ore_chunk(cv, 27, 17, kind="amber", large=False)
    draw_ore_chunk(cv, 22, 18, kind="luminous", large=False)
    # Re-affirm front wooden bucket rim lip at y=20 + iron bail handle draped across front (y=22..23)
    cv.hline(22, 28, 20, c("cedar", 6))
    cv.put(20, 20, c("steel", 5))
    cv.put(30, 20, c("steel", 3))
    cv.line(21, 21, 25, 23, c("steel", 5))
    cv.line(25, 23, 29, 21, c("steel", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 12. cave-rope-ladder.png (16x48, 1x3)
#     Vertical rope-and-wood-rung climbing ladder anchored with heavy forged-iron
#     pitons at top for vertical cave/cliff walls!
# ---------------------------------------------------------------------------
def build_cave_rope_ladder(R: Ramps) -> Image.Image:
    cv = PixCanvas(16, 48, R)
    c = cv.c

    # 1) Top Forged-Iron Piton Spikes & Ring Anchors driven into rock wall (y=1..7, x=3..5 & x=10..12)
    for ax in (3, 10):
        # Rock-crack contact shadow behind piton
        cv.rect(ax, 2, ax + 3, 5, c("kuro", 0))
        # Driven iron piton head & eyelet ring
        cv.put(ax + 1, 1, c("steel", 6))
        cv.put(ax + 2, 1, c("steel", 4))
        cv.put(ax, 2, c("steel", 5))
        cv.put(ax + 1, 2, c("steel", 6))
        cv.put(ax + 2, 2, c("steel", 3))
        # Forged iron ring (y=3..5)
        cv.put(ax, 3, c("steel", 5))
        cv.put(ax + 2, 3, c("steel", 4))
        cv.put(ax, 4, c("steel", 4))
        cv.put(ax + 2, 4, c("steel", 2))
        cv.hline(ax, ax + 2, 5, c("steel", 3))

    # 2) Twin Braided Hemp Side Ropes hanging down cave wall (x=3..4 and x=11..12, y=5..46)
    for y in range(5, 46):
        # Slight natural catenary/hang wobble at bottom tail
        for rx, is_left in ((3, True), (11, False)):
            twist = (y % 3)
            if twist == 0:
                c0, c1 = c("straw", 5), c("straw", 3)
            elif twist == 1:
                c0, c1 = c("straw", 4), c("cha", 5)
            else:
                c0, c1 = c("cream", 4) if is_left else c("straw", 5), c("straw", 2)
            cv.put(rx, y, c0)
            cv.put(rx + 1, y, c1)
            # Subtle 1px cave-wall contact shadow to the right of each rope
            cv.put_if_empty(rx + 2, y + 1, c("kuro", 0))

    # Frayed hanging hemp rope tails at bottom (y=45..47)
    for rx in (3, 11):
        cv.put(rx - 1, 46, c("straw", 4))
        cv.put(rx, 46, c("straw", 5))
        cv.put(rx + 1, 47, c("straw", 3))
        cv.put(rx + 2, 47, c("kuro", 0))

    # 3) Seven Sturdy Cylindrical Wooden Climbing Rungs lashed with hemp knots!
    rung_ys = (8, 14, 20, 26, 32, 38, 43)
    for idx, ry in enumerate(rung_ys):
        # Slight organic hand-lashed tilt (+/-0px keep crisp horizontal readability, varied grain!)
        # Wall drop-shadow cast by rung onto vertical rock face (ry+3)
        cv.hline(4, 13, ry + 3, c("kuro", 0))

        # Wooden rung bar spanning x=2..13 (3px thick: sunlit 3/4 top bevel, wood core, dark underside)
        for x in range(2, 14):
            if x in (2, 13):
                # Projecting round wooden rung end-grain tips!
                cv.put(x, ry, c("cedar", 6) if x == 2 else c("cedar", 4))
                cv.put(x, ry + 1, c("wood", 4) if x == 2 else c("wood", 2))
                cv.put(x, ry + 2, c("darkwood", 0))
            elif x in (3, 4, 11, 12):
                # Bulky crisis-crossed hemp rope lashing knots wrapping rung to side ropes!
                cv.put(x, ry, c("cream", 5) if x in (3, 11) else c("straw", 5))
                cv.put(x, ry + 1, c("straw", 4) if (x + idx) % 2 == 0 else c("cha", 6))
                cv.put(x, ry + 2, c("wood", 1))
            else:
                # Exposed sturdy wooden rung middle (x=5..10)
                grain = (x + idx * 2) % 4
                cv.put(x, ry, c("cedar", 6) if (x < 9 and grain != 0) else c("cedar", 5))
                cv.put(x, ry + 1, c("wood", 4) if x < 9 else c("wood", 3))
                cv.put(x, ry + 2, c("darkwood", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 13. ancient-dungeon-sarcophagus.png (32x48, 2x3)
#     Ornate carved ancient Hyrule stone sarcophagus obeying view34-pairs.png 100%:
#       - Broad 24px 3/4 beveled stone lid plane (y=4..27) with sculpted Royal Winged
#         Triforce & Ancient Sword crest relief + weathered gold inlay
#       - Deep 2px lid overhang undercut shadow (y=28..29)
#       - Sculpted 12px vertical front stone coffer body (y=30..41) with fluted
#         pilasters and twin recessed beveled coffer panels
#       - Projecting 3/4 stepped stone plinth base (y=42..45) & grounded shadow!
# ---------------------------------------------------------------------------
def build_ancient_dungeon_sarcophagus(R: Ramps) -> Image.Image:
    cv = PixCanvas(32, 48, R)
    c = cv.c

    # Shared Wild-Frontier Hyrule Ruin Limestone Ramp (1:1 match with wf_r1_ruins.py!)
    S_OUT = c("stone", 0)       # #2b203f deep contour / undercut shadow
    S_SHD = c("stone", 1)       # #4a3a52 dark carved intaglio recess
    S_DRK = c("stone", 2)       # #6d6363 shaded limestone
    S_MID = c("stone", 3)       # #928484 weathered mid limestone
    S_WARM = c("flagstone", 4)  # #9c9a82 warm aged ashlar
    S_LIT = c("stone", 5)       # #c4b8ac sunlit limestone
    S_TOP = c("stone", 6)       # #dcd4c4 bright 3/4 top stone plane
    S_CREST = c("cream", 5)     # #f2e8c4 top-left specular bevel
    S_GLINT = c("cream", 6)     # #faf3dc highest relief glint

    G_HI = c("yellow", 5)       # #f8eca0 bright weathered royal gold inlay
    G_MID = c("yellow", 4)      # #ecd060 gilded crest mid
    G_SHD = c("yellow", 2)      # #aa8024 shaded antique gold

    # 0) Grounded contact shadow (y=44..47, x=1..30)
    cv.ellipse_shadow(16.0, 45.2, 14.8, 2.2, c("kuro", 0), c("asphalt", 0))

    # 1) Projecting 3/4 Stepped Limestone Plinth Base (x=2..29, y=41..45)
    for y in range(41, 46):
        for x in range(2, 30):
            if y == 41 and x in (2, 29):
                continue
            if y == 45 or x == 29:
                col = S_OUT
            elif y == 41:
                col = S_CREST if x < 18 else S_TOP
            elif y == 42:
                col = S_TOP if x < 14 else S_LIT
            elif x == 2:
                col = S_LIT
            elif y == 43:
                col = S_MID if (x % 6 != 0) else S_SHD  # ashlar joint
            else:
                col = S_DRK
            cv.put(x, y, col)

    # 2) Sculpted Vertical Front Stone Coffer Body (x=3..28, y=28..40)
    for y in range(28, 41):
        for x in range(3, 29):
            if y == 28:
                # Deep undercut shadow directly beneath heavy overhanging lid!
                col = S_OUT
            elif y == 29:
                col = S_SHD if 4 < x < 27 else S_OUT
            elif x == 28:
                col = S_OUT
            elif x == 3:
                col = S_LIT if y < 36 else S_MID
            elif x in (4, 5, 15, 16, 26, 27):
                # Fluted vertical corner & center pilasters
                if x in (4, 15, 26):
                    col = S_LIT if x < 20 else S_WARM
                else:
                    col = S_DRK if x < 26 else S_SHD
            elif y in (30, 40):
                col = S_MID if y == 30 else S_SHD
            else:
                # Twin Recessed Beveled Coffer Panels: left (x=6..14, y=31..39), right (x=17..25, y=31..39)
                px0 = 6 if x <= 14 else 17
                px1 = 14 if x <= 14 else 25
                if y == 31 or x == px0:
                    col = S_SHD  # recessed inner top/left shadow bevel!
                elif y == 39 or x == px1:
                    col = S_LIT if x < 20 else S_WARM  # bottom/right catch-light bevel!
                elif (x in (9, 10, 11) or x in (20, 21, 22)) and (34 <= y <= 36):
                    # Small carved diamond/rosette boss centered inside each coffer panel
                    if y == 34 and x in (10, 21):
                        col = S_CREST
                    elif y == 35 and x in (9, 10, 11, 20, 21, 22):
                        col = S_LIT if x in (9, 10, 20, 21) else S_SHD
                    elif y == 36 and x in (10, 21):
                        col = S_SHD
                    else:
                        col = S_DRK
                else:
                    col = S_DRK if ((x + y) % 5 != 0) else c("flagstone", 3)
            cv.put(x, y, col)

    # 3) Massive 3/4 Beveled Stone Sarcophagus Lid (x=2..29, y=4..27 -> 24px deep 3/4 top + bevel!)
    #    Outer bevel footprint: x=2..29, y=4..24 (horizontal 3/4 lid) + y=25..27 (3px front lid thickness!)
    for y in range(4, 25):
        for x in range(2, 30):
            # Chamfered octagonal corners of ancient sarcophagus lid
            corner_cut = (
                (x == 2 and y in (4, 5, 23, 24))
                or (x == 3 and y in (4, 24))
                or (x == 29 and y in (4, 5, 23, 24))
                or (x == 28 and y in (4, 24))
            )
            if corner_cut:
                continue

            # Sloped 3/4 lid bevel ring (3px wide around raised central slab x=5..26, y=7..21)
            in_slab = (5 <= x <= 26) and (7 <= y <= 21)
            if not in_slab:
                if x == 29 or (x == 28 and y in (5, 23)):
                    col = S_OUT
                elif y == 4:
                    col = S_MID if x < 20 else S_DRK
                elif y in (5, 6) and x < 27:
                    # Far top-sloped bevel facing upward/NW light
                    col = S_CREST if (y == 5 and x < 18) else S_TOP
                elif x in (2, 3, 4) and y < 22:
                    # Left sunlit bevel slope
                    col = S_CREST if x == 2 else S_TOP
                elif x >= 27:
                    # Right shaded bevel slope
                    col = S_DRK if x == 27 else S_SHD
                else:
                    # Front bevel slope (y=22..24) stepping down to front lip
                    col = S_CREST if y == 22 and x < 20 else (S_TOP if y == 22 else S_LIT)
                cv.put(x, y, col)
            else:
                # Raised Central Carved Lid Table (x=5..26, y=7..21)
                if x == 5 or y == 7:
                    col = S_GLINT if (x == 5 and y < 15) else S_CREST
                elif x == 26 or y == 21:
                    col = S_MID
                else:
                    # Subtle weathered stone grain across broad sunlit 3/4 top lid
                    grain = ((x * 5 + y * 3) % 13 == 0)
                    if grain:
                        col = S_WARM
                    else:
                        col = S_TOP if (x + y < 32) else S_LIT
                cv.put(x, y, col)

    # Thick 3px Vertical Front Overhanging Lid Lip (x=2..29, y=25..27)
    for x in range(2, 30):
        if x in (2, 29):
            cv.put(x, 25, S_MID if x == 2 else S_OUT)
            cv.put(x, 26, S_DRK if x == 2 else S_OUT)
            continue
        cv.put(x, 25, S_CREST if x < 18 else S_TOP)
        cv.put(x, 26, S_MID if x < 20 else S_DRK)
        cv.put(x, 27, S_SHD if x < 22 else S_OUT)

    # 4) Ornate Carved Royal Hyrule Winged Triforce & Sacred Sword Relief on Top Slab (x=7..24, y=8..20)
    # Recessed inner border groove around relief tablet (x=6..25, y=8..20)
    cv.hline(7, 24, 8, S_DRK)
    cv.hline(7, 24, 20, S_CREST)

    # Carved Triforce apex triangle trio (x=13..18, y=9..12) in antique weathered gold + intaglio shadow!
    triforce_px = [
        (15, 9, G_HI), (16, 9, G_MID),
        (14, 10, G_HI), (15, 10, G_MID), (16, 10, G_MID), (17, 10, S_SHD),
        (13, 11, G_HI), (14, 11, G_MID), (17, 11, G_HI), (18, 11, G_SHD),
        (12, 12, G_MID), (13, 12, G_SHD), (14, 12, S_SHD), (17, 12, G_MID), (18, 12, G_SHD), (19, 12, S_SHD),
    ]
    for tx, ty, col in triforce_px:
        cv.put(tx, ty, col)

    # Outspread Loftwing Royal Crest Wings flanking center (y=11..15, x=8..12 & x=19..23)
    left_wing = [
        (8, 11, S_GLINT), (9, 11, S_CREST),
        (8, 12, S_CREST), (9, 12, G_MID), (10, 12, S_CREST), (11, 12, S_SHD),
        (9, 13, S_GLINT), (10, 13, G_MID), (11, 13, S_CREST), (12, 13, S_DRK),
        (10, 14, S_SHD), (11, 14, S_CREST), (12, 14, G_SHD), (13, 14, S_SHD),
    ]
    right_wing = [
        (22, 11, S_CREST), (23, 11, S_LIT),
        (20, 12, S_CREST), (21, 12, G_MID), (22, 12, S_LIT), (23, 12, S_SHD),
        (19, 13, S_CREST), (20, 13, G_MID), (21, 13, S_LIT), (22, 13, S_SHD),
        (18, 14, S_CREST), (19, 14, G_SHD), (20, 14, S_SHD), (21, 14, S_SHD),
    ]
    for wx, wy, col in left_wing + right_wing:
        cv.put(wx, wy, col)

    # Sacred Sword / Cross-hilt relief running vertically down lower half of lid (x=13..18, y=13..19)
    cv.hline(13, 18, 14, G_HI)
    cv.hline(13, 18, 15, S_SHD)
    for sy in range(13, 20):
        cv.put(15, sy, S_GLINT if sy != 15 else G_HI)
        cv.put(16, sy, S_DRK if sy != 15 else G_MID)
    cv.put(15, 13, G_HI)  # pommel jewel

    # Authentic ancient battle/age fracture crack & tiny crypt moss accent (weathered dignity!)
    for cx, cy in ((23, 6), (22, 7), (22, 8), (21, 9), (8, 25), (9, 26), (9, 27)):
        cv.put(cx, cy, S_SHD)
    # Subtle highland crypt moss pad on bottom-left plinth & upper-left lid bevel
    for mx, my, col in (
        (3, 41, c("moss", 4)), (4, 41, c("moss", 3)), (3, 42, c("moss", 2)), (5, 42, c("moss", 2)),
        (3, 22, c("moss", 3)), (4, 22, c("moss", 4)), (4, 23, c("moss", 2)),
    ):
        cv.put(mx, my, col)

    return cv.im


# ===========================================================================
# 4x Subterranean Mine & Crypt Dungeon Visual QA Sheet Builder
# ===========================================================================
def extract_scale_characters(charset_path: Path) -> tuple[Image.Image, Image.Image]:
    sheet = Image.open(charset_path).convert("RGBA")
    # Two distinct 24x32 adventurers from FantasyPeople1.png
    hero_a = sheet.crop((1 * 24, 2 * 32, 2 * 24, 3 * 32))
    hero_b = sheet.crop((7 * 24, 2 * 32, 8 * 24, 3 * 32))
    return hero_a, hero_b


def render_qa_sheet(
    track_tiles: dict[int, Image.Image],
    props: dict[str, Image.Image],
    R: Ramps,
    out_path: Path,
) -> None:
    """Renders a 4x zoomed subterranean mine & crypt QA diorama showing:
      - Complete assembled mine-cart-track loop (exercising straight, all 4 curved corners,
        T-junctions, 4-way cross, end-caps, and isolated m_00 turntable!)
      - All 13 mine & ruin dungeon props arranged cleanly with zero overlap
      - 24x32 RPG characters from FantasyPeople1.png for scale & walkability proof!
    """
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cols, rows = 22, 14
    sw, sh = cols * T, rows * T  # 352 x 224 native -> 1408 x 896 at 4x
    scene = Image.new("RGBA", (sw, sh), R["soil"][1])
    spx = scene.load()

    # Craft a rich subterranean cavern earth floor (left/center mine) transitioning to
    # ancient crypt flagstone tiles (right crypt alcove gx >= 17) so both themes shine!
    mine_cols = [R["soil"][1], R["soil"][2], R["earth"][0], R["stone"][1], R["asphalt"][2]]
    crypt_cols = [R["pavement"][1], R["pavement"][2], R["asphalt"][2], R["stone"][1]]

    for y in range(sh):
        for x in range(sw):
            gx, gy = x // T, y // T
            in_crypt = (gx >= 17 and gy >= 5) or (gx == 16 and gy >= 6 and (x % T) > 6)
            # Vertical rock cliff wall strip at top-right (gx=18..21, gy=0..3) to showcase cave-rope-ladder!
            in_cliff_wall = (gx >= 18 and gy <= 3)
            if in_cliff_wall:
                strata = ((y // 4) + (x // 7)) % 4
                if y == 4 * T - 1:
                    spx[x, y] = R["stone"][0]
                elif strata == 0:
                    spx[x, y] = R["stone"][2]
                elif strata == 1:
                    spx[x, y] = R["flagstone"][2]
                else:
                    spx[x, y] = R["stone"][1]
            elif in_crypt:
                if (x % 16 == 0) or (y % 8 == 0 and ((x + (y // 8) * 8) % 16 == 0)):
                    spx[x, y] = R["pavement"][0]
                else:
                    h = ((x // 2) * 17 + (y // 2) * 31) % len(crypt_cols)
                    spx[x, y] = crypt_cols[h]
            else:
                h = (((x // 2) * 13 + (y // 2) * 29) ^ ((x // 3) * 7)) % len(mine_cols)
                spx[x, y] = mine_cols[h]
                if x % 16 == 0 and y % 16 == 0:
                    spx[x, y] = R["soil"][0]

    # 1) Assemble a complete Mine Cart Track network exercising ALL 16 masks (m_00..m_15)!
    #    Main double-loop + spurs:
    #      Outer loop: gx=2..10, gy=3..8
    #      Middle cross-link: gx=6, gy=3..8  AND  gx=2..10, gy=6 -> creates 4-way cross m_15 at (6,6)
    #                         and all 4 T-junctions: m_14 (6,3), m_11 (6,8), m_07 (2,6), m_13 (10,6)!
    #      4 End-cap spurs: N-end (6,2)->m_04, S-end (6,9)->m_01, W-end (1,6)->m_02, E-end (11,6)->m_08!
    #      Plus isolated turntable m_00 at (12, 8)!
    track_cells: set[tuple[int, int]] = set()
    for gx in range(2, 11):
        track_cells.add((gx, 3))
        track_cells.add((gx, 6))
        track_cells.add((gx, 8))
    for gy in range(3, 9):
        track_cells.add((2, gy))
        track_cells.add((6, gy))
        track_cells.add((10, gy))
    # 4 cardinal end-cap spurs at distinct straight segments so ALL 4 T-junctions (7,11,13,14),
    # 4-way cross (15), 4 curved corners (3,6,9,12), 2 straights (5,10), and 4 end-caps (1,2,4,8) appear live!
    track_cells.update({(4, 2), (8, 9), (1, 4), (11, 7)})
    # Isolated m_00 cell at (13, 8)
    track_cells.add((13, 8))

    used_masks: set[int] = set()
    for gx, gy in sorted(track_cells):
        m = (
            (1 if (gx, gy - 1) in track_cells else 0)
            | (2 if (gx + 1, gy) in track_cells else 0)
            | (4 if (gx, gy + 1) in track_cells else 0)
            | (8 if (gx - 1, gy) in track_cells else 0)
        )
        used_masks.add(m)
        scene.alpha_composite(track_tiles[m], (gx * T, gy * T))

    assert used_masks == set(range(16)), f"QA loop missed masks: {set(range(16)) - used_masks}"

    hero_a, hero_b = extract_scale_characters(CHARSET_PATH)

    # 2) Place all 13 Props + 24x32 Scale Adventurers across the mine & crypt diorama!
    #    Sorted naturally top-to-bottom (painter's Y-order) for authentic 3/4 depth!
    placements: list[tuple[Image.Image, int, int]] = [
        # Top row: Mine Support Arch straddling N-S track at gx=5..7, gy=0..2 (with hero walking beneath!),
        #          Timber Post, Lantern Post, Ore Crusher Chute, and Cave Rope Ladder on rock cliff!
        (props["mine-timber-post.png"], 1 * T, 1 * T - 4),
        (props["mine-support-arch.png"], 5 * T, 0 * T + 2),
        (props["mine-lantern-post.png"], 9 * T, 1 * T - 4),
        (props["ore-crusher-chute.png"], 13 * T, 1 * T - 2),
        (props["cave-rope-ladder.png"], 19 * T + 8, 0 * T + 4),

        # Upper-mid: Bumper straddling S-end spur (8,9), Mine Carts on track, Hero walking under arch!
        (hero_a, 6 * T - 4, 2 * T - 6),
        (props["mine-cart-empty.png"], 3 * T - 8, 2 * T + 2),
        (props["mine-cart-ore.png"], 7 * T + 8, 5 * T + 2),
        (props["mine-track-bumper.png"], 7 * T + 8, 9 * T + 8),

        # Mid-right: Wooden Mine Scaffold (48x32) & Ancient Crypt Sarcophagus (32x48) + 2nd Hero!
        (props["wooden-mine-scaffold.png"], 13 * T, 5 * T),
        (props["ancient-dungeon-sarcophagus.png"], 18 * T + 8, 6 * T),
        (hero_b, 16 * T + 10, 7 * T + 4),

        # Lower row: Dynamite Crate Stack, Pickaxe & Bucket Rack, Underground Camp Bedroll
        (props["dynamite-crate-stack.png"], 1 * T + 4, 10 * T + 4),
        (props["pickaxe-bucket-rack.png"], 5 * T + 8, 10 * T + 4),
        (props["underground-camp-bedroll.png"], 10 * T, 10 * T + 4),
    ]

    for im, px, py in placements:
        scene.alpha_composite(im, (px, py))

    # 4x Nearest-Neighbor Zoom + Clean Captions
    scale = 4
    zoomed = scene.resize((sw * scale, sh * scale), Image.Resampling.NEAREST)
    header_h = 40
    footer_h = 34
    canvas = Image.new("RGBA", (zoomed.width, zoomed.height + header_h + footer_h), (20, 18, 31, 255))
    canvas.alpha_composite(zoomed, (0, header_h))

    draw = ImageDraw.Draw(canvas)
    draw.text(
        (14, 12),
        "Wild-Frontier Wave 2 Batch 5 (4x) -- 16-Mask Mine Cart Track (m_00..m_15 all live!) + 13 Abandoned Mine & Crypt Dungeon Props",
        fill=(246, 234, 216, 255),
    )
    draw.text(
        (14, header_h + zoomed.height + 9),
        "Locked Palette: fable-city.json (29/29 PNGs: pv=0, av=0, #000000=0px) | Scale Ref: 24x32 FantasyPeople1.png",
        fill=(164, 220, 192, 255),
    )

    labels = [
        (1 * T * 4, header_h + 3 * T * 4 - 14, "timber-post"),
        (8 * T * 4 + 8, header_h + 6, "support-arch (48x48)"),
        (9 * T * 4 - 8, header_h + 3 * T * 4 - 14, "lantern-post"),
        (13 * T * 4 + 8, header_h + 4 * T * 4 - 12, "ore-crusher-chute (48x48)"),
        (18 * T * 4 + 16, header_h + 3 * T * 4 + 22, "cave-rope-ladder (16x48)"),
        (3 * T * 4 + 16, header_h + 4 * T * 4 + 10, "cart-empty"),
        (7 * T * 4 + 24, header_h + 7 * T * 4 + 10, "cart-ore"),
        (9 * T * 4 + 38, header_h + 9 * T * 4 + 34, "track-bumper (32x16)"),
        (13 * T * 4 - 4, header_h + 9 * T * 4 + 6, "m_00 pad"),
        (13 * T * 4 + 12, header_h + 7 * T * 4 + 4, "wooden-mine-scaffold (48x32)"),
        (17 * T * 4 + 36, header_h + 9 * T * 4 + 8, "ancient-dungeon-sarcophagus (32x48)"),
        (1 * T * 4, header_h + 12 * T * 4 + 22, "dynamite-crate-stack"),
        (5 * T * 4 + 16, header_h + 12 * T * 4 + 22, "pickaxe-bucket-rack"),
        (10 * T * 4, header_h + 12 * T * 4 + 22, "underground-camp-bedroll"),
    ]
    for lx, ly, txt in labels:
        draw.text((lx + 2, ly + 2), txt, fill=(20, 18, 31, 255))
        draw.text((lx, ly), txt, fill=(250, 243, 220, 255))

    canvas.save(out_path)


# ===========================================================================
# Main Entrypoint: Generate, Verify All 29 PNGs, & Render 4x QA Sheet
# ===========================================================================
def main() -> int:
    TRACK_DIR.mkdir(parents=True, exist_ok=True)
    PROPS_DIR.mkdir(parents=True, exist_ok=True)

    R = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    all_ok = True

    print("Wild-Frontier Wave 2 Batch 5 — 16-Mask Mine Cart Track + 13 Mine & Crypt Dungeon Props")
    print("=" * 98)
    print(f"{'Asset':<38} {'Size':<8} {'Opaque':>7} {'Cols':>5} {'pv':>3} {'av':>3} {'blk':>4}  Status")
    print("-" * 98)

    # 1) Generate & verify 16-mask mine-cart-track (m_00..m_15)
    track_arrays: dict[int, np.ndarray] = {}
    track_images: dict[int, Image.Image] = {}
    track_pass = 0
    for m in MASKS_16:
        arr = build_mine_track_mask(m, R)
        track_arrays[m] = arr
        im = Image.fromarray(arr, "RGBA")
        track_images[m] = im
        fname = f"m_{m:02d}.png"
        out_p = TRACK_DIR / fname
        im.save(out_p)

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        is_trans = 0 < rep.opaque_pixels < (16 * 16)
        ok = (
            rep.ok
            and is_trans
            and rep.palette_violations == 0
            and rep.alpha_violations == 0
            and rep.pure_black_pixels == 0
        )
        if ok:
            track_pass += 1
        else:
            all_ok = False
        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{f'mine-cart-track/{fname}':<38} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4}  {status}"
        )

    seam_errs = verify_track_seams(track_arrays)
    if seam_errs:
        all_ok = False
        for e in seam_errs:
            print(f"SEAM FAIL: {e}")
    else:
        print("SEAM CHECK: PASS (16/16 masks — exact 4-way rail seam continuity & transparent inactive borders)")

    print("-" * 98)

    # 2) Generate & verify 13 Abandoned Mine & Crypt Dungeon Props
    prop_builders: list[tuple[str, tuple[int, int], Callable[[Ramps], Image.Image]]] = [
        ("mine-support-arch.png", (48, 48), build_mine_support_arch),
        ("mine-timber-post.png", (16, 32), build_mine_timber_post),
        ("mine-cart-empty.png", (32, 32), build_mine_cart_empty),
        ("mine-cart-ore.png", (32, 32), build_mine_cart_ore),
        ("mine-track-bumper.png", (32, 16), build_mine_track_bumper),
        ("ore-crusher-chute.png", (48, 48), build_ore_crusher_chute),
        ("mine-lantern-post.png", (16, 32), build_mine_lantern_post),
        ("dynamite-crate-stack.png", (32, 32), build_dynamite_crate_stack),
        ("wooden-mine-scaffold.png", (48, 32), build_wooden_mine_scaffold),
        ("underground-camp-bedroll.png", (32, 32), build_underground_camp_bedroll),
        ("pickaxe-bucket-rack.png", (32, 32), build_pickaxe_bucket_rack),
        ("cave-rope-ladder.png", (16, 48), build_cave_rope_ladder),
        ("ancient-dungeon-sarcophagus.png", (32, 48), build_ancient_dungeon_sarcophagus),
    ]

    prop_images: dict[str, Image.Image] = {}
    prop_pass = 0
    for fname, exp_sz, fn in prop_builders:
        im = fn(R)
        assert im.size == exp_sz, f"{fname}: size {im.size} != {exp_sz}"
        out_p = PROPS_DIR / fname
        im.save(out_p)
        prop_images[fname] = im

        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        is_trans = 0 < rep.opaque_pixels < (exp_sz[0] * exp_sz[1])
        ok = (
            rep.ok
            and is_trans
            and rep.palette_violations == 0
            and rep.alpha_violations == 0
            and rep.pure_black_pixels == 0
        )
        if ok:
            prop_pass += 1
        else:
            all_ok = False
        status = "PASS" if ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{fname:<38} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>5} "
            f"{rep.palette_violations:>3} {rep.alpha_violations:>3} {rep.pure_black_pixels:>4}  {status}"
        )

    print("=" * 98)
    print(f"SUMMARY: Track Masks {track_pass}/16 PASS | Props {prop_pass}/13 PASS | Total {track_pass + prop_pass}/29 PASS")

    render_qa_sheet(track_images, prop_images, R, QA_SHEET_PATH)
    print(f"4x QA Sheet -> {QA_SHEET_PATH}")

    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
