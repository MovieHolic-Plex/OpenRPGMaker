#!/usr/bin/env python3
"""Wave-3 Nordic Snow Modular Building Kit (`snow-north-bgen-v1`).

Authors 28 crisp 16px-grid 3/4 Nordic & Viking architectural parts locked 100% to
`harness/building-gen/palettes/snow-north.json` (`pv=0, av=0, pb=0`) and
assembles 5 multi-topology `L`/`XL` landmarks:
  1. `sn-bgen-viking-dragon-meadhall` (`cruciform_portico`, XL 16x11)
  2. `sn-bgen-frost-beacon-watchkeep` (`asymmetric_tower_l`, L 13x10)
  3. `sn-bgen-hotspring-timber-lodge` (`canopy_annex`, L 12x9)
  4. `sn-bgen-jarl-ice-citadel` (`terrace_acropolis`, L 13x10)
  5. `sn-bgen-pine-guild-courtyard` (`courtyard_u`, L 13x9)
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness/building-gen/palettes/snow-north.json"
OUT_DIR = ROOT / "tiledata/snow-north/bgen-v1"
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
# Shared Nordic Snow Shaders (Snow-Mantled Stave Shingles, Spruce Logs, Basalt)
# ==============================================================================

def _snow_stave_roof_px(cv: Canvas, x: int, y: int, *, tone: int = 0, seed: int = 19) -> RGBA:
    """Dark pitch-tarred stave shingles with sculpted top/bottom snowdrifts (`white`/`coolwhite`)."""
    # Upper ridge snow blanket (`y <= 15` undulating wave) & lower eave snowdrift (`y >= 36`)
    snow_top_end = 13 + int((math.sin(x * 0.42 + seed) + 1.0) * 1.8)
    snow_bot_start = 36 + ((x * 3 + seed) % 3)

    if y <= snow_top_end:
        if y >= snow_top_end - 1:
            return cv.c("coolwhite", 4 if tone >= 0 else 2)
        return cv.c("white", 6 if (tone >= 0 and y < snow_top_end - 2) else (5 if tone >= 0 else 4))

    if y >= snow_bot_start:
        if y == snow_bot_start:
            return cv.c("white", 6 if tone >= 0 else 4)
        return cv.c("coolwhite", 5 if tone >= 0 else 3)

    course = (y - 4) // 4
    cy = (y - 4) % 4
    stag = (course % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, course, seed)

    if tone > 0:
        if sx == 3 or cy == 3:
            return cv.c("wood", 2)
        return cv.c("cedar", 4 if cy == 0 else 3)

    if tone < 0:
        if sx == 3 or cy == 3:
            return cv.c("rooftile", 0)
        return cv.c("rooftile", 2 if cy == 0 else 1)

    if sx == 3 or cy == 3:
        return cv.c("wood", 1 if sx == 3 else 2)
    if cy == 0 and hv % 7 == 0:
        return cv.c("coolwhite", 3)  # light frost dusting on shingle lip!
    return cv.c("wood", 4 if cy == 0 else (3 if sx in (0, 1) else 2))


def _paint_icicle_timber_eave(cv: Canvas, x0: int, x1: int, y_top: int = 42) -> None:
    """6px carved Nordic timber eave beam + glistening blue-white icicles (`y=42..47`, 100% opaque bottom!)."""
    for x in range(x0, x1 + 1):
        cv.set(x, y_top, cv.c("white", 6))
        cv.set(x, y_top + 1, cv.c("coolwhite", 4))
        icicle_len = 3 if (x % 4 == 1) else (2 if (x % 4 == 3) else 0)
        for dy in range(2, 6):
            if dy - 1 <= icicle_len:
                cv.set(x, y_top + dy, cv.c("white", 6) if dy == 2 else cv.c("glass", 6))
            else:
                cv.set(x, y_top + dy, cv.c("cha", 5 if dy == 2 else (4 if dy == 3 else 2)) if dy < 5 else cv.c("wood", 2))


def _spruce_log_px(cv: Canvas, x: int, y: int, seed: int = 31) -> RGBA:
    """Dark seasoned Nordic spruce log courses with warm oak highlights & frost chinking."""
    lc = y // 4
    ly = y % 4
    hv = _h2(x // 6, lc, seed)
    if ly == 0:
        return cv.c("cha", 5 if hv % 4 != 0 else 6)
    if ly == 1:
        return cv.c("wood", 4 if (x + lc) % 5 != 0 else 5)
    if ly == 2:
        return cv.c("wood", 3)
    return cv.c("coolwhite", 2) if (x + lc * 2) % 6 == 0 else cv.c("wood", 1)


def _fjord_basalt_px(cv: Canvas, x: int, y: int, seed: int = 47) -> RGBA:
    """Cold fjord granite & dark basalt blocks with glacial blue-ice mortar veins."""
    course = y // 5
    ry = y % 5
    stag = (course % 2) * 4
    xm = (x + stag) % 8
    hv = _h2((x + stag) // 8, course, seed)
    if ry == 4 or xm == 0:
        return cv.c("glass", 3) if hv % 8 == 0 else cv.c("stone", 1)
    if ry == 0 and 1 <= xm <= 5 and hv % 3 == 0:
        return cv.c("coolwhite", 4)
    return cv.c("stone", 3 if hv % 2 == 0 else 2)


def _paint_basalt_plinth(cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int) -> None:
    """Snow-dusted dark basalt foundation (`botLum <= 50` at bottom 2px for P8)."""
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y == y_top:
                cv.set(x, y, cv.c("white", 6 if (x % 5 != 0) else 4))
            elif y == y_top + 1:
                cv.set(x, y, cv.c("coolwhite", 4))
            elif y == y_bot:
                cv.set(x, y, cv.c("kuro", 1) if x % 3 != 0 else cv.c("stone", 0))
            elif y == y_bot - 1:
                cv.set(x, y, cv.c("stone", 0 if x % 4 != 0 else 1))
            else:
                joint = ((x + ((y - y_top) // 3) * 4) % 7 == 0) or ((y - y_top) % 3 == 2)
                cv.set(x, y, cv.c("pavement", 0) if joint else cv.c("stone", 2 if y == y_top + 2 else 1))


def _paint_hearth_window(cv: Canvas, x0: int, y0: int, w: int, h: int) -> None:
    """Warm glowing orange hearthfire cabin window with carved oak frame & snowy sill."""
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if y in (y0, y0 + h - 1) or x in (x0, x0 + w - 1):
                cv.set(x, y, cv.c("cha", 6 if (y == y0 or x == x0) else 4))
            elif x == x0 + w // 2 or y == y0 + h // 2:
                cv.set(x, y, cv.c("wood", 2))
            else:
                glow = y >= y0 + h // 2
                cv.set(x, y, cv.c("orange", 5 if (glow and (x + y) % 2 == 0) else (4 if glow else 3)))
    # Snow-piled window sill!
    cv.hline(x0 - 1, x0 + w, y0 + h - 1, cv.c("white", 6))
    if y0 + h < cv.h:
        cv.hline(x0 - 1, x0 + w, y0 + h, cv.c("coolwhite", 3))


def _paint_viking_shield(cv: Canvas, cx: int, cy: int, r: int = 4) -> None:
    """Painted crimson-and-gold Viking round shield with steel boss."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if d <= r + 0.3:
                if d >= r - 0.7:
                    cv.set(x, y, cv.c("cha", 6))
                elif d <= 1.3:
                    cv.set(x, y, cv.c("white", 6))
                elif (x > cx and y < cy) or (x < cx and y > cy):
                    cv.set(x, y, cv.c("red", 3))
                else:
                    cv.set(x, y, cv.c("orange", 4))


# ==============================================================================
# Part Generator (28 Crisp Modular Parts)
# ==============================================================================

def generate_snow_parts(parts_dir: Path) -> list[dict[str, Any]]:
    R = _load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, role: str, tw: int, th: int, **extra: Any) -> Canvas:
        d: dict[str, Any] = {"id": pid, "name": pid, "file": f"{pid}.png", "role": role, "w": tw, "h": th}
        d.update(extra)
        defs.append(d)
        return Canvas(tw, th, R)

    # 1-4: Snow-Draped Steep Nordic Stave Hip Roofs (`2x3` ends `hip_34`, `1x3` mids mA & mB)
    for side in ("l", "r"):
        pid = f"sn_roof_nordic_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 3, projection="hip_34", minSideEavePx=24)
        is_l = side == "l"
        for y in range(3, 42):
            outer = int(round((1.0 - (y - 3) / 14.0) * 22)) if y < 17 else 0
            t_rib = (y - 3) / 38.0
            rib = int(round(24 * (1.0 - t_rib) + 2 * t_rib))
            if is_l:
                for x in range(outer, 32):
                    if y <= 5 and x >= rib:
                        col = cv.c("cha", 6 if y == 3 else 5)
                    elif x in (rib - 1, rib):
                        col = cv.c("white", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("wood", 2) if x == outer else _snow_stave_roof_px(cv, x, y, tone=1, seed=19)
                    else:
                        col = _snow_stave_roof_px(cv, x, y, tone=0, seed=19)
                    cv.set(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 5 and x <= rib_r:
                        col = cv.c("cha", 6 if y == 3 else 5)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("white", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("wood", 1) if x == x_end else _snow_stave_roof_px(cv, x, y, tone=-1, seed=19)
                    else:
                        col = _snow_stave_roof_px(cv, x, y, tone=0, seed=19)
                    cv.set(x, y, col)
        _paint_icicle_timber_eave(cv, 0, 31, 42)
        cv.save(parts_dir, pid)

    for var in ("A", "B"):
        pid = f"sn_roof_nordic_m{var}"
        cv = reg(pid, "roof_mid", 1, 3)
        seed = 19 if var == "A" else 43
        for x in range(16):
            cv.set(x, 3, cv.c("cha", 6 if x % 4 != 0 else 4))
            cv.set(x, 4, cv.c("cha", 5))
            cv.set(x, 5, cv.c("white", 6))
        for y in range(6, 42):
            for x in range(16):
                cv.set(x, y, _snow_stave_roof_px(cv, x, y, tone=0, seed=seed))
        if var == "B":
            # Snow-capped Nordic hearth-vent dormer (`x=4..11, y=22..34`)
            for x in range(3, 13):
                ty = 21 + int(abs(x - 7.5) * 0.8)
                cv.set(x, ty, cv.c("white", 6))
                cv.set(x, ty + 1, cv.c("coolwhite", 4))
            cv.rect(5, 26, 10, 34, cv.c("wood", 3))
            _paint_hearth_window(cv, 6, 27, 4, 6)
        _paint_icicle_timber_eave(cv, 0, 15, 42)
        cv.save(parts_dir, pid)

    # 5: `sn_crown_dragon_2w` (`2x2` = 32x32, `crown`, `pavilion_34`, minSideEavePx=10 — Viking Dragon-Head Turret!)
    cv = reg("sn_crown_dragon_2w", "crown", 2, 2, projection="pavilion_34", minSideEavePx=10)
    # Snow-mantled tiered stave cupola (`x=2..29` -> `w_roof=28`, side eaves `y=8..19` = 12px >= 10px!)
    for y in range(6, 20):
        inset = max(0, (9 - y) * 2) if y < 9 else 0
        xl, xr = 2 + inset, 29 - inset
        for x in range(xl, xr + 1):
            if y <= 9:
                cv.set(x, y, cv.c("white", 6 if x < 16 else 5))
            elif y >= 18:
                cv.set(x, y, cv.c("cha", 6 if y == 18 else 4))
            else:
                cv.set(x, y, cv.c("wood", 4 if x < 16 else 2))
    # Narrower carved timber turret neck (`x=8..23` -> `w_shaft=16`, `28 - 16 = 12px >= 8px` overhang!)
    for y in range(20, 31):
        for x in range(8, 24):
            cv.set(x, y, cv.c("cha", 5 if x < 16 else 3) if y < 29 else cv.c("white", 6))
    # Twin fiercely curved Golden-Oak Viking Dragon-Head Prows (`x=2..9` West & `x=22..29` East, `y=0..8`)!
    for is_l in (True, False):
        for step in range(7):
            dx = (8 - step) if is_l else (23 + step)
            dy = 7 - step
            cv.rect(dx, dy, dx + 1, dy + 1, cv.c("cha", 7 if is_l else 6))
        # Snout, open jaw & horn!
        hx = 2 if is_l else 28
        cv.rect(hx, 1, hx + 2, 3, cv.c("orange", 5))
        cv.set(hx + (2 if is_l else 0), 0, cv.c("cha", 7))
    cv.save(parts_dir, "sn_crown_dragon_2w")

    # 6-8: Snow-Draped Viking Dragon Cross-Gable Trio (`╱╲` `4w` = 64px)
    def _diag_nordic_slope(cv: Canvas, x: int, y: int) -> RGBA:
        cx = 31.5
        dx = abs(x - cx)
        if x in (31, 32):
            return cv.c("cha", 7 if x == 31 else 5)
        diag = (y + (int(dx) if x < cx else -int(dx))) % 4
        if x < 31:
            if x <= 3:
                return cv.c("white", 6)
            if diag == 0:
                return cv.c("white", 5)  # snow-filled shingle course on sunlit left slope!
            return cv.c("wood", 4 if diag == 1 else 3)
        else:
            if x >= 60:
                return cv.c("coolwhite", 4)
            if diag == 0:
                return cv.c("coolwhite", 2)
            return cv.c("rooftile", 2 if diag == 1 else 1)

    cv = reg("sn_gable_valley_4w", "gable_valley", 4, 2)
    for y in range(32):
        half_w = min(32, 6 + int(y * 0.92))
        x0, x1 = 32 - half_w, 31 + half_w
        for x in range(max(0, x0), min(64, x1 + 1)):
            if x in (x0, x0 + 1) and y < 28:
                cv.set(x, y, cv.c("white", 6))
            elif x in (x1 - 1, x1) and y < 28:
                cv.set(x, y, cv.c("coolwhite", 3))
            else:
                cv.set(x, y, _diag_nordic_slope(cv, x, y))
    cv.save(parts_dir, "sn_gable_valley_4w")

    cv = reg("sn_gable_slope_4w", "gable_slope", 4, 1)
    for y in range(16):
        for x in range(64):
            cv.set(x, y, _diag_nordic_slope(cv, x, y))
    cv.save(parts_dir, "sn_gable_slope_4w")

    cv = reg("sn_gable_dragon_4w", "gable_front", 4, 2)
    for y in range(32):
        for x in range(64):
            dx = abs(x - 31.5)
            rake_y = int(dx * 0.72)
            if y < rake_y:
                cv.set(x, y, _diag_nordic_slope(cv, x, y))
            elif rake_y <= y <= rake_y + 1:
                cv.set(x, y, cv.c("white", 6 if y == rake_y else 4))  # snow-laden bargeboard!
            elif rake_y + 2 <= y <= rake_y + 3:
                cv.set(x, y, cv.c("cha", 6 if x < 32 else 4))
            else:
                cv.set(x, y, _spruce_log_px(cv, x, y, seed=37))
    # Carved Dragon-Head Apex Finial (`x=27..36, y=0..6`)
    cv.rect(29, 0, 34, 4, cv.c("cha", 7))
    cv.set(27, 1, cv.c("orange", 5))
    cv.set(36, 1, cv.c("orange", 5))
    # Warm glowing Meadhall Loft Hearth Window (`x=26..37, y=12..23`) + Twin Viking Shields!
    _paint_hearth_window(cv, 26, 12, 12, 12)
    _paint_viking_shield(cv, 17, 22, r=4)
    _paint_viking_shield(cv, 46, 22, r=4)
    # 100% opaque carved timber tie-beam at `y=29..31` (touches `sn_porch_col` top!)
    cv.hline(0, 63, 29, cv.c("cha", 7))
    cv.hline(0, 63, 30, cv.c("cha", 5))
    cv.hline(0, 63, 31, cv.c("wood", 2))
    cv.save(parts_dir, "sn_gable_dragon_4w")

    # 9-15: Seasoned Spruce Log & Fjord Basalt Walls (`1x2`, clean timber/stone stringcourse)
    for pid, role, mode in [
        ("sn_wall_spruce_l", "wall_left", "l"),
        ("sn_wall_hearth_mA", "wall_mid", "mA"),
        ("sn_wall_shield_mB", "wall_mid", "mB"),
        ("sn_wall_spruce_r", "wall_right", "r"),
    ]:
        cv = reg(pid, role, 1, 2)
        for y in range(29):
            for x in range(16):
                cv.set(x, y, _spruce_log_px(cv, x, y, seed=29))
        if mode in ("l", "r"):
            nx0 = 1 if mode == "l" else 11
            for lc in range(7):
                yc = lc * 4
                cv.rect(nx0, yc, nx0 + 3, yc + 2, cv.c("cha", 6))
                cv.set(nx0 + 1, yc, cv.c("white", 6))  # frost cap on notched log end!
        elif mode == "mA":
            _paint_hearth_window(cv, 3, 6, 10, 14)
        elif mode == "mB":
            _paint_viking_shield(cv, 8, 13, r=5)
        cv.hline(0, 15, 29, cv.c("cha", 6))
        cv.hline(0, 15, 30, cv.c("cha", 4))
        cv.hline(0, 15, 31, cv.c("wood", 2))
        cv.save(parts_dir, pid)

    for pid, role, mode in [
        ("sn_wall_basalt_l", "wall_left", "l"),
        ("sn_wall_basalt_m", "wall_mid", "m"),
        ("sn_wall_basalt_r", "wall_right", "r"),
    ]:
        cv = reg(pid, role, 1, 2)
        for y in range(29):
            for x in range(16):
                if mode == "l" and x <= 3:
                    cv.set(x, y, cv.c("stone", 1) if x == 0 else cv.c("coolwhite", 4 if y % 6 == 0 else 2))
                elif mode == "r" and x >= 12:
                    cv.set(x, y, cv.c("stone", 0) if x == 15 else cv.c("stone", 3 if y % 6 == 0 else 2))
                else:
                    cv.set(x, y, _fjord_basalt_px(cv, x, y, seed=53))
        if mode == "m":
            _paint_hearth_window(cv, 4, 7, 8, 14)
        cv.hline(0, 15, 29, cv.c("coolwhite", 4))
        cv.hline(0, 15, 30, cv.c("stone", 3))
        cv.hline(0, 15, 31, cv.c("stone", 1))
        cv.save(parts_dir, pid)

    # 16: `sn_plinth_basalt_m` (`1x1`, `band_mid`, grounded=True — Snow-Banked Basalt Foundation!)
    cv = reg("sn_plinth_basalt_m", "band_mid", 1, 1, grounded=True)
    _paint_basalt_plinth(cv, 0, 15, 0, 15)
    cv.save(parts_dir, "sn_plinth_basalt_m")

    # 17-18: Frost Beacon Cylindrical Watchtower (`sn_beacon_tower_top` 4x4 `radial_34` + `sn_beacon_drum_base` 4x3 `radial_34`)
    cv = reg("sn_beacon_tower_top", "tower_top", 4, 4, projection="radial_34")
    cx_t, cy_t = 31.5, 19.5
    # 360° Radial Cylindrical Stone Battlement Crown (`x=2..61`, `rx=29.5, ry=14.5 -> ry/rx=0.49`)!
    for y in range(4, 37):
        for x in range(2, 62):
            nx = (x - cx_t) / 29.5
            ny = (y - cy_t) / 14.5
            r_ell = math.hypot(nx, ny)
            if r_ell <= 1.0:
                if r_ell >= 0.72:
                    # Snow-capped radial stone merlons around perimeter!
                    ang = math.atan2(ny, nx)
                    crenel = (int((ang + math.pi) * 4.5) % 2 == 1) and ny > -0.2
                    if crenel and y < 22:
                        cv.set(x, y, cv.c("stone", 2))
                    elif y < cy_t + 2 and (r_ell >= 0.85 or ny < -0.5):
                        cv.set(x, y, cv.c("white", 6 if nx < 0.2 else 4))
                    else:
                        cv.set(x, y, cv.c("stone", 4 if nx < 0 else 2))
                else:
                    # Recessed stone brazier deck
                    cv.set(x, y, cv.c("pavement", 1 if ny < 0 else 2))
    # Overhanging corbel ring (`x=2..61`, sagging to `y=37` at center)
    for x in range(2, 62):
        nx = (x - cx_t) / 29.5
        if abs(nx) <= 1.0:
            yb = int(round(23 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 14.0))
            for y in range(max(19, yb - 4), yb + 1):
                cv.set(x, y, cv.c("white", 6) if y == yb - 4 else cv.c("stone", 3 if nx < 0 else 1))
    # Roaring Signal Beacon Bonfire (`화톳불`, `x=21..42, y=1..24`) blazing out of iron basket!
    cv.rect(22, 18, 41, 24, cv.c("steel", 1))
    for bx in range(23, 41, 3):
        cv.vline(bx, 16, 23, cv.c("steel", 3))
    for y in range(1, 20):
        spread = min(10.0, 1.5 + (y - 1) * 0.55)
        wave = math.sin(y * 0.7) * 1.2
        for x in range(20, 44):
            d = abs(x - (31.5 + wave * (1.0 - y / 22.0)))
            if d <= spread:
                if d <= spread * 0.35 and y >= 7:
                    cv.set(x, y, cv.c("white", 6))
                elif d <= spread * 0.70:
                    cv.set(x, y, cv.c("orange", 5 if y > 4 else 4))
                else:
                    cv.set(x, y, cv.c("red", 3 if y < 10 else 4))
    # Narrower cylindrical fjord-basalt tower shaft (`x=8..55` -> `w_shaft=48`, `60 - 48 = 12px >= 8px` overhang!)
    for x in range(8, 56):
        nx = (x - cx_t) / 24.0
        y_st = int(round(24 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 13.0))
        for y in range(y_st, 64):
            if y == y_st:
                cv.set(x, y, cv.c("kuro", 1))
            else:
                col = _fjord_basalt_px(cv, x, y, seed=67)
                if nx > 0.35:
                    col = cv.c("stone", 1)
                elif nx < -0.35:
                    col = cv.c("coolwhite", 3)
                cv.set(x, y, col)
    _paint_hearth_window(cv, 28, 44, 8, 13)
    cv.save(parts_dir, "sn_beacon_tower_top")

    cv = reg("sn_beacon_drum_base", "tower_base", 4, 3, projection="radial_34", minEllipseSagPx=10, grounded=True)
    for x in range(8, 56):
        nx = (x - cx_t) / 24.0
        y_bot_c = int(round(35 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 12.0))
        y_snow = int(round(25 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 8.0))
        for y in range(0, min(48, y_bot_c + 1)):
            if y >= y_bot_c - 1:
                col = cv.c("kuro", 1) if y == y_bot_c else cv.c("stone", 0)
            elif y in (y_snow, y_snow + 1):
                col = cv.c("white", 6 if y == y_snow else 4)
            elif y > y_snow + 1:
                col = cv.c("pavement", 1 if nx > 0 else 2)
            else:
                col = _fjord_basalt_px(cv, x, y, seed=71)
                if nx > 0.35:
                    col = cv.c("stone", 1)
            cv.set(x, y, col)
    _paint_hearth_window(cv, 28, 8, 8, 13)
    cv.save(parts_dir, "sn_beacon_drum_base")

    # 19: `sn_chimney_hearth` (`1x2`, `chimney_topdown` — P9 `□` snow rim + `■` dark soot flue!)
    cv = reg("sn_chimney_hearth", "chimney_topdown", 1, 2)
    for y in range(1, 8):
        for x in range(2, 14):
            if 5 <= x <= 10 and 3 <= y <= 5:
                cv.set(x, y, cv.c("kuro", 1))  # L=31.9 <= 50
            elif y in (1, 2) or x == 2:
                cv.set(x, y, cv.c("white", 6))  # snow-piled rim L=248 >= 95
            else:
                cv.set(x, y, cv.c("coolwhite", 4 if x < 9 else 3))
    cv.hline(3, 12, 8, cv.c("stone", 1))
    for y in range(9, 30):
        for x in range(3, 13):
            cv.set(x, y, _fjord_basalt_px(cv, x, y, seed=79))
    cv.hline(2, 13, 30, cv.c("white", 6))
    cv.save(parts_dir, "sn_chimney_hearth")

    # 20: `sn_portal_meadhall_4w` (`4x3` = 64x48, `grand_portal`, grounded=True — Carved Viking Meadhall Gate!)
    cv = reg("sn_portal_meadhall_4w", "grand_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, _spruce_log_px(cv, x, y, seed=83))
    # Text-free Nordic Horn/Rune Sign Plaque (`x=18..45, y=2..9`)
    cv.rect(18, 2, 45, 9, cv.c("cha", 6))
    cv.rect(20, 3, 43, 8, cv.c("wood", 2))
    cv.hline(25, 38, 5, cv.c("orange", 5))
    # Carved knotwork timber arch & iron-bound oak double doors (`x=12..51, y=11..45`)
    cv.rect(11, 11, 52, 44, cv.c("cha", 6))
    for y in range(13, 45):
        for x in range(14, 50):
            if x in (31, 32):
                cv.set(x, y, cv.c("wood", 1))
            elif y in (18, 28, 38):
                cv.set(x, y, cv.c("steel", 5 if x % 4 == 0 else 3))
            elif abs(x - 23) <= 2 and 24 <= y <= 28:
                cv.set(x, y, cv.c("orange", 5))  # brass ring knocker
            elif abs(x - 40) <= 2 and 24 <= y <= 28:
                cv.set(x, y, cv.c("orange", 5))
            else:
                cv.set(x, y, cv.c("cha", 5 if x % 3 != 0 else 3))
    # Twin roaring iron wall braziers (`x=4..8` & `55..59, y=20..28`)
    for bx in (5, 56):
        cv.rect(bx, 20, bx + 2, 24, cv.c("orange", 5))
        cv.set(bx + 1, 19, cv.c("white", 6))
        cv.rect(bx - 1, 25, bx + 3, 27, cv.c("steel", 2))
    _paint_basalt_plinth(cv, 0, 15, 42, 47)
    _paint_basalt_plinth(cv, 48, 63, 42, 47)
    cv.rect(16, 44, 47, 45, cv.c("cha", 6))
    cv.rect(16, 46, 47, 47, cv.c("stone", 3))
    cv.save(parts_dir, "sn_portal_meadhall_4w")

    # 21: `sn_portal_citadel_4w` (`4x3` = 64x48, `grand_portal`, grounded=True — Jarl's Ice-Basalt Fortress Gate!)
    cv = reg("sn_portal_citadel_4w", "grand_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, _fjord_basalt_px(cv, x, y, seed=89))
    # Glacial ice-crystal keystone plaque (`x=20..43, y=2..9`)
    cv.rect(20, 2, 43, 9, cv.c("coolwhite", 5))
    cv.rect(22, 3, 41, 8, cv.c("glass", 3))
    cv.rect(29, 4, 34, 7, cv.c("white", 6))
    # Iron-studded fortress portcullis arch (`x=13..50, y=12..45`)
    for y in range(12, 46):
        for x in range(13, 51):
            dx = abs(x - 31.5)
            if y < 23 and (dx / 18.5) ** 2 + ((23 - y) / 11.0) ** 2 > 1.0:
                continue
            if dx >= 16.5:
                cv.set(x, y, cv.c("coolwhite", 5 if x < 32 else 3))
            elif y < 22:
                # Spiked iron portcullis teeth!
                bar = (x % 4 == 0) or (y in (16, 20))
                cv.set(x, y, cv.c("steel", 5) if bar else cv.c("kuro", 1))
            else:
                stud = (x % 5 == 0) and (y % 5 == 0)
                cv.set(x, y, cv.c("white", 6) if stud else cv.c("wood", 3 if x % 4 != 0 else 1))
    _paint_basalt_plinth(cv, 0, 15, 42, 47)
    _paint_basalt_plinth(cv, 48, 63, 42, 47)
    cv.rect(16, 44, 47, 45, cv.c("coolwhite", 4))
    cv.rect(16, 46, 47, 47, cv.c("stone", 3))
    cv.save(parts_dir, "sn_portal_citadel_4w")

    # 22-24: Snowy Lodge Porch (`sn_porch_deck_m` 1x2 + `sn_porch_col` 1x3 + `sn_stair_nordic_4w` 4x2)
    cv = reg("sn_porch_deck_m", "porch_mid", 1, 2, grounded=True)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, cv.c("cha", 4 if x % 4 == 0 else (6 if x % 4 == 1 else 5)))
    cv.hline(0, 15, 16, cv.c("white", 6))  # snow-rimmed porch bullnose right under `sn_porch_col` (`y=47`)!
    cv.hline(0, 15, 17, cv.c("cha", 6))
    cv.hline(0, 15, 18, cv.c("cha", 4))
    _paint_basalt_plinth(cv, 0, 15, 19, 31)
    cv.save(parts_dir, "sn_porch_deck_m")

    cv = reg("sn_porch_col", "porch_column", 1, 3, minShaftPx=46)
    cv.rect(2, 0, 13, 3, cv.c("cha", 6))
    for y in range(0, 48):
        if y >= 43:
            for x in range(4, 12):
                cv.set(x, y, cv.c("white", 6) if y == 43 else cv.c("stone", 3 if x < 8 else 1))
        elif y >= 4:
            cv.set(5, y, cv.c("wood", 2))
            cv.set(6, y, cv.c("cha", 7))
            cv.set(7, y, cv.c("cha", 6))
            cv.set(8, y, cv.c("cha", 5))
            cv.set(9, y, cv.c("wood", 3))
            cv.set(10, y, cv.c("wood", 2))
    for i in range(4):
        cv.set(4 - i, 4 + i, cv.c("cha", 6))
        cv.set(11 + i, 4 + i, cv.c("cha", 4))
    cv.save(parts_dir, "sn_porch_col")

    # `sn_stair_nordic_4w` (`4x2`, `terrace_stair`, grounded=True — Full `y=0..31` Snow-Cheeked C6 Overbite Stair!)
    cv = reg("sn_stair_nordic_4w", "terrace_stair", 4, 2, grounded=True)
    for y in range(0, 32):
        for x in range(64):
            # Wide snow-capped stone cheek blocks (`x=0..11` & `52..63`) so `sn_porch_col` at `dx=0,3` lands solidly at `y=0`!
            if x <= 11 or x >= 52:
                is_l = x <= 11
                if y <= 2:
                    cv.set(x, y, cv.c("white", 6 if y == 0 else 5))
                elif y >= 30:
                    cv.set(x, y, cv.c("kuro", 1) if y == 31 else cv.c("stone", 0))
                else:
                    cv.set(x, y, cv.c("stone", 4 if is_l else 2))
                continue
            sy = y % 6
            if y >= 30:
                cv.set(x, y, cv.c("kuro", 1) if y == 31 else cv.c("stone", 0))
            elif sy == 0:
                cv.set(x, y, cv.c("white", 6) if (x < 16 or x > 47) else cv.c("cha", 7))
            elif sy in (1, 2, 3):
                cv.set(x, y, cv.c("cha", 6 if sy == 1 else 5))
            else:
                cv.set(x, y, cv.c("cha", 4))
    cv.save(parts_dir, "sn_stair_nordic_4w")

    # 25: `sn_arcade_hotspring_4w` (`4x2`, `arcade_bay`, grounded=True — Steaming Turquoise Outdoor Onsen Bath!)
    cv = reg("sn_arcade_hotspring_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(6):
        for x in range(64):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 3 else 4))
    cv.rect(0, 6, 63, 27, cv.c("wood", 1))
    for px0 in (0, 59):
        cv.rect(px0, 6, px0 + 4, 27, cv.c("cha", 6))
    # 3/4 Rock-lined turquoise mineral hotspring pool (`x=7..56, y=12..27`) + rising white steam wisps!
    for y in range(13, 28):
        for x in range(7, 57):
            nx = (x - 31.5) / 24.5
            ny = (y - 20.5) / 7.5
            d = math.hypot(nx, ny)
            if d <= 1.05:
                if d >= 0.80:
                    cv.set(x, y, cv.c("white", 6) if y < 17 else cv.c("stone", 4 if (x + y) % 3 == 0 else 2))
                else:
                    ripple = ((x + y * 2) % 7 == 0)
                    cv.set(x, y, cv.c("white", 6) if ripple else cv.c("teal", 5 if d < 0.45 else 4))
    # Rising warm steam wisps (`y=7..14`) + cedar bath bucket (`x=50..54, y=18..22`)
    for sx in (18, 28, 38, 46):
        for sy in range(7, 14, 2):
            cv.set(sx + (sy % 2), sy, cv.c("white", 6))
    cv.rect(50, 19, 54, 23, cv.c("cha", 6))
    _paint_basalt_plinth(cv, 0, 63, 28, 31)
    cv.save(parts_dir, "sn_arcade_hotspring_4w")

    # 26: `sn_arcade_guild_4w` (`4x2`, `arcade_bay`, grounded=True — Textured Fur Pelts, Anvil & Frost-Crystal Ore Cart!)
    cv = reg("sn_arcade_guild_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(5):
        for x in range(64):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 3 else 4))
    cv.rect(0, 5, 63, 27, cv.c("wood", 1))
    for px0 in (0, 30, 59):
        cv.rect(px0, 5, min(63, px0 + 4), 27, cv.c("cha", 5))
        cv.vline(px0 + 1, 5, 27, cv.c("cha", 6))
    # Left bay: drying rack beam (`y=8`) + scalloped wolf/bear pelts + warm lantern!
    cv.hline(6, 28, 8, cv.c("cha", 6))
    for pelt_x, ramp_p, hi, lo in [(8, "cedar", 5, 3), (18, "coolwhite", 4, 2)]:
        for py in range(9, 23):
            for px_i in range(pelt_x, pelt_x + 7):
                edge = px_i in (pelt_x, pelt_x + 6) and (py in (9, 15, 22))
                if not edge:
                    fur_shd = ((px_i + py * 2) % 4 == 0)
                    cv.set(px_i, py, cv.c(ramp_p, lo if fur_shd else hi))
    cv.rect(26, 10, 28, 14, cv.c("orange", 5))
    # Right bay: 3/4 iron-bound mining ore cart heaped with faceted blue frost-crystals + smith anvil!
    cv.rect(36, 17, 51, 25, cv.c("steel", 3))
    cv.hline(36, 51, 17, cv.c("steel", 5))
    cv.rect(38, 25, 40, 27, cv.c("steel", 4))
    cv.rect(47, 25, 49, 27, cv.c("steel", 4))
    for ox, oy, ci in [(38, 13, 6), (41, 11, 5), (44, 12, 6), (47, 14, 4)]:
        cv.rect(ox, oy, ox + 2, 16, cv.c("glass", ci))
        cv.set(ox, oy, cv.c("white", 6))
    # Iron anvil on oak stump (`x=53..57, y=19..26`)
    cv.rect(53, 19, 57, 21, cv.c("steel", 5))
    cv.rect(54, 22, 56, 26, cv.c("cha", 4))
    _paint_basalt_plinth(cv, 0, 63, 28, 31)
    cv.save(parts_dir, "sn_arcade_guild_4w")

    # 27: `sn_terrace_icewall_2w` (`2x2`, `wall_fence`, grounded=True — Glacial Ice & Basalt Retaining Wall!)
    cv = reg("sn_terrace_icewall_2w", "wall_fence", 2, 2, grounded=True)
    # Snow-piled battlement coping (`y=2..6`) + glowing iron brazier torch (`x=14..17, y=0..5`)
    cv.rect(0, 3, 31, 6, cv.c("white", 6))
    cv.hline(0, 31, 7, cv.c("coolwhite", 4))
    cv.rect(14, 0, 17, 3, cv.c("orange", 5))
    for y in range(8, 28):
        for x in range(32):
            # Faceted blue glacial ice buttress in center (`x=10..21`), dark basalt on flanks
            if 10 <= x <= 21:
                glint = (x + y) % 6 == 0
                cv.set(x, y, cv.c("white", 6) if glint else cv.c("glass", 5 if x < 16 else 3))
            else:
                cv.set(x, y, _fjord_basalt_px(cv, x, y, seed=101))
    _paint_basalt_plinth(cv, 0, 31, 28, 31)
    cv.save(parts_dir, "sn_terrace_icewall_2w")

    # 28: `sn_piloti_portico_4w` (`4x2`, `piloti_bay`, grounded=True — Carved Log Pillar & Viking Shield Portico!)
    cv = reg("sn_piloti_portico_4w", "piloti_bay", 4, 2, grounded=True)
    for y in range(0, 8):
        for x in range(64):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 4 else 4))
    _paint_viking_shield(cv, 16, 5, r=4)
    _paint_viking_shield(cv, 47, 5, r=4)
    for y in range(8, 32):
        for x in range(64):
            in_post = (x <= 5) or (29 <= x <= 34) or (x >= 58)
            in_brace = y < 14 and (
                abs(x - 6 - (14 - y)) <= 1
                or abs(28 - x - (14 - y)) <= 1
                or abs(x - 35 - (14 - y)) <= 1
                or abs(57 - x - (14 - y)) <= 1
            )
            if in_post or in_brace:
                if y >= 27:
                    col = cv.c("kuro", 1) if y == 31 else (cv.c("stone", 0) if y == 30 else cv.c("white", 5))
                else:
                    col = cv.c("cha", 6 if (x in (1, 30, 59)) else 4)
                cv.set(x, y, col)
    cv.save(parts_dir, "sn_piloti_portico_4w")

    # 29: `sn_portal_cabin_3x2` (`3x2` = 48x32, `portal`, grounded=True — Compact Nordic Cabin & Village Shop Portal)
    cv = reg("sn_portal_cabin_3x2", "portal", 3, 2, grounded=True)
    for y in range(4, 27):
        for x in range(48):
            cv.set(x, y, _spruce_log_px(cv, x, y, seed=107))
    # Snow-laden carved timber lintel hood (`y=0..4`) + icicles
    for x in range(48):
        cv.set(x, 0, cv.c("white", 6))
        cv.set(x, 1, cv.c("coolwhite", 4))
        cv.set(x, 2, cv.c("cha", 6 if x % 4 != 0 else 4))
        cv.set(x, 3, cv.c("glass", 6) if x % 5 == 2 else cv.c("cha", 4))
    # Text-free carved oak rune-horn signboard (`x=13..34, y=4..9`)
    cv.rect(13, 4, 34, 9, cv.c("cha", 6))
    cv.rect(14, 5, 33, 8, cv.c("wood", 2))
    cv.hline(19, 28, 6, cv.c("orange", 5))
    # Iron-strapped arched spruce plank double door (`x=14..33, y=11..28`)
    cv.rect(13, 10, 34, 28, cv.c("cha", 6))
    for y in range(11, 29):
        for x in range(14, 34):
            if x in (23, 24):
                cv.set(x, y, cv.c("wood", 1))
            elif y in (15, 23):
                cv.set(x, y, cv.c("steel", 5 if x % 3 == 0 else 3))
            elif x in (20, 27) and 18 <= y <= 20:
                cv.set(x, y, cv.c("orange", 5))
            else:
                cv.set(x, y, cv.c("cha", 5 if x % 3 != 0 else 3))
    # Flanking warm brass cabin lanterns (`x=7..9`, `38..40`)
    for lx in (7, 38):
        cv.hline(lx, lx + 2, 13, cv.c("steel", 3))
        cv.rect(lx, 14, lx + 2, 17, cv.c("orange", 5))
        cv.set(lx + 1, 15, cv.c("white", 6))
        cv.hline(lx, lx + 2, 18, cv.c("steel", 2))
    _paint_basalt_plinth(cv, 0, 13, 26, 31)
    _paint_basalt_plinth(cv, 34, 47, 26, 31)
    cv.rect(14, 28, 33, 29, cv.c("coolwhite", 4))
    cv.rect(14, 30, 33, 31, cv.c("stone", 1))
    cv.save(parts_dir, "sn_portal_cabin_3x2")

    # 30: `sn_arcade_runeforge_4w` (`4x2` = 64x32, `arcade_bay`, grounded=True — Runestone, Roaring Basalt Forge & Anvil)
    cv = reg("sn_arcade_runeforge_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(5):
        for x in range(64):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 3 else 4))
    cv.rect(0, 5, 63, 27, cv.c("stone", 1))
    for px0 in (0, 59):
        cv.rect(px0, 5, px0 + 4, 27, cv.c("cha", 5))
    # Standing Carved Nordic Runestone (`x=7..16, y=8..26`) glowing with ice-blue rune glyphs!
    for y in range(8, 27):
        ins_r = 2 if y == 8 else (1 if y in (9, 10) else 0)
        for x in range(7 + ins_r, 17 - ins_r):
            is_rune = (x in (11, 12) and 11 <= y <= 23) or (y in (13, 17, 21) and 9 <= x <= 14)
            cv.set(x, y, cv.c("glass", 6) if is_rune else cv.c("stone", 4 if x < 12 else 2))
    cv.hline(8, 15, 8, cv.c("white", 6))
    # Roaring Basalt Forge Hearth (`x=20..36, y=9..26`)
    cv.rect(20, 9, 36, 26, cv.c("stone", 3))
    cv.hline(20, 36, 9, cv.c("coolwhite", 4))
    for y in range(14, 24):
        for x in range(23, 34):
            d_f = math.hypot(x - 28.0, y - 19.5)
            if d_f <= 2.4:
                cv.set(x, y, cv.c("white", 6))
            elif d_f <= 4.4:
                cv.set(x, y, cv.c("orange", 5 if (x + y) % 2 == 0 else 4))
            elif d_f <= 5.5:
                cv.set(x, y, cv.c("red", 3))
    # Heavy Horned Steel Anvil (`x=39..48, y=18..26`) + Frost-Steel Battleaxe Rack (`x=51..57, y=10..26`)
    cv.rect(41, 22, 46, 26, cv.c("cha", 4))
    cv.rect(39, 18, 48, 20, cv.c("steel", 5))
    cv.hline(38, 49, 18, cv.c("steel", 6))
    cv.rect(40, 21, 47, 21, cv.c("steel", 3))
    cv.rect(51, 22, 57, 26, cv.c("cha", 5))
    for ax_x in (52, 56):
        cv.vline(ax_x, 10, 24, cv.c("cha", 6))
        cv.rect(ax_x - 1, 11, ax_x + 1, 14, cv.c("steel", 6))
    _paint_basalt_plinth(cv, 0, 63, 28, 31)
    cv.save(parts_dir, "sn_arcade_runeforge_4w")

    # 31: `sn_arcade_bakery_3w` (`3x2` = 48x32, `arcade_bay`, grounded=True — Wood-Fired Brick Bread Oven & Hearth Loaves)
    cv = reg("sn_arcade_bakery_3w", "arcade_bay", 3, 2, grounded=True)
    for y in range(5):
        for x in range(48):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 3 else 4))
    cv.rect(0, 5, 47, 27, cv.c("wood", 2))
    cv.rect(0, 5, 3, 27, cv.c("cha", 5))
    cv.rect(44, 5, 47, 27, cv.c("cha", 5))
    # Arched brick-and-stone wood-fired bread oven (`x=5..21, y=8..26`)
    cv.rect(5, 8, 21, 26, cv.c("brick", 4))
    cv.hline(5, 21, 8, cv.c("stone", 5))
    for y in range(13, 23):
        for x in range(8, 19):
            d_o = math.hypot(x - 13.0, y - 18.5)
            if d_o <= 4.5:
                cv.set(x, y, cv.c("orange", 5) if y >= 18 else (cv.c("orange", 4) if d_o < 3.2 else cv.c("brick", 2)))
    # Oak display counter heaped with golden braided Nordic rye & hearth bread loaves (`x=24..42, y=16..26`)
    cv.rect(24, 19, 42, 21, cv.c("cha", 7))
    cv.rect(24, 22, 42, 26, cv.c("cha", 4))
    for lx_b in (25, 31, 37):
        cv.rect(lx_b, 16, lx_b + 4, 18, cv.c("orange", 4))
        cv.hline(lx_b + 1, lx_b + 3, 15, cv.c("orange", 5))
    _paint_basalt_plinth(cv, 0, 47, 28, 31)
    cv.save(parts_dir, "sn_arcade_bakery_3w")

    # 32: `sn_arcade_smokehouse_4w` (`4x2` = 64x32, `arcade_bay`, grounded=True — Cured Salmon, Venison Racks & Alder Smoke Pit)
    cv = reg("sn_arcade_smokehouse_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(5):
        for x in range(64):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 3 else 4))
    cv.rect(0, 5, 63, 27, cv.c("wood", 1))
    for px0 in (0, 59):
        cv.rect(px0, 5, px0 + 4, 27, cv.c("cha", 5))
    # Overhead curing beam (`y=8`) hung with smoked Nordic red salmon & cured venison haunches (`x=8..42`)
    cv.hline(6, 44, 8, cv.c("cha", 6))
    for idx_m, mx0 in enumerate((9, 16, 23, 30, 37)):
        is_salmon = (idx_m % 2 == 0)
        for my in range(9, 19):
            mw = 2 if my in (9, 18) else 4
            for mx in range(mx0, mx0 + mw):
                col = cv.c("red", 4 if mx == mx0 else 3) if is_salmon else cv.c("brick", 5 if mx == mx0 else 3)
                cv.set(mx, my, col)
    # Low smoldering alder-wood stone smoke pit (`x=14..35, y=22..26`) + rising white smoke wisps
    cv.rect(14, 22, 35, 26, cv.c("stone", 3))
    for sx_e in range(17, 33, 3):
        cv.set(sx_e, 23, cv.c("orange", 5))
        cv.set(sx_e + 1, 20, cv.c("coolwhite", 4))
        cv.set(sx_e, 18, cv.c("white", 6))
    # Stacked split birch & spruce firewood cord (`x=45..57, y=16..26`)
    for fy_w in range(16, 27, 3):
        for fx_w in range(45, 57, 3):
            cv.rect(fx_w, fy_w, fx_w + 1, fy_w + 1, cv.c("cha", 6 if (fx_w + fy_w) % 2 == 0 else 5))
    _paint_basalt_plinth(cv, 0, 63, 28, 31)
    cv.save(parts_dir, "sn_arcade_smokehouse_4w")

    # 33: `sn_arcade_boathouse_4w` (`4x2` = 64x32, `arcade_bay`, grounded=True — Fjord Slipway & Clinker Viking Longship Prow!)
    cv = reg("sn_arcade_boathouse_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(5):
        for x in range(64):
            cv.set(x, y, cv.c("white", 6) if y == 0 else cv.c("cha", 6 if y < 3 else 4))
    # Deep fjord slipway hall (`y=5..27`) + timber slipway rollers (`y=25..27`)
    cv.rect(0, 5, 63, 24, cv.c("kuro", 1))
    cv.rect(0, 24, 63, 27, cv.c("glass", 1))
    for rx_s in range(10, 55, 6):
        cv.hline(rx_s, rx_s + 3, 26, cv.c("cha", 5))
    for px0 in (0, 58):
        cv.rect(px0, 5, px0 + 5, 27, cv.c("cha", 6))
    # 3/4 Clinker-Built Oak Viking Longship Hull & Dragon Stempost (`x=16..47, y=6..26`)!
    for y in range(14, 26):
        hw_b = max(2, int((26 - y) * 1.25))
        for x in range(32 - hw_b, 32 + hw_b):
            plank_row = (y - 14) % 3 == 0
            cv.set(x, y, cv.c("cha", 7 if (plank_row and x < 32) else (5 if x < 32 else 3)))
    # Soaring curved golden-oak Dragon Prow Stempost (`x=30..34, y=6..18`) + Gunwale Viking Shields!
    cv.rect(30, 8, 33, 19, cv.c("cha", 7))
    cv.rect(29, 6, 34, 8, cv.c("orange", 5))
    _paint_viking_shield(cv, 21, 18, r=3)
    _paint_viking_shield(cv, 42, 18, r=3)
    # Leaning wooden oars & coiled mooring rope on side piers (`x=7..13` & `50..56`)
    for ox_o in (8, 11, 52, 55):
        cv.vline(ox_o, 9, 25, cv.c("cha", 6))
    _paint_basalt_plinth(cv, 0, 17, 28, 31)
    _paint_basalt_plinth(cv, 46, 63, 28, 31)
    # Dark icy fjord water channel under slipway (`x=18..45, y=28..31`, L ~ 30 <= 95 for P8!)
    for y in range(28, 32):
        for x in range(18, 46):
            cv.set(x, y, cv.c("glass", 3) if (y == 29 and x % 5 == 0) else cv.c("kuro", 1))
    cv.save(parts_dir, "sn_arcade_boathouse_4w")

    # 34: `sn_tower_stave_top` (`4x4` = 64x64, `tower_top`, `pavilion_34`, minSideEavePx=12 — Borgund Tiered Stave Belfry Spire!)
    cv = reg("sn_tower_stave_top", "tower_top", 4, 4, projection="pavilion_34", minSideEavePx=12)
    # Carved Golden Dragon-Cross Finial (`x=27..36, y=0..7`)
    cv.vline(31, 0, 7, cv.c("orange", 5))
    cv.vline(32, 0, 7, cv.c("cha", 7))
    cv.hline(28, 35, 3, cv.c("orange", 5))
    cv.set(27, 2, cv.c("cha", 7))
    cv.set(36, 2, cv.c("cha", 7))
    # Upper Tiered Snow-Mantled Stave Pavilion Roof (`x=2..61`, w_roof=60, vertical side eaves y=15..33 = 19px >= 12px!)
    for y in range(7, 34):
        hw_s = 4.0 + ((y - 7) / 8.0) * 25.5 if y < 15 else 29.5
        xa_s, xb_s = max(2, int(round(31.5 - hw_s))), min(61, int(round(31.5 + hw_s)))
        fh_s = 3.0 + ((y - 7) / 26.0) * 26.5
        fl_s, fr_s = 31.5 - fh_s, 31.5 + fh_s
        for x in range(xa_s, xb_s + 1):
            if y == 33:
                col = cv.c("glass", 6) if x % 4 == 1 else cv.c("cha", 5)
            elif y in (31, 32) or y <= 11:
                col = cv.c("white", 6 if x < 34 else 5)
            elif abs(x - fl_s) <= 1.0:
                col = cv.c("white", 6)
            elif abs(x - fr_s) <= 1.0:
                col = cv.c("coolwhite", 3)
            elif x < fl_s:
                col = _snow_stave_roof_px(cv, x, y, tone=1, seed=113)
            elif x > fr_s:
                col = _snow_stave_roof_px(cv, x, y, tone=-1, seed=113)
            else:
                col = _snow_stave_roof_px(cv, x, y, tone=0, seed=113)
            cv.set(x, y, col)
    # Narrower Carved Stave Belfry Lantern Shaft (`x=9..54`, w_shaft=46 at `y=34..57`, including `shaft_y=49` -> 60-46=14px >= 8px!)
    for y in range(34, 58):
        for x in range(9, 55):
            if x in (9, 10, 22, 41, 53, 54):
                cv.set(x, y, cv.c("cha", 6 if x < 32 else 4))
            elif y in (34, 56, 57):
                cv.set(x, y, cv.c("cha", 5))
            else:
                cv.set(x, y, _spruce_log_px(cv, x, y, seed=119))
    _paint_hearth_window(cv, 26, 39, 12, 13)
    _paint_viking_shield(cv, 16, 46, r=3)
    _paint_viking_shield(cv, 47, 46, r=3)
    # Flared snow-trimmed lower stave skirt collar (`y=58..63`, expanding seamlessly to `x=0..63` onto 4w tower walls below!)
    for y in range(58, 64):
        sp_s = int(round(((y - 58) / 5.0) * 9.0))
        xl_c, xr_c = max(0, 9 - sp_s), min(63, 54 + sp_s)
        for x in range(xl_c, xr_c + 1):
            if y in (58, 59):
                cv.set(x, y, cv.c("white", 6 if y == 58 else 5))
            elif y == 63:
                cv.set(x, y, cv.c("wood", 2))
            else:
                cv.set(x, y, cv.c("cha", 6 if y == 61 else 4))
    cv.save(parts_dir, "sn_tower_stave_top")

    return defs


# ==============================================================================
# 5 Multi-Topology Nordic Snow Compounds
# ==============================================================================

def build_snow_kit_spec(parts: list[dict[str, Any]]) -> dict[str, Any]:
    compounds: list[dict[str, Any]] = [
        # 1. Viking Dragon-Head Meadhall (`cruciform_portico`, XL 16x11 = 176 cells)
        {
            "id": "sn-bgen-viking-dragon-meadhall",
            "name": "바이킹 용머리 대연회장 미드홀",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "용머리 미드홀", "en": "MEADHALL", "ja": "竜頭の大広間", "zh": "龙头蜜酒厅"},
            "description": "설원 눈더미가 쌓인 급경사 교차박공 위에 황금 참나무 용머리 용마루 장식이 솟고, 붉은 방패와 화로 불빛이 타오르는 바이킹 대연회장.",
            "tags": ["snow", "viking", "meadhall", "dragon", "nordic"],
            "passableCells": [
                [0, 9], [1, 9], [2, 9], [3, 9], [4, 9], [5, 9],
                [10, 9], [11, 9], [12, 9], [13, 9], [14, 9], [15, 9],
                [0, 10], [1, 10], [2, 10], [3, 10], [4, 10], [5, 10],
                [10, 10], [11, 10], [12, 10], [13, 10], [14, 10], [15, 10],
            ],
            "stamps": [
                {"part": "sn_crown_dragon_2w", "x": 2, "y": 0},
                {"part": "sn_chimney_hearth", "x": 8, "y": 0},
                {"part": "sn_crown_dragon_2w", "x": 12, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 16, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 16, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA", "sn_wall_shield_mB"], "right": "sn_wall_spruce_r"},
                # Side log-pillar porticos at `y=6` (`y=6..7`), flush right below 2F log wall (`y=4..5`)!
                {"part": "sn_piloti_portico_4w", "x": 0, "y": 6},
                {"part": "sn_wall_hearth_mA", "x": 4, "y": 6},
                {"part": "sn_wall_shield_mB", "x": 5, "y": 6},
                {"part": "sn_plinth_basalt_m", "x": 4, "y": 8},
                {"part": "sn_plinth_basalt_m", "x": 5, "y": 8},
                {"part": "sn_wall_shield_mB", "x": 10, "y": 6},
                {"part": "sn_wall_hearth_mA", "x": 11, "y": 6},
                {"part": "sn_plinth_basalt_m", "x": 10, "y": 8},
                {"part": "sn_plinth_basalt_m", "x": 11, "y": 8},
                {"part": "sn_piloti_portico_4w", "x": 12, "y": 6},
                # Central Dragon-Head Cross-Gable Portico + Unbroken Timber Columns + Nordic Stair!
                {"macro": "gable_wing", "x": 6, "y": 1, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 1, "front": "sn_gable_dragon_4w"},
                {"part": "sn_portal_meadhall_4w", "x": 6, "y": 6},
                {"part": "sn_stair_nordic_4w", "x": 6, "y": 9},
                {"part": "sn_porch_col", "x": 6, "y": 6},
                {"part": "sn_porch_col", "x": 9, "y": 6},
            ],
        },
        # 2. Frost Beacon Watchkeep (`asymmetric_tower_l`, L 13x10 = 130 cells)
        {
            "id": "sn-bgen-frost-beacon-watchkeep",
            "name": "서리 봉화대 성채 망루",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 4, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "서리 봉화성채", "en": "BEACON KEEP", "ja": "霜の烽火砦", "zh": "霜火烽燧堡"},
            "description": "거대한 주황빛 신호 화톳불이 타오르는 3/4 원통형 현무암 성가퀴 망루와 설원 석조 성벽 본채가 결합된 북방 봉화 요새.",
            "tags": ["snow", "fortress", "watchtower", "beacon", "nordic"],
            "passableCells": [[0, 9], [1, 9], [2, 9], [3, 9], [4, 9], [5, 9], [6, 9], [7, 9], [8, 9]],
            "stamps": [
                {"part": "sn_chimney_hearth", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "sn_wall_basalt_l", "mids": ["sn_wall_basalt_m", "sn_wall_shield_mB"], "right": "sn_wall_basalt_r"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 10, "left": "sn_wall_basalt_l", "mids": ["sn_wall_basalt_m"], "right": "sn_wall_basalt_r"},
                {"macro": "band_span", "x": 0, "y": 8, "w": 10, "left": "sn_plinth_basalt_m", "mids": ["sn_plinth_basalt_m"], "right": "sn_plinth_basalt_m"},
                {"part": "sn_portal_citadel_4w", "x": 3, "y": 6},
                # Right Forward Cylindrical Frost Beacon Watchtower (`x=9..12, y=0..9`, 1-tile overlapping drum steps -> seamless cylinder!)
                {"part": "sn_beacon_drum_base", "x": 9, "y": 4},
                {"part": "sn_beacon_drum_base", "x": 9, "y": 5},
                {"part": "sn_beacon_drum_base", "x": 9, "y": 6},
                {"part": "sn_beacon_drum_base", "x": 9, "y": 7},
                {"part": "sn_beacon_tower_top", "x": 9, "y": 0},
            ],
        },
        # 3. Hotspring Timber Lodge (`canopy_annex`, L 12x9 = 108 cells)
        {
            "id": "sn-bgen-hotspring-timber-lodge",
            "name": "설산 온천 통나무 산장",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "설산 온천산장", "en": "ONSEN LODGE", "ja": "雪山温泉山荘", "zh": "雪山温泉山庄"},
            "description": "고드름 맺힌 눈 처마 캐노피와 전경 통나무 통기둥 베란다 옆에 김이 피어오르는 노천 청록 온천탕 별관이 붙은 설산 휴양 산장.",
            "tags": ["snow", "hotspring", "onsen", "lodge", "inn"],
            "passableCells": [[0, 8], [1, 8], [6, 8], [7, 8]],
            "stamps": [
                {"part": "sn_chimney_hearth", "x": 5, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"part": "sn_wall_spruce_l", "x": 0, "y": 4},
                {"part": "sn_wall_hearth_mA", "x": 1, "y": 4},
                # Stamp portal at `y=4` (`y=4..6`) BEFORE `porch_span` (`y=6..7`) so icicle roof eave at `y=3` stays 100% unbroken!
                {"part": "sn_portal_meadhall_4w", "x": 2, "y": 4},
                {"part": "sn_wall_hearth_mA", "x": 6, "y": 4},
                {"part": "sn_wall_spruce_r", "x": 7, "y": 4},
                {
                    "macro": "porch_span",
                    "x": 0, "y": 6, "w": 8,
                    "left": "sn_porch_deck_m",
                    "mids": ["sn_porch_deck_m"],
                    "right": "sn_porch_deck_m",
                    "stairPart": "sn_stair_nordic_4w", "stairDx": 2, "stairDy": 1,
                },
                {"part": "sn_porch_col", "x": 0, "y": 4},
                {"part": "sn_porch_col", "x": 2, "y": 4},
                {"part": "sn_porch_col", "x": 5, "y": 4},
                {"part": "sn_porch_col", "x": 7, "y": 4},
                # Right Steaming Outdoor Hotspring Annex (`x=8..11, y=1..8`)
                {"macro": "wall_span", "x": 8, "y": 5, "w": 4, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA", "sn_wall_shield_mB"], "right": "sn_wall_spruce_r"},
                {"part": "sn_arcade_hotspring_4w", "x": 8, "y": 7},
                {"macro": "gable_wing", "x": 8, "y": 1, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 1, "front": "sn_gable_dragon_4w"},
            ],
        },
        # 4. Jarl's Ice-Basalt Citadel (`terrace_acropolis`, L 13x10 = 130 cells)
        {
            "id": "sn-bgen-jarl-ice-citadel",
            "name": "북방 야를의 빙석 요새관",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 3, "w": 2, "h": 1},
            "labels": {"ko": "빙석 요새관", "en": "ICE CITADEL", "ja": "氷石の城塞", "zh": "冰石要塞"},
            "description": "푸른 빙하 얼음기둥과 현무암으로 쌓은 2단 성채 축대와 광폭 계단 위에 철징 성문과 용머리 보루가 솟은 북방 야를의 통치 요새.",
            "tags": ["snow", "citadel", "jarl", "terrace", "ice"],
            "passableCells": [
                [0, 6], [0, 7], [12, 6], [12, 7], [12, 8], [12, 9],
                [5, 6], [6, 6], [5, 7], [6, 7], [5, 8], [6, 8], [5, 9], [6, 9],
            ],
            "stamps": [
                {"part": "sn_crown_dragon_2w", "x": 2, "y": 0},
                {"part": "sn_crown_dragon_2w", "x": 9, "y": 0},
                {"macro": "ridge_span", "x": 2, "y": 1, "w": 9, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 2, "y": 4, "w": 9, "left": "sn_wall_basalt_l", "mids": ["sn_wall_basalt_m"], "right": "sn_wall_basalt_r"},
                {"macro": "gable_wing", "x": 4, "y": 1, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 0, "front": "sn_gable_dragon_4w"},
                {"part": "sn_portal_citadel_4w", "x": 4, "y": 3},
                # 2-Tier Glacial-Ice & Basalt Retaining Terraces + Grand Nordic Staircase
                {"part": "sn_terrace_icewall_2w", "x": 2, "y": 6},
                {"part": "sn_terrace_icewall_2w", "x": 8, "y": 6},
                {"part": "sn_stair_nordic_4w", "x": 4, "y": 6},
                {"part": "sn_terrace_icewall_2w", "x": 0, "y": 8},
                {"part": "sn_terrace_icewall_2w", "x": 2, "y": 8},
                {"part": "sn_terrace_icewall_2w", "x": 8, "y": 8},
                {"part": "sn_terrace_icewall_2w", "x": 10, "y": 8},
                {"part": "sn_stair_nordic_4w", "x": 4, "y": 8},
            ],
        },
        # 5. Pine Fur & Mining Guild Courtyard (`courtyard_u`, L 13x9 = 117 cells)
        {
            "id": "sn-bgen-pine-guild-courtyard",
            "name": "설원 모피·광산 길드 중정",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 6, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "설원 모피길드", "en": "NORTH GUILD", "ja": "北方の猟鉱組合", "zh": "雪原皮矿公会"},
            "description": "모피 건조대와 푸른 빙정석 광차 아케이드가 놓인 ㄷ자 가문비나무 익랑이 화로 중정을 감싸는 설원 모피·광산 길드 본부.",
            "tags": ["snow", "guild", "mining", "fur", "courtyard"],
            "passableCells": [
                [4, 5], [5, 5], [6, 5], [7, 5], [8, 5],
                [4, 6], [4, 7], [4, 8],
            ],
            "stamps": [
                {"macro": "ridge_span", "x": 3, "y": 0, "w": 7, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"part": "sn_wall_spruce_l", "x": 3, "y": 3},
                {"part": "sn_arcade_guild_4w", "x": 4, "y": 3},
                {"part": "sn_wall_spruce_r", "x": 8, "y": 3},
                # Left Forward Fur & Ore Wing (`x=0..3, y=1..8`)
                {"macro": "gable_wing", "x": 0, "y": 1, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 1, "front": "sn_gable_dragon_4w"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA", "sn_wall_shield_mB"], "right": "sn_wall_spruce_r"},
                {"part": "sn_arcade_guild_4w", "x": 0, "y": 7},
                # Right Forward Fur & Ore Wing (`x=9..12, y=1..8`)
                {"macro": "gable_wing", "x": 9, "y": 1, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 1, "front": "sn_gable_dragon_4w"},
                {"macro": "wall_span", "x": 9, "y": 5, "w": 4, "left": "sn_wall_spruce_l", "mids": ["sn_wall_shield_mB", "sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_arcade_guild_4w", "x": 9, "y": 7},
                # Central Brazier Courtyard Gate (`x=5..8, y=6..8`)
                {"part": "sn_portal_meadhall_4w", "x": 5, "y": 6},
            ],
        },
        # 6. Runestone Forge Smithy (`arcade_hall`, M 9x7 = 63 cells)
        {
            "id": "sn-bgen-runestone-forge-smithy",
            "name": "룬석 화로 북방 대장간 공방",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "룬석 북방대장간", "en": "RUNE FORGE", "ja": "ルーン石鍛冶場", "zh": "符石北方铁匠铺"},
            "description": "푸른 빙광이 흐르는 조각 룬석과 현무암 용광로·모루·전투도끼 진열대가 열린 본채 옆으로 광석 창고가 붙은 북방 대장간.",
            "tags": ["snow", "forge", "smithy", "runestone", "nordic", "arcade"],
            "stamps": [
                {"part": "sn_chimney_hearth", "x": 1, "y": 0},
                {"part": "sn_chimney_hearth", "x": 4, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "sn_wall_basalt_l", "mids": ["sn_wall_basalt_m"], "right": "sn_wall_basalt_r"},
                {"part": "sn_arcade_runeforge_4w", "x": 0, "y": 4},
                {"part": "sn_roof_nordic_mA", "x": 6, "y": 2},
                {"part": "sn_roof_nordic_r", "x": 7, "y": 2},
                {"macro": "wall_span", "x": 6, "y": 5, "w": 3, "left": "sn_wall_basalt_m", "mids": ["sn_wall_basalt_m"], "right": "sn_wall_basalt_r"},
                {"part": "sn_plinth_basalt_m", "x": 6, "y": 6},
                {"part": "sn_plinth_basalt_m", "x": 7, "y": 6},
                {"part": "sn_plinth_basalt_m", "x": 8, "y": 6},
                {"part": "sn_portal_cabin_3x2", "x": 3, "y": 5},
            ],
        },
        # 7. Fur Trader Storehouse (`canopy_annex`, M 8x7 = 56 cells)
        {
            "id": "sn-bgen-fur-trader-storehouse",
            "name": "설원 겨울 모피 교역 상점",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "설원 모피교역소", "en": "FUR TRADER", "ja": "雪原毛皮交易所", "zh": "雪原毛皮商行"},
            "description": "따뜻한 등불이 켜진 2층 가문비나무 통나무 상점 옆으로 늑대·곰 모피 건조대와 빙정석 교역품 가판이 이어진 북방 교역 상점.",
            "tags": ["snow", "fur", "trader", "merchant", "shop", "canopy"],
            "stamps": [
                {"macro": "ridge_span", "x": 0, "y": 0, "w": 5, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA", "sn_wall_shield_mB"], "right": "sn_wall_spruce_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 5, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_plinth_basalt_m", "x": 0, "y": 5},
                {"part": "sn_plinth_basalt_m", "x": 1, "y": 5},
                {"part": "sn_roof_nordic_mA", "x": 5, "y": 1},
                {"part": "sn_roof_nordic_r", "x": 6, "y": 1},
                {"part": "sn_arcade_guild_4w", "x": 4, "y": 4},
                {"part": "sn_portal_cabin_3x2", "x": 2, "y": 5},
            ],
        },
        # 8. Hearth Baker Cabin (`cruciform_portico`, M 8x7 = 56 cells)
        {
            "id": "sn-bgen-hearth-baker-cabin",
            "name": "통나무 벽돌화덕 빵집 산장",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "설원 화덕빵집", "en": "HEARTH BAKERY", "ja": "雪山の石窯パン屋", "zh": "雪岭石炉面包房"},
            "description": "쌍둥이 화덕 굴뚝 아래 붉은 장작불 벽돌 오븐과 갓 구운 호밀빵 진열대가 놓이고 중앙 용머리 박공 현관이 돌출된 설원 빵집 산장.",
            "tags": ["snow", "bakery", "hearth", "cabin", "bread", "shop"],
            "stamps": [
                {"part": "sn_chimney_hearth", "x": 1, "y": 0},
                {"part": "sn_chimney_hearth", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 8, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_arcade_bakery_3w", "x": 0, "y": 4},
                {"part": "sn_arcade_bakery_3w", "x": 5, "y": 4},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 0, "front": "sn_gable_dragon_4w"},
                {"macro": "wall_span", "x": 2, "y": 5, "w": 4, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_plinth_basalt_m", "x": 5, "y": 6},
                {"part": "sn_portal_cabin_3x2", "x": 2, "y": 5},
            ],
        },
        # 9. Nordic Stave Chapel (`asymmetric_tower_l`, L 10x8 = 80 cells)
        {
            "id": "sn-bgen-nordic-stave-chapel",
            "name": "목조 용머리 스타브 성소 예배당",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "북방 스타브성소", "en": "STAVE CHAPEL", "ja": "北方スターヴ聖堂", "zh": "北方木板圣堂"},
            "description": "용머리 옥탑이 솟은 가문비나무 본당 옆으로 다층 눈 덮인 널지붕과 황금 십자 용마루 첨탑 종루가 비대칭으로 솟은 북방 스타브 예배당.",
            "tags": ["snow", "chapel", "stave", "sanctuary", "nordic", "temple"],
            "passableCells": [[0, 7], [1, 7], [2, 7], [3, 7], [4, 7], [5, 7]],
            "stamps": [
                {"part": "sn_crown_dragon_2w", "x": 2, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 6, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA", "sn_wall_shield_mB"], "right": "sn_wall_hearth_mA"},
                {"macro": "band_span", "x": 0, "y": 6, "w": 6, "left": "sn_plinth_basalt_m", "mids": ["sn_plinth_basalt_m"], "right": "sn_plinth_basalt_m"},
                {"part": "sn_portal_meadhall_4w", "x": 1, "y": 4},
                # Right Tiered Borgund-Style Stave Belfry Tower (`x=6..9, y=0..7`)
                {"macro": "wall_span", "x": 6, "y": 5, "w": 4, "left": "sn_wall_hearth_mA", "mids": ["sn_wall_shield_mB", "sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"macro": "band_span", "x": 6, "y": 7, "w": 4, "left": "sn_plinth_basalt_m", "mids": ["sn_plinth_basalt_m"], "right": "sn_plinth_basalt_m"},
                {"macro": "wall_span", "x": 6, "y": 3, "w": 4, "left": "sn_wall_hearth_mA", "mids": ["sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_tower_stave_top", "x": 6, "y": 0},
            ],
        },
        # 10. Hunter Smokehouse Lodge (`courtyard_u`, L 10x8 = 80 cells)
        {
            "id": "sn-bgen-hunter-smokehouse-lodge",
            "name": "설원 사냥꾼 연어·사슴고기 훈제 오두막",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 7, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "설원 훈제오두막", "en": "SMOKEHOUSE", "ja": "狩人の燻製小屋", "zh": "雪原猎人熏肉屋"},
            "description": "연어와 사슴고기가 매달린 오리나무 훈제 화로 본채와 모피 건조대 서익·통나무 숙소 동익이 눈 쌓인 중정을 감싸는 사냥꾼 오두막.",
            "tags": ["snow", "hunter", "smokehouse", "lodge", "courtyard", "cabin"],
            "passableCells": [[4, 6], [5, 6], [4, 7], [5, 7]],
            "stamps": [
                {"part": "sn_chimney_hearth", "x": 3, "y": 0},
                {"part": "sn_chimney_hearth", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA", "sn_wall_shield_mB"], "right": "sn_wall_spruce_r"},
                {"part": "sn_arcade_smokehouse_4w", "x": 3, "y": 4},
                {"macro": "gable_wing", "x": 0, "y": 2, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 0, "front": "sn_gable_dragon_4w"},
                {"part": "sn_arcade_guild_4w", "x": 0, "y": 6},
                {"macro": "gable_wing", "x": 6, "y": 2, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 0, "front": "sn_gable_dragon_4w"},
                {"macro": "wall_span", "x": 6, "y": 6, "w": 4, "left": "sn_wall_spruce_l", "mids": ["sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_plinth_basalt_m", "x": 9, "y": 7},
                {"part": "sn_portal_cabin_3x2", "x": 6, "y": 6},
            ],
        },
        # 11. Harbor Longship Boathouse (`arcade_hall`, L 10x8 = 80 cells)
        {
            "id": "sn-bgen-harbor-longship-boathouse",
            "name": "빙하 피오르 항구 바이킹 롱십 선박고",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "바이킹 롱십선박고", "en": "BOATHOUSE", "ja": "氷河港の竜船庫", "zh": "冰峡长船船坞"},
            "description": "좌·우 피오르 진수대 아케이드 안에 용머리 클링커 롱십 선수와 원형 방패가 정박하고 중앙 박공 선장실 대문이 돌출된 바이킹 선박고.",
            "tags": ["snow", "harbor", "longship", "boathouse", "viking", "arcade"],
            "stamps": [
                {"part": "sn_crown_dragon_2w", "x": 1, "y": 0},
                {"part": "sn_crown_dragon_2w", "x": 7, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "sn_roof_nordic_l", "mids": ["sn_roof_nordic_mA", "sn_roof_nordic_mB"], "right": "sn_roof_nordic_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "sn_wall_spruce_l", "mids": ["sn_wall_shield_mB", "sn_wall_hearth_mA"], "right": "sn_wall_spruce_r"},
                {"part": "sn_arcade_boathouse_4w", "x": 0, "y": 5},
                {"part": "sn_arcade_boathouse_4w", "x": 6, "y": 5},
                {"macro": "gable_wing", "x": 3, "y": 2, "valley": "sn_gable_valley_4w", "slope": "sn_gable_slope_4w", "slopeRows": 0, "front": "sn_gable_dragon_4w"},
                {"part": "sn_portal_meadhall_4w", "x": 3, "y": 5},
            ],
        },
    ]

    return {
        "kitId": "snow-north-bgen-v1",
        "title": "북방 설원·바이킹(snow-north) 조립형 중·대형(M·L·XL) 11종 건축 키트 v1",
        "summary": f"북방 설원 잠금 팔레트(pv=0·av=0·#000000=0) {len(parts)}종 소형 조립 부품 + M·L·XL 11종 바이킹 랜드마크·설원 마을 건축물",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/snow-north.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["snow-north", "viking", "nordic", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }


def main() -> None:
    import sys

    bgen_root = ROOT / "harness" / "building-gen"
    if str(bgen_root) not in sys.path:
        sys.path.insert(0, str(bgen_root))
    from building_gen.assemble import load_and_assemble_kit

    if PARTS_DIR.exists():
        shutil.rmtree(PARTS_DIR)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_snow_parts(PARTS_DIR)
    spec = build_snow_kit_spec(parts)
    kit_path = OUT_DIR / "kit.json"
    kit_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _spec, _pimgs, compounds, errors, warnings = load_and_assemble_kit(kit_path, write_assembled=True)
    for w in warnings:
        print(f"  [WARN] {w}")
    assert not errors, f"snow-north gate errors: {errors}"
    for c in compounds:
        print(
            f"  [PASS] {c.id:36s} {c.tier.upper():6s} {c.width:2d}x{c.height:<2d} "
            f"topology={c.topology:18s} open={c.open_cell_ratio*100:4.1f}%"
        )
    print(f"[w3_snow_bgen] generated {len(parts)} parts & {len(spec['compounds'])} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
