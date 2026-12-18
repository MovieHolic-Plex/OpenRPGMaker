#!/usr/bin/env python3
"""Wave-4 Sci-Fi Station Modular Building Kit (`sf-station-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 architectural parts locked 100% to
`harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`)
and assembles 5 multi-topology L/XL Orbital & Planetary Colony compounds:
  1. `sf-bgen-orbital-command-hub`     (`cruciform_portico`, XL 15x11)
  2. `sf-bgen-twin-airlock-modules`    (`skybridge_twin`,    L  14x10)
  3. `sf-bgen-hydroponic-biodome-quad` (`cloister_quad`,     L  12x10)
  4. `sf-bgen-shuttle-gantry-hangar`   (`canopy_annex`,      L  13x9)
  5. `sf-bgen-fusion-reactor-terrace`  (`terrace_acropolis`, L  13x10)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
KIT_DIR = ROOT / "tiledata" / "sf-station" / "bgen-v1"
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
# NASA-Punk / Orbital Titanium Hull Shaders
# ------------------------------------------------------------------------------

def titanium_hull_px(cv: PartCanvas, x: int, y: int, seed: int = 17) -> Color:
    """Ceramic-white & brushed titanium pressurized spacecraft hull plates."""
    course = y // 7
    ry = y % 7
    bx = (x + (course % 2) * 8) % 16
    hh = hhash(x // 8, course, seed)
    if ry == 6 or bx == 0:
        return cv.c("coolwhite", 2)
    if ry == 0 and 1 <= bx <= 14:
        return cv.c("white", 6 if hh % 3 == 0 else 5)
    if hh % 8 == 0:
        return cv.c("coolwhite", 3)
    return cv.c("coolwhite", 4 if ry <= 3 else 3)


def bio_glass_px(cv: PartCanvas, lx: int, ly: int) -> Color:
    """Pressurized cyan-emerald hydroponic dome glazing."""
    if lx == 0 or ly == 0:
        return cv.c("teal", 1)
    diag = lx + ly
    if diag in (3, 4):
        return cv.c("glass", 6)
    if diag in (5, 10):
        return cv.c("teal", 4)
    return cv.c("teal", 2 if lx > 4 else 3)


def paint_hull_ring_band(cv: PartCanvas, x0: int, x1: int, y_top: int = 28, right_shaded: bool = False) -> None:
    """4px bolted titanium pressure-ring collar with aerospace-orange trim."""
    for x in range(x0, x1 + 1):
        rs = right_shaded and x >= x1 - 2
        bolt = (x % 6 == 3)
        cv.set(x, y_top, cv.c("white", 4 if rs else 6))
        cv.set(x, y_top + 1, cv.c("orange", 3 if rs else (4 if not bolt else 2)))
        cv.set(x, y_top + 2, cv.c("coolwhite", 2 if rs else 3))
        cv.set(x, y_top + 3, cv.c("steel", 2))


def paint_lunar_plinth(cv: PartCanvas, x0: int, x1: int, y_bot: int, seed: int = 29) -> None:
    """Dark hydraulic landing-pad skirt & basalt anchor (`botLum <= 50`, P8 PASS)."""
    y0 = y_bot - 5
    for x in range(x0, x1 + 1):
        strut = ((x + seed) % 8 in (0, 1))
        cv.set(x, y0, cv.c("steel", 4 if strut else 3))
        cv.set(x, y0 + 1, cv.c("steel", 2))
        cv.set(x, y0 + 2, cv.c("pavement", 1))
        cv.set(x, y0 + 3, cv.c("kuro", 2))
        cv.set(x, y0 + 4, cv.c("asphalt", 1))
        cv.set(x, y0 + 5, cv.c("kuro", 1 if not strut else 2))


def paint_bulkhead_edge(cv: PartCanvas, side: str, y0: int, y1: int, grounded: bool = False) -> None:
    y_lim = (y1 - 5) if grounded else (y1 - 3)
    for y in range(y0, y_lim + 1):
        clamp = (y % 8 == 4)
        if side == "left":
            cv.set(0, y, cv.c("steel", 1))
            cv.set(1, y, cv.c("white", 6 if not clamp else 3))
            cv.set(2, y, cv.c("coolwhite", 4))
            cv.set(3, y, cv.c("steel", 3))
        else:
            w = cv.w
            cv.set(w - 4, y, cv.c("coolwhite", 4 if not clamp else 2))
            cv.set(w - 3, y, cv.c("coolwhite", 2))
            cv.set(w - 2, y, cv.c("steel", 2))
            cv.set(w - 1, y, cv.c("steel", 1))


# ------------------------------------------------------------------------------
# Part Generation (30 Crisp Modular Parts)
# ------------------------------------------------------------------------------

def generate_parts(parts_dir: Path) -> list[dict[str, Any]]:
    parts_dir.mkdir(parents=True, exist_ok=True)
    R = load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, name: str, role: str, tw: int, th: int, **extra: Any) -> PartCanvas:
        defs.append({"id": pid, "name": name, "file": f"{pid}.png", "role": role, "w": tw, "h": th, **extra})
        return PartCanvas(tw, th, R)

    # ==========================================================================
    # 1..9. 9-SLICE CERAMIC-TITANIUM HULL ROOF DECK (`1x1t`, 9 parts)
    # ==========================================================================
    def fill_hull_deck(cv: PartCanvas, x0: int, y0: int, x1: int, y1: int, sh_n: bool = False, sh_w: bool = False) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dn = (y - y0) if sh_n else 99
                dw = (x - x0) if sh_w else 99
                dm = min(dn, dw)
                if dm == 0:
                    col = cv.c("steel", 3)
                elif dm == 1:
                    col = cv.c("coolwhite", 1)
                else:
                    seam_v = (x == 8 and y in (0, 4, 8, 12, 15))
                    seam_h = (y == 8 and x in (0, 4, 8, 12, 15))
                    if x == 9 and y == 9:
                        col = cv.c("white", 5)
                    elif seam_v or seam_h:
                        col = cv.c("coolwhite", 1)
                    else:
                        col = cv.c("coolwhite", 2 if (x + y) % 10 != 0 else 3)
                cv.set(x, y, col)

    def sf_cop_n(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            cv.set(x, 0, cv.c("steel", 1))
            cv.set(x, 1, cv.c("white", 6 if x % 8 != 0 else 4))
            cv.set(x, 2, cv.c("coolwhite", 4))
            cv.set(x, 3, cv.c("orange", 4) if x in (6, 7, 8, 9) else cv.c("steel", 3))

    def sf_cop_w(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            cv.set(0, y, cv.c("steel", 1))
            cv.set(1, y, cv.c("white", 5 if y % 8 != 0 else 3))
            cv.set(2, y, cv.c("coolwhite", 3))
            cv.set(3, y, cv.c("steel", 3))

    def sf_cop_e(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            cv.set(11, y, cv.c("steel", 3))
            cv.set(12, y, cv.c("white", 5 if y % 8 != 0 else 3))
            cv.set(13, y, cv.c("coolwhite", 3))
            cv.set(14, y, cv.c("steel", 2))
            cv.set(15, y, cv.c("steel", 1))

    def sf_cop_s(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            cv.set(x, 11, cv.c("coolwhite", 1))
            cv.set(x, 12, cv.c("white", 6 if x % 8 != 0 else 4))
            cv.set(x, 13, cv.c("orange", 4 if x % 6 != 0 else 3))
            cv.set(x, 14, cv.c("coolwhite", 3))
            cv.set(x, 15, cv.c("steel", 2))

    cv = reg("sf_deck_nw", "궤도 티타늄 루프데크 북서", "deck_corner", 1, 1)
    fill_hull_deck(cv, 4, 4, 15, 15, sh_n=True, sh_w=True)
    sf_cop_n(cv, 0, 15); sf_cop_w(cv, 0, 15)
    cv.set(0, 0, cv.c("steel", 1)); cv.hline(1, 3, 1, cv.c("white", 6)); cv.vline(1, 1, 3, cv.c("white", 6))
    cv.save(parts_dir, "sf_deck_nw")

    cv = reg("sf_deck_n", "궤도 티타늄 루프데크 북측", "deck_edge", 1, 1)
    fill_hull_deck(cv, 0, 4, 15, 15, sh_n=True)
    sf_cop_n(cv, 0, 15)
    cv.save(parts_dir, "sf_deck_n")

    cv = reg("sf_deck_ne", "궤도 티타늄 루프데크 북동", "deck_corner", 1, 1)
    fill_hull_deck(cv, 0, 4, 10, 15, sh_n=True)
    sf_cop_n(cv, 0, 15); sf_cop_e(cv, 1, 15)
    cv.set(15, 0, cv.c("steel", 1))
    cv.save(parts_dir, "sf_deck_ne")

    cv = reg("sf_deck_w", "궤도 티타늄 루프데크 서측", "deck_edge", 1, 1)
    fill_hull_deck(cv, 4, 0, 15, 15, sh_w=True)
    sf_cop_w(cv, 0, 15)
    cv.save(parts_dir, "sf_deck_w")

    cv = reg("sf_deck_c", "궤도 티타늄 루프데크 중앙", "deck_fill", 1, 1)
    fill_hull_deck(cv, 0, 0, 15, 15)
    cv.save(parts_dir, "sf_deck_c")

    cv = reg("sf_deck_e", "궤도 티타늄 루프데크 동측", "deck_edge", 1, 1)
    fill_hull_deck(cv, 0, 0, 10, 15)
    sf_cop_e(cv, 0, 15)
    cv.save(parts_dir, "sf_deck_e")

    cv = reg("sf_deck_sw", "궤도 티타늄 루프데크 남서", "deck_corner", 1, 1)
    fill_hull_deck(cv, 4, 0, 15, 10, sh_w=True)
    sf_cop_w(cv, 0, 14); sf_cop_s(cv, 1, 15)
    cv.vline(0, 11, 15, cv.c("steel", 1))
    cv.save(parts_dir, "sf_deck_sw")

    cv = reg("sf_deck_s", "궤도 티타늄 루프데크 남측", "deck_edge", 1, 1)
    fill_hull_deck(cv, 0, 0, 15, 10)
    sf_cop_s(cv, 0, 15)
    cv.save(parts_dir, "sf_deck_s")

    cv = reg("sf_deck_se", "궤도 티타늄 루프데크 남동", "deck_corner", 1, 1)
    fill_hull_deck(cv, 0, 0, 10, 10)
    sf_cop_e(cv, 0, 14); sf_cop_s(cv, 0, 14)
    cv.vline(15, 11, 15, cv.c("steel", 1))
    cv.save(parts_dir, "sf_deck_se")

    # ==========================================================================
    # 10..13. PRESSURIZED TITANIUM HULL & VIEWPORT BAYS (`1x2t`, 4 parts)
    # ==========================================================================
    def build_hull_wall(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(28):
            for x in range(16):
                cv.set(x, y, cv.c("steel", 2) if y == 0 else titanium_hull_px(cv, x, y, seed))
        if variant == "A":
            # Chamfered octagonal spacecraft viewport (`x=3..12, y=5..22`)
            for y in range(5, 23):
                for x in range(3, 13):
                    dx = min(x - 3, 12 - x)
                    dy = min(y - 5, 22 - y)
                    if dx + dy < 2:
                        continue
                    if dx == 0 or dy == 0 or dx + dy == 2:
                        cv.set(x, y, cv.c("steel", 2))
                    else:
                        diag = (x - 4) + (y - 6)
                        if diag in (3, 4):
                            cv.set(x, y, cv.c("glass", 6))
                        elif diag == 5:
                            cv.set(x, y, cv.c("blue", 4))
                        else:
                            cv.set(x, y, cv.c("blue", 2 if x < 8 else 1))
        else:
            # Variant B: Cobalt solar-radiator fin grid + NASA orange hull marking
            cv.rect(3, 4, 12, 19, cv.c("steel", 2))
            for y in range(5, 19):
                for x in range(4, 12):
                    if y in (9, 14) or x == 8:
                        cv.set(x, y, cv.c("steel", 4))
                    else:
                        cv.set(x, y, cv.c("blue", 4 if (x + y) % 4 == 0 else 2))
            cv.hline(3, 12, 22, cv.c("orange", 4))
            cv.hline(3, 12, 23, cv.c("orange", 3))
        paint_hull_ring_band(cv, 0, 15, y_top=28, right_shaded=(mode == "right"))
        if mode in ("left", "right"):
            paint_bulkhead_edge(cv, mode, 0, 31, grounded=False)

    for pid, nm, rl, md, vr, sd in [
        ("sf_wall_hull_l", "궤도 티타늄 모듈 외벽 좌측", "wall_left", "left", "A", 11),
        ("sf_wall_hull_mA", "궤도 팔각 뷰포트 모듈 외벽 A", "wall_mid", "mid", "A", 23),
        ("sf_wall_hull_mB", "궤도 태양광 방열판 모듈 외벽 B", "wall_mid", "mid", "B", 37),
        ("sf_wall_hull_r", "궤도 티타늄 모듈 외벽 우측", "wall_right", "right", "A", 53),
    ]:
        cv = reg(pid, nm, rl, 1, 2)
        build_hull_wall(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 14..15. HYDROPONIC BIO-GLASS GREENHOUSE BAYS (`1x2t`, 2 wall_mid parts)
    # ==========================================================================
    def build_bio_wall(cv: PartCanvas, variant: str, seed: int) -> None:
        for y in range(28):
            for x in range(16):
                cv.set(x, y, titanium_hull_px(cv, x, y, seed))
        # Wide pressurized cyan greenhouse window (`x=1..14, y=3..26`) with lush green crop racks!
        cv.rect(1, 3, 14, 26, cv.c("steel", 2))
        for y in range(4, 26):
            for x in range(2, 14):
                if y == 14:
                    cv.set(x, y, cv.c("white", 5))
                elif y in (5, 16) and 4 <= x <= 11:
                    # Warm grow-light LED bar above hydroponic trays!
                    cv.set(x, y, cv.c("yellow", 5))
                elif y in (10, 11, 12, 21, 22, 23) and 3 <= x <= 12:
                    # Lush hydroponic emerald foliage trays (`윗면` tray + plants!)
                    if y in (12, 23):
                        cv.set(x, y, cv.c("coolwhite", 4))
                    else:
                        leaf_idx = 5 if (x + y + (0 if variant == "A" else 2)) % 3 == 0 else 4
                        cv.set(x, y, cv.c("foliage", leaf_idx) if variant == "A" else cv.c("green", leaf_idx - 1))
                else:
                    cv.set(x, y, bio_glass_px(cv, x - 2, y - 4))
        paint_hull_ring_band(cv, 0, 15, y_top=28)

    for pid, nm, vr, sd in [
        ("sf_wall_bio_mA", "수경재배 청록 글래스 배양벽 A", "A", 67),
        ("sf_wall_bio_mB", "수경재배 산소조류 글래스 배양벽 B", "B", 89),
    ]:
        cv = reg(pid, nm, "wall_mid", 1, 2)
        build_bio_wall(cv, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 16..19. 1F GROUNDED HYDRAULIC STRUT & O2-TANK SKIRT BAYS (`1x2t`, P8 PASS)
    # ==========================================================================
    def build_base_wall(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(26):
            for x in range(16):
                cv.set(x, y, titanium_hull_px(cv, x, y, seed))
        if variant == "A":
            # Twin vertical O2 / N2 life-support pressure cylinders (`x=3..6` blue, `x=9..12` orange)
            cv.rect(2, 4, 13, 22, cv.c("steel", 2))
            for cx0, rmp in [(3, "blue"), (9, "orange")]:
                cv.rect(cx0, 6, cx0 + 3, 20, cv.c(rmp, 3))
                cv.vline(cx0 + 1, 6, 20, cv.c(rmp, 5))
                cv.hline(cx0, cx0 + 3, 5, cv.c("white", 5))
                cv.hline(cx0, cx0 + 3, 13, cv.c("steel", 4))
        else:
            # Heavy ribbed airlock service hatch + status beacon
            cv.rect(3, 5, 12, 23, cv.c("steel", 2))
            cv.frame(4, 6, 11, 22, cv.c("coolwhite", 4))
            for y in range(8, 21, 3):
                cv.hline(5, 10, y, cv.c("steel", 4))
            cv.rect(6, 9, 9, 11, cv.c("teal", 5))
        paint_lunar_plinth(cv, 0, 15, 31, seed=seed)
        if mode in ("left", "right"):
            paint_bulkhead_edge(cv, mode, 0, 31, grounded=True)

    for pid, nm, rl, md, vr, sd in [
        ("sf_wall_base_l", "궤도 1층 유압기단 외벽 좌측", "wall_left", "left", "A", 101),
        ("sf_wall_base_mA", "궤도 1층 산소탱크 기단벽 A", "wall_mid", "mid", "A", 113),
        ("sf_wall_base_mB", "궤도 1층 점검해치 기단벽 B", "wall_mid", "mid", "B", 127),
        ("sf_wall_base_r", "궤도 1층 유압기단 외벽 우측", "wall_right", "right", "A", 139),
    ]:
        cv = reg(pid, nm, rl, 1, 2, grounded=True)
        build_base_wall(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 20. ORBITAL DELTA-RING PICTOGRAM SIGNBOARD (`3x1t`, centered on 5w!)
    # ==========================================================================
    cv = reg("sf_sign_orbital_3w", "궤도 사령부 픽토그램 현판 3w", "prop_addon", 3, 1)
    cv.rect(8, 2, 39, 13, cv.c("steel", 1))
    cv.frame(9, 3, 38, 12, cv.c("white", 5))
    cv.rect(10, 4, 37, 11, cv.c("navy", 1))
    # Ringed planet + aerospace orange orbital arc pictogram (zero text)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                cv.set(24 + dx, 7 + dy, cv.c("teal", 5 if dx + dy <= 0 else 3))
    cv.hline(16, 32, 7, cv.c("orange", 5))
    cv.set(15, 8, cv.c("orange", 4)); cv.set(33, 6, cv.c("orange", 4))
    cv.save(parts_dir, "sf_sign_orbital_3w")

    # ==========================================================================
    # 21. BIODOME LEAF-DROPLET PICTOGRAM SIGNBOARD (`2x1t`, centered on 4w!)
    # ==========================================================================
    cv = reg("sf_sign_bio_2w", "바이오돔 수경재배 픽토그램 현판 2w", "prop_addon", 2, 1)
    cv.rect(1, 2, 30, 13, cv.c("steel", 1))
    cv.frame(2, 3, 29, 12, cv.c("white", 5))
    cv.rect(3, 4, 28, 11, cv.c("teal", 1))
    # Twin emerald sprout leaves + cyan O2 ring
    cv.rect(14, 5, 17, 10, cv.c("foliage", 6))
    cv.rect(10, 6, 13, 8, cv.c("green", 4))
    cv.rect(18, 6, 21, 8, cv.c("teal", 5))
    cv.save(parts_dir, "sf_sign_bio_2w")

    # ==========================================================================
    # 22. MONUMENTAL OCTAGONAL AIRLOCK PORTAL (`5x3t` = 80x48px, grounded=True)
    # ==========================================================================
    cv = reg("sf_portal_airlock_5w", "궤도 대형 팔각 에어록 포털 5w", "grand_portal", 5, 3, grounded=True)
    for y in range(42):
        for x in range(80):
            cv.set(x, y, titanium_hull_px(cv, x, y, 47))
    paint_lunar_plinth(cv, 0, 79, 47, seed=47)
    # Projecting ceramic-titanium airlock collar hood (`y=0..9`)
    cv.rect(3, 0, 76, 9, cv.c("white", 5))
    cv.frame(3, 0, 76, 9, cv.c("steel", 2))
    cv.hline(6, 73, 4, cv.c("orange", 4))
    cv.hline(6, 73, 5, cv.c("orange", 3))
    # Chamfered octagonal blast-airlock surround (`x=12..67, y=10..45`)
    for y in range(10, 45):
        for x in range(12, 68):
            dx = min(x - 12, 67 - x)
            dy = y - 10
            if dx + dy < 7:
                continue
            if dx <= 3 or dy <= 2 or dx + dy in (7, 8):
                cv.set(x, y, cv.c("white", 5 if x < 42 else 3))
            elif dx == 4 or dy == 3:
                cv.set(x, y, cv.c("orange", 4))
            else:
                # Heavy interlocked titanium iris-airlock blast doors with central viewport
                if abs(x - 39.5) < 1.0:
                    cv.set(x, y, cv.c("teal", 5))
                elif 30 <= x <= 49 and 20 <= y <= 31:
                    cv.set(x, y, cv.c("teal", 4) if (x + y) % 5 == 0 else cv.c("blue", 2))
                elif y in (26, 36):
                    cv.set(x, y, cv.c("coolwhite", 4))
                else:
                    cv.set(x, y, cv.c("steel", 3 if x < 40 else 2))
    # Unshadowed titanium boarding ramp threshold (`x=16..63, y=45..47`, C6 safe + P8 safe!)
    cv.hline(16, 63, 45, cv.c("white", 5))
    cv.hline(16, 63, 46, cv.c("steel", 3))
    cv.hline(16, 63, 47, cv.c("steel", 2))
    cv.save(parts_dir, "sf_portal_airlock_5w")

    # ==========================================================================
    # 23. BIODOME DECONTAMINATION PORTAL (`4x3t` = 64x48px, grounded=True)
    # ==========================================================================
    cv = reg("sf_portal_biodome_4w", "바이오돔 청록 방역 에어록 4w", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, titanium_hull_px(cv, x, y, 61))
    paint_lunar_plinth(cv, 0, 63, 47, seed=61)
    cv.rect(4, 1, 59, 9, cv.c("white", 5))
    cv.frame(4, 1, 59, 9, cv.c("steel", 2))
    cv.hline(7, 56, 5, cv.c("teal", 4))
    cv.rect(10, 10, 53, 44, cv.c("teal", 1))
    for px0 in (4, 54):
        cv.rect(px0, 10, px0 + 5, 45, cv.c("white", 4))
        cv.vline(px0 + 2, 12, 43, cv.c("green", 4))
    for y in range(11, 45):
        for x in range(12, 52):
            if x in (12, 31, 32, 51) or y == 25:
                cv.set(x, y, cv.c("white", 5))
            elif y >= 37 and 15 <= x <= 48 and x not in (31, 32):
                cv.set(x, y, cv.c("foliage", 4 if (x + y) % 3 != 0 else 5))
            else:
                cv.set(x, y, bio_glass_px(cv, x - 12, y - 11))
    cv.hline(12, 51, 45, cv.c("white", 5))
    cv.hline(12, 51, 46, cv.c("steel", 3))
    cv.hline(12, 51, 47, cv.c("steel", 2))
    cv.save(parts_dir, "sf_portal_biodome_4w")

    # ==========================================================================
    # 24. SHUTTLE MAINTENANCE GANTRY HANGAR CANOPY (`5x3t` = 80x48px, grounded=True)
    # ==========================================================================
    cv = reg("sf_canopy_gantry_5w", "행성 셔틀 도킹 크레인 격납고 캐노피", "canopy_portal", 5, 3, grounded=True)
    for y in range(44):
        for x in range(80):
            cv.set(x, y, titanium_hull_px(cv, x, y, 79))
    # Cantilevered Aerospace-Orange & Titanium Gantry Crane Beam (`y=0..8`)
    cv.rect(0, 0, 79, 8, cv.c("steel", 2))
    cv.hline(0, 79, 0, cv.c("white", 6))
    cv.hline(0, 79, 1, cv.c("white", 4))
    for x in range(2, 78):
        hz = ((x // 5) % 2 == 0)
        cv.set(x, 4, cv.c("orange", 5 if hz else 3))
        cv.set(x, 5, cv.c("yellow", 4) if hz else cv.c("steel", 2))
    cv.hline(0, 79, 7, cv.c("coolwhite", 4))
    cv.hline(0, 79, 8, cv.c("steel", 1))
    # Wide Hangar Blast Bay (`x=14..65, y=11..41`) with magnetic docking guide lights!
    cv.rect(14, 11, 65, 41, cv.c("kuro", 2))
    cv.frame(14, 11, 65, 41, cv.c("white", 4))
    for y in range(13, 41):
        for x in range(16, 64):
            if y < 20:
                # Overhead hangar bay gantry & teal forcefield shimmer!
                cv.set(x, y, cv.c("teal", 4 if (x + y) % 4 == 0 else 2))
            elif x in (39, 40):
                cv.set(x, y, cv.c("orange", 4))
            elif y % 5 == 0:
                cv.set(x, y, cv.c("steel", 4))
            else:
                cv.set(x, y, cv.c("steel", 3 if x < 40 else 2))
    # Grounded shuttle apron deck (`y=41..47`, opaque under hydraulic columns at `y=44..47`!)
    cv.rect(0, 41, 79, 44, cv.c("coolwhite", 3))
    cv.hline(0, 79, 41, cv.c("white", 5))
    for x in range(0, 80):
        hz = (x // 4) % 2 == 0
        cv.set(x, 45, cv.c("orange", 4) if hz else cv.c("steel", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("kuro", 1))
    cv.save(parts_dir, "sf_canopy_gantry_5w")

    # ==========================================================================
    # 25. UNBROKEN HYDRAULIC GANTRY COLUMN (`1x3t` = 16x48px, P10 + C5 PASS)
    # ==========================================================================
    cv = reg("sf_col_hydraulic_3h", "유압 도킹 통기둥 3h", "porch_column", 1, 3, minShaftPx=40)
    for y in range(0, 44):
        if y <= 3:
            cv.hline(3, 12, y, cv.c("steel", 2))
            cv.hline(4, 11, y, cv.c("white", 6 if y == 1 else 4))
        elif y >= 40:
            cv.hline(3, 12, y, cv.c("steel", 2))
            cv.hline(4, 11, y, cv.c("orange", 4) if y == 41 else cv.c("white", 4))
        else:
            collar = y in (14, 28)
            cv.set(5, y, cv.c("steel", 1))
            cv.set(6, y, cv.c("orange", 4) if collar else cv.c("white", 6))
            cv.set(7, y, cv.c("orange", 4) if collar else cv.c("coolwhite", 4))
            cv.set(8, y, cv.c("teal", 4) if not collar else cv.c("orange", 3))
            cv.set(9, y, cv.c("steel", 3))
            cv.set(10, y, cv.c("steel", 1))
    cv.save(parts_dir, "sf_col_hydraulic_3h")

    # ==========================================================================
    # 26. 2F PRESSURIZED GLASS TUBE SKYBRIDGE (`4x3t` = 64x48px, P6 PASS)
    # ==========================================================================
    cv = reg("sf_skybridge_tube_4w", "2층 가압 유리 튜브 브리지", "skybridge", 4, 3, grounded=True)
    # Cylindrical 3D pressurized glass-titanium tube (`y=4..26`) with orange docking collars at both ends!
    for y in range(4, 27):
        for x in range(0, 64):
            # Orange/white bellows docking rings at ends (`x=0..6`, `x=57..63`) and center (`x=30..33`)
            is_ring = (x <= 6) or (x >= 57) or (30 <= x <= 33)
            if is_ring:
                if y in (4, 26):
                    cv.set(x, y, cv.c("steel", 1))
                elif x in (3, 60):
                    cv.set(x, y, cv.c("orange", 4 if y < 18 else 3))
                else:
                    cv.set(x, y, cv.c("white", 5 if y < 12 else (4 if y < 20 else 2)))
            else:
                if y in (5, 25):
                    cv.set(x, y, cv.c("steel", 2))
                elif y in (6, 7):
                    cv.set(x, y, cv.c("white", 6 if y == 6 else 4))
                elif y in (22, 23, 24):
                    # Walkable orange-lit catwalk deck visible inside glass tube!
                    cv.set(x, y, cv.c("orange", 4) if (y == 22 and x % 4 != 0) else cv.c("steel", 3))
                elif x % 10 == 0:
                    cv.set(x, y, cv.c("coolwhite", 4))
                else:
                    cv.set(x, y, cv.c("glass", 5 if y in (9, 10) else (3 if y < 17 else 2)))
    # Slim hydraulic support struts (`x=0..7` and `x=56..63` at `y=27..47`), 48px clear rover lane!
    for px0 in (0, 56):
        cv.rect(px0, 27, px0 + 7, 45, cv.c("steel", 3))
        cv.vline(px0 + 2, 27, 45, cv.c("white", 5))
        cv.hline(px0, px0 + 7, 46, cv.c("pavement", 1))
        cv.hline(px0, px0 + 7, 47, cv.c("kuro", 1))
    cv.save(parts_dir, "sf_skybridge_tube_4w")

    # ==========================================================================
    # 27. FUSION PLATFORM CENTRAL RAMP STAIR (`5x2t` = 80x32px, grounded=True, C6 PASS)
    # ==========================================================================
    cv = reg("sf_stair_reactor_5w", "금속 격자 플랫폼 중앙 램프 계단", "terrace_stair", 5, 2, grounded=True)
    for y in range(32):
        ry = y % 4
        for x in range(80):
            if x < 16 or x >= 64:
                lx = x if x < 16 else (x - 64)
                if y >= 28:
                    cv.set(x, y, cv.c("kuro", 1 if y >= 30 else 2))
                elif lx in (0, 15):
                    cv.set(x, y, cv.c("steel", 1))
                elif y <= 2:
                    cv.set(x, y, cv.c("white", 6 if y == 0 else 4))
                elif y in (22, 23):
                    hz = ((x + y) // 4) % 2 == 0
                    cv.set(x, y, cv.c("orange", 4) if hz else cv.c("steel", 1))
                else:
                    cv.set(x, y, cv.c("coolwhite", 4 if lx < 8 else 2))
            else:
                if y == 31:
                    cv.set(x, y, cv.c("kuro", 1))
                elif y == 30:
                    cv.set(x, y, cv.c("pavement", 1))
                elif x in (16, 17, 39, 40, 62, 63):
                    cv.set(x, y, cv.c("orange", 4) if ry == 0 else cv.c("white", 5))
                elif ry == 0:
                    cv.set(x, y, cv.c("white", 5))
                elif ry in (1, 2):
                    cv.set(x, y, cv.c("coolwhite", 3 if (x + y) % 2 == 0 else 2))
                else:
                    cv.set(x, y, cv.c("steel", 3))
    cv.save(parts_dir, "sf_stair_reactor_5w")

    # ==========================================================================
    # 28. METAL LATTICE PLATFORM RETAINING WALL (`2x2t` = 32x32px, grounded=True)
    # ==========================================================================
    cv = reg("sf_wall_truss_2w", "금속 격자 축대 옹벽 2w", "wall_fence", 2, 2, grounded=True)
    for y in range(26):
        for x in range(32):
            if y <= 2:
                cv.set(x, y, cv.c("white", 6 if y == 0 else 4))
            elif y == 3:
                cv.set(x, y, cv.c("orange", 4))
            elif x in (0, 15, 16, 31):
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                # Crisp steel X-braced lattice frame over dark reactor understructure
                lx = (x % 16) - 1
                ly = y - 4
                if abs(lx - int(ly * 0.65)) <= 1 or abs((13 - lx) - int(ly * 0.65)) <= 1:
                    cv.set(x, y, cv.c("steel", 5))
                else:
                    cv.set(x, y, cv.c("steel", 2 if (x + y) % 4 != 0 else 1))
    paint_lunar_plinth(cv, 0, 31, 31, seed=93)
    cv.save(parts_dir, "sf_wall_truss_2w")

    # ==========================================================================
    # 29. GEODESIC RADAR DOME CROWN (`5x3t` = 80x48px, radial_34 P7 PASS)
    # ==========================================================================
    cv = reg("sf_crown_radardome_5w", "3/4 지오데식 레이더 돔 크라운", "crown", 5, 3, projection="radial_34")
    xc, y_eq, rx_col, ry_col = 39.5, 28.0, 35.5, 16.0
    for y in range(3, 46):
        for x in range(4, 76):
            nx = (x - xc) / rx_col
            if abs(nx) > 1.0:
                continue
            y_front = int(round(y_eq + ry_col * math.sqrt(max(0.0, 1.0 - nx * nx))))
            y_top_dome = int(round(y_eq - 24.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y < y_top_dome or y > y_front:
                continue
            if y >= y_front - 4:
                if y == y_front:
                    cv.set(x, y, cv.c("steel", 1))
                elif y == y_front - 4:
                    cv.set(x, y, cv.c("orange", 4))
                else:
                    cv.set(x, y, cv.c("coolwhite", 4 if x < 42 else 2))
            else:
                # Geodesic white-titanium triangulated radome facets!
                gx = int(round((x - xc) * 0.9))
                gy = y - 4
                seam = ((gx + gy) % 9 == 0) or ((gx - gy) % 9 == 0) or (gy % 8 == 0)
                if y <= y_top_dome + 1 or abs(nx) >= 0.94:
                    cv.set(x, y, cv.c("steel", 2))
                elif seam:
                    cv.set(x, y, cv.c("coolwhite", 2 if x < 44 else 1))
                else:
                    light = math.hypot((x - 28.0) / 18.0, (y - 13.0) / 11.0)
                    if light < 0.48:
                        cv.set(x, y, cv.c("white", 6))
                    elif light < 0.95:
                        cv.set(x, y, cv.c("white", 5))
                    elif light < 1.35:
                        cv.set(x, y, cv.c("coolwhite", 4))
                    else:
                        cv.set(x, y, cv.c("coolwhite", 2))
    # Top telemetry mast spire + cyan beacon on radome apex
    cv.vline(39, 0, 6, cv.c("steel", 4)); cv.vline(40, 0, 6, cv.c("white", 6))
    cv.rect(38, 0, 41, 1, cv.c("orange", 5))
    cv.save(parts_dir, "sf_crown_radardome_5w")

    # ==========================================================================
    # 30. TOKAMAK FUSION PLASMA CORE DOME (`5x3t` = 80x48px, radial_34 P7 PASS)
    # ==========================================================================
    cv = reg("sf_crown_plasmacore_5w", "3/4 토카막 플라즈마 코어 돔", "crown", 5, 3, projection="radial_34")
    xc, y_eq, rx_col, ry_col = 39.5, 28.0, 35.5, 16.0
    for y in range(2, 46):
        for x in range(4, 76):
            nx = (x - xc) / rx_col
            if abs(nx) > 1.0:
                continue
            y_front = int(round(y_eq + ry_col * math.sqrt(max(0.0, 1.0 - nx * nx))))
            y_top_dome = int(round(y_eq - 25.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            if y < y_top_dome or y > y_front:
                continue
            if y >= y_front - 4:
                if y == y_front:
                    cv.set(x, y, cv.c("steel", 1))
                elif int(abs(x - xc)) % 8 in (0, 1):
                    cv.set(x, y, cv.c("orange", 4))
                else:
                    cv.set(x, y, cv.c("steel", 4 if x < 40 else 2))
            else:
                # Heavy superconducting D-coil ribs framing blazing cyan/gold fusion plasma!
                lat_t = (y_eq - y) / 25.0
                mer_x = nx / max(0.28, math.sqrt(max(0.08, 1.0 - lat_t * lat_t * 0.75)))
                is_coil = abs(mer_x) < 0.07 or abs(abs(mer_x) - 0.55) < 0.07
                if y <= y_top_dome + 1 or abs(nx) >= 0.94:
                    cv.set(x, y, cv.c("steel", 2))
                elif is_coil:
                    cv.set(x, y, cv.c("white", 6 if x < 38 else 4))
                else:
                    core_r = math.hypot((x - xc) / 16.0, (y - 18.0) / 10.0)
                    if core_r < 0.35:
                        cv.set(x, y, cv.c("yellow", 5))
                    elif core_r < 0.65:
                        cv.set(x, y, cv.c("orange", 5 if (x + y) % 2 == 0 else 4))
                    elif core_r < 1.05:
                        cv.set(x, y, cv.c("teal", 5 if x < 42 else 4))
                    else:
                        cv.set(x, y, cv.c("blue", 3 if x < 44 else 2))
    cv.rect(34, 2, 45, 6, cv.c("white", 5))
    cv.hline(36, 43, 4, cv.c("orange", 5))
    cv.save(parts_dir, "sf_crown_plasmacore_5w")

    # ==========================================================================
    # 31..38. ORBITAL & PLANETARY COLONY EVERYDAY PARTS (M 8x7..9x7 & L 10x8)
    # ==========================================================================
    # 31. sf_canopy_medbay_4w (4x3 = 64x48px, canopy_portal, grounded=True — cryo & regen medbay canopy)
    cv = reg("sf_canopy_medbay_4w", "동면·재생 의료 메드베이 에어록 캐노피 4w", "canopy_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, titanium_hull_px(cv, x, y, 151))
    # Ceramic-white & emerald-cyan Medbay Canopy Fascia (`y=0..8`, Geneva-safe emerald/teal cross!)
    cv.rect(0, 0, 63, 8, cv.c("steel", 2))
    cv.hline(0, 63, 0, cv.c("white", 6))
    cv.hline(0, 63, 1, cv.c("white", 5))
    cv.hline(2, 61, 4, cv.c("teal", 5))
    cv.hline(2, 61, 5, cv.c("green", 4))
    cv.hline(0, 63, 7, cv.c("coolwhite", 4))
    cv.hline(0, 63, 8, cv.c("steel", 1))
    # Flanking glowing cyan cryo-stasis pods visible through pressurized viewports (`x=5..17` and `x=46..58`)
    for wx0, wx1 in ((5, 17), (46, 58)):
        cv.rect(wx0, 13, wx1, 39, cv.c("steel", 2))
        cv.rect(wx0 + 2, 15, wx1 - 2, 37, cv.c("teal", 3))
        cv.rect(wx0 + 4, 17, wx1 - 4, 35, cv.c("teal", 5))
        cv.hline(wx0 + 2, wx1 - 2, 26, cv.c("white", 5))
    # Central sterile airlock sliding doors (`x=20..43, y=12..41`)
    cv.rect(20, 12, 43, 41, cv.c("teal", 1))
    for y in range(13, 41):
        for x in range(21, 43):
            if x in (21, 31, 32, 42) or y == 25:
                cv.set(x, y, cv.c("white", 6))
            else:
                cv.set(x, y, bio_glass_px(cv, x - 21, y - 13))
    # Full-width grounded lunar apron (`y=41..47`, opaque under hydraulic columns at y=44..47!)
    cv.rect(0, 41, 63, 44, cv.c("coolwhite", 4))
    cv.hline(0, 63, 41, cv.c("white", 6))
    for x in range(64):
        cv.set(x, 45, cv.c("teal", 4) if (x // 4) % 2 == 0 else cv.c("steel", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("kuro", 1))
    cv.save(parts_dir, "sf_canopy_medbay_4w")

    # 32. sf_arcade_rover_3w (3x2 = 48x32px, arcade_bay, grounded=True — planetary rover maintenance bay)
    cv = reg("sf_arcade_rover_3w", "행성 탐사 로버 정비·충전 회랑 3w", "arcade_bay", 3, 2, grounded=True)
    cv.rect(0, 0, 47, 4, cv.c("steel", 2))
    cv.hline(0, 47, 0, cv.c("white", 6))
    for x in range(2, 46):
        cv.set(x, 3, cv.c("orange", 4) if (x // 4) % 2 == 0 else cv.c("steel", 1))
    cv.rect(5, 5, 42, 25, cv.c("kuro", 2))
    # 3/4 rover hydraulic lift deck (`윗면` visible at y=19..20!) + orange planetary rover unit & solar array
    cv.rect(9, 19, 38, 24, cv.c("steel", 3))
    cv.hline(9, 38, 19, cv.c("white", 5))
    cv.rect(14, 13, 31, 18, cv.c("orange", 4))
    cv.hline(15, 30, 13, cv.c("orange", 5))
    cv.rect(17, 10, 28, 12, cv.c("blue", 4))
    for wx_r in (15, 22, 29):
        cv.rect(wx_r, 18, wx_r + 2, 20, cv.c("kuro", 1))
    for px0 in (0, 43):
        cv.rect(px0, 5, px0 + 4, 25, cv.c("coolwhite", 4))
        cv.vline(px0 + 1, 5, 25, cv.c("white", 6))
    paint_lunar_plinth(cv, 0, 47, 31, seed=163)
    cv.save(parts_dir, "sf_arcade_rover_3w")

    # 33. sf_portal_rover_3w (3x2 = 48x32px, portal, grounded=True — rover engineering bay blast portal)
    cv = reg("sf_portal_rover_3w", "탐사 로버 정비동 에어록 출입구 3w", "portal", 3, 2, grounded=True)
    for y in range(26):
        for x in range(48):
            cv.set(x, y, titanium_hull_px(cv, x, y, 173))
    paint_lunar_plinth(cv, 0, 47, 31, seed=173)
    cv.rect(3, 1, 44, 7, cv.c("white", 5))
    cv.frame(3, 1, 44, 7, cv.c("steel", 2))
    cv.hline(8, 39, 4, cv.c("orange", 4))
    cv.rect(8, 8, 39, 28, cv.c("steel", 2))
    for y in range(9, 29):
        for x in range(10, 38):
            if x in (23, 24):
                cv.set(x, y, cv.c("orange", 4))
            elif 16 <= x <= 31 and 13 <= y <= 20:
                cv.set(x, y, cv.c("teal", 4 if (x + y) % 4 == 0 else 2))
            elif y % 4 == 0:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cv.c("steel", 3 if x < 24 else 2))
    cv.hline(9, 38, 29, cv.c("white", 5))
    cv.hline(9, 38, 30, cv.c("steel", 3))
    cv.hline(9, 38, 31, cv.c("steel", 2))
    cv.save(parts_dir, "sf_portal_rover_3w")

    # 34. sf_portal_commissary_4w (4x3 = 64x48px, grand_portal, grounded=True — crew mess & commissary observation portal)
    cv = reg("sf_portal_commissary_4w", "승무원 배식·보급 라운지 파노라마 에어록 4w", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, titanium_hull_px(cv, x, y, 181))
    paint_lunar_plinth(cv, 0, 63, 47, seed=181)
    cv.rect(4, 1, 59, 9, cv.c("white", 5))
    cv.frame(4, 1, 59, 9, cv.c("steel", 2))
    cv.hline(8, 55, 4, cv.c("orange", 4))
    cv.hline(14, 49, 6, cv.c("teal", 4))
    # Warm-lit panoramic mess-hall atrium (`x=10..53, y=10..44`)
    cv.rect(10, 10, 53, 44, cv.c("steel", 2))
    for y in range(12, 44):
        for x in range(12, 52):
            if x in (12, 24, 39, 51) or y == 25:
                cv.set(x, y, cv.c("white", 5))
            elif x < 24 or x > 39:
                cv.set(x, y, cv.c("yellow", 4 if (x + y) % 5 == 0 else 3) if y > 26 else cv.c("orange", 4))
            else:
                cv.set(x, y, cv.c("glass", 5 if (x + y) % 6 == 0 else 3))
    cv.hline(12, 51, 45, cv.c("white", 5))
    cv.hline(12, 51, 46, cv.c("steel", 3))
    cv.hline(12, 51, 47, cv.c("steel", 2))
    cv.save(parts_dir, "sf_portal_commissary_4w")

    # 35. sf_crown_comms_dish_4w (4x3 = 64x48px, tower_top, pavilion_34, minSideEavePx=12 — deep-space quantum comms crown)
    cv = reg("sf_crown_comms_dish_4w", "심우주 양자 통신 안테나 관측탑 크라운", "tower_top", 4, 3, projection="pavilion_34", minSideEavePx=12)
    # Quantum laser-relay spire & dish array at apex (`y=0..11`)
    cv.vline(31, 0, 11, cv.c("white", 6)); cv.vline(32, 1, 11, cv.c("steel", 3))
    cv.rect(25, 3, 38, 6, cv.c("coolwhite", 4))
    cv.hline(26, 37, 4, cv.c("teal", 5))
    cv.rect(30, 0, 33, 2, cv.c("orange", 5))
    # Overhanging 3/4 octagonal orbital observatory deck (`x=3..60, y=9..29`, vertical side eaves y=13..29 = 17px >= 12px!)
    for y in range(9, 30):
        u = min(1.0, max(0.0, (y - 9) / 4.0))
        xl = int(round(11 - u * 8))   # -> 3
        xr = int(round(52 + u * 8))   # -> 60 (w_roof = 58)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 29:
                cv.set(x, y, cv.c("steel", 1))
            elif y <= 13:
                cv.set(x, y, cv.c("white", 6 if x < 34 else 4))
            elif y in (15, 27):
                cv.set(x, y, cv.c("orange", 4))
            elif 12 <= x <= 51 and 17 <= y <= 25:
                cv.set(x, y, cv.c("white", 5) if x % 8 == 0 else cv.c("blue", 4 if y == 19 else 2))
            else:
                cv.set(x, y, cv.c("coolwhite", 4 if x < 32 else 2))
    # Stepped collar (`y=30..33`) + narrower pressurized titanium shaft (`x=11..52, y=34..47`, w_shaft=42, overhang=16px >= 8px!)
    cv.rect(7, 30, 56, 33, cv.c("steel", 2))
    for y in range(34, 48):
        for x in range(11, 53):
            if x in (11, 52):
                cv.set(x, y, cv.c("steel", 1))
            elif y in (45, 46):
                cv.set(x, y, cv.c("orange", 4) if y == 45 else cv.c("steel", 3))
            else:
                cv.set(x, y, titanium_hull_px(cv, x, y, 193))
    cv.save(parts_dir, "sf_crown_comms_dish_4w")

    # 36. sf_canopy_xenolab_5w (5x3 = 80x48px, canopy_portal, grounded=True — xeno mineral/sample assay lab canopy)
    cv = reg("sf_canopy_xenolab_5w", "외계 광물·샘플 분석 연구동 방역 캐노피 5w", "canopy_portal", 5, 3, grounded=True)
    for y in range(44):
        for x in range(80):
            cv.set(x, y, titanium_hull_px(cv, x, y, 211))
    # Bio-hazard yellow/teal & ceramic-white containment canopy fascia (`y=0..8`)
    cv.rect(0, 0, 79, 8, cv.c("steel", 2))
    cv.hline(0, 79, 0, cv.c("white", 6))
    cv.hline(0, 79, 1, cv.c("white", 4))
    for x in range(3, 77):
        hz = (x // 4) % 2 == 0
        cv.set(x, 4, cv.c("teal", 5) if hz else cv.c("yellow", 5))
        cv.set(x, 5, cv.c("teal", 3) if hz else cv.c("orange", 4))
    cv.hline(0, 79, 7, cv.c("coolwhite", 4))
    cv.hline(0, 79, 8, cv.c("steel", 1))
    # Flanking xeno-crystal isolation chambers (`x=7..21` and `x=58..72, y=13..39`)
    for wx0, wx1, rmp in ((7, 21, "pink"), (58, 72, "teal")):
        cv.rect(wx0, 13, wx1, 39, cv.c("steel", 2))
        cv.rect(wx0 + 2, 15, wx1 - 2, 37, cv.c("navy", 2))
        cv.rect(wx0 + 5, 20, wx1 - 5, 32, cv.c(rmp, 5))
        cv.hline(wx0 + 3, wx1 - 3, 33, cv.c("white", 5))
    # Central cleanroom airlock entrance (`x=25..54, y=12..41`)
    cv.rect(25, 12, 54, 41, cv.c("teal", 1))
    for y in range(13, 41):
        for x in range(27, 53):
            if x in (27, 39, 40, 52) or y == 25:
                cv.set(x, y, cv.c("white", 6))
            else:
                cv.set(x, y, bio_glass_px(cv, x - 27, y - 13))
    # Grounded lunar decontamination apron (`y=41..47`, opaque under hydraulic columns at y=44..47!)
    cv.rect(0, 41, 79, 44, cv.c("coolwhite", 3))
    cv.hline(0, 79, 41, cv.c("white", 6))
    for x in range(80):
        cv.set(x, 45, cv.c("yellow", 4) if (x // 4) % 2 == 0 else cv.c("steel", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("kuro", 1))
    cv.save(parts_dir, "sf_canopy_xenolab_5w")

    # 37. sf_portal_cargo_4w (4x3 = 64x48px, grand_portal, grounded=True — pressurized cargo airlock depot gate)
    cv = reg("sf_portal_cargo_4w", "가압 화물 에어록 물류 도킹 게이트 4w", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, titanium_hull_px(cv, x, y, 227))
    paint_lunar_plinth(cv, 0, 63, 47, seed=227)
    # Heavy industrial cargo airlock header (`y=1..10`) with built-in orange/teal cargo emblem plaque
    cv.rect(3, 1, 60, 10, cv.c("steel", 2))
    cv.hline(3, 60, 1, cv.c("white", 6))
    for x in range(5, 59):
        cv.set(x, 8, cv.c("orange", 4) if (x // 4) % 2 == 0 else cv.c("steel", 1))
    cv.rect(18, 3, 45, 7, cv.c("navy", 1))
    cv.frame(18, 3, 45, 7, cv.c("orange", 4))
    cv.hline(24, 39, 5, cv.c("teal", 5))
    # Wide ribbed cargo blast doors (`x=10..53, y=11..44`)
    cv.rect(10, 11, 53, 44, cv.c("steel", 1))
    for y in range(13, 44):
        for x in range(12, 52):
            if x in (31, 32):
                cv.set(x, y, cv.c("teal", 5) if 22 <= y <= 32 else cv.c("orange", 4))
            elif y % 5 == 0:
                cv.set(x, y, cv.c("white", 4))
            else:
                cv.set(x, y, cv.c("steel", 3 if x < 32 else 2))
    cv.hline(12, 51, 45, cv.c("white", 5))
    cv.hline(12, 51, 46, cv.c("steel", 3))
    cv.hline(12, 51, 47, cv.c("steel", 2))
    cv.save(parts_dir, "sf_portal_cargo_4w")

    # 38. sf_sign_medbay_2w (2x1 = 32x16px, prop_addon — cryo-medbay emerald cross & pulse signboard, Geneva-safe!)
    cv = reg("sf_sign_medbay_2w", "동면 메드베이 청록 십자 픽토그램 현판 2w", "prop_addon", 2, 1)
    cv.rect(1, 2, 30, 13, cv.c("steel", 1))
    cv.frame(2, 3, 29, 12, cv.c("white", 5))
    cv.rect(3, 4, 28, 11, cv.c("navy", 1))
    # Emerald-cyan medbay cross (x=7..13, y=5..10 — NEVER red on white!) + cyan orbital telemetry bars
    cv.rect(9, 5, 11, 10, cv.c("green", 5))
    cv.rect(7, 7, 13, 8, cv.c("teal", 5))
    cv.hline(16, 25, 6, cv.c("teal", 5))
    cv.hline(16, 22, 9, cv.c("orange", 4))
    cv.save(parts_dir, "sf_sign_medbay_2w")

    return defs


# ------------------------------------------------------------------------------
# Compound Specifications (5 Multi-Topology Sci-Fi Colony Landmarks)
# ------------------------------------------------------------------------------

def deck_macro(x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": "sf_deck_nw",
        "n": "sf_deck_n",
        "ne": "sf_deck_ne",
        "w_edge": "sf_deck_w",
        "center": "sf_deck_c",
        "e_edge": "sf_deck_e",
        "sw": "sf_deck_sw",
        "s": "sf_deck_s",
        "se": "sf_deck_se",
    }


def hull_wall(x: int, y: int, w: int, left: str = "sf_wall_hull_l", right: str = "sf_wall_hull_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["sf_wall_hull_mA", "sf_wall_hull_mB"],
        "right": right,
    }


def bio_wall(x: int, y: int, w: int, left: str = "sf_wall_hull_l", right: str = "sf_wall_hull_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["sf_wall_bio_mA", "sf_wall_bio_mB"],
        "right": right,
    }


def base_wall(x: int, y: int, w: int, left: str = "sf_wall_base_l", right: str = "sf_wall_base_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["sf_wall_base_mA", "sf_wall_base_mB"],
        "right": right,
    }


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. Orbital Command Airlock Hub (`cruciform_portico`, XL 15x11 = 165)
        {
            "id": "sf-bgen-orbital-command-hub",
            "name": "궤도 사령부 에어록 본부",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 15,
            "h": 11,
            "door": {"dx": 6, "dy": 10, "w": 3, "h": 1},
            "signSlot": {"dx": 6, "dy": 7, "w": 3, "h": 1},
            "labels": {
                "ko": "궤도 사령부",
                "en": "ORBITAL HUB",
                "ja": "軌道司令部",
                "zh": "轨道司令部",
            },
            "description": "지오데식 3/4 레이더 돔 크라운과 티타늄 가압 모듈 패널, 남향 대형 팔각 에어록 포털을 갖춘 식민지 사령 본부.",
            "tags": ["sf-station", "command", "orbital", "airlock", "radar-dome"],
            "passableCells": [
                [0, 9], [1, 9], [2, 9], [3, 9], [4, 9],
                [10, 9], [11, 9], [12, 9], [13, 9], [14, 9],
                [0, 10], [1, 10], [2, 10], [3, 10], [4, 10],
                [10, 10], [11, 10], [12, 10], [13, 10], [14, 10],
            ],
            "stamps": [
                # Side Titanium Module Wings (x=0..14, y=3..8)
                deck_macro(0, 3, 15, 2),
                hull_wall(0, 5, 15),
                base_wall(0, 7, 15),
                # Central Elevated Command Core (x=3..11, y=1..6) + Geodesic Radar Dome
                deck_macro(3, 1, 9, 3),
                {"part": "sf_crown_radardome_5w", "x": 5, "y": 0},
                hull_wall(3, 4, 9),
                # Projecting South Airlock Portico (x=5..9, y=5..10)
                deck_macro(5, 5, 5, 2),
                hull_wall(5, 7, 5),
                {"part": "sf_portal_airlock_5w", "x": 5, "y": 8},
                {"part": "sf_sign_orbital_3w", "x": 6, "y": 7},
            ],
        },
        # 2. Twin Airlock Habitat Modules (`skybridge_twin`, L 14x10 = 140)
        {
            "id": "sf-bgen-twin-airlock-modules",
            "name": "감압 에어록 연결 거주모듈",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 3, "h": 1},
            "signSlot": {"dx": 1, "dy": 6, "w": 3, "h": 1},
            "labels": {
                "ko": "에어록 거주모듈",
                "en": "HAB MODULES",
                "ja": "居住モジュール",
                "zh": "气闸居住舱",
            },
            "description": "1층 행성 로버 주행로가 관통하고 2층 원통형 가압 유리 튜브 브리지로 연결된 쌍둥이 우주 식민지 거주모듈.",
            "tags": ["sf-station", "habitat", "airlock", "skybridge", "colony"],
            "passableCells": [
                [6, 7], [7, 7],
                [6, 8], [7, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "stamps": [
                # Left 3-storey Command Habitat Module (x=0..4, y=0..9)
                deck_macro(0, 0, 5, 3),
                hull_wall(0, 3, 5),
                hull_wall(0, 5, 5),
                {"part": "sf_portal_airlock_5w", "x": 0, "y": 7},
                {"part": "sf_sign_orbital_3w", "x": 1, "y": 6},
                # Right 2-storey Bio-Support Habitat Module (x=9..13, y=2..9)
                deck_macro(9, 2, 5, 3),
                bio_wall(9, 5, 5),
                hull_wall(9, 6, 5),
                base_wall(9, 8, 5),
                # Central 2F Pressurized Glass Tube Skybridge (x=5..8, y=5..7)
                {"part": "sf_skybridge_tube_4w", "x": 5, "y": 5},
            ],
        },
        # 3. Hydroponic Biodome Cloister Quad (`cloister_quad`, L 12x10 = 120)
        {
            "id": "sf-bgen-hydroponic-biodome-quad",
            "name": "수경재배 바이오돔 클로이스터",
            "topology": "cloister_quad",
            "tier": "large",
            "w": 12,
            "h": 10,
            "door": {"dx": 5, "dy": 9, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "수경 바이오돔",
                "en": "BIODOME",
                "ja": "水耕バイオドーム",
                "zh": "水培生态穹顶",
            },
            "description": "ㅁ자 청록 글래스 수경재배 회랑이 열린 중앙 산소 코어 중정을 사방으로 둘러싼 행성 식량·산소 생산 바이오돔.",
            "tags": ["sf-station", "biodome", "hydroponics", "cloister", "greenhouse"],
            "passableCells": [
                # Open central oxygen courtyard (x=3..8, y=4..5 = 12 cells) + recessed side walk cells
                [3, 4], [4, 4], [5, 4], [6, 4], [7, 4], [8, 4],
                [3, 5], [4, 5], [5, 5], [6, 5], [7, 5], [8, 5],
                [0, 9], [1, 9], [10, 9], [11, 9],
            ],
            "stamps": [
                # North Hydroponic Gallery overlooking open central courtyard (x=0..11, y=0..3)
                deck_macro(0, 0, 12, 2),
                bio_wall(0, 2, 12),
                # West & East Cloister Wings (x=0..2 and x=9..11: roof y=0..4, bio_wall y=5..6, grounded base y=7..8)
                deck_macro(0, 0, 3, 5),
                deck_macro(9, 0, 3, 5),
                {"part": "sf_deck_n", "x": 2, "y": 0},
                {"part": "sf_deck_n", "x": 9, "y": 0},
                {"part": "sf_deck_c", "x": 2, "y": 1},
                {"part": "sf_deck_c", "x": 9, "y": 1},
                bio_wall(0, 5, 3),
                bio_wall(9, 5, 3),
                base_wall(0, 7, 3),
                base_wall(9, 7, 3),
                # South Front Cloister Gallery (x=2..9, y=6..9) with grounded lunar plinth + 4w Biodome Airlock
                deck_macro(2, 6, 8, 2),
                base_wall(2, 8, 8),
                {"part": "sf_portal_biodome_4w", "x": 4, "y": 7},
                {"part": "sf_sign_bio_2w", "x": 5, "y": 6},
            ],
        },
        # 4. Planetary Shuttle Gantry Hangar (`canopy_annex`, L 13x9 = 117)
        {
            "id": "sf-bgen-shuttle-gantry-hangar",
            "name": "행성 셔틀 정비 격납고",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 3, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 3, "h": 1},
            "labels": {
                "ko": "셔틀 격납고",
                "en": "SHUTTLE BAY",
                "ja": "シャトル格納庫",
                "zh": "穿梭机机库",
            },
            "description": "남향 도킹 크레인 캐노피와 유압 통기둥, 대형 블라스트 도어를 갖춘 행성 셔틀 착륙·정비 격납고.",
            "tags": ["sf-station", "hangar", "shuttle", "gantry", "canopy"],
            "passableCells": [
                [0, 7], [1, 7], [2, 7], [3, 7], [9, 7], [10, 7], [11, 7], [12, 7],
                [0, 8], [1, 8], [2, 8], [3, 8], [9, 8], [10, 8], [11, 8], [12, 8],
            ],
            "stamps": [
                # High-Bay Hangar Hall (x=0..12, y=1..6) + Flight-Control Bridge Deck (x=2..10, y=0..2)
                deck_macro(0, 1, 13, 2),
                deck_macro(2, 0, 9, 2),
                hull_wall(0, 3, 13),
                base_wall(0, 5, 13),
                # Projecting South Gantry Crane Canopy (x=4..8, y=4..8) + Unbroken Hydraulic Columns (`C5` PASS!)
                deck_macro(4, 4, 5, 2),
                {"part": "sf_canopy_gantry_5w", "x": 4, "y": 6},
                {"part": "sf_col_hydraulic_3h", "x": 4, "y": 6},
                {"part": "sf_col_hydraulic_3h", "x": 8, "y": 6},
                {"part": "sf_sign_orbital_3w", "x": 5, "y": 5},
            ],
        },
        # 5. Fusion Reactor Terrace Platform (`terrace_acropolis`, L 13x10 = 130)
        {
            "id": "sf-bgen-fusion-reactor-terrace",
            "name": "핵융합 에너지 코어 플랫폼",
            "topology": "terrace_acropolis",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 5, "dy": 7, "w": 3, "h": 1},
            "signSlot": {"dx": 5, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "핵융합 코어",
                "en": "FUSION CORE",
                "ja": "核融合炉心",
                "zh": "核聚变核心",
            },
            "description": "2단 금속 격자 축대와 중앙 접근 램프 계단 위에 토카막 플라즈마 코어 돔을 얹은 주전력 핵융합 발전 플랫폼.",
            "tags": ["sf-station", "reactor", "fusion", "plasma", "terrace"],
            "passableCells": [
                [5, 8], [6, 8], [7, 8],
                [5, 9], [6, 9], [7, 9],
            ],
            "stamps": [
                # Mid Platform Side Wings (x=0..12, y=4..7) stamped first so Upper Core cleanly rises in front!
                deck_macro(0, 4, 3, 2),
                deck_macro(10, 4, 3, 2),
                base_wall(0, 6, 13),
                # Upper Tokamak Containment Core (x=2..10, y=1..5) + Plasma Core Dome
                deck_macro(2, 1, 9, 3),
                {"part": "sf_crown_plasmacore_5w", "x": 4, "y": 0},
                hull_wall(2, 4, 9),
                {"part": "sf_portal_airlock_5w", "x": 4, "y": 5},
                {"part": "sf_sign_orbital_3w", "x": 5, "y": 4},
                # Lower Metal-Lattice Retaining Terrace & Central Ramp Stair (y=8..9)
                {"part": "sf_wall_truss_2w", "x": 0, "y": 8},
                {"part": "sf_wall_truss_2w", "x": 2, "y": 8},
                {"part": "sf_stair_reactor_5w", "x": 4, "y": 8},
                {"part": "sf_wall_truss_2w", "x": 9, "y": 8},
                {"part": "sf_wall_truss_2w", "x": 11, "y": 8},
            ],
        },
        # 6. Cryo & Regeneration Medbay Clinic (`canopy_annex`, M 8x7 = 56)
        {
            "id": "sf-bgen-cryo-medbay-clinic",
            "name": "동면·재생 의료 메드베이 동",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "동면 메드베이",
                "en": "CRYO MEDBAY",
                "ja": "冷凍医療棟",
                "zh": "冬眠医疗舱",
            },
            "description": "청록 극저온 동면 캡슐실과 무균 가압 에어록 캐노피, 유압 도킹 기둥을 갖춘 우주 식민지 응급 메드베이 동.",
            "tags": ["sf-station", "medbay", "cryo", "clinic", "canopy"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                # Main Pressurized Medbay Hull (x=0..7, y=0..5)
                deck_macro(0, 1, 8, 2),
                deck_macro(2, 0, 4, 2),
                hull_wall(0, 3, 8),
                base_wall(0, 4, 8),
                # Projecting South 4w Cryo-Medbay Canopy (x=2..5, y=2..6) + Unbroken Hydraulic Columns (`C5` PASS!)
                deck_macro(2, 2, 4, 2),
                {"part": "sf_canopy_medbay_4w", "x": 2, "y": 4},
                {"part": "sf_col_hydraulic_3h", "x": 2, "y": 4},
                {"part": "sf_col_hydraulic_3h", "x": 5, "y": 4},
                {"part": "sf_sign_medbay_2w", "x": 3, "y": 3},
            ],
        },
        # 7. Planetary Rover Engineering Bay (`arcade_hall`, M 9x7 = 63)
        {
            "id": "sf-bgen-rover-engineering-bay",
            "name": "행성 탐사 로버 정비 베이",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "로버 정비베이",
                "en": "ROVER BAY",
                "ja": "探査車整備棟",
                "zh": "探测车整备舱",
            },
            "description": "1층 개방형 유압 리프트 로버 정비·충전 베이와 중앙 에어록 도어 위로 로봇 관제 데크를 적층한 탐사 엔지니어링 동.",
            "tags": ["sf-station", "rover", "engineering", "garage", "arcade"],
            "passableCells": [[1, 6], [7, 6]],
            "stamps": [
                # Stepped 2F Robotics Control Deck (x=2..6, y=0..1) over Engineering Hull (x=0..8, y=1..4)
                deck_macro(0, 1, 9, 2),
                deck_macro(2, 0, 5, 2),
                hull_wall(0, 3, 9),
                # 1F Open Planetary Rover Service Bays + Central Blast Portal (y=5..6)
                {"part": "sf_arcade_rover_3w", "x": 0, "y": 5},
                {"part": "sf_portal_rover_3w", "x": 3, "y": 5},
                {"part": "sf_arcade_rover_3w", "x": 6, "y": 5},
                {"part": "sf_sign_orbital_3w", "x": 3, "y": 4},
            ],
        },
        # 8. Crew Mess & Commissary Lounge (`cruciform_portico`, M 8x7 = 56)
        {
            "id": "sf-bgen-crew-mess-commissary",
            "name": "승무원 배식·보급 라운지",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "승무원 배식소",
                "en": "CREW MESS",
                "ja": "乗員食堂棟",
                "zh": "乘员配给餐厅",
            },
            "description": "수경 채소 배양 갤러리와 따뜻한 조명의 남향 파노라마 식당 에어록 포티코를 결합한 승무원 배식·휴게 라운지.",
            "tags": ["sf-station", "mess-hall", "commissary", "lounge", "portico"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                # Flanking Hydroponic Galley & Crew Quarters Wings (x=0..7, y=1..5)
                deck_macro(0, 1, 8, 2),
                bio_wall(0, 3, 8),
                base_wall(0, 4, 8),
                # Central Observation Deck & Projecting South Commissary Portico (x=2..5, y=0..6)
                deck_macro(2, 0, 4, 2),
                deck_macro(2, 2, 4, 2),
                {"part": "sf_portal_commissary_4w", "x": 2, "y": 4},
                {"part": "sf_sign_bio_2w", "x": 3, "y": 3},
            ],
        },
        # 9. Deep-Space Quantum Comms Relay Observatory (`asymmetric_tower_l`, L 10x8 = 80)
        {
            "id": "sf-bgen-comms-relay-observatory",
            "name": "심우주 양자 통신 관측소",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 2, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "양자 통신관측소",
                "en": "COMMS RELAY",
                "ja": "量子通信観測所",
                "zh": "深空量子观测站",
            },
            "description": "좌측 양자 레이저 안테나 관측탑과 대형 팔각 에어록, 우측 태양광 방열 연산 모듈이 ㄱ자 비대칭을 이루는 심우주 통신소.",
            "tags": ["sf-station", "comms", "observatory", "relay", "antenna"],
            "passableCells": [[5, 7], [6, 7], [7, 7], [8, 7], [9, 7]],
            "stamps": [
                # Receding East Solar-Radiator Telemetry Wing (x=4..9, y=2..6)
                deck_macro(4, 2, 6, 2),
                hull_wall(4, 4, 6, left="sf_wall_hull_mB"),
                base_wall(4, 5, 6, left="sf_wall_base_mB"),
                # Forward-Projecting West Quantum Comms Tower (x=0..4, y=0..7)
                deck_macro(0, 2, 5, 2),
                {"part": "sf_crown_comms_dish_4w", "x": 0, "y": 0},
                hull_wall(0, 4, 5),
                {"part": "sf_portal_airlock_5w", "x": 0, "y": 5},
                {"part": "sf_sign_orbital_3w", "x": 1, "y": 4},
            ],
        },
        # 10. Xeno-Mineral & Sample Assay Lab (`canopy_annex`, M 9x7 = 63)
        {
            "id": "sf-bgen-xeno-assay-lab",
            "name": "외계 광물·샘플 분석 연구동",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 3, "h": 1},
            "labels": {
                "ko": "외계샘플 연구동",
                "en": "XENO ASSAY LAB",
                "ja": "異星鉱物分析棟",
                "zh": "异星样本分析室",
            },
            "description": "채취된 외계 광물과 유기 샘플을 무균 방역 캐노피 에어록을 통해 반입·분광 분석하는 행성 탐사 연구 모듈.",
            "tags": ["sf-station", "laboratory", "xeno", "assay", "canopy"],
            "passableCells": [[0, 6], [1, 6], [7, 6], [8, 6]],
            "stamps": [
                # Main Cleanroom Assay Module (x=0..8, y=0..5)
                deck_macro(0, 1, 9, 2),
                deck_macro(2, 0, 5, 2),
                bio_wall(0, 3, 9),
                base_wall(0, 4, 9),
                # Projecting South 5w Xeno-Containment Canopy (x=2..6, y=2..6) + Unbroken Hydraulic Columns (`C5` PASS!)
                deck_macro(2, 2, 5, 2),
                {"part": "sf_canopy_xenolab_5w", "x": 2, "y": 4},
                {"part": "sf_col_hydraulic_3h", "x": 2, "y": 4},
                {"part": "sf_col_hydraulic_3h", "x": 6, "y": 4},
                {"part": "sf_sign_orbital_3w", "x": 3, "y": 3},
            ],
        },
        # 11. Pressurized Cargo Airlock Depot (`courtyard_u`, L 10x8 = 80)
        {
            "id": "sf-bgen-cargo-airlock-depot",
            "name": "가압 화물 에어록 물류창고",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 4, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 2, "w": 2, "h": 1},
            "labels": {
                "ko": "화물 에어록창고",
                "en": "CARGO DEPOT",
                "ja": "加圧貨物倉庫",
                "zh": "加压货运气闸仓",
            },
            "description": "행성 보급 컨테이너를 하역하는 남향 도킹 중정을 ㄷ자 가압 티타늄 보관 모듈과 대형 화물 에어록이 감싸는 물류창고.",
            "tags": ["sf-station", "cargo", "depot", "airlock", "courtyard"],
            "passableCells": [
                [3, 5], [4, 5], [5, 5], [6, 5],
                [3, 6], [4, 6], [5, 6], [6, 6],
                [3, 7], [4, 7], [5, 7], [6, 7],
            ],
            "stamps": [
                # Continuous U-shaped Titanium Hull Roof Deck (North x=0..9 y=0..1 + West x=0..2 y=0..3 + East x=7..9 y=0..3)
                deck_macro(0, 0, 10, 2),
                deck_macro(0, 0, 3, 4),
                deck_macro(7, 0, 3, 4),
                {"part": "sf_deck_n", "x": 2, "y": 0},
                {"part": "sf_deck_n", "x": 7, "y": 0},
                {"part": "sf_deck_c", "x": 2, "y": 1},
                {"part": "sf_deck_c", "x": 7, "y": 1},
                # North Cargo Bay Blast Airlock (x=3..6, y=2..4)
                base_wall(3, 3, 4, left="sf_wall_base_mA", right="sf_wall_base_mA"),
                {"part": "sf_portal_cargo_4w", "x": 3, "y": 2},
                # West & East Pressurized Storage Wings (x=0..2 and x=7..9, y=4..7)
                hull_wall(0, 4, 3),
                base_wall(0, 6, 3),
                hull_wall(7, 4, 3),
                base_wall(7, 6, 3),
            ],
        },
    ]


def main() -> None:
    KIT_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_parts(PARTS_DIR)
    compounds = build_compounds()
    doc = {
        "kitId": "sf-station-bgen-v1",
        "title": "SF 우주정거장(sf_station) 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "궤도 사령부·감압 거주모듈·수경 바이오돔·셔틀 격납고·핵융합 코어 플랫폼 및 식민지 생활·연구·물류 시설 11종 조립 키트",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/fable-city.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["sf-station", "sci-fi", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }
    kit_path = KIT_DIR / "kit.json"
    kit_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w4_sf_station_bgen] wrote {len(parts)} parts & {len(compounds)} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
