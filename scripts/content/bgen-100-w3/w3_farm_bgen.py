#!/usr/bin/env python3
"""Wave-3 Pastoral Farm Valley Modular Building Kit (`farm-valley-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 architectural parts locked 100% to
`harness/building-gen/palettes/farm-valley.json` (`pv=0, av=0, pb=0`) and
assembles 6 multi-topology `L` landmarks:
  1. `fm-bgen-gambrel-barn-silo` (`asymmetric_tower_l`, 13x10)
  2. `fm-bgen-homestead-veranda-manor` (`canopy_annex`, 12x9)
  3. `fm-bgen-glass-conservatory-cloister` (`cloister_quad`, 12x10)
  4. `fm-bgen-harvest-market-arcade` (`arcade_hall`, 12x9)
  5. `fm-bgen-windmill-winery-terrace` (`terrace_acropolis`, 13x10)
  6. `fm-bgen-equestrian-stable-courtyard` (`courtyard_u`, 13x9)
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness/building-gen/palettes/farm-valley.json"
OUT_DIR = ROOT / "tiledata/farm-valley/bgen-v1"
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
# Shared Pastoral Shaders
# ==============================================================================

def _gambrel_shake_px(cv: Canvas, x: int, y: int, *, tone: int = 0, seed: int = 11) -> RGBA:
    """Two-pitch gambrel cedar-shake shader (`y=4..21` sunlit upper pitch, `y=22..42` steeper lower pitch)."""
    upper = y < 22
    if y == 21:
        return cv.c("aka", 6 if x % 4 != 3 else 4)
    if y == 22:
        return cv.c("cha", 2 if x % 4 == 3 else 3)

    course = (y - 4) // 4
    cy = (y - 4) % 4
    stag = (course % 2) * 2
    sx = (x + stag) % 4
    hv = _h2((x + stag) // 4, course, seed)

    if tone > 0:
        if cy == 3 or sx == 3:
            return cv.c("cha", 3)
        if cy == 0:
            return cv.c("cha", 7 if hv % 7 == 0 else 6)
        return cv.c("cha", 6 if upper else 5)

    if tone < 0:
        if cy == 3 or sx == 3:
            return cv.c("cha", 1)
        if cy == 0:
            return cv.c("cha", 4 if upper else 3)
        return cv.c("cha", 3 if upper else 2)

    if sx == 3:
        return cv.c("cha", 2 if upper else 1)
    if cy == 3:
        return cv.c("cha", 2 if sx == 2 else 3)
    if upper:
        if cy == 0:
            return cv.c("cha", 7) if (hv % 13 == 0 and sx == 1) else cv.c("cha", 6 if sx in (0, 1) else 5)
        return cv.c("cha", 5 if sx in (0, 1) else 4)
    else:
        if cy == 0:
            return cv.c("aka", 5) if (hv % 9 == 0 and sx == 1) else cv.c("cha", 5 if sx == 0 else 4)
        if cy == 1:
            return cv.c("cha", 4 if sx in (0, 1) else 3)
        return cv.c("cha", 3 if hv % 4 != 0 else 2)


def _paint_white_fascia_eave(cv: Canvas, x0: int, x1: int, y_top: int = 43) -> None:
    for x in range(x0, x1 + 1):
        cv.set(x, y_top, cv.c("white", 6 if x % 4 != 0 else 5))
        cv.set(x, y_top + 1, cv.c("white", 4 if x % 2 == 0 else 3))
        rafter = (x % 4) in (1, 2)
        cv.set(x, y_top + 2, cv.c("cha", 6) if rafter else cv.c("wood", 2))
        cv.set(x, y_top + 3, cv.c("cha", 4) if rafter else cv.c("wood", 2))
        cv.set(x, y_top + 4, cv.c("wood", 3) if rafter else cv.c("wood", 1))


def _paint_river_cobble_plinth(cv: Canvas, x0: int, x1: int, y_top: int, y_bot: int, seed: int = 31) -> None:
    for y in range(y_top, y_bot + 1):
        for x in range(x0, x1 + 1):
            if y == y_top:
                cv.set(x, y, cv.c("stone", 5 if x % 8 != 4 else 3))
            elif y == y_bot:
                cv.set(x, y, cv.c("ink", 1) if x % 3 != 0 else cv.c("stone", 0))
            elif y == y_bot - 1:
                cv.set(x, y, cv.c("stone", 1 if (x % 5 in (1, 2)) else 0))
            else:
                rc = (y - y_top - 1) // 3
                ry = (y - y_top - 1) % 3
                stag = (rc % 2) * 3
                rx = (x + stag) % 6
                hv = _h2((x + stag) // 6, rc, seed)
                if ry == 2 or rx == 5:
                    cv.set(x, y, cv.c("moss", 1) if hv % 6 == 0 else cv.c("pavement", 1))
                elif ry == 0 and rx in (1, 2):
                    cv.set(x, y, cv.c("stone", 4 if hv % 3 != 0 else 3))
                else:
                    cv.set(x, y, cv.c("stone", 3 if hv % 2 == 0 else 2))


def _barn_red_board_px(cv: Canvas, x: int, y: int, seed: int = 5) -> RGBA:
    xm = x % 4
    hv = _h2(x // 4, y // 8, seed)
    if y == 0:
        return cv.c("maple", 1)
    if xm == 0:
        return cv.c("red", 1 if y % 6 != 3 else 2)
    if xm == 1:
        return cv.c("red", 4 if hv % 4 != 0 else 3)
    if y % 11 == 0 and xm in (2, 3) and hv % 3 == 0:
        return cv.c("maple", 2)
    return cv.c("red", 3 if xm == 2 else 2)


def _log_course_px(cv: Canvas, x: int, y: int, seed: int = 23) -> RGBA:
    lc = y // 4
    ly = y % 4
    hv = _h2(x // 6, lc, seed)
    if ly == 0:
        return cv.c("cedar", 5 if hv % 3 != 0 else 6)
    if ly == 1:
        return cv.c("cha", 6 if (x + lc) % 7 != 0 else 5)
    if ly == 2:
        return cv.c("cedar", 3 if hv % 4 != 0 else 4)
    return cv.c("cream", 3) if (x + lc * 2) % 5 in (1, 2) else cv.c("wood", 2)


def _paint_farm_window(cv: Canvas, x0: int, y0: int, w: int, h: int, flowerbox: bool = True) -> None:
    cv.hline(x0, x0 + w - 1, y0 + h, cv.c("wood", 1))
    for y in range(y0, y0 + h):
        for x in range(x0, x0 + w):
            if y == y0 or y == y0 + h - 1 or x == x0 or x == x0 + w - 1:
                cv.set(x, y, cv.c("white", 6 if (y == y0 or x == x0) else 4))
            elif x == x0 + w // 2 or y == y0 + h // 2:
                cv.set(x, y, cv.c("white", 5))
            else:
                glint = (x - x0 + y - y0) in (2, 3) and y < y0 + h // 2
                warm = y >= y0 + h - 3
                if glint:
                    cv.set(x, y, cv.c("glass", 6))
                elif warm:
                    cv.set(x, y, cv.c("yellow", 4 if (x + y) % 2 == 0 else 3))
                else:
                    cv.set(x, y, cv.c("glass", 3 if x < x0 + w // 2 else 2))
    if flowerbox and y0 + h + 3 < cv.h:
        by = y0 + h
        cv.rect(x0 - 1, by, x0 + w, by + 2, cv.c("cha", 4))
        cv.hline(x0 - 1, x0 + w, by + 2, cv.c("wood", 2))
        for fx in range(x0 - 1, x0 + w + 1):
            if fx % 3 == 0:
                cv.set(fx, by - 1, cv.c("pink", 4))
                cv.set(fx, by, cv.c("foliage", 5))
            elif fx % 3 == 1:
                cv.set(fx, by - 1, cv.c("yellow", 5))
                cv.set(fx, by, cv.c("foliage", 4))
            else:
                cv.set(fx, by, cv.c("foliage", 3))


# ==============================================================================
# Part Generator (30 Crisp Modular Parts)
# ==============================================================================

def generate_farm_parts(parts_dir: Path) -> list[dict[str, Any]]:
    R = _load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, role: str, tw: int, th: int, **extra: Any) -> Canvas:
        d: dict[str, Any] = {"id": pid, "name": pid, "file": f"{pid}.png", "role": role, "w": tw, "h": th}
        d.update(extra)
        defs.append(d)
        return Canvas(tw, th, R)

    # 1-4: Gambrel Hip Roof (`2x3` ends with `hip_34`, `1x3` mids mA & mB)
    for side in ("l", "r"):
        pid = f"fm_roof_gambrel_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 3, projection="hip_34", minSideEavePx=24)
        is_l = side == "l"
        for y in range(4, 43):
            outer = int(round((1.0 - (y - 4) / 14.0) * 22)) if y < 18 else 0
            t_rib = (y - 4) / 38.0
            rib = int(round(24 * (1.0 - t_rib) + 2 * t_rib))
            if is_l:
                for x in range(outer, cv.w):
                    if y <= 6 and x >= rib:
                        col = cv.c("aka", 6 if y == 4 else (5 if y == 5 else 3))
                    elif x in (rib - 1, rib):
                        col = cv.c("white", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("wood", 2) if x == outer else _gambrel_shake_px(cv, x, y, tone=1, seed=11)
                    else:
                        col = _gambrel_shake_px(cv, x, y, tone=0, seed=11)
                    cv.set(x, y, col)
            else:
                x_end = (cv.w - 1) - outer
                rib_r = (cv.w - 1) - rib
                for x in range(0, x_end + 1):
                    if y <= 6 and x <= rib_r:
                        col = cv.c("aka", 6 if y == 4 else (5 if y == 5 else 3))
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("white", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("wood", 1) if x == x_end else _gambrel_shake_px(cv, x, y, tone=-1, seed=11)
                    else:
                        col = _gambrel_shake_px(cv, x, y, tone=0, seed=11)
                    cv.set(x, y, col)
        _paint_white_fascia_eave(cv, 0, cv.w - 1, 43)
        cv.save(parts_dir, pid)

    for var in ("A", "B"):
        pid = f"fm_roof_gambrel_m{var}"
        cv = reg(pid, "roof_mid", 1, 3)
        seed = 11 if var == "A" else 37
        for x in range(16):
            cv.set(x, 4, cv.c("aka", 6 if x % 4 != 0 else 5))
            cv.set(x, 5, cv.c("aka", 5 if x % 2 == 0 else 4))
            cv.set(x, 6, cv.c("cha", 3))
        for y in range(7, 43):
            for x in range(16):
                cv.set(x, y, _gambrel_shake_px(cv, x, y, tone=0, seed=seed))
        if var == "B":
            for x in range(4, 12):
                ty = 25 + int(abs(x - 7.5) * 0.8)
                cv.set(x, ty, cv.c("white", 6 if x < 8 else 4))
                cv.set(x, ty + 1, cv.c("red", 3))
            cv.rect(5, 29, 10, 35, cv.c("white", 5))
            for ly in (30, 32, 34):
                cv.hline(6, 9, ly, cv.c("wood", 2))
            cv.hline(4, 11, 36, cv.c("white", 6))
        _paint_white_fascia_eave(cv, 0, 15, 43)
        cv.save(parts_dir, pid)

    # 5-7: `╱╲` Hayloft Pulley Gable Trio (`4w` = 64px)
    def _diag_shake_slope(cv: Canvas, x: int, y: int) -> RGBA:
        cx = 31.5
        dx = abs(x - cx)
        if x in (31, 32):
            return cv.c("white", 6 if x == 31 else 4)
        diag = (y + (int(dx) if x < cx else -int(dx))) % 4
        if x < 31:
            if x <= 1:
                return cv.c("white", 6)
            return cv.c("cha", 3 if diag == 0 else (6 if diag == 1 else 5))
        else:
            if x >= 62:
                return cv.c("white", 3)
            return cv.c("cha", 1 if diag == 0 else (4 if diag == 1 else 3))

    cv = reg("fm_gable_valley_4w", "gable_valley", 4, 2)
    for y in range(32):
        half_w = min(32, 6 + int(y * 0.92))
        x0, x1 = 32 - half_w, 31 + half_w
        for x in range(max(0, x0), min(64, x1 + 1)):
            if x in (x0, x0 + 1) and y < 28:
                cv.set(x, y, cv.c("cha", 2))
            elif x in (x1 - 1, x1) and y < 28:
                cv.set(x, y, cv.c("cha", 1))
            else:
                cv.set(x, y, _diag_shake_slope(cv, x, y))
    cv.save(parts_dir, "fm_gable_valley_4w")

    cv = reg("fm_gable_slope_4w", "gable_slope", 4, 1)
    for y in range(16):
        for x in range(64):
            cv.set(x, y, _diag_shake_slope(cv, x, y))
    cv.save(parts_dir, "fm_gable_slope_4w")

    cv = reg("fm_gable_hayloft_4w", "gable_front", 4, 2)
    for y in range(32):
        for x in range(64):
            dx = abs(x - 31.5)
            rake_y = int(dx * 0.72)
            if y < rake_y:
                cv.set(x, y, _diag_shake_slope(cv, x, y))
            elif rake_y <= y <= rake_y + 2:
                cv.set(x, y, cv.c("white", 6 if (y == rake_y and x < 32) else (5 if y == rake_y + 1 else 3)))
            elif y == rake_y + 3:
                cv.set(x, y, cv.c("red", 1))
            else:
                if x in (0, 63):
                    cv.set(x, y, cv.c("white", 5 if x == 0 else 3))
                elif x in (1, 62):
                    cv.set(x, y, cv.c("white", 6 if x == 1 else 4))
                else:
                    cv.set(x, y, _barn_red_board_px(cv, x, y, seed=19))
    cv.rect(30, 3, 33, 8, cv.c("cha", 6))
    cv.vline(31, 8, 12, cv.c("steel", 1))
    cv.rect(30, 11, 33, 13, cv.c("steel", 4))
    cv.rect(22, 13, 41, 30, cv.c("white", 6))
    cv.rect(24, 15, 39, 29, cv.c("wood", 1))
    cv.rect(25, 22, 32, 29, cv.c("yellow", 4))
    cv.hline(25, 32, 25, cv.c("cha", 4))
    cv.rect(33, 24, 38, 29, cv.c("yellow", 3))
    cv.hline(0, 63, 30, cv.c("white", 6))
    cv.hline(0, 63, 31, cv.c("wood", 2))
    cv.save(parts_dir, "fm_gable_hayloft_4w")

    # 8-11: White Iron-Ribbed Glass Conservatory Roof & Arched Cloister Bay
    def _glass_panel_px(cv: Canvas, x: int, y: int, tone: int = 0) -> RGBA:
        xm = x % 8
        if xm == 0:
            return cv.c("white", 6 if tone >= 0 else 4)
        if xm == 7:
            return cv.c("coolwhite", 2)
        if y in (12, 22):
            return cv.c("white", 5 if tone >= 0 else 3)
        glint = ((x + y) % 9) in (0, 1) and y < 20
        fern = y >= 17 and ((x * 3 + y) % 7 in (0, 1, 2))
        if glint:
            return cv.c("white", 6) if (x + y) % 9 == 0 else cv.c("glass", 6)
        if fern:
            return cv.c("foliage", 5 if tone >= 0 else 3)
        base_idx = 5 if tone > 0 else (4 if tone == 0 else 2)
        return cv.c("glass", base_idx if y < 16 else max(1, base_idx - 1))

    for side in ("l", "r"):
        pid = f"fm_glass_roof_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 2, projection="hip_34", minSideEavePx=20)
        is_l = side == "l"
        for y in range(2, 29):
            outer = int(round((1.0 - (y - 2) / 8.0) * 18)) if y < 10 else 0
            rib = int(round(20 * (1.0 - (y - 2) / 26.0) + 2))
            if is_l:
                for x in range(outer, 32):
                    if y <= 4 and x >= rib:
                        col = cv.c("white", 6 if y < 4 else 4)
                    elif x in (rib - 1, rib):
                        col = cv.c("white", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("coolwhite", 2) if x == outer else _glass_panel_px(cv, x, y, tone=1)
                    else:
                        col = _glass_panel_px(cv, x, y, tone=0)
                    cv.set(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 4 and x <= rib_r:
                        col = cv.c("white", 6 if y < 4 else 4)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("white", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("steel", 2) if x == x_end else _glass_panel_px(cv, x, y, tone=-1)
                    else:
                        col = _glass_panel_px(cv, x, y, tone=0)
                    cv.set(x, y, col)
        for x in range(32):
            cv.set(x, 29, cv.c("white", 6))
            cv.set(x, 30, cv.c("coolwhite", 3))
            cv.set(x, 31, cv.c("steel", 2))
        cv.save(parts_dir, pid)

    cv = reg("fm_glass_roof_m", "roof_mid", 1, 2)
    for x in range(16):
        cv.set(x, 2, cv.c("white", 6))
        cv.set(x, 3, cv.c("coolwhite", 4 if x % 4 != 0 else 5))
        cv.set(x, 4, cv.c("glass", 3))
    for y in range(5, 29):
        for x in range(16):
            cv.set(x, y, _glass_panel_px(cv, x, y, tone=0))
    for x in range(16):
        cv.set(x, 29, cv.c("white", 6))
        cv.set(x, 30, cv.c("coolwhite", 3))
        cv.set(x, 31, cv.c("steel", 2))
    cv.save(parts_dir, "fm_glass_roof_m")

    # 11: `fm_cloister_glass_bay` (`4x2`, `piloti_bay`, grounded=True — Triple-Arch Botanical Colonnade!)
    #     Piers at `x=0..4`, `19..23`, `40..44`, `59..63` so the central `x=24..39` arch is a wide open botanical portal!
    cv = reg("fm_cloister_glass_bay", "piloti_bay", 4, 2, grounded=True)
    for y in range(0, 9):
        for x in range(64):
            if y in (0, 8):
                cv.set(x, y, cv.c("white", 6 if y == 0 else 4))
            elif x % 8 == 0:
                cv.set(x, y, cv.c("white", 5))
            else:
                cv.set(x, y, cv.c("glass", 5 if (x + y) % 5 == 0 else 3))
    # Botanical crest medallion above central arch (`x=27..36, y=2..7`)
    cv.rect(27, 2, 36, 7, cv.c("white", 6))
    cv.rect(28, 3, 35, 6, cv.c("foliage", 4))
    cv.set(31, 4, cv.c("pink", 4))
    cv.set(32, 4, cv.c("yellow", 5))
    for y in range(9, 32):
        for x in range(64):
            in_pier = (x <= 4) or (18 <= x <= 22) or (41 <= x <= 45) or (x >= 59)
            if x < 20:
                acx, rx_a = 11.5, 6.8
            elif x <= 43:
                acx, rx_a = 31.5, 9.0
            else:
                acx, rx_a = 52.0, 6.8
            in_arch = y < 17 and ((x - acx) / rx_a) ** 2 + ((17 - y) / 7.5) ** 2 > 1.0
            if in_pier or in_arch:
                if y >= 27:
                    col = cv.c("ink", 1) if y == 31 else (cv.c("stone", 1) if y == 30 else cv.c("stone", 4))
                elif x in (0, 18, 41, 59):
                    col = cv.c("white", 6)
                elif x in (4, 22, 45, 63):
                    col = cv.c("coolwhite", 2)
                else:
                    col = cv.c("white", 5 if y % 4 != 0 else 4)
                cv.set(x, y, col)
    cv.save(parts_dir, "fm_cloister_glass_bay")

    # 12-15: Pure Crimson Barn Clapboard Walls (`1x2`, crisp white timber stringcourse at bottom — NO mid-wall cobbles!)
    for pid, role, mode in [
        ("fm_wall_barn_l", "wall_left", "l"),
        ("fm_wall_barn_mA", "wall_mid", "mA"),
        ("fm_wall_barn_mB", "wall_mid", "mB"),
        ("fm_wall_barn_r", "wall_right", "r"),
    ]:
        cv = reg(pid, role, 1, 2)
        for y in range(29):
            for x in range(16):
                if mode == "l" and x <= 2:
                    cv.set(x, y, cv.c("wood", 2) if x == 0 else cv.c("white", 6 if x == 1 else 4))
                elif mode == "r" and x >= 13:
                    cv.set(x, y, cv.c("wood", 1) if x == 15 else cv.c("white", 5 if x == 13 else 3))
                else:
                    cv.set(x, y, _barn_red_board_px(cv, x, y, seed=7 if mode != "mB" else 29))
        if mode == "mA":
            _paint_farm_window(cv, 3, 6, 10, 14, flowerbox=False)
        elif mode == "mB":
            for i in range(12):
                cv.set(2 + i, 6 + i, cv.c("white", 5))
                cv.set(13 - i, 6 + i, cv.c("white", 4))
        cv.hline(0, 15, 29, cv.c("white", 6))
        cv.hline(0, 15, 30, cv.c("white", 4))
        cv.hline(0, 15, 31, cv.c("wood", 2))
        cv.save(parts_dir, pid)

    # 16-17: Honey-Cedar Homestead Log Walls (`fm_wall_log_mA` window bay + `fm_wall_log_post` saddle-notch bay — NO mid-wall cobbles!)
    cv = reg("fm_wall_log_mA", "wall_mid", 1, 2)
    for y in range(29):
        for x in range(16):
            cv.set(x, y, _log_course_px(cv, x, y, seed=41))
    _paint_farm_window(cv, 3, 5, 10, 13, flowerbox=True)
    cv.hline(0, 15, 29, cv.c("cha", 6))
    cv.hline(0, 15, 30, cv.c("cha", 4))
    cv.hline(0, 15, 31, cv.c("wood", 2))
    cv.save(parts_dir, "fm_wall_log_mA")

    cv = reg("fm_wall_log_post", "wall_mid", 1, 2)
    for y in range(29):
        for x in range(16):
            cv.set(x, y, _log_course_px(cv, x, y, seed=59))
    # Saddle-notched `◎` log end-grain stack + warm wrought-iron homestead lantern!
    for lc in range(7):
        yc = lc * 4
        cv.rect(1, yc, 4, yc + 2, cv.c("cha", 7))
        cv.set(2, yc + 1, cv.c("cha", 4))
        cv.hline(1, 4, yc + 3, cv.c("wood", 2))
    cv.rect(9, 10, 12, 16, cv.c("yellow", 5))
    cv.hline(8, 13, 9, cv.c("steel", 2))
    cv.hline(8, 13, 17, cv.c("steel", 2))
    cv.hline(0, 15, 29, cv.c("cha", 6))
    cv.hline(0, 15, 30, cv.c("cha", 4))
    cv.hline(0, 15, 31, cv.c("wood", 2))
    cv.save(parts_dir, "fm_wall_log_post")

    # 18: `fm_plinth_cobble_m` (`1x1` = 16x16, `band_mid`, grounded=True — Ground-Only River-Cobble Foundation!)
    cv = reg("fm_plinth_cobble_m", "band_mid", 1, 1, grounded=True)
    cv.hline(0, 15, 0, cv.c("white", 5))
    cv.hline(0, 15, 1, cv.c("stone", 4))
    _paint_river_cobble_plinth(cv, 0, 15, 2, 15, seed=53)
    cv.save(parts_dir, "fm_plinth_cobble_m")

    # 19: `fm_arcade_stable_4w` (`4x2`, `arcade_bay`, grounded=True)
    cv = reg("fm_arcade_stable_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(5):
        for x in range(64):
            cv.set(x, y, cv.c("cha", 6 if y == 0 else 5) if y < 3 else cv.c("wood", 2))
    cv.rect(0, 5, 63, 27, cv.c("wood", 1))
    for px0, pw in [(0, 5), (29, 6), (59, 5)]:
        for y in range(5, 28):
            for dx in range(pw):
                cv.set(px0 + dx, y, cv.c("cha", 6 if dx == 1 else (5 if dx == 2 else 3)))
    for sx0 in (5, 35):
        cv.rect(sx0 + 3, 8, sx0 + 11, 13, cv.c("yellow", 4))
        cv.hline(sx0 + 2, sx0 + 12, 13, cv.c("cha", 4))
        cv.rect(sx0 + 14, 10, sx0 + 21, 14, cv.c("stone", 3))
        cv.rect(sx0 + 15, 11, sx0 + 20, 12, cv.c("glass", 5))
        for y in range(17, 28):
            for x in range(sx0, sx0 + 24):
                if y in (17, 27) or x in (sx0, sx0 + 23):
                    cv.set(x, y, cv.c("white", 5 if y == 17 else 3))
                elif abs((x - sx0) * 10 - (y - 17) * 23) <= 18 or abs((sx0 + 23 - x) * 10 - (y - 17) * 23) <= 18:
                    cv.set(x, y, cv.c("white", 5))
                else:
                    cv.set(x, y, cv.c("cha", 5 if (x % 3 != 0) else 3))
    _paint_river_cobble_plinth(cv, 0, 63, 28, 31, seed=61)
    cv.save(parts_dir, "fm_arcade_stable_4w")

    # 20-21: Cylindrical Grain Silo (`fm_silo_dome_top` 4x4 `radial_34` + `fm_silo_stone_base` 4x3 `radial_34`)
    cv = reg("fm_silo_dome_top", "tower_top", 4, 4, projection="radial_34")
    cx_s = 31.5
    cv.rect(27, 4, 36, 10, cv.c("steel", 4))
    cv.hline(25, 38, 3, cv.c("white", 6))
    cv.hline(26, 37, 2, cv.c("red", 4))
    cv.vline(31, 0, 2, cv.c("steel", 5))
    for x in range(2, 62):
        nx = (x - cx_s) / 29.5
        if abs(nx) > 1.0:
            continue
        y_top_d = int(round(26 - math.sqrt(max(0.0, 1.0 - nx * nx)) * 18.0))
        y_bot_d = int(round(26 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 13.0))
        rib = int(round(math.asin(max(-1.0, min(1.0, nx))) * 7.0))
        for y in range(y_top_d, y_bot_d + 1):
            if y >= y_bot_d - 1:
                col = cv.c("red", 3 if nx < 0 else 2)
            elif rib % 2 == 0 and abs(nx * 7.0 - round(nx * 7.0)) < 0.16:
                col = cv.c("steel", 2)
            elif nx < -0.25:
                col = cv.c("white", 6 if y < y_top_d + 6 else 5)
            elif nx < 0.25:
                col = cv.c("steel", 6 if y < y_top_d + 5 else 5)
            else:
                col = cv.c("steel", 4 if nx < 0.65 else 3)
            cv.set(x, y, col)
    for x in range(7, 57):
        nx = (x - cx_s) / 24.5
        y_start = int(round(27 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 12.0))
        for y in range(y_start, 64):
            hoop = y in (45, 55)
            if y == y_start:
                col = cv.c("stone", 1)
            elif hoop:
                col = cv.c("steel", 5 if nx < 0 else 2)
            elif x % 4 == 0:
                col = cv.c("cha", 3 if nx < 0.2 else 2)
            else:
                col = cv.c("cha", 6 if nx < -0.2 else (5 if nx < 0.3 else 3))
            cv.set(x, y, col)
    for y in range(36, 64):
        cv.set(44, y, cv.c("steel", 5))
        cv.set(48, y, cv.c("steel", 3))
        if y % 4 == 0:
            cv.hline(45, 47, y, cv.c("white", 5))
    cv.save(parts_dir, "fm_silo_dome_top")

    cv = reg("fm_silo_stone_base", "tower_base", 4, 3, projection="radial_34", minEllipseSagPx=10, grounded=True)
    for x in range(7, 57):
        nx = (x - cx_s) / 24.5
        y_bot_c = int(round(35 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 12.0))
        y_stone = int(round(18 + math.sqrt(max(0.0, 1.0 - nx * nx)) * 8.0))
        for y in range(0, min(48, y_bot_c + 1)):
            if y >= y_bot_c - 1:
                col = cv.c("ink", 1) if y == y_bot_c else cv.c("stone", 1)
            elif y >= y_stone:
                rc = (y - y_stone) // 4
                stag = (rc % 2) * 3
                joint = ((x + stag) % 6 == 0) or ((y - y_stone) % 4 == 3)
                col = cv.c("stone", 2 if joint else (5 if nx < -0.15 else (4 if nx < 0.35 else 2)))
            else:
                hoop = y in (6, 15)
                if hoop:
                    col = cv.c("steel", 5 if nx < 0 else 2)
                elif x % 4 == 0:
                    col = cv.c("cha", 3 if nx < 0.2 else 2)
                else:
                    col = cv.c("cha", 6 if nx < -0.2 else (5 if nx < 0.3 else 3))
            cv.set(x, y, col)
    cv.rect(27, 28, 35, 39, cv.c("steel", 2))
    cv.rect(28, 29, 34, 38, cv.c("steel", 4))
    cv.save(parts_dir, "fm_silo_stone_base")

    # 22: `fm_windmill_sails_top` (`4x4`, `tower_top`, `pavilion_34` — exact `x=7..56` shaft match with `fm_silo_stone_base`!)
    cv = reg("fm_windmill_sails_top", "tower_top", 4, 4, projection="pavilion_34", minSideEavePx=12)
    # 3/4 Octagonal shingled windmill cap (`x=2..61` -> `w_roof=60`, side eaves `y=14..28` = 15px >= 12px!)
    for y in range(6, 30):
        inset = max(0, (14 - y) * 2) if y < 14 else 0
        xl, xr = 2 + inset, 61 - inset
        for x in range(xl, xr + 1):
            if y <= 8:
                col = cv.c("aka", 6 if x < 32 else 4)
            elif y >= 28:
                col = cv.c("white", 6 if y == 28 else 3)
            elif x in (xl, xl + 1):
                col = cv.c("cha", 6)
            elif x in (xr - 1, xr):
                col = cv.c("cha", 2)
            else:
                col = _gambrel_shake_px(cv, x, y + 6, tone=(1 if x < 18 else (-1 if x > 45 else 0)), seed=67)
            cv.set(x, y, col)
    # Cylindrical timber-stave & steel-hoop mill shaft (`x=7..56` -> `w_shaft=50`, `60 - 50 = 10px >= 8px` overhang!)
    for y in range(30, 64):
        for x in range(7, 57):
            nx = (x - cx_s) / 24.5
            hoop = y in (42, 54)
            if y == 30:
                col = cv.c("wood", 1)
            elif hoop:
                col = cv.c("steel", 5 if nx < 0 else 2)
            elif x % 4 == 0:
                col = cv.c("cha", 3 if nx < 0.2 else 2)
            else:
                col = cv.c("cha", 6 if nx < -0.2 else (5 if nx < 0.3 else 3))
            cv.set(x, y, col)
    for arm_dx, arm_dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
        for step in range(3, 24):
            bx = int(round(31.5 + arm_dx * step * 1.05))
            by = int(round(24.5 + arm_dy * step * 0.95))
            cv.rect(bx, by, bx + 1, by + 1, cv.c("cha", 5))
            if step >= 7:
                for w_off in range(2, 6):
                    sx = bx + (-arm_dy) * w_off
                    sy = by + arm_dx * w_off
                    if 2 <= sx <= 61 and 2 <= sy <= 52:
                        cv.set(sx, sy, cv.c("white", 6 if w_off % 2 == 0 else 5) if step % 3 != 0 else cv.c("cha", 5))
    cv.rect(29, 22, 34, 27, cv.c("red", 4))
    cv.rect(30, 23, 33, 26, cv.c("white", 6))
    cv.save(parts_dir, "fm_windmill_sails_top")

    # 23: `fm_chimney_brick` (`1x2`, `chimney_topdown`)
    cv = reg("fm_chimney_brick", "chimney_topdown", 1, 2)
    for y in range(1, 8):
        for x in range(2, 14):
            if 5 <= x <= 10 and 3 <= y <= 5:
                cv.set(x, y, cv.c("kuro", 1))
            elif y in (1, 2) or x == 2:
                cv.set(x, y, cv.c("white", 6))
            else:
                cv.set(x, y, cv.c("cream", 4 if x < 9 else 2))
    cv.hline(3, 12, 8, cv.c("brick", 1))
    for y in range(9, 30):
        for x in range(3, 13):
            ry = (y - 9) % 4
            stag = (((y - 9) // 4) % 2) * 3
            joint = (ry == 3) or ((x + stag) % 5 == 0)
            if x == 3:
                cv.set(x, y, cv.c("brick", 5))
            elif x == 12:
                cv.set(x, y, cv.c("brick", 1))
            else:
                cv.set(x, y, cv.c("cream", 3) if joint else cv.c("brick", 4 if x < 8 else 3))
    cv.hline(2, 13, 30, cv.c("stone", 2))
    cv.save(parts_dir, "fm_chimney_brick")

    # 24: `fm_portal_barn_4w` (`4x3`, `grand_portal`, grounded=True)
    cv = reg("fm_portal_barn_4w", "grand_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            if x in (0, 63):
                cv.set(x, y, cv.c("white", 6 if x == 0 else 3))
            else:
                cv.set(x, y, _barn_red_board_px(cv, x, y, seed=83))
    cv.rect(16, 2, 47, 10, cv.c("wood", 2))
    cv.rect(17, 3, 46, 9, cv.c("cha", 6))
    cv.rect(18, 4, 45, 8, cv.c("floorwood", 1))
    for wx in (27, 31, 35):
        cv.vline(wx, 5, 7, cv.c("yellow", 5))
    cv.hline(4, 59, 12, cv.c("steel", 1))
    cv.hline(4, 59, 13, cv.c("steel", 4))
    for rx in (12, 26, 37, 51):
        cv.rect(rx, 11, rx + 2, 15, cv.c("steel", 5))
    cv.rect(7, 14, 56, 44, cv.c("white", 6))
    for leaf_x0 in (9, 32):
        lw, lh = 22, 28
        for dy in range(lh):
            for dx in range(lw):
                x, y = leaf_x0 + dx, 16 + dy
                on_border = dx in (0, 1, lw - 2, lw - 1) or dy in (0, 1, lh - 2, lh - 1) or dy == lh // 2
                on_x = abs(dx * lh - dy * lw) < 38 or abs((lw - 1 - dx) * lh - dy * lw) < 38
                if on_border or on_x:
                    cv.set(x, y, cv.c("white", 6 if dx < lw // 2 else 5))
                else:
                    cv.set(x, y, cv.c("red", 3 if dx % 4 != 0 else 2))
    for lx in (3, 58):
        cv.rect(lx, 18, lx + 2, 23, cv.c("yellow", 5))
        cv.hline(lx - 1, lx + 3, 17, cv.c("steel", 2))
    _paint_river_cobble_plinth(cv, 0, 63, 44, 47, seed=89)
    cv.save(parts_dir, "fm_portal_barn_4w")

    # 25: `fm_portal_ranch_4w` (`4x2` = 64x32, `portal`, grounded=True — Symmetric 4w Timber Ranch Portal!)
    cv = reg("fm_portal_ranch_4w", "portal", 4, 2, grounded=True)
    for y in range(28):
        for x in range(64):
            cv.set(x, y, _log_course_px(cv, x, y, seed=97))
    for y in range(0, 7):
        inset = 6 - y
        cv.hline(3 + inset, 60 - inset, y, cv.c("aka", 5 if y % 2 == 0 else 4))
    cv.hline(3, 60, 7, cv.c("white", 6))
    cv.rect(14, 8, 49, 28, cv.c("white", 6))
    for y in range(10, 28):
        for x in range(16, 48):
            if x in (31, 32):
                cv.set(x, y, cv.c("wood", 2))
            elif y < 16 and 19 <= x <= 44 and x not in (30, 33):
                cv.set(x, y, cv.c("yellow", 4 if (x + y) % 3 != 0 else 5))
            else:
                cv.set(x, y, cv.c("cha", 5 if x % 3 != 0 else 4))
    _paint_river_cobble_plinth(cv, 0, 14, 26, 31, seed=101)
    _paint_river_cobble_plinth(cv, 49, 63, 26, 31, seed=103)
    cv.rect(15, 28, 48, 29, cv.c("cha", 6))
    cv.hline(15, 48, 30, cv.c("stone", 1))
    cv.hline(15, 48, 31, cv.c("ink", 1))
    cv.save(parts_dir, "fm_portal_ranch_4w")

    # 26: `fm_porch_deck_m` (`1x2` = 16x32, `porch_mid`, grounded=True)
    #     `y=0..15` (tile 0) = floorboards; `y=16..18` (top of tile 1) = sunlit bullnose right under `fm_porch_col` foot (`y=47`)!
    cv = reg("fm_porch_deck_m", "porch_mid", 1, 2, grounded=True)
    for y in range(16):
        for x in range(16):
            px_mod = x % 4
            if y == 0:
                cv.set(x, y, cv.c("cha", 5))
            elif px_mod == 0:
                cv.set(x, y, cv.c("cha", 4))
            else:
                cv.set(x, y, cv.c("cha", 6 if (px_mod == 1 and y % 7 != 0) else 5))
    cv.hline(0, 15, 16, cv.c("cha", 7))
    cv.hline(0, 15, 17, cv.c("white", 6))
    cv.hline(0, 15, 18, cv.c("cha", 4))
    _paint_river_cobble_plinth(cv, 0, 15, 19, 31, seed=109)
    cv.save(parts_dir, "fm_porch_deck_m")

    # 27: `fm_porch_col` (`1x3` = 16x48, `porch_column`, minShaftPx=46 — Lands directly on deck front bullnose!)
    cv = reg("fm_porch_col", "porch_column", 1, 3, minShaftPx=46)
    cv.rect(2, 0, 13, 2, cv.c("white", 6))
    cv.hline(2, 13, 3, cv.c("cha", 5))
    for y in range(0, 48):
        if y >= 43:
            for x in range(4, 12):
                cv.set(x, y, cv.c("white", 6 if x < 8 else 4) if y == 43 else cv.c("stone", 4 if x < 8 else 2))
        elif y >= 4:
            cv.set(5, y, cv.c("wood", 2))
            cv.set(6, y, cv.c("cha", 7))
            cv.set(7, y, cv.c("cha", 6))
            cv.set(8, y, cv.c("cha", 5))
            cv.set(9, y, cv.c("cha", 4))
            cv.set(10, y, cv.c("wood", 2))
    for i in range(4):
        cv.set(4 - i, 4 + i, cv.c("cha", 6))
        cv.set(11 + i, 4 + i, cv.c("cha", 4))
    cv.save(parts_dir, "fm_porch_col")

    # 28: `fm_porch_stair_4w` (`4x2` = 64x32, `terrace_stair`, grounded=True — C6 Stair Overbite from `y=3`!)
    cv = reg("fm_porch_stair_4w", "terrace_stair", 4, 2, grounded=True)
    for y in range(3, 32):
        for x in range(64):
            if x <= 5 or x >= 58:
                is_l = x <= 5
                if y == 3:
                    cv.set(x, y, cv.c("white", 6 if is_l else 5))
                elif y >= 30:
                    cv.set(x, y, cv.c("ink", 1) if y == 31 else cv.c("stone", 1))
                else:
                    cv.set(x, y, cv.c("stone", 5 if (is_l and x in (1, 2)) else 3))
                continue
            sy = (y - 3) % 7
            if y >= 30:
                cv.set(x, y, cv.c("ink", 1) if y == 31 else cv.c("stone", 1))
            elif sy == 0:
                cv.set(x, y, cv.c("cha", 7 if x % 6 != 0 else 6))
            elif sy in (1, 2, 3, 4):
                cv.set(x, y, cv.c("cha", 6 if sy in (1, 2) else 5))
            else:
                cv.set(x, y, cv.c("cha", 4))
    cv.save(parts_dir, "fm_porch_stair_4w")

    # 29: `fm_arcade_market_4w` (`4x2`, `arcade_bay`, grounded=True)
    cv = reg("fm_arcade_market_4w", "arcade_bay", 4, 2, grounded=True)
    for y in range(9):
        for x in range(64):
            stripe = ((x // 4) % 2 == 0)
            if y == 8:
                if stripe:
                    cv.set(x, y, cv.c("green", 3))
            else:
                cv.set(x, y, cv.c("green", 4 if y < 6 else 3) if stripe else cv.c("white", 6 if y < 6 else 4))
    cv.rect(0, 9, 63, 27, cv.c("wood", 1))
    for px0 in (0, 30, 59):
        cv.rect(px0, 9, min(63, px0 + 4), 27, cv.c("cha", 5))
        cv.vline(px0 + 1, 9, 27, cv.c("cha", 6))
    crates = [(6, 17, "red", 4), (18, 17, "yellow", 5), (36, 17, "orange", 4), (48, 17, "green", 4)]
    for cx0, cy0, cramp, cidx in crates:
        cv.rect(cx0, cy0, cx0 + 9, cy0 + 8, cv.c("cha", 5))
        cv.rect(cx0 + 1, cy0 + 1, cx0 + 8, cy0 + 5, cv.c(cramp, cidx))
        for bx in range(cx0 + 1, cx0 + 8, 2):
            cv.set(bx, cy0 + 2, cv.c(cramp, min(len(R[cramp]) - 1, cidx + 1)))
        cv.rect(cx0, cy0 + 6, cx0 + 9, cy0 + 10, cv.c("cha", 4))
    _paint_river_cobble_plinth(cv, 0, 63, 28, 31, seed=113)
    cv.save(parts_dir, "fm_arcade_market_4w")

    # 30: `fm_terrace_winery_2w` (`2x2`, `wall_fence`, grounded=True)
    cv = reg("fm_terrace_winery_2w", "wall_fence", 2, 2, grounded=True)
    cv.rect(0, 2, 31, 5, cv.c("white", 5))
    cv.hline(0, 31, 2, cv.c("white", 6))
    _paint_river_cobble_plinth(cv, 0, 31, 6, 31, seed=127)
    for vy in range(7, 22):
        for vx in range(4, 15):
            if (vx + vy * 2) % 5 in (0, 1):
                cv.set(vx, vy, cv.c("foliage", 4 if vx % 2 == 0 else 5))
            elif (vx * 3 + vy) % 11 == 0:
                cv.set(vx, vy, cv.c("red", 2))
    cv.rect(18, 15, 28, 28, cv.c("cha", 5))
    cv.rect(19, 13, 27, 16, cv.c("cha", 7))
    cv.hline(18, 28, 18, cv.c("steel", 3))
    cv.hline(18, 28, 24, cv.c("steel", 3))
    cv.vline(28, 15, 28, cv.c("cha", 3))
    cv.save(parts_dir, "fm_terrace_winery_2w")

    # ==========================================================================
    # 31-53: Pastoral Village Everyday Shop, Cafe, Forge, Creamery & Clinic Parts
    # ==========================================================================

    def _sage_shingle_px(cv: Canvas, x: int, y: int, *, tone: int = 0, seed: int = 131) -> RGBA:
        course = (y - 2) // 4
        cy = (y - 2) % 4
        stag = (course % 2) * 2
        sx = (x + stag) % 4
        hv = _h2((x + stag) // 4, course, seed)
        if tone > 0:
            if cy == 3 or sx == 3:
                return cv.c("midori", 3)
            return cv.c("midori", 6 if (cy == 0 and hv % 5 == 0) else 5)
        if tone < 0:
            if cy == 3 or sx == 3:
                return cv.c("midori", 1)
            return cv.c("midori", 3 if cy == 0 else 2)
        if cy == 3 or sx == 3:
            return cv.c("midori", 2)
        if cy == 0:
            return cv.c("foliage", 5) if (hv % 11 == 0 and sx == 1) else cv.c("midori", 5 if sx in (0, 1) else 4)
        return cv.c("midori", 4 if sx in (0, 1) else 3)

    def _cream_clapboard_px(cv: Canvas, x: int, y: int, seed: int = 149) -> RGBA:
        ry = y % 4
        hv = _h2(x // 6, y // 4, seed)
        if ry == 3:
            return cv.c("cream", 3 if hv % 3 != 0 else 2)
        if ry == 0:
            return cv.c("white", 6)
        return cv.c("white", 5 if hv % 4 != 0 else 4)

    # 31-34: Sage-Green Cottage Shingle 3/4 Hip Roof (`2x2` ends `hip_34`, `1x2` mids mA/mB)
    for side in ("l", "r"):
        pid = f"fm_roof_sage_{side}"
        cv = reg(pid, "roof_left" if side == "l" else "roof_right", 2, 2, projection="hip_34", minSideEavePx=20)
        is_l = side == "l"
        for y in range(2, 28):
            outer = int(round((1.0 - (y - 2) / 8.0) * 18)) if y < 10 else 0
            rib = int(round(20 * (1.0 - (y - 2) / 25.0) + 2))
            if is_l:
                for x in range(outer, 32):
                    if y <= 4 and x >= rib:
                        col = cv.c("white", 6 if y == 2 else 5)
                    elif x in (rib - 1, rib):
                        col = cv.c("white", 6 if x == rib - 1 else 4)
                    elif x < rib - 1:
                        col = cv.c("midori", 2) if x == outer else _sage_shingle_px(cv, x, y, tone=1, seed=131)
                    else:
                        col = _sage_shingle_px(cv, x, y, tone=0, seed=131)
                    cv.set(x, y, col)
            else:
                x_end = 31 - outer
                rib_r = 31 - rib
                for x in range(0, x_end + 1):
                    if y <= 4 and x <= rib_r:
                        col = cv.c("white", 6 if y == 2 else 4)
                    elif x in (rib_r, rib_r + 1):
                        col = cv.c("white", 5 if x == rib_r else 3)
                    elif x > rib_r + 1:
                        col = cv.c("midori", 1) if x == x_end else _sage_shingle_px(cv, x, y, tone=-1, seed=131)
                    else:
                        col = _sage_shingle_px(cv, x, y, tone=0, seed=131)
                    cv.set(x, y, col)
        for x in range(32):
            cv.set(x, 28, cv.c("white", 6))
            cv.set(x, 29, cv.c("white", 4))
            cv.set(x, 30, cv.c("cha", 5 if (x % 4 in (1, 2)) else 3))
            cv.set(x, 31, cv.c("wood", 2))
        cv.save(parts_dir, pid)

    for var in ("A", "B"):
        pid = f"fm_roof_sage_m{var}"
        cv = reg(pid, "roof_mid", 1, 2)
        seed = 131 if var == "A" else 157
        for x in range(16):
            cv.set(x, 2, cv.c("white", 6))
            cv.set(x, 3, cv.c("white", 4 if x % 2 == 0 else 5))
            cv.set(x, 4, cv.c("midori", 3))
        for y in range(5, 28):
            for x in range(16):
                cv.set(x, y, _sage_shingle_px(cv, x, y, tone=0, seed=seed))
        if var == "B":
            for x in range(4, 12):
                ty = 11 + int(abs(x - 7.5) * 0.9)
                cv.set(x, ty, cv.c("white", 6 if x < 8 else 4))
            cv.rect(5, 15, 10, 22, cv.c("white", 5))
            cv.rect(6, 16, 9, 21, cv.c("yellow", 4))
            cv.set(7, 17, cv.c("yellow", 5))
            cv.hline(4, 11, 23, cv.c("white", 6))
        for x in range(16):
            cv.set(x, 28, cv.c("white", 6))
            cv.set(x, 29, cv.c("white", 4))
            cv.set(x, 30, cv.c("cha", 5 if (x % 4 in (1, 2)) else 3))
            cv.set(x, 31, cv.c("wood", 2))
        cv.save(parts_dir, pid)

    # 35-38: Cream Village Clapboard Walls (`1x2`, `wall_left/mid/right`)
    for pid, role, mode in [
        ("fm_wall_cream_l", "wall_left", "l"),
        ("fm_wall_cream_mA", "wall_mid", "mA"),
        ("fm_wall_cream_mB", "wall_mid", "mB"),
        ("fm_wall_cream_r", "wall_right", "r"),
    ]:
        cv = reg(pid, role, 1, 2)
        for y in range(29):
            for x in range(16):
                if mode == "l" and x <= 2:
                    cv.set(x, y, cv.c("wood", 2) if x == 0 else cv.c("cha", 6 if x == 1 else 4))
                elif mode == "r" and x >= 13:
                    cv.set(x, y, cv.c("wood", 1) if x == 15 else cv.c("cha", 5 if x == 13 else 3))
                elif y >= 22:
                    cv.set(x, y, cv.c("cha", 5 if (x % 3 != 0) else 4))
                else:
                    cv.set(x, y, _cream_clapboard_px(cv, x, y, seed=163 if mode != "mB" else 179))
        if mode == "mA":
            cv.rect(1, 5, 2, 17, cv.c("midori", 4))
            cv.rect(13, 5, 14, 17, cv.c("midori", 3))
            _paint_farm_window(cv, 3, 5, 10, 12, flowerbox=True)
        elif mode == "mB":
            # Herbal wreath & warm cedar trim panel
            for wy in range(7, 15):
                for wx in range(4, 12):
                    d = math.hypot(wx - 7.5, wy - 10.5)
                    if 2.1 <= d <= 3.7:
                        cv.set(wx, wy, cv.c("foliage", 4 if (wx + wy) % 2 == 0 else 5))
            cv.set(7, 7, cv.c("red", 4))
            cv.set(8, 7, cv.c("red", 3))
        cv.hline(0, 15, 21, cv.c("white", 6))
        cv.hline(0, 15, 29, cv.c("cha", 6))
        cv.hline(0, 15, 30, cv.c("cha", 4))
        cv.hline(0, 15, 31, cv.c("wood", 2))
        cv.save(parts_dir, pid)

    # 39-40: Compact 3w Cottage Gable Wing (`fm_gable_cottage_3w_val`, `fm_gable_cottage_3w_front`)
    def _diag_cottage_3w_px(cv: Canvas, x: int, y: int) -> RGBA:
        cx = 23.5
        dx = abs(x - cx)
        if x in (23, 24):
            return cv.c("white", 6 if x == 23 else 4)
        diag = (y + (int(dx) if x < cx else -int(dx))) % 4
        if x < 23:
            if x <= 1:
                return cv.c("white", 6)
            return cv.c("cha", 4 if diag == 0 else (7 if diag == 1 else 6))
        if x >= 46:
            return cv.c("white", 3)
        return cv.c("cha", 2 if diag == 0 else (4 if diag == 1 else 3))

    cv = reg("fm_gable_cottage_3w_val", "gable_valley", 3, 2)
    for y in range(32):
        half_w = min(24, 4 + int(y * 0.72))
        x0, x1 = 24 - half_w, 23 + half_w
        for x in range(max(0, x0), min(48, x1 + 1)):
            if x in (x0, x0 + 1) and y < 28:
                cv.set(x, y, cv.c("cha", 3))
            elif x in (x1 - 1, x1) and y < 28:
                cv.set(x, y, cv.c("cha", 1))
            else:
                cv.set(x, y, _diag_cottage_3w_px(cv, x, y))
    cv.save(parts_dir, "fm_gable_cottage_3w_val")

    cv = reg("fm_gable_cottage_3w_front", "gable_front", 3, 2)
    for y in range(32):
        for x in range(48):
            dx = abs(x - 23.5)
            rake_y = int(dx * 0.78)
            if y < rake_y:
                cv.set(x, y, _diag_cottage_3w_px(cv, x, y))
            elif rake_y <= y <= rake_y + 2:
                cv.set(x, y, cv.c("white", 6 if x < 24 else 4))
            else:
                cv.set(x, y, _cream_clapboard_px(cv, x, y, seed=191))
    _paint_farm_window(cv, 19, 14, 10, 12, flowerbox=True)
    cv.hline(0, 47, 30, cv.c("cha", 6))
    cv.hline(0, 47, 31, cv.c("wood", 2))
    cv.save(parts_dir, "fm_gable_cottage_3w_front")

    # 41: `fm_gable_bakery_4w` (`4x2`, `gable_front` — Warm Brick & Cream Bakery Cross-Gable with Wheat Emblem!)
    cv = reg("fm_gable_bakery_4w", "gable_front", 4, 2)
    for y in range(32):
        for x in range(64):
            dx = abs(x - 31.5)
            rake_y = int(dx * 0.72)
            if y < rake_y:
                cv.set(x, y, cv.c("midori", 5 if (x + y) % 3 != 0 else 4) if x < 32 else cv.c("midori", 3 if (x + y) % 3 != 0 else 2))
            elif rake_y <= y <= rake_y + 2:
                cv.set(x, y, cv.c("white", 6 if x < 32 else 4))
            else:
                cv.set(x, y, _cream_clapboard_px(cv, x, y, seed=197))
    # Golden pretzel / wheat-sheaf bakery roundel (`cx=31.5, cy=19.5, r=6.5`)
    for y in range(12, 27):
        for x in range(24, 40):
            d = math.hypot(x - 31.5, y - 19.5)
            if 5.2 <= d <= 6.6:
                cv.set(x, y, cv.c("cha", 6 if x < 32 else 4))
            elif d < 5.2:
                cv.set(x, y, cv.c("yellow", 5) if (abs(x - 31.5) <= 1.8 or abs(y - 19.5) <= 1.5) else cv.c("orange", 3))
    cv.hline(0, 63, 30, cv.c("white", 6))
    cv.hline(0, 63, 31, cv.c("wood", 2))
    cv.save(parts_dir, "fm_gable_bakery_4w")

    # Helper for 4x2 Pastoral Village Shopfronts (`grounded=True`, double doors centered at `x=22..41`)
    def _paint_village_shopfront_4w(
        cv: Canvas,
        *,
        stripe_a: tuple[str, int],
        stripe_b: tuple[str, int],
        door_ramp: str,
        plaque_ramp: str,
        plaque_accent: str,
        display_kind: str,
        seed: int,
    ) -> None:
        for y in range(28):
            for x in range(64):
                cv.set(x, y, _cream_clapboard_px(cv, x, y, seed=seed))
        # Striped canvas shop awning (`y=2..8`)
        for y in range(2, 9):
            for x in range(2, 62):
                st = ((x // 4) % 2 == 0)
                if y == 8 and not st:
                    continue
                cr, ci = stripe_a if st else stripe_b
                cv.set(x, y, cv.c(cr, max(1, ci - (1 if y >= 6 else 0))))
        # Central Sign Plaque (`x=22..41, y=0..4`)
        cv.rect(22, 0, 41, 4, cv.c("wood", 2))
        cv.rect(23, 1, 40, 3, cv.c(plaque_ramp, 3))
        cv.rect(29, 1, 34, 3, cv.c(plaque_accent, 5))
        # Left & Right Display Windows (`x=4..19` & `x=44..59, y=10..23`)
        for wx0 in (4, 44):
            cv.rect(wx0, 10, wx0 + 15, 23, cv.c("white", 6))
            cv.rect(wx0 + 1, 11, wx0 + 14, 22, cv.c("glass", 3))
            cv.vline(wx0 + 7, 11, 22, cv.c("white", 5))
            if display_kind == "seed":
                cv.rect(wx0 + 2, 17, wx0 + 5, 21, cv.c("green", 4))
                cv.rect(wx0 + 9, 16, wx0 + 12, 21, cv.c("yellow", 5))
                cv.set(wx0 + 3, 18, cv.c("red", 4))
            elif display_kind == "bakery":
                cv.rect(wx0 + 2, 18, wx0 + 6, 21, cv.c("cha", 6))
                cv.rect(wx0 + 9, 17, wx0 + 13, 21, cv.c("orange", 4))
                cv.set(wx0 + 4, 17, cv.c("yellow", 5))
            elif display_kind == "creamery":
                cv.rect(wx0 + 2, 17, wx0 + 6, 21, cv.c("yellow", 5))  # cheese wheel
                cv.rect(wx0 + 9, 15, wx0 + 12, 21, cv.c("white", 6))  # milk bottle
            elif display_kind == "vet":
                cv.rect(wx0 + 2, 16, wx0 + 5, 21, cv.c("foliage", 5))
                cv.rect(wx0 + 9, 16, wx0 + 12, 21, cv.c("teal", 4))
        # Centered Double Shop Doors (`x=22..41, y=9..27`)
        cv.rect(21, 9, 42, 27, cv.c("white", 6))
        for y in range(10, 28):
            for x in range(23, 41):
                if x in (31, 32):
                    cv.set(x, y, cv.c("wood", 2))
                elif 11 <= y <= 17 and x not in (23, 30, 33, 40):
                    cv.set(x, y, cv.c("yellow", 5 if (x + y) % 3 == 0 else 4))
                else:
                    cv.set(x, y, cv.c(door_ramp, 4 if x < 32 else 3))
        _paint_river_cobble_plinth(cv, 0, 21, 26, 31, seed=seed + 3)
        _paint_river_cobble_plinth(cv, 42, 63, 26, 31, seed=seed + 5)
        cv.rect(22, 28, 41, 29, cv.c("stone", 4))
        cv.hline(22, 41, 30, cv.c("stone", 1))
        cv.hline(22, 41, 31, cv.c("ink", 1))

    # 42: `fm_portal_seed_store_4w`
    cv = reg("fm_portal_seed_store_4w", "portal", 4, 2, grounded=True)
    _paint_village_shopfront_4w(
        cv, stripe_a=("red", 4), stripe_b=("white", 6), door_ramp="midori",
        plaque_ramp="midori", plaque_accent="yellow", display_kind="seed", seed=211,
    )
    # Burlap grain sacks & leaning spade at shopfront corners
    cv.rect(1, 21, 5, 26, cv.c("cha", 6))
    cv.rect(58, 21, 62, 26, cv.c("straw", 4))
    cv.save(parts_dir, "fm_portal_seed_store_4w")

    # 43: `fm_canopy_seed_annex_3w` (`3x3` = 48x48, `arcade_bay`, grounded=True)
    cv = reg("fm_canopy_seed_annex_3w", "arcade_bay", 3, 3, grounded=True)
    for y in range(4, 18):
        for x in range(48):
            st = ((x // 4) % 2 == 0)
            cv.set(x, y, cv.c("midori", 5 if y < 11 else 4) if st else cv.c("white", 6 if y < 11 else 4))
    cv.hline(0, 47, 18, cv.c("cha", 6))
    cv.rect(0, 19, 47, 43, cv.c("wood", 2))
    for px0 in (1, 22, 43):
        cv.rect(px0, 19, px0 + 3, 43, cv.c("cha", 6))
    # Seed barrels, potting soil sacks & watering cans under canopy
    for bx0, cr, ci in [(6, "cha", 5), (14, "straw", 4), (27, "red", 4), (35, "foliage", 5)]:
        cv.rect(bx0, 32, bx0 + 6, 42, cv.c(cr, ci))
        cv.hline(bx0, bx0 + 6, 35, cv.c("steel", 4))
    _paint_river_cobble_plinth(cv, 0, 47, 44, 47, seed=223)
    cv.save(parts_dir, "fm_canopy_seed_annex_3w")

    # 44: `fm_portal_bakery_cafe_4w`
    cv = reg("fm_portal_bakery_cafe_4w", "portal", 4, 2, grounded=True)
    _paint_village_shopfront_4w(
        cv, stripe_a=("aka", 5), stripe_b=("white", 6), door_ramp="cha",
        plaque_ramp="aka", plaque_accent="yellow", display_kind="bakery", seed=229,
    )
    cv.save(parts_dir, "fm_portal_bakery_cafe_4w")

    # 45: `fm_chimney_forge_2w` (`2x2`, `chimney_topdown` — Wide River-Stone Forge Chimney, P9 compliant!)
    cv = reg("fm_chimney_forge_2w", "chimney_topdown", 2, 2)
    for y in range(1, 9):
        for x in range(6, 26):
            if 10 <= x <= 21 and 3 <= y <= 6:
                cv.set(x, y, cv.c("kuro", 1))
            elif y in (1, 2) or x in (6, 7):
                cv.set(x, y, cv.c("white", 6))
            else:
                cv.set(x, y, cv.c("stone", 4 if x < 18 else 2))
    cv.set(14, 4, cv.c("orange", 5))  # tiny forge spark deep inside soot flue
    for y in range(9, 31):
        for x in range(7, 25):
            rc = (y - 9) // 4
            joint = ((y - 9) % 4 == 3) or ((x + (rc % 2) * 3) % 6 == 0)
            cv.set(x, y, cv.c("stone", 2) if joint else cv.c("stone", 5 if x < 14 else (4 if x < 20 else 3)))
    cv.hline(6, 25, 31, cv.c("stone", 2))
    cv.save(parts_dir, "fm_chimney_forge_2w")

    # 46: `fm_portal_farrier_4w` (`4x2`, `portal`, grounded=True — Blacksmith & Farrier Portal)
    cv = reg("fm_portal_farrier_4w", "portal", 4, 2, grounded=True)
    for y in range(28):
        for x in range(64):
            cv.set(x, y, _log_course_px(cv, x, y, seed=233))
    # Wrought-iron horseshoe sign plaque (`x=23..40, y=1..8`)
    cv.rect(23, 1, 40, 8, cv.c("steel", 2))
    cv.rect(28, 2, 35, 7, cv.c("steel", 5))
    cv.rect(30, 2, 33, 5, cv.c("wood", 2))
    # Heavy iron-strapped double oak forge doors (`x=18..45, y=9..27`) + wagon wheel leaning at left
    cv.rect(17, 9, 46, 27, cv.c("stone", 5))
    for y in range(10, 28):
        for x in range(19, 45):
            if x in (31, 32):
                cv.set(x, y, cv.c("ink", 1))
            elif y in (14, 22):
                cv.set(x, y, cv.c("steel", 4 if x % 4 != 0 else 5))
            else:
                cv.set(x, y, cv.c("cha", 5 if x < 32 else 4))
    for wy in range(15, 27):
        for wx in range(3, 15):
            d = math.hypot(wx - 9, wy - 21)
            if 4.2 <= d <= 5.5 or d <= 1.3:
                cv.set(wx, wy, cv.c("cha", 6))
    _paint_river_cobble_plinth(cv, 0, 17, 26, 31, seed=239)
    _paint_river_cobble_plinth(cv, 46, 63, 26, 31, seed=241)
    cv.rect(18, 28, 45, 29, cv.c("stone", 4))
    cv.hline(18, 45, 30, cv.c("stone", 1))
    cv.hline(18, 45, 31, cv.c("ink", 1))
    cv.save(parts_dir, "fm_portal_farrier_4w")

    # 47: `fm_arcade_forge_4w` (`4x2`, `arcade_bay`, grounded=True — Open glowing coal forge & steel anvil!)
    cv = reg("fm_arcade_forge_4w", "arcade_bay", 4, 2, grounded=True)
    cv.rect(0, 0, 63, 4, cv.c("cha", 5))
    cv.hline(0, 63, 0, cv.c("cha", 7))
    cv.rect(0, 5, 63, 27, cv.c("wood", 1))
    for px0 in (0, 29, 59):
        cv.rect(px0, 5, min(63, px0 + 4), 27, cv.c("cha", 6))
    # Stone hearth & glowing orange/yellow forge fire (`x=8..23, y=10..26`)
    cv.rect(8, 10, 23, 26, cv.c("stone", 3))
    cv.rect(11, 16, 20, 23, cv.c("red", 3))
    cv.rect(13, 18, 18, 22, cv.c("orange", 5))
    cv.rect(14, 19, 17, 21, cv.c("yellow", 5))
    # Steel anvil on oak block (`x=38..48, y=19..26`) + water quench barrel (`x=51..57, y=18..26`)
    cv.rect(40, 22, 46, 26, cv.c("cha", 4))
    cv.rect(37, 19, 49, 21, cv.c("steel", 5))
    cv.rect(51, 18, 57, 26, cv.c("cha", 5))
    cv.hline(51, 57, 19, cv.c("glass", 5))
    _paint_river_cobble_plinth(cv, 0, 63, 28, 31, seed=251)
    cv.save(parts_dir, "fm_arcade_forge_4w")

    # 48: `fm_portal_creamery_4w` (`4x2`, `portal`, grounded=True)
    cv = reg("fm_portal_creamery_4w", "portal", 4, 2, grounded=True)
    _paint_village_shopfront_4w(
        cv, stripe_a=("blue", 4), stripe_b=("white", 6), door_ramp="blue",
        plaque_ramp="blue", plaque_accent="yellow", display_kind="creamery", seed=257,
    )
    cv.save(parts_dir, "fm_portal_creamery_4w")

    # 49: `fm_canopy_dairy_3w` (`3x3` = 48x48, `arcade_bay`, grounded=True — Milk-churn & cheese-wheel loading dock)
    cv = reg("fm_canopy_dairy_3w", "arcade_bay", 3, 3, grounded=True)
    for y in range(4, 18):
        for x in range(48):
            st = ((x // 4) % 2 == 0)
            cv.set(x, y, cv.c("blue", 4 if y < 11 else 3) if st else cv.c("white", 6 if y < 11 else 5))
    cv.hline(0, 47, 18, cv.c("white", 6))
    cv.rect(0, 19, 47, 43, cv.c("wood", 2))
    for px0 in (1, 22, 43):
        cv.rect(px0, 19, px0 + 3, 43, cv.c("white", 6))
    # Gleaming stainless milk churns & stacked golden cheese wheels
    for mx0 in (7, 14):
        cv.rect(mx0, 31, mx0 + 4, 42, cv.c("steel", 5))
        cv.hline(mx0 + 1, mx0 + 3, 30, cv.c("white", 6))
    for cx0 in (28, 35):
        cv.rect(cx0, 34, cx0 + 5, 37, cv.c("yellow", 5))
        cv.rect(cx0, 38, cx0 + 5, 42, cv.c("cha", 5))
    _paint_river_cobble_plinth(cv, 0, 47, 44, 47, seed=263)
    cv.save(parts_dir, "fm_canopy_dairy_3w")

    # 50: `fm_portal_cider_inn_4w` (`4x2`, `portal`, grounded=True — Apple Cider Tavern Entrance)
    cv = reg("fm_portal_cider_inn_4w", "portal", 4, 2, grounded=True)
    for y in range(28):
        for x in range(64):
            cv.set(x, y, _log_course_px(cv, x, y, seed=269))
    # Oak cider-cask & red-apple sign plaque (`x=20..43, y=0..6`)
    cv.rect(20, 0, 43, 6, cv.c("wood", 2))
    cv.rect(22, 1, 41, 5, cv.c("cha", 6))
    cv.rect(30, 2, 33, 4, cv.c("red", 4))
    _paint_farm_window(cv, 4, 9, 12, 13, flowerbox=True)
    _paint_farm_window(cv, 48, 9, 12, 13, flowerbox=True)
    cv.rect(20, 8, 43, 27, cv.c("white", 6))
    for y in range(9, 28):
        for x in range(22, 42):
            if x in (31, 32):
                cv.set(x, y, cv.c("wood", 1))
            elif 11 <= y <= 16 and x not in (22, 30, 33, 41):
                cv.set(x, y, cv.c("orange", 5 if (x + y) % 2 == 0 else 4))
            else:
                cv.set(x, y, cv.c("aka", 4 if x < 32 else 3))
    _paint_river_cobble_plinth(cv, 0, 20, 26, 31, seed=271)
    _paint_river_cobble_plinth(cv, 43, 63, 26, 31, seed=277)
    cv.rect(21, 28, 42, 29, cv.c("cha", 6))
    cv.hline(21, 42, 30, cv.c("stone", 1))
    cv.hline(21, 42, 31, cv.c("ink", 1))
    cv.save(parts_dir, "fm_portal_cider_inn_4w")

    # 51-53: Vet & Herb Clinic Dovecote Pavilion Tower (`3x3` `pavilion_34` + `3x2` base) & Clinic Portal (`4x2`)
    cv = reg("fm_vet_dovecote_top_3w", "tower_top", 3, 3, projection="pavilion_34", minSideEavePx=10)
    cv.vline(23, 0, 3, cv.c("steel", 5))
    cv.hline(22, 25, 1, cv.c("yellow", 5))
    for y in range(4, 27):
        inset = max(0, (11 - y) * 2) if y < 11 else 0
        xl, xr = 2 + inset, 45 - inset
        for x in range(xl, xr + 1):
            if y <= 6:
                col = cv.c("white", 6 if x < 24 else 4)
            elif y >= 25:
                col = cv.c("white", 6 if y == 25 else 4)
            elif x in (xl, xl + 1):
                col = cv.c("midori", 6)
            elif x in (xr - 1, xr):
                col = cv.c("midori", 2)
            else:
                col = _sage_shingle_px(cv, x, y, tone=(1 if x < 15 else (-1 if x > 32 else 0)), seed=281)
            cv.set(x, y, col)
    # Cream timber dovecote & herb-drying lantern shaft (`x=7..40`, `w_shaft=34`, `44 - 34 = 10px >= 8px`!)
    for y in range(27, 48):
        for x in range(7, 41):
            if x in (7, 8):
                cv.set(x, y, cv.c("cha", 6))
            elif x in (39, 40):
                cv.set(x, y, cv.c("cha", 4))
            else:
                cv.set(x, y, _cream_clapboard_px(cv, x, y, seed=283))
    for ax0 in (13, 27):
        cv.rect(ax0, 32, ax0 + 7, 41, cv.c("wood", 2))
        cv.rect(ax0 + 1, 34, ax0 + 6, 39, cv.c("foliage", 5))  # hanging herb bundles
    cv.save(parts_dir, "fm_vet_dovecote_top_3w")

    cv = reg("fm_vet_tower_base_3w", "tower_base", 3, 2, grounded=True)
    for y in range(0, 26):
        for x in range(7, 41):
            if x in (7, 8):
                cv.set(x, y, cv.c("cha", 6))
            elif x in (39, 40):
                cv.set(x, y, cv.c("cha", 4))
            else:
                cv.set(x, y, _cream_clapboard_px(cv, x, y, seed=293))
    _paint_farm_window(cv, 18, 6, 12, 12, flowerbox=True)
    _paint_river_cobble_plinth(cv, 5, 42, 26, 31, seed=307)
    cv.save(parts_dir, "fm_vet_tower_base_3w")

    cv = reg("fm_portal_vet_clinic_4w", "portal", 4, 2, grounded=True)
    _paint_village_shopfront_4w(
        cv, stripe_a=("foliage", 5), stripe_b=("white", 6), door_ramp="cha",
        plaque_ramp="white", plaque_accent="foliage", display_kind="vet", seed=311,
    )
    cv.save(parts_dir, "fm_portal_vet_clinic_4w")

    return defs


def build_farm_kit_spec(parts: list[dict[str, Any]]) -> dict[str, Any]:
    compounds: list[dict[str, Any]] = [
        # 1. Red Gambrel Barn & Cylindrical Grain Silo (`asymmetric_tower_l`, L 13x10)
        {
            "id": "fm-bgen-gambrel-barn-silo",
            "name": "붉은 갬브럴 대외양간·원통 곡물 사일로",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 3, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "붉은 외양간", "en": "RED BARN", "ja": "赤の大納屋", "zh": "红谷仓"},
            "description": "붉은 2단 갬브럴 삼나무 지붕과 건초 다락 도르래 박공, 우측 전진 배치된 3/4 원통형 함석·석조 곡물 사일로가 결합된 대목장 외양간.",
            "tags": ["farm", "barn", "silo", "gambrel", "pastoral"],
            "passableCells": [[0, 9], [1, 9], [2, 9], [3, 9], [4, 9], [5, 9], [6, 9], [7, 9], [8, 9]],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "fm_wall_barn_l", "mids": ["fm_wall_barn_mB", "fm_wall_barn_mA"], "right": "fm_wall_barn_mB"},
                {"macro": "wall_span", "x": 0, "y": 6, "w": 10, "left": "fm_wall_barn_l", "mids": ["fm_wall_barn_mA", "fm_wall_barn_mB"], "right": "fm_wall_barn_mA"},
                {"macro": "band_span", "x": 0, "y": 8, "w": 10, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "fm_gable_valley_4w", "slope": "fm_gable_slope_4w", "slopeRows": 1, "front": "fm_gable_hayloft_4w"},
                {"part": "fm_portal_barn_4w", "x": 2, "y": 6},
                {"part": "fm_silo_stone_base", "x": 9, "y": 5},
                {"part": "fm_silo_stone_base", "x": 9, "y": 7},
                {"part": "fm_silo_dome_top", "x": 9, "y": 1},
            ],
        },
        # 2. Homestead Veranda Manor (`canopy_annex`, L 12x9)
        {
            "id": "fm-bgen-homestead-veranda-manor",
            "name": "목장주 통나무 베란다 본채",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "목장 본채", "en": "HOMESTEAD", "ja": "牧場母屋", "zh": "牧场本馆"},
            "description": "통나무 안장맞춤 본채 앞에 깊은 애쉬오크 데크 베란다와 끊김 없는 통기둥, 오버바이트 나무 계단, 벽돌 굴뚝을 갖춘 목장주 저택.",
            "tags": ["farm", "homestead", "veranda", "lodge", "porch"],
            "passableCells": [[0, 8], [1, 8], [6, 8], [7, 8]],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"part": "fm_wall_log_post", "x": 0, "y": 4},
                {"part": "fm_wall_log_mA", "x": 1, "y": 4},
                {"part": "fm_portal_ranch_4w", "x": 2, "y": 4},
                {"part": "fm_wall_log_mA", "x": 6, "y": 4},
                {"part": "fm_wall_log_post", "x": 7, "y": 4},
                {
                    "macro": "porch_span",
                    "x": 0, "y": 6, "w": 8,
                    "left": "fm_porch_deck_m",
                    "mids": ["fm_porch_deck_m"],
                    "right": "fm_porch_deck_m",
                    "stairPart": "fm_porch_stair_4w", "stairDx": 2, "stairDy": 1,
                },
                # Symmetric 0, 2, 5, 7 full-height columns landing directly on deck bullnose (`gy=111 -> 112`)!
                {"part": "fm_porch_col", "x": 0, "y": 4},
                {"part": "fm_porch_col", "x": 2, "y": 4},
                {"part": "fm_porch_col", "x": 5, "y": 4},
                {"part": "fm_porch_col", "x": 7, "y": 4},
                # Forward-projecting right log annex wing (`x=8..11, y=1..8`) — cobble plinth ONLY at ground y=8!
                {"part": "fm_wall_log_post", "x": 8, "y": 5},
                {"part": "fm_wall_log_mA", "x": 9, "y": 5},
                {"part": "fm_wall_log_mA", "x": 10, "y": 5},
                {"part": "fm_wall_log_post", "x": 11, "y": 5},
                {"part": "fm_wall_log_post", "x": 8, "y": 6},
                {"part": "fm_wall_log_mA", "x": 9, "y": 6},
                {"part": "fm_wall_log_mA", "x": 10, "y": 6},
                {"part": "fm_wall_log_post", "x": 11, "y": 6},
                {"macro": "band_span", "x": 8, "y": 8, "w": 4, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"macro": "gable_wing", "x": 8, "y": 1, "valley": "fm_gable_valley_4w", "slope": "fm_gable_slope_4w", "slopeRows": 1, "front": "fm_gable_hayloft_4w"},
            ],
        },
        # 3. Royal Glass Conservatory Cloister (`cloister_quad`, L 12x10)
        {
            "id": "fm-bgen-glass-conservatory-cloister",
            "name": "왕립 유리 화훼 대온실 중정원",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "labels": {"ko": "유리 대온실", "en": "CONSERVATORY", "ja": "大温室", "zh": "玻璃温室"},
            "description": "백색 연철 골조와 하늘빛 유리 지붕이 ㅁ자로 사방을 감싸고 중앙 야외 화훼 정원을 품은 왕립 식물 대온실.",
            "tags": ["farm", "conservatory", "greenhouse", "cloister", "garden"],
            "passableCells": [
                [4, 4], [5, 4], [6, 4], [7, 4],
                [4, 5], [5, 5], [6, 5], [7, 5],
            ],
            "stamps": [
                {"macro": "ridge_span", "x": 2, "y": 0, "w": 8, "left": "fm_glass_roof_l", "mids": ["fm_glass_roof_m"], "right": "fm_glass_roof_r"},
                {"part": "fm_cloister_glass_bay", "x": 4, "y": 2},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 4, "left": "fm_glass_roof_l", "mids": [], "right": "fm_glass_roof_r"},
                {"part": "fm_cloister_glass_bay", "x": 0, "y": 3},
                {"part": "fm_cloister_glass_bay", "x": 0, "y": 5},
                {"macro": "ridge_span", "x": 8, "y": 1, "w": 4, "left": "fm_glass_roof_l", "mids": [], "right": "fm_glass_roof_r"},
                {"part": "fm_cloister_glass_bay", "x": 8, "y": 3},
                {"part": "fm_cloister_glass_bay", "x": 8, "y": 5},
                {"macro": "ridge_span", "x": 0, "y": 6, "w": 12, "left": "fm_glass_roof_l", "mids": ["fm_glass_roof_m"], "right": "fm_glass_roof_r"},
                {"part": "fm_cloister_glass_bay", "x": 0, "y": 8},
                {"part": "fm_cloister_glass_bay", "x": 4, "y": 8},
                {"part": "fm_cloister_glass_bay", "x": 8, "y": 8},
            ],
        },
        # 4. Harvest Farmers' Market Arcade (`arcade_hall`, L 12x9)
        {
            "id": "fm-bgen-harvest-market-arcade",
            "name": "추수 직거래 파머스 마켓 회랑",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "추수 직거래장", "en": "FARM MARKET", "ja": "収穫市場", "zh": "丰收市集"},
            "description": "1층 개방형 차양 아케이드 아래 사과·호박·꿀 농산물 진열대가 늘어서고 2층에 곡물 조합 회당이 자리한 추수 장터 회랑.",
            "tags": ["farm", "market", "arcade", "harvest", "shop"],
            "passableCells": [[0, 8], [1, 8], [2, 8], [3, 8], [8, 8], [9, 8], [10, 8], [11, 8]],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 2, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 12, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 12, "left": "fm_wall_log_post", "mids": ["fm_wall_log_mA", "fm_wall_barn_mA"], "right": "fm_wall_log_post"},
                {"macro": "gable_wing", "x": 4, "y": 1, "valley": "fm_gable_valley_4w", "slope": "fm_gable_slope_4w", "slopeRows": 0, "front": "fm_gable_hayloft_4w"},
                {"part": "fm_arcade_market_4w", "x": 0, "y": 6},
                {"part": "fm_arcade_market_4w", "x": 8, "y": 6},
                {"part": "fm_portal_barn_4w", "x": 4, "y": 6},
            ],
        },
        # 5. Windmill Winery Terrace (`terrace_acropolis`, L 13x10)
        {
            "id": "fm-bgen-windmill-winery-terrace",
            "name": "언덕 풍차 와이너리 양조장",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 4, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "labels": {"ko": "풍차 양조장", "en": "WINERY MILL", "ja": "風車醸造所", "zh": "风车酒庄"},
            "description": "포도덩굴과 오크통이 놓인 돌담 옹벽 축대 위에 자리 잡은 발효 본관과 4익 목제 날개 풍차 탑동 복합 양조장.",
            "tags": ["farm", "windmill", "winery", "terrace", "vineyard"],
            "passableCells": [[0, 8], [0, 9], [4, 8], [5, 8], [4, 9], [5, 9], [12, 8], [12, 9]],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 2, "y": 1},
                {"macro": "ridge_span", "x": 1, "y": 2, "w": 8, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"macro": "wall_span", "x": 1, "y": 5, "w": 8, "left": "fm_wall_log_post", "mids": ["fm_wall_log_mA", "fm_wall_barn_mA"], "right": "fm_wall_log_mA"},
                {"macro": "band_span", "x": 1, "y": 7, "w": 8, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"part": "fm_portal_ranch_4w", "x": 3, "y": 6},
                # Windmill tower wing (`x=9..12, y=0..7`) — seamless shaft diameter!
                {"part": "fm_silo_stone_base", "x": 9, "y": 3},
                {"part": "fm_silo_stone_base", "x": 9, "y": 5},
                {"part": "fm_windmill_sails_top", "x": 9, "y": 0},
                # Dry-stone vineyard retaining terrace + central C6 Overbite stair (`y=8..9`)
                {"part": "fm_terrace_winery_2w", "x": 1, "y": 8},
                {"part": "fm_terrace_winery_2w", "x": 7, "y": 8},
                {"part": "fm_terrace_winery_2w", "x": 9, "y": 8},
                {"part": "fm_porch_stair_4w", "x": 3, "y": 8},
            ],
        },
        # 6. Equestrian Stable Courtyard (`courtyard_u`, L 13x9)
        {
            "id": "fm-bgen-equestrian-stable-courtyard",
            "name": "승마 목장 마구간 중정",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 7, "w": 2, "h": 1},
            "labels": {"ko": "승마 마구간", "en": "STABLES", "ja": "乗馬厩舎", "zh": "骑术马厩"},
            "description": "좌우로 돌출된 ㄷ자 붉은 마방 익랑이 모래 패독 중정을 감싸고 정면에 통나무 지붕 아치 대문을 세운 승마 목장 마구간.",
            "tags": ["farm", "stable", "horse", "courtyard", "ranch"],
            "passableCells": [
                [4, 5], [5, 5], [6, 5], [7, 5], [8, 5],
                [4, 6], [5, 6], [6, 6], [7, 6], [8, 6],
                [4, 7], [4, 8],
            ],
            "stamps": [
                # Rear Equestrian Tack & Stall Hall (`x=3..9, y=0..4`) — full 7w width covered!
                {"macro": "ridge_span", "x": 3, "y": 0, "w": 7, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"part": "fm_wall_barn_l", "x": 3, "y": 3},
                {"part": "fm_arcade_stable_4w", "x": 4, "y": 3},
                {"part": "fm_wall_barn_r", "x": 8, "y": 3},
                # Left Forward Stable Wing (`x=0..3, y=1..8`)
                {"macro": "gable_wing", "x": 0, "y": 1, "valley": "fm_gable_valley_4w", "slope": "fm_gable_slope_4w", "slopeRows": 1, "front": "fm_gable_hayloft_4w"},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 4, "left": "fm_wall_barn_l", "mids": ["fm_wall_barn_mA", "fm_wall_barn_mB"], "right": "fm_wall_barn_r"},
                {"part": "fm_arcade_stable_4w", "x": 0, "y": 7},
                # Right Forward Stable Wing (`x=9..12, y=1..8`)
                {"macro": "gable_wing", "x": 9, "y": 1, "valley": "fm_gable_valley_4w", "slope": "fm_gable_slope_4w", "slopeRows": 1, "front": "fm_gable_hayloft_4w"},
                {"macro": "wall_span", "x": 9, "y": 5, "w": 4, "left": "fm_wall_barn_l", "mids": ["fm_wall_barn_mB", "fm_wall_barn_mA"], "right": "fm_wall_barn_r"},
                {"part": "fm_arcade_stable_4w", "x": 9, "y": 7},
                # Central Paddock Arch Entrance Gate (`x=5..8, y=7..8`)
                {"part": "fm_portal_ranch_4w", "x": 5, "y": 7},
            ],
        },
        # 7. Seed & Farm General Store (`canopy_annex`, M 8x7 = 56 cells)
        {
            "id": "fm-bgen-seed-general-store",
            "name": "종자·농기구 잡화점",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "종자 잡화점", "en": "SEED STORE", "ja": "種苗雑貨店", "zh": "种子杂货店"},
            "description": "세이지그린 기와 크림 하견판 본채 옆으로 씨앗 포대·물뿌리개·농기구 진열 캐노피 별채가 이어진 전원 마을 잡화점.",
            "tags": ["farm", "seed", "general-store", "shop", "village"],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 5, "left": "fm_roof_sage_l", "mids": ["fm_roof_sage_mB"], "right": "fm_roof_sage_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 5, "left": "fm_wall_cream_l", "mids": ["fm_wall_cream_mA", "fm_wall_cream_mB"], "right": "fm_wall_cream_r"},
                {"part": "fm_wall_cream_r", "x": 4, "y": 4},
                {"part": "fm_plinth_cobble_m", "x": 4, "y": 6},
                {"part": "fm_portal_seed_store_4w", "x": 0, "y": 5},
                {"part": "fm_canopy_seed_annex_3w", "x": 5, "y": 4},
            ],
        },
        # 8. Wood-Fired Country Bakery & Cafe (`cruciform_portico`, M 8x7 = 56 cells)
        {
            "id": "fm-bgen-country-bakery-cafe",
            "name": "화덕 시골 빵집·카페",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "화덕 시골빵집", "en": "BAKERY CAFE", "ja": "石窯パンカフェ", "zh": "柴窑乡村面包房"},
            "description": "쌍둥이 벽돌 화덕 굴뚝과 황금 밀이삭 문장 중앙 돌출 박공 포티코, 테라코타 줄무늬 차양 쇼윈도를 갖춘 시골 베이커리 카페.",
            "tags": ["farm", "bakery", "cafe", "bread", "village"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 1, "y": 0},
                {"part": "fm_chimney_brick", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 8, "left": "fm_roof_sage_l", "mids": ["fm_roof_sage_mA", "fm_roof_sage_mB"], "right": "fm_roof_sage_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 8, "left": "fm_wall_cream_l", "mids": ["fm_wall_cream_mA", "fm_wall_cream_mB"], "right": "fm_wall_cream_r"},
                {"macro": "band_span", "x": 0, "y": 5, "w": 8, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"macro": "gable_wing", "x": 2, "y": 1, "valley": "fm_gable_valley_4w", "slopeRows": 0, "front": "fm_gable_bakery_4w"},
                {"part": "fm_portal_bakery_cafe_4w", "x": 2, "y": 5},
            ],
        },
        # 9. Village Blacksmith & Farrier Shop (`arcade_hall`, M 9x7 = 63 cells)
        {
            "id": "fm-bgen-blacksmith-farrier-shop",
            "name": "편자·농기구 대장간",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "편자 대장간", "en": "FARRIER FORGE", "ja": "蹄鉄鍛冶屋", "zh": "蹄铁铁匠铺"},
            "description": "강돌 대형 화로 굴뚝과 통나무 공방 옆으로 붉게 달궈진 석탄 화덕과 강철 모루가 보이는 개방형 단조 아케이드가 열린 시골 대장간.",
            "tags": ["farm", "blacksmith", "farrier", "forge", "arcade"],
            "stamps": [
                {"part": "fm_chimney_forge_2w", "x": 6, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"macro": "ridge_span", "x": 5, "y": 2, "w": 4, "left": "fm_roof_sage_l", "mids": [], "right": "fm_roof_sage_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 9, "left": "fm_wall_log_post", "mids": ["fm_wall_log_mA", "fm_wall_barn_mB"], "right": "fm_wall_log_post"},
                {"part": "fm_plinth_cobble_m", "x": 0, "y": 6},
                {"part": "fm_plinth_cobble_m", "x": 4, "y": 6},
                {"part": "fm_portal_farrier_4w", "x": 0, "y": 5},
                {"part": "fm_arcade_forge_4w", "x": 5, "y": 5},
            ],
        },
        # 10. Dairy & Cheese Creamery (`canopy_annex`, M 9x7 = 63 cells)
        {
            "id": "fm-bgen-dairy-cheese-creamery",
            "name": "목장 우유·치즈 유가공방",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "치즈 유가공방", "en": "CREAMERY", "ja": "チーズ乳業房", "zh": "牧场乳酪坊"},
            "description": "청백 체크 차양과 숙성 치즈휠 쇼윈도를 갖춘 유가공 본관 우측에 스테인리스 우유통 적재 캐노피가 달린 목장 유가공방.",
            "tags": ["farm", "dairy", "cheese", "creamery", "shop"],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 1, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 6, "left": "fm_roof_sage_l", "mids": ["fm_roof_sage_mA", "fm_roof_sage_mB"], "right": "fm_roof_sage_r"},
                {"macro": "wall_span", "x": 0, "y": 3, "w": 6, "left": "fm_wall_cream_l", "mids": ["fm_wall_cream_mA", "fm_wall_cream_mB"], "right": "fm_wall_cream_r"},
                {"part": "fm_wall_cream_l", "x": 0, "y": 4},
                {"part": "fm_wall_cream_r", "x": 5, "y": 4},
                {"part": "fm_plinth_cobble_m", "x": 0, "y": 6},
                {"part": "fm_plinth_cobble_m", "x": 5, "y": 6},
                {"part": "fm_portal_creamery_4w", "x": 1, "y": 5},
                {"part": "fm_canopy_dairy_3w", "x": 6, "y": 4},
            ],
        },
        # 11. Apple Cider Country Tavern & Inn (`courtyard_u`, L 10x8 = 80 cells)
        {
            "id": "fm-bgen-cider-tavern-inn",
            "name": "사과주 시골 여관 주점",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "사과주 여관", "en": "CIDER TAVERN", "ja": "林檎酒の宿屋", "zh": "苹果酒乡村旅馆"},
            "description": "참나무 사과주 오크통 현판이 걸린 통나무 본관과 좌우 ㄷ자 객실 박공 익랑이 아늑한 앞마당 중정을 감싸는 시골 여관 주점.",
            "tags": ["farm", "tavern", "inn", "cider", "courtyard"],
            "passableCells": [[3, 7], [4, 7], [5, 7], [6, 7]],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 2, "y": 0},
                {"part": "fm_chimney_brick", "x": 7, "y": 0},
                {"macro": "ridge_span", "x": 0, "y": 1, "w": 10, "left": "fm_roof_gambrel_l", "mids": ["fm_roof_gambrel_mA", "fm_roof_gambrel_mB"], "right": "fm_roof_gambrel_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 10, "left": "fm_wall_log_post", "mids": ["fm_wall_log_mA", "fm_wall_barn_mA"], "right": "fm_wall_log_post"},
                {"macro": "band_span", "x": 0, "y": 6, "w": 10, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"part": "fm_portal_cider_inn_4w", "x": 3, "y": 5},
                # Left & Right Forward U-Courtyard Guest Wings (`x=0..2` & `x=7..9, y=2..7`)
                {"part": "fm_gable_cottage_3w_val", "x": 0, "y": 2},
                {"part": "fm_gable_cottage_3w_front", "x": 0, "y": 4},
                {"macro": "wall_span", "x": 0, "y": 5, "w": 3, "left": "fm_wall_log_post", "mids": ["fm_wall_log_mA"], "right": "fm_wall_log_post"},
                {"macro": "band_span", "x": 0, "y": 7, "w": 3, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"part": "fm_gable_cottage_3w_val", "x": 7, "y": 2},
                {"part": "fm_gable_cottage_3w_front", "x": 7, "y": 4},
                {"macro": "wall_span", "x": 7, "y": 5, "w": 3, "left": "fm_wall_log_post", "mids": ["fm_wall_log_mA"], "right": "fm_wall_log_post"},
                {"macro": "band_span", "x": 7, "y": 7, "w": 3, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
            ],
        },
        # 12. Country Vet & Herbal Clinic (`asymmetric_tower_l`, M 9x7 = 63 cells)
        {
            "id": "fm-bgen-vet-herb-clinic",
            "name": "시골 가축·약초 진료소",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "labels": {"ko": "가축·약초진료소", "en": "VET CLINIC", "ja": "家畜薬草診療所", "zh": "乡村兽医药草诊所"},
            "description": "약초 건조 다락과 비둘기장이 결합된 3층 팔각 정자탑이 우측에 솟고 초록 약초 십자 현판 진료 본채가 이어진 시골 가축·약초 진료소.",
            "tags": ["farm", "clinic", "vet", "herbal", "village"],
            "stamps": [
                {"part": "fm_chimney_brick", "x": 1, "y": 1},
                {"macro": "ridge_span", "x": 0, "y": 2, "w": 7, "left": "fm_roof_sage_l", "mids": ["fm_roof_sage_mA", "fm_roof_sage_mB"], "right": "fm_roof_sage_r"},
                {"macro": "wall_span", "x": 0, "y": 4, "w": 7, "left": "fm_wall_cream_l", "mids": ["fm_wall_cream_mA", "fm_wall_cream_mB"], "right": "fm_wall_cream_mA"},
                {"macro": "band_span", "x": 0, "y": 6, "w": 7, "left": "fm_plinth_cobble_m", "mids": ["fm_plinth_cobble_m"], "right": "fm_plinth_cobble_m"},
                {"part": "fm_portal_vet_clinic_4w", "x": 1, "y": 5},
                {"part": "fm_vet_tower_base_3w", "x": 6, "y": 3},
                {"part": "fm_vet_tower_base_3w", "x": 6, "y": 5},
                {"part": "fm_vet_dovecote_top_3w", "x": 6, "y": 0},
            ],
        },
    ]

    return {
        "kitId": "farm-valley-bgen-v1",
        "title": "목장·농장(farm-valley) 조립형 중·대형(M·L) 12종 건축 키트 v1",
        "summary": "갬브럴 외양간·통나무 베란다·유리온실·추수 장터·풍차 양조장·승마 마구간 + 전원 마을 상점·빵집·대장간·유가공방·사과주 여관·진료소 12종",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/farm-valley.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["farm-valley", "pastoral", "barn", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }


def main() -> None:
    if PARTS_DIR.exists():
        shutil.rmtree(PARTS_DIR)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_farm_parts(PARTS_DIR)
    spec = build_farm_kit_spec(parts)
    kit_path = OUT_DIR / "kit.json"
    kit_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w3_farm_bgen] generated {len(parts)} parts & {len(spec['compounds'])} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
