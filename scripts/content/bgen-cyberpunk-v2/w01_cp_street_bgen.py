#!/usr/bin/env python3
"""Cyberpunk-City Modular Small/Medium Street Building Kit (`cyberpunk-city-bgen-v2`).

Authors 31 crisp 16px-grid 3/4 flat-roof Tokyo/Kowloon/Megacorp Cyberpunk architectural parts
locked 100% to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`, ZERO pitched
Victorian gables/chimneys/dormers) and assembles 8 authentic S/M Cyberpunk street buildings
(`5x7` to `8x8`) that match the flat-parapet brutalist & neon-glass language of `bgen-v1`:
  1. `cp-bgen-kowloon-ramen-block`  (5x7, canopy_annex)       — 구룡 네온 심야 라멘 블록
  2. `cp-bgen-ripperdoc-parlor`     (6x6, canopy_annex)       — 시안 네온 뒷골목 리퍼닥 시술소
  3. `cp-bgen-neon-konbini-24h`     (6x7, canopy_annex)       — 24시 네온 사이버 편의점 콘비니
  4. `cp-bgen-cyber-pawnshop`       (6x7, asymmetric_tower_l) — 구룡 3층 사이버 전당포·칩숍
  5. `cp-bgen-netrunner-cafe`       (7x7, canopy_annex)       — 넷러너 사이버덱 카페·PC방
  6. `cp-bgen-drone-repair-garage`  (8x7, arcade_hall)        — 드론·임플란트 정비 가라지 공방
  7. `cp-bgen-synth-bd-bar`         (7x8, asymmetric_tower_l) — 신스웨이브 브레인댄스 네온 바
  8. `cp-bgen-corp-medimart`        (8x8, courtyard_u)        — 메가코프 스트리트 메디마트 중정관
"""
from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
KIT_DIR = ROOT / "tiledata" / "cyberpunk-city" / "bgen-v2"
PARTS_DIR = KIT_DIR / "parts"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps(path: Path = PAL_PATH) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


def hhash(x: int, y: int, seed: int = 23) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class PartCanvas:
    def __init__(self, tw: int, th: int, ramps: dict[str, list[Color]]) -> None:
        self.tw = tw
        self.th = th
        self.w = tw * 16
        self.h = th * 16
        self.ramps = ramps
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> Color:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]

    def set(self, x: int, y: int, col: Color | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = TRANSPARENT if col is None else col

    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def save(self, parts_dir: Path, pid: str) -> None:
        self.img.save(parts_dir / f"{pid}.png", format="PNG")


# ------------------------------------------------------------------------------
# Material Shaders — Cool Cyberpunk Gunmetal, Kowloon Concrete & Neon Glass
# Never fill large interiors with index 0 of dark ramps (`kuro[0]`, `glass[0]`, `navy[0]`).
# ------------------------------------------------------------------------------

def kowloon_concrete_px(cv: PartCanvas, x: int, y: int, seed: int = 31) -> Color:
    """Weathered Kowloon ferroconcrete slab with subtle vertical rain streaks."""
    course = y // 6
    ry = y % 6
    bx = (x + (course % 2) * 8) % 16
    hh = hhash(x // 4, course, seed)
    if ry == 5 or bx == 0:
        return cv.c("ibushi", 2)
    if ry == 0:
        return cv.c("ibushi", 4 if hh % 3 else 3)
    if hh % 7 == 0 and ry in (2, 3):
        return cv.c("kawara", 2)
    return cv.c("ibushi", 3 if hh % 5 != 0 else 4)


def gunmetal_cladding_px(cv: PartCanvas, x: int, y: int, seed: int = 17) -> Color:
    """Anodized dark gunmetal megacorp armor cladding."""
    course = y // 6
    ry = y % 6
    bx = (x + (course % 2) * 8) % 16
    hh = hhash((x + (course % 2) * 8) // 16, course, seed)
    if ry == 5 or bx == 0:
        return cv.c("kuro", 2)
    if ry == 0 and 1 <= bx <= 6:
        return cv.c("steel", 3 if hh % 4 == 0 else 2)
    return cv.c("kuro", 3 if hh % 5 != 0 else 4)


def cyber_glass_px(cv: PartCanvas, lx: int, ly: int, accent: str = "cyan") -> Color:
    """Night-reflective curtain glass with cyan, magenta, or warm interior glow."""
    if lx == 0 or ly == 0:
        return cv.c("navy", 1)
    diag = lx + ly
    if accent == "magenta":
        if diag in (3, 4):
            return cv.c("pink", 4)
        if diag == 5:
            return cv.c("pink", 3)
        return cv.c("navy", 2 if lx < 4 else 1)
    if accent == "amber":
        if ly >= 5 and lx >= 2:
            return cv.c("orange", 4 if (lx + ly) % 3 else 5)
        if diag in (3, 4):
            return cv.c("orange", 3)
        return cv.c("kuro", 3)
    if diag in (3, 4):
        return cv.c("glass", 5)
    if diag in (5, 9):
        return cv.c("teal", 3)
    return cv.c("glass", 2 if lx < 4 else 1)


def paint_cyber_plinth(cv: PartCanvas, x0: int, x1: int, y_bot: int, seed: int = 41) -> None:
    """Grounded dark armored street curb & plinth (`botLum <= 95`, P8 PASS)."""
    y0 = y_bot - 5
    for x in range(x0, x1 + 1):
        j = ((x + seed) % 8 == 0)
        cv.set(x, y0, cv.c("steel", 3 if not j else 2))
        cv.set(x, y0 + 1, cv.c("kuro", 3))
        cv.set(x, y0 + 2, cv.c("kuro", 2))
        cv.set(x, y0 + 3, cv.c("asphalt", 2 if not j else 1))
        cv.set(x, y0 + 4, cv.c("kuro", 1))
        cv.set(x, y0 + 5, cv.c("asphalt", 1 if (x + seed) % 3 != 0 else 0))


def paint_neon_spandrel(cv: PartCanvas, x0: int, x1: int, y_top: int, neon: str = "cyan") -> None:
    """4px dark steel spandrel beam carrying a crisp neon tube strip."""
    n_hi = cv.c("teal", 5) if neon == "cyan" else cv.c("pink", 5)
    n_mid = cv.c("teal", 4) if neon == "cyan" else cv.c("pink", 4)
    n_dim = cv.c("teal", 2) if neon == "cyan" else cv.c("pink", 2)
    for x in range(x0, x1 + 1):
        cv.set(x, y_top, cv.c("steel", 4))
        cv.set(x, y_top + 1, n_dim if (x % 8 == 0) else (n_hi if x % 4 == 2 else n_mid))
        cv.set(x, y_top + 2, cv.c("kuro", 3))
        cv.set(x, y_top + 3, cv.c("kuro", 1))


def paint_chrome_edge(cv: PartCanvas, side: str, y0: int, y1: int, grounded: bool = False) -> None:
    y_lim = (y1 - 5) if grounded else (y1 - 3)
    for y in range(y0, y_lim + 1):
        seg = (y % 8 == 7)
        if side == "left":
            cv.set(0, y, cv.c("kuro", 1))
            cv.set(1, y, cv.c("steel", 5 if not seg else 3))
            cv.set(2, y, cv.c("steel", 3))
            cv.set(3, y, cv.c("kuro", 2))
        else:
            w = cv.w
            cv.set(w - 4, y, cv.c("steel", 4 if not seg else 2))
            cv.set(w - 3, y, cv.c("steel", 2))
            cv.set(w - 2, y, cv.c("kuro", 2))
            cv.set(w - 1, y, cv.c("kuro", 1))


# ------------------------------------------------------------------------------
# Part Generation (31 Crisp Flat-Roof Cyberpunk Street Parts)
# ------------------------------------------------------------------------------

def generate_parts(parts_dir: Path) -> list[dict[str, Any]]:
    if parts_dir.exists():
        shutil.rmtree(parts_dir)
    parts_dir.mkdir(parents=True, exist_ok=True)
    R = load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, name: str, role: str, tw: int, th: int, **extra: Any) -> PartCanvas:
        defs.append({"id": pid, "name": name, "file": f"{pid}.png", "role": role, "w": tw, "h": th, **extra})
        return PartCanvas(tw, th, R)

    # ==========================================================================
    # 1..9. 9-SLICE FLAT ARMORED CYBERPUNK ROOF DECK (`1x1t`, 9 parts)
    # ==========================================================================
    def fill_roof_deck(cv: PartCanvas, x0: int, y0: int, x1: int, y1: int, sh_n: bool = False, sh_w: bool = False) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dn = (y - y0) if sh_n else 99
                dw = (x - x0) if sh_w else 99
                dm = min(dn, dw)
                if dm == 0:
                    col = cv.c("kuro", 1)
                elif dm == 1:
                    col = cv.c("kuro", 2)
                else:
                    seam_v = (x == 8 and y in (0, 4, 8, 12, 15))
                    seam_h = (y == 8 and x in (0, 4, 8, 12, 15))
                    if x == 9 and y == 9:
                        col = cv.c("steel", 4)
                    elif seam_v or seam_h:
                        col = cv.c("tarmac", 1)
                    else:
                        col = cv.c("tarmac", 2 if (x + y) % 9 != 0 else 3)
                cv.set(x, y, col)

    def cop_n(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            cv.set(x, 0, cv.c("kuro", 1))
            cv.set(x, 1, cv.c("steel", 5 if x % 8 != 0 else 3))
            cv.set(x, 2, cv.c("steel", 3))
            cv.set(x, 3, cv.c("teal", 4 if x in (5, 6, 9, 10) else 2))

    def cop_w(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            cv.set(0, y, cv.c("kuro", 1))
            cv.set(1, y, cv.c("steel", 5 if y % 8 != 0 else 3))
            cv.set(2, y, cv.c("steel", 3))
            cv.set(3, y, cv.c("kuro", 2))

    def cop_e(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            cv.set(11, y, cv.c("kuro", 2))
            cv.set(12, y, cv.c("steel", 4 if y % 8 != 0 else 2))
            cv.set(13, y, cv.c("steel", 2))
            cv.set(14, y, cv.c("kuro", 2))
            cv.set(15, y, cv.c("kuro", 1))

    def cop_s(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            cv.set(x, 11, cv.c("kuro", 2))
            cv.set(x, 12, cv.c("steel", 5 if x % 8 != 0 else 3))
            is_mag = (x // 8) % 2 == 1
            cv.set(x, 13, cv.c("pink", 4) if is_mag else cv.c("teal", 4))
            cv.set(x, 14, cv.c("kuro", 3))
            cv.set(x, 15, cv.c("kuro", 1))

    cv = reg("cp2_deck_nw", "사이버 평옥상 파라펫 북서", "deck_corner", 1, 1)
    fill_roof_deck(cv, 4, 4, 15, 15, sh_n=True, sh_w=True)
    cop_n(cv, 0, 15); cop_w(cv, 0, 15)
    cv.set(0, 0, cv.c("kuro", 1)); cv.hline(1, 3, 1, cv.c("steel", 5)); cv.vline(1, 1, 3, cv.c("steel", 5))
    cv.save(parts_dir, "cp2_deck_nw")

    cv = reg("cp2_deck_n", "사이버 평옥상 파라펫 북측", "deck_edge", 1, 1)
    fill_roof_deck(cv, 0, 4, 15, 15, sh_n=True)
    cop_n(cv, 0, 15)
    cv.save(parts_dir, "cp2_deck_n")

    cv = reg("cp2_deck_ne", "사이버 평옥상 파라펫 북동", "deck_corner", 1, 1)
    fill_roof_deck(cv, 0, 4, 10, 15, sh_n=True)
    cop_n(cv, 0, 15); cop_e(cv, 0, 15)
    cv.set(15, 0, cv.c("kuro", 1)); cv.hline(12, 14, 1, cv.c("steel", 4)); cv.vline(14, 1, 3, cv.c("kuro", 2))
    cv.save(parts_dir, "cp2_deck_ne")

    cv = reg("cp2_deck_w", "사이버 평옥상 파라펫 서측", "deck_edge", 1, 1)
    fill_roof_deck(cv, 4, 0, 15, 15, sh_w=True)
    cop_w(cv, 0, 15)
    cv.save(parts_dir, "cp2_deck_w")

    cv = reg("cp2_deck_c", "사이버 평옥상 기계 데크 중앙", "deck_fill", 1, 1)
    fill_roof_deck(cv, 0, 0, 15, 15)
    # Subtle rooftop duct grating & bolt detail
    cv.frame(3, 3, 12, 12, cv.c("kuro", 2))
    for gy in (5, 7, 9, 11):
        cv.hline(5, 10, gy, cv.c("steel", 3))
    cv.save(parts_dir, "cp2_deck_c")

    cv = reg("cp2_deck_e", "사이버 평옥상 파라펫 동측", "deck_edge", 1, 1)
    fill_roof_deck(cv, 0, 0, 10, 15)
    cop_e(cv, 0, 15)
    cv.save(parts_dir, "cp2_deck_e")

    cv = reg("cp2_deck_sw", "사이버 평옥상 네온 파라펫 남서", "deck_corner", 1, 1)
    fill_roof_deck(cv, 4, 0, 15, 10, sh_w=True)
    cop_w(cv, 0, 15); cop_s(cv, 0, 15)
    cv.set(0, 15, cv.c("kuro", 1)); cv.vline(1, 11, 14, cv.c("steel", 5))
    cv.save(parts_dir, "cp2_deck_sw")

    cv = reg("cp2_deck_s", "사이버 평옥상 네온 파라펫 남측", "deck_edge", 1, 1)
    fill_roof_deck(cv, 0, 0, 15, 10)
    cop_s(cv, 0, 15)
    cv.save(parts_dir, "cp2_deck_s")

    cv = reg("cp2_deck_se", "사이버 평옥상 네온 파라펫 남동", "deck_corner", 1, 1)
    fill_roof_deck(cv, 0, 0, 10, 10)
    cop_e(cv, 0, 15); cop_s(cv, 0, 15)
    cv.set(15, 15, cv.c("kuro", 1)); cv.vline(14, 11, 14, cv.c("kuro", 2))
    cv.save(parts_dir, "cp2_deck_se")

    # ==========================================================================
    # 10..12. KOWLOON FERROCONCRETE UPPER WALL (`1x2t`, l / mA / r)
    # ==========================================================================
    def build_kowloon_wall(pid: str, name: str, role: str, side: str) -> None:
        cv = reg(pid, name, role, 1, 2)
        for y in range(32):
            for x in range(16):
                cv.set(x, y, kowloon_concrete_px(cv, x, y, seed=31 if side == "mid" else 47))
        # Upper and lower recessed Kowloon apartment windows (1 warm amber, 1 cool cyan)
        wx0 = 5 if side == "left" else (2 if side == "right" else 3)
        wx1 = wx0 + 8
        for wy0, acc in ((4, "cyan"), (17, "amber")):
            wy1 = wy0 + 8
            cv.frame(wx0 - 1, wy0 - 1, wx1 + 1, wy1 + 1, cv.c("kuro", 1))
            cv.hline(wx0, wx1, wy1 + 1, cv.c("steel", 4))
            for y in range(wy0, wy1 + 1):
                for x in range(wx0, wx1 + 1):
                    if x == wx0 + 4:
                        cv.set(x, y, cv.c("steel", 2))
                    else:
                        cv.set(x, y, cyber_glass_px(cv, x - wx0, y - wy0, accent=acc))
            # AC mini unit under top window
            if wy0 == 4 and side == "mid":
                cv.rect(wx0 + 5, wy1 + 1, wx1, wy1 + 3, cv.c("steel", 3))
                cv.hline(wx0 + 6, wx1 - 1, wy1 + 2, cv.c("kuro", 2))
        paint_neon_spandrel(cv, 0, 15, 28, neon="magenta")
        if side == "left":
            paint_chrome_edge(cv, "left", 0, 31)
        elif side == "right":
            paint_chrome_edge(cv, "right", 0, 31)
        cv.save(parts_dir, pid)

    build_kowloon_wall("cp2_wall_kowloon_l", "구룡 풍화 콘크리트 외벽 좌측", "wall_left", "left")
    build_kowloon_wall("cp2_wall_kowloon_mA", "구룡 풍화 콘크리트 외벽 중앙", "wall_mid", "mid")
    build_kowloon_wall("cp2_wall_kowloon_r", "구룡 풍화 콘크리트 외벽 우측", "wall_right", "right")

    # ==========================================================================
    # 13..15. MEGACORP GUNMETAL CURTAIN-GLASS UPPER WALL (`1x2t`, l / mA / r)
    # ==========================================================================
    def build_megacorp_wall(pid: str, name: str, role: str, side: str) -> None:
        cv = reg(pid, name, role, 1, 2)
        for y in range(32):
            for x in range(16):
                cv.set(x, y, gunmetal_cladding_px(cv, x, y, seed=19))
        # Tall double-tier curtain glass bay
        gx0 = 4 if side == "left" else (1 if side == "right" else 2)
        gx1 = 14 if side == "left" else (11 if side == "right" else 13)
        cv.frame(gx0 - 1, 2, gx1 + 1, 26, cv.c("steel", 3))
        for y in range(3, 26):
            for x in range(gx0, gx1 + 1):
                if y == 14:
                    cv.set(x, y, cv.c("steel", 4))
                elif x == (gx0 + gx1) // 2:
                    cv.set(x, y, cv.c("kuro", 2))
                else:
                    acc = "cyan" if (y < 14 or side != "right") else "magenta"
                    cv.set(x, y, cyber_glass_px(cv, (x - gx0) % 6, (y - 3) % 11, accent=acc))
        paint_neon_spandrel(cv, 0, 15, 28, neon="cyan")
        if side == "left":
            paint_chrome_edge(cv, "left", 0, 31)
        elif side == "right":
            paint_chrome_edge(cv, "right", 0, 31)
        cv.save(parts_dir, pid)

    build_megacorp_wall("cp2_wall_megacorp_l", "메가코프 커튼월 유리 외벽 좌측", "wall_left", "left")
    build_megacorp_wall("cp2_wall_megacorp_mA", "메가코프 커튼월 유리 외벽 중앙", "wall_mid", "mid")
    build_megacorp_wall("cp2_wall_megacorp_r", "메가코프 커튼월 유리 외벽 우측", "wall_right", "right")

    # ==========================================================================
    # 16..18. GROUNDED 1F ARMORED STREET WALL (`1x2t`, l / mA / r — P8 PASS)
    # ==========================================================================
    def build_street_1f_wall(pid: str, name: str, role: str, side: str) -> None:
        cv = reg(pid, name, role, 1, 2, grounded=True)
        for y in range(32):
            for x in range(16):
                cv.set(x, y, gunmetal_cladding_px(cv, x, y, seed=53))
        # Upper neon strip + street-level shop/vent panel
        cv.hline(0, 15, 1, cv.c("steel", 4))
        cv.hline(0, 15, 2, cv.c("teal", 4) if side != "right" else cv.c("pink", 4))
        cv.hline(0, 15, 3, cv.c("kuro", 1))
        wx0 = 5 if side == "left" else (2 if side == "right" else 2)
        wx1 = 14 if side == "left" else (11 if side == "right" else 13)
        cv.frame(wx0 - 1, 6, wx1 + 1, 23, cv.c("kuro", 1))
        for y in range(7, 23):
            for x in range(wx0, wx1 + 1):
                if y < 17:
                    cv.set(x, y, cyber_glass_px(cv, x - wx0, y - 7, accent="cyan" if side != "mid" else "amber"))
                else:
                    # Armored lower louver panel
                    cv.set(x, y, cv.c("steel", 3 if y % 2 == 0 else 2))
        paint_cyber_plinth(cv, 0, 15, 31, seed=41)
        if side == "left":
            paint_chrome_edge(cv, "left", 0, 31, grounded=True)
        elif side == "right":
            paint_chrome_edge(cv, "right", 0, 31, grounded=True)
        cv.save(parts_dir, pid)

    build_street_1f_wall("cp2_wall_1f_l", "사이버 1층 장갑 상가 외벽 좌측", "wall_left", "left")
    build_street_1f_wall("cp2_wall_1f_mA", "사이버 1층 장갑 상가 외벽 중앙", "wall_mid", "mid")
    build_street_1f_wall("cp2_wall_1f_r", "사이버 1층 장갑 상가 외벽 우측", "wall_right", "right")

    # ==========================================================================
    # 19..21. CONTINUOUS NEON FASCIA CORNICE BAND (`1x1t`, l / m / r)
    # ==========================================================================
    def build_neon_band(pid: str, name: str, role: str, side: str) -> None:
        cv = reg(pid, name, role, 1, 1)
        for y in range(16):
            for x in range(16):
                cv.set(x, y, gunmetal_cladding_px(cv, x, y, seed=71))
        # Twin glowing neon tubes (cyan top + magenta bottom)
        cv.hline(0, 15, 3, cv.c("kuro", 1))
        cv.hline(0, 15, 4, cv.c("steel", 5))
        cv.hline(0, 15, 5, cv.c("teal", 5))
        cv.hline(0, 15, 6, cv.c("teal", 3))
        cv.hline(0, 15, 7, cv.c("kuro", 2))
        cv.hline(0, 15, 10, cv.c("pink", 4))
        cv.hline(0, 15, 11, cv.c("pink", 2))
        cv.hline(0, 15, 12, cv.c("kuro", 1))
        if side == "left":
            cv.vline(0, 0, 15, cv.c("kuro", 1))
            cv.vline(1, 0, 15, cv.c("steel", 5))
        elif side == "right":
            cv.vline(14, 0, 15, cv.c("steel", 2))
            cv.vline(15, 0, 15, cv.c("kuro", 1))
        cv.save(parts_dir, pid)

    build_neon_band("cp2_band_neon_l", "시안·마젠타 네온 층간 파사드 좌측", "band_left", "left")
    build_neon_band("cp2_band_neon_m", "시안·마젠타 네온 층간 파사드 중앙", "band_mid", "mid")
    build_neon_band("cp2_band_neon_r", "시안·마젠타 네온 층간 파사드 우측", "band_right", "right")

    # ==========================================================================
    # 22..26. STOREFRONTS, CANOPY PORTALS, GARAGE BAY & SHOWCASE WINDOWS
    # ==========================================================================
    # 22. `cp2_portal_megacorp_3w` (3x2 = 48x32)
    cv = reg("cp2_portal_megacorp_3w", "메가코프 슬라이딩 보안 유리 포털 3x2", "portal", 3, 2)
    for y in range(32):
        for x in range(48):
            cv.set(x, y, gunmetal_cladding_px(cv, x, y, seed=83))
    # Overhead armored visor with glowing cyan LED header
    cv.rect(2, 1, 45, 7, cv.c("steel", 2))
    cv.frame(2, 1, 45, 7, cv.c("kuro", 1))
    cv.hline(4, 43, 2, cv.c("steel", 5))
    cv.hline(5, 42, 4, cv.c("teal", 5))
    cv.hline(5, 42, 5, cv.c("teal", 3))
    # Pink side indicator pods
    cv.rect(4, 3, 7, 5, cv.c("pink", 4))
    cv.rect(40, 3, 43, 5, cv.c("pink", 4))
    # Recessed double sliding security glass doors
    cv.frame(7, 8, 40, 29, cv.c("kuro", 1))
    cv.frame(8, 9, 39, 28, cv.c("steel", 4))
    for y in range(10, 28):
        for x in range(9, 39):
            if x in (23, 24):
                cv.set(x, y, cv.c("kuro", 1))
            elif y == 18:
                cv.set(x, y, cv.c("teal", 4))
            else:
                cv.set(x, y, cyber_glass_px(cv, (x - 9) % 14, y - 10, accent="cyan"))
    # Biometric scanner keypad on right jamb
    cv.rect(42, 16, 45, 21, cv.c("kuro", 1))
    cv.rect(43, 17, 44, 18, cv.c("teal", 5))
    cv.set(43, 20, cv.c("pink", 4))
    paint_cyber_plinth(cv, 0, 47, 31, seed=83)
    # Clear dark threshold step directly at door center
    cv.rect(9, 27, 38, 30, cv.c("asphalt", 2))
    cv.hline(9, 38, 28, cv.c("teal", 3))
    cv.hline(9, 38, 31, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp2_portal_megacorp_3w")

    # 23. `cp2_canopy_neon_4w` (4x3 = 64x48) — Glowing 24h Konbini / Nightclub Cantilevered Canopy!
    cv = reg("cp2_canopy_neon_4w", "시안·마젠타 네온 상가 캐노피 포털 4x3", "canopy_portal", 4, 3)
    for y in range(48):
        for x in range(64):
            cv.set(x, y, gunmetal_cladding_px(cv, x, y, seed=91))
    # Cantilevered flat metal awning top (y=0..14) with glowing neon marquee fascia
    cv.rect(1, 1, 62, 13, cv.c("steel", 2))
    cv.frame(1, 1, 62, 13, cv.c("kuro", 1))
    cv.hline(2, 61, 2, cv.c("steel", 5))
    # Ribbed awning roof top
    for x in range(4, 60, 4):
        cv.vline(x, 3, 7, cv.c("kuro", 2))
        cv.vline(x + 1, 3, 7, cv.c("steel", 3))
    # Glowing dual-tone marquee bar (y=8..12)
    cv.rect(3, 8, 60, 12, cv.c("kuro", 1))
    cv.hline(4, 59, 9, cv.c("teal", 5))
    cv.hline(4, 59, 10, cv.c("teal", 4))
    cv.hline(4, 59, 11, cv.c("pink", 4))
    # Pixel neon logo bars inside marquee
    for mx in (12, 18, 26, 32, 40, 48):
        cv.rect(mx, 9, mx + 2, 11, cv.c("coolwhite", 5))
    # Shadow cast under awning
    cv.hline(2, 61, 14, cv.c("kuro", 1))
    cv.hline(2, 61, 15, cv.c("kuro", 2))
    # Left & Right glowing showcase windows (warm amber + neon shelves)
    for wx0, wx1 in ((4, 17), (46, 59)):
        cv.frame(wx0, 17, wx1, 39, cv.c("kuro", 1))
        cv.frame(wx0 + 1, 18, wx1 - 1, 38, cv.c("steel", 4))
        for y in range(19, 38):
            for x in range(wx0 + 2, wx1 - 1):
                if y in (25, 32):
                    cv.set(x, y, cv.c("steel", 3))
                elif y in (23, 24, 30, 31) and (x % 3 != 0):
                    cv.set(x, y, cv.c("teal", 4) if wx0 < 20 else cv.c("pink", 4))
                else:
                    cv.set(x, y, cyber_glass_px(cv, x - wx0, y - 19, accent="amber"))
    # Central wide glass double entrance (x=20..43, y=17..45)
    cv.frame(20, 17, 43, 45, cv.c("kuro", 1))
    cv.frame(21, 18, 42, 44, cv.c("steel", 5))
    for y in range(19, 44):
        for x in range(22, 42):
            if x in (31, 32):
                cv.set(x, y, cv.c("kuro", 1))
            elif y == 30:
                cv.set(x, y, cv.c("pink", 4))
            else:
                cv.set(x, y, cyber_glass_px(cv, (x - 22) % 9, (y - 19) % 12, accent="cyan"))
    # Ground plinth & illuminated entry mat
    paint_cyber_plinth(cv, 0, 63, 47, seed=91)
    cv.rect(21, 43, 42, 46, cv.c("asphalt", 2))
    cv.hline(22, 41, 44, cv.c("teal", 4))
    cv.hline(21, 42, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp2_canopy_neon_4w")

    # 24. `cp2_arcade_garage_3w` (3x2 = 48x32) — Armored Roll-up Shutter Drone/Cyberware Garage Bay
    cv = reg("cp2_arcade_garage_3w", "드론·임플란트 정비 아머드 가라지 셔터 3x2", "arcade_bay", 3, 2)
    for y in range(32):
        for x in range(48):
            cv.set(x, y, kowloon_concrete_px(cv, x, y, seed=67))
    # Heavy steel lintel with warning lamps
    cv.rect(2, 1, 45, 6, cv.c("steel", 2))
    cv.frame(2, 1, 45, 6, cv.c("kuro", 1))
    cv.hline(4, 43, 2, cv.c("steel", 4))
    for lx in (8, 22, 36):
        cv.rect(lx, 3, lx + 3, 4, cv.c("orange", 4))
    # Garage opening (x=5..42, y=7..29): half-raised corrugated steel shutter + dark interior bay
    cv.frame(4, 7, 43, 29, cv.c("kuro", 1))
    for y in range(8, 18):
        col = cv.c("steel", 4 if y % 2 == 0 else 2)
        cv.hline(5, 42, y, col)
    cv.hline(5, 42, 18, cv.c("kuro", 1))
    # Interior recessed bay with subtle cyan bench glow
    cv.rect(5, 19, 42, 28, cv.c("kuro", 2))
    cv.rect(9, 22, 20, 26, cv.c("kuro", 3))
    cv.hline(10, 19, 23, cv.c("teal", 4))
    cv.rect(28, 21, 38, 27, cv.c("steel", 2))
    cv.hline(29, 37, 22, cv.c("pink", 4))
    # Yellow/dark hazard bollards flanking garage opening
    for hx in (1, 44):
        for y in range(18, 29):
            cv.rect(hx, y, hx + 2, y, cv.c("orange", 4) if (y // 2) % 2 == 0 else cv.c("kuro", 1))
    paint_cyber_plinth(cv, 0, 47, 31, seed=67)
    cv.rect(5, 27, 42, 30, cv.c("asphalt", 2))
    cv.hline(5, 42, 31, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp2_arcade_garage_3w")

    # 25. `cp2_win_ramen_store` (2x2 = 32x32) — Glowing Late-Night Ramen/Konbini Showcase Window
    cv = reg("cp2_win_ramen_store", "심야 네온 라멘·콘비니 발광 쇼윈도 2x2", "window", 2, 2)
    for y in range(32):
        for x in range(32):
            cv.set(x, y, kowloon_concrete_px(cv, x, y, seed=103))
    cv.frame(2, 2, 29, 25, cv.c("kuro", 1))
    cv.frame(3, 3, 28, 24, cv.c("steel", 4))
    # Mini neon awning & hanging noren banner
    cv.hline(3, 28, 4, cv.c("pink", 4))
    for nx in (5, 11, 17, 23):
        cv.rect(nx, 5, nx + 4, 9, cv.c("navy", 2))
        cv.hline(nx + 1, nx + 3, 7, cv.c("teal", 4))
    # Warm glowing shop interior below noren
    for y in range(10, 24):
        for x in range(4, 28):
            if y == 19:
                cv.set(x, y, cv.c("steel", 4))
            elif y > 19:
                cv.set(x, y, cv.c("kuro", 3))
            else:
                cv.set(x, y, cyber_glass_px(cv, x - 4, y - 10, accent="amber"))
    # Serving counter ledge
    cv.rect(2, 24, 29, 26, cv.c("steel", 4))
    cv.hline(2, 29, 26, cv.c("kuro", 1))
    paint_cyber_plinth(cv, 0, 31, 31, seed=103)
    cv.save(parts_dir, "cp2_win_ramen_store")

    # 26. `cp2_win_cyber_display` (1x2 = 16x32) — Glowing Cyberware Hologram Showcase Window
    cv = reg("cp2_win_cyber_display", "사이버테크 홀로그램 진열 유리창 1x2", "window", 1, 2)
    for y in range(32):
        for x in range(16):
            cv.set(x, y, gunmetal_cladding_px(cv, x, y, seed=109))
    cv.frame(1, 2, 14, 24, cv.c("kuro", 1))
    cv.frame(2, 3, 13, 23, cv.c("steel", 4))
    for y in range(4, 23):
        for x in range(3, 13):
            cv.set(x, y, cyber_glass_px(cv, x - 3, y - 4, accent="cyan"))
    # Glowing cyan hologram silhouette inside window
    cv.rect(6, 8, 9, 17, cv.c("teal", 5))
    cv.rect(7, 10, 8, 15, cv.c("coolwhite", 5))
    cv.hline(4, 11, 20, cv.c("pink", 4))
    paint_cyber_plinth(cv, 0, 15, 31, seed=109)
    cv.save(parts_dir, "cp2_win_cyber_display")

    # ==========================================================================
    # 27..31. ROOFTOP CYBERPUNK SUPERSTRUCTURES & FACADE ADD-ONS (ZERO CHIMNEYS!)
    # ==========================================================================
    # 27. `cp2_roof_billboard_3w` (3x2 = 48x32) — Steel Truss Rooftop Neon Billboard
    cv = reg("cp2_roof_billboard_3w", "옥상 철골 네온 홀로 빌보드 간판 3x2", "prop_addon", 3, 2)
    # Steel support legs anchored into roof deck
    for lx in (6, 23, 40):
        cv.rect(lx, 20, lx + 2, 30, cv.c("steel", 3))
        cv.vline(lx, 20, 30, cv.c("kuro", 1))
        cv.vline(lx + 2, 20, 30, cv.c("kuro", 1))
    # Cross-bracing
    cv.hline(8, 40, 26, cv.c("steel", 2))
    # Main illuminated billboard frame (x=2..45, y=3..21)
    cv.rect(2, 3, 45, 21, cv.c("kuro", 2))
    cv.frame(2, 3, 45, 21, cv.c("kuro", 1))
    cv.frame(3, 4, 44, 20, cv.c("steel", 4))
    # Vivid cyan + magenta neon border inside frame
    cv.hline(4, 43, 5, cv.c("teal", 5))
    cv.hline(4, 43, 19, cv.c("pink", 4))
    # Stylized geometric neon icon + pixel cyber glyphs
    cv.rect(6, 8, 14, 16, cv.c("navy", 2))
    cv.frame(6, 8, 14, 16, cv.c("teal", 4))
    cv.rect(8, 10, 12, 14, cv.c("pink", 4))
    cv.rect(9, 11, 11, 13, cv.c("coolwhite", 5))
    for gx in (18, 24, 30, 36):
        cv.rect(gx, 9, gx + 3, 10, cv.c("teal", 5))
        cv.rect(gx, 12, gx + 2, 13, cv.c("coolwhite", 5))
        cv.rect(gx, 15, gx + 3, 16, cv.c("pink", 4))
    # Top spotlight lamps
    for sx in (10, 23, 36):
        cv.rect(sx, 1, sx + 2, 2, cv.c("steel", 5))
        cv.set(sx + 1, 3, cv.c("coolwhite", 5))
    cv.save(parts_dir, "cp2_roof_billboard_3w")

    # 28. `cp2_roof_penthouse_2w` (2x2 = 32x32) — Armored Rooftop Bulkhead + Comms Dish & Beacon
    cv = reg("cp2_roof_penthouse_2w", "옥상 장갑 설비실·통신 안테나 타워 2x2", "prop_addon", 2, 2)
    # Antenna mast & red aviation beacon (top-right)
    cv.vline(24, 1, 14, cv.c("steel", 5))
    cv.vline(25, 2, 14, cv.c("kuro", 1))
    cv.rect(23, 1, 25, 2, cv.c("red", 4))
    cv.hline(20, 28, 6, cv.c("steel", 4))
    cv.hline(21, 27, 9, cv.c("teal", 4))
    # Satellite dish (top-left)
    cv.rect(5, 6, 12, 11, cv.c("steel", 4))
    cv.frame(5, 6, 12, 11, cv.c("kuro", 1))
    cv.rect(7, 7, 10, 9, cv.c("coolwhite", 4))
    cv.set(9, 8, cv.c("teal", 5))
    cv.vline(8, 12, 15, cv.c("steel", 3))
    # Flat-topped armored mechanical penthouse box (x=3..28, y=13..30)
    cv.rect(3, 13, 28, 30, cv.c("kuro", 3))
    cv.frame(3, 13, 28, 30, cv.c("kuro", 1))
    # Top deck face of penthouse (3/4 top surface)
    cv.rect(4, 14, 27, 18, cv.c("tarmac", 3))
    cv.hline(4, 27, 14, cv.c("steel", 5))
    cv.hline(4, 27, 19, cv.c("steel", 4))
    cv.hline(4, 27, 20, cv.c("teal", 4))
    # Front armored vent louvers & service hatch
    for vy in (23, 25, 27):
        cv.hline(6, 15, vy, cv.c("steel", 3))
    cv.frame(19, 22, 25, 29, cv.c("kuro", 1))
    cv.rect(20, 23, 24, 28, cv.c("steel", 2))
    cv.set(23, 25, cv.c("pink", 4))
    cv.save(parts_dir, "cp2_roof_penthouse_2w")

    # 29. `cp2_roof_hvac_2w` (2x1 = 32x16) — Industrial Dual-Fan Rooftop HVAC Chiller Unit
    cv = reg("cp2_roof_hvac_2w", "옥상 산업용 듀얼팬 HVAC 냉각기 2x1", "prop_addon", 2, 1)
    cv.rect(2, 2, 29, 14, cv.c("steel", 2))
    cv.frame(2, 2, 29, 14, cv.c("kuro", 1))
    # Top surface with two circular dark exhaust fan grilles
    cv.rect(3, 3, 28, 9, cv.c("steel", 4))
    for cx in (9, 22):
        cv.rect(cx - 3, 4, cx + 3, 8, cv.c("kuro", 2))
        cv.frame(cx - 3, 4, cx + 3, 8, cv.c("kuro", 1))
        cv.hline(cx - 2, cx + 2, 6, cv.c("steel", 3))
        cv.vline(cx, 5, 7, cv.c("steel", 3))
        cv.set(cx, 6, cv.c("teal", 4))
    # Front louvered metal face
    cv.hline(3, 28, 10, cv.c("kuro", 1))
    for x in range(5, 27, 2):
        cv.vline(x, 11, 13, cv.c("kuro", 2))
    cv.set(26, 12, cv.c("pink", 4))
    cv.save(parts_dir, "cp2_roof_hvac_2w")

    # 30. `cp2_prop_blade_sign` (1x2 = 16x32) — Projecting Vertical Tokyo/Kowloon Neon Blade Sign
    cv = reg("cp2_prop_blade_sign", "시안·마젠타 수직 네온 블레이드 간판 1x2", "prop_addon", 1, 2)
    # Mounting brackets on left edge
    cv.hline(0, 3, 6, cv.c("steel", 4))
    cv.hline(0, 3, 25, cv.c("steel", 4))
    # Vertical dark metal lightbox
    cv.rect(3, 2, 13, 29, cv.c("kuro", 2))
    cv.frame(3, 2, 13, 29, cv.c("kuro", 1))
    cv.frame(4, 3, 12, 28, cv.c("pink", 4))
    # Vertical neon katakana/cyber glyphs
    for gy, col in ((6, "coolwhite"), (11, "teal"), (16, "coolwhite"), (21, "pink"), (25, "teal")):
        c = cv.c(col, 5 if col != "pink" else 4)
        cv.hline(6, 10, gy, c)
        cv.vline(8, gy, gy + 2, c)
        cv.set(6, gy + 2, c)
    cv.save(parts_dir, "cp2_prop_blade_sign")

    # 31. `cp2_prop_ac_cables` (1x2 = 16x32) — Wall-Mounted AC Condenser & Conduit Bundle
    cv = reg("cp2_prop_ac_cables", "외벽 실외기·냉각케이블 덕트 소품 1x2", "prop_addon", 1, 2)
    # Vertical cable conduit pipes
    cv.vline(2, 1, 30, cv.c("kuro", 1))
    cv.vline(3, 1, 30, cv.c("steel", 3))
    cv.vline(4, 1, 30, cv.c("teal", 3))
    # Two stacked AC outdoor condenser units
    for ay in (4, 17):
        cv.rect(5, ay, 14, ay + 9, cv.c("steel", 3))
        cv.frame(5, ay, 14, ay + 9, cv.c("kuro", 1))
        cv.hline(6, 13, ay + 1, cv.c("steel", 5))
        cv.rect(7, ay + 3, 11, ay + 7, cv.c("kuro", 2))
        cv.hline(8, 10, ay + 5, cv.c("steel", 4))
        cv.set(13, ay + 3, cv.c("orange", 4))
    cv.save(parts_dir, "cp2_prop_ac_cables")

    return defs


# ------------------------------------------------------------------------------
# Compound Blueprints (8 Crisp Flat-Roof Cyberpunk S/M Street Buildings)
# ------------------------------------------------------------------------------

def deck_macro(x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": "cp2_deck_nw",
        "n": "cp2_deck_n",
        "ne": "cp2_deck_ne",
        "w_edge": "cp2_deck_w",
        "center": "cp2_deck_c",
        "e_edge": "cp2_deck_e",
        "sw": "cp2_deck_sw",
        "s": "cp2_deck_s",
        "se": "cp2_deck_se",
    }


def wall_run(
    x: int,
    y: int,
    w: int,
    *,
    left: str,
    mid: str,
    right: str,
) -> dict[str, Any]:
    return {"macro": "wall_span", "x": x, "y": y, "w": w, "left": left, "mids": [mid], "right": right}


def kowloon_wall(x: int, y: int, w: int, left: str = "cp2_wall_kowloon_l", right: str = "cp2_wall_kowloon_r") -> dict[str, Any]:
    return wall_run(x, y, w, left=left, mid="cp2_wall_kowloon_mA", right=right)


def corp_wall(x: int, y: int, w: int, left: str = "cp2_wall_megacorp_l", right: str = "cp2_wall_megacorp_r") -> dict[str, Any]:
    return wall_run(x, y, w, left=left, mid="cp2_wall_megacorp_mA", right=right)


def street_1f(x: int, y: int, w: int, left: str = "cp2_wall_1f_l", right: str = "cp2_wall_1f_r") -> dict[str, Any]:
    return wall_run(x, y, w, left=left, mid="cp2_wall_1f_mA", right=right)


def neon_band(x: int, y: int, w: int) -> dict[str, Any]:
    return wall_run(x, y, w, left="cp2_band_neon_l", mid="cp2_band_neon_m", right="cp2_band_neon_r")


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. Kowloon Neon Late-Night Ramen Block (5x7, canopy_annex)
        {
            "id": "cp-bgen-kowloon-ramen-block",
            "name": "구룡 네온 심야 라멘 블록",
            "topology": "canopy_annex",
            "tier": "small",
            "w": 5,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "심야 라멘", "en": "CYBER RAMEN", "ja": "電脳ラーメン", "zh": "霓虹拉面"},
            "description": "평옥상 HVAC 냉각기·수직 네온 블레이드 간판과 1층 발광 라멘 쇼윈도·네온 캐노피를 갖춘 5×7 구룡 심야 라멘 상가 블록.",
            "tags": ["cyberpunk", "ramen", "kowloon", "shophouse", "small"],
            "stamps": [
                deck_macro(0, 1, 5, 2),
                {"part": "cp2_roof_penthouse_2w", "x": 2, "y": 0},
                {"part": "cp2_roof_hvac_2w", "x": 0, "y": 1},
                kowloon_wall(0, 3, 5),
                street_1f(0, 5, 5),
                {"part": "cp2_canopy_neon_4w", "x": 0, "y": 4},
                {"part": "cp2_prop_blade_sign", "x": 4, "y": 3},
            ],
        },
        # 2. Back-Alley Cyan Ripperdoc Parlor (6x6, canopy_annex)
        {
            "id": "cp-bgen-ripperdoc-parlor",
            "name": "시안 네온 뒷골목 리퍼닥 시술소",
            "topology": "canopy_annex",
            "tier": "small",
            "w": 6,
            "h": 6,
            "door": {"dx": 2, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 3, "w": 2, "h": 1},
            "labels": {"ko": "리퍼닥 시술소", "en": "RIPPERDOC", "ja": "リパードク", "zh": "义体诊所"},
            "description": "옥상 장갑 설비실·안테나와 시안 네온 띠장, 슬라이딩 보안 유리문·홀로그램 진열창을 갖춘 6×6 뒷골목 리퍼닥 시술소.",
            "tags": ["cyberpunk", "ripperdoc", "clinic", "alley", "small"],
            "stamps": [
                deck_macro(0, 1, 6, 2),
                {"part": "cp2_roof_penthouse_2w", "x": 3, "y": 0},
                corp_wall(0, 3, 6),
                street_1f(0, 4, 6),
                {"part": "cp2_portal_megacorp_3w", "x": 1, "y": 4},
                {"part": "cp2_win_cyber_display", "x": 4, "y": 4},
                {"part": "cp2_prop_ac_cables", "x": 0, "y": 3},
            ],
        },
        # 3. 24h Neon Cyber Konbini (6x7, canopy_annex)
        {
            "id": "cp-bgen-neon-konbini-24h",
            "name": "24시 네온 사이버 편의점 콘비니",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 6,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 3, "h": 1},
            "labels": {"ko": "24시 콘비니", "en": "24H KONBINI", "ja": "電脳コンビニ", "zh": "24时便利店"},
            "description": "옥상 대형 네온 홀로 빌보드와 커튼월 상층부, 4칸 발광 캐노피 입구·쇼윈도가 이어진 6×7 24시 사이버 편의점.",
            "tags": ["cyberpunk", "konbini", "convenience", "shop", "small"],
            "stamps": [
                deck_macro(0, 1, 6, 2),
                {"part": "cp2_roof_billboard_3w", "x": 1, "y": 0},
                corp_wall(0, 3, 6),
                street_1f(0, 5, 6),
                {"part": "cp2_canopy_neon_4w", "x": 0, "y": 4},
                {"part": "cp2_win_ramen_store", "x": 4, "y": 5},
                {"part": "cp2_prop_blade_sign", "x": 5, "y": 3},
            ],
        },
        # 4. Kowloon 3F Cyber Pawnshop & Chip Shop (6x7, asymmetric_tower_l)
        {
            "id": "cp-bgen-cyber-pawnshop",
            "name": "구룡 3층 사이버 전당포·칩숍",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 6,
            "h": 7,
            "door": {"dx": 1, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 2, "h": 1},
            "labels": {"ko": "사이버 전당포", "en": "CHIP PAWN", "ja": "電脳質屋", "zh": "赛博当铺"},
            "description": "우측 단차 콘크리트 설비 타워와 옥상 HVAC·수직 블레이드 간판, 1층 보안 유리 입구·칩 진열창을 갖춘 6×7 전당포.",
            "tags": ["cyberpunk", "pawnshop", "chips", "kowloon", "medium"],
            "stamps": [
                # Left 2-storey concrete block (x=0..3, y=2..6)
                deck_macro(0, 2, 4, 2),
                {"part": "cp2_roof_hvac_2w", "x": 1, "y": 2},
                kowloon_wall(0, 4, 4, right="cp2_wall_kowloon_mA"),
                street_1f(0, 5, 4, right="cp2_wall_1f_mA"),
                # Right stepped 3-storey tower wing (x=4..5, y=0..6)
                deck_macro(4, 1, 2, 2),
                {"part": "cp2_roof_penthouse_2w", "x": 4, "y": 0},
                kowloon_wall(4, 3, 2, left="cp2_wall_kowloon_mA"),
                street_1f(4, 5, 2, left="cp2_wall_1f_mA"),
                {"part": "cp2_portal_megacorp_3w", "x": 0, "y": 5},
                {"part": "cp2_win_cyber_display", "x": 4, "y": 5},
                {"part": "cp2_prop_blade_sign", "x": 3, "y": 3},
            ],
        },
        # 5. Netrunner Cyberdeck Cafe & PC-Bang (7x7, canopy_annex)
        {
            "id": "cp-bgen-netrunner-cafe",
            "name": "넷러너 사이버덱 카페·PC방",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 7,
            "h": 7,
            "door": {"dx": 2, "dy": 6, "w": 3, "h": 1},
            "signSlot": {"dx": 2, "dy": 4, "w": 3, "h": 1},
            "labels": {"ko": "넷러너 카페", "en": "NET CAFE", "ja": "ネットカフェ", "zh": "黑客网咖"},
            "description": "옥상 대형 네온 홀로 빌보드와 2층 메가코프 커튼월 유리, 시안·마젠타 네온 파사드 띠장과 중앙 보안 포털을 갖춘 7×7 넷카페.",
            "tags": ["cyberpunk", "netrunner", "cafe", "pcbang", "medium"],
            "stamps": [
                deck_macro(0, 1, 7, 2),
                {"part": "cp2_roof_billboard_3w", "x": 2, "y": 0},
                corp_wall(0, 3, 7),
                neon_band(0, 4, 7),
                street_1f(0, 5, 7),
                {"part": "cp2_portal_megacorp_3w", "x": 2, "y": 5},
                {"part": "cp2_win_cyber_display", "x": 1, "y": 5},
                {"part": "cp2_win_cyber_display", "x": 5, "y": 5},
                {"part": "cp2_prop_ac_cables", "x": 6, "y": 3},
            ],
        },
        # 6. Drone & Cyberware Repair Garage (8x7, arcade_hall)
        {
            "id": "cp-bgen-drone-repair-garage",
            "name": "드론·임플란트 정비 가라지 공방",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 3, "h": 1},
            "labels": {"ko": "드론 정비고", "en": "DRONE GARAGE", "ja": "ドローン整備", "zh": "无人机车库"},
            "description": "평옥상 듀얼 HVAC·통신 설비실과 좌측 아머드 롤업 셔터 정비 베이, 우측 보안 출입 포털을 결합한 8×7 산업형 정비 공방.",
            "tags": ["cyberpunk", "garage", "drone", "workshop", "medium"],
            "stamps": [
                deck_macro(0, 1, 8, 2),
                {"part": "cp2_roof_hvac_2w", "x": 1, "y": 1},
                {"part": "cp2_roof_penthouse_2w", "x": 5, "y": 0},
                kowloon_wall(0, 3, 8),
                street_1f(0, 5, 8),
                {"part": "cp2_arcade_garage_3w", "x": 1, "y": 5},
                {"part": "cp2_portal_megacorp_3w", "x": 4, "y": 5},
                {"part": "cp2_prop_ac_cables", "x": 0, "y": 3},
                {"part": "cp2_prop_blade_sign", "x": 7, "y": 3},
            ],
        },
        # 7. Synthwave Braindance Neon Bar (7x8, asymmetric_tower_l)
        {
            "id": "cp-bgen-synth-bd-bar",
            "name": "신스웨이브 브레인댄스 네온 바",
            "topology": "asymmetric_tower_l",
            "tier": "medium",
            "w": 7,
            "h": 8,
            "door": {"dx": 3, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 5, "w": 3, "h": 1},
            "labels": {"ko": "신스 BD 바", "en": "SYNTH BAR", "ja": "シンセバー", "zh": "合成酒吧"},
            "description": "좌측 3층 비대칭 글래스 타워와 옥상 네온 빌보드, 층간 마젠타·시안 발광 띠장과 4칸 네온 클럽 캐노피 입구를 갖춘 7×8 나이트 바.",
            "tags": ["cyberpunk", "bar", "braindance", "nightclub", "medium"],
            "stamps": [
                # Left 3-storey narrow neon glass tower (x=0..2, y=0..7)
                deck_macro(0, 1, 3, 2),
                {"part": "cp2_roof_penthouse_2w", "x": 0, "y": 0},
                corp_wall(0, 3, 3, right="cp2_wall_megacorp_mA"),
                neon_band(0, 5, 3),
                street_1f(0, 6, 3, right="cp2_wall_1f_mA"),
                # Right 2-storey bar hall + rooftop billboard + 4w glowing canopy (x=3..6, y=2..7)
                deck_macro(3, 2, 4, 2),
                {"part": "cp2_roof_billboard_3w", "x": 3, "y": 1},
                corp_wall(3, 4, 4, left="cp2_wall_megacorp_mA"),
                street_1f(3, 6, 4, left="cp2_wall_1f_mA"),
                {"part": "cp2_canopy_neon_4w", "x": 2, "y": 5},
                {"part": "cp2_prop_blade_sign", "x": 0, "y": 3},
                {"part": "cp2_prop_blade_sign", "x": 6, "y": 4},
            ],
        },
        # 8. Megacorp Street Medi-Mart Courtyard (8x8, courtyard_u)
        {
            "id": "cp-bgen-corp-medimart",
            "name": "메가코프 스트리트 메디마트 중정관",
            "topology": "courtyard_u",
            "tier": "medium",
            "w": 8,
            "h": 8,
            "door": {"dx": 3, "dy": 5, "w": 2, "h": 1},
            "signSlot": {"dx": 2, "dy": 3, "w": 4, "h": 1},
            "labels": {"ko": "메디마트", "en": "MEDI-MART", "ja": "メディマート", "zh": "医疗商城"},
            "description": "ㄷ자 평옥상 메가코프 커튼월 좌우 윙이 중앙 후퇴 보안 유리 포털과 전면 광장을 감싸는 8×8 메디마트 중정관.",
            "tags": ["cyberpunk", "megacorp", "medimart", "courtyard", "medium"],
            "passableCells": [
                [2, 6], [3, 6], [4, 6], [5, 6],
                [2, 7], [3, 7], [4, 7], [5, 7],
            ],
            "stamps": [
                # U-shaped continuous flat roof deck (North 0..7 y=0..2 + West 0..1 y=0..5 + East 6..7 y=0..5)
                deck_macro(0, 1, 8, 2),
                deck_macro(0, 1, 2, 5),
                deck_macro(6, 1, 2, 5),
                {"part": "cp2_deck_n", "x": 1, "y": 1},
                {"part": "cp2_deck_n", "x": 6, "y": 1},
                {"part": "cp2_deck_c", "x": 1, "y": 2},
                {"part": "cp2_deck_c", "x": 6, "y": 2},
                {"part": "cp2_roof_billboard_3w", "x": 2, "y": 0},
                # Recessed North main facade & automated portal (x=2..5, y=3..5)
                corp_wall(2, 3, 4, left="cp2_wall_megacorp_mA", right="cp2_wall_megacorp_mA"),
                street_1f(2, 4, 4, left="cp2_wall_1f_mA", right="cp2_wall_1f_mA"),
                {"part": "cp2_portal_megacorp_3w", "x": 2, "y": 4},
                # Flanking West & East wings (y=6..7)
                street_1f(0, 6, 2),
                street_1f(6, 6, 2),
                {"part": "cp2_win_cyber_display", "x": 0, "y": 6},
                {"part": "cp2_win_cyber_display", "x": 7, "y": 6},
            ],
        },
    ]


def main() -> None:
    KIT_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_parts(PARTS_DIR)
    compounds = build_compounds()
    doc = {
        "kitId": "cyberpunk-city-bgen-v2",
        "title": "사이버펑크 시티(cyberpunk_city) 평옥상 조립형 중소형(S·M) 스트리트 건축 키트 v2",
        "summary": "구룡 라멘 블록·리퍼닥 시술소·24시 콘비니·사이버 전당포·넷러너 카페·드론 정비고·신스 BD 바·메디마트 8종 + 31종 평옥상 모듈 부품",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/fable-city.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["cyberpunk", "neon", "flat-roof", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }
    kit_path = KIT_DIR / "kit.json"
    kit_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w01_cp_street_bgen] wrote {len(parts)} flat-roof cyberpunk parts & {len(compounds)} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
