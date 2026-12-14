#!/usr/bin/env python3
"""Wave-3 Gothic Manor Modular Building Kit (`gothic-manor-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 Gothic architectural parts locked 100% to
`harness/building-gen/palettes/gothic-manor.json` (`pv=0, av=0, pb=0`) and
assembles 5 multi-topology `L`/`XL` landmarks:
  1. `gm-bgen-vampire-rose-manor` (`cruciform_portico`, XL 16x12)
  2. `gm-bgen-gargoyle-belfry-abbey` (`asymmetric_tower_l`, L 13x11)
  3. `gm-bgen-wrought-crypt-cloister` (`cloister_quad`, L 12x10)
  4. `gm-bgen-sanatorium-skybridge` (`skybridge_twin`, L 14x10)
  5. `gm-bgen-bloodmoon-mausoleum-terrace` (`terrace_acropolis`, L 13x10)
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness/building-gen/palettes/gothic-manor.json"
OUT_DIR = ROOT / "tiledata/gothic-manor/bgen-v1"
PARTS_DIR = OUT_DIR / "parts"

TILE = 16
RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PAL_PATH.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for k, hexes in raw.items():
        out[k] = [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
    return out


def _h2(x: int, y: int, seed: int = 17) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFFFF


class Canvas:
    def __init__(self, tw: int, th: int, ramps: dict[str, list[RGBA]]) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * TILE
        self.h = th * TILE
        self.r = ramps
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.r[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = CLEAR if col is None else col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
                self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, min(y0, y1)), min(self.h - 1, max(y0, y1)) + 1):
            for x in range(max(0, min(x0, x1)), min(self.w - 1, max(x0, x1)) + 1):
                self.px[x, y] = col

    def save(self, parts_dir: Path, pid: str) -> None:
        self.im.save(parts_dir / f"{pid}.png", format="PNG")


# ==============================================================================
# Shared Gothic Shaders (Prussian Slate, Silver Ashlar, Obsidian Plinth, Lancets)
# ==============================================================================

def _slate_fishscale_px(cv: Canvas, x: int, y: int, *, tone: int = 0, seed: int = 13) -> RGBA:
    """Prussian-moonlight fish-scale slate (`tile[1..5]` + `kawara[1..6]`, zero dark0)."""
    course = y // 4
    cy = y % 4
    stag = (course % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, course, seed)

    if tone > 0:
        if cy == 3 or sx == 3:
            return cv.c("kawara", 2)
        if cy == 0:
            return cv.c("tile", 5 if hv % 7 == 0 else 4)
        return cv.c("kawara", 5 if sx in (0, 1) else 4)

    if tone < 0:
        if cy == 3 or sx == 3:
            return cv.c("kawara", 1)
        if cy == 0:
            return cv.c("tile", 2)
        return cv.c("kawara", 2 if sx in (0, 1) else 1)

    if sx == 3:
        return cv.c("kawara", 1)
    if cy == 3:
        return cv.c("kawara", 1 if sx == 2 else 2)
    if cy == 0:
        return cv.c("kawara", 6) if (hv % 17 == 0 and sx == 1) else cv.c("tile", 4 if sx in (0, 1) else 3)
    if cy == 1:
        return cv.c("tile", 3 if sx in (0, 1) else 2)
    return cv.c("kawara", 3 if hv % 4 != 0 else 2)


def _ashlar_gothic_px(cv: Canvas, x: int, y: int, *, crimson: bool = False, seed: int = 29) -> RGBA:
    """Moonlit silver-grey dressed ashlar stone or dark crimson-burgundy Flemish brick."""
    course = y // 5
    ry = y % 5
    stag = (course % 2) * 4
    xm = (x + stag) % 8
    hv = _h2((x + stag) // 8, course, seed)

    if crimson:
        if ry == 4 or xm == 0:
            return cv.c("brick", 1 if (x + course) % 3 == 0 else 2)
        if ry == 0 and hv % 5 == 0:
            return cv.c("brick", 4)
        return cv.c("brick", 3 if hv % 3 != 0 else 2)

    if ry == 4 or xm == 0:
        return cv.c("stone", 2 if (x + course) % 3 == 0 else 3)
    if ry == 0 and 1 <= xm <= 5 and hv % 4 == 0:
        return cv.c("stone", 6)
    return cv.c("stone", 4 if hv % 3 != 0 else 3)


def _paint_silver_cornice(cv: Canvas, x0: int, x1: int, y_top: int) -> None:
    """5px carved silver-limestone Gothic dentil cornice (`100%` opaque bottom)."""
    for x in range(x0, x1 + 1):
        cv.set(x, y_top, cv.c("white", 6 if x % 6 != 0 else 4))
        cv.set(x, y_top + 1, cv.c("stone", 5))
        tooth = (x % 4) in (0, 1)
        cv.set(x, y_top + 2, cv.c("stone", 6) if tooth else cv.c("stone", 2))
        cv.set(x, y_top + 3, cv.c("stone", 4) if tooth else cv.c("stone", 1))
        cv.set(x, y_top + 4, cv.c("stone", 2))


def _paint_obsidian_plinth(cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int) -> None:
    """Dark moulded obsidian-granite ground plinth (`botLum <= 50` for P8)."""
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y == y_top:
                cv.set(x, y, cv.c("stone", 5 if x % 8 != 0 else 3))
            elif y == y_bot:
                cv.set(x, y, cv.c("kuro", 1) if x % 3 != 0 else cv.c("stone", 0))
            elif y == y_bot - 1:
                cv.set(x, y, cv.c("stone", 0 if x % 4 != 0 else 1))
            else:
                joint = ((x + ((y - y_top) // 3) * 4) % 8 == 0) or ((y - y_top) % 3 == 2)
                cv.set(x, y, cv.c("pavement", 0) if joint else cv.c("pavement", 2 if y == y_top + 1 else 1))


def _paint_pointed_lancet(cv: Canvas, x0: int, y0: int, w: int, h: int, *, blood_glass: bool = False) -> None:
    """Pointed Gothic lancet window with silver tracery & warm candlelight or blood-crimson stained glass."""
    cx = x0 + (w - 1) * 0.5
    arch_h = max(4, h // 3)
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            dx = abs(x - cx)
            if y < y0 + arch_h:
                max_dx = ((y - y0 + 1) / arch_h) * (w * 0.5)
                if dx > max_dx + 0.6:
                    continue
                is_frame = dx >= max_dx - 0.8
            else:
                is_frame = x in (x0, x0 + w - 1) or y == y0 + h - 1
            if is_frame:
                cv.set(x, y, cv.c("stone", 6 if x < cx else 3))
            elif int(round(dx)) == 0 or y == y0 + arch_h + 2:
                cv.set(x, y, cv.c("stone", 2))
            elif blood_glass:
                glow = y >= y0 + h - 4
                cv.set(x, y, cv.c("red", 5 if glow else (4 if (x + y) % 3 == 0 else 3)))
            else:
                # Warm flickering amber candlelight at lower panes, moonlit glass above
                if y >= y0 + h - 5:
                    cv.set(x, y, cv.c("orange", 5 if (x + y) % 2 == 0 else 4))
                elif y >= y0 + h - 8:
                    cv.set(x, y, cv.c("orange", 3))
                else:
                    cv.set(x, y, cv.c("glass", 4 if (x + y) % 5 == 0 else 2))
    cv.hline(x0 - 1, x0 + w, y0 + h - 1, cv.c("stone", 5))


# ==============================================================================
# Part Generator (30 Crisp Modular Parts)
# ==============================================================================

def generate_gothic_parts(parts_dir: Path) -> list[dict[str, Any]]:
    R = _load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, role: str, tw: int, th: int, **extra: Any) -> Canvas:
        d: dict[str, Any] = {"id": pid, "name": pid, "file": f"{pid}.png", "role": role, "w": tw, "h": th}
        d.update(extra)
        defs.append(d)
        return Canvas(tw, th, R)

    # 1-9: 9-Slice Moonlit Lead Roof Deck & Carved Stone Balustrade (`1x1` each)
    deck_specs = [
        ("gm_deck_nw", "deck_corner", True, False, True, False),
        ("gm_deck_n", "deck_edge", True, False, False, False),
        ("gm_deck_ne", "deck_corner", True, False, False, True),
        ("gm_deck_w", "deck_edge", False, False, True, False),
        ("gm_deck_c", "deck_fill", False, False, False, False),
        ("gm_deck_e", "deck_edge", False, False, False, True),
        ("gm_deck_sw", "deck_corner", False, True, True, False),
        ("gm_deck_s", "deck_edge", False, True, False, False),
        ("gm_deck_se", "deck_corner", False, True, False, True),
    ]
    for pid, role, is_n, is_s, is_w, is_e in deck_specs:
        cv = reg(pid, role, 1, 1)
        for y in range(16):
            for x in range(16):
                # East receding Prussian-slate mansard skirt (`x=10..15`) on E tiles
                if is_e and x >= 10:
                    cv.set(x, y, cv.c("kawara", 1) if x == 15 else _slate_fishscale_px(cv, x, y, tone=-1, seed=17))
                    continue
                # Carved silver-stone parapet walls (3px thick) on N, S, W, or E (`x=7..9`)
                on_parapet = (
                    (is_n and y <= 2)
                    or (is_s and y >= 13)
                    or (is_w and x <= 2)
                    or (is_e and 7 <= x <= 9)
                )
                if on_parapet:
                    pierced = ((x + y) % 4 == 2) and not (is_n and y == 0) and not (is_s and y == 15)
                    cv.set(x, y, cv.c("stone", 2) if pierced else cv.c("stone", 6 if (y in (0, 13) or x in (0, 7)) else 4))
                else:
                    # Flat weathered lead-zinc deck slabs with soft parapet drop shadow
                    in_shd = (is_n and y in (3, 4)) or (is_w and x in (3, 4))
                    seam = (x == 8) or (y == 8)
                    if in_shd:
                        cv.set(x, y, cv.c("ibushi", 1))
                    elif seam:
                        cv.set(x, y, cv.c("ibushi", 2))
                    else:
                        cv.set(x, y, cv.c("ibushi", 4 if (x + y) % 11 == 0 else 3))
        cv.save(parts_dir, pid)

    # 10: `gm_mansard_m` (`1x2` = 16x32, `mansard_mid` — Scalloped Slate Skirt + Pointed Copper Lucarne!)
    cv = reg("gm_mansard_m", "mansard_mid", 1, 2)
    for y in range(27):
        for x in range(16):
            cv.set(x, y, _slate_fishscale_px(cv, x, y, tone=0, seed=21))
    # Pointed Gothic dormer lucarne (`x=4..11, y=7..23`) with warm candlelight!
    for x in range(4, 12):
        ty = 7 + int(abs(x - 7.5) * 1.1)
        cv.set(x, ty, cv.c("white", 6 if x < 8 else 4))
        cv.set(x, ty + 1, cv.c("stone", 4))
    cv.rect(5, 12, 10, 23, cv.c("stone", 4))
    _paint_pointed_lancet(cv, 6, 13, 4, 9, blood_glass=False)
    _paint_silver_cornice(cv, 0, 15, 27)
    cv.save(parts_dir, "gm_mansard_m")

    # 11-14: Steep Gothic Prussian-Slate Hip Roof (`2x3` ends `hip_34`, `1x3` mids mA & mB)
    for side in ("l", "r"):
        pid = f"gm_roof_gothic_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 3, projection="hip_34", minSideEavePx=24)
        is_l = side == "l"
        for y in range(3, 43):
            outer = int(round((1.0 - (y - 3) / 15.0) * 23)) if y < 18 else 0
            t_rib = (y - 3) / 39.0
            rib = int(round(25 * (1.0 - t_rib) + 2 * t_rib))
            if is_l:
                for x in range(outer, 32):
                    if y <= 5 and x >= rib:
                        col = cv.c("white", 6) if (y == 3 and x % 4 == 0) else cv.c("stone", 5 if y == 4 else 3)
                    elif x in (rib - 1, rib):
                        col = cv.c("stone", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("kawara", 1) if x == outer else _slate_fishscale_px(cv, x, y, tone=1, seed=31)
                    else:
                        col = _slate_fishscale_px(cv, x, y, tone=0, seed=31)
                    cv.set(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 5 and x <= rib_r:
                        col = cv.c("white", 6) if (y == 3 and x % 4 == 0) else cv.c("stone", 5 if y == 4 else 3)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("stone", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("kawara", 1) if x == x_end else _slate_fishscale_px(cv, x, y, tone=-1, seed=31)
                    else:
                        col = _slate_fishscale_px(cv, x, y, tone=0, seed=31)
                    cv.set(x, y, col)
        _paint_silver_cornice(cv, 0, 31, 43)
        cv.save(parts_dir, pid)

    for var in ("A", "B"):
        pid = f"gm_roof_gothic_m{var}"
        cv = reg(pid, "roof_mid", 1, 3)
        seed = 31 if var == "A" else 57
        # Wrought-iron fleur-de-lis ridge cresting (`y=2..5`)
        for x in range(16):
            if x % 4 == 1:
                cv.set(x, 2, cv.c("white", 6))
            cv.set(x, 3, cv.c("stone", 5 if x % 2 == 0 else 3))
            cv.set(x, 4, cv.c("stone", 4))
            cv.set(x, 5, cv.c("kawara", 2))
        for y in range(6, 43):
            for x in range(16):
                cv.set(x, y, _slate_fishscale_px(cv, x, y, tone=0, seed=seed))
        if var == "B":
            for x in range(4, 12):
                ty = 21 + int(abs(x - 7.5) * 1.1)
                cv.set(x, ty, cv.c("white", 6 if x < 8 else 4))
            cv.rect(5, 26, 10, 37, cv.c("stone", 4))
            _paint_pointed_lancet(cv, 6, 27, 4, 9, blood_glass=True)
        _paint_silver_cornice(cv, 0, 15, 43)
        cv.save(parts_dir, pid)

    # 15-17: Pointed Rose-Window Cross-Gable Trio (`╱╲` `4w` = 64px)
    def _diag_slate_slope(cv: Canvas, x: int, y: int) -> RGBA:
        cx = 31.5
        dx = abs(x - cx)
        if x in (31, 32):
            return cv.c("white", 6 if x == 31 else 4)
        diag = (y + (int(dx) if x < cx else -int(dx))) % 4
        if x < 31:
            if x <= 1:
                return cv.c("stone", 6)
            return cv.c("kawara", 2 if diag == 0 else (5 if diag == 1 else 4))
        else:
            if x >= 62:
                return cv.c("stone", 3)
            return cv.c("kawara", 1 if diag == 0 else (3 if diag == 1 else 2))

    cv = reg("gm_gable_valley_4w", "gable_valley", 4, 2)
    for y in range(32):
        half_w = min(32, 6 + int(y * 0.92))
        x0, x1 = 32 - half_w, 31 + half_w
        for x in range(max(0, x0), min(64, x1 + 1)):
            if x in (x0, x0 + 1) and y < 28:
                cv.set(x, y, cv.c("kawara", 2))
            elif x in (x1 - 1, x1) and y < 28:
                cv.set(x, y, cv.c("kawara", 1))
            else:
                cv.set(x, y, _diag_slate_slope(cv, x, y))
    cv.save(parts_dir, "gm_gable_valley_4w")

    cv = reg("gm_gable_slope_4w", "gable_slope", 4, 1)
    for y in range(16):
        for x in range(64):
            cv.set(x, y, _diag_slate_slope(cv, x, y))
    cv.save(parts_dir, "gm_gable_slope_4w")

    cv = reg("gm_gable_rose_4w", "gable_front", 4, 2)
    for y in range(32):
        for x in range(64):
            dx = abs(x - 31.5)
            rake_y = int(dx * 0.78)
            if y < rake_y:
                cv.set(x, y, _diag_slate_slope(cv, x, y))
            elif rake_y <= y <= rake_y + 2:
                crocket = (int(dx) % 5 == 0) and y == rake_y
                cv.set(x, y, cv.c("white", 6) if crocket else cv.c("stone", 6 if x < 32 else 4))
            else:
                cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=43))
    # Glowing Blood-Crimson & Amber Rose Window (`cx=31.5, cy=19.5, r=8.5`)!
    for y in range(10, 29):
        for x in range(22, 42):
            dist = math.hypot(x - 31.5, y - 19.5)
            if 7.2 <= dist <= 8.8:
                cv.set(x, y, cv.c("stone", 6 if x < 32 else 3))
            elif dist < 7.2:
                spoke = (abs(x - 31.5) < 0.8) or (abs(y - 19.5) < 0.8) or (abs(abs(x - 31.5) - abs(y - 19.5)) < 0.9)
                if dist < 2.2:
                    cv.set(x, y, cv.c("orange", 5))
                elif spoke:
                    cv.set(x, y, cv.c("stone", 2))
                else:
                    cv.set(x, y, cv.c("red", 5 if dist < 4.8 else 3))
    # Projecting stone gargoyle waterspouts at left & right eaves (`x=0..4` & `59..63, y=24..28`)
    cv.rect(0, 25, 4, 27, cv.c("stone", 5))
    cv.rect(59, 25, 63, 27, cv.c("stone", 3))
    cv.hline(0, 63, 30, cv.c("stone", 5))
    cv.hline(0, 63, 31, cv.c("stone", 2))
    cv.save(parts_dir, "gm_gable_rose_4w")

    # 18-22: Buttressed Ashlar & Crimson-Brick Gothic Walls (`1x2`) + Obsidian Plinth (`1x1`)
    for pid, role, mode in [
        ("gm_wall_ashlar_l", "wall_left", "l"),
        ("gm_wall_lancet_mA", "wall_mid", "mA"),
        ("gm_wall_crimson_mB", "wall_mid", "mB"),
        ("gm_wall_ashlar_r", "wall_right", "r"),
    ]:
        cv = reg(pid, role, 1, 2)
        is_crim = mode == "mB"
        for y in range(29):
            for x in range(16):
                if mode == "l" and x <= 3:
                    # Stepped Gothic stone buttress quoin on left
                    cv.set(x, y, cv.c("stone", 1) if x == 0 else cv.c("stone", 6 if (y % 6 == 0 or x == 1) else 5))
                elif mode == "r" and x >= 12:
                    cv.set(x, y, cv.c("stone", 1) if x == 15 else cv.c("stone", 4 if x == 12 else 3))
                else:
                    cv.set(x, y, _ashlar_gothic_px(cv, x, y, crimson=is_crim, seed=19 if not is_crim else 61))
        if mode == "mA":
            _paint_pointed_lancet(cv, 4, 4, 8, 20, blood_glass=False)
        elif mode == "mB":
            _paint_pointed_lancet(cv, 4, 4, 8, 20, blood_glass=True)
        elif mode in ("l", "r"):
            _paint_pointed_lancet(cv, 5 if mode == "l" else 3, 6, 8, 17, blood_glass=False)
        cv.hline(0, 15, 29, cv.c("stone", 6))
        cv.hline(0, 15, 30, cv.c("stone", 4))
        cv.hline(0, 15, 31, cv.c("stone", 2))
        cv.save(parts_dir, pid)

    cv = reg("gm_plinth_obsidian_m", "band_mid", 1, 1, grounded=True)
    cv.hline(0, 15, 0, cv.c("stone", 6))
    cv.hline(0, 15, 1, cv.c("stone", 4))
    _paint_obsidian_plinth(cv, 0, 15, 2, 15)
    # Barred iron cellar vent (`x=5..10, y=5..10`)
    cv.rect(5, 5, 10, 10, cv.c("kuro", 1))
    for vx in (6, 8):
        cv.vline(vx, 5, 10, cv.c("steel", 3))
    cv.save(parts_dir, "gm_plinth_obsidian_m")

    # 23-24: Gargoyle Belfry Conical Spire (`gm_belfry_spire_top` 4x4 `radial_34`) + Drum Base (`4x3` `radial_34`)
    cv = reg("gm_belfry_spire_top", "tower_top", 4, 4, projection="radial_34")
    cx_b = 31.5
    # Tall Gothic wrought-iron cross finial (`x=29..34, y=0..5`)
    cv.vline(31, 0, 5, cv.c("white", 6))
    cv.vline(32, 0, 5, cv.c("steel", 4))
    cv.hline(29, 34, 2, cv.c("white", 6))
    # Steep needle-conical Prussian-blue slate spire (`y=5..27` cone + `y=27..39` `◡` elliptical overhanging eave `x=2..61`, `w_crown=60`!)
    for y in range(5, 28):
        t_cone = ((y - 5) / 22.0) ** 1.12
        hw = 1.5 + t_cone * 28.0
        xl, xr = int(round(cx_b - hw)), int(round(cx_b + hw))
        for x in range(max(2, xl), min(61, xr) + 1):
            nx = (x - cx_b) / max(1.0, hw)
            col = _slate_fishscale_px(cv, x, y, tone=(1 if nx < -0.2 else (-1 if nx > 0.25 else 0)), seed=73)
            cv.set(x, y, col)
    # Deep `◡` elliptical spire skirt (`x=2..61`, equator `y=27`, center front lip `y=39` -> 12px sag!)
    for x in range(2, 62):
        nx = (x - cx_b) / 29.5
        y_lip = int(round(27 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 12.0))
        for y in range(27, y_lip + 1):
            if y == y_lip:
                col = cv.c("stone", 5 if nx < 0 else 3)
            else:
                col = _slate_fishscale_px(cv, x, y, tone=(1 if nx < -0.2 else (-1 if nx > 0.25 else 0)), seed=73)
            cv.set(x, y, col)
    # Cylindrical stone belfry lantern shaft (`x=8..55` -> `w_shaft=48`, `60 - 48 = 12px >= 8px` overhang!)
    for x in range(8, 56):
        nx = (x - cx_b) / 24.0
        y_st = int(round(28 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 11.0))
        for y in range(y_st, 64):
            if y == y_st:
                col = cv.c("kuro", 1)
            else:
                col = _ashlar_gothic_px(cv, x, y, seed=79)
                if nx > 0.35:
                    col = cv.c("stone", 2)
                elif nx < -0.35:
                    col = cv.c("stone", 5)
            cv.set(x, y, col)
    # Pointed belfry opening (`x=25..38, y=44..59`) revealing gleaming golden-amber abbey bell!
    cv.rect(25, 44, 38, 59, cv.c("kuro", 1))
    cv.rect(28, 48, 35, 55, cv.c("orange", 4))
    cv.rect(27, 54, 36, 56, cv.c("orange", 5))
    # Sculpted horned & winged stone gargoyles jutting from spire shoulders!
    for is_l, gx0 in [(True, 2), (False, 54)]:
        sc = cv.c("stone", 6 if is_l else 4)
        sh = cv.c("stone", 3 if is_l else 2)
        cv.rect(gx0, 33, gx0 + 7, 36, sc)
        cv.set(gx0 if is_l else gx0 + 7, 31, cv.c("white", 6))  # wing tip
        cv.set(gx0 + 1 if is_l else gx0 + 6, 32, sc)
        cv.hline(gx0, gx0 + 7, 37, sh)
    cv.save(parts_dir, "gm_belfry_spire_top")

    cv = reg("gm_belfry_drum_base", "tower_base", 4, 3, projection="radial_34", minEllipseSagPx=10, grounded=True)
    for x in range(8, 56):
        nx = (x - cx_b) / 24.0
        y_bot_c = int(round(35 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 12.0))
        y_plinth = int(round(25 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 8.0))
        for y in range(0, min(48, y_bot_c + 1)):
            if y >= y_bot_c - 1:
                col = cv.c("kuro", 1) if y == y_bot_c else cv.c("stone", 0)
            elif y >= y_plinth:
                col = cv.c("pavement", 2 if nx < 0 else 1)
            else:
                col = _ashlar_gothic_px(cv, x, y, seed=83)
                if nx > 0.35:
                    col = cv.c("stone", 2)
                elif nx < -0.35:
                    col = cv.c("stone", 5)
            cv.set(x, y, col)
    _paint_pointed_lancet(cv, 28, 6, 8, 18, blood_glass=True)
    cv.save(parts_dir, "gm_belfry_drum_base")

    # 25: `gm_chimney_tudor` (`1x2`, `chimney_topdown` — P9 `□` silver rim + `■` dark flue!)
    cv = reg("gm_chimney_tudor", "chimney_topdown", 1, 2)
    for y in range(1, 8):
        for x in range(2, 14):
            if 5 <= x <= 10 and 3 <= y <= 5:
                cv.set(x, y, cv.c("kuro", 1))  # L=32.5 <= 50
            elif y in (1, 2) or x == 2:
                cv.set(x, y, cv.c("white", 6))  # L=248 >= 95
            else:
                cv.set(x, y, cv.c("stone", 4 if x < 9 else 2))
    cv.hline(3, 12, 8, cv.c("stone", 1))
    for y in range(9, 30):
        for x in range(3, 13):
            spiral = ((x + y) % 4 == 0)
            cv.set(x, y, cv.c("brick", 4 if spiral else (3 if x < 8 else 1)))
    cv.hline(2, 13, 30, cv.c("stone", 2))
    cv.save(parts_dir, "gm_chimney_tudor")

    # 26: `gm_portal_gothic_4w` (`4x3` = 64x48, `grand_portal`, grounded=True — Triple Wrought-Iron Gate & C6 Threshold!)
    cv = reg("gm_portal_gothic_4w", "grand_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            if x <= 3 or x >= 60:
                cv.set(x, y, cv.c("stone", 5 if x <= 3 else 3))
            else:
                cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=89))
    # Text-free Blood-Crimson Heraldic Sign Plaque (`x=20..43, y=2..9`)
    cv.rect(20, 2, 43, 9, cv.c("stone", 6))
    cv.rect(22, 3, 41, 8, cv.c("red", 2))
    cv.rect(30, 4, 33, 7, cv.c("orange", 5))
    # Pointed Gothic triple-archivolt portal (`x=12..51, y=11..45`)
    for y in range(11, 46):
        for x in range(12, 52):
            dx = abs(x - 31.5)
            if y < 24:
                max_dx = 6.0 + ((y - 11) / 13.0) * 14.0
                if dx > max_dx + 3.0:
                    continue
                if dx > max_dx:
                    cv.set(x, y, cv.c("stone", 6 if x < 32 else 4))
                    continue
            elif dx > 17.5:
                cv.set(x, y, cv.c("stone", 6 if x < 32 else 4))
                continue
            # Wrought-iron vertical bars + crimson/candlelight glow behind grille!
            if int(x) % 4 == 0 or y in (24, 34):
                cv.set(x, y, cv.c("steel", 4 if y == 24 else 2))
            elif y < 24:
                cv.set(x, y, cv.c("red", 4 if (x + y) % 3 == 0 else 2))
            else:
                cv.set(x, y, cv.c("kuro", 1) if y > 30 else cv.c("orange", 3 if (x + y) % 4 == 0 else 1))
    # Flickering wall-sconce torches (`x=7..9` & `54..56, y=20..27`)
    for tx in (7, 54):
        cv.rect(tx, 20, tx + 2, 23, cv.c("orange", 5))
        cv.set(tx + 1, 19, cv.c("white", 6))
        cv.vline(tx + 1, 24, 28, cv.c("steel", 2))
    # Grounded outer obsidian jambs (`x=0..15` & `48..63`) + sunlit silver-stone threshold (`x=16..47`) for C6 Overbite!
    _paint_obsidian_plinth(cv, 0, 15, 42, 47)
    _paint_obsidian_plinth(cv, 48, 63, 42, 47)
    cv.rect(16, 44, 47, 45, cv.c("stone", 5))
    cv.rect(16, 46, 47, 47, cv.c("stone", 3))
    cv.save(parts_dir, "gm_portal_gothic_4w")

    # 27: `gm_cloister_crypt_4w` (`4x2` = 64x32, `piloti_bay`, grounded=True — Pointed Gothic Cloister & Blood Roses!)
    cv = reg("gm_cloister_crypt_4w", "piloti_bay", 4, 2, grounded=True)
    _paint_silver_cornice(cv, 0, 63, 0)
    for y in range(5, 32):
        for x in range(64):
            in_pier = (x <= 4) or (28 <= x <= 35) or (x >= 59)
            acx = 16.5 if x < 32 else 47.5
            dx = abs(x - acx)
            # Pointed Gothic arch opening (`y=7..31`, bottom `48px >= 16px` transparent!)
            in_spandrel = y < 17 and dx > 2.5 + ((y - 5) / 12.0) * 9.5
            if in_pier or in_spandrel:
                if y >= 27:
                    col = cv.c("kuro", 1) if y == 31 else (cv.c("stone", 0) if y == 30 else cv.c("pavement", 2))
                elif x in (0, 28, 59):
                    col = cv.c("stone", 6)
                elif x in (4, 35, 63):
                    col = cv.c("stone", 2)
                else:
                    col = _ashlar_gothic_px(cv, x, y, seed=97)
                cv.set(x, y, col)
    # Climbing blood-crimson roses on central pier (`x=27..36, y=14..26`)
    for ry in range(15, 26, 2):
        cv.set(29 + (ry % 4), ry, cv.c("foliage", 3))
        cv.set(30 + (ry % 3), ry - 1, cv.c("red", 4))
    cv.save(parts_dir, "gm_cloister_crypt_4w")

    # 28: `gm_skybridge_sighs_4w` (`4x3` = 64x48, `skybridge`, grounded=True — Enclosed Gothic Bridge of Sighs!)
    cv = reg("gm_skybridge_sighs_4w", "skybridge", 4, 3, grounded=True)
    # Pitched Prussian-slate bridge roof (`y=2..11`)
    for y in range(2, 12):
        for x in range(64):
            cv.set(x, y, cv.c("white", 5) if y == 2 else _slate_fishscale_px(cv, x, y, seed=103))
    # Enclosed ashlar corridor (`y=12..27`) with 3 barred Gothic trefoil windows!
    for y in range(12, 28):
        for x in range(64):
            cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=107))
    for wx in (8, 28, 48):
        _paint_pointed_lancet(cv, wx, 14, 8, 11, blood_glass=False)
    # Moulded stone bridge soffit arch (`y=28..47`, leaving `x=10..53` = `44px >= 24px` completely transparent at bottom!)
    for y in range(28, 48):
        for x in range(64):
            dx = abs(x - 31.5)
            arch_rx = 22.0
            if y < 38:
                in_arch = ((dx / arch_rx) ** 2 + ((38 - y) / 10.0) ** 2) <= 1.0
            else:
                in_arch = dx <= arch_rx
            if not in_arch:
                if y >= 44:
                    col = cv.c("kuro", 1) if y == 47 else (cv.c("stone", 0) if y == 46 else cv.c("pavement", 2))
                else:
                    col = cv.c("stone", 5 if dx > arch_rx + 3 else 3)
                cv.set(x, y, col)
    cv.save(parts_dir, "gm_skybridge_sighs_4w")

    # 29: `gm_stair_grand_4w` (`4x2` = 64x32, `terrace_stair`, grounded=True — C6 Overbite Silver-Stone Cathedral Stair!)
    cv = reg("gm_stair_grand_4w", "terrace_stair", 4, 2, grounded=True)
    for y in range(0, 32):
        for x in range(64):
            if x <= 6 or x >= 57:
                is_l = x <= 6
                if y <= 2:
                    cv.set(x, y, cv.c("white", 6 if is_l else 5))
                elif y >= 30:
                    cv.set(x, y, cv.c("kuro", 1) if y == 31 else cv.c("stone", 0))
                else:
                    cv.set(x, y, cv.c("stone", 5 if is_l else 3))
                continue
            sy = y % 6
            if y >= 30:
                cv.set(x, y, cv.c("kuro", 1) if y == 31 else cv.c("stone", 0))
            elif sy == 0:
                cv.set(x, y, cv.c("white", 6 if x < 34 else 5))
            elif sy in (1, 2, 3):
                # Subtle crimson carpet runner down the center (`x=24..39`)!
                if 24 <= x <= 39:
                    cv.set(x, y, cv.c("orange", 4) if x in (24, 39) else cv.c("red", 3 if sy == 1 else 2))
                else:
                    cv.set(x, y, cv.c("stone", 5 if sy == 1 else 4))
            else:
                if 24 <= x <= 39:
                    cv.set(x, y, cv.c("red", 1))
                else:
                    cv.set(x, y, cv.c("stone", 3))
    cv.save(parts_dir, "gm_stair_grand_4w")

    # 30: `gm_terrace_obsidian_2w` (`2x2` = 32x32, `wall_fence`, grounded=True — Obsidian Balustrade & Wrought-Iron Spikes!)
    cv = reg("gm_terrace_obsidian_2w", "wall_fence", 2, 2, grounded=True)
    # Wrought-iron gothic spear railing along top (`y=0..6`)
    for x in range(0, 32, 4):
        cv.vline(x + 1, 1, 6, cv.c("steel", 3))
        cv.set(x + 1, 0, cv.c("white", 6))
    cv.hline(0, 31, 4, cv.c("steel", 2))
    cv.rect(0, 7, 31, 10, cv.c("stone", 5))
    cv.hline(0, 31, 7, cv.c("white", 6))
    _paint_obsidian_plinth(cv, 0, 31, 11, 31)
    # Recessed gothic blind-arch niche (`x=10..21, y=14..26`) with crimson rose offering
    cv.rect(11, 15, 20, 26, cv.c("kuro", 1))
    cv.set(15, 23, cv.c("red", 4))
    cv.set(16, 24, cv.c("foliage", 3))
    cv.save(parts_dir, "gm_terrace_obsidian_2w")

    # ==========================================================================
    # 31-49: Gothic Estate & Village Everyday Modular Parts
    # ==========================================================================

    # 31: `gm_clock_belfry_top_4w` (`4x4`, `tower_top`, `radial_34` — Midnight Clocktower Spire!)
    cv = reg("gm_clock_belfry_top_4w", "tower_top", 4, 4, projection="radial_34")
    cv.vline(31, 0, 5, cv.c("white", 6))
    cv.hline(28, 35, 2, cv.c("steel", 5))
    cv.set(28, 1, cv.c("white", 6))
    cv.set(35, 1, cv.c("white", 6))
    for y in range(5, 28):
        t_cone = ((y - 5) / 22.0) ** 1.12
        hw = 1.5 + t_cone * 28.0
        xl, xr = int(round(cx_b - hw)), int(round(cx_b + hw))
        for x in range(max(2, xl), min(61, xr) + 1):
            nx = (x - cx_b) / max(1.0, hw)
            cv.set(x, y, _slate_fishscale_px(cv, x, y, tone=(1 if nx < -0.2 else (-1 if nx > 0.25 else 0)), seed=113))
    for x in range(2, 62):
        nx = (x - cx_b) / 29.5
        y_lip = int(round(27 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 12.0))
        for y in range(27, y_lip + 1):
            cv.set(x, y, cv.c("stone", 5 if nx < 0 else 3) if y == y_lip else _slate_fishscale_px(cv, x, y, tone=(1 if nx < -0.2 else (-1 if nx > 0.25 else 0)), seed=113))
    for x in range(8, 56):
        nx = (x - cx_b) / 24.0
        y_st = int(round(28 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 11.0))
        for y in range(y_st, 64):
            if y == y_st:
                col = cv.c("kuro", 1)
            else:
                col = _ashlar_gothic_px(cv, x, y, seed=119)
                if nx > 0.35:
                    col = cv.c("stone", 2)
                elif nx < -0.35:
                    col = cv.c("stone", 5)
            cv.set(x, y, col)
    # Glowing Moonlit Midnight Clock Dial (`cx=31.5, cy=51.0, r=7.5`)
    for y in range(43, 60):
        for x in range(23, 41):
            d = math.hypot(x - 31.5, y - 51.0)
            if 6.2 <= d <= 7.8:
                cv.set(x, y, cv.c("orange", 4 if x < 32 else 3))
            elif d < 6.2:
                cv.set(x, y, cv.c("white", 6 if d < 4.5 else 5))
    cv.vline(31, 45, 51, cv.c("kuro", 1))
    cv.hline(31, 35, 51, cv.c("red", 3))
    cv.save(parts_dir, "gm_clock_belfry_top_4w")

    # 32-35: Compact 2h Prussian-Slate Cottage Hip Roof (`2x2` ends `hip_34`, `1x2` mids)
    for side in ("l", "r"):
        pid = f"gm_roof_cottage_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 2, projection="hip_34", minSideEavePx=20)
        is_l = side == "l"
        for y in range(2, 27):
            outer = int(round((1.0 - (y - 2) / 8.0) * 18)) if y < 10 else 0
            rib = int(round(20 * (1.0 - (y - 2) / 24.0) + 2))
            if is_l:
                for x in range(outer, 32):
                    if y <= 4 and x >= rib:
                        col = cv.c("stone", 5 if y == 2 else 4)
                    elif x in (rib - 1, rib):
                        col = cv.c("stone", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("kawara", 1) if x == outer else _slate_fishscale_px(cv, x, y, tone=1, seed=127)
                    else:
                        col = _slate_fishscale_px(cv, x, y, tone=0, seed=127)
                    cv.set(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 4 and x <= rib_r:
                        col = cv.c("stone", 5 if y == 2 else 3)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("stone", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("kawara", 1) if x == x_end else _slate_fishscale_px(cv, x, y, tone=-1, seed=127)
                    else:
                        col = _slate_fishscale_px(cv, x, y, tone=0, seed=127)
                    cv.set(x, y, col)
        _paint_silver_cornice(cv, 0, 31, 27)
        cv.save(parts_dir, pid)

    for var in ("A", "B"):
        pid = f"gm_roof_cottage_m{var}"
        cv = reg(pid, "roof_mid", 1, 2)
        for x in range(16):
            cv.set(x, 2, cv.c("white", 6) if x % 4 == 1 else cv.c("stone", 5))
            cv.set(x, 3, cv.c("stone", 4))
        for y in range(4, 27):
            for x in range(16):
                cv.set(x, y, _slate_fishscale_px(cv, x, y, tone=0, seed=127 if var == "A" else 139))
        if var == "B":
            for x in range(4, 12):
                ty = 10 + int(abs(x - 7.5) * 1.0)
                cv.set(x, ty, cv.c("white", 6 if x < 8 else 4))
            cv.rect(5, 14, 10, 23, cv.c("stone", 4))
            _paint_pointed_lancet(cv, 6, 15, 4, 8, blood_glass=True)
        _paint_silver_cornice(cv, 0, 15, 27)
        cv.save(parts_dir, pid)

    # 36-40: Poison-Flora Wrought-Iron Glass Conservatory Roof (`2x2`/`1x2`), Cupola (`3x3`), Arcade & Portal (`3x2`)
    def _poison_glass_px(cv: Canvas, x: int, y: int, tone: int = 0) -> RGBA:
        if x % 8 == 0 or y in (11, 20):
            return cv.c("steel", 4 if tone >= 0 else 2)
        if ((x + y) % 9 in (0, 1)) and y < 17 and tone >= 0:
            return cv.c("glass", 6)
        if y >= 16 and ((x * 3 + y) % 6 in (0, 1)):
            return cv.c("pink", 3) if (x + y) % 4 == 0 else cv.c("foliage", 3 if tone >= 0 else 2)
        return cv.c("glass", 4 if tone > 0 else (3 if tone == 0 else 1))

    for side in ("l", "r"):
        pid = f"gm_roof_glass_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 2, projection="hip_34", minSideEavePx=20)
        is_l = side == "l"
        for y in range(2, 27):
            outer = int(round((1.0 - (y - 2) / 8.0) * 18)) if y < 10 else 0
            rib = int(round(20 * (1.0 - (y - 2) / 24.0) + 2))
            if is_l:
                for x in range(outer, 32):
                    if y <= 4 and x >= rib:
                        col = cv.c("steel", 5 if y == 2 else 3)
                    elif x in (rib - 1, rib):
                        col = cv.c("white", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("steel", 2) if x == outer else _poison_glass_px(cv, x, y, tone=1)
                    else:
                        col = _poison_glass_px(cv, x, y, tone=0)
                    cv.set(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 4 and x <= rib_r:
                        col = cv.c("steel", 5 if y == 2 else 3)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("steel", 4 if x == rib_r else 2)
                    elif x > rib_r + 1:
                        col = cv.c("steel", 1) if x == x_end else _poison_glass_px(cv, x, y, tone=-1)
                    else:
                        col = _poison_glass_px(cv, x, y, tone=0)
                    cv.set(x, y, col)
        _paint_silver_cornice(cv, 0, 31, 27)
        cv.save(parts_dir, pid)

    for var in ("A", "B"):
        pid = f"gm_roof_glass_m{var}"
        cv = reg(pid, "roof_mid", 1, 2)
        for x in range(16):
            cv.set(x, 2, cv.c("white", 6) if x % 4 == 1 else cv.c("steel", 4))
            cv.set(x, 3, cv.c("steel", 2))
        for y in range(4, 27):
            for x in range(16):
                col = _poison_glass_px(cv, x + (3 if var == "B" else 0), y, tone=0)
                if var == "B" and 5 <= x <= 10 and 11 <= y <= 17:
                    col = cv.c("steel", 5) if (x in (5, 10) or y in (11, 17)) else cv.c("pink", 4)
                cv.set(x, y, col)
        _paint_silver_cornice(cv, 0, 15, 27)
        cv.save(parts_dir, pid)

    cv = reg("gm_conservatory_cupola_3w", "crown", 3, 3, projection="pavilion_34", minSideEavePx=10)
    cv.vline(23, 0, 3, cv.c("white", 6))
    cv.hline(21, 26, 2, cv.c("steel", 4))
    for y in range(4, 27):
        inset = max(0, (11 - y) * 2) if y < 11 else 0
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if y in (4, 26) or x in (xl, xr):
                cv.set(x, y, cv.c("steel", 5 if x < 24 else 2))
            else:
                cv.set(x, y, _poison_glass_px(cv, x, y, tone=(1 if x < 16 else (-1 if x > 32 else 0))))
    for y in range(27, 48):
        for x in range(7, 41):
            if y >= 45:
                cv.set(x, y, cv.c("stone", 5 if y == 45 else 3))
            elif x in (7, 8, 23, 24, 39, 40):
                cv.set(x, y, cv.c("steel", 4 if x < 25 else 2))
            else:
                cv.set(x, y, cv.c("pink", 4) if (y >= 39 and (x + y) % 3 == 0) else cv.c("glass", 4 if x < 24 else 2))
    cv.save(parts_dir, "gm_conservatory_cupola_3w")

    cv = reg("gm_arcade_conservatory_3w", "arcade_bay", 3, 2, grounded=True)
    _paint_silver_cornice(cv, 0, 47, 0)
    for y in range(5, 27):
        for x in range(48):
            if x in (0, 1, 2, 22, 23, 24, 45, 46, 47):
                cv.set(x, y, cv.c("stone", 5 if x % 22 == 0 else 3))
            elif x % 8 == 0 or y == 14:
                cv.set(x, y, cv.c("steel", 3))
            elif y >= 18 and ((x + y) % 3 == 0):
                cv.set(x, y, cv.c("red", 4) if x % 5 == 0 else cv.c("foliage", 3))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 7 == 0 else 2))
    _paint_obsidian_plinth(cv, 0, 47, 27, 31)
    cv.save(parts_dir, "gm_arcade_conservatory_3w")

    cv = reg("gm_portal_conservatory_3w", "portal", 3, 2, grounded=True)
    _paint_silver_cornice(cv, 0, 47, 0)
    for y in range(5, 28):
        for x in range(48):
            if x <= 6 or x >= 41:
                cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=151))
            elif x in (7, 8, 39, 40) or y in (5, 6):
                cv.set(x, y, cv.c("stone", 6 if x < 24 else 3))
            elif x in (23, 24) or y == 16:
                cv.set(x, y, cv.c("steel", 4))
            else:
                cv.set(x, y, cv.c("pink", 4) if (y >= 20 and (x + y) % 4 == 0) else cv.c("glass", 4 if x < 24 else 2))
    # Iron nightshade crest plaque (`x=16..31, y=1..5`)
    cv.rect(16, 1, 31, 5, cv.c("steel", 2))
    cv.rect(22, 2, 25, 4, cv.c("pink", 4))
    _paint_obsidian_plinth(cv, 0, 8, 27, 31)
    _paint_obsidian_plinth(cv, 39, 47, 27, 31)
    cv.rect(9, 28, 38, 29, cv.c("stone", 5))
    cv.hline(9, 38, 30, cv.c("stone", 1))
    cv.hline(9, 38, 31, cv.c("kuro", 1))
    cv.save(parts_dir, "gm_portal_conservatory_3w")

    # 41-42: Caretaker Gate-Lodge Portal (`4x2`) & Wrought-Iron Canopy Annex (`3x3`)
    cv = reg("gm_portal_lodge_4w", "portal", 4, 2, grounded=True)
    for y in range(28):
        for x in range(64):
            cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=163))
    cv.rect(22, 1, 41, 6, cv.c("stone", 5))
    cv.rect(24, 2, 39, 5, cv.c("steel", 2))
    cv.rect(30, 3, 33, 4, cv.c("orange", 5))
    _paint_pointed_lancet(cv, 5, 8, 10, 15, blood_glass=False)
    _paint_pointed_lancet(cv, 49, 8, 10, 15, blood_glass=False)
    cv.rect(21, 8, 42, 27, cv.c("stone", 6))
    for y in range(10, 28):
        for x in range(23, 41):
            if x in (31, 32):
                cv.set(x, y, cv.c("kuro", 1))
            elif y in (14, 22):
                cv.set(x, y, cv.c("steel", 4))
            else:
                cv.set(x, y, cv.c("wood", 3 if x < 32 else 2))
    _paint_obsidian_plinth(cv, 0, 21, 27, 31)
    _paint_obsidian_plinth(cv, 42, 63, 27, 31)
    cv.rect(22, 28, 41, 29, cv.c("stone", 4))
    cv.hline(22, 41, 30, cv.c("stone", 0))
    cv.hline(22, 41, 31, cv.c("kuro", 1))
    cv.save(parts_dir, "gm_portal_lodge_4w")

    cv = reg("gm_canopy_lodge_3w", "arcade_bay", 3, 3, grounded=True)
    for y in range(4, 17):
        for x in range(48):
            cv.set(x, y, cv.c("stone", 5) if y == 4 else _slate_fishscale_px(cv, x, y, seed=173))
    _paint_silver_cornice(cv, 0, 47, 17)
    cv.rect(0, 22, 47, 42, cv.c("kuro", 2))
    for px0 in (0, 22, 44):
        cv.rect(px0, 22, min(47, px0 + 3), 42, cv.c("stone", 5))
    # Wrought-iron graveyard spear grilles + glowing amber watchman's lantern (`x=10..13, y=25..31`)
    for gx in range(5, 44, 4):
        cv.vline(gx, 28, 42, cv.c("steel", 3))
        cv.set(gx, 27, cv.c("white", 6))
    cv.rect(10, 26, 13, 30, cv.c("orange", 5))
    cv.hline(9, 14, 25, cv.c("steel", 4))
    _paint_obsidian_plinth(cv, 0, 47, 43, 47)
    cv.save(parts_dir, "gm_canopy_lodge_3w")

    # 43-44: Bloodmoon Alchemist Apothecary Gable (`4x2`) & Shopfront Portal (`4x2`)
    cv = reg("gm_gable_apothecary_4w", "gable_front", 4, 2)
    for y in range(32):
        for x in range(64):
            dx = abs(x - 31.5)
            rake_y = int(dx * 0.78)
            if y < rake_y:
                cv.set(x, y, cv.c("kawara", 4 if (x + y) % 3 != 0 else 3) if x < 32 else cv.c("kawara", 2 if (x + y) % 3 != 0 else 1))
            elif rake_y <= y <= rake_y + 2:
                cv.set(x, y, cv.c("stone", 6 if x < 32 else 4))
            else:
                cv.set(x, y, _ashlar_gothic_px(cv, x, y, crimson=True, seed=181))
    # Glowing Crimson Bloodmoon & Alembic Roundel (`cx=31.5, cy=19.5, r=6.5`)
    for y in range(12, 27):
        for x in range(24, 40):
            d = math.hypot(x - 31.5, y - 19.5)
            if 5.2 <= d <= 6.6:
                cv.set(x, y, cv.c("stone", 6 if x < 32 else 3))
            elif d < 5.2:
                cv.set(x, y, cv.c("orange", 5) if (x < 31 and d > 2.2) else cv.c("red", 4))
    cv.hline(0, 63, 30, cv.c("stone", 5))
    cv.hline(0, 63, 31, cv.c("stone", 2))
    cv.save(parts_dir, "gm_gable_apothecary_4w")

    cv = reg("gm_portal_apothecary_4w", "portal", 4, 2, grounded=True)
    for y in range(28):
        for x in range(64):
            cv.set(x, y, _ashlar_gothic_px(cv, x, y, crimson=True, seed=191))
    cv.rect(21, 1, 42, 6, cv.c("stone", 6))
    cv.rect(23, 2, 40, 5, cv.c("red", 2))
    cv.rect(30, 3, 33, 4, cv.c("teal", 4))
    # Glowing potion-vial leaded display windows (`x=4..18` & `x=45..59, y=9..23`)
    for wx0 in (4, 45):
        cv.rect(wx0, 9, wx0 + 14, 23, cv.c("stone", 5))
        cv.rect(wx0 + 1, 10, wx0 + 13, 22, cv.c("kuro", 2))
        cv.rect(wx0 + 2, 16, wx0 + 5, 21, cv.c("red", 4))
        cv.rect(wx0 + 6, 15, wx0 + 8, 21, cv.c("teal", 4))
        cv.rect(wx0 + 9, 17, wx0 + 12, 21, cv.c("orange", 5))
    cv.rect(21, 8, 42, 27, cv.c("stone", 6))
    for y in range(10, 28):
        for x in range(23, 41):
            if x in (31, 32):
                cv.set(x, y, cv.c("kuro", 1))
            elif 11 <= y <= 16 and x not in (23, 30, 33, 40):
                cv.set(x, y, cv.c("red", 4 if (x + y) % 2 == 0 else 3))
            else:
                cv.set(x, y, cv.c("wood", 3 if x < 32 else 2))
    _paint_obsidian_plinth(cv, 0, 21, 27, 31)
    _paint_obsidian_plinth(cv, 42, 63, 27, 31)
    cv.rect(22, 28, 41, 29, cv.c("stone", 4))
    cv.hline(22, 41, 30, cv.c("stone", 0))
    cv.hline(22, 41, 31, cv.c("kuro", 1))
    cv.save(parts_dir, "gm_portal_apothecary_4w")

    # 45-47: Compact 3w Gothic Gable Wing (`gm_gable_wing_3w_val`, `gm_gable_wing_3w_front`) & Raven Coaching Tavern Portal (`4x2`)
    def _diag_gothic_3w_px(cv: Canvas, x: int, y: int) -> RGBA:
        cx = 23.5
        dx = abs(x - cx)
        if x in (23, 24):
            return cv.c("white", 6 if x == 23 else 4)
        diag = (y + (int(dx) if x < cx else -int(dx))) % 4
        if x < 23:
            return cv.c("stone", 6) if x <= 1 else cv.c("kawara", 3 if diag == 0 else (6 if diag == 1 else 5))
        return cv.c("stone", 3) if x >= 46 else cv.c("kawara", 1 if diag == 0 else (3 if diag == 1 else 2))

    cv = reg("gm_gable_wing_3w_val", "gable_valley", 3, 2)
    for y in range(32):
        half_w = min(24, 4 + int(y * 0.72))
        x0, x1 = 24 - half_w, 23 + half_w
        for x in range(max(0, x0), min(48, x1 + 1)):
            if x in (x0, x0 + 1) and y < 28:
                cv.set(x, y, cv.c("kawara", 2))
            elif x in (x1 - 1, x1) and y < 28:
                cv.set(x, y, cv.c("kawara", 1))
            else:
                cv.set(x, y, _diag_gothic_3w_px(cv, x, y))
    cv.save(parts_dir, "gm_gable_wing_3w_val")

    cv = reg("gm_gable_wing_3w_front", "gable_front", 3, 2)
    for y in range(32):
        for x in range(48):
            dx = abs(x - 23.5)
            rake_y = int(dx * 0.80)
            if y < rake_y:
                cv.set(x, y, _diag_gothic_3w_px(cv, x, y))
            elif rake_y <= y <= rake_y + 2:
                cv.set(x, y, cv.c("stone", 6 if x < 24 else 4))
            else:
                cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=199))
    _paint_pointed_lancet(cv, 20, 13, 8, 15, blood_glass=False)
    cv.hline(0, 47, 30, cv.c("stone", 5))
    cv.hline(0, 47, 31, cv.c("stone", 2))
    cv.save(parts_dir, "gm_gable_wing_3w_front")

    cv = reg("gm_portal_raven_inn_4w", "portal", 4, 2, grounded=True)
    for y in range(28):
        for x in range(64):
            cv.set(x, y, _ashlar_gothic_px(cv, x, y, seed=211))
    # Wrought-iron Black Raven crest signboard (`x=20..43, y=1..6`)
    cv.rect(20, 1, 43, 6, cv.c("stone", 6))
    cv.rect(22, 2, 41, 5, cv.c("orange", 4))
    cv.rect(29, 2, 34, 4, cv.c("kuro", 1))
    _paint_pointed_lancet(cv, 4, 8, 12, 16, blood_glass=False)
    _paint_pointed_lancet(cv, 48, 8, 12, 16, blood_glass=False)
    cv.rect(20, 8, 43, 27, cv.c("stone", 6))
    for y in range(10, 28):
        for x in range(22, 42):
            if x in (31, 32):
                cv.set(x, y, cv.c("kuro", 1))
            elif 11 <= y <= 16 and x not in (22, 30, 33, 41):
                cv.set(x, y, cv.c("orange", 5 if (x + y) % 2 == 0 else 4))
            else:
                cv.set(x, y, cv.c("wood", 3 if x < 32 else 2))
    _paint_obsidian_plinth(cv, 0, 20, 27, 31)
    _paint_obsidian_plinth(cv, 43, 63, 27, 31)
    cv.rect(21, 28, 42, 29, cv.c("stone", 4))
    cv.hline(21, 42, 30, cv.c("stone", 0))
    cv.hline(21, 42, 31, cv.c("kuro", 1))
    cv.save(parts_dir, "gm_portal_raven_inn_4w")

    return defs


# ==============================================================================
# 5 Multi-Topology Gothic Manor Compounds
# ==============================================================================

def build_gothic_kit_spec(parts: list[dict[str, Any]]) -> dict[str, Any]:
    mansard_deck = {
        "nw": "gm_deck_nw",
        "n": ["gm_deck_n"],
        "ne": "gm_deck_ne",
        "w_edge": ["gm_deck_w"],
        "center": ["gm_deck_c"],
        "e_edge": ["gm_deck_e"],
        "sw": "gm_deck_sw",
        "s": ["gm_deck_s"],
        "se": "gm_deck_se",
    }

    compounds: list[dict[str, Any]] = [
        # 1. Vampire Rose Manor (`cruciform_portico`, XL 16x12 = 192 cells)
        {
            "id": "gm-bgen-vampire-rose-manor",
            "name": "뱀파이어 장미창 대저택",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "labels": {"ko": "장미창 대저택", "en": "ROSE MANOR", "ja": "薔薇窓の館", "zh": "玫瑰窗庄园"},
            "description": "석재 난간 평옥상 맨사드 지붕과 핏빛 장미창이 빛나는 중앙 돌출 고딕 포티코, 측면 아치 회랑과 붉은 융단 대계단을 갖춘 뱀파이어 영주의 대저택.",
            "tags": ["gothic", "vampire", "manor", "mansard", "rose-window"],
            "passableCells": [
                [0, 10], [1, 10], [2, 10], [3, 10], [4, 10], [5, 10],
                [10, 10], [11, 10], [12, 10], [13, 10], [14, 10], [15, 10],
                [0, 11], [1, 11], [2, 11], [3, 11], [4, 11], [5, 11],
                [10, 11], [11, 11], [12, 11], [13, 11], [14, 11], [15, 11],
            ],
            "stamps": [
                {"part": "gm_chimney_tudor", "x": 2, "y": 0},
                {"part": "gm_chimney_tudor", "x": 13, "y": 0},
                {"macro": "deck_9slice", "x": 1, "y": 1, "w": 14, "h": 3, **mansard_deck},
                {"macro": "wall_span", "x": 1, "y": 4, "w": 14, "left": "gm_mansard_m", "mids": ["gm_mansard_m"], "right": "gm_mansard_m"},
                # 2F & 1F Cruciform Wings (`x=0..15, y=6..9`) + Flanking Cloister Piloti Arcades (`x=0..3` & `12..15`)
                {"macro": "wall_span", "x": 0, "y": 6, "w": 16, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"part": "gm_cloister_crypt_4w", "x": 0, "y": 8},
                {"part": "gm_wall_crimson_mB", "x": 4, "y": 8},
                {"part": "gm_wall_lancet_mA", "x": 5, "y": 8},
                {"part": "gm_plinth_obsidian_m", "x": 4, "y": 9},
                {"part": "gm_plinth_obsidian_m", "x": 5, "y": 9},
                {"part": "gm_wall_lancet_mA", "x": 10, "y": 8},
                {"part": "gm_wall_crimson_mB", "x": 11, "y": 8},
                {"part": "gm_plinth_obsidian_m", "x": 10, "y": 9},
                {"part": "gm_plinth_obsidian_m", "x": 11, "y": 9},
                {"part": "gm_cloister_crypt_4w", "x": 12, "y": 8},
                # Central Projecting Rose-Window Portico (`x=6..9, y=2..11`)
                {"macro": "gable_wing", "x": 6, "y": 2, "valley": "gm_gable_valley_4w", "slope": "gm_gable_slope_4w", "slopeRows": 1, "front": "gm_gable_rose_4w"},
                {"part": "gm_portal_gothic_4w", "x": 6, "y": 7},
                {"part": "gm_stair_grand_4w", "x": 6, "y": 10},
            ],
        },
        # 2. Gargoyle Belfry Gothic Abbey (`asymmetric_tower_l`, L 13x11 = 143 cells)
        {
            "id": "gm-bgen-gargoyle-belfry-abbey",
            "name": "가고일 종루 고딕 대수도원",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 11,
            "door": {"dx": 7, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "labels": {"ko": "가고일 수도원", "en": "BELFRY ABBEY", "ja": "鐘楼修道院", "zh": "石像鬼修道院"},
            "description": "날개 달린 가고일과 청동 종이 걸린 3/4 원추형 고층 첨탑 종루가 좌측 전면에 솟아오르고 장미창 부벽 본당이 이어진 고딕 대수도원.",
            "tags": ["gothic", "abbey", "belfry", "gargoyle", "cathedral"],
            "passableCells": [[4, 10], [5, 10], [6, 10], [7, 10], [8, 10], [9, 10], [10, 10], [11, 10], [12, 10]],
            "stamps": [
                {"part": "gm_chimney_tudor", "x": 11, "y": 1},
                # Start nave at `x=3` (`w=10`) behind the belfry's right margin so there is 0px background slit!
                {"macro": "ridge_span", "x": 3, "y": 2, "w": 10, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mA", "gm_roof_gothic_mB"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 3, "y": 5, "w": 10, "left": "gm_wall_lancet_mA", "mids": ["gm_wall_crimson_mB", "gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"macro": "wall_span", "x": 3, "y": 7, "w": 10, "left": "gm_wall_crimson_mB", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 3, "y": 9, "w": 10, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"macro": "gable_wing", "x": 6, "y": 2, "valley": "gm_gable_valley_4w", "slope": "gm_gable_slope_4w", "slopeRows": 1, "front": "gm_gable_rose_4w"},
                {"part": "gm_portal_gothic_4w", "x": 6, "y": 7},
                # Left Forward Gargoyle Belfry Tower (`x=0..3, y=0..10`)
                {"part": "gm_belfry_drum_base", "x": 0, "y": 4},
                {"part": "gm_belfry_drum_base", "x": 0, "y": 6},
                {"part": "gm_belfry_drum_base", "x": 0, "y": 8},
                {"part": "gm_belfry_spire_top", "x": 0, "y": 0},
            ],
        },
        # 3. Wrought-Iron Crypt Cloister (`cloister_quad`, L 12x10 = 120 cells)
        {
            "id": "gm-bgen-wrought-crypt-cloister",
            "name": "흑철 회랑 납골 성소",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 7, "w": 2, "h": 1},
            "labels": {"ko": "납골 회랑성소", "en": "CRYPT CLOISTER", "ja": "納骨回廊", "zh": "墓穴回廊"},
            "description": "뾰족 아치 석조 열주와 핏빛 장미 덩굴이 ㅁ자로 중정을 에워싸고 정면 삼중 흑철 대문이 달린 고딕 납골 성소.",
            "tags": ["gothic", "crypt", "cloister", "courtyard", "sanctuary"],
            "passableCells": [
                [4, 4], [5, 4], [6, 4], [7, 4],
                [4, 5], [5, 5], [6, 5], [7, 5],
            ],
            "stamps": [
                # Rear North Chancel (`x=2..9, y=0..3`)
                {"macro": "wall_span", "x": 2, "y": 0, "w": 8, "left": "gm_mansard_m", "mids": ["gm_mansard_m"], "right": "gm_mansard_m"},
                {"part": "gm_cloister_crypt_4w", "x": 2, "y": 2},
                {"part": "gm_cloister_crypt_4w", "x": 6, "y": 2},
                # West & East Cloister Wings (`x=0..3` & `x=8..11, y=1..5`) framing central open courtyard `x=4..7, y=4..5`!
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 4, "left": "gm_roof_gothic_l", "mids": [], "right": "gm_roof_gothic_r"},
                {"part": "gm_cloister_crypt_4w", "x": 0, "y": 4},
                {"macro": "ridge_span", "x": 8, "y": 1, "w": 4, "left": "gm_roof_gothic_l", "mids": [], "right": "gm_roof_gothic_r"},
                {"part": "gm_cloister_crypt_4w", "x": 8, "y": 4},
                # South Front Cloister & Flush Rose-Pediment Portal (`x=0..11, y=6..9`)
                {"macro": "wall_span", "x": 0, "y": 6, "w": 12, "left": "gm_mansard_m", "mids": ["gm_mansard_m"], "right": "gm_mansard_m"},
                {"part": "gm_cloister_crypt_4w", "x": 0, "y": 8},
                {"part": "gm_cloister_crypt_4w", "x": 8, "y": 8},
                {"part": "gm_gable_rose_4w", "x": 4, "y": 6},
                {"part": "gm_portal_gothic_4w", "x": 4, "y": 7},
            ],
        },
        # 4. Closed Gothic Sanatorium Twin Wards & Bridge of Sighs (`skybridge_twin`, L 14x10 = 140 cells)
        {
            "id": "gm-bgen-sanatorium-skybridge",
            "name": "폐쇄된 고딕 요양원 쌍둥이 병동",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 7, "w": 2, "h": 1},
            "labels": {"ko": "고딕 요양원", "en": "SANATORIUM", "ja": "廃療養院", "zh": "哥特疗养院"},
            "description": "창살 달린 석조 탄식의 다리가 1층 안개 낀 포석 골목 위로 좌우 쌍둥이 격리 병동을 연결하는 폐쇄된 고딕 요양원.",
            "tags": ["gothic", "sanatorium", "asylum", "skybridge", "mystery"],
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "stamps": [
                # Left West Sanatorium Ward (`x=0..4, y=0..9`)
                {"part": "gm_chimney_tudor", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mB"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 5, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_crimson_mB", "gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"part": "gm_plinth_obsidian_m", "x": 4, "y": 8},
                {"part": "gm_plinth_obsidian_m", "x": 4, "y": 9},
                {"part": "gm_portal_gothic_4w", "x": 0, "y": 7},
                # 2F Enclosed Stone Bridge of Sighs (`x=5..8, y=5..7`) over open misty breezeway!
                {"part": "gm_skybridge_sighs_4w", "x": 5, "y": 5},
                # Right East Sanatorium Ward (`x=9..13, y=2..9`)
                {"part": "gm_chimney_tudor", "x": 12, "y": 1},
                {"macro": "ridge_span", "x": 9, "y": 2, "w": 5, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mA"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 9, "y": 5, "w": 5, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_crimson_mB", "gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"macro": "wall_span", "x": 9, "y": 7, "w": 5, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 9, "y": 9, "w": 5, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
            ],
        },
        # 5. Bloodmoon Hilltop Mausoleum Terrace (`terrace_acropolis`, L 13x10 = 130 cells)
        {
            "id": "gm-bgen-bloodmoon-mausoleum-terrace",
            "name": "혈월 언덕 대영묘 제단",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 3, "w": 2, "h": 1},
            "labels": {"ko": "혈월 대영묘", "en": "MAUSOLEUM", "ja": "血月の大霊廟", "zh": "血月大陵墓"},
            "description": "창살 난간이 둘러진 2단 흑요석 축대와 붉은 융단 광폭 석계단 꼭대기에 장미창 삼중 철문 성소가 자리한 혈월 대영묘.",
            "tags": ["gothic", "mausoleum", "terrace", "altar", "crypt"],
            "passableCells": [
                [0, 6], [0, 7], [12, 6], [12, 7], [12, 8], [12, 9],
                [5, 6], [6, 6], [5, 7], [6, 7], [5, 8], [6, 8], [5, 9], [6, 9],
            ],
            "stamps": [
                # Upper Mausoleum Sanctuary (`x=2..10, y=0..5`)
                {"macro": "ridge_span", "x": 2, "y": 0, "w": 9, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mA", "gm_roof_gothic_mB"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 2, "y": 3, "w": 9, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_crimson_mB", "gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 2, "y": 5, "w": 9, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"macro": "gable_wing", "x": 4, "y": 0, "valley": "gm_gable_valley_4w", "slope": "gm_gable_slope_4w", "slopeRows": 0, "front": "gm_gable_rose_4w"},
                {"part": "gm_portal_gothic_4w", "x": 4, "y": 3},
                # Tier-1 Obsidian Retaining Terrace (`x=2..9, y=6..7`) + Upper Grand Stair (`x=4..7, y=6..7`)
                {"part": "gm_terrace_obsidian_2w", "x": 2, "y": 6},
                {"part": "gm_terrace_obsidian_2w", "x": 8, "y": 6},
                {"part": "gm_stair_grand_4w", "x": 4, "y": 6},
                # Tier-2 Lower Obsidian Retaining Terrace (`x=0..11, y=8..9`) + Lower Grand Stair (`x=4..7, y=8..9`)
                {"part": "gm_terrace_obsidian_2w", "x": 0, "y": 8},
                {"part": "gm_terrace_obsidian_2w", "x": 2, "y": 8},
                {"part": "gm_terrace_obsidian_2w", "x": 8, "y": 8},
                {"part": "gm_terrace_obsidian_2w", "x": 10, "y": 8},
                {"part": "gm_stair_grand_4w", "x": 4, "y": 8},
            ],
        },
        # 6. Midnight Clocktower Belfry Wing (`asymmetric_tower_l`, L 10x8 = 80 cells)
        {
            "id": "gm-bgen-clocktower-belfry-wing",
            "name": "자정 괘종 종탑 별관",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 2, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "자정 괘종별관", "en": "CLOCK BELFRY", "ja": "真夜中の時計塔", "zh": "午夜钟楼别馆"},
            "description": "자정을 가리키는 월광 괘종시계 원추 첨탑이 우측에 솟고 프러시안 슬레이트 석조 별관이 결합된 고딕 종탑 별관.",
            "tags": ["gothic", "clocktower", "belfry", "annex", "estate"],
            "stamps": [
                {"part": "gm_chimney_tudor", "x": 1, "y": 1},
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 7, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mA", "gm_roof_gothic_mB"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 7, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_lancet_mA"},
                {"macro": "band_span", "x": 0, "y": 7, "w": 7, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"part": "gm_portal_lodge_4w", "x": 1, "y": 6},
                {"part": "gm_belfry_drum_base", "x": 6, "y": 3},
                {"part": "gm_belfry_drum_base", "x": 6, "y": 5},
                {"part": "gm_clock_belfry_top_4w", "x": 6, "y": 0},
            ],
        },
        # 7. Poison-Flora Wrought-Iron Glass Conservatory (`arcade_hall`, M 9x7 = 63 cells)
        {
            "id": "gm-bgen-poison-glass-conservatory",
            "name": "독초 연철 유리 온실동",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "독초 유리온실", "en": "NIGHTSHADE", "ja": "毒草鉄硝子温室", "zh": "毒草铁艺温室"},
            "description": "팔각 연철 유리 채광 돔 아래 벨라도나와 핏빛 야생화가 비치는 3연 아치 유리 회랑을 갖춘 고딕 독초 온실동.",
            "tags": ["gothic", "conservatory", "greenhouse", "poison", "arcade"],
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 9, "left": "gm_roof_glass_l", "mids": ["gm_roof_glass_mA", "gm_roof_glass_mB"], "right": "gm_roof_glass_r"},
                {"part": "gm_conservatory_cupola_3w", "x": 3, "y": 0},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 9, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"part": "gm_arcade_conservatory_3w", "x": 0, "y": 5},
                {"part": "gm_portal_conservatory_3w", "x": 3, "y": 5},
                {"part": "gm_arcade_conservatory_3w", "x": 6, "y": 5},
            ],
        },
        # 8. Caretaker Stone Gate-Lodge (`canopy_annex`, M 8x7 = 56 cells)
        {
            "id": "gm-bgen-caretaker-gate-lodge",
            "name": "묘지기 석조 수위실 오두막",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "묘지기 수위실", "en": "GATE LODGE", "ja": "墓守の門番小屋", "zh": "守墓人门房"},
            "description": "등불이 켜진 석조 수위실 오두막 우측으로 흑철 창살 울타리와 순찰 랜턴이 달린 지붕 캐노피가 이어진 묘지기 초소.",
            "tags": ["gothic", "caretaker", "lodge", "gatehouse", "village"],
            "stamps": [
                {"part": "gm_chimney_tudor", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "gm_roof_cottage_l", "mids": ["gm_roof_cottage_mB"], "right": "gm_roof_cottage_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"part": "gm_wall_ashlar_r", "x": 4, "y": 4},
                {"part": "gm_plinth_obsidian_m", "x": 4, "y": 6},
                {"part": "gm_portal_lodge_4w", "x": 0, "y": 5},
                {"part": "gm_canopy_lodge_3w", "x": 5, "y": 4},
            ],
        },
        # 9. Bloodmoon Alchemist & Apothecary House (`cruciform_portico`, M 8x7 = 56 cells)
        {
            "id": "gm-bgen-alchemist-apothecary-house",
            "name": "혈월 연금술 약재상",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "혈월 연금약방", "en": "APOTHECARY", "ja": "血月錬金薬舗", "zh": "血月炼金药铺"},
            "description": "붉은 벽돌과 은회색 마름돌 본채 정면으로 초승달 증류기 둥근창 박공과 영약 진열 쇼윈도 포티코가 돌출한 고딕 연금술 약재상.",
            "tags": ["gothic", "alchemist", "apothecary", "potions", "shop"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                {"part": "gm_chimney_tudor", "x": 1, "y": 0},
                {"part": "gm_chimney_tudor", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "gm_roof_cottage_l", "mids": ["gm_roof_cottage_mA", "gm_roof_cottage_mB"], "right": "gm_roof_cottage_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_crimson_mB", "gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 0, "y": 5, "w": 8, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "gm_gable_valley_4w", "slopeRows": 0, "front": "gm_gable_apothecary_4w"},
                {"part": "gm_portal_apothecary_4w", "x": 2, "y": 5},
            ],
        },
        # 10. Black Raven Coaching Tavern (`courtyard_u`, L 10x8 = 80 cells)
        {
            "id": "gm-bgen-raven-coaching-tavern",
            "name": "검은까마귀 마차 여관",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "검은까마귀여관", "en": "RAVEN TAVERN", "ja": "黒鴉の馬車宿", "zh": "黑鸦驿站酒馆"},
            "description": "검은 까마귀 연철 문장 현판이 걸린 본관과 좌우 ㄷ자 석조 객실 박공 익랑이 마차 하차 중정을 에워싸는 고딕 마차 여관.",
            "tags": ["gothic", "tavern", "inn", "raven", "courtyard"],
            "passableCells": [[3, 7], [4, 7], [5, 7], [6, 7]],
            "stamps": [
                {"part": "gm_chimney_tudor", "x": 2, "y": 0},
                {"part": "gm_chimney_tudor", "x": 7, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mA", "gm_roof_gothic_mB"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_crimson_mB", "gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"part": "gm_portal_raven_inn_4w", "x": 3, "y": 5},
                {"part": "gm_gable_wing_3w_val", "x": 0, "y": 2},
                {"part": "gm_gable_wing_3w_front", "x": 0, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 3, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 0, "y": 7, "w": 3, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"part": "gm_gable_wing_3w_val", "x": 7, "y": 2},
                {"part": "gm_gable_wing_3w_front", "x": 7, "y": 4},
                {"macro": "wall_span", "x": 7, "y": 5, "w": 3, "left": "gm_wall_ashlar_l", "mids": ["gm_wall_lancet_mA"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 7, "y": 7, "w": 3, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
            ],
        },
        # 11. Crimson Rose Estate Chapel (`asymmetric_tower_l`, L 10x8 = 80 cells)
        {
            "id": "gm-bgen-crimson-rose-chapel",
            "name": "핏빛 장미창 소예배당",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "장미창 예배당", "en": "ROSE CHAPEL", "ja": "紅薔薇礼拝堂", "zh": "绯红玫瑰礼拜堂"},
            "description": "좌측 가고일 원추 종루 옆으로 핏빛 스테인드글라스 장미창 박공과 삼중 흑철 성소 대문이 돌출한 영지 소예배당.",
            "tags": ["gothic", "chapel", "rose-window", "belfry", "church"],
            "passableCells": [[4, 7], [9, 7]],
            "stamps": [
                {"macro": "ridge_span", "x": 3, "y": 1, "w": 7, "left": "gm_roof_gothic_l", "mids": ["gm_roof_gothic_mB", "gm_roof_gothic_mA"], "right": "gm_roof_gothic_r"},
                {"macro": "wall_span", "x": 3, "y": 4, "w": 7, "left": "gm_wall_crimson_mB", "mids": ["gm_wall_lancet_mA", "gm_wall_crimson_mB"], "right": "gm_wall_ashlar_r"},
                {"macro": "band_span", "x": 3, "y": 6, "w": 7, "left": "gm_plinth_obsidian_m", "mids": ["gm_plinth_obsidian_m"], "right": "gm_plinth_obsidian_m"},
                {"macro": "gable_wing", "x": 5, "y": 2, "valley": "gm_gable_valley_4w", "slopeRows": 0, "front": "gm_gable_rose_4w"},
                {"part": "gm_portal_gothic_4w", "x": 5, "y": 5},
                {"part": "gm_belfry_drum_base", "x": 0, "y": 3},
                {"part": "gm_belfry_drum_base", "x": 0, "y": 5},
                {"part": "gm_belfry_spire_top", "x": 0, "y": 0},
            ],
        },
    ]

    return {
        "kitId": "gothic-manor-bgen-v1",
        "title": "고딕 저택·성소(gothic-manor) 조립형 중·대형(M·L·XL) 11종 건축 키트 v1",
        "summary": "장미창 대저택·가고일 수도원·납골 회랑·탄식의 다리 요양원·혈월 대영묘 + 괘종별관·독초온실·수위실·연금약방·검은까마귀여관·소예배당 11종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/gothic-manor.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["gothic-manor", "vampire", "cathedral", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }


def main() -> None:
    if PARTS_DIR.exists():
        shutil.rmtree(PARTS_DIR)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_gothic_parts(PARTS_DIR)
    spec = build_gothic_kit_spec(parts)
    kit_path = OUT_DIR / "kit.json"
    kit_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w3_gothic_bgen] generated {len(parts)} parts & {len(spec['compounds'])} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
