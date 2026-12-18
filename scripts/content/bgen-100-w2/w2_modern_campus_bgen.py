#!/usr/bin/env python3
"""Wave-2 Building-Gen Generator — Kit 3: `modern-campus-bgen-v1` (University & Collegiate Korea).

Authors 32 crisp 16px-grid modular architectural parts locked 100% to
`harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`) and assembles
6 multi-topology L/XL university campus landmarks in `tiledata/modern-campus/bgen-v1/`:
  1. `ca-bgen-university-founders-hall`     (`cruciform_portico`, XL 16x11)
  2. `ca-bgen-science-library-skybridge`    (`skybridge_twin`, L 14x10)
  3. `ca-bgen-student-union-canopy`         (`canopy_annex`, L 12x9)
  4. `ca-bgen-quadrangle-dorm-cloister`     (`cloister_quad`, L 13x10)
  5. `ca-bgen-observatory-bell-wing`        (`asymmetric_tower_l`, L 12x10)
  6. `ca-bgen-amphitheater-lecture-terrace` (`terrace_acropolis`, L 13x10)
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
KIT_DIR = ROOT / "tiledata" / "modern-campus" / "bgen-v1"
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


def hnoise(x: int, y: int, seed: int = 29) -> int:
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


_FLEMISH_COURSES: tuple[tuple[tuple[int, int, str], ...], ...] = (
    ((0, 6, "S"), (6, 3, "H"), (9, 7, "S")),
    ((0, 3, "H"), (3, 6, "S"), (9, 4, "H"), (13, 3, "S")),
    ((0, 7, "S"), (7, 3, "H"), (10, 6, "S")),
    ((0, 4, "H"), (4, 6, "S"), (10, 3, "H"), (13, 3, "S")),
)


def campus_brick_px(cv: PartCanvas, x: int, y: int, seed: int = 41) -> RGBA:
    """Warm collegiate Flemish-bond russet-brick masonry without cartoon black mortar."""
    course = y // 4
    ry = y % 4
    layout = _FLEMISH_COURSES[(course + seed) % len(_FLEMISH_COURSES)]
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
        return cv.c("cha", 2)
    if ry == 3 and lx > 0 and bh % 4 == 0:
        return cv.c("cha", 2)
    if kind == "H":
        return cv.c("brick", 2) if bh % 4 == 0 else cv.c("cha", 3)
    if ry == 0 and 1 <= lx <= min(3, bw - 2) and bh % 7 == 0:
        return cv.c("brick", 5)
    return cv.c("brick", 4 if bh % 5 in (0, 3) else 3)


def campus_terracotta_roof_px(cv: PartCanvas, x: int, y: int, seed: int = 61) -> RGBA:
    """Collegiate russet-terracotta & burgundy shingle roof (`4px` courses + cream limestone cornice)."""
    if y == 0:
        return cv.c("rooftile", 1)
    if y == 1:
        return cv.c("rooftile", 6 if x % 4 != 0 else 4)
    if y == 2:
        return cv.c("rooftile", 5 if x % 2 == 0 else 3)
    if y >= 44:
        if y == 44:
            return cv.c("cream", 6 if x % 6 != 0 else 5)
        if y == 45:
            return cv.c("cream", 5)
        if y == 46:
            return cv.c("cream", 4 if x % 4 in (1, 2) else 2)
        return cv.c("stone", 2)
    course = (y - 3) // 4
    ry = (y - 3) % 4
    sx = (x + (course % 2) * 2) % 4
    hh = hnoise((x + (course % 2) * 2) // 4, course, seed)
    if ry == 0:
        return cv.c("rooftile", 1 if sx == 0 else 2)
    if ry == 1:
        return cv.c("rooftile", 2 if sx == 0 else (4 if hh % 5 == 0 else 3))
    if ry == 2:
        return cv.c("rooftile", 2 if sx == 0 else (5 if sx == 1 and hh % 4 == 0 else 4))
    return cv.c("rooftile", 3 if (sx in (1, 2) and hh % 3 != 0) else 2)


def campus_deck_px(cv: PartCanvas, x: int, y: int, shadow_n: bool = False, shadow_w: bool = False) -> RGBA:
    """Modern campus library/union architectural slate-flagstone roof terrace slab."""
    if shadow_n and y <= 4:
        return cv.c("flagstone", 2 if y <= 3 else 3)
    if shadow_w and x <= 3:
        return cv.c("flagstone", 2 if x == 3 else 3)
    jx = (x % 8 == 0)
    jy = (y % 8 == 0)
    n = hnoise(x, y, 53)
    if jx or jy:
        return cv.c("flagstone", 3)
    return cv.c("flagstone", 5 if n % 6 == 0 else 4)


def east_granite_return_px(cv: PartCanvas, x: int, y: int) -> RGBA:
    """Shaded 3/4 receding East collegiate granite/brick return (`x=13..15`)."""
    if x == 15:
        return cv.c("pavement", 1)
    if y % 6 == 0:
        return cv.c("stone", 1)
    return cv.c("stone", 2 if x == 13 else 1)


def paint_campus_plinth(cv: PartCanvas, x0: int, x1: int, y_top: int = 25, east_return: bool = False) -> None:
    """Grounded collegiate rusticated granite plinth (`y=25..31`, `botLum ~ 45 <= 95` and `> 24`!)."""
    for x in range(x0, x1 + 1):
        sh = east_return and x >= 13
        j = (x % 8 == 3)
        cv.set(x, y_top, cv.c("cream", 3 if sh else 5))
        cv.set(x, y_top + 1, cv.c("stone", 2 if sh else (2 if j else 3)))
        cv.set(x, y_top + 2, cv.c("stone", 1 if sh else 2))
        cv.set(x, y_top + 3, cv.c("pavement", 1 if sh else 2))
        cv.set(x, y_top + 4, cv.c("pavement", 1 if (sh or j) else 2))
        cv.set(x, y_top + 5, cv.c("stone", 1) if not sh else cv.c("pavement", 1))
        cv.set(x, y_top + 6, cv.c("pavement", 1))


def paint_arched_campus_win(cv: PartCanvas, ox: int = 2, ivy: bool = False) -> None:
    """Collegiate Gothic/Romanesque limestone-framed window with optional climbing emerald ivy."""
    # Cream limestone arched hood & jambs (x=ox..ox+11, y=4..23)
    for y in range(4, 24):
        for x in range(ox, ox + 12):
            lx = x - ox
            if y == 4 and lx in (0, 1, 10, 11):
                continue
            if y == 5 and lx in (0, 11):
                continue
            if lx in (0, 1, 10, 11) or y in (4, 5, 22, 23):
                cv.set(x, y, cv.c("cream", 6 if (lx == 0 or y == 4) else (4 if lx < 10 else 3)))
            elif lx == 6 or y == 13:
                cv.set(x, y, cv.c("cream", 5))
            else:
                diag = lx + (y - 6)
                cv.set(x, y, cv.c("glass", 5 if diag in (4, 5) else (3 if y < 14 else 2)))
    if ivy:
        # Climbing emerald ivy vines draping down the right jamb & sill (`foliage[2..6]`)
        ivy_pts = [
            (11, 3, 5), (12, 4, 6), (13, 5, 4), (12, 6, 5), (14, 7, 5),
            (13, 8, 3), (12, 9, 5), (14, 10, 4), (13, 11, 6), (12, 12, 4),
            (13, 13, 3), (14, 14, 5), (12, 22, 5), (10, 23, 6), (9, 24, 4),
            (11, 24, 5), (13, 23, 3), (2, 23, 5), (3, 24, 4),
        ]
        for ix, iy, idx_f in ivy_pts:
            cv.set(ix, iy, cv.c("foliage", idx_f))


def generate_parts(parts_dir: Path) -> list[dict[str, Any]]:
    R = load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, name: str, role: str, tw: int, th: int, **extra: Any) -> PartCanvas:
        d: dict[str, Any] = {"id": pid, "name": name, "file": f"{pid}.png", "role": role, "w": tw, "h": th}
        d.update(extra)
        defs.append(d)
        return PartCanvas(tw, th, R)

    # ==========================================================================
    # 1..9. MODERN CAMPUS FLAGSTONE & CEDAR-TRIM FLAT ROOF `deck_9slice` (9 parts)
    # ==========================================================================
    def n_cop(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 4)
            cv.set(x, 0, cv.c("pavement", 1))
            cv.set(x, 1, cv.c("cream", 5 if j else 6))
            cv.set(x, 2, cv.c("stone", 3 if j else 4))

    def w_cop(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(0, y, cv.c("pavement", 1))
            cv.set(1, y, cv.c("cream", 5 if j else 6))
            cv.set(2, y, cv.c("stone", 3 if j else 4))

    def e_cop(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(10, y, cv.c("stone", 3))
            cv.set(11, y, cv.c("cream", 4 if j else 5))
            cv.set(12, y, cv.c("stone", 3))
            for rx in range(13, 16):
                cv.set(rx, y, east_granite_return_px(cv, rx, y))

    def s_cop(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 3)
            cv.set(x, 10, cv.c("flagstone", 2))
            cv.set(x, 11, cv.c("cream", 6 if not j else 5))
            cv.set(x, 12, cv.c("cedar", 4))  # warm timber campus fascia trim!
            cv.set(x, 13, cv.c("cream", 4))
            cv.set(x, 14, cv.c("stone", 3))
            cv.set(x, 15, cv.c("stone", 2))

    # 1. ca_deck_nw
    cv = reg("ca_deck_nw", "캠퍼스 평옥상 북서 모서리", "deck_corner", 1, 1)
    for y in range(3, 16):
        for x in range(3, 16):
            cv.set(x, y, campus_deck_px(cv, x, y, shadow_n=True, shadow_w=True))
    n_cop(cv, 0, 15)
    w_cop(cv, 0, 15)
    cv.set(0, 0, cv.c("pavement", 1))
    cv.set(1, 1, cv.c("cream", 6))
    cv.save(parts_dir, "ca_deck_nw")

    # 2. ca_deck_n
    cv = reg("ca_deck_n", "캠퍼스 평옥상 북측 파라펫", "deck_edge", 1, 1)
    for y in range(3, 16):
        for x in range(16):
            cv.set(x, y, campus_deck_px(cv, x, y, shadow_n=True))
    n_cop(cv, 0, 15)
    cv.save(parts_dir, "ca_deck_n")

    # 3. ca_deck_ne
    cv = reg("ca_deck_ne", "캠퍼스 평옥상 북동 모서리", "deck_corner", 1, 1)
    for y in range(3, 16):
        for x in range(10):
            cv.set(x, y, campus_deck_px(cv, x, y, shadow_n=True))
    n_cop(cv, 0, 12)
    e_cop(cv, 2, 15)
    for y in range(0, 3):
        for rx in range(13, 16):
            if rx - 13 <= y:
                cv.set(rx, y, east_granite_return_px(cv, rx, y))
    cv.save(parts_dir, "ca_deck_ne")

    # 4. ca_deck_w
    cv = reg("ca_deck_w", "캠퍼스 평옥상 서측 파라펫", "deck_edge", 1, 1)
    for y in range(16):
        for x in range(3, 16):
            cv.set(x, y, campus_deck_px(cv, x, y, shadow_w=True))
    w_cop(cv, 0, 15)
    cv.save(parts_dir, "ca_deck_w")

    # 5. ca_deck_c
    cv = reg("ca_deck_c", "캠퍼스 판석 평옥상 상판", "deck_fill", 1, 1)
    for y in range(16):
        for x in range(16):
            cv.set(x, y, campus_deck_px(cv, x, y))
    cv.save(parts_dir, "ca_deck_c")

    # 6. ca_deck_e
    cv = reg("ca_deck_e", "캠퍼스 평옥상 동측 파라펫", "deck_edge", 1, 1)
    for y in range(16):
        for x in range(10):
            cv.set(x, y, campus_deck_px(cv, x, y))
    e_cop(cv, 0, 15)
    cv.save(parts_dir, "ca_deck_e")

    # 7. ca_deck_sw
    cv = reg("ca_deck_sw", "캠퍼스 평옥상 남서 모서리", "deck_corner", 1, 1)
    for y in range(10):
        for x in range(3, 16):
            cv.set(x, y, campus_deck_px(cv, x, y, shadow_w=True))
    w_cop(cv, 0, 15)
    s_cop(cv, 2, 15)
    cv.set(0, 15, cv.c("stone", 2))
    cv.set(1, 11, cv.c("cream", 6))
    cv.set(1, 12, cv.c("cedar", 4))
    cv.set(1, 13, cv.c("cream", 4))
    cv.set(1, 14, cv.c("stone", 3))
    cv.set(1, 15, cv.c("stone", 2))
    cv.save(parts_dir, "ca_deck_sw")

    # 8. ca_deck_s
    cv = reg("ca_deck_s", "캠퍼스 평옥상 남측 목재·석재 코니스", "deck_edge", 1, 1)
    for y in range(10):
        for x in range(16):
            cv.set(x, y, campus_deck_px(cv, x, y))
    s_cop(cv, 0, 15)
    cv.save(parts_dir, "ca_deck_s")

    # 9. ca_deck_se
    cv = reg("ca_deck_se", "캠퍼스 평옥상 남동 모서리", "deck_corner", 1, 1)
    for y in range(10):
        for x in range(10):
            cv.set(x, y, campus_deck_px(cv, x, y))
    s_cop(cv, 0, 12)
    e_cop(cv, 0, 15)
    cv.set(12, 13, cv.c("cream", 4))
    cv.set(12, 14, cv.c("stone", 3))
    cv.set(12, 15, cv.c("stone", 2))
    cv.save(parts_dir, "ca_deck_se")

    # ==========================================================================
    # 10..15. 3/4 COLLEGIATE TERRACOTTA HIP ROOF (`hip_34`) & GOTHIC GABLE (6 parts)
    # ==========================================================================
    # 10. ca_roof_acad_l
    cv = reg("ca_roof_acad_l", "대학 테라코타 우진각 지붕 좌측", "roof_left", 2, 3, projection="hip_34", minSideEavePx=24)
    for y in range(48):
        x_start = max(0, 13 - y)
        hip_x = int(round(31.0 * max(0.0, (44.0 - y) / 42.0)))
        for x in range(x_start, 32):
            if y >= 44:
                cv.set(x, y, campus_terracotta_roof_px(cv, x, y))
            elif x == x_start:
                cv.set(x, y, cv.c("rooftile", 1))
            elif abs(x - hip_x) <= 1 and y >= 2:
                cv.set(x, y, cv.c("rooftile", 6 if x <= hip_x else 3))
            elif x < hip_x:
                ry_w = y % 4
                cv.set(x, y, cv.c("rooftile", 5 if ry_w in (1, 2) else 4))
            else:
                cv.set(x, y, campus_terracotta_roof_px(cv, x, y, seed=29))
    cv.save(parts_dir, "ca_roof_acad_l")

    # 11. ca_roof_acad_mA
    cv = reg("ca_roof_acad_mA", "대학 테라코타 지붕 중앙 A", "roof_mid", 1, 3)
    for y in range(48):
        for x in range(16):
            cv.set(x, y, campus_terracotta_roof_px(cv, x, y, seed=37))
    cv.save(parts_dir, "ca_roof_acad_mA")

    # 12. ca_roof_acad_mB (collegiate stone gable dormer window built into roof!)
    cv = reg("ca_roof_acad_mB", "대학 다락 도머창 지붕 중앙 B", "roof_mid", 1, 3)
    for y in range(48):
        for x in range(16):
            cv.set(x, y, campus_terracotta_roof_px(cv, x, y, seed=49))
    # 3/4 collegiate limestone dormer (x=2..13, y=13..31)
    for x in range(2, 14):
        dx = abs(x - 7.5)
        yt = 13 + int(round(dx * 0.8))
        for y in range(yt, 32):
            if y <= yt + 1:
                cv.set(x, y, cv.c("cream", 6 if x < 8 else 4))
            elif x in (2, 13) or y == 31:
                cv.set(x, y, cv.c("cream", 5 if x == 2 else 4))
            elif 5 <= x <= 10 and 20 <= y <= 29:
                cv.set(x, y, cv.c("cream", 5) if x in (7, 8) else cv.c("glass", 4 if y < 25 else 2))
            else:
                cv.set(x, y, cv.c("cream", 4))
    cv.save(parts_dir, "ca_roof_acad_mB")

    # 13. ca_roof_acad_r
    cv = reg("ca_roof_acad_r", "대학 테라코타 우진각 지붕 우측", "roof_right", 2, 3, projection="hip_34", minSideEavePx=24)
    for y in range(48):
        x_end = min(31, 18 + y)
        hip_x = int(round(31.0 * min(1.0, max(0.0, (y - 2.0) / 42.0))))
        for x in range(0, x_end + 1):
            if y >= 44:
                cv.set(x, y, campus_terracotta_roof_px(cv, x, y) if x < 29 else cv.c("stone", 2))
            elif x == x_end:
                cv.set(x, y, cv.c("rooftile", 0))
            elif abs(x - hip_x) <= 1 and y >= 2:
                cv.set(x, y, cv.c("rooftile", 4 if x < hip_x else 2))
            elif x > hip_x:
                ry_e = y % 4
                cv.set(x, y, cv.c("rooftile", 2 if ry_e in (1, 2) else 1))
            else:
                cv.set(x, y, campus_terracotta_roof_px(cv, x, y, seed=71))
    cv.save(parts_dir, "ca_roof_acad_r")

    # 14. ca_gable_valley_4w
    cv = reg("ca_gable_valley_4w", "대학 테라코타 4칸 박공 골연결", "gable_valley", 4, 2)
    cx_g = 31.5
    for x in range(2, 62):
        dx = abs(x - cx_g)
        y_val = 1 + int(round(dx * 0.65))
        for y in range(y_val, 32):
            if y == y_val:
                cv.set(x, y, cv.c("rooftile", 1))
            elif x in (31, 32):
                cv.set(x, y, cv.c("rooftile", 6 if x == 31 else 3))
            elif x < 31:
                d_c = (y + int(round(dx * 0.65))) % 4
                cv.set(x, y, cv.c("rooftile", 6 if d_c in (1, 2) else 5))
            else:
                d_c = (y + int(round(dx * 0.65))) % 4
                cv.set(x, y, cv.c("rooftile", 3 if d_c in (1, 2) else 2))
    cv.save(parts_dir, "ca_gable_valley_4w")

    # 15. ca_gable_front_4w (Collegiate stepped-stone & Flemish-brick gable + heraldic shield crest!)
    cv = reg("ca_gable_front_4w", "대학 석조·적벽돌 4칸 박공 정면", "gable_front", 4, 2)
    for x in range(2, 62):
        dx = abs(x - cx_g)
        y_rake = 2 + int(round(dx * 0.65))
        for y in range(0, 32):
            if y < y_rake:
                if x in (31, 32):
                    cv.set(x, y, cv.c("rooftile", 6 if x == 31 else 3))
                elif x < 31:
                    cv.set(x, y, cv.c("rooftile", 5 if (x + y) % 4 != 0 else 4))
                else:
                    cv.set(x, y, cv.c("rooftile", 2 if (x + y) % 4 != 0 else 1))
            elif y <= y_rake + 3:
                ry_r = y - y_rake
                cv.set(x, y, cv.c("cream", 6 if (ry_r == 0 and x < 32) else (5 if ry_r <= 1 else 3)))
            elif y >= 28:
                pass
            else:
                cv.set(x, y, campus_brick_px(cv, x, y, seed=17))
    for y in range(28, 32):
        cv.hline(0, 63, y, cv.c("cream", 6 if y == 28 else (5 if y == 29 else 3)))
    # Collegiate heraldic shield crest (x=27..36, y=12..23 — royal blue + gold book/cross)
    for y in range(12, 24):
        half_s = 5 if y < 19 else max(1, 5 - (y - 18))
        for x in range(32 - half_s, 32 + half_s):
            if x in (32 - half_s, 31 + half_s) or y == 12:
                cv.set(x, y, cv.c("cream", 6))
            elif x in (31, 32) or y == 17:
                cv.set(x, y, cv.c("yellow", 5))
            else:
                cv.set(x, y, cv.c("blue", 3 if x < 32 else 2))
    cv.save(parts_dir, "ca_gable_front_4w")

    # ==========================================================================
    # 16..23. COLLEGIATE IVY-BRICK, SCIENCE CURTAIN-WALL & 1F WALLS (`1x2`)
    # ==========================================================================
    # 16. ca_wall_ivybrick_mA (Collegiate Flemish brick + arched stone window)
    cv = reg("ca_wall_ivybrick_mA", "대학 적벽돌·석조 아치창 외벽 A", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                cv.set(x, y, campus_brick_px(cv, x, y, seed=31))
    paint_arched_campus_win(cv, ox=2, ivy=False)
    cv.save(parts_dir, "ca_wall_ivybrick_mA")

    # 17. ca_wall_ivybrick_mB (Collegiate brick + climbing emerald ivy vines!)
    cv = reg("ca_wall_ivybrick_mB", "대학 아이비 담쟁이 적벽돌 외벽 B", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                cv.set(x, y, campus_brick_px(cv, x, y, seed=47))
    paint_arched_campus_win(cv, ox=2, ivy=True)
    cv.save(parts_dir, "ca_wall_ivybrick_mB")

    # 18. ca_wall_curtain_mA (Science Library glass bay with warm cedar sun-louvers & bookshelves!)
    cv = reg("ca_wall_curtain_mA", "중앙도서관 목재루버·열람실 커튼월 A", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                cv.set(x, y, cv.c("steel", 5 if x in (0, 15) else 4))
    for y in range(4, 28):
        for x in range(2, 14):
            if x == 8 or y == 15:
                cv.set(x, y, cv.c("cedar", 5))
            elif y in (6, 9, 12):
                cv.set(x, y, cv.c("cedar", 4))  # horizontal timber brise-soleil louvers
            elif y >= 18 and x in (4, 5, 10, 11):
                cv.set(x, y, cv.c("yellow", 4))  # warm lit library reading stacks
            else:
                cv.set(x, y, cv.c("glass", 5 if (x + y) == 14 else 3))
    cv.save(parts_dir, "ca_wall_curtain_mA")

    # 19. ca_wall_curtain_mB (Modern engineering lab / student lounge curtain-wall bay B)
    cv = reg("ca_wall_curtain_mB", "이공학관·학생회관 통유리 커튼월 B", "wall_mid", 1, 2)
    for y in range(32):
        for x in range(16):
            if y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                cv.set(x, y, cv.c("steel", 5 if x in (0, 15) else 4))
    for y in range(4, 28):
        for x in range(2, 14):
            if x == 8 or y == 16:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                diag = x + y
                cv.set(x, y, cv.c("glass", 6 if diag in (12, 13) else (4 if diag == 14 else 2)))
    cv.save(parts_dir, "ca_wall_curtain_mB")

    # 20. ca_wall_upper_r (3/4 dressed granite quoin + shaded East return)
    cv = reg("ca_wall_upper_r", "상층 우측 3/4 화강암 퀘인 모서리 외벽", "wall_right", 1, 2)
    for y in range(32):
        quoin_w = 4 if (y // 5) % 2 == 0 else 3
        for x in range(16):
            if x >= 13:
                cv.set(x, y, east_granite_return_px(cv, x, y))
            elif x >= 13 - quoin_w:
                cv.set(x, y, cv.c("cream", 5 if y % 5 != 0 else 3))
            elif y <= 2 or y >= 29:
                cv.set(x, y, cv.c("cream", 6 if y in (0, 29) else 4))
            else:
                cv.set(x, y, campus_brick_px(cv, x, y, seed=67))
    cv.rect(2, 6, 7, 23, cv.c("glass", 3))
    cv.hline(2, 7, 5, cv.c("cream", 6))
    cv.hline(2, 7, 24, cv.c("cream", 5))
    cv.save(parts_dir, "ca_wall_upper_r")

    # 21. ca_wall_1f_mA (1F grounded collegiate ivy-brick & rusticated granite plinth)
    cv = reg("ca_wall_1f_mA", "1층 대학 적벽돌·화강암 기단 외벽 A", "wall_mid", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            cv.set(x, y, cv.c("cream", 6) if y == 0 else campus_brick_px(cv, x, y, seed=73))
    paint_arched_campus_win(cv, ox=2, ivy=True)
    paint_campus_plinth(cv, 0, 15, y_top=25, east_return=False)
    cv.save(parts_dir, "ca_wall_1f_mA")

    # 22. ca_wall_1f_mB (1F grounded modern campus timber-slat & glass lounge wall)
    cv = reg("ca_wall_1f_mB", "1층 학생회관·도서관 목재·유리 접지 외벽 B", "wall_mid", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            cv.set(x, y, cv.c("cream", 6 if y == 0 else 4) if y <= 1 else cv.c("cedar", 4 if x % 2 == 0 else 3))
    for y in range(5, 23):
        for x in range(2, 14):
            if x in (2, 8, 13) or y == 5:
                cv.set(x, y, cv.c("cream", 5))
            else:
                cv.set(x, y, cv.c("yellow", 4) if y >= 17 else cv.c("glass", 4 if (x + y) == 13 else 3))
    paint_campus_plinth(cv, 0, 15, y_top=25, east_return=False)
    cv.save(parts_dir, "ca_wall_1f_mB")

    # 23. ca_wall_1f_r (1F grounded shaded East granite corner return)
    cv = reg("ca_wall_1f_r", "1층 우측 3/4 화강암 퀘인 접지 모서리 외벽", "wall_right", 1, 2, grounded=True)
    for y in range(25):
        for x in range(16):
            if x >= 13:
                cv.set(x, y, east_granite_return_px(cv, x, y))
            elif x >= 10:
                cv.set(x, y, cv.c("cream", 5 if y % 5 != 0 else 3))
            else:
                cv.set(x, y, campus_brick_px(cv, x, y, seed=83))
    cv.rect(2, 6, 8, 20, cv.c("glass", 3))
    cv.hline(2, 8, 5, cv.c("cream", 6))
    paint_campus_plinth(cv, 0, 15, y_top=25, east_return=True)
    cv.save(parts_dir, "ca_wall_1f_r")

    # ==========================================================================
    # 24..25. MONUMENTAL CAMPUS PORTALS (`4x3` Founders Gothic Arch & `6x3` Union Canopy)
    # ==========================================================================
    # 24. ca_portal_founders_arch (4x3 = 64x48px, grand_portal, grounded=True)
    cv = reg("ca_portal_founders_arch", "대학본관·법학관 4칸 고딕 석조 대아치문", "grand_portal", 4, 3, grounded=True)
    for y in range(48):
        for x in range(64):
            cv.set(x, y, cv.c("cream", 5 if (x + y) % 7 != 0 else 4))
    # Carved limestone signboard tablet (x=5..58, y=3..12)
    cv.rect(5, 3, 58, 12, cv.c("navy", 1))
    cv.hline(5, 58, 3, cv.c("cream", 6))
    cv.hline(5, 58, 12, cv.c("yellow", 4))
    # Deep moulded Gothic/Romanesque compound arch & carved oak double doors (x=12..51, y=15..45)
    for y in range(15, 46):
        for x in range(12, 52):
            dx = abs(x - 31.5)
            if y < 25 and math.hypot(dx, (y - 25) * 1.25) > 19.5:
                continue
            if y < 25 and math.hypot(dx, (y - 25) * 1.25) > 16.0:
                cv.set(x, y, cv.c("cream", 6 if x < 32 else 3))
            elif y < 25:
                # Stained-glass fanlight transom!
                cv.set(x, y, cv.c("yellow", 5) if dx < 3.0 else cv.c("glass", 4 if int(dx) % 4 != 0 else 2))
            elif y == 25:
                cv.set(x, y, cv.c("cream", 6))
            elif x in (12, 13, 50, 51):
                cv.set(x, y, cv.c("stone", 3))
            elif x in (31, 32):
                cv.set(x, y, cv.c("darkwood", 2))
            else:
                # Paneled collegiate oak double doors with brass handles
                panel = (18 <= x <= 28 or 35 <= x <= 45) and (28 <= y <= 34 or 37 <= y <= 43)
                if y == 36 and x in (29, 34):
                    cv.set(x, y, cv.c("yellow", 5))
                else:
                    cv.set(x, y, cv.c("cedar", 4 if panel else 3) if x < 32 else cv.c("wood", 5 if panel else 4))
    # Warm wrought-iron campus lanterns flanking the arch!
    for lx in (6, 56):
        cv.rect(lx, 22, lx + 2, 26, cv.c("yellow", 5))
        cv.hline(lx - 1, lx + 3, 21, cv.c("steel", 1))
    paint_campus_plinth(cv, 0, 13, y_top=41, east_return=False)
    paint_campus_plinth(cv, 50, 63, y_top=41, east_return=False)
    cv.rect(14, 44, 49, 45, cv.c("cream", 4))
    cv.rect(14, 46, 49, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "ca_portal_founders_arch")

    # 25. ca_portal_union_canopy (6x3 = 96x48px, canopy_portal, grounded=True)
    cv = reg("ca_portal_union_canopy", "학생회관·도서관 6칸 목재·통유리 아트리움 포털", "canopy_portal", 6, 3, grounded=True)
    for y in range(48):
        for x in range(96):
            cv.set(x, y, cv.c("cream", 5 if y < 14 else 4))
    # Royal-blue & cedar university banner frieze (x=4..91, y=2..12) + Mode-1 Open-Book Emblem!
    cv.rect(4, 2, 91, 12, cv.c("blue", 1))
    cv.hline(4, 91, 2, cv.c("cedar", 5))
    cv.hline(4, 91, 12, cv.c("yellow", 4))
    # Open book & torch emblem at center (x=43..52, y=4..10)
    cv.rect(43, 5, 47, 9, cv.c("white", 6))
    cv.rect(48, 5, 52, 9, cv.c("cream", 5))
    cv.vline(47, 5, 10, cv.c("yellow", 4))
    cv.set(47, 3, cv.c("orange", 5)); cv.set(48, 3, cv.c("yellow", 5))
    # Wide 2-storey glazed student atrium + warm cedar acoustic ceiling visible inside (x=8..87, y=15..44)
    for y in range(15, 45):
        for x in range(8, 88):
            if x in (8, 31, 64, 87) or y == 15:
                cv.set(x, y, cv.c("cedar", 5 if y == 15 else 4))
            elif 32 <= x <= 63:
                if x in (47, 48) or y == 27:
                    cv.set(x, y, cv.c("steel", 5))
                elif y < 22:
                    cv.set(x, y, cv.c("cedar", 5 if x % 3 != 0 else 4))  # warm timber atrium ceiling!
                else:
                    cv.set(x, y, cv.c("glass", 5 if (x + y) % 6 == 0 else 3))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 7 == 0 else 2))
    paint_campus_plinth(cv, 0, 31, y_top=41, east_return=False)
    paint_campus_plinth(cv, 64, 95, y_top=41, east_return=False)
    cv.rect(32, 44, 63, 45, cv.c("cream", 5))
    cv.rect(32, 46, 63, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "ca_portal_union_canopy")

    # ==========================================================================
    # 26..32. CAMPUS PORCH, COLUMN, STAIR, SKYBRIDGE, CLOISTER, CLOCK & DOME!
    # ==========================================================================
    # 26. ca_porch_stone_m (1x2 = 16x32px, porch_mid, grounded=True)
    cv = reg("ca_porch_stone_m", "캠퍼스 화강암·판석 포치 데크", "porch_mid", 1, 2, grounded=True)
    for y in range(24):
        for x in range(16):
            if y in (22, 23):
                cv.set(x, y, cv.c("cream", 6 if y == 22 else 5))
            elif x == 8 or y % 8 == 4:
                cv.set(x, y, cv.c("stone", 3))
            else:
                cv.set(x, y, cv.c("stone", 5 if (x + y) % 5 == 0 else 4))
    paint_campus_plinth(cv, 0, 15, y_top=25, east_return=False)
    cv.hline(0, 15, 24, cv.c("stone", 3))
    cv.save(parts_dir, "ca_porch_stone_m")

    # 27. ca_col_collegiate_4h (1x4 = 16x64px, porch_column, minShaftPx=46 — P10 & C5!)
    cv = reg("ca_col_collegiate_4h", "전경 무절단 대학 화강암 통기둥 4칸", "porch_column", 1, 4, minShaftPx=46)
    for y in range(0, 56):
        if y <= 3:
            cv.hline(2, 13, y, cv.c("cream", 6 if y <= 1 else 4))
        elif y >= 48:
            cv.hline(3, 12, y, cv.c("cream", 5 if y == 48 else 3) if y < 52 else cv.c("stone", 2))
            cv.set(12, y, cv.c("pavement", 1))
        else:
            cv.set(4, y, cv.c("stone", 3))
            cv.set(5, y, cv.c("cream", 6))
            cv.set(6, y, cv.c("cream", 5))
            cv.set(7, y, cv.c("stone", 4))
            cv.set(8, y, cv.c("cream", 5))
            cv.set(9, y, cv.c("stone", 4))
            cv.set(10, y, cv.c("stone", 3))
            cv.set(11, y, cv.c("stone", 2))
    cv.save(parts_dir, "ca_col_collegiate_4h")

    # 28. ca_stair_campus_4w (4x2 = 64x32px, terrace_stair, grounded=True — C6 Stair Overbite!)
    cv = reg("ca_stair_campus_4w", "대학 화강암 오버바이트 노천 대계단 4칸", "terrace_stair", 4, 2, grounded=True)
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
                    cv.set(x, y, cv.c("stone", 5 if is_l else 3))
                continue
            if step_idx < 3:
                if sy == 0:
                    cv.set(x, y, cv.c("cream", 6 if x % 8 != 0 else 5))
                elif sy in (1, 2, 3):
                    cv.set(x, y, cv.c("cream", 5 if sy == 1 else 4))
                elif sy == 4:
                    cv.set(x, y, cv.c("stone", 3))
                else:
                    cv.set(x, y, cv.c("stone", 2))
            else:
                if sy == 0:
                    cv.set(x, y, cv.c("cream", 6))
                elif sy in (1, 2):
                    cv.set(x, y, cv.c("stone", 4))
                elif sy == 3:
                    cv.set(x, y, cv.c("stone", 2))
                else:
                    cv.set(x, y, cv.c("pavement", 1))
    cv.save(parts_dir, "ca_stair_campus_4w")

    # 29. ca_skybridge_library_2f (4x3 = 64x48px, skybridge — timber-warmth study bridge + P6!)
    cv = reg("ca_skybridge_library_2f", "2층 도서관·이공학관 유리 연결브리지", "skybridge", 4, 3)
    for y in range(0, 8):
        for x in range(64):
            if y == 0:
                cv.set(x, y, cv.c("pavement", 1))
            elif y in (1, 2):
                cv.set(x, y, cv.c("cream", 6))
            elif y in (3, 4, 5):
                cv.set(x, y, cv.c("flagstone", 4))
            else:
                cv.set(x, y, cv.c("cedar", 5 if y == 6 else 4))
    for y in range(8, 30):
        for x in range(64):
            if y in (8, 28, 29) or x % 16 == 0:
                cv.set(x, y, cv.c("cream", 5 if y == 8 else 4))
            elif y in (10, 11):
                cv.set(x, y, cv.c("cedar", 5))  # warm timber acoustic ceiling inside bridge
            elif y >= 24:
                cv.set(x, y, cv.c("floorwood", 4))  # wooden study walkway floor
            else:
                diag = (x % 16) + (y - 10)
                cv.set(x, y, cv.c("glass", 5 if diag in (4, 5) else 3))
    for y in range(30, 34):
        cv.hline(0, 63, y, cv.c("stone", 3 if y == 30 else 2))
    for step in range(5):
        cv.hline(0, 4 - step, 34 + step, cv.c("stone", 3))
        cv.hline(59 + step, 63, 34 + step, cv.c("stone", 3))
    cv.save(parts_dir, "ca_skybridge_library_2f")

    # 30. ca_cloister_arcade_4w (4x2 = 64x32px, piloti_bay, grounded=True — pointed Gothic cloister walk!)
    cv = reg("ca_cloister_arcade_4w", "1층 사각중정 고딕 아케이드 회랑 4칸", "piloti_bay", 4, 2, grounded=True)
    # Terracotta mini cloister eave + cream stone spandrel (y=0..10)
    for y in range(0, 11):
        for x in range(64):
            if y <= 4:
                cv.set(x, y, cv.c("rooftile", 5 if (x + y) % 3 != 0 else 4))
            elif y in (5, 6):
                cv.set(x, y, cv.c("cream", 6 if y == 5 else 4))
            else:
                cv.set(x, y, cv.c("cream", 5))
    # 3 pointed Gothic stone piers at x=0..5, x=29..34, x=58..63 + pointed arch cusps (y=11..16)
    # Bottom row y=31 has 46px transparent opening >= 16px (P6!)
    for cx0, cx1 in ((0, 5), (29, 34), (58, 63)):
        for y in range(11, 26):
            for x in range(cx0, cx1 + 1):
                lx = x - cx0
                cv.set(x, y, cv.c("cream", 6 if lx <= 1 else (4 if lx <= 3 else 3)))
        paint_campus_plinth(cv, cx0, cx1, y_top=25, east_return=(cx0 == 58))
    # Pointed Gothic arch shoulders at y=11..16 flanking the openings
    for acx in (17.0, 46.0):
        for y in range(11, 17):
            span = max(0, 11 - int(round((y - 10) * 2.0)))
            for x in range(int(acx - 11), int(acx + 12)):
                if abs(x - acx) >= 11 - span:
                    cv.set(x, y, cv.c("cream", 4 if y < 15 else 3))
    cv.save(parts_dir, "ca_cloister_arcade_4w")

    # 31. ca_crown_clock_spire (4x3 = 64x48px, crown, projection="pavilion_34", minSideEavePx=12)
    cv = reg("ca_crown_clock_spire", "3/4 대학본관 사모 시계탑 크라운", "crown", 4, 3, projection="pavilion_34", minSideEavePx=12)
    cv.vline(31, 0, 4, cv.c("yellow", 5))
    cv.vline(32, 1, 4, cv.c("yellow", 3))
    for y in range(4, 28):
        half_w = min(28, 4 + int(round((y - 4) * 3.0)))
        xl, xr = 32 - half_w, 31 + half_w
        hip_l = 28 - int(round((y - 4) * 0.9))
        hip_r = 35 + int(round((y - 4) * 0.9))
        for x in range(xl, xr + 1):
            if y >= 25:
                cv.set(x, y, cv.c("cream", 6 if y == 25 else 4))
            elif x in (xl, xr):
                cv.set(x, y, cv.c("rooftile", 1))
            elif x < hip_l:
                cv.set(x, y, cv.c("rooftile", 6 if y % 3 != 0 else 5))
            elif x > hip_r:
                cv.set(x, y, cv.c("rooftile", 2 if y % 3 != 0 else 1))
            else:
                cv.set(x, y, cv.c("rooftile", 4 if (x + y) % 4 != 0 else 3))
    for y in range(28, 48):
        for x in range(12, 52):
            if x >= 49:
                cv.set(x, y, cv.c("stone", 2))
            elif x in (12, 13, 47, 48) or y in (28, 46, 47):
                cv.set(x, y, cv.c("cream", 6 if x <= 13 or y == 46 else 4))
            else:
                cv.set(x, y, campus_brick_px(cv, x, y, seed=91))
    for y in range(30, 45):
        for x in range(23, 39):
            d = math.hypot(x - 30.5, y - 37.5)
            if 5.2 <= d <= 6.8:
                cv.set(x, y, cv.c("yellow", 4))
            elif d < 5.2:
                cv.set(x, y, cv.c("cream", 6))
    cv.vline(30, 33, 38, cv.c("navy", 1))
    cv.hline(30, 34, 38, cv.c("navy", 1))
    cv.save(parts_dir, "ca_crown_clock_spire")

    # 32. ca_tower_observatory_dome (4x4 = 64x64px, tower_top, projection="radial_34", minEllipseSagPx=12)
    cv = reg(
        "ca_tower_observatory_dome",
        "3/4 회전 구리돔·관측 회랑 대학천문탑 상부",
        "tower_top",
        4,
        4,
        projection="radial_34",
        minEllipseSagPx=12,
        minEllipseRatio=0.45,
    )
    # 1) Cylindrical brick & limestone drum below (`x=11..52` -> w_shaft=42px, y=30..63)
    for x in range(11, 53):
        nx = (x - 31.5) / 20.5  # -1..+1 across cylinder
        ell_sag = int(round(8.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(28, 56 + ell_sag):
            if y >= 64:
                continue
            if x in (11, 52):
                cv.set(x, y, cv.c("stone", 2 if x == 11 else 1))
            elif y >= 53 + ell_sag:
                # Curved limestone cylinder belt molding
                cv.set(x, y, cv.c("cream", 6 if nx < -0.1 else (4 if nx < 0.4 else 3)))
            else:
                # Cylindrical top-left shaded masonry + curved arched observatory windows
                in_win = ((-0.58 <= nx <= -0.22) or (0.18 <= nx <= 0.54)) and (38 + ell_sag // 2 <= y <= 49 + ell_sag // 2)
                if in_win:
                    cv.set(x, y, cv.c("glass", 4 if nx < 0 else 2))
                elif nx < -0.35:
                    cv.set(x, y, cv.c("brick", 5))
                elif nx < 0.25:
                    cv.set(x, y, campus_brick_px(cv, x, y, seed=101))
                elif nx < 0.65:
                    cv.set(x, y, cv.c("brick", 2))
                else:
                    cv.set(x, y, cv.c("brick", 1))

    # 2) Hemispherical verdigris-copper / teal rotating astronomical dome (center 31.5, 24, rx=22, ry=21)
    for y in range(3, 34):
        for x in range(9, 55):
            dx = (x - 31.5) / 22.0
            dy = (y - 25.0) / 21.0
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                # Open rotating shutter slit & glinting brass refractor telescope lens (`-0.16 <= dx <= 0.14`)
                if -0.16 <= dx <= 0.14 and y <= 27:
                    if abs(dx) <= 0.09 and 13 <= y <= 19:
                        cv.set(x, y, cv.c("glass", 6 if dx < 0 else 4))  # telescope objective lens!
                    elif abs(dx + 0.16) < 0.05 or abs(dx - 0.14) < 0.05:
                        cv.set(x, y, cv.c("yellow", 4))  # brass shutter rail
                    else:
                        cv.set(x, y, cv.c("navy", 0))
                else:
                    # 3D spherical copper-teal shading + meridian ribs
                    rib = abs(dx + 0.52) < 0.05 or abs(dx - 0.50) < 0.05
                    illum = -0.55 * dx - 0.55 * dy + 0.45 * math.sqrt(max(0.0, 1.0 - r2))
                    if rib:
                        cv.set(x, y, cv.c("teal", 3 if illum > 0.2 else 1))
                    elif illum > 0.62:
                        cv.set(x, y, cv.c("teal", 5))
                    elif illum > 0.32:
                        cv.set(x, y, cv.c("teal", 4))
                    elif illum > 0.05:
                        cv.set(x, y, cv.c("teal", 3))
                    else:
                        cv.set(x, y, cv.c("teal", 2 if dx < 0.7 else 1))

    # 3) Overhanging 360-deg 3/4 elliptical stone observation gallery & railing (`x=4..59` -> w_crown=56px, overhang=14px >= 8px!)
    #    At x=4 and x=59, opaque pixels sit strictly at y=23..29 (`y_bot_l=29, y_bot_r=29`),
    #    curving deeply down to y=36..41 at center x=31 (`ry/rx = 13/27.5 = 0.47 >= 0.45`!)
    for x in range(4, 60):
        nx_g = (x - 31.5) / 27.5
        sag_g = int(round(13.0 * math.sqrt(max(0.0, 1.0 - nx_g * nx_g))))
        yg_top = 23 + sag_g
        # Wrought-brass observation railing posts + top rail (`yg_top .. yg_top + 2`)
        cv.set(x, yg_top, cv.c("yellow", 5 if nx_g < 0.2 else 3))
        if x % 3 == 0:
            cv.set(x, yg_top + 1, cv.c("steel", 3))
            cv.set(x, yg_top + 2, cv.c("steel", 2))
        # Projecting stone gallery slab & corbelled underside (`yg_top + 3 .. yg_top + 6`)
        cv.set(x, yg_top + 3, cv.c("cream", 6 if nx_g < 0.15 else 4))
        cv.set(x, yg_top + 4, cv.c("cream", 5 if nx_g < 0.15 else 3))
        cv.set(x, yg_top + 5, cv.c("stone", 3 if nx_g < 0.15 else 2))
        cv.set(x, yg_top + 6, cv.c("stone", 1))
    cv.save(parts_dir, "ca_tower_observatory_dome")

    return defs


def build_kit_spec(parts: list[dict[str, Any]]) -> dict[str, Any]:
    deck = {
        "nw": "ca_deck_nw",
        "n": ["ca_deck_n"],
        "ne": "ca_deck_ne",
        "w_edge": ["ca_deck_w"],
        "center": ["ca_deck_c"],
        "e_edge": ["ca_deck_e"],
        "sw": "ca_deck_sw",
        "s": ["ca_deck_s"],
        "se": "ca_deck_se",
    }

    compounds: list[dict[str, Any]] = [
        # 1. ca-bgen-university-founders-hall (cruciform_portico, XL 16x11 = 176 cells)
        {
            "id": "ca-bgen-university-founders-hall",
            "name": "대학교 본관 시계탑 석조전",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 16,
            "h": 11,
            "door": {"dx": 7, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 6, "dy": 5, "w": 4, "h": 1},
            "labels": {
                "ko": "대학본관",
                "en": "FOUNDERS HALL",
                "ja": "大学本館",
                "zh": "大学本馆",
            },
            "tags": ["modern-campus", "university", "founders-hall", "clock-tower", "ivy-brick"],
            "description": "아이비 담쟁이가 감싼 적벽돌·화강암 본관과 테라코타 우진각 지붕, 중앙 돌출 문장 박공 포티코·화강암 통기둥·사모 시계탑을 갖춘 대학교 본관 석조전",
            "stamps": [
                # Main 16w Collegiate Terracotta Hip Roof (y=1..3)
                {
                    "macro": "ridge_span", "x": 0, "y": 1, "w": 16,
                    "left": "ca_roof_acad_l",
                    "mids": ["ca_roof_acad_mA", "ca_roof_acad_mB", "ca_roof_acad_mA"],
                    "right": "ca_roof_acad_r",
                },
                # 2F Ivy-Brick Lecture Hall Facade (y=4..5)
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 16,
                    "left": "ca_wall_ivybrick_mB",
                    "mids": ["ca_wall_ivybrick_mA", "ca_wall_ivybrick_mB"],
                    "right": "ca_wall_upper_r",
                },
                # 1F Grounded Ivy-Brick & Cloister Colonnade Flanks (x=0..5 and x=10..15, y=6..7)
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 6,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_mA",
                },
                {"part": "ca_cloister_arcade_4w", "x": 10, "y": 6},
                {
                    "macro": "wall_span", "x": 14, "y": 6, "w": 2,
                    "left": "ca_wall_1f_mA",
                    "mids": [],
                    "right": "ca_wall_1f_r",
                },
                # Mirror-Symmetric Central 4w Clock-Tower Portico (x=6..9 -> 6 | 4 | 6 = 16!)
                {"part": "ca_gable_valley_4w", "x": 6, "y": 2},
                {"part": "ca_crown_clock_spire", "x": 6, "y": 0},
                {"part": "ca_gable_front_4w", "x": 6, "y": 3},
                {"part": "ca_portal_founders_arch", "x": 6, "y": 5},
                {
                    "macro": "porch_span", "x": 6, "y": 8, "w": 4,
                    "left": "ca_porch_stone_m",
                    "mids": ["ca_porch_stone_m"],
                    "right": "ca_porch_stone_m",
                    "stairPart": "ca_stair_campus_4w", "stairDx": 0, "stairDy": 1,
                },
                # Unbroken foreground granite columns connecting gable tie-beam (y=4) to portico deck (y=8)!
                {"part": "ca_col_collegiate_4h", "x": 6, "y": 5},
                {"part": "ca_col_collegiate_4h", "x": 9, "y": 5},
            ],
        },
        # 2. ca-bgen-science-library-skybridge (skybridge_twin, L 14x10 = 140 cells)
        {
            "id": "ca-bgen-science-library-skybridge",
            "name": "중앙도서관·이공학관 연결동",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 0, "dy": 7, "w": 4, "h": 1},
            "labels": {
                "ko": "학술도서관",
                "en": "LIBRARY",
                "ja": "学術図書館",
                "zh": "学术图书馆",
            },
            "passableCells": [
                [5, 7], [6, 7], [7, 7], [8, 7],
                [5, 8], [6, 8], [7, 8], [8, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "tags": ["modern-campus", "library", "science-hall", "skybridge", "twin"],
            "description": "1층 캠퍼스 산책로를 관통시키고 2층 목재루버 유리 학습 브리지로 중앙학술도서관동과 이공학관동을 이은 복합 학술동",
            "stamps": [
                # West 5-storey Central Academic Library Wing (x=0..4, y=0..9)
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 5, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 2, "w": 5,
                    "left": "ca_wall_curtain_mA",
                    "mids": ["ca_wall_curtain_mA", "ca_wall_curtain_mB"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                    "left": "ca_wall_curtain_mA",
                    "mids": ["ca_wall_curtain_mB", "ca_wall_curtain_mA"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 5,
                    "left": "ca_wall_curtain_mA",
                    "mids": ["ca_wall_curtain_mA", "ca_wall_curtain_mB"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 5,
                    "left": "ca_wall_1f_mB",
                    "mids": ["ca_wall_1f_mB"],
                    "right": "ca_wall_1f_r",
                },
                {"part": "ca_portal_founders_arch", "x": 0, "y": 7},
                # East Stepped Science & Engineering Wing + 1F Cloister Walk (x=9..13, y=2..9)
                {"macro": "deck_9slice", "x": 9, "y": 2, "w": 5, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 9, "y": 4, "w": 5,
                    "left": "ca_wall_curtain_mB",
                    "mids": ["ca_wall_curtain_mA", "ca_wall_curtain_mB"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 9, "y": 6, "w": 5,
                    "left": "ca_wall_ivybrick_mA",
                    "mids": ["ca_wall_curtain_mB", "ca_wall_ivybrick_mB"],
                    "right": "ca_wall_upper_r",
                },
                {"part": "ca_cloister_arcade_4w", "x": 9, "y": 8},
                {"part": "ca_wall_1f_r", "x": 13, "y": 8},
                # 2F Timber-Louvered Glass Study Skybridge (x=5..8, y=4..6)
                {"part": "ca_skybridge_library_2f", "x": 5, "y": 4},
            ],
        },
        # 3. ca-bgen-student-union-canopy (canopy_annex, L 12x9 = 108 cells)
        {
            "id": "ca-bgen-student-union-canopy",
            "name": "학생회관·대강당 아트리움",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 4, "h": 1},
            "labels": {
                "ko": "학생회관",
                "en": "STUDENT UNION",
                "ja": "学生会館",
                "zh": "学生会馆",
            },
            "tags": ["modern-campus", "student-union", "auditorium", "canopy", "atrium"],
            "description": "남향 돌출 캐노피 기둥 회랑과 2층고 목재·통유리 학생 아트리움 로비, 평옥상 테라스를 갖춘 학생회관·대강당",
            "stamps": [
                # Main Student Union & Auditorium Block (x=0..11, y=0..5)
                {"macro": "deck_9slice", "x": 0, "y": 0, "w": 12, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 2, "w": 12,
                    "left": "ca_wall_curtain_mA",
                    "mids": ["ca_wall_curtain_mB", "ca_wall_curtain_mA"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 3,
                    "left": "ca_wall_1f_mB",
                    "mids": ["ca_wall_1f_mB"],
                    "right": "ca_wall_1f_mB",
                },
                {
                    "macro": "wall_span", "x": 9, "y": 4, "w": 3,
                    "left": "ca_wall_1f_mB",
                    "mids": ["ca_wall_1f_mB"],
                    "right": "ca_wall_1f_r",
                },
                # Symmetric Central 6w Canopy Annex (x=3..8 -> 3 | 6 | 3 = 12!)
                {"macro": "deck_9slice", "x": 3, "y": 1, "w": 6, "h": 2, **deck},
                {"part": "ca_portal_union_canopy", "x": 3, "y": 3},
                {
                    "macro": "porch_span", "x": 3, "y": 6, "w": 6,
                    "left": "ca_porch_stone_m",
                    "mids": ["ca_porch_stone_m"],
                    "right": "ca_porch_stone_m",
                    "stairPart": "ca_stair_campus_4w", "stairDx": 1, "stairDy": 1,
                },
                # Unbroken foreground collegiate granite columns connecting canopy soffit (y=2) to porch deck (y=6)!
                {"part": "ca_col_collegiate_4h", "x": 3, "y": 3},
                {"part": "ca_col_collegiate_4h", "x": 8, "y": 3},
            ],
        },
        # 4. ca-bgen-quadrangle-dorm-cloister (cloister_quad, L 12x10 = 120 cells — 100% symmetric 4 | 4 | 4!)
        {
            "id": "ca-bgen-quadrangle-dorm-cloister",
            "name": "기숙사 사각 중정 하우스",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 3, "w": 4, "h": 1},
            "labels": {
                "ko": "중정기숙사",
                "en": "QUAD DORM",
                "ja": "中庭学生寮",
                "zh": "庭院宿舍",
            },
            "passableCells": [
                [4, 6], [5, 6], [6, 6], [7, 6],
                [4, 7], [5, 7], [6, 7], [7, 7],
                [5, 8], [6, 8],
            ],
            "tags": ["modern-campus", "dormitory", "quadrangle", "cloister", "courtyard"],
            "description": "북측 사감·식당 본관과 동·서 대칭 박공 기숙사동, 남측 고딕 아케이드 회랑이 4×2 잔디 중정 안뜰을 ㅁ자로 감싸는 대학 기숙사 하우스",
            "stamps": [
                # North Residential Dining Hall (x=0..11, y=1..5)
                {
                    "macro": "ridge_span", "x": 0, "y": 1, "w": 12,
                    "left": "ca_roof_acad_l",
                    "mids": ["ca_roof_acad_mB", "ca_roof_acad_mA", "ca_roof_acad_mA", "ca_roof_acad_mB"],
                    "right": "ca_roof_acad_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 12,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                {"part": "ca_portal_founders_arch", "x": 4, "y": 3},
                # West Dormitory Gable Wing (x=0..3, y=2..9 — clean 2-tile steps!)
                {"part": "ca_gable_valley_4w", "x": 0, "y": 2},
                {"part": "ca_gable_front_4w", "x": 0, "y": 4},
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                    "left": "ca_wall_ivybrick_mB",
                    "mids": ["ca_wall_ivybrick_mA"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                # East Dormitory Gable Wing (x=8..11, y=2..9 — clean 2-tile steps!)
                {"part": "ca_gable_valley_4w", "x": 8, "y": 2},
                {"part": "ca_gable_front_4w", "x": 8, "y": 4},
                {
                    "macro": "wall_span", "x": 8, "y": 6, "w": 4,
                    "left": "ca_wall_ivybrick_mA",
                    "mids": ["ca_wall_ivybrick_mB"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 8, "y": 8, "w": 4,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                # Centered 4w South Gothic Pointed-Arch Cloister Walk (`x=4..7, y=8..9`)
                {"part": "ca_cloister_arcade_4w", "x": 4, "y": 8},
            ],
        },
        # 5. ca-bgen-observatory-bell-wing (asymmetric_tower_l, L 12x10 = 120 cells)
        {
            "id": "ca-bgen-observatory-bell-wing",
            "name": "천문대·인문관 종탑동",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 6, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 4, "h": 1},
            "labels": {
                "ko": "대학천문대",
                "en": "OBSERVATORY",
                "ja": "大学天文台",
                "zh": "大学天文台",
            },
            "tags": ["modern-campus", "observatory", "dome", "humanities", "tower"],
            "description": "360도 관측 회랑과 회전 구리 돔(radial_34)을 얹은 좌측 고층 천문탑과 우측 테라코타 지붕 인문 강의동이 결합된 대학 천문대",
            "stamps": [
                # Receding Right Humanities Lecture Wing (x=4..11, y=1..7 — clean 2-tile steps!)
                {
                    "macro": "ridge_span", "x": 4, "y": 1, "w": 8,
                    "left": "ca_roof_acad_l",
                    "mids": ["ca_roof_acad_mB", "ca_roof_acad_mA", "ca_roof_acad_mB", "ca_roof_acad_mA"],
                    "right": "ca_roof_acad_r",
                },
                {
                    "macro": "wall_span", "x": 4, "y": 4, "w": 8,
                    "left": "ca_wall_ivybrick_mA",
                    "mids": ["ca_wall_ivybrick_mB", "ca_wall_ivybrick_mA"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 4, "y": 6, "w": 8,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                {"part": "ca_portal_founders_arch", "x": 5, "y": 5},
                # Forward-Projecting Left Astronomical Observatory Dome Tower (x=0..3, y=0..9)
                # Stone rooftop observation terrace (`y=2..3`) seats the cylindrical dome drum cleanly!
                {"macro": "deck_9slice", "x": 0, "y": 2, "w": 4, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 4,
                    "left": "ca_wall_ivybrick_mB",
                    "mids": ["ca_wall_ivybrick_mA"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 6, "w": 4,
                    "left": "ca_wall_ivybrick_mA",
                    "mids": ["ca_wall_ivybrick_mB"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 0, "y": 8, "w": 4,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                # Stamp 4x4 `radial_34` Observatory Copper Dome + Elliptical Gallery on top (`y=0..3`)!
                {"part": "ca_tower_observatory_dome", "x": 0, "y": 0},
            ],
        },
        # 6. ca-bgen-amphitheater-lecture-terrace (terrace_acropolis, L 13x11 = 143 cells — full uncropped 2-tile storeys!)
        {
            "id": "ca-bgen-amphitheater-lecture-terrace",
            "name": "계단식 노천극장·법학전문관",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 11,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 4, "w": 4, "h": 1},
            "labels": {
                "ko": "법학전문관",
                "en": "LAW HALL",
                "ja": "法学講堂",
                "zh": "法学讲堂",
            },
            "tags": ["modern-campus", "law-school", "amphitheater", "terrace", "lecture-hall"],
            "description": "화강암 계단식 노천극장 대계단과 전경 석조 열주 테라스 위로 문장 박공 법학전문대학원 본관이 솟은 고저차 캠퍼스 랜드마크",
            "stamps": [
                # Upper Law School Terracotta Hip Roof & Gable Pediment (x=1..11, y=0..6 — clean 2-tile steps!)
                {
                    "macro": "ridge_span", "x": 1, "y": 0, "w": 11,
                    "left": "ca_roof_acad_l",
                    "mids": ["ca_roof_acad_mB", "ca_roof_acad_mA", "ca_roof_acad_mB"],
                    "right": "ca_roof_acad_r",
                },
                {
                    "macro": "wall_span", "x": 1, "y": 3, "w": 11,
                    "left": "ca_wall_ivybrick_mA",
                    "mids": ["ca_wall_ivybrick_mB", "ca_wall_ivybrick_mA"],
                    "right": "ca_wall_upper_r",
                },
                {
                    "macro": "wall_span", "x": 1, "y": 5, "w": 11,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                {"part": "ca_gable_valley_4w", "x": 4, "y": 1},
                {"part": "ca_gable_front_4w", "x": 4, "y": 2},
                {"part": "ca_portal_founders_arch", "x": 4, "y": 4},
                # Central Amphitheater Stage Terrace (x=3..8, y=7..8) + Overbite Grand Steps (x=4, y=8..9)
                {
                    "macro": "porch_span", "x": 3, "y": 7, "w": 6,
                    "left": "ca_porch_stone_m",
                    "mids": ["ca_porch_stone_m"],
                    "right": "ca_porch_stone_m",
                    "stairPart": "ca_stair_campus_4w", "stairDx": 1, "stairDy": 1,
                },
                # Foreground Colonnade Columns connecting Law School Gable Pediment (y=3) all the way onto Stage Terrace (y=7)!
                {"part": "ca_col_collegiate_4h", "x": 4, "y": 4},
                {"part": "ca_col_collegiate_4h", "x": 7, "y": 4},
                # Flanking Stepped Stone Amphitheater Seating Wings (x=0..2 and x=9..12, y=7..10)
                {"macro": "deck_9slice", "x": 0, "y": 7, "w": 3, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 0, "y": 9, "w": 3,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
                {"macro": "deck_9slice", "x": 9, "y": 7, "w": 4, "h": 2, **deck},
                {
                    "macro": "wall_span", "x": 9, "y": 9, "w": 4,
                    "left": "ca_wall_1f_mA",
                    "mids": ["ca_wall_1f_mA"],
                    "right": "ca_wall_1f_r",
                },
            ],
        },
    ]

    return {
        "kitId": "modern-campus-bgen-v1",
        "title": "현대 캠퍼스(modern_campus) 대학교 랜드마크 조립형 중·대형(L·XL) 건축 키트 v1",
        "summary": "Modular 3/4 collegiate ivy-stone & modern research campus building kit (32 parts, 6 multi-topology L/XL landmarks)",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/fable-city.json",
        "tags": ["modern-campus", "university", "collegiate", "observatory", "modular", "3/4", "building-gen"],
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
    print(f"[w2_modern_campus_bgen] generated {len(parts)} parts & {len(spec['compounds'])} compounds -> {kit_json}")


if __name__ == "__main__":
    main()
