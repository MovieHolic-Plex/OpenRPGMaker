#!/usr/bin/env python3
"""Wave-2 Building-Gen Generator — Kit 1: `occult-zombie-bgen-v1` (K-Occult & Quarantine Korea).

Authors 32 crisp 16px-grid modular architectural parts locked 100% to
`harness/building-gen/palettes/occult-zombie.json` (`pv=0, av=0, pb=0`) and assembles
6 multi-topology L/XL Korean quarantine & urban landmarks in `tiledata/occult-zombie/bgen-v1/`:
  1. `oz-bgen-quarantine-trauma-hospital` (`canopy_annex`, XL 16x12)
  2. `oz-bgen-barricaded-high-school`     (`cruciform_portico`, XL 15x11)
  3. `oz-bgen-civil-defense-bunker`       (`terrace_acropolis`, L 13x10)
  4. `oz-bgen-skybridge-apartments`       (`skybridge_twin`, L 14x10)
  5. `oz-bgen-sealed-police-precinct`     (`courtyard_u`, L 13x9)
  6. `oz-bgen-virology-clock-institute`   (`asymmetric_tower_l`, L 12x10)
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "building-gen" / "palettes" / "occult-zombie.json"
KIT_DIR = ROOT / "tiledata" / "occult-zombie" / "bgen-v1"
PARTS_DIR = KIT_DIR / "parts"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path = PAL_PATH) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def hnoise(x: int, y: int, seed: int = 17) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class PartCanvas:
    def __init__(self, tw: int, th: int, ramps: dict[str, list[RGBA]]) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * 16
        self.h = th * 16
        self.ramps = ramps
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = TRANSPARENT if col is None else col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def save(self, out_dir: Path, pid: str) -> None:
        self.img.save(out_dir / f"{pid}.png", format="PNG")


# Irregular Korean red-brick courses summing to 16px per tile (zero sliced bricks at seams!)
_BRICK_COURSES: tuple[tuple[tuple[int, int, str], ...], ...] = (
    ((0, 6, "S"), (6, 3, "H"), (9, 7, "S")),
    ((0, 3, "H"), (3, 7, "S"), (10, 6, "S")),
    ((0, 7, "S"), (7, 3, "H"), (10, 6, "S")),
    ((0, 4, "H"), (4, 6, "S"), (10, 3, "H"), (13, 3, "S")),
)


def korean_brick_px(cv: PartCanvas, x: int, y: int, seed: int = 31) -> RGBA:
    """Cohesive overcast Korean school/institute red brick without black ink grid lines."""
    course = y // 4
    ry = y % 4
    layout = _BRICK_COURSES[(course + seed) % len(_BRICK_COURSES)]
    xm = x % 16
    bx0, bw, kind = 0, 6, "S"
    b_idx = 0
    for idx, (sx, sw, k) in enumerate(layout):
        if sx <= xm < sx + sw:
            bx0, bw, kind = sx, sw, k
            b_idx = idx
            break
    lx = xm - bx0
    bh = hnoise((x // 16) * 8 + b_idx, course, seed)
    if lx == 0 and bh % 3 == 0:
        return cv.c("brick", 2)
    if ry == 3 and lx > 0 and bh % 4 == 0:
        return cv.c("brick", 2)
    if kind == "H":
        return cv.c("cha", 3) if bh % 4 == 0 else cv.c("brick", 3 if bh % 3 != 0 else 2)
    if ry == 0 and 1 <= lx <= min(3, bw - 2) and bh % 7 == 0:
        return cv.c("brick", 5)
    return cv.c("brick", 4 if bh % 5 in (0, 2) else 3)


def urethane_slab_px(cv: PartCanvas, x: int, y: int, shadow_n: bool = False, shadow_w: bool = False) -> RGBA:
    """Korean waterproof emerald-urethane flat roof slab with expansion joints & drain sheen."""
    if shadow_n and y <= 4:
        return cv.c("midori", 2 if y <= 3 else 3)
    if shadow_w and x <= 3:
        return cv.c("midori", 2 if x == 3 else 3)
    n = hnoise(x, y, 29)
    jx = (x == 8)
    jy = (y == 8)
    if jx and jy:
        return cv.c("midori", 5)
    if jx or jy:
        return cv.c("midori", 3)
    if x == 9 and y == 9:
        return cv.c("midori", 5)
    if n % 19 == 0:
        return cv.c("moss", 3)
    if n % 9 == 0:
        return cv.c("green", 2)
    return cv.c("midori", 4 if (x + y) % 5 != 0 else 3)


def east_concrete_return_px(cv: PartCanvas, x: int, y: int) -> RGBA:
    """Shaded 3/4 receding East concrete facade return (`x=13..15`)."""
    if x == 15:
        return cv.c("pavement", 1)
    if y % 8 == 0:
        return cv.c("concrete", 1)
    return cv.c("concrete", 2 if x == 13 else 1)


def slate_front_px(cv: PartCanvas, x: int, y: int, seed: int = 43) -> RGBA:
    """Overlapping dark blue-slate roof courses (`4px` course height, zero black grid)."""
    if y == 0:
        return cv.c("rooftile", 1)
    if y == 1:
        return cv.c("rooftile", 5 if x % 4 != 0 else 3)
    if y == 2:
        return cv.c("rooftile", 4 if x % 2 == 0 else 3)
    if y >= 44:
        # Moulded precast concrete eave cornice
        if y == 44:
            return cv.c("concrete", 5 if x % 8 != 0 else 4)
        if y == 45:
            return cv.c("concrete", 4)
        if y == 46:
            return cv.c("concrete", 3 if x % 4 in (1, 2) else 2)
        return cv.c("concrete", 2)
    course = (y - 3) // 4
    ry = (y - 3) % 4
    sx = (x + (course % 2) * 2) % 4
    hh = hnoise((x + (course % 2) * 2) // 4, course, seed)
    if ry == 0:
        return cv.c("kawara", 1 if sx == 0 else 2)
    if ry == 1:
        return cv.c("kawara", 2 if sx == 0 else (4 if hh % 6 == 0 else 3))
    if ry == 2:
        return cv.c("kawara", 2 if sx == 0 else (4 if sx in (1, 2) else 3))
    return cv.c("kawara", 3 if (sx in (1, 2) and hh % 3 != 0) else 2)


def paint_plinth_base(cv: PartCanvas, x0: int, x1: int, y_top: int = 25, east_return: bool = False) -> None:
    """Grounded dark granite ashlar plinth (`y=25..31`, `botLum ~ 46 <= 95` and `> 24` for C6!)."""
    for x in range(x0, x1 + 1):
        sh = east_return and x >= 13
        j = (x % 8 == 5)
        cv.set(x, y_top, cv.c("concrete", 3 if sh else 5))
        cv.set(x, y_top + 1, cv.c("stone", 2 if sh else (2 if j else 3)))
        cv.set(x, y_top + 2, cv.c("stone", 1 if sh else (1 if j else 2)))
        cv.set(x, y_top + 3, cv.c("pavement", 1 if sh else 2))
        cv.set(x, y_top + 4, cv.c("pavement", 1 if (sh or x % 6 == 2) else 2))
        # Bottom 2px (`y=30..31`): dark dressed granite (`pavement[1]`/`stone[1]`, L ~ 44..52)
        cv.set(x, y_top + 5, cv.c("stone", 1) if not sh else cv.c("pavement", 1))
        cv.set(x, y_top + 6, cv.c("pavement", 1))


def paint_cyan_window(cv: PartCanvas, x0: int, y0: int, x1: int, y1: int, quarantine_lit: bool = False) -> None:
    """Cool cyan hospital/office mullion glazing with blind slats or amber bio-monitor glow."""
    w = x1 - x0 + 1
    mid_x = x0 + w // 2
    mid_y = y0 + (y1 - y0) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.set(x, y, cv.c("steel", 4 if (x == x0 or y == y0) else 2))
            elif x == mid_x or y == mid_y:
                cv.set(x, y, cv.c("concrete", 4 if x == mid_x else 3))
            elif y == y0 + 1:
                cv.set(x, y, cv.c("glass", 1))
            elif quarantine_lit and y > mid_y and x < mid_x:
                # Subtle amber emergency bio-ward glow behind glass
                cv.set(x, y, cv.c("yellow", 4 if (x + y) % 3 == 0 else 3))
            else:
                diag = (x - x0) + (y - y0)
                if diag in (3, 4):
                    cv.set(x, y, cv.c("glass", 5))
                elif diag == 5 or (not quarantine_lit and y < mid_y and y % 2 == 0):
                    cv.set(x, y, cv.c("glass", 4 if y < mid_y else 3))
                else:
                    cv.set(x, y, cv.c("glass", 2 if x < mid_x else 1))


def generate_parts(parts_dir: Path) -> list[dict[str, Any]]:
    R = load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, name: str, role: str, tw: int, th: int, **extra: Any) -> PartCanvas:
        d: dict[str, Any] = {"id": pid, "name": name, "file": f"{pid}.png", "role": role, "w": tw, "h": th}
        d.update(extra)
        defs.append(d)
        return PartCanvas(tw, th, R)

    # ==========================================================================
    # 1..9. KOREAN GREEN URETHANE FLAT ROOF `deck_9slice` (9 parts, 1x1)
    # ==========================================================================
    def n_coping(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 4)
            cv.set(x, 0, cv.c("pavement", 1))
            cv.set(x, 1, cv.c("concrete", 5 if j else 6))
            cv.set(x, 2, cv.c("concrete", 3 if j else 4))

    def w_coping(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(0, y, cv.c("pavement", 1))
            cv.set(1, y, cv.c("concrete", 5 if j else 6))
            cv.set(2, y, cv.c("concrete", 3 if j else 4))

    def e_coping(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(10, y, cv.c("concrete", 2))
            cv.set(11, y, cv.c("concrete", 4 if j else 5))
            cv.set(12, y, cv.c("concrete", 3))
            for rx in range(13, 16):
                cv.set(rx, y, east_concrete_return_px(cv, rx, y))

    def s_coping(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 3)
            cv.set(x, 10, cv.c("midori", 2))
            cv.set(x, 11, cv.c("concrete", 5 if not j else 4))
            cv.set(x, 12, cv.c("concrete", 4))
            cv.set(x, 13, cv.c("concrete", 3))
            cv.set(x, 14, cv.c("concrete", 2))
            cv.set(x, 15, cv.c("pavement", 2))

    # 1. oz_deck_nw
    cv = reg("oz_deck_nw", "우레탄 평옥상 북서 모서리", "deck_corner", 1, 1)
    for y in range(3, 16):
        for x in range(3, 16):
            cv.set(x, y, urethane_slab_px(cv, x, y, shadow_n=True, shadow_w=True))
    n_coping(cv, 0, 15)
    w_coping(cv, 0, 15)
    cv.set(0, 0, cv.c("pavement", 1))
    cv.set(1, 1, cv.c("concrete", 6))
    cv.set(2, 2, cv.c("concrete", 5))
    cv.save(parts_dir, "oz_deck_nw")

    # 2. oz_deck_n
    cv = reg("oz_deck_n", "우레탄 평옥상 북측 파라펫", "deck_edge", 1, 1)
    for y in range(3, 16):
        for x in range(16):
            cv.set(x, y, urethane_slab_px(cv, x, y, shadow_n=True))
    n_coping(cv, 0, 15)
    # Rainwater scupper drain box along inner north wall
    cv.rect(6, 3, 9, 5, cv.c("steel", 2))
    cv.hline(7, 8, 4, cv.c("steel", 1))
    cv.save(parts_dir, "oz_deck_n")

    # 3. oz_deck_ne
    cv = reg("oz_deck_ne", "우레탄 평옥상 북동 모서리", "deck_corner", 1, 1)
    for y in range(3, 16):
        for x in range(10):
            cv.set(x, y, urethane_slab_px(cv, x, y, shadow_n=True))
    n_coping(cv, 0, 12)
    e_coping(cv, 2, 15)
    for y in range(0, 3):
        for rx in range(13, 16):
            if rx - 13 <= y:
                cv.set(rx, y, east_concrete_return_px(cv, rx, y))
    cv.save(parts_dir, "oz_deck_ne")

    # 4. oz_deck_w
    cv = reg("oz_deck_w", "우레탄 평옥상 서측 파라펫", "deck_edge", 1, 1)
    for y in range(16):
        for x in range(3, 16):
            cv.set(x, y, urethane_slab_px(cv, x, y, shadow_w=True))
    w_coping(cv, 0, 15)
    cv.save(parts_dir, "oz_deck_w")

    # 5. oz_deck_c (P3 seamless calm urethane slab with subtle expansion joint!)
    cv = reg("oz_deck_c", "우레탄 평옥상 방수 상판", "deck_fill", 1, 1)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, urethane_slab_px(cv, x, y))
    cv.save(parts_dir, "oz_deck_c")

    # 6. oz_deck_e
    cv = reg("oz_deck_e", "우레탄 평옥상 동측 파라펫", "deck_edge", 1, 1)
    for y in range(16):
        for x in range(10):
            cv.set(x, y, urethane_slab_px(cv, x, y))
    e_coping(cv, 0, 15)
    cv.save(parts_dir, "oz_deck_e")

    # 7. oz_deck_sw
    cv = reg("oz_deck_sw", "우레탄 평옥상 남서 모서리", "deck_corner", 1, 1)
    for y in range(10):
        for x in range(3, 16):
            cv.set(x, y, urethane_slab_px(cv, x, y, shadow_w=True))
    w_coping(cv, 0, 15)
    s_coping(cv, 2, 15)
    cv.set(0, 15, cv.c("pavement", 2))
    cv.set(1, 11, cv.c("concrete", 6))
    cv.set(1, 12, cv.c("concrete", 5))
    cv.set(1, 13, cv.c("concrete", 4))
    cv.set(1, 14, cv.c("concrete", 3))
    cv.set(1, 15, cv.c("pavement", 2))
    cv.save(parts_dir, "oz_deck_sw")

    # 8. oz_deck_s
    cv = reg("oz_deck_s", "우레탄 평옥상 남측 파라펫", "deck_edge", 1, 1)
    for y in range(10):
        for x in range(16):
            cv.set(x, y, urethane_slab_px(cv, x, y))
    s_coping(cv, 0, 15)
    cv.save(parts_dir, "oz_deck_s")

    # 9. oz_deck_se
    cv = reg("oz_deck_se", "우레탄 평옥상 남동 모서리", "deck_corner", 1, 1)
    for y in range(10):
        for x in range(10):
            cv.set(x, y, urethane_slab_px(cv, x, y))
    s_coping(cv, 0, 12)
    e_coping(cv, 0, 15)
    cv.set(12, 13, cv.c("concrete", 4))
    cv.set(12, 14, cv.c("concrete", 3))
    cv.set(12, 15, cv.c("pavement", 2))
    cv.save(parts_dir, "oz_deck_se")

    # ==========================================================================
    # 10..15. 3/4 DARK SLATE HIP ROOF (`hip_34`) & CROSS-GABLE (6 parts)
    # ==========================================================================
    # 10. oz_roof_slate_l (2x3 = 32x48px, hip_34, minSideEavePx=24)
    cv = reg("oz_roof_slate_l", "슬레이트 우진각 지붕 좌측", "roof_left", 2, 3, projection="hip_34", minSideEavePx=24)
    for y in range(48):
        # Top-left chamfer from (x=14, y=0) down to (x=0, y=13), then vertical West side eave x=0 for y=13..47 (35px >= 24px!)
        x_start = max(0, 13 - y)
        # Diagonal hip ridge from (x=31, y=2) down to (x=0, y=44)
        hip_x = int(round(31.0 * max(0.0, (44.0 - y) / 42.0)))
        for x in range(x_start, 32):
            if y >= 44:
                cv.set(x, y, slate_front_px(cv, x, y))
            elif x == x_start:
                cv.set(x, y, cv.c("kawara", 2 if y < 14 else 1))
            elif abs(x - hip_x) <= 1 and y >= 2:
                cv.set(x, y, cv.c("rooftile", 5 if x <= hip_x else 3))
            elif x < hip_x:
                # Sunlit West side hip facet (horizontal course lines!)
                ry_w = y % 4
                cv.set(x, y, cv.c("kawara", 5 if ry_w in (1, 2) else (4 if ry_w == 3 else 3)))
            else:
                cv.set(x, y, slate_front_px(cv, x, y, seed=41))
    cv.save(parts_dir, "oz_roof_slate_l")

    # 11. oz_roof_slate_mA (1x3 = 16x48px, roof_mid)
    cv = reg("oz_roof_slate_mA", "슬레이트 우진각 지붕 중앙 A", "roof_mid", 1, 3)
    for y in range(48):
        for x in range(16):
            cv.set(x, y, slate_front_px(cv, x, y, seed=47))
    cv.save(parts_dir, "oz_roof_slate_mA")

    # 12. oz_roof_slate_mB (1x3 = 16x48px, roof_mid — rooftop galvanized ventilation dormer cowl!)
    cv = reg("oz_roof_slate_mB", "슬레이트 지붕 환기구 중앙 B", "roof_mid", 1, 3)
    for y in range(48):
        for x in range(16):
            cv.set(x, y, slate_front_px(cv, x, y, seed=61))
    # 3/4 galvanized lab/attic exhaust louver dormer at x=3..12, y=14..28
    cv.rect(3, 14, 12, 16, cv.c("steel", 5))
    cv.hline(3, 12, 14, cv.c("steel", 6))
    cv.rect(4, 17, 11, 27, cv.c("steel", 3))
    for ly in range(18, 27, 2):
        cv.hline(5, 10, ly, cv.c("steel", 1))
        cv.hline(5, 10, ly + 1, cv.c("steel", 4))
    cv.vline(12, 15, 27, cv.c("steel", 2))
    cv.hline(3, 12, 28, cv.c("kawara", 1))
    cv.save(parts_dir, "oz_roof_slate_mB")

    # 13. oz_roof_slate_r (2x3 = 32x48px, hip_34, minSideEavePx=24)
    cv = reg("oz_roof_slate_r", "슬레이트 우진각 지붕 우측", "roof_right", 2, 3, projection="hip_34", minSideEavePx=24)
    for y in range(48):
        x_end = min(31, 18 + y)  # vertical East side eave x=31 for y=13..47 (35px >= 24px!)
        hip_x = int(round(31.0 * min(1.0, max(0.0, (y - 2.0) / 42.0))))
        for x in range(0, x_end + 1):
            if y >= 44:
                cv.set(x, y, slate_front_px(cv, x, y) if x < 29 else cv.c("concrete", 2))
            elif x == x_end:
                cv.set(x, y, cv.c("rooftile", 0))
            elif abs(x - hip_x) <= 1 and y >= 2:
                cv.set(x, y, cv.c("rooftile", 4 if x < hip_x else 2))
            elif x > hip_x:
                # Shaded East side hip facet
                ry_e = y % 4
                cv.set(x, y, cv.c("kawara", 2 if ry_e in (1, 2) else 1))
            else:
                cv.set(x, y, slate_front_px(cv, x, y, seed=53))
    cv.save(parts_dir, "oz_roof_slate_r")

    # 14. oz_gable_valley_4w (4x2 = 64x32px, gable_valley — P4 '^' transparent corners & top-left light!)
    cv = reg("oz_gable_valley_4w", "슬레이트 4칸 박공 골연결", "gable_valley", 4, 2)
    cx_g = 31.5
    for x in range(2, 62):
        dx = abs(x - cx_g)
        y_val = 1 + int(round(dx * 0.65))  # 1 at apex -> 20 at eaves (top 6x6 corners 100% transparent!)
        for y in range(y_val, 32):
            if y == y_val:
                cv.set(x, y, cv.c("rooftile", 1))
            elif x in (31, 32):
                cv.set(x, y, cv.c("rooftile", 6 if x == 31 else 3))
            elif x < 31:
                # Sunlit NW left diagonal slope `╱` (bright L ~ 140!)
                d_c = (y + int(round(dx * 0.65))) % 4
                cv.set(x, y, cv.c("kawara", 6 if d_c in (1, 2) else (5 if d_c == 3 else 4)))
            else:
                # Shaded SE right diagonal slope `╲` (shaded L ~ 80!)
                d_c = (y + int(round(dx * 0.65))) % 4
                cv.set(x, y, cv.c("kawara", 3 if d_c in (1, 2) else (2 if d_c == 3 else 1)))
    cv.save(parts_dir, "oz_gable_valley_4w")

    # 15. oz_gable_front_4w (4x2 = 64x32px, gable_front — raking concrete pediment + emblem + opaque soffit beam!)
    cv = reg("oz_gable_front_4w", "적벽돌·콘크리트 4칸 박공 정면", "gable_front", 4, 2)
    for x in range(2, 62):
        dx = abs(x - cx_g)
        y_rake = 2 + int(round(dx * 0.65))  # apex y=2, eaves y=21
        for y in range(0, 32):
            if y < y_rake:
                # Upper slate roof continuation behind raking cornice
                if x in (31, 32):
                    cv.set(x, y, cv.c("rooftile", 6 if x == 31 else 3))
                elif x < 31:
                    cv.set(x, y, cv.c("kawara", 5 if (x + y) % 4 != 0 else 4))
                else:
                    cv.set(x, y, cv.c("kawara", 2 if (x + y) % 4 != 0 else 1))
            elif y <= y_rake + 3:
                # Bold raking concrete pediment cornice
                ry_r = y - y_rake
                cv.set(x, y, cv.c("concrete", 6 if (ry_r == 0 and x < 32) else (5 if ry_r <= 1 else 3)))
            elif y >= 28:
                # Continuous horizontal concrete tie-beam at y=28..31 (x=0..63 opaque on y=30..31 for C5!)
                cv.set(x, y, cv.c("concrete", 5 if y == 28 else (4 if y == 29 else 3)))
            else:
                # Korean school/institute red-brick tympanum infill
                cv.set(x, y, korean_brick_px(cv, x, y, seed=19))
    # Extend bottom tie-beam across full 0..63 width at y=28..31 so edge columns at x=0 and x=3 connect!
    for y in range(28, 32):
        cv.hline(0, 63, y, cv.c("concrete", 5 if y == 28 else (4 if y == 29 else 3)))
    # Central circular concrete emblem oculus (center 31.5, 17, radius 6) with teal Mode-1 shield star
    for y in range(11, 24):
        for x in range(25, 39):
            dist = math.hypot(x - 31.5, y - 17.0)
            if 4.6 <= dist <= 6.2:
                cv.set(x, y, cv.c("concrete", 6 if (x + y) < 48 else 4))
            elif dist < 4.6:
                if abs(x - 31.5) <= 1.0 or abs(y - 17.0) <= 1.0:
                    cv.set(x, y, cv.c("teal", 4))
                else:
                    cv.set(x, y, cv.c("glass", 2))
    cv.save(parts_dir, "oz_gable_front_4w")

    # ==========================================================================
    # 16..23. UPPER & 1F GROUNDED WALL BAYS (`1x2` = 16x32px, 8 parts)
    # ==========================================================================
    # 16. oz_wall_curtain_mA (hospital/tower cool cyan curtain-wall mullion bay A)
    cv = reg("oz_wall_curtain_mA", "오컬트 병원·타워 커튼월 외벽 A", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2:
                cv.set(x, y, cv.c("concrete", 5 if y == 0 else (4 if y == 1 else 2)))
            elif y >= 29:
                cv.set(x, y, cv.c("concrete", 5 if y == 29 else (4 if y == 30 else 3)))
            elif x in (0, 15):
                cv.set(x, y, cv.c("concrete", 4 if x == 0 else 3))
            else:
                cv.set(x, y, cv.c("concrete", 3))
    paint_cyan_window(cv, 2, 4, 13, 27, quarantine_lit=False)
    cv.save(parts_dir, "oz_wall_curtain_mA")

    # 17. oz_wall_curtain_mB (emergency bio-ward lit + louver curtain-wall bay B)
    cv = reg("oz_wall_curtain_mB", "오컬트 격리병동·루버 커튼월 외벽 B", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2:
                cv.set(x, y, cv.c("concrete", 5 if y == 0 else (4 if y == 1 else 2)))
            elif y >= 29:
                cv.set(x, y, cv.c("concrete", 5 if y == 29 else (4 if y == 30 else 3)))
            else:
                cv.set(x, y, cv.c("concrete", 4 if x == 0 else 3))
    paint_cyan_window(cv, 2, 4, 13, 21, quarantine_lit=True)
    # Galvanized negative-pressure exhaust louver under sill (y=23..27)
    cv.rect(2, 23, 13, 27, cv.c("steel", 3))
    cv.hline(3, 12, 24, cv.c("steel", 1))
    cv.hline(3, 12, 26, cv.c("steel", 1))
    cv.save(parts_dir, "oz_wall_curtain_mB")

    # 18. oz_wall_brick_mA (Korean school/institute red-brick sash window bay A)
    cv = reg("oz_wall_brick_mA", "적벽돌 교사 창문 외벽 A", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2:
                cv.set(x, y, cv.c("cream", 5 if y == 0 else (4 if y == 1 else 2)))
            elif y >= 29:
                cv.set(x, y, cv.c("cream", 5 if y == 29 else (4 if y == 30 else 3)))
            elif x == 0:
                cv.set(x, y, cv.c("cream", 4))
            else:
                cv.set(x, y, korean_brick_px(cv, x, y, seed=23))
    paint_cyan_window(cv, 3, 6, 13, 23, quarantine_lit=False)
    cv.hline(2, 14, 24, cv.c("cream", 5))
    cv.hline(2, 14, 25, cv.c("stone", 2))
    cv.save(parts_dir, "oz_wall_brick_mA")

    # 19. oz_wall_brick_mB (Korean red-brick classroom window with X plank barricade!)
    cv = reg("oz_wall_brick_mB", "적벽돌 판자봉쇄 창문 외벽 B", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2:
                cv.set(x, y, cv.c("cream", 5 if y == 0 else (4 if y == 1 else 2)))
            elif y >= 29:
                cv.set(x, y, cv.c("cream", 5 if y == 29 else (4 if y == 30 else 3)))
            elif x == 0:
                cv.set(x, y, cv.c("cream", 4))
            else:
                cv.set(x, y, korean_brick_px(cv, x, y, seed=37))
    paint_cyan_window(cv, 3, 6, 13, 23, quarantine_lit=True)
    # Nailed diagonal wooden barricade planks across the window!
    for step in range(10):
        cv.rect(3 + step, 8 + step, 4 + step, 9 + step, cv.c("cedar", 5 if step < 5 else 4))
        cv.rect(12 - step, 8 + step, 13 - step, 9 + step, cv.c("cedar", 4 if step < 5 else 3))
    cv.hline(2, 14, 15, cv.c("cedar", 5))
    cv.hline(2, 14, 16, cv.c("wood", 4))
    cv.hline(2, 14, 24, cv.c("cream", 5))
    cv.save(parts_dir, "oz_wall_brick_mB")

    # 20. oz_wall_upper_r (3/4 shaded East concrete return pilaster for upper storeys)
    cv = reg("oz_wall_upper_r", "상층 우측 3/4 콘크리트 모서리 외벽", "wall_right", 1, 2)
    for y in range(32):
        for x in range(16):
            if x >= 13:
                cv.set(x, y, east_concrete_return_px(cv, x, y))
            elif x == 12:
                cv.set(x, y, cv.c("concrete", 5 if y % 6 != 0 else 4))
            elif y <= 2 or y >= 29:
                cv.set(x, y, cv.c("concrete", 5 if y in (0, 29) else 3))
            else:
                cv.set(x, y, cv.c("concrete", 4 if x <= 1 else 3))
    paint_cyan_window(cv, 2, 5, 10, 25, quarantine_lit=False)
    cv.save(parts_dir, "oz_wall_upper_r")

    # 21. oz_wall_1f_mA (1F grounded fortified concrete & battered granite ashlar wall)
    cv = reg("oz_wall_1f_mA", "1층 화강암·방호 콘크리트 접지 외벽 A", "wall_mid", 1, 2, grounded=True)
    for y in range(25):
        course = y // 5
        ry = y % 5
        for x in range(16):
            j = ((x + (course % 2) * 4) % 8 == 0)
            if y <= 1:
                cv.set(x, y, cv.c("concrete", 5 if y == 0 else 3))
            elif ry == 4 or j:
                cv.set(x, y, cv.c("stone", 2))
            else:
                cv.set(x, y, cv.c("concrete", 4 if ry == 0 else 3))
    # Barred security window
    cv.rect(3, 6, 12, 19, cv.c("glass", 1))
    cv.hline(3, 12, 6, cv.c("steel", 4))
    cv.hline(3, 12, 19, cv.c("concrete", 5))
    for bx in (5, 7, 9, 11):
        cv.vline(bx, 7, 18, cv.c("steel", 4))
    paint_plinth_base(cv, 0, 15, y_top=25, east_return=False)
    cv.save(parts_dir, "oz_wall_1f_mA")

    # 22. oz_wall_1f_mB (1F grounded Korean red-brick & dark granite plinth wall)
    cv = reg("oz_wall_1f_mB", "1층 적벽돌·화강암 기단 외벽 B", "wall_mid", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            if y <= 1:
                cv.set(x, y, cv.c("cream", 5 if y == 0 else 3))
            elif x == 0:
                cv.set(x, y, cv.c("cream", 4))
            else:
                cv.set(x, y, korean_brick_px(cv, x, y, seed=53))
    paint_cyan_window(cv, 3, 5, 13, 20, quarantine_lit=False)
    for bx in (6, 10):
        cv.vline(bx, 6, 19, cv.c("steel", 4))
    cv.hline(2, 14, 21, cv.c("cream", 5))
    paint_plinth_base(cv, 0, 15, y_top=25, east_return=False)
    cv.save(parts_dir, "oz_wall_1f_mB")

    # 23. oz_wall_1f_r (1F grounded shaded East granite/concrete corner return)
    cv = reg("oz_wall_1f_r", "1층 우측 3/4 화강암 접지 모서리 외벽", "wall_right", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            if x >= 13:
                cv.set(x, y, east_concrete_return_px(cv, x, y))
            elif x == 12:
                cv.set(x, y, cv.c("concrete", 5))
            elif y <= 1:
                cv.set(x, y, cv.c("concrete", 5 if y == 0 else 3))
            else:
                cv.set(x, y, cv.c("concrete", 3 if (x + y) % 7 != 0 else 4))
    cv.rect(3, 6, 9, 19, cv.c("glass", 1))
    cv.vline(6, 6, 19, cv.c("steel", 4))
    cv.hline(2, 10, 20, cv.c("concrete", 5))
    paint_plinth_base(cv, 0, 15, y_top=25, east_return=True)
    cv.save(parts_dir, "oz_wall_1f_r")

    # ==========================================================================
    # 24..25. MONUMENTAL PORTALS (`6x3` ER Canopy Portal & `4x3` Bunker/Security Gate)
    # ==========================================================================
    # 24. oz_portal_er_canopy (6x3 = 96x48px, canopy_portal, grounded=True)
    cv = reg("oz_portal_er_canopy", "응급의료센터 6칸 통유리 로비 포털", "canopy_portal", 6, 3, grounded=True)
    for y in range(48):
        for x in range(96):
            if x >= 93:
                cv.set(x, y, east_concrete_return_px(cv, x - 80, y))
            else:
                cv.set(x, y, cv.c("concrete", 4 if y < 14 else 3))
    # Sleek dark-steel signboard fascia band (y=2..12, x=4..90) + Mode-1 Emerald Cross Emblem!
    cv.rect(4, 2, 90, 12, cv.c("steel", 1))
    cv.hline(4, 90, 2, cv.c("concrete", 5))
    cv.hline(4, 90, 12, cv.c("teal", 4))
    # Emerald medical cross shield at center (x=43..52, y=3..11 — ZERO red on white!)
    cv.rect(43, 3, 52, 11, cv.c("green", 1))
    cv.rect(46, 4, 49, 10, cv.c("green", 4))
    cv.rect(44, 6, 51, 8, cv.c("green", 4))
    cv.rect(47, 6, 48, 8, cv.c("teal", 5))
    # Flanking cyan emergency strobe beacons
    cv.rect(10, 5, 15, 9, cv.c("glass", 5))
    cv.rect(80, 5, 85, 9, cv.c("glass", 5))
    # 2-storey glazed triage atrium (x=8..87, y=15..42)
    paint_cyan_window(cv, 8, 15, 29, 41, quarantine_lit=False)
    paint_cyan_window(cv, 66, 15, 87, 41, quarantine_lit=True)
    # Central wide automatic sliding doors (x=32..63 = tiles dx+2, dx+3)
    cv.rect(31, 14, 64, 45, cv.c("steel", 2))
    cv.hline(31, 64, 14, cv.c("concrete", 6))
    for y in range(16, 45):
        for x in range(33, 63):
            if x in (47, 48):
                cv.set(x, y, cv.c("steel", 5 if x == 47 else 3))
            elif y == 28:
                cv.set(x, y, cv.c("teal", 4))  # green/teal safety sensor strip
            elif 38 <= x <= 57 and y >= 20:
                # Deep cool-lit hospital triage interior visible through glass doors
                cv.set(x, y, cv.c("glass", 3 if (x + y) % 5 != 0 else 4) if y < 38 else cv.c("pavement", 3))
            else:
                cv.set(x, y, cv.c("glass", 2))
    # Grounded dark granite plinth on flanks + dark steel threshold mat (`botLum ~ 46`, `> 24` for C6!)
    paint_plinth_base(cv, 0, 31, y_top=41, east_return=False)
    paint_plinth_base(cv, 64, 95, y_top=41, east_return=True)
    cv.rect(32, 44, 63, 45, cv.c("stone", 3))
    cv.rect(32, 46, 63, 47, cv.c("pavement", 1))
    # Yellow-slate quarantine bollards on flanking piers
    for bx in (28, 67):
        cv.rect(bx, 37, bx + 2, 45, cv.c("yellow", 4))
        cv.hline(bx, bx + 2, 40, cv.c("asphalt", 1))
        cv.hline(bx, bx + 2, 43, cv.c("asphalt", 1))
    cv.save(parts_dir, "oz_portal_er_canopy")

    # 25. oz_portal_bunker_gate (4x3 = 64x48px, grand_portal, grounded=True)
    cv = reg("oz_portal_bunker_gate", "방폭 셔터·보안 통제 대문 4칸", "grand_portal", 4, 3, grounded=True)
    for y in range(48):
        for x in range(64):
            cv.set(x, y, cv.c("concrete", 4 if (x < 6 or y < 4) else 3))
    # Heavy chamfered concrete blast architrave + signboard header (x=4..59, y=3..12)
    cv.rect(4, 3, 59, 12, cv.c("steel", 1))
    cv.hline(4, 59, 3, cv.c("concrete", 6))
    # Diagonal hazard chevron strip at y=13..15
    for y in range(13, 16):
        for x in range(6, 58):
            chev = ((x + y) // 4) % 2 == 0
            cv.set(x, y, cv.c("yellow", 4) if chev else cv.c("asphalt", 1))
    # Recessed heavy ribbed blast shutter & armored double gate (x=12..51, y=16..45)
    cv.rect(10, 16, 53, 45, cv.c("steel", 2))
    # Upper half partially lowered corrugated steel blast shutter (y=17..26)
    for y in range(17, 27):
        col_sh = cv.c("steel", 4 if y % 3 == 0 else (3 if y % 3 == 1 else 1))
        cv.hline(13, 50, y, col_sh)
    # Lower armored security passage & glowing teal card-access vestibule (y=27..45)
    for y in range(27, 46):
        for x in range(13, 51):
            if x in (13, 14, 49, 50):
                cv.set(x, y, cv.c("steel", 4))
            elif x in (31, 32):
                cv.set(x, y, cv.c("steel", 1))
            elif 22 <= x <= 41:
                cv.set(x, y, cv.c("glass", 1 if y < 38 else 2))
            else:
                cv.set(x, y, cv.c("steel", 3 if y % 4 != 0 else 2))
    # Glowing emerald access-cleared indicator
    cv.rect(55, 26, 57, 30, cv.c("green", 4))
    paint_plinth_base(cv, 0, 12, y_top=41, east_return=False)
    paint_plinth_base(cv, 51, 63, y_top=41, east_return=False)
    cv.rect(13, 44, 50, 45, cv.c("stone", 3))
    cv.rect(13, 46, 50, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_portal_bunker_gate")

    # ==========================================================================
    # 26..28. FORECOURT DECK (`porch_mid`), UNBROKEN COLUMN (`porch_column`) & OVERBITE STAIR
    # ==========================================================================
    # 26. oz_porch_deck_m (1x2 = 16x32px, porch_mid, grounded=True)
    cv = reg("oz_porch_deck_m", "화강암 포치·회차로 데크 상판", "porch_mid", 1, 2, grounded=True)
    for y in range(24):
        for x in range(16):
            if y == 0:
                cv.set(x, y, cv.c("pavement", 3))
            elif y in (20, 21):
                # Korean yellow tactile safety paving dots along platform edge!
                cv.set(x, y, cv.c("yellow", 4 if x % 2 == 0 else 3))
            elif y in (22, 23):
                # Sunlit granite bullnose platform lip (`L ~ 175`)
                cv.set(x, y, cv.c("stone", 5 if y == 22 else 4))
            else:
                gx_j = (x == 8)
                gy_j = (y % 8 == 4)
                if gx_j or gy_j:
                    cv.set(x, y, cv.c("pavement", 3))
                else:
                    cv.set(x, y, cv.c("pavement", 5 if (x + y) % 7 == 0 else 4))
    paint_plinth_base(cv, 0, 15, y_top=25, east_return=False)
    cv.hline(0, 15, 24, cv.c("stone", 3))
    cv.save(parts_dir, "oz_porch_deck_m")

    # 27. oz_col_steel_4h (1x4 = 16x64px, porch_column, minShaftPx=46 — P10 & C5 unbroken!)
    cv = reg("oz_col_steel_4h", "전경 무절단 강철·화강암 통기둥 4칸", "porch_column", 1, 4, minShaftPx=46)
    # Continuous vertical shaft at x=4..11 from y=0 (`best_y0=0`) down to y=55 (`best_y1=55`, 56px >= 46px!)
    for y in range(0, 56):
        if y <= 3:
            # Capital gusset bracket bolted directly into canopy/gable soffit (`gy_top - 1` opaque!)
            cv.hline(2, 13, y, cv.c("steel", 4 if y <= 1 else 2))
        elif y >= 48:
            # Flared granite/steel pedestal resting squarely on porch deck (`gy_bot + 1` at y=56 opaque!)
            cv.hline(3, 12, y, cv.c("stone", 5 if y == 48 else (3 if y < 54 else 2)))
            cv.set(3, y, cv.c("concrete", 5))
            cv.set(12, y, cv.c("pavement", 1))
        else:
            # Fluted steel-encased architectural column shaft with top-left highlight
            cv.set(4, y, cv.c("steel", 2))
            cv.set(5, y, cv.c("steel", 6))
            cv.set(6, y, cv.c("steel", 5))
            cv.set(7, y, cv.c("steel", 4))
            cv.set(8, y, cv.c("steel", 2))  # H-beam web groove
            cv.set(9, y, cv.c("steel", 3))
            cv.set(10, y, cv.c("steel", 2))
            cv.set(11, y, cv.c("pavement", 1))
            if y in (18, 34):
                cv.hline(4, 11, y, cv.c("concrete", 5))
    cv.save(parts_dir, "oz_col_steel_4h")

    # 28. oz_stair_overbite_4w (4x2 = 64x32px, terrace_stair, grounded=True — C6 Stair Overbite!)
    cv = reg("oz_stair_overbite_4w", "화강암 오버바이트 광폭 계단 4칸", "terrace_stair", 4, 2, grounded=True)
    # y=0..7 stays transparent so underlying porch bullnose (`y=16..23` of porch_deck) shows cleanly!
    # y=8..31: 4 continuous granite steps with medium-stone risers (`L ~ 95`, ZERO `L < 24` shadow trench!)
    for y in range(8, 32):
        step_idx = (y - 8) // 6  # 0..3 (6px per step)
        sy = (y - 8) % 6
        for x in range(64):
            # Flanking heavy granite cheek blocks (`x=0..5`, `x=58..63`)
            if x <= 5 or x >= 58:
                is_l = x <= 5
                if y >= 30:
                    cv.set(x, y, cv.c("pavement", 1))
                elif sy == 0 and y <= 14:
                    cv.set(x, y, cv.c("concrete", 6 if is_l else 5))
                elif x in (0, 63):
                    cv.set(x, y, cv.c("pavement", 1))
                else:
                    cv.set(x, y, cv.c("stone", 5 if is_l else 3))
                continue
            # Central yellow tactile strip / stainless handrail divider at x=31..32
            if x in (31, 32):
                if y >= 30:
                    cv.set(x, y, cv.c("pavement", 1))
                else:
                    cv.set(x, y, cv.c("steel", 6 if x == 31 else 3))
                continue
            # Granite treads & risers
            if step_idx < 3:
                if sy == 0:
                    cv.set(x, y, cv.c("stone", 6 if x % 8 != 0 else 5))
                elif sy in (1, 2, 3):
                    cv.set(x, y, cv.c("stone", 5 if sy == 1 else 4))
                elif sy == 4:
                    cv.set(x, y, cv.c("stone", 3))
                else:
                    cv.set(x, y, cv.c("stone", 2))
            else:
                # Bottom grounded step (`y=26..31`, bottom 2px `pavement[1]`/`stone[1]`, botLum ~ 46)
                if sy == 0:
                    cv.set(x, y, cv.c("stone", 6))
                elif sy in (1, 2):
                    cv.set(x, y, cv.c("stone", 4))
                elif sy == 3:
                    cv.set(x, y, cv.c("stone", 2))
                else:
                    cv.set(x, y, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_stair_overbite_4w")

    # ==========================================================================
    # 29..32. SKYBRIDGE, PILOTI COLONNADE, PAVILION CLOCK CROWN & HELIPAD/HVAC
    # ==========================================================================
    # 29. oz_skybridge_2f (4x3 = 64x48px, skybridge — P6 >= 24px transparent bottom breezeway!)
    cv = reg("oz_skybridge_2f", "2층 격리 유리 구름다리 연결통로", "skybridge", 4, 3)
    # Bridge roof parapet & green urethane top strip (y=0..8)
    for y in range(0, 9):
        for x in range(64):
            if y == 0:
                cv.set(x, y, cv.c("pavement", 1))
            elif y in (1, 2):
                cv.set(x, y, cv.c("concrete", 5 if y == 1 else 4))
            elif y in (3, 4, 5):
                cv.set(x, y, cv.c("midori", 4 if (x + y) % 3 != 0 else 3))
            else:
                cv.set(x, y, cv.c("concrete", 5 if y == 6 else 3))
    # Glazed skybridge corridor with steel Warren diagonal truss & walkway deck (y=9..29)
    for y in range(9, 30):
        for x in range(64):
            if y in (9, 28, 29) or x % 16 in (0, 15):
                cv.set(x, y, cv.c("steel", 4 if y == 9 else 3))
            else:
                lx = x % 16
                ly = y - 10  # 0..17
                # Diagonal steel truss web visible across glazed walkway
                if abs(lx - (ly * 14) // 17) <= 1 or abs((15 - lx) - (ly * 14) // 17) <= 1:
                    cv.set(x, y, cv.c("steel", 5 if lx < 8 else 4))
                elif y >= 24:
                    cv.set(x, y, cv.c("concrete", 4))  # interior bridge floor slab
                else:
                    cv.set(x, y, cv.c("glass", 4 if (lx + ly) in (4, 5) else 2))
    # Deep steel box-girder underside (y=30..34) + side knee-brackets (x=0..4, x=59..63 at y=35..40)
    # y=41..47 is 100% transparent across all 64px (`bot_trans = 64 >= 24`, `opaque_frac` in dy=2 = 0.21 <= 0.35!)
    for y in range(30, 35):
        cv.hline(0, 63, y, cv.c("steel", 2 if y < 33 else 1))
    for step in range(6):
        cv.hline(0, 5 - step, 35 + step, cv.c("steel", 2))
        cv.hline(58 + step, 63, 35 + step, cv.c("steel", 2))
    cv.save(parts_dir, "oz_skybridge_2f")

    # 30. oz_piloti_bay_4w (4x2 = 64x32px, piloti_bay, grounded=True — P6 >= 16px transparent bottom!)
    cv = reg("oz_piloti_bay_4w", "1층 개방 필로티 기둥 통로 4칸", "piloti_bay", 4, 2, grounded=True)
    # Concrete lintel beam & recessed ceiling soffit with fluorescent lights (y=0..9)
    for y in range(0, 10):
        for x in range(64):
            if y <= 2:
                cv.set(x, y, cv.c("concrete", 5 if y == 0 else 4))
            elif y == 3:
                cv.set(x, y, cv.c("concrete", 2))
            elif y in (5, 6) and (10 <= x <= 22 or 41 <= x <= 53):
                cv.set(x, y, cv.c("coolwhite", 5))  # ceiling tube light
            else:
                cv.set(x, y, cv.c("pavement", 1 if y >= 8 else 2))
    # 3 concrete piloti columns at x=0..5, x=29..34, x=58..63 (46px transparent opening on y=31 >= 16px!)
    for cx0, cx1 in ((0, 5), (29, 34), (58, 63)):
        for y in range(10, 26):
            for x in range(cx0, cx1 + 1):
                lx = x - cx0
                cv.set(x, y, cv.c("concrete", 5 if lx <= 1 else (4 if lx <= 3 else 2)))
        paint_plinth_base(cv, cx0, cx1, y_top=25, east_return=(cx0 == 58))
    cv.save(parts_dir, "oz_piloti_bay_4w")

    # 31. oz_crown_clock_belfry (4x3 = 64x48px, crown, projection="pavilion_34", minSideEavePx=12)
    cv = reg("oz_crown_clock_belfry", "3/4 사모지붕 시계·사이렌 탑 크라운", "crown", 4, 3, projection="pavilion_34", minSideEavePx=12)
    # Lightning rod & finial (x=31..32, y=0..3)
    cv.vline(31, 0, 3, cv.c("steel", 6))
    cv.vline(32, 1, 3, cv.c("steel", 3))
    # 3/4 square pavilion slate roof (x=4..59 -> w_roof=56px, vertical side eaves at x=4..5 and x=58..59 for y=12..27 -> 16px >= 12px!)
    for y in range(4, 28):
        half_w = min(28, 4 + int(round((y - 4) * 3.0)))  # reaches full width x=4..59 by y=12!
        xl, xr = 32 - half_w, 31 + half_w
        hip_l = 28 - int(round((y - 4) * 0.9))
        hip_r = 35 + int(round((y - 4) * 0.9))
        for x in range(xl, xr + 1):
            if y >= 25:
                cv.set(x, y, cv.c("concrete", 5 if y == 25 else 3))
            elif x == xl or x == xr:
                cv.set(x, y, cv.c("rooftile", 1))
            elif x < hip_l:
                cv.set(x, y, cv.c("kawara", 5 if y % 3 != 0 else 4))  # sunlit West roof facet
            elif x > hip_r:
                cv.set(x, y, cv.c("kawara", 2 if y % 3 != 0 else 1))  # shaded East roof facet
            else:
                cv.set(x, y, cv.c("kawara", 4 if (x + y) % 4 != 0 else 3))
    # Recessed square brick & concrete clock shaft (x=12..51 -> w_shaft=40px, overhang=16px >= 8px!)
    for y in range(28, 48):
        for x in range(12, 52):
            if x >= 49:
                cv.set(x, y, cv.c("concrete", 2 if x == 49 else 1))
            elif x in (12, 13, 47, 48) or y in (28, 46, 47):
                cv.set(x, y, cv.c("concrete", 5 if x <= 13 or y == 46 else 3))
            else:
                cv.set(x, y, korean_brick_px(cv, x, y, seed=71))
    # Illuminated circular clock dial (center 30.5, 37.5, radius 6.5)
    for y in range(30, 45):
        for x in range(23, 39):
            d = math.hypot(x - 30.5, y - 37.5)
            if 5.3 <= d <= 6.8:
                cv.set(x, y, cv.c("steel", 2))
            elif d < 5.3:
                cv.set(x, y, cv.c("coolwhite", 5))
    # Clock hands (11:55 midnight omen!)
    cv.vline(30, 33, 38, cv.c("ink", 1))
    cv.hline(28, 30, 35, cv.c("ink", 1))
    cv.save(parts_dir, "oz_crown_clock_belfry")

    # 32. oz_crown_helipad_hvac (4x2 = 64x32px, crown — emergency [H] helipad + twin HVAC cooling unit!)
    cv = reg("oz_crown_helipad_hvac", "옥상 응급 헬리패드·냉각탑 모듈", "crown", 4, 2)
    # Left 3/4 octagonal elevated helipad deck (x=2..41, y=2..29)
    for y in range(2, 30):
        cham = max(0, 6 - (y - 2), 6 - (29 - y))
        for x in range(2 + cham, 42 - cham):
            if y >= 27:
                cv.set(x, y, cv.c("steel", 2 if y == 27 else 1))  # elevated pad steel skirt
            elif x in (2 + cham, 41 - cham) or y == 2:
                cv.set(x, y, cv.c("yellow", 4))  # safety perimeter marking
            else:
                cv.set(x, y, cv.c("tarmac", 3 if (x + y) % 5 != 0 else 4))
    # Crisp geometric 'H' landing emblem (x=15..28, y=8..21) + green perimeter lights
    cv.rect(15, 8, 17, 21, cv.c("coolwhite", 5))
    cv.rect(26, 8, 28, 21, cv.c("coolwhite", 5))
    cv.rect(18, 13, 25, 15, cv.c("coolwhite", 5))
    for gx, gy in ((8, 4), (35, 4), (8, 25), (35, 25)):
        cv.rect(gx, gy, gx + 1, gy + 1, cv.c("green", 5))
    # Right 3/4 twin industrial HVAC cooling tower unit (x=44..61, y=4..28)
    cv.rect(44, 4, 61, 28, cv.c("steel", 4))
    cv.hline(44, 58, 4, cv.c("concrete", 6))
    cv.vline(44, 4, 27, cv.c("concrete", 5))
    cv.rect(59, 5, 61, 28, cv.c("steel", 2))  # shaded East side of chiller
    # Twin dark circular fan wells on top face (`y=6..14`)
    for fx in (49.0, 55.5):
        for y in range(6, 14):
            for x in range(45, 59):
                if math.hypot(x - fx, (y - 9.5) * 1.35) <= 2.8:
                    cv.set(x, y, cv.c("steel", 0 if y < 10 else 1))
    # Front service louver grilles (`y=16..25`)
    for ly in range(17, 26, 2):
        cv.hline(46, 57, ly, cv.c("steel", 2))
    cv.hline(44, 61, 29, cv.c("midori", 2))
    cv.save(parts_dir, "oz_crown_helipad_hvac")

    # ==========================================================================
    # 33..41. NEIGHBORHOOD QUARANTINE & K-OCCULT TOWN PARTS (M 8x7..9x7, L 10x8)
    # ==========================================================================
    # 33. oz_wall_talisman_m (1x2 = 16x32px, wall_mid — red brick window sealed with yellow paper talismans!)
    cv = reg("oz_wall_talisman_m", "부적봉인 적벽돌·한지창 외벽", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2:
                cv.set(x, y, cv.c("cream", 5 if y == 0 else (4 if y == 1 else 2)))
            elif y >= 29:
                cv.set(x, y, cv.c("cream", 5 if y == 29 else (4 if y == 30 else 3)))
            elif x == 0:
                cv.set(x, y, cv.c("cream", 4))
            else:
                cv.set(x, y, korean_brick_px(cv, x, y, seed=83))
    # Dark cedar lattice window frame (x=3..13, y=6..23) + eerie dim hanji glow
    cv.rect(3, 6, 13, 23, cv.c("darkwood", 3))
    for y in range(7, 23):
        for x in range(4, 13):
            if x == 8 or y == 14:
                cv.set(x, y, cv.c("wood", 3))
            else:
                cv.set(x, y, cv.c("kinari", 2 if (x + y) % 3 != 0 else 3))
    # Sacred straw geumjul rope across lintel (y=7..8) + twin yellow paper talismans with cinnabar red seals!
    for x in range(2, 15):
        cv.set(x, 6, cv.c("straw", 4 if x % 2 == 0 else 3))
    for tx, ty in ((5, 10), (10, 12)):
        cv.rect(tx, ty, tx + 1, ty + 5, cv.c("yellow", 5))
        cv.set(tx, ty + 1, cv.c("red", 3))
        cv.set(tx + 1, ty + 3, cv.c("maple", 4))
    cv.hline(2, 14, 24, cv.c("cream", 5))
    cv.save(parts_dir, "oz_wall_talisman_m")

    # 34. oz_portal_shaman_3w (3x2 = 48x32px, portal, grounded=True — shaman shrine / fortune house entrance)
    cv = reg("oz_portal_shaman_3w", "부적 봉인 당산 신당·점집 현관문 3칸", "portal", 3, 2, grounded=True)
    for y in range(25):
        for x in range(48):
            if y <= 2:
                cv.set(x, y, cv.c("darkwood", 4 if y == 0 else 2))
            elif x < 6 or x >= 42:
                cv.set(x, y, korean_brick_px(cv, x, y, seed=91))
            else:
                cv.set(x, y, cv.c("wood", 3 if y % 4 != 0 else 2))
    # Carved darkwood lintel beam (x=4..43, y=3..6) + sacred straw rope & 5-color obangsaek cloth strips!
    cv.rect(4, 3, 43, 6, cv.c("darkwood", 2))
    cv.hline(4, 43, 3, cv.c("cedar", 5))
    for x in range(6, 42):
        cv.set(x, 6, cv.c("straw", 5 if x % 2 == 0 else 3))
    for sx_c, rmp, idx_c in ((9, "blue", 4), (15, "white", 5), (23, "red", 4), (31, "yellow", 5), (37, "teal", 4)):
        cv.rect(sx_c, 7, sx_c + 2, 13, cv.c(rmp, idx_c))
        cv.set(sx_c + 1, 14, cv.c(rmp, max(1, idx_c - 1)))
    # Traditional Korean lattice double sliding doors (x=10..37, y=8..25) sealed with crossed talismans
    cv.rect(10, 8, 37, 25, cv.c("darkwood", 2))
    for y in range(9, 25):
        for x in range(12, 36):
            if x in (23, 24) or y in (14, 20):
                cv.set(x, y, cv.c("wood", 4))
            elif x % 4 == 0:
                cv.set(x, y, cv.c("wood", 3))
            else:
                cv.set(x, y, cv.c("yellow", 3 if y < 18 else 2))
    # Central yellow talismans sealing the door seam
    for ty in (11, 17):
        cv.rect(21, ty, 26, ty + 2, cv.c("yellow", 5))
        cv.set(23, ty + 1, cv.c("red", 3))
        cv.set(24, ty + 1, cv.c("maple", 4))
    paint_plinth_base(cv, 0, 47, y_top=25, east_return=False)
    cv.rect(12, 26, 35, 29, cv.c("stone", 4))
    cv.rect(12, 30, 35, 31, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_portal_shaman_3w")

    # 35. oz_canopy_pharmacy_4w (4x3 = 64x48px, canopy_portal, grounded=True — wire-mesh barricaded pharmacy/clinic)
    cv = reg("oz_canopy_pharmacy_4w", "철망 바리케이드 봉쇄 약국·의원 포털 4칸", "canopy_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, cv.c("concrete", 4 if y < 10 else 3))
    # Projecting emerald-teal pharmacy/clinic fascia header (y=0..8) — Geneva-safe emerald cross + mortar emblem!
    cv.rect(0, 0, 63, 8, cv.c("midori", 2))
    cv.hline(0, 63, 0, cv.c("concrete", 6))
    cv.hline(0, 63, 1, cv.c("midori", 5))
    cv.hline(0, 63, 7, cv.c("teal", 4))
    cv.hline(0, 63, 8, cv.c("steel", 1))
    # Emerald pharmacy cross badge at center (x=28..35, y=2..6 — NEVER red on white!)
    cv.rect(28, 2, 35, 6, cv.c("green", 1))
    cv.rect(31, 2, 32, 6, cv.c("green", 5))
    cv.rect(29, 3, 34, 5, cv.c("teal", 5))
    # Flanking wire-mesh & timber barricaded pharmacy display windows (x=4..17 and x=46..59, y=12..39)
    for wx0, wx1 in ((4, 17), (46, 59)):
        paint_cyan_window(cv, wx0, 12, wx1, 39, quarantine_lit=True)
        for y in range(13, 39):
            for x in range(wx0 + 1, wx1):
                if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                    cv.set(x, y, cv.c("steel", 4))
        cv.hline(wx0, wx1, 24, cv.c("cedar", 4))
        cv.hline(wx0, wx1, 25, cv.c("wood", 3))
    # Central reinforced glass clinic doors (x=20..43, y=12..41)
    cv.rect(19, 11, 44, 41, cv.c("steel", 2))
    cv.hline(19, 44, 11, cv.c("coolwhite", 5))
    for y in range(13, 41):
        for x in range(21, 43):
            if x in (31, 32) or y == 25:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 6 == 0 else (3 if y < 32 else 2)))
    # Full-width grounded granite + yellow tactile sidewalk deck (`y=41..47`, 100% opaque under columns at y=44..47!)
    cv.rect(0, 41, 63, 44, cv.c("stone", 4))
    cv.hline(0, 63, 41, cv.c("concrete", 6))
    for x in range(64):
        cv.set(x, 44, cv.c("yellow", 4 if x % 2 == 0 else 3))
        cv.set(x, 45, cv.c("stone", 3))
        cv.set(x, 46, cv.c("stone", 2))
        cv.set(x, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_canopy_pharmacy_4w")

    # 36. oz_canopy_bookshop_4w (4x3 = 64x48px, canopy_portal, grounded=True — occult antique bookshop awning)
    cv = reg("oz_canopy_bookshop_4w", "괴담 고서적·골동품 상점 차양 포털 4칸", "canopy_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, korean_brick_px(cv, x, y, seed=107))
    # Sloped 3/4 striped dark-moss & cedar vintage cloth awning (y=0..10)
    for y in range(0, 10):
        for x in range(64):
            stripe = (x // 4) % 2 == 0
            if y == 0:
                cv.set(x, y, cv.c("darkwood", 3))
            elif y >= 8:
                cv.set(x, y, cv.c("midori", 2) if stripe else cv.c("cha", 3))
            else:
                cv.set(x, y, cv.c("midori", 4 if y < 5 else 3) if stripe else cv.c("cedar", 5 if y < 5 else 4))
    cv.hline(0, 63, 10, cv.c("darkwood", 1))
    # Flanking antique book & brass curio bay windows (x=4..17 and x=46..59, y=13..39)
    for wx0, wx1 in ((4, 17), (46, 59)):
        cv.rect(wx0, 13, wx1, 39, cv.c("darkwood", 2))
        cv.rect(wx0 + 1, 14, wx1 - 1, 38, cv.c("wood", 2))
        # Stacked old grimoire spines & brass occult globe on shelves
        for sy_s in (21, 29, 37):
            cv.hline(wx0 + 1, wx1 - 1, sy_s, cv.c("cedar", 4))
            for bx in range(wx0 + 2, wx1 - 1, 2):
                rmp = ("brick", "midori", "yellow", "navy")[(bx + sy_s) % 4]
                cv.rect(bx, sy_s - 5, bx + 1, sy_s - 1, cv.c(rmp, 4))
    # Recessed dark-cedar double shop doors (x=20..43, y=12..41) with warm amber lantern glow
    cv.rect(20, 12, 43, 41, cv.c("darkwood", 2))
    cv.hline(20, 43, 12, cv.c("cedar", 5))
    for y in range(14, 41):
        for x in range(22, 42):
            if x in (31, 32) or y in (24, 34):
                cv.set(x, y, cv.c("cedar", 4))
            elif y < 34:
                cv.set(x, y, cv.c("yellow", 4 if (x + y) % 5 == 0 else 3))
            else:
                cv.set(x, y, cv.c("wood", 3))
    # Full-width grounded flagstone apron (`y=41..47`, opaque under columns at y=44..47!)
    cv.rect(0, 41, 63, 44, cv.c("flagstone", 4))
    cv.hline(0, 63, 41, cv.c("stone", 5))
    for x in range(64):
        cv.set(x, 44, cv.c("flagstone", 3))
        cv.set(x, 45, cv.c("stone", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "oz_canopy_bookshop_4w")

    # 37. oz_col_steel_3h (1x3 = 16x48px, porch_column, minShaftPx=40 — compact 3-tile unbroken shopfront column!)
    cv = reg("oz_col_steel_3h", "동네 상가 무절단 강철·화강암 통기둥 3칸", "porch_column", 1, 3, minShaftPx=40)
    for y in range(0, 44):
        if y <= 3:
            cv.hline(3, 12, y, cv.c("steel", 4 if y <= 1 else 2))
        elif y >= 39:
            cv.hline(3, 12, y, cv.c("stone", 5 if y == 39 else (3 if y < 42 else 2)))
        else:
            cv.set(5, y, cv.c("steel", 2))
            cv.set(6, y, cv.c("steel", 6))
            cv.set(7, y, cv.c("steel", 4))
            cv.set(8, y, cv.c("steel", 2))
            cv.set(9, y, cv.c("steel", 3))
            cv.set(10, y, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_col_steel_3h")

    # 38. oz_arcade_mart_3w (3x2 = 48x32px, arcade_bay, grounded=True — half-lowered shutter neighborhood mart stall)
    cv = reg("oz_arcade_mart_3w", "반쯤 내려진 셔터 동네 마트 쇼윈도 3칸", "arcade_bay", 3, 2, grounded=True)
    cv.rect(0, 0, 47, 4, cv.c("midori", 3))
    cv.hline(0, 47, 0, cv.c("concrete", 5))
    cv.hline(0, 47, 4, cv.c("yellow", 4))
    # Half-lowered corrugated galvanized roller shutter (x=5..42, y=5..15)
    for y in range(5, 16):
        cv.hline(5, 42, y, cv.c("steel", 4 if y % 2 == 0 else 2))
    # Diagonal yellow quarantine caution tape across shutter bottom (y=14..15)
    for x in range(5, 43):
        cv.set(x, 15, cv.c("yellow", 5) if (x // 3) % 2 == 0 else cv.c("asphalt", 1))
    # Dimly lit mart interior & 3/4 produce/water crates visible under half-open shutter (y=16..25)
    cv.rect(5, 16, 42, 25, cv.c("pavement", 2))
    # Left 3/4 produce crate (`윗면` visible at y=19..20!) + Right bottled-water box stack (`윗면` visible!)
    cv.rect(9, 19, 21, 24, cv.c("cedar", 4))
    cv.hline(9, 21, 19, cv.c("yellow", 5))
    cv.rect(11, 17, 19, 18, cv.c("green", 4))
    cv.rect(26, 18, 38, 24, cv.c("blue", 3))
    cv.hline(26, 38, 18, cv.c("coolwhite", 5))
    for px0 in (0, 43):
        cv.rect(px0, 5, px0 + 4, 25, cv.c("concrete", 4))
        cv.vline(px0, 5, 25, cv.c("concrete", 5))
    paint_plinth_base(cv, 0, 47, y_top=25, east_return=False)
    cv.save(parts_dir, "oz_arcade_mart_3w")

    # 39. oz_portal_mart_3w (3x2 = 48x32px, portal, grounded=True — neighborhood corner mart main entrance)
    cv = reg("oz_portal_mart_3w", "동네 할인마트 반셔터 출입구 3칸", "portal", 3, 2, grounded=True)
    for y in range(25):
        for x in range(48):
            cv.set(x, y, cv.c("concrete", 4))
    # Korean neighborhood mart emerald-green & yellow signboard header (y=0..7)
    cv.rect(2, 1, 45, 7, cv.c("green", 2))
    cv.hline(2, 45, 1, cv.c("yellow", 5))
    cv.hline(2, 45, 7, cv.c("yellow", 4))
    cv.rect(18, 3, 29, 5, cv.c("yellow", 5))
    # Partially lowered shutter top (y=8..12) over sliding glass mart doors (x=8..39, y=13..25)
    for y in range(8, 13):
        cv.hline(8, 39, y, cv.c("steel", 4 if y % 2 == 0 else 2))
    cv.rect(8, 13, 39, 25, cv.c("glass", 1))
    for y in range(13, 25):
        for x in range(9, 39):
            if x in (23, 24):
                cv.set(x, y, cv.c("steel", 5))
            else:
                cv.set(x, y, cv.c("glass", 3 if (x + y) % 5 != 0 else 5))
    paint_plinth_base(cv, 0, 7, y_top=25, east_return=False)
    paint_plinth_base(cv, 40, 47, y_top=25, east_return=False)
    cv.rect(8, 26, 39, 29, cv.c("stone", 4))
    cv.rect(8, 30, 39, 31, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_portal_mart_3w")

    # 40. oz_portal_police_4w (4x3 = 64x48px, grand_portal, grounded=True — Korean quarantine police substation post)
    cv = reg("oz_portal_police_4w", "격리 구역 파출소·치안센터 포털 4칸", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, cv.c("concrete", 4 if y < 12 else 3))
    # Official Korean Police navy-blue & yellow-gold band fascia (`y=2..10`) + patrol strobe beacons
    cv.rect(3, 2, 60, 10, cv.c("navy", 2))
    cv.hline(3, 60, 2, cv.c("coolwhite", 5))
    cv.hline(3, 60, 9, cv.c("yellow", 5))
    # Central gold-star police emblem shield (x=29..34, y=4..8) + twin blue/red patrol lightbars
    cv.rect(29, 4, 34, 8, cv.c("yellow", 5))
    cv.rect(30, 5, 33, 7, cv.c("blue", 4))
    cv.rect(8, 5, 13, 7, cv.c("blue", 5))
    cv.rect(50, 5, 55, 7, cv.c("red", 4))
    # Recessed armored glass substation entrance (`x=14..49, y=13..44`) flanked by sandbag/hazard bollards
    cv.rect(13, 12, 50, 44, cv.c("steel", 2))
    cv.hline(13, 50, 12, cv.c("coolwhite", 5))
    for y in range(14, 44):
        for x in range(15, 49):
            if x in (31, 32) or y == 26:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cv.c("glass", 3 if (x + y) % 6 != 0 else 5))
    # Stacked quarantine sandbags on flanking piers (`x=3..12` and `x=51..60, y=34..41`)
    for sx0 in (3, 51):
        for sy_b in (35, 38):
            cv.rect(sx0, sy_b, sx0 + 8, sy_b + 2, cv.c("straw", 4))
            cv.hline(sx0, sx0 + 8, sy_b + 2, cv.c("straw", 2))
    paint_plinth_base(cv, 0, 14, y_top=41, east_return=False)
    paint_plinth_base(cv, 49, 63, y_top=41, east_return=False)
    cv.rect(15, 44, 48, 45, cv.c("stone", 4))
    cv.rect(15, 46, 48, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "oz_portal_police_4w")

    # 41. oz_sign_talisman_2w (2x1 = 32x16px, prop_addon — ritual lantern & talisman plaque signboard)
    cv = reg("oz_sign_talisman_2w", "청사초롱·부적 신당 현판 2칸", "prop_addon", 2, 1)
    cv.rect(2, 2, 29, 13, cv.c("darkwood", 2))
    cv.hline(2, 29, 2, cv.c("cedar", 5))
    cv.hline(2, 29, 13, cv.c("cedar", 3))
    # Left & right Korean cheongsachorong ritual lanterns (red top, blue bottom) + central gold talisman emblem
    for lx in (5, 24):
        cv.rect(lx, 4, lx + 2, 7, cv.c("red", 4))
        cv.rect(lx, 8, lx + 2, 11, cv.c("blue", 4))
    cv.rect(13, 4, 18, 11, cv.c("yellow", 5))
    cv.rect(15, 5, 16, 10, cv.c("red", 3))
    cv.save(parts_dir, "oz_sign_talisman_2w")

    return defs


def build_kit_spec(parts: list[dict[str, Any]]) -> dict[str, Any]:
    deck = {
        "nw": "oz_deck_nw",
        "n": ["oz_deck_n"],
        "ne": "oz_deck_ne",
        "w_edge": ["oz_deck_w"],
        "center": ["oz_deck_c"],
        "e_edge": ["oz_deck_e"],
        "sw": "oz_deck_sw",
        "s": ["oz_deck_s"],
        "se": "oz_deck_se",
    }

    compounds: list[dict[str, Any]] = [
        # 1. oz-bgen-quarantine-trauma-hospital (canopy_annex, XL 16x12 = 192 cells)
        {
            "id": "oz-bgen-quarantine-trauma-hospital",
            "name": "격리 권역응급의료센터 본관",
            "topology": "canopy_annex",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 6, "w": 4, "h": 1},
            "labels": {
                "ko": "응급의료센터",
                "en": "TRAUMA ER",
                "ja": "救急医療院",
                "zh": "急救医疗中心",
            },
            "tags": ["occult-zombie", "hospital", "quarantine", "emergency", "canopy"],
            "description": "남향 돌출 구급차 드롭오프 캐노피와 무절단 전경 강철 통기둥, 옥상 응급 헬리패드·냉각탑과 녹색 우레탄 평옥상을 갖춘 격리 권역응급의료센터 본관",
            "stamps": [
                # Main 16x3 green urethane flat roof + rooftop mechanical penthouse + helipad/chiller
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 16, "h": 3, **deck},
                {"macro": "deck_9slice", "x": 10, "y": 0, "w": 5, "h": 2, **deck},
                {"part": "oz_crown_helipad_hvac", "x": 2, "y": 0},
                # 3F & 2F hospital curtain-wall spans
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 16,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_curtain_mA", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 5, "w": 16,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mA", "oz_wall_curtain_mB", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                # 1F grounded hospital wings (flanking the central 6w ambulance canopy annex)
                {
                    "macro": "wall_span", "x": 0, "y": 7, "w": 5,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_mA",
                },
                {
                    "macro": "wall_span", "x": 11, "y": 7, "w": 5,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                # Projecting South Ambulance Canopy Roof (x=5..10, y=4..5) + 6x3 ER Atrium Portal (y=6..8)
                {"macro": "deck_9slice", "x": 5, "y": 4, "w": 6, "h": 2, **deck},
                {"part": "oz_portal_er_canopy", "x": 5, "y": 6},
                # Walkable ambulance drop-off deck (y=9..10) + Overbite granite stair (y=10..11)
                {
                    "macro": "porch_span", "x": 5, "y": 9, "w": 6,
                    "left": "oz_porch_deck_m",
                    "mids": ["oz_porch_deck_m"],
                    "right": "oz_porch_deck_m",
                    "stairPart": "oz_stair_overbite_4w", "stairDx": 1, "stairDy": 1,
                },
                # Unbroken 4-tile foreground steel columns connecting canopy soffit (y=5) to drop-off deck (y=9)!
                {"part": "oz_col_steel_4h", "x": 5, "y": 6},
                {"part": "oz_col_steel_4h", "x": 10, "y": 6},
            ],
        },
        # 2. oz-bgen-barricaded-high-school (cruciform_portico, XL 15x11 = 165 cells)
        {
            "id": "oz-bgen-barricaded-high-school",
            "name": "봉쇄된 한국 고등학교 본관",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 15,
            "h": 11,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 4, "h": 1},
            "labels": {
                "ko": "성북고등학교",
                "en": "HIGH SCHOOL",
                "ja": "城北高校",
                "zh": "城北高中",
            },
            "tags": ["occult-zombie", "school", "barricade", "portico", "piloti"],
            "description": "3/4 사모 시계탑과 중앙 돌출 박공 포티코, 전경 강철 통기둥, 우측 1층 개방 필로티 통로와 판자 봉쇄 적벽돌 교실을 갖춘 한국 고등학교 본관",
            "stamps": [
                # Main 15w 3/4 slate hip roof (y=1..3)
                {
                    "macro": "ridge_span", "x": 0, "y": 1, "w": 15,
                    "left": "oz_roof_slate_l",
                    "mids": ["oz_roof_slate_mA", "oz_roof_slate_mB", "oz_roof_slate_mA"],
                    "right": "oz_roof_slate_r",
                },
                # 2F red-brick & boarded classroom walls (y=4..5)
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 15,
                    "left": "oz_wall_brick_mA",
                    "mids": ["oz_wall_brick_mB", "oz_wall_brick_mA", "oz_wall_brick_mA", "oz_wall_brick_mB"],
                    "right": "oz_wall_upper_r",
                },
                # 1F grounded red-brick left/center wing (x=0..10, y=6..7) + right open piloti breezeway (x=11..14, y=6..7)
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 11,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mB", "oz_wall_1f_mA"],
                    "right": "oz_wall_1f_mB",
                },
                {"part": "oz_piloti_bay_4w", "x": 11, "y": 6},
                # Central Cruciform Clock-Tower Portico (x=5..8)
                {"part": "oz_gable_valley_4w", "x": 5, "y": 2},
                {"part": "oz_crown_clock_belfry", "x": 5, "y": 0},
                {"part": "oz_gable_front_4w", "x": 5, "y": 3},
                {"part": "oz_portal_bunker_gate", "x": 5, "y": 5},
                {
                    "macro": "porch_span", "x": 5, "y": 8, "w": 4,
                    "left": "oz_porch_deck_m",
                    "mids": ["oz_porch_deck_m"],
                    "right": "oz_porch_deck_m",
                    "stairPart": "oz_stair_overbite_4w", "stairDx": 0, "stairDy": 1,
                },
                # Full-height foreground portico columns connecting gable tie-beam (y=4) to portico deck (y=8)!
                {"part": "oz_col_steel_4h", "x": 5, "y": 5},
                {"part": "oz_col_steel_4h", "x": 8, "y": 5},
            ],
        },
        # 3. oz-bgen-civil-defense-bunker (terrace_acropolis, L 13x10 = 130 cells)
        {
            "id": "oz-bgen-civil-defense-bunker",
            "name": "방재청사 지하방공호 통제소",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 4, "h": 1},
            "labels": {
                "ko": "민방위방공호",
                "en": "BUNKER HQ",
                "ja": "防衛避難所",
                "zh": "民防掩体",
            },
            "tags": ["occult-zombie", "bunker", "terrace", "shelter", "civil-defense"],
            "description": "돌출 화강암 옹벽 보루와 중앙 오버바이트 대계단 테라스 위에 방폭 셔터 게이트와 관제 옥탑 본관을 얹은 지하방공호 통제소",
            "stamps": [
                # Upper fortified command center (x=1..11, y=0..5) + stepped radar/vent penthouse
                {"macro": "deck_9slice", "x": 1, "y": 1, "w": 11, "h": 2, **deck},
                {"macro": "deck_9slice", "x": 4, "y": 0, "w": 5, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 1, "y": 2, "w": 11,
                    "left": "oz_wall_curtain_mB",
                    "mids": ["oz_wall_curtain_mA", "oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 1, "y": 4, "w": 11,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                # Central 4x3 Blast Gate at y=3..5
                {"part": "oz_portal_bunker_gate", "x": 4, "y": 3},
                # Elevated Terrace Plaza Landing (x=3..8, y=6..7) + Overbite Grand Stair (x=4, y=7..8)
                {
                    "macro": "porch_span", "x": 3, "y": 6, "w": 6,
                    "left": "oz_porch_deck_m",
                    "mids": ["oz_porch_deck_m"],
                    "right": "oz_porch_deck_m",
                    "stairPart": "oz_stair_overbite_4w", "stairDx": 1, "stairDy": 1,
                },
                # Flanking protruding granite retaining bastions (x=0..2 and x=9..12, y=6..9)
                {"macro": "deck_9slice", "x": 0, "y": 6, "w": 3, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 3,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                {"macro": "deck_9slice", "x": 9, "y": 6, "w": 4, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 9, "y": 8, "w": 4,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
            ],
        },
        # 4. oz-bgen-skybridge-apartments (skybridge_twin, L 14x10 = 140 cells)
        {
            "id": "oz-bgen-skybridge-apartments",
            "name": "격리 주상복합 트윈 오피스텔",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 0, "dy": 7, "w": 4, "h": 1},
            "labels": {
                "ko": "격리오피스텔",
                "en": "TWIN TOWERS",
                "ja": "隔離棟",
                "zh": "隔离双塔",
            },
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["occult-zombie", "apartment", "officetel", "skybridge", "twin-tower"],
            "description": "1층 관통 상가 골목 위로 2~3층 격리 유리 구름다리 연결통로가 좌·우 트윈 오피스텔 타워를 잇는 격리 주상복합 단지",
            "stamps": [
                # West 5-storey Tower (x=0..4, y=0..9) + elevator machine penthouse
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 5, "h": 2, **deck},
                {"macro": "deck_9slice", "x": 1, "y": 0, "w": 3, "h": 1, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 2, "w": 5,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                    "left": "oz_wall_curtain_mB",
                    "mids": ["oz_wall_curtain_mA", "oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mA", "oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                {"part": "oz_portal_bunker_gate", "x": 0, "y": 7},
                # East Stepped 4-storey Tower + 1F Piloti Arcade (x=9..13, y=2..9 — clean 2-tile storeys!)
                {"macro": "deck_9slice", "x": 9, "y": 2, "w": 5, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 9, "y": 4, "w": 5,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 9, "y": 6, "w": 5,
                    "left": "oz_wall_curtain_mB",
                    "mids": ["oz_wall_curtain_mA", "oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {"part": "oz_piloti_bay_4w", "x": 9, "y": 8},
                {"part": "oz_wall_1f_r", "x": 13, "y": 8},
                # Elevated 2F Quarantine Glass Skybridge spanning central 4w street alley (x=5..8, y=4..6)
                {"part": "oz_skybridge_2f", "x": 5, "y": 4},
            ],
        },
        # 5. oz-bgen-sealed-police-precinct (courtyard_u, L 13x9 = 117 cells)
        {
            "id": "oz-bgen-sealed-police-precinct",
            "name": "바리케이드 지방경찰청 기동대",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 4, "h": 1},
            "labels": {
                "ko": "지방경찰청",
                "en": "POLICE HQ",
                "ja": "地方警察庁",
                "zh": "地方警察厅",
            },
            "passableCells": [
                [4, 6], [5, 6], [6, 6], [7, 6], [8, 6],
                [4, 7], [5, 7], [6, 7], [7, 7], [8, 7],
                [4, 8], [5, 8], [6, 8], [7, 8], [8, 8],
            ],
            "tags": ["occult-zombie", "police", "precinct", "courtyard", "barricade"],
            "description": "ㄷ자 순찰차 집결 중정과 좌·우 전진 기동대 별관, 방호 통제 정문과 옥상 경찰 헬리패드를 갖춘 바리케이드 지방경찰청",
            "stamps": [
                # Rear North Main HQ Block (x=0..12, y=0..5)
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 13, "h": 2, **deck},
                {"part": "oz_crown_helipad_hvac", "x": 4, "y": 0},
                {
                    "macro": "wall_span", "x": 0, "y": 2, "w": 13,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mA", "oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 13,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                {"part": "oz_portal_bunker_gate", "x": 4, "y": 3},
                # Forward West Riot-Squad Wing (x=0..3, y=3..8)
                {"macro": "deck_9slice", "x": 0, "y": 3, "w": 4, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                    "left": "oz_wall_curtain_mB",
                    "mids": ["oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 7, "w": 4,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                # Forward East Patrol Garage Wing (x=9..12, y=3..8)
                {"macro": "deck_9slice", "x": 9, "y": 3, "w": 4, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 9, "y": 5, "w": 4,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {"part": "oz_piloti_bay_4w", "x": 9, "y": 7},
            ],
        },
        # 6. oz-bgen-virology-clock-institute (asymmetric_tower_l, L 12x10 = 120 cells)
        {
            "id": "oz-bgen-virology-clock-institute",
            "name": "구시가지 전염병 연구원",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 4, "h": 1},
            "labels": {
                "ko": "전염병연구원",
                "en": "VIROLOGY LAB",
                "ja": "防疫研究院",
                "zh": "防疫研究院",
            },
            "tags": ["occult-zombie", "laboratory", "virology", "institute", "tower"],
            "description": "좌측 5층 적벽돌 시계 연구탑과 우측 배기 덕트 슬레이트 본관동이 ㄱ자 비대칭 실루엣을 이루는 구시가지 전염병 연구원",
            "stamps": [
                # Receding Right BSL Lab Wing (x=4..11, y=1..7 — clean 2-tile storeys y=4..5 and y=6..7!)
                {
                    "macro": "ridge_span", "x": 4, "y": 1, "w": 8,
                    "left": "oz_roof_slate_l",
                    "mids": ["oz_roof_slate_mB", "oz_roof_slate_mA", "oz_roof_slate_mB", "oz_roof_slate_mA"],
                    "right": "oz_roof_slate_r",
                },
                {
                    "macro": "wall_span", "x": 4, "y": 4, "w": 8,
                    "left": "oz_wall_brick_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_brick_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 4, "y": 6, "w": 8,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mA", "oz_wall_1f_mB"],
                    "right": "oz_wall_1f_r",
                },
                {"part": "oz_portal_bunker_gate", "x": 5, "y": 5},
                # Forward-Projecting Left Asymmetric Clock Research Tower (x=0..3, y=0..9 — clean 2-tile storeys!)
                {"part": "oz_roof_slate_l", "x": 0, "y": 1},
                {"part": "oz_roof_slate_r", "x": 2, "y": 1},
                {"part": "oz_gable_front_4w", "x": 0, "y": 2},
                {"part": "oz_crown_clock_belfry", "x": 0, "y": 0},
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 4,
                    "left": "oz_wall_brick_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_brick_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                    "left": "oz_wall_brick_mB",
                    "mids": ["oz_wall_brick_mA", "oz_wall_curtain_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mA", "oz_wall_1f_mB"],
                    "right": "oz_wall_1f_r",
                },
            ],
        },
        # 7. oz-bgen-shaman-talisman-shrine (asymmetric_tower_l, M 8x7 = 56 cells)
        {
            "id": "oz-bgen-shaman-talisman-shrine",
            "name": "부적 봉인 당산 신당 점집",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 2, "h": 1},
            "labels": {
                "ko": "당산신당",
                "en": "SHAMAN HOUSE",
                "ja": "堂山神堂",
                "zh": "堂山神堂",
            },
            "passableCells": [[4, 6], [5, 6], [6, 6], [7, 6]],
            "tags": ["occult-zombie", "shaman", "shrine", "talisman", "fortune"],
            "description": "좌측 3/4 사모 방울탑과 오색천·부적으로 봉인된 현관, 우측 한지창 적벽돌 별채가 ㄱ자 비대칭을 이루는 당산 신당 점집",
            "stamps": [
                # Receding Right Shrine Annex (x=4..7, y=1..5)
                {"part": "oz_roof_slate_l", "x": 4, "y": 1},
                {"part": "oz_roof_slate_r", "x": 6, "y": 1},
                {
                    "macro": "wall_span", "x": 4, "y": 4, "w": 4,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mB", "oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                {"part": "oz_wall_talisman_m", "x": 5, "y": 3},
                {"part": "oz_wall_talisman_m", "x": 6, "y": 3},
                # Forward-Projecting Left Belfry & Talisman Shrine Tower (x=0..3, y=0..6)
                {"macro": "deck_9slice", "x": 0, "y": 1, "w": 4, "h": 2, **deck},
                {"part": "oz_gable_front_4w", "x": 0, "y": 1},
                {"part": "oz_crown_clock_belfry", "x": 0, "y": 0},
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 4,
                    "left": "oz_wall_talisman_m",
                    "mids": ["oz_wall_brick_mB", "oz_wall_talisman_m"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 5, "w": 4,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mB"],
                    "right": "oz_wall_1f_r",
                },
                {"part": "oz_portal_shaman_3w", "x": 0, "y": 5},
                {"part": "oz_sign_talisman_2w", "x": 1, "y": 4},
            ],
        },
        # 8. oz-bgen-barricaded-pharmacy-clinic (canopy_annex, M 8x7 = 56 cells)
        {
            "id": "oz-bgen-barricaded-pharmacy-clinic",
            "name": "철망 바리케이드 봉쇄 약국·의원",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {
                "ko": "격리약국의원",
                "en": "PHARMACY",
                "ja": "隔離薬局医院",
                "zh": "隔离药房诊所",
            },
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "tags": ["occult-zombie", "pharmacy", "clinic", "barricade", "canopy"],
            "description": "녹색 우레탄 평옥상 동네 의원 본관 앞으로 철망 바리케이드 쇼윈도와 무절단 강철 기둥 캐노피가 돌출된 봉쇄 약국·의원",
            "stamps": [
                # Main 2-storey clinic block (x=0..7, y=0..5) + stepped rooftop penthouse
                {"macro": "deck_9slice", "x": 0, "y": 1, "w": 8, "h": 2, **deck},
                {"macro": "deck_9slice", "x": 2, "y": 0, "w": 4, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 8,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 8,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA", "oz_wall_1f_mB"],
                    "right": "oz_wall_1f_r",
                },
                # Projecting 4w South Pharmacy Canopy Annex (x=2..5, y=2..6) + unbroken 3h steel columns
                {"macro": "deck_9slice", "x": 2, "y": 2, "w": 4, "h": 2, **deck},
                {"part": "oz_canopy_pharmacy_4w", "x": 2, "y": 4},
                {"part": "oz_col_steel_3h", "x": 2, "y": 4},
                {"part": "oz_col_steel_3h", "x": 5, "y": 4},
            ],
        },
        # 9. oz-bgen-sealed-redbrick-villa (courtyard_u, L 10x8 = 80 cells)
        {
            "id": "oz-bgen-sealed-redbrick-villa",
            "name": "부적 봉인 적벽돌 다세대 빌라",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 4, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 2, "w": 4, "h": 1},
            "labels": {
                "ko": "적벽돌빌라",
                "en": "SEALED VILLA",
                "ja": "封印赤煉瓦荘",
                "zh": "符封红砖公寓",
            },
            "passableCells": [
                [3, 5], [4, 5], [5, 5], [6, 5],
                [3, 6], [4, 6], [5, 6], [6, 6],
                [3, 7], [4, 7], [5, 7], [6, 7],
            ],
            "tags": ["occult-zombie", "villa", "apartment", "courtyard", "talisman"],
            "description": "부적과 판자로 창문을 봉인한 ㄷ자 한국형 적벽돌 다세대 빌라 동이 남향 공동 현관 중정을 감싸는 격리 주거지",
            "stamps": [
                # Rear North Main Red-Brick Villa Wing (x=0..9, y=0..4)
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 10, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 2, "w": 10,
                    "left": "oz_wall_brick_mA",
                    "mids": ["oz_wall_talisman_m", "oz_wall_brick_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 10,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mB", "oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                {"part": "oz_portal_bunker_gate", "x": 3, "y": 2},
                # Forward West Villa Wing (x=0..2, y=2..7)
                {"macro": "deck_9slice", "x": 0, "y": 2, "w": 3, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 3,
                    "left": "oz_wall_talisman_m",
                    "mids": ["oz_wall_brick_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 3,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mB"],
                    "right": "oz_wall_1f_r",
                },
                # Forward East Villa Wing (x=7..9, y=2..7)
                {"macro": "deck_9slice", "x": 7, "y": 2, "w": 3, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 7, "y": 4, "w": 3,
                    "left": "oz_wall_brick_mB",
                    "mids": ["oz_wall_talisman_m"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 7, "y": 6, "w": 3,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
            ],
        },
        # 10. oz-bgen-shuttered-corner-mart (arcade_hall, M 9x7 = 63 cells)
        {
            "id": "oz-bgen-shuttered-corner-mart",
            "name": "반쯤 내려진 셔터 동네 마트",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 3, "h": 1},
            "labels": {
                "ko": "우리동네마트",
                "en": "CORNER MART",
                "ja": "町内マート",
                "zh": "街角超市",
            },
            "passableCells": [[1, 6], [7, 6]],
            "tags": ["occult-zombie", "mart", "supermarket", "arcade", "shutter"],
            "description": "1층 반쯤 내려진 철제 셔터와 생수·청과 박스 진열 아케이드 위로 2층 창고와 우레탄 옥탑이 얹힌 격리 구역 동네 할인마트",
            "stamps": [
                # Stepped 2F Storage Penthouse (x=2..6, y=0..1) over Main Mart Roof (x=0..8, y=1..2)
                {"macro": "deck_9slice", "x": 0, "y": 1, "w": 9, "h": 2, **deck},
                {"macro": "deck_9slice", "x": 2, "y": 0, "w": 5, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 9,
                    "left": "oz_wall_curtain_mB",
                    "mids": ["oz_wall_brick_mB", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                # 1F Half-Shuttered Mart Stalls + Central Mart Portal (y=5..6)
                {"part": "oz_arcade_mart_3w", "x": 0, "y": 5},
                {"part": "oz_portal_mart_3w", "x": 3, "y": 5},
                {"part": "oz_arcade_mart_3w", "x": 6, "y": 5},
            ],
        },
        # 11. oz-bgen-police-substation-post (cruciform_portico, M 8x7 = 56 cells)
        {
            "id": "oz-bgen-police-substation-post",
            "name": "격리 구역 파출소 치안센터",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 4, "w": 4, "h": 1},
            "labels": {
                "ko": "격리파출소",
                "en": "POLICE POST",
                "ja": "隔離交番",
                "zh": "隔离派出所",
            },
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "tags": ["occult-zombie", "police", "substation", "portico", "quarantine"],
            "description": "경광등과 모래주머니 진지가 설치된 남향 돌출 보안 포티코와 중앙 박공 지휘부를 갖춘 격리 구역 파출소 치안센터",
            "stamps": [
                # Flanking Substation Wings (x=0..7, y=1..5)
                {"macro": "deck_9slice", "x": 0, "y": 1, "w": 8, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 8,
                    "left": "oz_wall_curtain_mA",
                    "mids": ["oz_wall_curtain_mB", "oz_wall_curtain_mA"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 8,
                    "left": "oz_wall_1f_mA",
                    "mids": ["oz_wall_1f_mA"],
                    "right": "oz_wall_1f_r",
                },
                # Central Cruciform Gable Crown & Projecting South Substation Portico (x=2..5, y=0..6)
                {"macro": "deck_9slice", "x": 2, "y": 0, "w": 4, "h": 2, **deck},
                {"part": "oz_gable_front_4w", "x": 2, "y": 2},
                {"part": "oz_portal_police_4w", "x": 2, "y": 4},
            ],
        },
        # 12. oz-bgen-occult-antique-bookshop (canopy_annex, M 8x7 = 56 cells)
        {
            "id": "oz-bgen-occult-antique-bookshop",
            "name": "괴담 고서적·골동품 상점",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "괴담고서점",
                "en": "OCCULT BOOKS",
                "ja": "怪談古書店",
                "zh": "怪谈古书店",
            },
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "tags": ["occult-zombie", "bookshop", "antique", "curio", "canopy"],
            "description": "슬레이트 우진각 지붕과 부적 적벽돌 2층 서고 아래 줄무늬 차양 캐노피와 고서 진열창이 돌출된 괴담 고서적·골동품 상점",
            "stamps": [
                # Main 8w 3/4 Slate-Hip & Red-Brick 2-storey Bookhouse (x=0..7, y=0..5)
                {
                    "macro": "ridge_span", "x": 0, "y": 0, "w": 8,
                    "left": "oz_roof_slate_l",
                    "mids": ["oz_roof_slate_mA", "oz_roof_slate_mB"],
                    "right": "oz_roof_slate_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 8,
                    "left": "oz_wall_brick_mA",
                    "mids": ["oz_wall_talisman_m", "oz_wall_brick_mB"],
                    "right": "oz_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 8,
                    "left": "oz_wall_1f_mB",
                    "mids": ["oz_wall_1f_mB"],
                    "right": "oz_wall_1f_r",
                },
                # Projecting South Striped-Awning Canopy Annex (x=2..5, y=2..6) + Unbroken 3h Steel Columns
                {"macro": "deck_9slice", "x": 2, "y": 2, "w": 4, "h": 2, **deck},
                {"part": "oz_canopy_bookshop_4w", "x": 2, "y": 4},
                {"part": "oz_col_steel_3h", "x": 2, "y": 4},
                {"part": "oz_col_steel_3h", "x": 5, "y": 4},
                {"part": "oz_sign_talisman_2w", "x": 3, "y": 3},
            ],
        },
    ]

    return {
        "kitId": "occult-zombie-bgen-v1",
        "title": "K-오컬트·격리 한국 도시 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "Modular 3/4 Korean quarantine & K-occult building kit (41 parts, 12 multi-topology M/L/XL landmarks & shops)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/occult-zombie.json",
        "tags": ["occult-zombie", "korea", "quarantine", "modern", "modular", "3/4", "building-gen"],
        "partsDir": "parts",
        "assembledDir": "assembled",
        "parts": parts,
        "compounds": compounds,
    }


def main() -> None:
    if PARTS_DIR.exists():
        shutil.rmtree(PARTS_DIR)
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    (KIT_DIR / "assembled").mkdir(parents=True, exist_ok=True)

    parts = generate_parts(PARTS_DIR)
    spec = build_kit_spec(parts)
    kit_json = KIT_DIR / "kit.json"
    kit_json.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w2_occult_bgen] generated {len(parts)} parts & {len(spec['compounds'])} compounds -> {kit_json}")


if __name__ == "__main__":
    main()
