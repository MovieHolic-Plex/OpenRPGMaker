#!/usr/bin/env python3
"""Worker M2 — Occult-Zombie Modular Exterior Building Kit + 3 Diverse L/XL Compounds.

Builds:
  1. Modular 16px-grid exterior kit in `tiledata/modular-compound-pilot/occult/parts/`
     locked 100% to `harness/object-gen-v2/palettes/occult-zombie.json`
     (`verify_sprite(..., forbid_pure_black=True)` -> ok=True, pv=0, av=0, pb=0).
     Strictly non-slop 3/4 shading:
       - ZERO kuro[0]/ink[0] grid lines inside roofs, brick walls, or curtain walls.
       - Material-own value steps (concrete, staggered running-bond brick + cream quoins,
         cool hospital/school cyan glazing, Korean green waterproof urethane 3/4 roof decks,
         and overlapping slate-grey pitched wing roofs).
       - ZERO red crosses on white — pure emerald `green[4]` / `teal[4]` Mode-1 emblems only.
  2. Strict Tile-Grid Stamping Assembler stamping ONLY those modular parts onto real
     bundled 4x4 terrain tiles (`oz-ter-alley-asphalt`, `oz-ter-quarantine-pave`,
     `oz-f18-ter-cracked-sidewalk`) + `24x32` scale character from `FantasyPeople1.png`:
       - `oz_comp_1_hospital_skybridge_er.png` (`20x14` tiles = `320x224` px)
       - `oz_comp_2_piloti_clock_school.png`   (`18x13` tiles = `288x208` px)
       - `oz_comp_3_terrace_bunker_hq.png`     (`16x13` tiles = `256x208` px)
       - `oz_parts_atlas.png` + `meta_occult_pilot.json`
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "occult-zombie.json"
CHIPSET_PNG = ROOT / "public" / "assets" / "occult-zombie" / "occult-zombie-chipset.png"
TILESET_JSON = ROOT / "src" / "assets" / "occultZombieTileset.json"
CHARSET_PNG = ROOT / "public" / "assets" / "generated" / "charsets" / "FantasyPeople1.png"

OUT_DIR = ROOT / "tiledata" / "modular-compound-pilot" / "occult"
PARTS_DIR = OUT_DIR / "parts"

TILE = 16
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
    """Pixel-exact RGBA canvas locked to occult-zombie ramps."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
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

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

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

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        return im

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.to_image().save(path)


# ==============================================================================
# Shared Non-Slop Material Shaders
# ==============================================================================
def _shade_urethane_deck_pixel(gx: int, gy: int) -> Color:
    """Korean green waterproof urethane deck (ZERO dark grid lines)."""
    n = _hnoise(gx, gy, 31)
    jx = (gx % 16) == 0
    jy = (gy % 12) == 4
    if jx and jy:
        return C("midori", 5)
    if jx:
        return C("midori", 3) if (gy % 3 != 0) else C("green", 3)
    if jy:
        return C("midori", 3)
    if (gx % 16) == 1 and gy > 10:
        return C("midori", 5) if n % 3 == 0 else C("green", 3)
    if n % 17 == 0:
        return C("moss", 4)
    if n % 7 == 0:
        return C("green", 3)
    if (gx + gy) % 3 == 0:
        return C("green", 2)
    return C("midori", 4)


def _shade_slate_slope_pixel(gx: int, gy: int, side: str) -> Color:
    """Staggered overlapping slate roof shingles without dark cartoon outlines."""
    course = gy // 4
    dy = gy % 4
    stagger = 4 if (course % 2 == 1) else 0
    sx = (gx + stagger) % 8
    n = _hnoise(gx, gy, 53)
    if side == "west":
        # Sunlit NW-facing slate slope: cool slate mid-high tones (kawara/rooftile 3..6)
        if dy == 3:
            return C("rooftile", 5) if sx != 0 else C("rooftile", 4)
        if dy == 0:
            return C("kawara", 3)
        if sx == 0:
            return C("rooftile", 3)
        if n % 9 == 0:
            return C("kawara", 5)
        return C("kawara", 4) if (course + gx) % 2 == 0 else C("rooftile", 4)
    else:
        # Shaded East-facing slate slope: deeper cool slate tones (kawara/rooftile 2..4)
        if dy == 3:
            return C("rooftile", 4) if sx != 0 else C("rooftile", 3)
        if dy == 0:
            return C("rooftile", 2)
        if sx == 0:
            return C("kawara", 2)
        if n % 11 == 0:
            return C("rooftile", 3)
        return C("kawara", 3) if (course + gx) % 2 == 0 else C("rooftile", 2)


def _fill_concrete_facade(cv: Canvas, x0: int, y0: int, x1: int, y1: int, gx_off: int = 0) -> None:
    """Architectural precast concrete & hospital ceramic tile courses (zero black lines)."""
    for y in range(y0, y1 + 1):
        course = y // 8
        dy = y % 8
        stagger = 8 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            gx = x + gx_off
            n = _hnoise(gx, y, 19)
            vjoint = ((gx + stagger) % 16) == 7
            if y == 0:
                c = C("concrete", 3)
            elif y == cv.h - 1:
                c = C("concrete", 2)
            elif dy == 0:
                c = C("concrete", 3)
            elif dy == 1:
                c = C("white", 5) if not vjoint else C("concrete", 4)
            elif vjoint:
                c = C("concrete", 3)
            else:
                if n % 13 == 0:
                    c = C("concrete", 4)
                elif n % 7 == 0:
                    c = C("coolwhite", 5)
                else:
                    c = C("coolwhite", 4)
            cv.p(x, y, c)


def _fill_redbrick_facade(cv: Canvas, x0: int, y0: int, x1: int, y1: int, gx_off: int = 0) -> None:
    """Staggered running-bond Korean school red-brick with warm cream mortar (zero black lines)."""
    for y in range(y0, y1 + 1):
        course = y // 4
        dy = y % 4
        stagger = 4 if (course % 2 == 1) else 0
        for x in range(x0, x1 + 1):
            gx = x + gx_off
            sx = (gx + stagger) % 8
            b_idx = (gx + stagger) // 8
            bn = _hnoise(b_idx, course, 91)
            pn = _hnoise(gx, y, 97)
            if dy == 0:
                # Soft warm mortar + subtle top brick highlight
                c = C("kinari", 3) if sx != 0 else C("kinari", 4)
            elif sx == 0:
                # Vertical running-bond mortar joint
                c = C("kinari", 3) if dy == 1 else C("brick", 5)
            elif dy == 3:
                c = C("brick", 2) if bn % 5 == 0 else C("brick", 3)
            else:
                if bn % 7 == 0:
                    base = C("maple", 4) if dy == 1 else C("maple", 3)
                elif bn % 4 == 0:
                    base = C("brick", 5) if dy == 1 else C("brick", 4)
                elif bn % 3 == 0:
                    base = C("brick", 3)
                else:
                    base = C("brick", 4)
                if pn % 11 == 0 and dy == 1:
                    base = C("brick", 5)
                c = base
            cv.p(x, y, c)


def _draw_glazing_pane(cv: Canvas, x0: int, y0: int, x1: int, y1: int, seed: int = 0) -> None:
    """Cool cyan-tinted hospital/office reflective glass pane."""
    w = max(1, x1 - x0 + 1)
    h = max(1, y1 - y0 + 1)
    for y in range(y0, y1 + 1):
        ry = (y - y0) / max(1, h - 1)
        for x in range(x0, x1 + 1):
            rx = (x - x0) / max(1, w - 1)
            diag = (x - x0) + (y - y0)
            band = (diag + (seed % 5)) % 13
            if band in (3, 4):
                c = C("glass", 6) if ry < 0.45 else C("glass", 5)
            elif band == 5:
                c = C("teal", 4)
            elif ry < 0.25:
                c = C("glass", 1)
            elif ry < 0.60:
                c = C("glass", 2) if rx < 0.5 else C("glass", 3)
            else:
                c = C("teal", 2) if (x + y) % 2 == 0 else C("glass", 3)
            cv.p(x, y, c)


def _draw_emerald_cross(cv: Canvas, cx: int, cy: int, arm_rx: int, arm_ry: int, thick: int = 1) -> None:
    """Crisp Mode-1 Emerald Medical Cross (green[3..5]/teal[4], strictly ZERO red)."""
    for y in range(cy - arm_ry, cy + arm_ry + 1):
        for x in range(cx - arm_rx, cx + arm_rx + 1):
            in_h = abs(y - cy) <= thick
            in_v = abs(x - cx) <= thick
            if not (in_h or in_v):
                continue
            if y == cy - arm_ry or (in_h and y == cy - thick and abs(x - cx) > thick):
                cv.p(x, y, C("green", 5))
            elif y == cy + arm_ry or x == cx + arm_rx:
                cv.p(x, y, C("green", 3))
            elif x == cx and y == cy - 1:
                cv.p(x, y, C("white", 6))
            else:
                cv.p(x, y, C("green", 4) if (x + y) % 2 == 0 else C("teal", 4))


def _draw_sandbag_cluster(cv: Canvas, x0: int, y0: int, w: int, rows: int = 2) -> None:
    """Stacked quarantine sandbags in straw/yellow/earth tones."""
    bag_w = max(5, w // 2)
    for r in range(rows):
        by0 = y0 + r * 4
        by1 = by0 + 3
        stagger = 2 if (r % 2 == 1) else 0
        for bx in range(x0 + stagger, x0 + w - 2, bag_w):
            bx1 = min(x0 + w - 1, bx + bag_w - 1)
            if bx1 - bx < 3:
                continue
            cv.rect(bx, by0, bx1, by1, C("straw", 3))
            cv.hline(bx + 1, bx1 - 1, by0, C("yellow", 4))
            cv.hline(bx + 1, bx1 - 1, by0 + 1, C("straw", 4))
            cv.hline(bx, bx1, by1, C("earth", 1))
            cv.p(bx, by0, C("straw", 2))
            cv.p(bx1, by0, C("straw", 2))


# ==============================================================================
# PART 1: Modular Kit Generators (~29 Parts in `parts/`)
# ==============================================================================
def build_roof_urethane_parts() -> dict[str, Canvas]:
    """1. 3/4 Korean green waterproof urethane flat roof deck + concrete parapet coping."""
    parts: dict[str, Canvas] = {}
    specs = [
        ("roof_urethane_l.png", 32, "left"),
        ("roof_urethane_mA.png", 16, "midA"),
        ("roof_urethane_mB.png", 16, "midB"),
        ("roof_urethane_r.png", 32, "right"),
    ]
    for fname, w, kind in specs:
        cv = Canvas(w, 48)
        gx_base = 0 if kind == "left" else (32 if kind == "midA" else (48 if kind == "midB" else 64))

        # Fill entire interior with urethane deck first
        for y in range(0, 48):
            for x in range(w):
                cv.p(x, y, _shade_urethane_deck_pixel(gx_base + x, y))

        # North 4px concrete parapet coping (y=0..4) + inner 3/4 drop wall (y=5..8) + cast shadow (y=9..10)
        cv.hline(0, w - 1, 0, C("concrete", 2))
        cv.hline(0, w - 1, 1, C("white", 6))
        cv.rect(0, 2, w - 1, 3, C("coolwhite", 5))
        cv.hline(0, w - 1, 4, C("concrete", 4))
        for x in range(w):
            if (gx_base + x) % 16 == 8:
                cv.vline(x, 1, 4, C("concrete", 4))
        # Inner south-facing vertical parapet wall (makes 3/4 top-down unmistakable!)
        cv.rect(0, 5, w - 1, 7, C("concrete", 3))
        for x in range(w):
            if (gx_base + x) % 12 == 4:
                cv.p(x, 6, C("concrete", 2))
        cv.hline(0, w - 1, 8, C("steel", 3))
        cv.hline(0, w - 1, 9, C("midori", 1))
        cv.hline(0, w - 1, 10, C("green", 1))

        # South 4px concrete parapet rim (y=39..43) + overhanging cornice fascia (y=44..47)
        cv.hline(0, w - 1, 39, C("midori", 2))
        cv.hline(0, w - 1, 40, C("white", 6))
        cv.rect(0, 41, w - 1, 42, C("coolwhite", 5))
        cv.hline(0, w - 1, 43, C("concrete", 4))
        for x in range(w):
            if (gx_base + x) % 16 == 8:
                cv.vline(x, 40, 43, C("concrete", 4))
        cv.hline(0, w - 1, 44, C("coolwhite", 4))
        cv.hline(0, w - 1, 45, C("teal", 3))
        cv.hline(0, w - 1, 46, C("concrete", 2))
        cv.hline(0, w - 1, 47, C("concrete", 1))

        if kind == "left":
            # West 4px concrete parapet coping + inner east-facing bevel & shadow
            cv.vline(0, 0, 47, C("concrete", 2))
            cv.vline(1, 1, 43, C("white", 6))
            cv.rect(2, 1, 4, 43, C("coolwhite", 5))
            cv.vline(5, 5, 39, C("concrete", 3))
            cv.vline(6, 5, 39, C("concrete", 2))
            cv.vline(7, 9, 39, C("midori", 1))
            for y in (16, 32):
                cv.hline(1, 4, y, C("concrete", 4))
            # Corner rainwater scupper drain grate
            cv.rect(9, 35, 13, 38, C("steel", 2))
            cv.hline(10, 12, 36, C("steel", 4))
            cv.hline(10, 12, 37, C("midori", 1))

        elif kind == "right":
            # East 4px concrete parapet coping + exterior right silhouette (concrete[0])
            cv.vline(w - 7, 5, 39, C("coolwhite", 5))
            cv.rect(w - 6, 1, w - 2, 43, C("coolwhite", 4))
            cv.vline(w - 2, 1, 46, C("concrete", 2))
            cv.vline(w - 1, 0, 47, C("concrete", 0))
            for y in (16, 32):
                cv.hline(w - 6, w - 2, y, C("concrete", 3))
            # East corner scupper drain
            cv.rect(w - 13, 35, w - 9, 38, C("steel", 2))
            cv.hline(w - 12, w - 10, 36, C("steel", 4))

        elif kind == "midB":
            # Rooftop galvanized HVAC exhaust hood + pipe & floor drain detail
            cv.rect(3, 27, 13, 29, C("midori", 1))
            cv.rect(2, 15, 12, 27, C("steel", 2))
            cv.rect(3, 16, 11, 19, C("coolwhite", 5))
            cv.hline(3, 11, 16, C("white", 6))
            cv.rect(3, 20, 11, 26, C("steel", 4))
            for ly in (21, 23, 25):
                cv.hline(4, 10, ly, C("steel", 2))
            cv.vline(12, 15, 27, C("steel", 1))
            # Drain grate
            cv.rect(5, 34, 10, 37, C("steel", 2))
            cv.hline(6, 9, 35, C("steel", 5))
            cv.hline(6, 9, 36, C("midori", 1))

        parts[fname] = cv
    return parts


def build_roof_slate_parts() -> dict[str, Canvas]:
    """2. Pitched slate-grey wing roof (`gable_front` + `slope` + `^` valley join, 4 tiles = 64px wide)."""
    parts: dict[str, Canvas] = {}

    # 2a. roof_slate_slope_4w.png (4x1 = 64x16): North-South pitched slate wing slope
    slope = Canvas(64, 16)
    for y in range(16):
        for x in range(64):
            if x == 0:
                slope.p(x, y, C("concrete", 3))
            elif x == 1:
                slope.p(x, y, C("coolwhite", 5))
            elif x <= 30:
                slope.p(x, y, _shade_slate_slope_pixel(x, y, "west"))
            elif x == 31:
                slope.p(x, y, C("white", 5) if y % 4 != 0 else C("rooftile", 5))
            elif x == 32:
                slope.p(x, y, C("rooftile", 5) if y % 4 != 0 else C("rooftile", 3))
            elif x <= 61:
                slope.p(x, y, _shade_slate_slope_pixel(x, y, "east"))
            elif x == 62:
                slope.p(x, y, C("concrete", 2))
            else:
                slope.p(x, y, C("rooftile", 0))
    parts["roof_slate_slope_4w.png"] = slope

    # 2b. roof_slate_valley_4w.png (4x2 = 64x32): `^` valley join into main roof
    # Transparent outside the `^` saddle so the main wing roof deck shows cleanly behind!
    valley = Canvas(64, 32)
    for y in range(32):
        # At y=2 apex spans x=30..33; at y=31 spans full x=0..63
        spread = int(round((y - 1) * 31.0 / 30.0)) if y >= 1 else -1
        if spread < 0:
            continue
        xl = max(0, 31 - spread)
        xr = min(63, 32 + spread)
        for x in range(xl, xr + 1):
            d_edge = min(x - xl, xr - x)
            if d_edge == 0:
                valley.p(x, y, C("concrete", 3) if x < 32 else C("concrete", 2))
            elif d_edge == 1:
                valley.p(x, y, C("white", 5) if x < 32 else C("coolwhite", 4))
            elif d_edge == 2:
                valley.p(x, y, C("steel", 4) if x < 32 else C("steel", 3))
            elif x == 31:
                valley.p(x, y, C("white", 5) if y % 4 != 0 else C("rooftile", 5))
            elif x == 32:
                valley.p(x, y, C("rooftile", 5) if y % 4 != 0 else C("rooftile", 3))
            elif x < 31:
                valley.p(x, y, _shade_slate_slope_pixel(x, y, "west"))
            else:
                valley.p(x, y, _shade_slate_slope_pixel(x, y, "east"))
        if y == 31:
            valley.p(0, 31, C("concrete", 3))
            valley.p(1, 31, C("coolwhite", 5))
            valley.p(62, 31, C("concrete", 2))
            valley.p(63, 31, C("rooftile", 0))
    parts["roof_slate_valley_4w.png"] = valley

    # 2c. roof_slate_gable_front_4w.png (4x2 = 64x32): Front triangular pediment + receding N-S ridge
    gable = Canvas(64, 32)
    for y in range(32):
        for x in range(64):
            # Receding slate slopes fill the top corners; front gable `^` rises from (0,27) to (31.5,5)
            dx_center = abs(x - 31.5)
            rake_y = 5.0 + (dx_center / 31.5) * 22.0
            if y < rake_y - 2.2:
                if x == 0:
                    gable.p(x, y, C("concrete", 3))
                elif x == 1:
                    gable.p(x, y, C("coolwhite", 5))
                elif x <= 30:
                    gable.p(x, y, _shade_slate_slope_pixel(x, y, "west"))
                elif x == 31:
                    gable.p(x, y, C("white", 5))
                elif x == 32:
                    gable.p(x, y, C("rooftile", 5))
                elif x <= 61:
                    gable.p(x, y, _shade_slate_slope_pixel(x, y, "east"))
                elif x == 62:
                    gable.p(x, y, C("concrete", 2))
                else:
                    gable.p(x, y, C("rooftile", 0))
            elif y < rake_y - 1.0:
                gable.p(x, y, C("white", 6) if x < 32 else C("coolwhite", 5))
            elif y < rake_y + 1.0:
                gable.p(x, y, C("cream", 5) if x < 32 else C("cream", 4))
            elif y < rake_y + 2.0:
                gable.p(x, y, C("brick", 2) if 4 <= x <= 59 else C("concrete", 2))
            else:
                # Red-brick pediment tympanum
                _fill_redbrick_facade(gable, x, y, x, y)

    # Pediment horizontal base cornice (y=28..31) + circular louver vent
    gable.hline(0, 63, 28, C("white", 6))
    gable.hline(0, 63, 29, C("cream", 5))
    gable.hline(0, 63, 30, C("concrete", 3))
    gable.hline(0, 63, 31, C("concrete", 2))
    gable.vline(0, 27, 31, C("concrete", 3))
    gable.vline(63, 27, 31, C("rooftile", 0))

    # Circular attic louver vent at (31.5, 19)
    for y in range(13, 26):
        for x in range(25, 39):
            d = math.hypot(x - 31.5, y - 19.0)
            if 4.6 <= d <= 6.0:
                gable.p(x, y, C("cream", 6) if y < 19 else C("cream", 3))
            elif d < 4.6:
                gable.p(x, y, C("steel", 4) if y % 2 == 0 else C("steel", 2))

    parts["roof_slate_gable_front_4w.png"] = gable
    return parts


def _paint_granite_1f_dado(cv: Canvas, x0: int, x1: int, *, right_edge: bool = False) -> None:
    """Heavy Korean dark-granite 1F base plinth dado (`y=24..31`, `botLum <= 48.0`!) for grounded P8 compliance."""
    cv.hline(x0, x1, 24, C("stone", 5))
    for y in range(25, 29):
        for x in range(x0, x1 + 1):
            joint = (x % 8 == 0) and (x0 < x < x1)
            cv.p(x, y, C("stone", 2) if joint else (C("stone", 3) if y < 28 else C("stone", 2)))
    cv.hline(x0, x1, 29, C("stone", 2))
    cv.hline(x0, x1, 30, C("stone", 1))
    cv.hline(x0, x1, 31, C("stone", 0))
    if right_edge:
        cv.vline(x1, 24, 31, C("stone", 0))


def build_wall_concrete_parts() -> dict[str, Canvas]:
    """3. Precast concrete & hospital tile facade (`1x2` = `16x32` each) + grounded `1f` plinth variants."""
    parts: dict[str, Canvas] = {}
    for is_1f in (False, True):
        prefix = "wall_concrete_1f" if is_1f else "wall_concrete"
        for suffix, kind, gx_off in [
            ("l.png", "left", 0),
            ("mA.png", "midA", 16),
            ("mB.png", "midB", 32),
            ("r.png", "right", 48),
        ]:
            fname = f"{prefix}_{suffix}"
            cv = Canvas(16, 32)
            _fill_concrete_facade(cv, 0, 0, 15, 31, gx_off=gx_off)

            if kind == "left":
                cv.vline(0, 0, 31, C("concrete", 2))
                cv.vline(1, 0, 31, C("white", 6))
                cv.rect(2, 0, 4, 31, C("coolwhite", 5))
                cv.vline(5, 0, 31, C("concrete", 3))
                for y in (0, 8, 16, 24):
                    cv.hline(1, 4, y, C("concrete", 4))
                    cv.hline(1, 4, y + 1, C("white", 6))
            elif kind == "right":
                cv.vline(10, 0, 31, C("concrete", 3))
                cv.rect(11, 0, 13, 31, C("concrete", 4))
                cv.vline(14, 0, 31, C("concrete", 2))
                cv.vline(15, 0, 31, C("concrete", 0))
                for y in (0, 8, 16, 24):
                    cv.hline(11, 14, y, C("concrete", 2))
                    cv.hline(11, 13, y + 1, C("coolwhite", 4))
            elif kind == "midB":
                for y in range(0, 32):
                    if _hnoise(9, y, 41) % 3 == 0:
                        cv.p(9, y, C("concrete", 3))
                    if y >= 20 and _hnoise(8, y, 43) % 2 == 0:
                        cv.p(8, y, C("moss", 3))
                cv.vline(11, 0, 31, C("steel", 5))
                cv.vline(12, 0, 31, C("steel", 4))
                cv.vline(13, 0, 31, C("steel", 2))
                for by in (6, 18):
                    cv.hline(10, 14, by, C("steel", 3))
                    cv.p(10, by, C("steel", 5))

            if is_1f:
                _paint_granite_1f_dado(cv, 0, 15, right_edge=(kind == "right"))
                if kind == "midB":
                    cv.vline(11, 24, 30, C("steel", 4))
                    cv.vline(12, 24, 30, C("steel", 3))
                    cv.vline(13, 24, 30, C("steel", 1))

            parts[fname] = cv
    return parts


def build_wall_redbrick_parts() -> dict[str, Canvas]:
    """4. Korean school/civic red-brick + cream concrete pilaster/quoin wall (`16x32` each) + grounded `1f` plinth variants."""
    parts: dict[str, Canvas] = {}
    for is_1f in (False, True):
        prefix = "wall_redbrick_1f" if is_1f else "wall_redbrick"
        for suffix, kind, gx_off in [
            ("l.png", "left", 0),
            ("wall_skip", "none", 0),
        ]:
            pass
        for suffix, kind, gx_off in [
            ("l.png", "left", 0),
            ("mA.png", "midA", 16),
            ("mB.png", "midB", 32),
            ("r.png", "right", 48),
        ]:
            fname = f"{prefix}_{suffix}"
            cv = Canvas(16, 32)
            _fill_redbrick_facade(cv, 0, 0, 15, 31, gx_off=gx_off)

            if kind == "left":
                cv.vline(0, 0, 31, C("stone", 2))
                for block in range(8):
                    by0 = block * 4
                    by1 = by0 + 3
                    bw = 6 if (block % 2 == 0) else 4
                    cv.rect(1, by0, bw, by1, C("cream", 5))
                    cv.hline(1, bw, by0, C("white", 6))
                    cv.vline(1, by0, by1, C("white", 6))
                    cv.hline(1, bw, by1, C("cream", 3))
                    cv.vline(bw + 1, by0, by1, C("brick", 2))
            elif kind == "right":
                for block in range(8):
                    by0 = block * 4
                    by1 = by0 + 3
                    bw = 6 if (block % 2 == 0) else 4
                    x0 = 15 - bw
                    cv.vline(x0 - 1, by0, by1, C("cream", 5))
                    cv.rect(x0, by0, 14, by1, C("cream", 4))
                    cv.hline(x0, 14, by0, C("cream", 5))
                    cv.hline(x0, 14, by1, C("cream", 2))
                    cv.vline(14, by0, by1, C("stone", 2))
                cv.vline(15, 0, 31, C("stone", 0))
            elif kind == "midB":
                cv.vline(5, 0, 31, C("brick", 2))
                cv.vline(6, 0, 31, C("white", 5))
                cv.rect(7, 0, 9, 31, C("cream", 4))
                cv.vline(10, 0, 31, C("cream", 2))
                cv.rect(11, 18, 14, 22, C("steel", 2))
                cv.hline(12, 13, 19, C("steel", 4))
                cv.hline(12, 13, 21, C("steel", 4))

            if is_1f:
                _paint_granite_1f_dado(cv, 0, 15, right_edge=(kind == "right"))

            parts[fname] = cv
    return parts


def build_band_cornice_parts() -> dict[str, Canvas]:
    """5. Crisp concrete floor-slab stringcourse ledge (`1x1` = `16x16` each)."""
    parts: dict[str, Canvas] = {}
    for fname, kind in [
        ("band_cornice_l.png", "left"),
        ("band_cornice_m.png", "mid"),
        ("band_cornice_r.png", "right"),
    ]:
        cv = Canvas(16, 16)
        # Upper sill apron (y=0..2)
        cv.hline(0, 15, 0, C("concrete", 3))
        cv.hline(0, 15, 1, C("coolwhite", 4))
        cv.hline(0, 15, 2, C("concrete", 3))
        # Sunlit projecting concrete slab ledge (y=3..9)
        cv.hline(0, 15, 3, C("white", 6))
        cv.hline(0, 15, 4, C("coolwhite", 5))
        cv.rect(0, 5, 15, 8, C("cream", 5))
        cv.hline(0, 15, 6, C("teal", 3))
        cv.hline(0, 15, 7, C("concrete", 4))
        cv.hline(0, 15, 9, C("concrete", 3))
        # Drip moulding + underside cast shadow (y=10..15)
        cv.hline(0, 15, 10, C("concrete", 2))
        cv.hline(0, 15, 11, C("concrete", 1))
        cv.rect(0, 12, 15, 13, C("concrete", 2))
        cv.rect(0, 14, 15, 15, C("concrete", 3))

        for x in (7, 15):
            cv.vline(x, 4, 9, C("concrete", 3))

        if kind == "left":
            cv.vline(0, 0, 15, C("concrete", 2))
            cv.vline(1, 3, 9, C("white", 6))
        elif kind == "right":
            cv.vline(14, 3, 10, C("concrete", 2))
            cv.vline(15, 0, 15, C("concrete", 0))

        parts[fname] = cv
    return parts


def build_window_parts() -> dict[str, Canvas]:
    """6. `win_curtain_bay.png` (32x32) & `win_classroom_boarded.png` (32x32)."""
    parts: dict[str, Canvas] = {}

    # 6a. win_curtain_bay.png (2x2 = 32x32): wide hospital/office cyan-tinted glass bay
    wcb = Canvas(32, 32)
    _fill_concrete_facade(wcb, 0, 0, 31, 31, gx_off=16)
    # Brushed-aluminum curtain bay surround (x=2..29, y=2..28) — zero black grid!
    wcb.rect(2, 2, 29, 28, C("steel", 3))
    wcb.hline(2, 29, 2, C("concrete", 2))
    wcb.hline(3, 28, 3, C("steel", 5))
    wcb.vline(3, 3, 27, C("steel", 5))
    wcb.vline(28, 3, 27, C("steel", 2))
    # 3 vertical panes + transom at y=10
    pane_xs = [(4, 10), (12, 19), (21, 27)]
    for idx, (px0, px1) in enumerate(pane_xs):
        _draw_glazing_pane(wcb, px0, 4, px1, 9, seed=idx * 3 + 1)
        _draw_glazing_pane(wcb, px0, 11, px1, 26, seed=idx * 5 + 2)
    # Silver aluminum mullions & transom
    wcb.hline(3, 28, 10, C("steel", 5))
    for mx in (11, 20):
        wcb.vline(mx, 4, 27, C("steel", 5))
    # Subtle pale-emerald medical monitor glow + crisp blinds silhouette (no repetitive X-tape!)
    wcb.rect(14, 22, 17, 25, C("teal", 4))
    wcb.hline(15, 16, 23, C("teal", 5))
    wcb.hline(22, 26, 6, C("coolwhite", 4))
    wcb.hline(22, 26, 8, C("steel", 4))
    # Projecting stone sill (y=28..31)
    wcb.hline(1, 30, 28, C("white", 6))
    wcb.hline(1, 30, 29, C("coolwhite", 5))
    wcb.hline(2, 29, 30, C("concrete", 2))
    parts["win_curtain_bay.png"] = wcb

    # 6b. win_classroom_boarded.png (2x2 = 32x32): school mullioned window w/ survivor light & planks
    wcl = Canvas(32, 32)
    _fill_redbrick_facade(wcl, 0, 0, 31, 31, gx_off=16)
    # Cream precast concrete lintel & architrave surround so it stamps cleanly on brick OR concrete
    wcl.rect(2, 1, 29, 4, C("cream", 5))
    wcl.hline(2, 29, 1, C("white", 6))
    wcl.hline(2, 29, 4, C("cream", 3))
    wcl.rect(3, 5, 28, 27, C("steel", 3))
    wcl.frame(3, 5, 28, 27, C("steel", 5))
    # Left 2 panes (x=4..15): warm candle/lantern survivor light inside classroom
    for y in range(6, 27):
        for x in range(4, 15):
            dist = math.hypot(x - 9.5, y - 18.0)
            if dist < 3.2:
                wcl.p(x, y, C("cha", 7))
            elif dist < 6.0:
                wcl.p(x, y, C("cha", 6) if (x + y) % 2 == 0 else C("yellow", 4))
            elif y < 12:
                wcl.p(x, y, C("wood", 3))
            else:
                wcl.p(x, y, C("cha", 4))
    # Right 2 panes (x=17..27): cool night classroom glass
    _draw_glazing_pane(wcl, 17, 6, 27, 13, seed=7)
    _draw_glazing_pane(wcl, 17, 15, 27, 26, seed=11)
    # Mullions (4-pane Korean sliding classroom window)
    wcl.hline(4, 27, 14, C("steel", 5))
    wcl.vline(15, 6, 26, C("steel", 5))
    wcl.vline(16, 6, 26, C("steel", 3))
    wcl.vline(9, 6, 26, C("steel", 4))
    wcl.vline(22, 6, 26, C("steel", 4))
    # Partial nailed wooden planks across lower/right panes
    for py0, py1, slope_dir in [(18, 20, 1), (23, 25, -1)]:
        for x in range(13, 29):
            yy = py0 + ((x - 13) * slope_dir) // 7
            wcl.p(x, yy, C("cedar", 5))
            wcl.p(x, yy + 1, C("cedar", 3))
            wcl.p(x, yy + 2, C("wood", 2))
        wcl.p(14, py0 + 1, C("steel", 6))
        wcl.p(27, py0 + (2 * slope_dir) + 1, C("steel", 6))
    # Tiny yellow quarantine talisman strip on center mullion (zero text)
    wcl.rect(15, 8, 16, 12, C("yellow", 5))
    wcl.p(15, 9, C("red", 3))
    wcl.p(16, 11, C("red", 3))
    # Projecting cream concrete window sill (y=28..30)
    wcl.hline(1, 30, 28, C("white", 6))
    wcl.hline(1, 30, 29, C("cream", 5))
    wcl.hline(2, 29, 30, C("brick", 2))
    parts["win_classroom_boarded.png"] = wcl

    # 6c/6d. 1F Grounded Window Variants (`win_curtain_1f.png` & `win_classroom_1f.png` with continuous dark-granite dado `y=24..31`!)
    wcb_1f = Canvas(32, 32)
    for y in range(24):
        for x in range(32):
            wcb_1f.p(x, y, wcb.get(x, min(27, y)))
    wcb_1f.hline(1, 30, 23, C("white", 6))
    _paint_granite_1f_dado(wcb_1f, 0, 31)
    parts["win_curtain_1f.png"] = wcb_1f

    wcl_1f = Canvas(32, 32)
    for y in range(24):
        for x in range(32):
            wcl_1f.p(x, y, wcl.get(x, min(27, y)))
    wcl_1f.hline(1, 30, 23, C("white", 6))
    _paint_granite_1f_dado(wcl_1f, 0, 31)
    parts["win_classroom_1f.png"] = wcl_1f

    return parts


def build_monumental_portals_and_connectors() -> dict[str, Canvas]:
    """7. Monumental Grand Portals, Skybridge, Piloti, Granite Terrace, and Rooftop Crowns."""
    parts: dict[str, Canvas] = {}

    # ------------------------------------------------------------------
    # 7a. portal_atrium_revolving.png (4x3 = 64x48)
    #     Towering 2-Storey Hospital/HQ Glass Atrium (44x40px glazed bay!) +
    #     Mode-1 Emerald Cross & ECG Wave fascia + sandbag flank
    # ------------------------------------------------------------------
    atrium = Canvas(64, 48)
    _fill_concrete_facade(atrium, 0, 0, 63, 47)
    # Flanking monumental concrete piers (x=0..9 and x=54..63)
    for px0, px1, lit_left in [(0, 9, True), (54, 63, False)]:
        atrium.rect(px0, 0, px1, 46, C("coolwhite", 4 if lit_left else 3))
        atrium.vline(px0 + (1 if lit_left else 0), 0, 46, C("white", 5))
        atrium.vline(px1, 0, 46, C("concrete", 2))
        for gy in (8, 18, 28, 38):
            atrium.hline(px0 + 1, px1 - 1, gy, C("concrete", 3))

    # Mode-1 Text-Free Hospital Emerald Cross + ECG Waveform Fascia (x=6..57, y=0..9)
    atrium.rect(6, 0, 57, 9, C("steel", 1))
    atrium.frame(6, 0, 57, 9, C("steel", 5))
    atrium.rect(8, 2, 55, 7, C("teal", 0))
    # Crisp Emerald Cross at (14, 4) — ZERO red!
    _draw_emerald_cross(atrium, 14, 4, arm_rx=3, arm_ry=2, thick=1)
    # Luminous ECG waveform across x=21..53
    ecg_pts = {
        28: 3, 29: 2, 30: 5, 31: 7, 32: 2, 33: 1, 34: 6, 35: 4,
        43: 3, 44: 2, 45: 6, 46: 2, 47: 4,
    }
    for x in range(21, 54):
        yy = ecg_pts.get(x, 5)
        atrium.p(x, yy, C("white", 6) if yy <= 2 else C("teal", 5))
        if yy + 1 <= 7:
            atrium.p(x, yy + 1, C("green", 3))

    # Towering 44x37px Glazed Curtain Atrium Bay (x=10..53, y=10..46)
    atrium.rect(10, 10, 53, 46, C("steel", 5))
    # Upper 2F lobby curtain glass (y=11..26) with mezzanine & cyan chandelier glow
    for idx, (gx0, gx1) in enumerate([(11, 20), (22, 31), (33, 41), (43, 52)]):
        _draw_glazing_pane(atrium, gx0, 11, gx1, 26, seed=idx * 4 + 3)
    # Interior mezzanine slab & glowing lobby pendant visible behind glass
    atrium.hline(12, 51, 20, C("teal", 3))
    atrium.rect(28, 13, 35, 15, C("glass", 6))
    atrium.hline(30, 33, 14, C("white", 6))

    # Projecting stainless canopy transom over revolving portal (x=8..55, y=27..29)
    atrium.hline(8, 55, 27, C("white", 6))
    atrium.hline(8, 55, 28, C("steel", 5))
    atrium.hline(9, 54, 29, C("steel", 2))

    # Grand Circular Revolving / Automatic Double Portal (x=11..52, y=30..45)
    _draw_glazing_pane(atrium, 11, 30, 18, 45, seed=9)
    _draw_glazing_pane(atrium, 45, 30, 52, 45, seed=12)
    # Curved stainless drum & dark walkable hospital lobby interior (ramp[0] allowed inside doorway!)
    atrium.rect(19, 30, 44, 45, C("steel", 4))
    atrium.rect(21, 31, 26, 45, C("glass", 4))
    atrium.rect(37, 31, 42, 45, C("glass", 4))
    atrium.vline(23, 31, 44, C("glass", 6))
    atrium.vline(40, 31, 44, C("glass", 6))
    # Deep open portal interior (x=27..36, y=31..45)
    atrium.rect(27, 31, 36, 45, C("ink", 0))
    atrium.vline(31, 31, 45, C("steel", 5))
    atrium.vline(32, 31, 45, C("white", 6))
    atrium.hline(21, 42, 38, C("green", 4))  # Emerald automatic-door safety band

    # Flanking quarantine sandbag clusters + dark-granite grounded plinth & threshold step (`botLum <= 55`!)
    _paint_granite_1f_dado(atrium, 0, 9)
    _paint_granite_1f_dado(atrium, 54, 63, right_edge=True)
    _draw_sandbag_cluster(atrium, 1, 38, 13, rows=2)
    _draw_sandbag_cluster(atrium, 50, 38, 13, rows=2)
    atrium.hline(14, 49, 45, C("stone", 4))
    atrium.hline(0, 63, 46, C("stone", 2))
    atrium.hline(0, 63, 47, C("stone", 0))
    parts["portal_atrium_revolving.png"] = atrium

    # ------------------------------------------------------------------
    # 7b. portal_er_drive_canopy.png (5x3 = 80x48)
    #     Projecting Cantilevered ER Ambulance Drop-Off Canopy (3/4 top surface visible!)
    #     + twin hazard-chevron pillars + amber/blue beacons + wide glowing ER double doors
    # ------------------------------------------------------------------
    er = Canvas(80, 48)
    # Rear 1F hospital wall spans y=0..31 across x=0..79 (aligns with 1F annex wall),
    # while y=32..47 is transparent on sides/center except the twin forward canopy pillars!
    _fill_concrete_facade(er, 0, 0, 79, 31)

    # 3/4 Cantilevered Canopy Roof Deck (x=2..77, y=0..18 — broad 19px top surface!)
    er.rect(2, 0, 77, 18, C("concrete", 3))
    er.hline(2, 77, 0, C("concrete", 2))
    er.hline(3, 76, 1, C("white", 6))
    er.rect(3, 2, 76, 3, C("coolwhite", 5))
    er.vline(3, 1, 17, C("white", 6))
    er.vline(76, 1, 17, C("concrete", 2))
    er.vline(77, 0, 23, C("steel", 0))
    for y in range(4, 17):
        for x in range(4, 76):
            rib = (x % 10) == 0
            if y == 4:
                er.p(x, y, C("concrete", 2))
            elif rib:
                er.p(x, y, C("teal", 3))
            else:
                er.p(x, y, C("concrete", 4) if _hnoise(x, y, 61) % 4 != 0 else C("coolwhite", 4))

    # Wire-glass skylight dome in center of canopy deck (x=24..55, y=5..13)
    er.rect(24, 5, 55, 13, C("steel", 2))
    er.frame(24, 5, 55, 13, C("steel", 5))
    for y in range(6, 13):
        for x in range(25, 55):
            if (x - 25) % 6 == 0:
                er.p(x, y, C("steel", 5))
            elif y == 8:
                er.p(x, y, C("white", 6))
            else:
                er.p(x, y, C("glass", 5 if y < 9 else 4))

    # Twin emergency beacons on canopy front corners (blue on left, amber on right — NO red cross!)
    # Left Blue Strobe (x=9..14, y=12..17)
    er.rect(9, 15, 14, 17, C("steel", 2))
    er.rect(10, 12, 13, 15, C("blue", 4))
    er.rect(11, 12, 12, 14, C("glass", 6))
    er.p(11, 13, C("white", 6))
    # Right Amber Strobe (x=65..70, y=12..17)
    er.rect(65, 15, 70, 17, C("steel", 2))
    er.rect(66, 12, 69, 15, C("aka", 6))
    er.rect(67, 12, 68, 14, C("cha", 7))
    er.p(67, 13, C("white", 6))

    # Thick Steel-and-Concrete Cantilevered Fascia (x=2..77, y=17..23) + Mode-1 Emerald Sign
    er.hline(2, 76, 17, C("white", 6))
    er.rect(2, 18, 76, 22, C("coolwhite", 4))
    er.hline(2, 76, 20, C("teal", 4))
    er.hline(2, 77, 23, C("steel", 1))
    # Mode-1 ER Signboard (x=26..53, y=17..23): Emerald Cross + Ambulance Chevron
    er.rect(26, 17, 53, 23, C("ink", 1))
    er.frame(26, 17, 53, 23, C("teal", 5))
    _draw_emerald_cross(er, 33, 20, arm_rx=3, arm_ry=2, thick=1)
    # Downward drop-off bay chevrons
    for ox in (41, 47):
        er.hline(ox, ox + 4, 19, C("white", 6))
        er.hline(ox + 1, ox + 3, 20, C("teal", 5))
        er.p(ox + 2, 21, C("green", 5))

    # Deep Under-Canopy Soffit + Wide Glowing ER Double Trauma Doors (x=12..67, y=24..31)
    er.rect(12, 24, 67, 31, C("concrete", 1))
    # Overhead LED bay downlights
    for lx in (18, 39, 59):
        er.hline(lx - 2, lx + 2, 24, C("white", 6))
        er.hline(lx - 3, lx + 3, 25, C("teal", 4))
    # Wide Glowing ER Double Doors (x=22..57, y=25..31)
    er.rect(22, 25, 57, 31, C("steel", 4))
    er.rect(24, 26, 35, 31, C("teal", 4))
    er.rect(44, 26, 55, 31, C("teal", 4))
    er.rect(26, 26, 31, 30, C("glass", 6))
    er.rect(48, 26, 53, 30, C("glass", 6))
    # Open center ER sliding doorway (x=36..43, y=26..31)
    er.rect(36, 26, 43, 31, C("ink", 0))
    er.vline(39, 26, 31, C("teal", 5))
    er.vline(40, 26, 31, C("white", 6))
    # Yellow bio-decon strip curtain accent on left side (x=14..20, y=25..31) + continuous 1F dark-granite dado on flanking rear walls!
    for sx in range(14, 21):
        er.vline(sx, 25, 31, C("yellow", 4) if sx % 2 == 0 else C("cha", 6))
    _paint_granite_1f_dado(er, 0, 11)
    _paint_granite_1f_dado(er, 68, 79, right_edge=True)
    er.hline(0, 79, 31, C("stone", 0))

    # Twin Forward Projecting Canopy Support Pillars (y=24..47, leaving driveway open between them!)
    for px0 in (5, 67):
        px1 = px0 + 7
        er.rect(px0, 24, px1, 46, C("concrete", 4))
        er.vline(px0, 24, 46, C("white", 5))
        er.vline(px1 - 1, 24, 46, C("concrete", 2))
        er.vline(px1, 24, 47, C("steel", 0))
        # Yellow & dark-steel diagonal hazard chevrons (y=34..44)
        for y in range(34, 45):
            for x in range(px0 + 1, px1):
                stripe = ((x - px0) + (y - 34)) % 6
                if stripe < 3:
                    er.p(x, y, C("cha", 7) if x < px0 + 4 else C("yellow", 4))
                else:
                    er.p(x, y, C("steel", 1))
        # Bolted steel baseplate at y=45..47
        er.rect(px0 - 1, 45, px1 + 1, 46, C("steel", 3))
        er.hline(px0 - 1, px1 + 1, 45, C("steel", 5))
        er.hline(px0 - 1, px1 + 1, 47, C("steel", 0))

    parts["portal_er_drive_canopy.png"] = er

    # ------------------------------------------------------------------
    # 7c. portal_bunker_blast_gate.png (4x3 = 64x48)
    #     Monumental Reinforced Steel Quarantine Blast-Shutter & Concrete Bunker Portal
    # ------------------------------------------------------------------
    bunker = Canvas(64, 48)
    _fill_concrete_facade(bunker, 0, 0, 63, 47)
    # Heavy splayed concrete bunker buttresses (x=0..11 and x=52..63)
    for y in range(48):
        splay = y // 12
        # Left buttress
        lx1 = 10 + min(2, splay)
        bunker.rect(0, y, lx1, y, C("stone", 4))
        bunker.p(1, y, C("white", 5))
        bunker.p(lx1, y, C("stone", 2))
        # Right buttress
        rx0 = 53 - min(2, splay)
        bunker.rect(rx0, y, 62, y, C("stone", 3))
        bunker.p(rx0, y, C("stone", 5))
        bunker.p(62, y, C("stone", 2))
        bunker.p(63, y, C("stone", 0))
    for ty in (8, 20, 32, 42):
        bunker.hline(1, 10, ty, C("stone", 2))
        bunker.hline(53, 62, ty, C("stone", 2))
        bunker.p(5, ty - 2, C("steel", 2))
        bunker.p(58, ty - 2, C("steel", 2))

    # Bunker Concrete Lintel + Twin Floodlights + Caution Stripe Header (x=11..52, y=0..12)
    bunker.rect(11, 0, 52, 8, C("concrete", 3))
    bunker.hline(11, 52, 1, C("coolwhite", 5))
    for fx0 in (14, 43):
        bunker.rect(fx0, 2, fx0 + 6, 6, C("steel", 2))
        bunker.rect(fx0 + 1, 3, fx0 + 5, 5, C("yellow", 5))
        bunker.hline(fx0 + 2, fx0 + 4, 4, C("white", 6))
    # Caution chevron header (y=9..12)
    for y in range(9, 13):
        for x in range(11, 53):
            if ((x + y) % 6) < 3:
                bunker.p(x, y, C("cha", 7) if y < 11 else C("yellow", 4))
            else:
                bunker.p(x, y, C("steel", 1))

    # Giant Ribbed Steel Blast Shutter (x=12..51, y=13..35) + Guide Tracks
    bunker.rect(12, 13, 14, 46, C("steel", 2))
    bunker.vline(13, 13, 46, C("steel", 4))
    bunker.rect(49, 13, 51, 46, C("steel", 2))
    bunker.vline(50, 13, 46, C("steel", 4))
    for y in range(13, 35):
        rib = (y - 13) % 4
        for x in range(15, 49):
            if rib == 0:
                c = C("steel", 5) if x < 38 else C("steel", 4)
            elif rib == 3:
                c = C("steel", 2)
            else:
                c = C("steel", 4) if x < 32 else C("steel", 3)
            bunker.p(x, y, c)
    bunker.vline(31, 13, 34, C("steel", 2))
    bunker.vline(32, 13, 34, C("steel", 5))

    # Central heavy steel locking wheel (cx=31.5, cy=23)
    for y in range(19, 28):
        for x in range(27, 37):
            d = math.hypot(x - 31.5, y - 23.0)
            if 3.0 <= d <= 4.3:
                bunker.p(x, y, C("steel", 6) if y < 23 else C("steel", 2))
            elif d < 1.6:
                bunker.p(x, y, C("cha", 6))

    # Yellow Shamanic Quarantine Talisman Seal (`부적 봉인`, pure pixel strips, zero text!)
    for tx0, ty0 in [(22, 24), (38, 23)]:
        bunker.rect(tx0, ty0, tx0 + 2, ty0 + 7, C("yellow", 5))
        bunker.hline(tx0, tx0 + 2, ty0 + 7, C("cha", 6))
        for ry in (ty0 + 1, ty0 + 3, ty0 + 5):
            bunker.p(tx0 + 1, ry, C("red", 3))
    bunker.line(16, 31, 47, 29, C("yellow", 4))

    # Partially raised blast shutter bottom bar (y=35..36) + deep dark bunker airlock doorway (y=37..45)
    bunker.hline(15, 48, 35, C("cha", 7))
    bunker.hline(15, 48, 36, C("steel", 1))
    bunker.rect(15, 37, 48, 45, C("ink", 0))
    # Eerie interior quarantine decon floor beacons inside doorway
    for lx in (19, 31, 43):
        bunker.hline(lx, lx + 2, 44, C("teal", 4))
    bunker.hline(12, 51, 46, C("steel", 4))
    bunker.hline(0, 63, 47, C("stone", 0))
    parts["portal_bunker_blast_gate.png"] = bunker

    # ------------------------------------------------------------------
    # 7d. portal_school_portico.png (4x2 = 64x32)
    #     Grand Korean High-School Granite-Columned Portico Double Entrance
    # ------------------------------------------------------------------
    sport = Canvas(64, 32)
    _fill_redbrick_facade(sport, 0, 0, 63, 27)
    # Cream concrete corner quoins matching wall_redbrick_l/r
    for block in range(7):
        by0 = block * 4
        by1 = min(27, by0 + 3)
        bw = 5 if block % 2 == 0 else 3
        sport.rect(0, by0, bw, by1, C("cream", 5))
        sport.vline(0, by0, by1, C("stone", 2))
        sport.vline(1, by0, by1, C("white", 6))
        sport.rect(63 - bw, by0, 62, by1, C("cream", 4))
        sport.vline(63, by0, by1, C("stone", 0))

    # Portico Granite Entablature Lintel (x=6..57, y=0..5)
    sport.rect(6, 0, 57, 5, C("cream", 5))
    sport.hline(6, 57, 0, C("white", 6))
    sport.hline(6, 57, 4, C("stone", 3))
    sport.hline(6, 57, 5, C("stone", 2))
    # Centered brass/emerald Mode-1 school emblem crest (x=28..35, y=1..4)
    sport.rect(28, 1, 35, 4, C("cha", 5))
    sport.rect(30, 1, 33, 3, C("green", 4))
    sport.hline(31, 32, 2, C("cha", 7))

    # Twin Fluted Granite Portico Columns (x=8..13 and x=50..55, y=6..26)
    for cx0 in (8, 50):
        sport.rect(cx0, 6, cx0 + 5, 26, C("cream", 5))
        sport.vline(cx0, 6, 26, C("white", 6))
        sport.vline(cx0 + 2, 7, 25, C("stone", 4))
        sport.vline(cx0 + 4, 7, 25, C("stone", 3))
        sport.vline(cx0 + 5, 6, 26, C("stone", 2))
        sport.hline(cx0 - 1, cx0 + 6, 6, C("white", 6))
        sport.hline(cx0 - 1, cx0 + 6, 26, C("stone", 4))

    # Grand Brass-Framed Double School Lobby Entrance (x=15..48, y=6..26)
    sport.rect(15, 6, 48, 26, C("cha", 4))
    sport.frame(15, 6, 48, 26, C("cha", 6))
    # Transom glass panes (y=7..11)
    _draw_glazing_pane(sport, 17, 7, 30, 11, seed=2)
    _draw_glazing_pane(sport, 33, 7, 46, 11, seed=6)
    sport.hline(16, 47, 12, C("cha", 6))
    # Sidelights + Open Center Lobby Doors (x=25..38) with warm survivor light inside
    _draw_glazing_pane(sport, 17, 13, 23, 25, seed=14)
    _draw_glazing_pane(sport, 40, 13, 46, 25, seed=18)
    sport.rect(25, 13, 38, 26, C("ink", 0))
    sport.rect(25, 13, 28, 26, C("cha", 5))
    sport.rect(35, 13, 38, 26, C("cha", 5))
    # Warm lantern glow from deep inside school lobby
    sport.rect(30, 16, 33, 24, C("cha", 4))
    sport.vline(31, 18, 23, C("cha", 6))

    # Wide 3-Step Grounded Dark-Granite Entrance Porch (`x=4..59, y=26..31`, `botLum <= 58`!)
    _paint_granite_1f_dado(sport, 0, 5)
    _paint_granite_1f_dado(sport, 58, 63, right_edge=True)
    sport.hline(6, 57, 26, C("white", 6))
    sport.hline(5, 58, 27, C("stone", 4))
    sport.hline(4, 59, 28, C("stone", 5))
    sport.hline(4, 59, 29, C("stone", 3))
    sport.hline(0, 63, 30, C("stone", 2))
    sport.hline(0, 63, 31, C("stone", 0))
    parts["portal_school_portico.png"] = sport

    # ------------------------------------------------------------------
    # 7e. skybridge_glass_2f.png (4x3 = 64x48)
    #     y=0..23: 3/4 roofed steel-and-glass enclosed 2F corridor bridge
    #     y=24..47 center: 100% TRANSPARENT walkable asphalt road underneath!
    # ------------------------------------------------------------------
    bridge = Canvas(64, 48)
    # 3/4 Skybridge Roof Deck (y=0..8)
    bridge.hline(0, 63, 0, C("steel", 2))
    bridge.hline(0, 63, 1, C("white", 6))
    for y in range(2, 7):
        for x in range(64):
            if x % 16 == 0:
                bridge.p(x, y, C("steel", 4))
            else:
                bridge.p(x, y, C("coolwhite", 5) if y <= 3 else C("coolwhite", 4))
    bridge.hline(0, 63, 7, C("white", 5))
    bridge.hline(0, 63, 8, C("teal", 4))

    # Enclosed Steel-and-Glass 2F Walkway (y=9..19)
    bridge.rect(0, 9, 63, 19, C("steel", 4))
    for idx in range(8):
        px0 = idx * 8 + 1
        px1 = px0 + 5
        _draw_glazing_pane(bridge, px0, 10, px1, 18, seed=idx * 3)
        # Interior ceiling LED strip + stainless safety handrail visible through glass
        bridge.hline(px0, px1, 10, C("glass", 6))
        bridge.hline(px0, px1, 15, C("steel", 5))

    # Structural Steel Box-Girder Deck & Soffit Shadow (y=20..23)
    bridge.hline(0, 63, 20, C("coolwhite", 5))
    bridge.hline(0, 63, 21, C("steel", 3))
    bridge.hline(0, 63, 22, C("steel", 1))
    bridge.hline(0, 63, 23, C("steel", 0))
    # Clearance height warning chevron marker at center of girder (x=27..36, y=20..22)
    for x in range(27, 37):
        bridge.p(x, 21, C("cha", 7) if x % 2 == 0 else C("steel", 1))

    # Slim steel wall-anchor knee-braces at extreme left (x=0..4, y=24..31) & right (x=59..63, y=24..31)
    # Center x=5..58, y=24..47 AND entire y=32..47 are 100% TRANSPARENT walkable road!
    for dy in range(8):
        w_brace = 5 - (dy // 2)
        for dx in range(w_brace):
            bridge.p(dx, 24 + dy, C("steel", 3) if dx < w_brace - 1 else C("steel", 5))
            bridge.p(63 - dx, 24 + dy, C("steel", 2) if dx > 0 else C("steel", 0))
    parts["skybridge_glass_2f.png"] = bridge

    # ------------------------------------------------------------------
    # 7f. piloti_open_colonnade.png (4x2 = 64x32)
    #     Open 1st-Floor Concrete Piloti Colonnade w/ deep ceiling shadow & real ground visible!
    # ------------------------------------------------------------------
    piloti = Canvas(64, 32)
    # Reinforced concrete 2F transfer beam (y=0..5) + deep recessed ceiling soffit (y=6..10)
    piloti.hline(0, 63, 0, C("white", 5))
    piloti.rect(0, 1, 63, 3, C("cream", 5))
    piloti.hline(0, 63, 4, C("concrete", 3))
    piloti.hline(0, 63, 5, C("concrete", 2))
    piloti.rect(0, 6, 63, 10, C("ink", 0))
    # Recessed piloti ceiling LED tubes in the two open bays
    piloti.hline(14, 22, 7, C("coolwhite", 5))
    piloti.hline(41, 49, 7, C("coolwhite", 5))

    # 3 Sturdy Concrete Piloti Columns (x=0..8, x=28..35, x=55..63; y=4..31)
    # Bays x=9..27 and x=36..54 at y=11..31 remain 100% TRANSPARENT so map ground shows!
    col_specs = [(0, 8, "left"), (28, 35, "mid"), (55, 63, "right")]
    for cx0, cx1, ckind in col_specs:
        piloti.rect(cx0, 4, cx1, 30, C("coolwhite", 4))
        piloti.vline(cx0 + (1 if ckind == "left" else 0), 4, 30, C("white", 6))
        if ckind == "left":
            piloti.vline(0, 0, 31, C("concrete", 2))
        piloti.vline(cx1 - 1, 4, 30, C("concrete", 2))
        piloti.vline(cx1, 4, 31, C("concrete", 0 if ckind == "right" else 1))
        # Painted safety/parking stripe near base (y=21..23) + heavy dark-granite column plinth (`y=25..31`, `botLum <= 50`!)
        piloti.hline(cx0 + 1, cx1 - 1, 21, C("yellow", 4))
        piloti.hline(cx0 + 1, cx1 - 1, 22, C("teal", 3))
        piloti.hline(cx0, cx1, 25, C("stone", 5))
        piloti.rect(cx0, 26, cx1, 28, C("stone", 3))
        piloti.hline(cx0, cx1, 29, C("stone", 2))
        piloti.hline(cx0, cx1, 30, C("stone", 1))
        piloti.hline(cx0, cx1, 31, C("stone", 0))
    parts["piloti_open_colonnade.png"] = piloti

    # ------------------------------------------------------------------
    # 7g. terrace_granite_grand_stair.png (6x2 = 96x32)
    #     Stepped Korean Granite Retaining Wall & Wide 4-Tile Central Entrance Stairway
    # ------------------------------------------------------------------
    terrace = Canvas(96, 32)
    # Rusticated Korean grey granite retaining bastions on Left (x=0..16) and Right (x=79..95)
    for bx0, bx1, is_right in [(0, 16, False), (79, 95, True)]:
        # Top granite balustrade coping (y=0..4)
        terrace.hline(bx0, bx1, 0, C("white", 6))
        terrace.rect(bx0, 1, bx1, 3, C("stone", 6 if not is_right else 5))
        terrace.hline(bx0, bx1, 4, C("stone", 3))
        # Ashlar granite courses (y=5..29, zero black grid lines!)
        for y in range(5, 30):
            course = (y - 5) // 5
            dy = (y - 5) % 5
            stagger = 5 if course % 2 == 1 else 0
            for x in range(bx0, bx1 + 1):
                sx = (x + stagger) % 10
                n = _hnoise(x, y, 77)
                if dy == 0:
                    c = C("stone", 6) if sx != 0 else C("stone", 4)
                elif dy == 4 or sx == 0:
                    c = C("stone", 3)
                elif y >= 25 and n % 5 == 0:
                    c = C("moss", 3)
                else:
                    c = C("stone", 5 if (not is_right and n % 3 != 0) else 4)
                terrace.p(x, y, c)
        terrace.hline(bx0, bx1, 30, C("stone", 2))
        terrace.hline(bx0, bx1, 31, C("stone", 0))
    terrace.vline(0, 0, 31, C("stone", 2))
    terrace.vline(95, 0, 31, C("stone", 0))

    # Wide 4-Tile Central Grand Granite Stairway (x=17..78, y=0..31)
    for y in range(32):
        step = y // 4
        dy = y % 4
        for x in range(21, 75):
            if dy == 0:
                c = C("white", 6)
            elif dy in (1, 2):
                if step in (0, 7) and dy == 1 and (x % 2 == 0):
                    c = C("yellow", 4)  # Tactile warning strip at top/bottom landings
                else:
                    c = C("stone", 6) if dy == 1 else C("stone", 5)
            else:
                c = C("stone", 3) if y < 31 else C("stone", 0)
            terrace.p(x, y, c)

    # Sloped granite cheek-walls (x=17..20 and x=75..78) + Stainless-steel handrails (left, center, right)
    for y in range(32):
        terrace.rect(17, y, 20, y, C("stone", 5))
        terrace.p(17, y, C("white", 6))
        terrace.p(20, y, C("stone", 3))
        terrace.rect(75, y, 78, y, C("stone", 4))
        terrace.p(75, y, C("white", 5))
        terrace.p(78, y, C("stone", 2))
    terrace.hline(17, 20, 31, C("stone", 0))
    terrace.hline(75, 78, 31, C("stone", 0))

    for rx in (19, 47, 76):
        terrace.vline(rx, 0, 29, C("white", 6))
        terrace.vline(rx + 1, 0, 29, C("steel", 4))
        for py in (2, 10, 18, 26):
            terrace.rect(rx, py, rx + 1, py + 3, C("steel", 2))
    # Grounded bottom stair riser & dark contact line (`y=30..31` -> `botLum <= 62`!)
    terrace.hline(0, 95, 30, C("stone", 2))
    terrace.hline(0, 95, 31, C("stone", 0))
    parts["terrace_granite_grand_stair.png"] = terrace

    # ------------------------------------------------------------------
    # 7h. crown_helipad_penthouse.png (4x3 = 64x48)
    #     True 3/4 Top-Surface Elevator Penthouse + 3/4 Modular Blue FRP Water Tank + Helipad!
    # ------------------------------------------------------------------
    heli = Canvas(64, 48)
    # 1) Elevator / Stairwell Concrete Penthouse Bulkhead (`x=3..31, y=1..22`) with 6px 3/4 Urethane Roof Deck (`y=1..7`) + East Return Wall (`x=27..31`)!
    heli.rect(4, 21, 32, 23, C("midori", 1))
    heli.rect(3, 1, 31, 21, C("concrete", 3))
    heli.hline(3, 30, 1, C("white", 6))
    heli.rect(4, 2, 29, 6, C("midori", 4))  # Visible 3/4 waterproof green roof slab on top of bulkhead!
    heli.hline(4, 29, 2, C("green", 2))
    heli.hline(3, 30, 7, C("white", 6))     # Front parapet coping rim!
    heli.hline(3, 30, 8, C("concrete", 2))
    _fill_concrete_facade(heli, 4, 9, 26, 20)
    # Shaded 3/4 East return wall (`x=27..31`) for unmistakable 3D box volume!
    heli.rect(27, 2, 30, 21, C("concrete", 2))
    heli.vline(27, 7, 21, C("concrete", 3))
    heli.vline(31, 1, 21, C("concrete", 0))
    heli.vline(3, 1, 21, C("white", 5))
    # Steel rooftop access door + machine-room louver on front face
    heli.rect(7, 11, 13, 20, C("steel", 2))
    heli.rect(8, 12, 12, 20, C("steel", 4))
    heli.rect(9, 13, 11, 15, C("glass", 4))
    heli.rect(16, 11, 25, 17, C("steel", 2))
    for ly in (12, 14, 16):
        heli.hline(17, 24, ly, C("steel", 5))

    # 2) Blue FRP Modular Rooftop Water Tank (`x=36..60, y=2..21`) with Visible 3/4 Top Panel Grid (`y=2..8`) + Shaded East Wall (`x=55..59`)!
    heli.rect(37, 20, 61, 22, C("midori", 1))
    for lx in (38, 48, 57):
        heli.vline(lx, 17, 21, C("steel", 2))
        heli.vline(lx + 1, 17, 21, C("steel", 5))
    heli.hline(37, 59, 18, C("steel", 4))
    # 3/4 Top Lid of FRP Tank (`x=37..59, y=3..8`)!
    heli.rect(37, 3, 59, 8, C("glass", 5))
    heli.hline(37, 58, 3, C("white", 6))
    for rx in (42, 48, 54):
        heli.vline(rx, 3, 8, C("blue", 3))
    heli.hline(37, 58, 6, C("blue", 4))
    heli.hline(37, 58, 8, C("white", 6))  # Sunlit front-top tank rim!
    # Circular orange inspection manhole lid sitting ON the 3/4 tank top (`x=44..49, y=4..6`)!
    heli.rect(44, 4, 49, 6, C("cha", 6))
    heli.hline(45, 48, 4, C("yellow", 5))
    # Front FRP wall (`x=37..54, y=9..17`) + Shaded 3/4 East tank wall (`x=55..59, y=4..17`)!
    heli.rect(37, 9, 54, 17, C("blue", 3))
    heli.rect(55, 4, 59, 17, C("blue", 1))
    for rx in (42, 48):
        heli.vline(rx, 9, 16, C("glass", 5))
        heli.vline(rx + 1, 9, 16, C("blue", 2))
    heli.hline(38, 54, 13, C("blue", 2))
    heli.vline(59, 3, 17, C("navy", 0))
    heli.hline(37, 59, 17, C("navy", 0))
    heli.vline(51, 8, 20, C("steel", 6))  # Steel inspection ladder

    # 3) Foreshortened 3/4 Emerald-H Helipad Circle (cx=31.5, cy=35.0, rx=23, ry=11)
    hcx, hcy, rx_o, ry_o = 31.5, 35.0, 23.0, 11.2
    for y in range(23, 48):
        for x in range(6, 58):
            nd = math.hypot((x - hcx) / rx_o, (y - hcy) / ry_o)
            if nd > 1.05:
                continue
            if nd >= 0.94:
                heli.p(x, y, C("teal", 1))
            elif nd >= 0.82:
                heli.p(x, y, C("white", 6 if y < hcy else 5))
            elif 0.56 <= nd <= 0.63:
                heli.p(x, y, C("teal", 5 if y < hcy else 4))
            else:
                heli.p(x, y, C("teal", 1) if (x + y) % 2 == 0 else C("green", 1))
    for deg in range(0, 360, 45):
        rad = math.radians(deg)
        lx = int(round(hcx + math.cos(rad) * 21.5))
        ly = int(round(hcy + math.sin(rad) * 10.2))
        heli.p(lx, ly, C("white", 6))
    heli.rect(25, 30, 27, 40, C("green", 4))
    heli.rect(36, 30, 38, 40, C("green", 4))
    heli.rect(28, 34, 35, 36, C("green", 4))
    heli.hline(25, 27, 30, C("green", 5))
    heli.hline(36, 38, 30, C("green", 5))
    heli.hline(28, 35, 34, C("teal", 5))
    heli.p(26, 31, C("white", 6))
    heli.p(37, 31, C("white", 6))
    parts["crown_helipad_penthouse.png"] = heli

    # ------------------------------------------------------------------
    # 7i. crown_school_clock_gable.png (4x3 = 64x48, `pavilion_34`)
    #     True 3/4 Overhanging 4-Slope Slate Pavilion Campus Clock Belfry (`60px` roof over `46px` body -> +14px overhang!)
    # ------------------------------------------------------------------
    clock = Canvas(64, 48)
    # 1) Rooftop PA Loudspeaker Finial at Apex (`x=25..38, y=0..4`)
    clock.vline(31, 0, 4, C("steel", 5))
    clock.vline(32, 0, 4, C("steel", 2))
    clock.rect(25, 1, 29, 4, C("coolwhite", 5))
    clock.vline(24, 0, 4, C("white", 6))
    clock.rect(34, 1, 38, 4, C("coolwhite", 4))
    clock.vline(39, 0, 4, C("steel", 4))

    # 2) Narrower Stepped Cream-Concrete & Red-Brick Clock Belfry Body (`x=9..54` = `46px` wide, `y=22..47` -> +14px roof overhang!)
    _fill_redbrick_facade(clock, 9, 22, 49, 44)
    # Shaded 3/4 East return wall (`x=50..54`) for crisp box depth!
    clock.rect(50, 22, 53, 45, C("brick", 1))
    clock.vline(54, 22, 45, C("stone", 0))
    clock.vline(9, 22, 45, C("white", 6))
    # Central cream-concrete clock projection (`x=16..45, y=22..44`) + deep roof eave shadow (`y=22..23`)
    clock.rect(16, 22, 45, 44, C("cream", 5))
    clock.vline(16, 22, 44, C("white", 6))
    clock.vline(45, 22, 44, C("stone", 2))
    clock.rect(9, 22, 54, 23, C("stone", 1))
    # Diagonal steel/concrete eave knee-braces under overhanging slate roof (`x=5..8` & `x=55..58`)
    for kb in range(4):
        clock.p(5 + kb, 22 + kb, C("cream", 4))
        clock.p(58 - kb, 22 + kb, C("stone", 2))

    # Illuminated Circular School Clock Dial (`cx=30.5, cy=32.5, r=7.8` — dot markers ONLY, ZERO numbers!)
    ccx, ccy = 30.5, 32.5
    for y in range(24, 42):
        for x in range(21, 41):
            d = math.hypot(x - ccx, y - ccy)
            if 6.8 <= d <= 8.1:
                clock.p(x, y, C("cha", 6) if y < ccy else C("cha", 4))
            elif 5.8 <= d < 6.8:
                clock.p(x, y, C("steel", 3))
            elif d < 5.8:
                clock.p(x, y, C("white", 6) if (x + y) % 3 != 0 else C("coolwhite", 5))
    for h_idx in range(12):
        rad = math.radians(h_idx * 30 - 90)
        tx = int(round(ccx + math.cos(rad) * 4.6))
        ty = int(round(ccy + math.sin(rad) * 4.6))
        clock.p(tx, ty, C("teal", 4) if h_idx % 3 == 0 else C("steel", 3))
    clock.line(30, 32, 28, 29, C("ink", 1))
    clock.line(31, 32, 34, 29, C("ink", 1))
    clock.p(30, 32, C("cha", 6))

    # Molded roof-saddle base sitting cleanly onto the slate portico ridge (`x=8..55, y=44..47`)
    clock.hline(8, 55, 44, C("white", 6))
    clock.hline(8, 55, 45, C("cream", 4))
    clock.hline(7, 56, 46, C("rooftile", 2))
    clock.hline(7, 56, 47, C("stone", 1))

    # 3) True 3/4 Oblique 4-Slope Slate Pavilion Roof (`x=2..61` = `60px` wide, `y=4..21`)
    #    - Upper `︿` back-hip envelope (`y=4..10`) flares out to `x=2..61`
    #    - Straight vertical outer side eaves (`x=2..61`, `y=10..21` -> `12px` vertical side-eave span >= 10px!)
    #    - Diagonal front hip ridges (`ㅅ`: `(31.5, 4) -> (2, 21)` & `(61, 21)`) + overhanging front eave!
    for y in range(4, 22):
        hw = (2.5 + ((y - 4) / 6.0) * 27.0) if y < 10 else 29.5
        xa, xb = max(2, int(round(31.5 - hw))), min(61, int(round(31.5 + hw)))
        fh_hw = 1.5 + ((y - 4) / 17.0) * 28.0
        f_lx, f_rx = 31.5 - fh_hw, 31.5 + fh_hw
        for x in range(xa, xb + 1):
            if y == 21:
                clock.p(x, y, C("white", 6) if x < 42 else C("concrete", 3))
            elif y == 20:
                clock.p(x, y, C("rooftile", 5) if x < 42 else C("rooftile", 2))
            elif abs(x - f_lx) <= 0.95:
                clock.p(x, y, C("white", 6) if y % 2 == 0 else C("rooftile", 5))
            elif abs(x - f_rx) <= 0.95:
                clock.p(x, y, C("rooftile", 4) if y % 2 == 0 else C("rooftile", 2))
            elif x < f_lx:
                clock.p(x, y, _shade_slate_slope_pixel(x, y, "west"))
            elif x > f_rx:
                clock.p(x, y, _shade_slate_slope_pixel(x, y, "east"))
            else:
                # South triangular slate slope with crisp horizontal shingle courses
                dy_s = (y - 4) % 4
                c_s = C("rooftile", 5) if (dy_s == 3 and x < 38) else (C("kawara", 4) if x < 34 else C("kawara", 3))
                if dy_s == 0:
                    c_s = C("rooftile", 2)
                clock.p(x, y, c_s)
    parts["crown_school_clock_gable.png"] = clock

    return parts


# ==============================================================================
# PART 2: Strict Tile-Grid Stamping Scene Assembler (Real Tiles + Modular Parts)
# ==============================================================================
class BundledTerrainLoader:
    """Loads real 4x4 ground tiles from `occult-zombie-chipset.png` + `occultZombieTileset.json`."""

    def __init__(self) -> None:
        ts = json.loads(TILESET_JSON.read_text(encoding="utf-8"))
        self.tpr: int = ts["tilesPerRow"]
        self.chipset = Image.open(CHIPSET_PNG).convert("RGBA")
        self.kits: dict[str, list[list[Image.Image]]] = {}
        wanted = {
            "oz-ter-alley-asphalt",
            "oz-ter-quarantine-pave",
            "oz-f18-ter-cracked-sidewalk",
        }
        for sk in ts.get("structureKits", []):
            sid = sk.get("id")
            if sid in wanted:
                grid: list[list[Image.Image]] = []
                for row in sk["rows"]:
                    r_imgs: list[Image.Image] = []
                    for tid in row["tiles"]:
                        cx = (tid % self.tpr) * TILE
                        cy = (tid // self.tpr) * TILE
                        r_imgs.append(self.chipset.crop((cx, cy, cx + TILE, cy + TILE)))
                    grid.append(r_imgs)
                self.kits[sid] = grid
        missing = wanted - set(self.kits.keys())
        if missing:
            raise RuntimeError(f"Missing required terrain kits: {missing}")

        # Load crisp 24x32 standing front-facing characters from FantasyPeople1.png
        fp = Image.open(CHARSET_PNG).convert("RGBA")
        # EasyRPG / RM2000 72x128 block: dir_row=2 (Down/front), frame=1 (x=24..48)
        self.char_a = fp.crop((24, 2 * 32, 48, 3 * 32))          # Char 0 front
        self.char_b = fp.crop((72 + 24, 2 * 32, 72 + 48, 3 * 32))  # Char 1 front
        self.char_c = fp.crop((144 + 24, 2 * 32, 144 + 48, 3 * 32))  # Char 2 front

    def tile_at(self, kit_id: str, tx: int, ty: int) -> Image.Image:
        return self.kits[kit_id][ty % 4][tx % 4]


class TileGridSceneAssembler:
    """Strictly stamps real 16x16 map ground tiles + modular PNG parts on the 16px grid."""

    def __init__(
        self,
        tiles_w: int,
        tiles_h: int,
        terrain: BundledTerrainLoader,
        part_images: dict[str, Image.Image],
        default_kit: str,
    ) -> None:
        self.tw = tiles_w
        self.th = tiles_h
        self.terrain = terrain
        self.parts = part_images
        self.ground_map: list[list[str]] = [
            [default_kit for _ in range(tiles_w)] for _ in range(tiles_h)
        ]
        self.placements: list[dict[str, Any]] = []
        self.characters: list[tuple[Image.Image, int, int]] = []

    def fill_ground(self, tx0: int, ty0: int, tx1: int, ty1: int, kit_id: str) -> None:
        for ty in range(max(0, ty0), min(self.th - 1, ty1) + 1):
            for tx in range(max(0, tx0), min(self.tw - 1, tx1) + 1):
                self.ground_map[ty][tx] = kit_id

    def stamp(self, part_name: str, tx: int, ty: int) -> None:
        if part_name not in self.parts:
            raise KeyError(f"Unknown modular part: {part_name}")
        self.placements.append({"part": part_name, "tx": tx, "ty": ty})

    def stamp_urethane_roof_span(
        self, tx0: int, tx1: int, ty: int, hvac_cols: set[int] | None = None
    ) -> None:
        """Stamps `_l` (2w) + `_mA/_mB` (1w each) + `_r` (2w) across tx0..tx1."""
        span = tx1 - tx0 + 1
        if span < 4:
            raise ValueError(f"Urethane roof span must be >=4 tiles, got {span}")
        self.stamp("roof_urethane_l.png", tx0, ty)
        for i, mx in enumerate(range(tx0 + 2, tx1 - 1)):
            if hvac_cols is not None:
                use_hvac = mx in hvac_cols
            else:
                use_hvac = (i % 2 == 1)
            self.stamp("roof_urethane_mB.png" if use_hvac else "roof_urethane_mA.png", mx, ty)
        self.stamp("roof_urethane_r.png", tx1 - 1, ty)

    def stamp_cornice_span(self, tx0: int, tx1: int, ty: int) -> None:
        self.stamp("band_cornice_l.png", tx0, ty)
        for mx in range(tx0 + 1, tx1):
            self.stamp("band_cornice_m.png", mx, ty)
        self.stamp("band_cornice_r.png", tx1, ty)

    def stamp_wall_span(self, family: str, tx0: int, tx1: int, ty: int) -> None:
        """family in ('concrete', 'redbrick'); stamps 1x2 wall tiles across tx0..tx1."""
        self.stamp(f"wall_{family}_l.png", tx0, ty)
        for i, mx in enumerate(range(tx0 + 1, tx1)):
            sub = "mB" if (i % 3 == 1) else "mA"
            self.stamp(f"wall_{family}_{sub}.png", mx, ty)
        self.stamp(f"wall_{family}_r.png", tx1, ty)

    def place_character(self, char_img: Image.Image, px_x: int, px_y: int) -> None:
        self.characters.append((char_img, px_x, px_y))

    def render(self) -> Image.Image:
        canvas = Image.new("RGBA", (self.tw * TILE, self.th * TILE))
        for ty in range(self.th):
            for tx in range(self.tw):
                gt = self.terrain.tile_at(self.ground_map[ty][tx], tx, ty)
                canvas.alpha_composite(gt, (tx * TILE, ty * TILE))
        for item in self.placements:
            p_im = self.parts[item["part"]]
            canvas.alpha_composite(p_im, (item["tx"] * TILE, item["ty"] * TILE))
        for ch_im, cx, cy in self.characters:
            canvas.alpha_composite(ch_im, (cx, cy))
        return canvas


def assemble_comp_1_hospital(
    terrain: BundledTerrainLoader, part_imgs: dict[str, Image.Image]
) -> tuple[Image.Image, list[dict[str, Any]]]:
    """1. `oz_comp_1_hospital_skybridge_er.png` (`20x14` tiles = `320x224` px).

    시공법 ④ 4층 대형 유리 아트리움 본관(9w) + 4타일 관통 도로 위 2층 유리 스카이브리지(4w) +
    1타일 남쪽 스텝다운 2층 응급센터(7w) & 돌출 `5×3` 응급실 차량 캐노피.
    """
    sc = TileGridSceneAssembler(20, 14, terrain, part_imgs, "oz-ter-quarantine-pave")
    # 4-tile walkable North-South asphalt driveway (tx=9..12) + front road & ER ambulance bay
    sc.fill_ground(9, 0, 12, 13, "oz-ter-alley-asphalt")
    sc.fill_ground(0, 12, 19, 13, "oz-ter-alley-asphalt")
    sc.fill_ground(13, 11, 19, 13, "oz-ter-alley-asphalt")
    sc.fill_ground(0, 11, 8, 11, "oz-f18-ter-cracked-sidewalk")

    # --- Left 4-Storey Main Hospital Tower (tx=0..8, 9 tiles wide, base at ty=10) ---
    sc.stamp_urethane_roof_span(0, 8, 1, hvac_cols={6})  # ty=1..3 (HVAC at tx=6, clear of helipad!)
    sc.stamp("crown_helipad_penthouse.png", 2, 0)  # ty=0..2 (breaks north roofline!)

    # 4F (ty=4..5)
    sc.stamp_wall_span("concrete", 0, 8, 4)
    sc.stamp("win_curtain_bay.png", 1, 4)
    sc.stamp("win_curtain_bay.png", 4, 4)
    sc.stamp("win_curtain_bay.png", 6, 4)

    # 3F (ty=6..7)
    sc.stamp_wall_span("concrete", 0, 8, 6)
    sc.stamp("win_curtain_bay.png", 1, 6)
    sc.stamp("win_curtain_bay.png", 4, 6)
    sc.stamp("win_curtain_bay.png", 6, 6)

    # Podium Stringcourse (ty=8) + Grounded 1F Lobby Base (ty=9..10) + 4x3 Revolving Atrium Portal
    sc.stamp_cornice_span(0, 8, 8)
    sc.stamp_wall_span("concrete_1f", 0, 8, 9)
    sc.stamp("win_curtain_1f.png", 6, 9)
    sc.stamp("portal_atrium_revolving.png", 2, 8)  # tx=2..5, ty=8..10 (64x48!)

    # --- Right 2-Storey Emergency Annex (tx=13..19, 7 tiles wide, stepped 1 tile SOUTH!) ---
    sc.stamp_urethane_roof_span(13, 19, 4)  # ty=4..6
    # 2F ER Ward (ty=7..8)
    sc.stamp_wall_span("concrete", 13, 19, 7)
    sc.stamp("win_curtain_bay.png", 14, 7)
    sc.stamp("win_curtain_bay.png", 17, 7)
    # 2F/1F Cornice (ty=9) + Grounded 1F ER Wall (ty=10..11)
    sc.stamp_cornice_span(13, 19, 9)
    sc.stamp_wall_span("concrete_1f", 13, 19, 10)
    # Projecting 5x3 ER Ambulance Drop-Off Canopy (tx=14..18, ty=10..12 — projects to ty=12!)
    sc.stamp("portal_er_drive_canopy.png", 14, 10)

    # --- 2nd-Floor Enclosed Glass Skybridge spanning 4-tile asphalt driveway (tx=9..12, ty=7..9) ---
    sc.stamp("skybridge_glass_2f.png", 9, 7)

    # --- 24x32 Scale Characters right in front of each giant portal ---
    sc.place_character(terrain.char_a, 3 * TILE + 12, 11 * TILE - 6)
    sc.place_character(terrain.char_b, 16 * TILE - 4, 12 * TILE - 4)
    return sc.render(), sc.placements


def assemble_comp_2_school(
    terrain: BundledTerrainLoader, part_imgs: dict[str, Image.Image]
) -> tuple[Image.Image, list[dict[str, Any]]]:
    """2. `oz_comp_2_piloti_clock_school.png` (`18x14` tiles = `288x224` px).

    시공법 ⑤ 중앙 돌출 3/4 사모지붕 시계탑 대현관(`凸`자, depth 0) + 우측 1층 개방 필로티 통로 고등학교 (`XL`).
    """
    sc = TileGridSceneAssembler(18, 14, terrain, part_imgs, "oz-ter-quarantine-pave")
    sc.fill_ground(13, 0, 17, 13, "oz-ter-alley-asphalt")
    sc.fill_ground(0, 0, 0, 13, "oz-ter-alley-asphalt")
    sc.fill_ground(7, 11, 10, 13, "oz-f18-ter-cracked-sidewalk")

    # --- 3-Storey Red-Brick & Concrete School Main Wing (tx=1..16, base at ty=10) ---
    sc.stamp_urethane_roof_span(1, 16, 1, hvac_cols={4, 13})  # ty=1..3

    # 3F Classrooms (ty=4..5) + Cornice (ty=6) + 2F Classrooms (ty=7..8)
    sc.stamp_wall_span("redbrick", 1, 16, 4)
    for wx in (2, 5, 11, 14):
        sc.stamp("win_classroom_boarded.png", wx, 4)
    sc.stamp_cornice_span(1, 16, 6)
    sc.stamp_wall_span("redbrick", 1, 16, 7)
    for wx in (2, 5, 11, 14):
        sc.stamp("win_classroom_boarded.png", wx, 7)

    # Grounded 1F Left Wing & Stairwell Pier (`redbrick_1f`, tx=1..12, ty=9..10) + Right Open Piloti (tx=13..16, ty=9..10)
    sc.stamp_wall_span("redbrick_1f", 1, 12, 9)
    sc.stamp("win_classroom_1f.png", 2, 9)
    sc.stamp("win_classroom_1f.png", 5, 9)
    sc.stamp("piloti_open_colonnade.png", 13, 9)

    # --- Forward-Projecting (`凸` depth 0) 4-Tile Central Clock-Gable Portico (tx=7..10, steps to ty=11!) ---
    sc.stamp("roof_slate_valley_4w.png", 7, 2)       # ty=2..3 `^` valley join into urethane roof!
    sc.stamp("roof_slate_gable_front_4w.png", 7, 4)  # ty=4..5 pitched slate portico gable pediment!
    sc.stamp("crown_school_clock_gable.png", 7, 0)   # ty=0..2 3/4 Overhanging Slate Pavilion Clock Belfry rising above ridge!
    sc.stamp_wall_span("redbrick", 7, 10, 6)         # ty=6..7 projecting central 2F hall
    sc.stamp("win_classroom_boarded.png", 8, 6)
    sc.stamp_cornice_span(7, 10, 8)                  # ty=8
    sc.stamp_wall_span("redbrick", 7, 10, 9)         # ty=9..10 backing behind portico
    sc.stamp("portal_school_portico.png", 7, 10)     # ty=10..11 grand double entrance stepping 1 tile south!

    sc.place_character(terrain.char_c, 8 * TILE + 4, 12 * TILE - 8)
    return sc.render(), sc.placements


def assemble_comp_3_bunker(
    terrain: BundledTerrainLoader, part_imgs: dict[str, Image.Image]
) -> tuple[Image.Image, list[dict[str, Any]]]:
    """3. `oz_comp_3_terrace_bunker_hq.png` (`16x13` tiles = `256x208` px).

    시공법 ⑥ 화강암 축대 대계단 테라스(`6x2`) + `4×3` 대형 방폭 셔터 벙커 대문 +
    비대칭 `ㄱ`자 전진 배치 적벽돌·화강암기단 격리연구동 (`L`).
    """
    sc = TileGridSceneAssembler(16, 13, terrain, part_imgs, "oz-ter-quarantine-pave")
    sc.fill_ground(0, 10, 15, 12, "oz-ter-alley-asphalt")
    sc.fill_ground(3, 11, 6, 12, "oz-f18-ter-cracked-sidewalk")

    # --- Elevated North Main Bunker Block (tx=2..7, 6w, sitting atop 6x2 Granite Terrace!) ---
    sc.stamp_urethane_roof_span(2, 7, 0)
    sc.stamp_wall_span("concrete", 2, 7, 3)
    sc.stamp("win_curtain_bay.png", 3, 3)
    sc.stamp("win_curtain_bay.png", 5, 3)
    sc.stamp_cornice_span(2, 7, 5)
    sc.stamp_wall_span("concrete", 2, 7, 6)
    sc.stamp_wall_span("concrete_1f", 2, 7, 7)
    sc.stamp("portal_bunker_blast_gate.png", 3, 6)
    sc.stamp("terrace_granite_grand_stair.png", 2, 9)

    # --- Asymmetric East Connector Nook (tx=8..13, ty=1..8 — grounded at ty=7..8!) ---
    sc.stamp_urethane_roof_span(8, 13, 1, hvac_cols=set())
    sc.stamp_wall_span("concrete", 8, 13, 4)
    sc.stamp("win_curtain_bay.png", 8, 4)
    sc.stamp_cornice_span(8, 13, 6)
    sc.stamp_wall_span("concrete_1f", 8, 13, 7)

    # --- Forward-Projecting `ㄱ` Quarantine Lab Wing (`tx=10..13`, cohesive Redbrick + Dark Granite 1F Plinth stepping to `ty=11`!) ---
    sc.stamp("roof_slate_valley_4w.png", 10, 2)
    sc.stamp("roof_slate_slope_4w.png", 10, 4)
    sc.stamp("roof_slate_gable_front_4w.png", 10, 5)
    sc.stamp_wall_span("redbrick", 10, 13, 7)
    sc.stamp("win_classroom_boarded.png", 11, 7)
    sc.stamp_cornice_span(10, 13, 9)
    sc.stamp_wall_span("redbrick_1f", 10, 13, 10)
    sc.stamp("win_classroom_1f.png", 11, 10)

    sc.place_character(terrain.char_a, 4 * TILE + 12, 11 * TILE - 10)
    return sc.render(), sc.placements


def render_parts_atlas(part_imgs: dict[str, Image.Image], out_path: Path) -> None:
    """Renders a crisp dark-slate showcase sheet of all modular parts at 2x scale."""
    scale = 2
    cols = 5
    cell_w = 216
    cell_h = 136
    names = list(part_imgs.keys())
    rows = math.ceil(len(names) / cols)
    atlas = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (22, 29, 38, 255))
    draw = ImageDraw.Draw(atlas)

    for idx, name in enumerate(names):
        r = idx // cols
        c = idx % cols
        x0 = 8 + c * cell_w
        y0 = 8 + r * cell_h
        draw.rectangle([x0 + 2, y0 + 2, x0 + cell_w - 4, y0 + cell_h - 4], fill=(36, 43, 52, 255), outline=(66, 76, 87, 255))
        im = part_imgs[name]
        sw, sh = im.width * scale, im.height * scale
        # Subtle checkerboard behind transparent regions
        px_x = x0 + (cell_w - sw) // 2
        px_y = y0 + 22 + (cell_h - 30 - sh) // 2
        for cy in range(0, sh, 8):
            for cx in range(0, sw, 8):
                chk = (46, 56, 70, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (30, 40, 53, 255)
                draw.rectangle([px_x + cx, px_y + cy, min(px_x + sw, px_x + cx + 8) - 1, min(px_y + sh, px_y + cy + 8) - 1], fill=chk)
        up = im.resize((sw, sh), Image.Resampling.NEAREST)
        atlas.alpha_composite(up, (px_x, px_y))
        short = name.replace(".png", "")
        label = f"{short} ({im.width // 16}x{im.height // 16})"
        draw.text((x0 + 8, y0 + 6), label, fill=(219, 227, 235, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    atlas.save(out_path)


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)

    allowed_rgb = load_palette(PALETTE_PATH)

    all_canvases: dict[str, Canvas] = {}
    all_canvases.update(build_roof_urethane_parts())
    all_canvases.update(build_roof_slate_parts())
    all_canvases.update(build_wall_concrete_parts())
    all_canvases.update(build_wall_redbrick_parts())
    all_canvases.update(build_band_cornice_parts())
    all_canvases.update(build_window_parts())
    all_canvases.update(build_monumental_portals_and_connectors())

    part_reports: list[dict[str, Any]] = []
    part_imgs: dict[str, Image.Image] = {}
    failures = 0

    for fname, cv in all_canvases.items():
        out_p = PARTS_DIR / fname
        cv.save(out_p)
        rep = verify_sprite(out_p, allowed_rgb, forbid_pure_black=True)
        part_imgs[fname] = Image.open(out_p).convert("RGBA")
        part_reports.append(
            {
                "file": fname,
                "tiles": f"{rep.width // TILE}x{rep.height // TILE}",
                "px": f"{rep.width}x{rep.height}",
                "ok": rep.ok,
                "pv": rep.palette_violations,
                "av": rep.alpha_violations,
                "pb": rep.pure_black_pixels,
                "unique_colors": rep.unique_colors,
                "pixel_sha256": rep.pixel_sha256,
                "errors": list(rep.errors),
            }
        )
        if not rep.ok or rep.palette_violations or rep.alpha_violations or rep.pure_black_pixels:
            failures += 1
            print(f"[FAIL] {fname}: {rep.errors}", file=sys.stderr)

    if failures:
        print(f"Aborting: {failures} part(s) failed verify_sprite.", file=sys.stderr)
        return 1

    terrain = BundledTerrainLoader()

    comp1_im, comp1_stamps = assemble_comp_1_hospital(terrain, part_imgs)
    comp1_path = OUT_DIR / "oz_comp_1_hospital_skybridge_er.png"
    comp1_im.save(comp1_path)

    comp2_im, comp2_stamps = assemble_comp_2_school(terrain, part_imgs)
    comp2_path = OUT_DIR / "oz_comp_2_piloti_clock_school.png"
    comp2_im.save(comp2_path)

    comp3_im, comp3_stamps = assemble_comp_3_bunker(terrain, part_imgs)
    comp3_path = OUT_DIR / "oz_comp_3_terrace_bunker_hq.png"
    comp3_im.save(comp3_path)

    atlas_path = OUT_DIR / "oz_parts_atlas.png"
    render_parts_atlas(part_imgs, atlas_path)

    meta = {
        "kit_id": "occult_zombie_modular_exterior_pilot_v1",
        "palette": str(PALETTE_PATH.relative_to(ROOT)),
        "total_parts": len(part_reports),
        "all_parts_verified_ok": failures == 0,
        "parts": part_reports,
        "compounds": [
            {
                "id": "oz_comp_1_hospital_skybridge_er",
                "file": comp1_path.name,
                "tiles": "20x14",
                "px": "320x224",
                "method": "시공법 ④ 4층 대형 유리 아트리움 본관 + 2층 유리 스카이브리지 관통동 + 돌출 5x3 응급실 차량 캐노피 (XL)",
                "stamp_count": len(comp1_stamps),
                "stamps": comp1_stamps,
            },
            {
                "id": "oz_comp_2_piloti_clock_school",
                "file": comp2_path.name,
                "tiles": "18x13",
                "px": "288x208",
                "method": "시공법 ⑤ 중앙 돌출 시계탑 대현관(凸자) + 우측 1층 개방 필로티 통로 고등학교 (XL)",
                "stamp_count": len(comp2_stamps),
                "stamps": comp2_stamps,
            },
            {
                "id": "oz_comp_3_terrace_bunker_hq",
                "file": comp3_path.name,
                "tiles": "16x13",
                "px": "256x208",
                "method": "시공법 ⑥ 화강암 축대 대계단 테라스 + 4x3 대형 방폭 셔터 벙커 대문 비대칭 ㄱ자 방재청사 (L)",
                "stamp_count": len(comp3_stamps),
                "stamps": comp3_stamps,
            },
        ],
    }
    meta_path = OUT_DIR / "meta_occult_pilot.json"
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"OK: {len(part_reports)} parts verified (pv=0, av=0, pb=0) -> {PARTS_DIR}")
    print(f"OK: {comp1_path.name} ({comp1_im.width}x{comp1_im.height})")
    print(f"OK: {comp2_path.name} ({comp2_im.width}x{comp2_im.height})")
    print(f"OK: {comp3_path.name} ({comp3_im.width}x{comp3_im.height})")
    print(f"OK: {atlas_path.name} ({ Image.open(atlas_path).size })")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
