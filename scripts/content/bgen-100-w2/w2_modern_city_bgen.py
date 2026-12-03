#!/usr/bin/env python3
"""Wave-2 Building-Gen Generator — Kit 2: `modern-city-bgen-v1` (Cosmopolitan Modern Korea).

Authors 32 crisp 16px-grid modular architectural parts locked 100% to
`harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) and assembles
6 multi-topology L/XL downtown commercial & civic landmarks in `tiledata/modern-city/bgen-v1/`:
  1. `mc-bgen-atrium-department-store` (`canopy_annex`, XL 16x11)
  2. `mc-bgen-twin-skybridge-plaza`    (`skybridge_twin`, L 14x10)
  3. `mc-bgen-central-bank-arcade`     (`arcade_hall`, L 12x9)
  4. `mc-bgen-metropolitan-city-hall`  (`cruciform_portico`, L 13x10)
  5. `mc-bgen-terrace-culture-complex` (`terrace_acropolis`, L 13x10)
  6. `mc-bgen-grand-hotel-courtyard`   (`courtyard_u`, L 14x10)
"""
from __future__ import annotations

import json
import math
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
KIT_DIR = ROOT / "tiledata" / "modern-city" / "bgen-v1"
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


def hnoise(x: int, y: int, seed: int = 23) -> int:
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


def travertine_deck_px(cv: PartCanvas, x: int, y: int, shadow_n: bool = False, shadow_w: bool = False) -> RGBA:
    """Warm cream-travertine & architectural slate roof terrace slab with clean paver joints."""
    if shadow_n and y <= 4:
        return cv.c("pavement", 3 if y <= 3 else 4)
    if shadow_w and x <= 3:
        return cv.c("pavement", 3 if x == 3 else 4)
    jx = (x % 8 == 0)
    jy = (y % 8 == 0)
    n = hnoise(x, y, 37)
    if jx or jy:
        return cv.c("stone", 3)
    if (x % 8 == 1) and (y % 8 == 1):
        return cv.c("cream", 6)
    return cv.c("concrete", 6 if n % 6 == 0 else 5)


def east_limestone_return_px(cv: PartCanvas, x: int, y: int) -> RGBA:
    """Shaded 3/4 receding East cream-limestone/granite facade return (`x=13..15`)."""
    if x == 15:
        return cv.c("pavement", 1)
    if y % 8 == 0:
        return cv.c("stone", 2)
    return cv.c("stone", 3 if x == 13 else 2)


def paint_granite_plinth(cv: PartCanvas, x0: int, x1: int, y_top: int = 25, east_return: bool = False) -> None:
    """Grounded dark polished granite plinth (`y=25..31`, `botLum ~ 46 <= 95` and `> 24` for C6!)."""
    for x in range(x0, x1 + 1):
        sh = east_return and x >= 13
        j = (x % 8 == 4)
        cv.set(x, y_top, cv.c("cream", 3 if sh else 5))
        cv.set(x, y_top + 1, cv.c("pavement", 2 if sh else (2 if j else 3)))
        cv.set(x, y_top + 2, cv.c("pavement", 1 if sh else 2))
        cv.set(x, y_top + 3, cv.c("asphalt", 2 if sh else 3))
        cv.set(x, y_top + 4, cv.c("pavement", 1 if sh else 2))
        cv.set(x, y_top + 5, cv.c("pavement", 1))
        cv.set(x, y_top + 6, cv.c("asphalt", 1))


def civic_slate_px(cv: PartCanvas, x: int, y: int, seed: int = 51) -> RGBA:
    """Refined dark blue-slate & copper-cornice civic hip roof (`4px` staggered courses)."""
    if y == 0:
        return cv.c("tile", 1)
    if y == 1:
        return cv.c("teal", 4 if x % 4 != 0 else 3)  # verdigris copper ridge crest!
    if y == 2:
        return cv.c("teal", 3 if x % 2 == 0 else 2)
    if y >= 44:
        if y == 44:
            return cv.c("cream", 6 if x % 6 != 0 else 5)
        if y == 45:
            return cv.c("cream", 5)
        if y == 46:
            return cv.c("cream", 4 if x % 4 in (1, 2) else 2)  # classical dentil moulding
        return cv.c("stone", 2)
    course = (y - 3) // 4
    ry = (y - 3) % 4
    sx = (x + (course % 2) * 2) % 4
    hh = hnoise((x + (course % 2) * 2) // 4, course, seed)
    if ry == 0:
        return cv.c("tile", 1 if sx == 0 else 2)
    if ry == 1:
        return cv.c("tile", 2 if sx == 0 else (4 if hh % 6 == 0 else 3))
    if ry == 2:
        return cv.c("tile", 2 if sx == 0 else (4 if sx in (1, 2) else 3))
    return cv.c("tile", 3 if (sx in (1, 2) and hh % 3 != 0) else 2)


def paint_curtain_pane(cv: PartCanvas, x0: int, y0: int, x1: int, y1: int, warm_retail: bool = False) -> None:
    """Downtown structural glass curtain-wall bay with aluminum mullions & sky/boutique reflections."""
    mid_x = (x0 + x1) // 2
    mid_y = (y0 + y1) // 2
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (y0, y1):
                cv.set(x, y, cv.c("coolwhite", 4 if (x == x0 or y == y0) else 2))
            elif x == mid_x or y == mid_y:
                cv.set(x, y, cv.c("steel", 5 if x == mid_x else 4))
            elif warm_retail and y > mid_y:
                # Warm golden luxury retail / media display glow
                cv.set(x, y, cv.c("yellow", 5 if (x + y) % 4 == 0 else (4 if y < y1 - 2 else 3)))
            else:
                diag = (x - x0) + (y - y0)
                if diag in (3, 4):
                    cv.set(x, y, cv.c("glass", 6 if diag == 3 else 5))
                elif diag in (5, 9):
                    cv.set(x, y, cv.c("glass", 4))
                else:
                    cv.set(x, y, cv.c("glass", 3 if y < mid_y else 2))


def generate_parts(parts_dir: Path) -> list[dict[str, Any]]:
    R = load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, name: str, role: str, tw: int, th: int, **extra: Any) -> PartCanvas:
        d: dict[str, Any] = {"id": pid, "name": name, "file": f"{pid}.png", "role": role, "w": tw, "h": th}
        d.update(extra)
        defs.append(d)
        return PartCanvas(tw, th, R)

    # ==========================================================================
    # 1..10. ROOFTOP TRAVERTINE & LUSH GARDEN PLANTER `deck_9slice` (10 parts)
    # ==========================================================================
    def n_cop(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 4)
            cv.set(x, 0, cv.c("pavement", 1))
            cv.set(x, 1, cv.c("cream", 5 if j else 6))
            cv.set(x, 2, cv.c("cream", 3 if j else 4))

    def w_cop(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(0, y, cv.c("pavement", 1))
            cv.set(1, y, cv.c("cream", 5 if j else 6))
            cv.set(2, y, cv.c("cream", 3 if j else 4))

    def e_cop(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(10, y, cv.c("stone", 3))
            cv.set(11, y, cv.c("cream", 4 if j else 5))
            cv.set(12, y, cv.c("cream", 3))
            for rx in range(13, 16):
                cv.set(rx, y, east_limestone_return_px(cv, rx, y))

    def s_cop(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 3)
            cv.set(x, 10, cv.c("stone", 3))
            cv.set(x, 11, cv.c("cream", 6 if not j else 5))
            cv.set(x, 12, cv.c("yellow", 4))  # brushed brass cornice inlay!
            cv.set(x, 13, cv.c("cream", 4))
            cv.set(x, 14, cv.c("stone", 3))
            cv.set(x, 15, cv.c("stone", 2))

    # 1. mc_deck_nw
    cv = reg("mc_deck_nw", "루프탑 트래버틴 데크 북서", "deck_corner", 1, 1)
    for y in range(3, 16):
        for x in range(3, 16):
            cv.set(x, y, travertine_deck_px(cv, x, y, shadow_n=True, shadow_w=True))
    n_cop(cv, 0, 15)
    w_cop(cv, 0, 15)
    cv.set(0, 0, cv.c("pavement", 1))
    cv.set(1, 1, cv.c("cream", 6))
    cv.save(parts_dir, "mc_deck_nw")

    # 2. mc_deck_n
    cv = reg("mc_deck_n", "루프탑 트래버틴 데크 북측", "deck_edge", 1, 1)
    for y in range(3, 16):
        for x in range(16):
            cv.set(x, y, travertine_deck_px(cv, x, y, shadow_n=True))
    n_cop(cv, 0, 15)
    cv.save(parts_dir, "mc_deck_n")

    # 3. mc_deck_ne
    cv = reg("mc_deck_ne", "루프탑 트래버틴 데크 북동", "deck_corner", 1, 1)
    for y in range(3, 16):
        for x in range(10):
            cv.set(x, y, travertine_deck_px(cv, x, y, shadow_n=True))
    n_cop(cv, 0, 12)
    e_cop(cv, 2, 15)
    for y in range(0, 3):
        for rx in range(13, 16):
            if rx - 13 <= y:
                cv.set(rx, y, east_limestone_return_px(cv, rx, y))
    cv.save(parts_dir, "mc_deck_ne")

    # 4. mc_deck_w
    cv = reg("mc_deck_w", "루프탑 트래버틴 데크 서측", "deck_edge", 1, 1)
    for y in range(16):
        for x in range(3, 16):
            cv.set(x, y, travertine_deck_px(cv, x, y, shadow_w=True))
    w_cop(cv, 0, 15)
    cv.save(parts_dir, "mc_deck_w")

    # 5. mc_deck_c_a (calm travertine pavers)
    cv = reg("mc_deck_c_a", "루프탑 트래버틴 상판 A", "deck_fill", 1, 1)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, travertine_deck_px(cv, x, y))
    cv.save(parts_dir, "mc_deck_c_a")

    # 6. mc_deck_c_b (lush 3/4 rooftop garden planter box!)
    cv = reg("mc_deck_c_b", "루프탑 가든 조경 화단 상판 B", "deck_fill", 1, 1)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, travertine_deck_px(cv, x, y))
    # Cedar & limestone raised planter box (x=2..13, y=3..12) + manicured emerald hedge!
    cv.rect(2, 8, 13, 12, cv.c("cedar", 4))
    cv.hline(2, 13, 12, cv.c("wood", 2))
    for y in range(2, 10):
        for x in range(3, 13):
            if (x in (3, 12) and y in (2, 9)):
                continue
            d_top = (x - 3) + (y - 2)
            cv.set(x, y, cv.c("foliage", 6 if d_top <= 4 else (5 if y < 6 else (4 if y < 8 else 2))))
    cv.set(5, 4, cv.c("yellow", 5))
    cv.set(9, 5, cv.c("pink", 4))
    cv.save(parts_dir, "mc_deck_c_b")

    # 7. mc_deck_e
    cv = reg("mc_deck_e", "루프탑 트래버틴 데크 동측", "deck_edge", 1, 1)
    for y in range(16):
        for x in range(10):
            cv.set(x, y, travertine_deck_px(cv, x, y))
    e_cop(cv, 0, 15)
    cv.save(parts_dir, "mc_deck_e")

    # 8. mc_deck_sw
    cv = reg("mc_deck_sw", "루프탑 트래버틴 데크 남서", "deck_corner", 1, 1)
    for y in range(10):
        for x in range(3, 16):
            cv.set(x, y, travertine_deck_px(cv, x, y, shadow_w=True))
    w_cop(cv, 0, 15)
    s_cop(cv, 2, 15)
    cv.set(0, 15, cv.c("stone", 2))
    cv.set(1, 11, cv.c("cream", 6))
    cv.set(1, 12, cv.c("yellow", 4))
    cv.set(1, 13, cv.c("cream", 4))
    cv.set(1, 14, cv.c("stone", 3))
    cv.set(1, 15, cv.c("stone", 2))
    cv.save(parts_dir, "mc_deck_sw")

    # 9. mc_deck_s
    cv = reg("mc_deck_s", "루프탑 트래버틴 데크 남측 브라스 파라펫", "deck_edge", 1, 1)
    for y in range(10):
        for x in range(16):
            cv.set(x, y, travertine_deck_px(cv, x, y))
    s_cop(cv, 0, 15)
    cv.save(parts_dir, "mc_deck_s")

    # 10. mc_deck_se
    cv = reg("mc_deck_se", "루프탑 트래버틴 데크 남동", "deck_corner", 1, 1)
    for y in range(10):
        for x in range(10):
            cv.set(x, y, travertine_deck_px(cv, x, y))
    s_cop(cv, 0, 12)
    e_cop(cv, 0, 15)
    cv.set(12, 13, cv.c("cream", 4))
    cv.set(12, 14, cv.c("stone", 3))
    cv.set(12, 15, cv.c("stone", 2))
    cv.save(parts_dir, "mc_deck_se")

    # ==========================================================================
    # 11..16. 3/4 CIVIC SLATE-COPPER HIP ROOF (`hip_34`) & NEOCLASSICAL PEDIMENT
    # ==========================================================================
    # 11. mc_roof_civic_l
    cv = reg("mc_roof_civic_l", "시청·은행 청동슬레이트 우진각 좌측", "roof_left", 2, 3, projection="hip_34", minSideEavePx=24)
    for y in range(48):
        x_start = max(0, 13 - y)
        hip_x = int(round(31.0 * max(0.0, (44.0 - y) / 42.0)))
        for x in range(x_start, 32):
            if y >= 44:
                cv.set(x, y, civic_slate_px(cv, x, y))
            elif x == x_start:
                cv.set(x, y, cv.c("tile", 1))
            elif abs(x - hip_x) <= 1 and y >= 2:
                cv.set(x, y, cv.c("teal", 4 if x <= hip_x else 2))
            elif x < hip_x:
                ry_w = y % 4
                cv.set(x, y, cv.c("tile", 5 if ry_w in (1, 2) else 4))
            else:
                cv.set(x, y, civic_slate_px(cv, x, y, seed=31))
    cv.save(parts_dir, "mc_roof_civic_l")

    # 12. mc_roof_civic_mA
    cv = reg("mc_roof_civic_mA", "시청·은행 청동슬레이트 지붕 중앙 A", "roof_mid", 1, 3)
    for y in range(48):
        for x in range(16):
            cv.set(x, y, civic_slate_px(cv, x, y, seed=41))
    cv.save(parts_dir, "mc_roof_civic_mA")

    # 13. mc_roof_civic_mB (glazed atrium skylight strip!)
    cv = reg("mc_roof_civic_mB", "백화점·청사 아트리움 채광 지붕 중앙 B", "roof_mid", 1, 3)
    for y in range(48):
        for x in range(16):
            cv.set(x, y, civic_slate_px(cv, x, y, seed=59))
    cv.rect(2, 10, 13, 34, cv.c("cream", 5))
    for y in range(12, 33):
        for x in range(3, 13):
            if y % 6 == 0 or x == 8:
                cv.set(x, y, cv.c("steel", 5))
            else:
                cv.set(x, y, cv.c("glass", 5 if (x + y) % 5 == 0 else 4))
    cv.save(parts_dir, "mc_roof_civic_mB")

    # 14. mc_roof_civic_r
    cv = reg("mc_roof_civic_r", "시청·은행 청동슬레이트 우진각 우측", "roof_right", 2, 3, projection="hip_34", minSideEavePx=24)
    for y in range(48):
        x_end = min(31, 18 + y)
        hip_x = int(round(31.0 * min(1.0, max(0.0, (y - 2.0) / 42.0))))
        for x in range(0, x_end + 1):
            if y >= 44:
                cv.set(x, y, civic_slate_px(cv, x, y) if x < 29 else cv.c("stone", 2))
            elif x == x_end:
                cv.set(x, y, cv.c("tile", 0))
            elif abs(x - hip_x) <= 1 and y >= 2:
                cv.set(x, y, cv.c("teal", 3 if x < hip_x else 1))
            elif x > hip_x:
                ry_e = y % 4
                cv.set(x, y, cv.c("tile", 2 if ry_e in (1, 2) else 1))
            else:
                cv.set(x, y, civic_slate_px(cv, x, y, seed=67))
    cv.save(parts_dir, "mc_roof_civic_r")

    # 15. mc_gable_valley_4w
    cv = reg("mc_gable_valley_4w", "청동슬레이트 4칸 포티코 골연결", "gable_valley", 4, 2)
    cx_g = 31.5
    for x in range(2, 62):
        dx = abs(x - cx_g)
        y_val = 1 + int(round(dx * 0.65))
        for y in range(y_val, 32):
            if y == y_val:
                cv.set(x, y, cv.c("tile", 1))
            elif x in (31, 32):
                cv.set(x, y, cv.c("teal", 5 if x == 31 else 3))
            elif x < 31:
                d_c = (y + int(round(dx * 0.65))) % 4
                cv.set(x, y, cv.c("tile", 6 if d_c in (1, 2) else 5))
            else:
                d_c = (y + int(round(dx * 0.65))) % 4
                cv.set(x, y, cv.c("tile", 3 if d_c in (1, 2) else 2))
    cv.save(parts_dir, "mc_gable_valley_4w")

    # 16. mc_gable_pediment_4w (Neoclassical cream-limestone pediment + golden municipal crest!)
    cv = reg("mc_gable_pediment_4w", "신고전주의 라임스톤 4칸 박공 페디먼트", "gable_front", 4, 2)
    for x in range(2, 62):
        dx = abs(x - cx_g)
        y_rake = 2 + int(round(dx * 0.65))
        for y in range(0, 32):
            if y < y_rake:
                if x in (31, 32):
                    cv.set(x, y, cv.c("teal", 5 if x == 31 else 3))
                elif x < 31:
                    cv.set(x, y, cv.c("tile", 5 if (x + y) % 4 != 0 else 4))
                else:
                    cv.set(x, y, cv.c("tile", 2 if (x + y) % 4 != 0 else 1))
            elif y <= y_rake + 3:
                ry_r = y - y_rake
                cv.set(x, y, cv.c("cream", 6 if (ry_r == 0 and x < 32) else (5 if ry_r <= 1 else 3)))
            elif y >= 27:
                pass
            else:
                # Carved cream-limestone tympanum relief
                cv.set(x, y, cv.c("cream", 4 if x < 32 else 3))
    for y in range(27, 32):
        col_b = cv.c("cream", 6 if y == 27 else (5 if y == 28 else (4 if (y == 29 and y % 2 == 1) else 3)))
        cv.hline(0, 63, y, col_b)
    for dx_d in range(2, 62, 4):
        cv.rect(dx_d, 29, dx_d + 1, 30, cv.c("stone", 2))
    # Golden civic emblem medallion (center 31.5, 17.5)
    for y in range(12, 24):
        for x in range(25, 39):
            d = math.hypot(x - 31.5, y - 17.5)
            if 4.2 <= d <= 5.8:
                cv.set(x, y, cv.c("yellow", 5 if x < 32 else 3))
            elif d < 4.2:
                cv.set(x, y, cv.c("yellow", 5) if (abs(x - 31.5) <= 1.0 or abs(y - 17.5) <= 1.0) else cv.c("blue", 3))
    cv.save(parts_dir, "mc_gable_pediment_4w")

    # ==========================================================================
    # 17..24. MODERN CURTAIN-WALL, TRAVERTINE HOTEL & 1F GRANITE BAYS (`1x2`)
    # ==========================================================================
    # 17. mc_wall_curtain_mA (sapphire glass curtain-wall bay A)
    cv = reg("mc_wall_curtain_mA", "도심 사파이어 커튼월 외벽 A", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("coolwhite", 5 if y in (0, 29) else 3))
            else:
                cv.set(x, y, cv.c("steel", 5 if x == 0 else 4))
    paint_curtain_pane(cv, 1, 3, 14, 28, warm_retail=False)
    cv.save(parts_dir, "mc_wall_curtain_mA")

    # 18. mc_wall_curtain_mB (luminous golden boutique / media curtain-wall bay B)
    cv = reg("mc_wall_curtain_mB", "도심 미디어·쇼윈도 커튼월 외벽 B", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("coolwhite", 5 if y in (0, 29) else 3))
            else:
                cv.set(x, y, cv.c("steel", 5 if x == 0 else 4))
    paint_curtain_pane(cv, 1, 3, 14, 28, warm_retail=True)
    cv.save(parts_dir, "mc_wall_curtain_mB")

    # 19. mc_wall_stone_mA (luxury cream-travertine & brass-arched hotel/dept-store bay A)
    cv = reg("mc_wall_stone_mA", "크림 트래버틴·브라스 아치 외벽 A", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                j = ((y % 6 == 0) or ((x + (y // 6) * 4) % 8 == 0))
                cv.set(x, y, cv.c("cream", 4 if j else 5))
    # Tall brass-framed arched window (x=3..12, y=5..26)
    for y in range(5, 27):
        for x in range(3, 13):
            if y == 5 and x in (3, 12):
                continue
            if x in (3, 12) or y in (5, 26) or x == 8 or y == 15:
                cv.set(x, y, cv.c("yellow", 4 if x <= 8 else 3))
            else:
                cv.set(x, y, cv.c("glass", 5 if (x + y) in (12, 13) else 3))
    cv.save(parts_dir, "mc_wall_stone_mA")

    # 20. mc_wall_stone_mB (cream-travertine hotel bay B with brass Juliet balcony & warm glow!)
    cv = reg("mc_wall_stone_mB", "크림 트래버틴 줄리엣 발코니 외벽 B", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                j = ((y % 6 == 0) or ((x + (y // 6) * 4) % 8 == 0))
                cv.set(x, y, cv.c("cream", 4 if j else 5))
    for y in range(5, 26):
        for x in range(3, 13):
            if x in (3, 12) or y == 5:
                cv.set(x, y, cv.c("yellow", 4))
            elif y >= 17:
                cv.set(x, y, cv.c("yellow", 5 if (x + y) % 3 == 0 else 4))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) == 12 else 2))
    # Wrought-brass Juliet railing + planter box (y=21..27)
    cv.hline(2, 13, 21, cv.c("yellow", 5))
    for bx in range(3, 13, 2):
        cv.vline(bx, 22, 25, cv.c("yellow", 3))
    cv.hline(2, 13, 26, cv.c("cream", 6))
    cv.hline(2, 13, 27, cv.c("stone", 3))
    cv.save(parts_dir, "mc_wall_stone_mB")

    # 21. mc_wall_upper_r (3/4 shaded East limestone/curtain corner return)
    cv = reg("mc_wall_upper_r", "상층 우측 3/4 트래버틴 모서리 외벽", "wall_right", 1, 2)
    for y in range(32):
        for x in range(16):
            if x >= 13:
                cv.set(x, y, east_limestone_return_px(cv, x, y))
            elif x == 12:
                cv.set(x, y, cv.c("cream", 6 if y % 6 != 0 else 4))
            elif y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                cv.set(x, y, cv.c("cream", 5))
    paint_curtain_pane(cv, 2, 4, 10, 27, warm_retail=False)
    cv.save(parts_dir, "mc_wall_upper_r")

    # 22. mc_wall_1f_mA (1F luxury boutique showcase window + dark granite plinth)
    cv = reg("mc_wall_1f_mA", "1층 명품 쇼윈도·화강암 기단 외벽 A", "wall_mid", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            cv.set(x, y, cv.c("cream", 6 if y == 0 else (4 if y == 1 else 5)))
    # Brass awning canopy (y=3..6) + illuminated boutique display window (y=7..23)
    cv.hline(1, 14, 3, cv.c("yellow", 5))
    for y in range(4, 7):
        for x in range(1, 15):
            cv.set(x, y, cv.c("navy", 3 if (x // 2) % 2 == 0 else 4))
    for y in range(7, 24):
        for x in range(2, 14):
            if x in (2, 13) or y == 23:
                cv.set(x, y, cv.c("yellow", 4))
            elif y >= 15 and x in (6, 7, 9, 10):
                cv.set(x, y, cv.c("cream", 6))  # boutique mannequin/display silhouette
            else:
                cv.set(x, y, cv.c("yellow", 5) if y >= 18 else cv.c("glass", 4 if (x + y) == 13 else 3))
    paint_granite_plinth(cv, 0, 15, y_top=25, east_return=False)
    cv.save(parts_dir, "mc_wall_1f_mA")

    # 23. mc_wall_1f_mB (1F rusticated granite bank/civic ashlar wall)
    cv = reg("mc_wall_1f_mB", "1층 화강암 석축·청동창 접지 외벽 B", "wall_mid", 1, 2, grounded=True)
    for y in range(25):
        ry = y % 5
        for x in range(16):
            j = ((x + (y // 5) * 4) % 8 == 0)
            if y <= 1:
                cv.set(x, y, cv.c("cream", 6 if y == 0 else 4))
            elif ry == 4 or j:
                cv.set(x, y, cv.c("stone", 3))
            else:
                cv.set(x, y, cv.c("cream", 5 if ry == 0 else 4))
    cv.rect(4, 6, 11, 20, cv.c("glass", 2))
    cv.frame_col = cv.c("yellow", 3)
    cv.hline(3, 12, 5, cv.c("cream", 6))
    cv.vline(7, 6, 20, cv.c("yellow", 3))
    cv.hline(4, 11, 13, cv.c("yellow", 3))
    cv.hline(3, 12, 21, cv.c("cream", 6))
    paint_granite_plinth(cv, 0, 15, y_top=25, east_return=False)
    cv.save(parts_dir, "mc_wall_1f_mB")

    # 24. mc_wall_1f_r (1F shaded East granite corner return)
    cv = reg("mc_wall_1f_r", "1층 우측 3/4 화강암 접지 모서리 외벽", "wall_right", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            if x >= 13:
                cv.set(x, y, east_limestone_return_px(cv, x, y))
            elif x == 12:
                cv.set(x, y, cv.c("cream", 6))
            else:
                cv.set(x, y, cv.c("cream", 5 if y % 5 != 4 else 3))
    cv.rect(3, 6, 9, 20, cv.c("glass", 3))
    cv.vline(6, 6, 20, cv.c("yellow", 4))
    paint_granite_plinth(cv, 0, 15, y_top=25, east_return=True)
    cv.save(parts_dir, "mc_wall_1f_r")

    # ==========================================================================
    # 25..26. MONUMENTAL PORTALS (`6x3` Brass Revolving Lobby & `4x3` Civic Atrium)
    # ==========================================================================
    # 25. mc_portal_revolving_lobby (6x3 = 96x48px, canopy_portal, grounded=True)
    cv = reg("mc_portal_revolving_lobby", "백화점·호텔 6칸 골드 브라스 회전문 로비", "canopy_portal", 6, 3, grounded=True)
    for y in range(48):
        for x in range(96):
            cv.set(x, y, cv.c("cream", 5 if y % 6 != 0 else 4))
    # Navy & gold-brass signboard entablature band (x=4..91, y=2..12) + Mode-1 Golden Crown Emblem
    cv.rect(4, 2, 91, 12, cv.c("navy", 1))
    cv.hline(4, 91, 2, cv.c("yellow", 5))
    cv.hline(4, 91, 12, cv.c("yellow", 4))
    # 5-point golden crown/star emblem at center (x=44..51, y=4..10)
    cv.rect(44, 8, 51, 10, cv.c("yellow", 5))
    for px_c, py_c in ((44, 5), (47, 4), (48, 4), (51, 5)):
        cv.vline(px_c, py_c, 8, cv.c("yellow", 5))
    cv.set(46, 7, cv.c("yellow", 4)); cv.set(49, 7, cv.c("yellow", 4))
    # Flanking 2-storey luxury showcase windows (x=6..28 and x=67..89, y=15..40)
    paint_curtain_pane(cv, 6, 15, 28, 40, warm_retail=True)
    paint_curtain_pane(cv, 67, 15, 89, 40, warm_retail=True)
    # Central 2-storey gold-brass revolving drum & chandelier lobby (x=31..64, y=14..45)
    cv.rect(31, 14, 64, 45, cv.c("yellow", 3))
    cv.hline(31, 64, 14, cv.c("yellow", 5))
    for y in range(16, 45):
        for x in range(33, 63):
            if y < 25:
                # Grand atrium chandelier glow above transom
                d_ch = math.hypot(x - 47.5, (y - 20.0) * 1.4)
                cv.set(x, y, cv.c("yellow", 5 if d_ch < 4.5 else (4 if d_ch < 8.0 else 2)) if d_ch < 8.5 else cv.c("glass", 3))
            elif y == 25:
                cv.set(x, y, cv.c("yellow", 5))
            else:
                # Cylindrical brass revolving door drum (x=37..58)
                if x in (37, 47, 48, 58):
                    cv.set(x, y, cv.c("yellow", 5 if x in (37, 47) else 3))
                elif 38 <= x <= 57:
                    cv.set(x, y, cv.c("glass", 5 if (x + y) % 7 == 0 else 4) if y < 38 else cv.c("orange", 4))
                else:
                    cv.set(x, y, cv.c("glass", 3))
    paint_granite_plinth(cv, 0, 31, y_top=41, east_return=False)
    paint_granite_plinth(cv, 64, 95, y_top=41, east_return=False)
    cv.rect(32, 44, 63, 45, cv.c("yellow", 4))  # brass threshold welcome plate
    cv.rect(32, 46, 63, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "mc_portal_revolving_lobby")

    # 26. mc_portal_civic_atrium (4x3 = 64x48px, grand_portal, grounded=True)
    cv = reg("mc_portal_civic_atrium", "시청·중앙은행·시네마 4칸 대포털", "grand_portal", 4, 3, grounded=True)
    for y in range(48):
        for x in range(64):
            cv.set(x, y, cv.c("cream", 5 if y % 6 != 0 else 4))
    # Civic stone & sapphire signboard frieze (x=4..59, y=3..12)
    cv.rect(4, 3, 59, 12, cv.c("blue", 1))
    cv.hline(4, 59, 3, cv.c("cream", 6))
    cv.hline(4, 59, 12, cv.c("yellow", 4))
    # Fluted granite pilasters at x=6..11 and x=52..57 (y=14..42)
    for px0 in (6, 52):
        for y in range(14, 42):
            for lx in range(6):
                cv.set(px0 + lx, y, cv.c("cream", 6 if lx in (0, 2) else (4 if lx in (1, 3) else 3)))
        cv.hline(px0 - 1, px0 + 6, 14, cv.c("cream", 6))
    # Grand glazed civic/cinema double doors (x=14..49, y=15..45)
    cv.rect(14, 15, 49, 45, cv.c("steel", 2))
    for y in range(17, 45):
        for x in range(16, 48):
            if x in (31, 32) or y == 27:
                cv.set(x, y, cv.c("yellow", 4))
            elif 22 <= x <= 41 and y >= 28:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 5 == 0 else 3))
            else:
                cv.set(x, y, cv.c("glass", 5 if (x + y) in (36, 37) else 2))
    paint_granite_plinth(cv, 0, 14, y_top=41, east_return=False)
    paint_granite_plinth(cv, 49, 63, y_top=41, east_return=False)
    cv.rect(15, 44, 48, 45, cv.c("cream", 4))
    cv.rect(15, 46, 48, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "mc_portal_civic_atrium")

    # ==========================================================================
    # 27..32. PLAZA PORCH, GRANITE COLUMN, ESCALATOR STAIR, SKYBRIDGE, ARCADE & CUPOLA
    # ==========================================================================
    # 27. mc_porch_plaza_m (1x2 = 16x32px, porch_mid, grounded=True)
    cv = reg("mc_porch_plaza_m", "크림 화강암·브라스 플라자 데크", "porch_mid", 1, 2, grounded=True)
    for y in range(24):
        for x in range(16):
            if y in (20, 21):
                cv.set(x, y, cv.c("yellow", 4 if y == 20 else 3))  # brass trim inlay!
            elif y in (22, 23):
                cv.set(x, y, cv.c("cream", 6 if y == 22 else 5))
            elif x == 8 or y % 8 == 4:
                cv.set(x, y, cv.c("stone", 4))
            else:
                cv.set(x, y, cv.c("cream", 5 if (x + y) % 6 != 0 else 6))
    paint_granite_plinth(cv, 0, 15, y_top=25, east_return=False)
    cv.hline(0, 15, 24, cv.c("stone", 3))
    cv.save(parts_dir, "mc_porch_plaza_m")

    # 28. mc_col_granite_4h (1x4 = 16x64px, porch_column, minShaftPx=46 — P10 & C5!)
    cv = reg("mc_col_granite_4h", "전경 무절단 화강암·브라스 통기둥 4칸", "porch_column", 1, 4, minShaftPx=46)
    for y in range(0, 56):
        if y <= 3:
            # Classical brass & limestone Corinthian/Doric capital
            cv.hline(2, 13, y, cv.c("yellow", 5 if y == 1 else 4) if y in (1, 2) else cv.c("cream", 6))
        elif y >= 48:
            # Moulded granite pedestal base resting on plaza deck
            cv.hline(3, 12, y, cv.c("cream", 6 if y == 48 else 4) if y < 52 else cv.c("pavement", 2))
            cv.set(12, y, cv.c("pavement", 1))
        else:
            # Fluted cream-limestone cylindrical shaft
            cv.set(4, y, cv.c("stone", 3))
            cv.set(5, y, cv.c("cream", 6))
            cv.set(6, y, cv.c("cream", 5))
            cv.set(7, y, cv.c("stone", 4))
            cv.set(8, y, cv.c("cream", 5))
            cv.set(9, y, cv.c("cream", 4))
            cv.set(10, y, cv.c("stone", 3))
            cv.set(11, y, cv.c("pavement", 2))
    cv.save(parts_dir, "mc_col_granite_4h")

    # 29. mc_stair_escalator_4w (4x2 = 64x32px, terrace_stair, grounded=True — C6 Stair Overbite!)
    cv = reg("mc_stair_escalator_4w", "화강암·유리난간 광폭 오버바이트 대계단", "terrace_stair", 4, 2, grounded=True)
    for y in range(8, 32):
        step_idx = (y - 8) // 6
        sy = (y - 8) % 6
        for x in range(64):
            if x <= 5 or x >= 58:
                is_l = x <= 5
                if y >= 30:
                    cv.set(x, y, cv.c("pavement", 1))
                elif sy == 0 and y <= 14:
                    cv.set(x, y, cv.c("cream", 6 if is_l else 5))
                else:
                    cv.set(x, y, cv.c("cream", 5 if is_l else 4))
                continue
            # Central brushed-steel & glass escalator/handrail divider (x=30..33)
            if 30 <= x <= 33:
                if y >= 30:
                    cv.set(x, y, cv.c("pavement", 1))
                elif x in (30, 33):
                    cv.set(x, y, cv.c("steel", 6 if x == 30 else 4))
                else:
                    cv.set(x, y, cv.c("glass", 5 if y % 3 != 0 else 4))
                continue
            if step_idx < 3:
                if sy == 0:
                    cv.set(x, y, cv.c("cream", 6))
                elif sy in (1, 2, 3):
                    cv.set(x, y, cv.c("cream", 5 if sy <= 2 else 4))
                elif sy == 4:
                    cv.set(x, y, cv.c("stone", 3))
                else:
                    cv.set(x, y, cv.c("stone", 2))
            else:
                if sy == 0:
                    cv.set(x, y, cv.c("cream", 6))
                elif sy in (1, 2):
                    cv.set(x, y, cv.c("cream", 4))
                elif sy == 3:
                    cv.set(x, y, cv.c("stone", 2))
                else:
                    cv.set(x, y, cv.c("pavement", 1))
    cv.save(parts_dir, "mc_stair_escalator_4w")

    # 30. mc_skybridge_media_2f (4x3 = 64x48px, skybridge — P6 open street below!)
    cv = reg("mc_skybridge_media_2f", "2층 통유리 미디어 스카이브리지", "skybridge", 4, 3)
    for y in range(0, 8):
        for x in range(64):
            if y == 0:
                cv.set(x, y, cv.c("pavement", 1))
            elif y in (1, 2):
                cv.set(x, y, cv.c("coolwhite", 5))
            elif y in (3, 4, 5):
                cv.set(x, y, cv.c("concrete", 5))
            else:
                cv.set(x, y, cv.c("yellow", 4) if y == 6 else cv.c("steel", 4))
    for y in range(8, 30):
        for x in range(64):
            if y in (8, 28, 29) or x % 16 == 0:
                cv.set(x, y, cv.c("coolwhite", 5 if y == 8 else 3))
            elif y >= 24:
                cv.set(x, y, cv.c("cream", 5))  # illuminated skybridge floor
            else:
                diag = (x % 16) + (y - 9)
                cv.set(x, y, cv.c("glass", 6 if diag in (5, 6) else (4 if diag in (7, 13) else 3)))
    for y in range(30, 34):
        cv.hline(0, 63, y, cv.c("steel", 3 if y == 30 else 2))
    for step in range(5):
        cv.hline(0, 4 - step, 34 + step, cv.c("steel", 3))
        cv.hline(59 + step, 63, 34 + step, cv.c("steel", 3))
    cv.save(parts_dir, "mc_skybridge_media_2f")

    # 31. mc_arcade_granite_4w (4x2 = 64x32px, arcade_bay, grounded=True — 3/4 interior marble floor & counter!)
    cv = reg("mc_arcade_granite_4w", "1층 화강암 열주 아케이드 4칸", "arcade_bay", 4, 2, grounded=True)
    for y in range(32):
        for x in range(64):
            cv.set(x, y, cv.c("cream", 5 if y % 5 != 0 else 4))
    # Twin classical rounded arches at x=7..28 and x=35..56 (y=5..31) exposing 3/4 interior!
    for ax0, ax1 in ((7, 28), (35, 56)):
        acx = (ax0 + ax1) * 0.5
        for y in range(5, 32):
            for x in range(ax0, ax1 + 1):
                if y < 12 and math.hypot(x - acx, (y - 12) * 1.45) > 10.8:
                    # Carved cream keystone & arch voussoirs
                    if abs(x - acx) <= 1.5 and y >= 4:
                        cv.set(x, y, cv.c("cream", 6))
                    continue
                if y <= 14:
                    # Recessed arcade vault shadow
                    cv.set(x, y, cv.c("pavement", 1 if y <= 9 else 2))
                elif y <= 22:
                    # 3/4 top-down brass & mahogany teller/boutique counter top!
                    if ax0 + 3 <= x <= ax1 - 3 and 17 <= y <= 21:
                        cv.set(x, y, cv.c("yellow", 5) if y in (17, 18) else cv.c("wood", 4))
                    else:
                        cv.set(x, y, cv.c("glass", 3))
                elif y <= 29:
                    # Receding 3/4 checkered marble arcade floor!
                    chk = ((x // 4) + (y // 3)) % 2 == 0
                    cv.set(x, y, cv.c("cream", 4) if chk else cv.c("stone", 3))
                else:
                    cv.set(x, y, cv.c("pavement", 1))
    # Anchor granite pier plinths at x=0..6, 29..34, 57..63 (`botLum ~ 45 <= 95`)
    paint_granite_plinth(cv, 0, 6, y_top=25, east_return=False)
    paint_granite_plinth(cv, 29, 34, y_top=25, east_return=False)
    paint_granite_plinth(cv, 57, 63, y_top=25, east_return=True)
    cv.save(parts_dir, "mc_arcade_granite_4w")

    # 32. mc_crown_civic_cupola (4x3 = 64x48px, crown, projection="pavilion_34", minSideEavePx=12)
    cv = reg("mc_crown_civic_cupola", "3/4 청동·라임스톤 시계 큐폴라 크라운", "crown", 4, 3, projection="pavilion_34", minSideEavePx=12)
    cv.vline(31, 0, 4, cv.c("yellow", 5))
    cv.vline(32, 1, 4, cv.c("yellow", 3))
    # Verdigris-copper 3/4 pavilion dome/mansard roof (x=4..59 -> w_roof=56px, vertical side eaves y=12..27 -> 16px!)
    for y in range(4, 28):
        half_w = min(28, 4 + int(round((y - 4) * 3.0)))
        xl, xr = 32 - half_w, 31 + half_w
        hip_l = 28 - int(round((y - 4) * 0.9))
        hip_r = 35 + int(round((y - 4) * 0.9))
        for x in range(xl, xr + 1):
            if y >= 25:
                cv.set(x, y, cv.c("cream", 6 if y == 25 else 4))
            elif x in (xl, xr):
                cv.set(x, y, cv.c("teal", 1))
            elif x < hip_l:
                cv.set(x, y, cv.c("teal", 5 if y % 3 != 0 else 4))
            elif x > hip_r:
                cv.set(x, y, cv.c("teal", 2 if y % 3 != 0 else 1))
            else:
                cv.set(x, y, cv.c("teal", 4 if (x + y) % 4 != 0 else 3))
    # Cream-limestone & brass lantern shaft (x=12..51 -> w_shaft=40px, overhang=16px >= 8px!)
    for y in range(28, 48):
        for x in range(12, 52):
            if x >= 49:
                cv.set(x, y, cv.c("stone", 2))
            elif x in (12, 13, 47, 48) or y in (28, 46, 47):
                cv.set(x, y, cv.c("cream", 6 if x <= 13 or y == 46 else 4))
            else:
                cv.set(x, y, cv.c("cream", 5))
    # Golden-rimmed municipal clock & flanking arched louvers
    for lx0 in (16, 42):
        cv.rect(lx0, 32, lx0 + 3, 42, cv.c("glass", 3))
    for y in range(30, 45):
        for x in range(23, 39):
            d = math.hypot(x - 30.5, y - 37.5)
            if 5.2 <= d <= 6.8:
                cv.set(x, y, cv.c("yellow", 4))
            elif d < 5.2:
                cv.set(x, y, cv.c("white", 6))
    cv.vline(30, 33, 38, cv.c("navy", 1))
    cv.hline(30, 34, 38, cv.c("navy", 1))
    cv.save(parts_dir, "mc_crown_civic_cupola")

    return defs


def build_kit_spec(parts: list[dict[str, Any]]) -> dict[str, Any]:
    garden_deck = {
        "nw": "mc_deck_nw",
        "n": ["mc_deck_n"],
        "ne": "mc_deck_ne",
        "w_edge": ["mc_deck_w"],
        "center": ["mc_deck_c_a", "mc_deck_c_b"],
        "e_edge": ["mc_deck_e"],
        "sw": "mc_deck_sw",
        "s": ["mc_deck_s"],
        "se": "mc_deck_se",
    }
    clean_deck = {**garden_deck, "center": ["mc_deck_c_a"]}

    compounds: list[dict[str, Any]] = [
        # 1. mc-bgen-atrium-department-store (canopy_annex, XL 16x12 = 192 cells)
        {
            "id": "mc-bgen-atrium-department-store",
            "name": "도심 플래그십 백화점 본관",
            "topology": "canopy_annex",
            "tier": "xlarge",
            "w": 16,
            "h": 12,
            "door": {"dx": 7, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 6, "w": 4, "h": 1},
            "labels": {
                "ko": "중앙백화점",
                "en": "DEPT. STORE",
                "ja": "中央百貨店",
                "zh": "中央百货",
            },
            "tags": ["modern-city", "department-store", "commercial", "atrium", "rooftop-garden"],
            "description": "2층고 골드 브라스 회전문 아트리움 로비와 무절단 화강암 드롭오프 캐노피 통기둥, 조경 화단 루프탑 가든 평옥상을 갖춘 도심 플래그십 백화점 본관",
            "stamps": [
                # 16x3 Rooftop Garden 9-Slice Deck (y=1..3 — exposes full center row of lush garden planters!) + skylight cupola (y=0..2)
                {"macro": "deck_9slice", "x": 0, "y": 1, "w": 16, "h": 3, **garden_deck},
                {"part": "mc_crown_civic_cupola", "x": 6, "y": 0},
                # 2F luxury travertine + media showcase walls (y=4..5)
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 16,
                    "left": "mc_wall_stone_mA",
                    "mids": ["mc_wall_curtain_mB", "mc_wall_stone_mB", "mc_wall_curtain_mA"],
                    "right": "mc_wall_upper_r",
                },
                # 1F Luxury Boutique Display Windows on flanks (x=0..4 and x=11..15, y=6..7)
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_mA",
                },
                {
                    "macro": "wall_span", "x": 11, "y": 6, "w": 5,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
                # Projecting Drop-off Canopy Roof (x=5..10, y=4..5) + 6x3 Brass Revolving Lobby (y=6..8)
                {"macro": "deck_9slice", "x": 5, "y": 4, "w": 6, "h": 2, **clean_deck},
                {"part": "mc_portal_revolving_lobby", "x": 5, "y": 6},
                # Walkable Plaza Drop-off Deck (y=9..10) + Overbite Escalator/Grand Stair (y=10..11)
                {
                    "macro": "porch_span", "x": 5, "y": 9, "w": 6,
                    "left": "mc_porch_plaza_m",
                    "mids": ["mc_porch_plaza_m"],
                    "right": "mc_porch_plaza_m",
                    "stairPart": "mc_stair_escalator_4w", "stairDx": 1, "stairDy": 1,
                },
                # Unbroken 4-tile granite & brass columns connecting canopy soffit (y=5) to plaza deck (y=9)!
                {"part": "mc_col_granite_4h", "x": 5, "y": 6},
                {"part": "mc_col_granite_4h", "x": 10, "y": 6},
            ],
        },
        # 2. mc-bgen-twin-skybridge-plaza (skybridge_twin, L 14x10 = 140 cells)
        {
            "id": "mc-bgen-twin-skybridge-plaza",
            "name": "역세권 트윈 미디어 타워",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 0, "dy": 7, "w": 4, "h": 1},
            "labels": {
                "ko": "미디어타워",
                "en": "MEDIA PLAZA",
                "ja": "メディア館",
                "zh": "传媒双塔",
            },
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["modern-city", "office", "media-tower", "skybridge", "plaza"],
            "description": "1층 보행 스트리트 광장을 관통시키고 상층 통유리 미디어 스카이브리지로 연결한 역세권 트윈 미디어 타워",
            "stamps": [
                # West 5-storey Media Tower (x=0..4, y=0..9 — clean unbroken parapet & 2-tile steps!)
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 5, "h": 2, **clean_deck},
                {
                    "macro": "wall_span", "x": 0, "y": 2, "w": 5,
                    "left": "mc_wall_curtain_mA",
                    "mids": ["mc_wall_curtain_mB", "mc_wall_curtain_mA"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                    "left": "mc_wall_curtain_mB",
                    "mids": ["mc_wall_curtain_mA", "mc_wall_curtain_mB"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                    "left": "mc_wall_curtain_mA",
                    "mids": ["mc_wall_curtain_mB", "mc_wall_curtain_mA"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
                {"part": "mc_portal_civic_atrium", "x": 0, "y": 7},
                # East Stepped Retail/Gallery Tower + 3-row Rooftop Garden Deck + 1F Granite Arcade (x=9..13, y=1..9)
                {"macro": "deck_9slice", "x": 9, "y": 1, "w": 5, "h": 3, **garden_deck},
                {
                    "macro": "wall_span", "x": 9, "y": 4, "w": 5,
                    "left": "mc_wall_curtain_mA",
                    "mids": ["mc_wall_curtain_mB", "mc_wall_curtain_mA"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 9, "y": 6, "w": 5,
                    "left": "mc_wall_curtain_mB",
                    "mids": ["mc_wall_curtain_mA", "mc_wall_curtain_mB"],
                    "right": "mc_wall_upper_r",
                },
                {"part": "mc_arcade_granite_4w", "x": 9, "y": 8},
                {"part": "mc_wall_1f_r", "x": 13, "y": 8},
                # 2F Glass Media Skybridge spanning central pedestrian street (x=5..8, y=4..6)
                {"part": "mc_skybridge_media_2f", "x": 5, "y": 4},
            ],
        },
        # 3. mc-bgen-central-bank-arcade (arcade_hall, L 12x9 = 108 cells)
        {
            "id": "mc-bgen-central-bank-arcade",
            "name": "중앙은행·주상복합 석조 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 5, "w": 4, "h": 1},
            "labels": {
                "ko": "중앙은행",
                "en": "CENTRAL BANK",
                "ja": "中央銀行",
                "zh": "中央银行",
            },
            "passableCells": [
                [0, 8], [1, 8], [2, 8], [3, 8],
                [8, 8], [9, 8], [10, 8], [11, 8],
            ],
            "tags": ["modern-city", "bank", "arcade", "financial", "granite"],
            "description": "1층 화강암 3/4 열주 아케이드 회랑과 중앙 신고전주의 페디먼트 대포털, 상층 커튼월·청동 지붕을 결합한 중앙은행 본점",
            "stamps": [
                {
                    "macro": "ridge_span", "x": 0, "y": 1, "w": 12,
                    "left": "mc_roof_civic_l",
                    "mids": ["mc_roof_civic_mA", "mc_roof_civic_mB", "mc_roof_civic_mA"],
                    "right": "mc_roof_civic_r",
                },
                {"part": "mc_gable_valley_4w", "x": 4, "y": 1},
                {"part": "mc_crown_civic_cupola", "x": 4, "y": 0},
                {"part": "mc_gable_pediment_4w", "x": 4, "y": 2},
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 12,
                    "left": "mc_wall_stone_mA",
                    "mids": ["mc_wall_curtain_mA", "mc_wall_stone_mA"],
                    "right": "mc_wall_upper_r",
                },
                {"part": "mc_arcade_granite_4w", "x": 0, "y": 6},
                {"part": "mc_arcade_granite_4w", "x": 8, "y": 6},
                {"part": "mc_portal_civic_atrium", "x": 4, "y": 5},
            ],
        },
        # 4. mc-bgen-metropolitan-city-hall (cruciform_portico, L 13x10 = 130 cells)
        {
            "id": "mc-bgen-metropolitan-city-hall",
            "name": "광역시청 시민광장 청사",
            "topology": "cruciform_portico",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 4, "h": 1},
            "labels": {
                "ko": "광역시청",
                "en": "CITY HALL",
                "ja": "広域市庁",
                "zh": "广域市政厅",
            },
            "tags": ["modern-city", "city-hall", "civic", "portico", "cupola"],
            "description": "청동 시계 큐폴라와 중앙 돌출 신고전주의 포티코, 무절단 화강암 통기둥과 전면 광폭 대계단을 갖춘 광역시청 시민청사",
            "stamps": [
                {
                    "macro": "ridge_span", "x": 0, "y": 1, "w": 13,
                    "left": "mc_roof_civic_l",
                    "mids": ["mc_roof_civic_mA", "mc_roof_civic_mB", "mc_roof_civic_mA"],
                    "right": "mc_roof_civic_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 13,
                    "left": "mc_wall_curtain_mA",
                    "mids": ["mc_wall_curtain_mA", "mc_wall_stone_mA"],
                    "right": "mc_wall_upper_r",
                },
                {"part": "mc_arcade_granite_4w", "x": 0, "y": 6},
                {
                    "macro": "wall_span", "x": 8, "y": 6, "w": 5,
                    "left": "mc_wall_1f_mB",
                    "mids": ["mc_wall_1f_mB"],
                    "right": "mc_wall_1f_r",
                },
                # Projecting Central Civic Portico (x=4..7)
                {"part": "mc_gable_valley_4w", "x": 4, "y": 1},
                {"part": "mc_crown_civic_cupola", "x": 4, "y": 0},
                {"part": "mc_gable_pediment_4w", "x": 4, "y": 2},
                {"part": "mc_portal_civic_atrium", "x": 4, "y": 4},
                {
                    "macro": "porch_span", "x": 4, "y": 7, "w": 4,
                    "left": "mc_porch_plaza_m",
                    "mids": ["mc_porch_plaza_m"],
                    "right": "mc_porch_plaza_m",
                    "stairPart": "mc_stair_escalator_4w", "stairDx": 0, "stairDy": 1,
                },
                # Unbroken foreground granite columns from pediment soffit (y=3) down onto portico plaza (y=7)!
                {"part": "mc_col_granite_4h", "x": 4, "y": 4},
                {"part": "mc_col_granite_4h", "x": 7, "y": 4},
            ],
        },
        # 5. mc-bgen-terrace-culture-complex (terrace_acropolis, L 13x11 = 143 cells — full uncropped 2-tile storeys!)
        {
            "id": "mc-bgen-terrace-culture-complex",
            "name": "도심 테라스 복합문화센터·시네마",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 11,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 4, "h": 1},
            "labels": {
                "ko": "문화시네마",
                "en": "ARTS CINEMA",
                "ja": "文化シネマ",
                "zh": "文化影城",
            },
            "tags": ["modern-city", "cinema", "culture-center", "terrace", "escalator"],
            "description": "계단식 루프탑 가든 테라스 데크와 전면 중앙 야외 에스컬레이터·대계단으로 오르는 도심 복합문화센터·아트시네마",
            "stamps": [
                # Upper Cinema & Exhibition Hall + 3-row Rooftop Garden Deck (x=1..11, y=0..6)
                {"macro": "deck_9slice", "x": 1, "y": 0, "w": 11, "h": 3, **garden_deck},
                {
                    "macro": "wall_span", "x": 1, "y": 3, "w": 11,
                    "left": "mc_wall_curtain_mB",
                    "mids": ["mc_wall_curtain_mA", "mc_wall_curtain_mB"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 1, "y": 5, "w": 11,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
                {"part": "mc_portal_civic_atrium", "x": 4, "y": 4},
                # Central Terrace Plaza (x=3..8, y=7..8) + Overbite Escalator Grand Stair (x=4, y=8..9)
                {
                    "macro": "porch_span", "x": 3, "y": 7, "w": 6,
                    "left": "mc_porch_plaza_m",
                    "mids": ["mc_porch_plaza_m"],
                    "right": "mc_porch_plaza_m",
                    "stairPart": "mc_stair_escalator_4w", "stairDx": 1, "stairDy": 1,
                },
                # Stepped Left & Right Rooftop-Garden Café Terraces (x=0..2 and x=9..12, y=6..10)
                {"macro": "deck_9slice", "x": 0, "y": 6, "w": 3, "h": 3, **garden_deck},
                {
                    "macro": "wall_span", "x": 0, "y": 9, "w": 3,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
                {"macro": "deck_9slice", "x": 9, "y": 6, "w": 4, "h": 3, **garden_deck},
                {
                    "macro": "wall_span", "x": 9, "y": 9, "w": 4,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
            ],
        },
        # 6. mc-bgen-grand-hotel-courtyard (courtyard_u, L 14x10 = 140 cells)
        {
            "id": "mc-bgen-grand-hotel-courtyard",
            "name": "5성급 그랜드 호텔 중정 플라자",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 6, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 3, "w": 4, "h": 1},
            "labels": {
                "ko": "그랜드호텔",
                "en": "GRAND HOTEL",
                "ja": "グランド館",
                "zh": "皇家大酒店",
            },
            "passableCells": [
                [4, 8], [5, 8], [6, 8], [7, 8], [8, 8], [9, 8],
                [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9],
            ],
            "tags": ["modern-city", "hotel", "luxury", "courtyard", "plaza"],
            "description": "ㄷ자 차량 회차로 중정과 발레파킹 플라자, 골드 브라스 회전문 아트리움과 루프탑 가든 줄리엣 발코니 스위트동을 갖춘 5성급 그랜드 호텔",
            "stamps": [
                # Rear Main Hotel Tower (x=0..13, y=0..5 — rising central penthouse cupola + rooftop garden!)
                {"macro": "deck_9slice", "x": 0, "y": 1, "w": 14, "h": 2, **garden_deck},
                {"part": "mc_crown_civic_cupola", "x": 5, "y": 0},
                {
                    "macro": "wall_span", "x": 0, "y": 3, "w": 14,
                    "left": "mc_wall_stone_mA",
                    "mids": ["mc_wall_stone_mB", "mc_wall_stone_mA"],
                    "right": "mc_wall_upper_r",
                },
                {"part": "mc_portal_revolving_lobby", "x": 4, "y": 3},
                # Valet Motor-Court Apron inside U-Courtyard (x=4..9, y=6..7)
                {
                    "macro": "porch_span", "x": 4, "y": 6, "w": 6,
                    "left": "mc_porch_plaza_m",
                    "mids": ["mc_porch_plaza_m"],
                    "right": "mc_porch_plaza_m",
                },
                # Projecting West & East Luxury Suite Wings with 3-row Rooftop Gardens (x=0..3 and x=10..13, y=3..9)
                {"macro": "deck_9slice", "x": 0, "y": 3, "w": 4, "h": 3, **garden_deck},
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                    "left": "mc_wall_stone_mB",
                    "mids": ["mc_wall_stone_mA"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
                {"macro": "deck_9slice", "x": 10, "y": 3, "w": 4, "h": 3, **garden_deck},
                {
                    "macro": "wall_span", "x": 10, "y": 6, "w": 4,
                    "left": "mc_wall_stone_mA",
                    "mids": ["mc_wall_stone_mB"],
                    "right": "mc_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 10, "y": 8, "w": 4,
                    "left": "mc_wall_1f_mA",
                    "mids": ["mc_wall_1f_mA"],
                    "right": "mc_wall_1f_r",
                },
            ],
        },
    ]

    return {
        "kitId": "modern-city-bgen-v1",
        "title": "현대 도시(modern_city) 도심 랜드마크 조립형 중·대형(L·XL) 건축 키트 v1",
        "summary": "Modular 3/4 metropolitan commercial & civic building kit (32 parts, 6 multi-topology L/XL landmarks)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/fable-city.json",
        "tags": ["modern-city", "downtown", "commercial", "civic", "modular", "3/4", "building-gen"],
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
    print(f"[w2_modern_city_bgen] generated {len(parts)} parts & {len(spec['compounds'])} compounds -> {kit_json}")


if __name__ == "__main__":
    main()
