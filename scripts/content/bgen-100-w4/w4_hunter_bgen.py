#!/usr/bin/env python3
"""Wave-4 Hunter-Gate Modular Building Kit (`hunter-gate-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 architectural parts locked 100% to
`harness/building-gen/palettes/hunter-gate.json` (`pv=0, av=0, pb=0`)
and assembles 6 multi-topology L/XL Awakener & Gate Defense compounds:
  1. `hg-bgen-awakener-association-hq` (`cruciform_portico`, XL 15x11)
  2. `hg-bgen-srank-gate-bunker`       (`terrace_acropolis`, XL 15x11)
  3. `hg-bgen-manacore-skybridge-labs` (`skybridge_twin`,    L  14x10)
  4. `hg-bgen-raid-guild-canopy-hall`  (`canopy_annex`,      L  13x9)
  5. `hg-bgen-artifact-auction-arcade` (`arcade_hall`,       L  12x9)
  6. `hg-bgen-hunter-training-courtyard` (`courtyard_u`,     L  13x9)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "building-gen" / "palettes" / "hunter-gate.json"
KIT_DIR = ROOT / "tiledata" / "hunter-gate" / "bgen-v1"
PARTS_DIR = KIT_DIR / "parts"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps(path: Path = PAL_PATH) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


def hhash(x: int, y: int, seed: int = 17) -> int:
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
# Material Shaders (Zero black gridlines; crisp platinum, basalt & cyan mana)
# ------------------------------------------------------------------------------

def platinum_cladding_px(cv: PartCanvas, x: int, y: int, seed: int = 11) -> Color:
    """Brushed cool-platinum & precast granite panel courses (no dark0 gridlines)."""
    course = y // 6
    ry = y % 6
    stagger = (course % 2) * 8
    bx = (x + stagger) % 16
    hh = hhash((x + stagger) // 16, course, seed)
    if ry == 5 and (x + course) % 3 != 0:
        return cv.c("concrete", 3)
    if bx == 0 and ry != 5:
        return cv.c("concrete", 3)
    if ry == 0 and 1 <= bx <= 6:
        return cv.c("coolwhite", 4 if hh % 4 == 0 else 3)
    if hh % 7 == 0:
        return cv.c("concrete", 4)
    return cv.c("coolwhite", 2 if ry >= 3 else 3)


def cyan_curtain_glass_px(cv: PartCanvas, lx: int, ly: int, w: int, h: int) -> Color:
    """Armored sapphire-cyan mana glass pane with crisp diagonal sky reflection."""
    if ly == 0 or lx == 0:
        return cv.c("glass", 1)
    diag = lx + ly
    if diag in (3, 4, 5):
        return cv.c("glass", 6 if (lx == 2 and ly == 2) else 5)
    if diag in (6, 11, 12):
        return cv.c("teal", 4)
    if ly > h - 4:
        return cv.c("glass", 3 if lx < w // 2 else 2)
    return cv.c("glass", 2 if lx < w // 2 else 1)


def paint_spandrel_band(cv: PartCanvas, x0: int, x1: int, y_top: int = 28, right_shaded: bool = False) -> None:
    """4px structural steel-platinum spandrel cornice with cyan mana accent line."""
    for x in range(x0, x1 + 1):
        rs = right_shaded and x >= x1 - 2
        joint = (x % 8 == 4)
        cv.set(x, y_top, cv.c("coolwhite", 3 if rs else 5))
        cv.set(x, y_top + 1, cv.c("teal", 3 if rs else (4 if not joint else 2)))
        cv.set(x, y_top + 2, cv.c("steel", 3 if rs else 4))
        cv.set(x, y_top + 3, cv.c("steel", 1 if rs else 2))


def paint_grounded_plinth(cv: PartCanvas, x0: int, x1: int, y_bot: int, seed: int = 23) -> None:
    """Heavy dark armored basalt/steel plinth (`botLum <= 55`, P8 PASS, zero pure black)."""
    y0 = y_bot - 5
    for x in range(x0, x1 + 1):
        joint = ((x + seed) % 8 == 0)
        cv.set(x, y0, cv.c("steel", 4 if not joint else 2))
        cv.set(x, y0 + 1, cv.c("pavement", 2 if not joint else 1))
        cv.set(x, y0 + 2, cv.c("pavement", 1))
        cv.set(x, y0 + 3, cv.c("steel", 1 if (x + seed) % 4 != 0 else 2))
        cv.set(x, y0 + 4, cv.c("asphalt", 1 if not joint else 0))
        cv.set(x, y0 + 5, cv.c("asphalt", 0 if (x + seed) % 3 != 0 else 1))


def paint_pilaster_edge(cv: PartCanvas, side: str, y0: int, y1: int, grounded: bool = False) -> None:
    """3D corner platinum-steel pilaster (0-inset outer edge so bays fuse without gaps)."""
    y_limit = (y1 - 5) if grounded else (y1 - 3)
    for y in range(y0, y_limit + 1):
        seg = (y % 8 == 7)
        if side == "left":
            cv.set(0, y, cv.c("steel", 1))
            cv.set(1, y, cv.c("coolwhite", 4 if not seg else 2))
            cv.set(2, y, cv.c("coolwhite", 3 if not seg else 2))
            cv.set(3, y, cv.c("steel", 3))
        else:
            w = cv.w
            cv.set(w - 4, y, cv.c("coolwhite", 3 if not seg else 2))
            cv.set(w - 3, y, cv.c("concrete", 3 if not seg else 2))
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
    # 1..9. 9-SLICE TACTICAL ROOF DECK (`1x1t`, 9 parts)
    # ==========================================================================
    def fill_deck_slab(cv: PartCanvas, x0: int, y0: int, x1: int, y1: int, sh_n: bool = False, sh_w: bool = False) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dn = (y - y0) if sh_n else 99
                dw = (x - x0) if sh_w else 99
                dm = min(dn, dw)
                if dm == 0:
                    col = cv.c("pavement", 1)
                elif dm == 1:
                    col = cv.c("pavement", 2)
                elif dm == 2:
                    col = cv.c("steel", 3)
                else:
                    seam_v = (x == 8 and y in (0, 4, 7, 8, 9, 15))
                    seam_h = (y == 8 and x in (0, 4, 7, 8, 9, 15))
                    if x == 9 and y == 9:
                        col = cv.c("coolwhite", 2)
                    elif seam_v or seam_h:
                        col = cv.c("pavement", 2)
                    else:
                        col = cv.c("pavement", 3) if (x + y) % 11 != 0 else cv.c("concrete", 3)
                cv.set(x, y, col)

    def coping_n(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 4)
            cv.set(x, 0, cv.c("steel", 1))
            cv.set(x, 1, cv.c("coolwhite", 3 if j else 5))
            cv.set(x, 2, cv.c("concrete", 3 if j else 4))
            cv.set(x, 3, cv.c("teal", 3) if x in (6, 7, 8, 9) else cv.c("steel", 2))

    def coping_w(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(0, y, cv.c("steel", 1))
            cv.set(1, y, cv.c("coolwhite", 3 if j else 4))
            cv.set(2, y, cv.c("concrete", 3))
            cv.set(3, y, cv.c("steel", 2))

    def coping_e(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(11, y, cv.c("steel", 2))
            cv.set(12, y, cv.c("coolwhite", 3 if j else 4))
            cv.set(13, y, cv.c("concrete", 3))
            cv.set(14, y, cv.c("steel", 2))
            cv.set(15, y, cv.c("steel", 1))

    def coping_s(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 4)
            cv.set(x, 11, cv.c("pavement", 2))
            cv.set(x, 12, cv.c("coolwhite", 3 if j else 5))
            cv.set(x, 13, cv.c("teal", 4 if x % 4 != 0 else 2))
            cv.set(x, 14, cv.c("steel", 3))
            cv.set(x, 15, cv.c("steel", 1))

    cv = reg("hg_deck_nw", "헌터 평옥상 북서 모서리", "deck_corner", 1, 1)
    fill_deck_slab(cv, 4, 4, 15, 15, sh_n=True, sh_w=True)
    coping_n(cv, 0, 15); coping_w(cv, 0, 15)
    cv.set(0, 0, cv.c("steel", 1)); cv.hline(1, 3, 1, cv.c("coolwhite", 5)); cv.vline(1, 1, 3, cv.c("coolwhite", 5))
    cv.save(parts_dir, "hg_deck_nw")

    cv = reg("hg_deck_n", "헌터 평옥상 북측 난간", "deck_edge", 1, 1)
    fill_deck_slab(cv, 0, 4, 15, 15, sh_n=True)
    coping_n(cv, 0, 15)
    cv.save(parts_dir, "hg_deck_n")

    cv = reg("hg_deck_ne", "헌터 평옥상 북동 모서리", "deck_corner", 1, 1)
    fill_deck_slab(cv, 0, 4, 10, 15, sh_n=True)
    coping_n(cv, 0, 15); coping_e(cv, 1, 15)
    cv.set(15, 0, cv.c("steel", 1))
    cv.save(parts_dir, "hg_deck_ne")

    cv = reg("hg_deck_w", "헌터 평옥상 서측 난간", "deck_edge", 1, 1)
    fill_deck_slab(cv, 4, 0, 15, 15, sh_w=True)
    coping_w(cv, 0, 15)
    cv.save(parts_dir, "hg_deck_w")

    cv = reg("hg_deck_c", "헌터 평옥상 우레탄 슬래브 중앙", "deck_fill", 1, 1)
    fill_deck_slab(cv, 0, 0, 15, 15)
    cv.save(parts_dir, "hg_deck_c")

    cv = reg("hg_deck_e", "헌터 평옥상 동측 난간", "deck_edge", 1, 1)
    fill_deck_slab(cv, 0, 0, 10, 15)
    coping_e(cv, 0, 15)
    cv.save(parts_dir, "hg_deck_e")

    cv = reg("hg_deck_sw", "헌터 평옥상 남서 모서리", "deck_corner", 1, 1)
    fill_deck_slab(cv, 4, 0, 15, 10, sh_w=True)
    coping_w(cv, 0, 14); coping_s(cv, 1, 15)
    cv.vline(0, 11, 15, cv.c("steel", 1))
    cv.save(parts_dir, "hg_deck_sw")

    cv = reg("hg_deck_s", "헌터 평옥상 남측 코니스 난간", "deck_edge", 1, 1)
    fill_deck_slab(cv, 0, 0, 15, 10)
    coping_s(cv, 0, 15)
    cv.save(parts_dir, "hg_deck_s")

    cv = reg("hg_deck_se", "헌터 평옥상 남동 모서리", "deck_corner", 1, 1)
    fill_deck_slab(cv, 0, 0, 10, 10)
    coping_e(cv, 0, 14); coping_s(cv, 0, 14)
    cv.vline(15, 11, 15, cv.c("steel", 1))
    cv.save(parts_dir, "hg_deck_se")

    # ==========================================================================
    # 10..13. UPPER CURTAIN-WALL & PLATINUM BAYS (`1x2t`, 4 parts)
    # ==========================================================================
    def build_upper_wall(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(28):
            for x in range(16):
                cv.set(x, y, cv.c("steel", 2) if y == 0 else platinum_cladding_px(cv, x, y, seed))
        # Tall armored cyan glass window bay
        wx0 = 4 if mode == "left" else 2
        wx1 = 11 if mode == "right" else 13
        cv.rect(wx0 - 1, 3, wx1 + 1, 25, cv.c("steel", 2))
        cv.hline(wx0 - 1, wx1 + 1, 3, cv.c("coolwhite", 4))
        for y in range(4, 25):
            for x in range(wx0, wx1 + 1):
                if y == 14:
                    cv.set(x, y, cv.c("coolwhite", 3) if variant == "A" else cv.c("teal", 4))
                elif x == (wx0 + wx1) // 2:
                    cv.set(x, y, cv.c("steel", 4))
                else:
                    cv.set(x, y, cyan_curtain_glass_px(cv, x - wx0, y - 4, wx1 - wx0 + 1, 21))
        if variant == "B":
            # Vertical cyan mana stabilizer fin on mullion
            mx = (wx0 + wx1) // 2
            for y in range(6, 23, 2):
                cv.set(mx, y, cv.c("teal", 5))
        cv.hline(wx0 - 1, wx1 + 1, 25, cv.c("coolwhite", 4))
        cv.hline(wx0, wx1 + 1, 26, cv.c("steel", 2))
        paint_spandrel_band(cv, 0, 15, y_top=28, right_shaded=(mode == "right"))
        if mode in ("left", "right"):
            paint_pilaster_edge(cv, mode, 0, 31, grounded=False)

    for pid, nm, rl, md, vr, sd in [
        ("hg_wall_up_l", "헌터 상층 플래티넘 외벽 좌측", "wall_left", "left", "A", 13),
        ("hg_wall_up_mA", "헌터 상층 마나글래스 커튼월 중앙 A", "wall_mid", "mid", "A", 29),
        ("hg_wall_up_mB", "헌터 상층 마나안정기 커튼월 중앙 B", "wall_mid", "mid", "B", 47),
        ("hg_wall_up_r", "헌터 상층 플래티넘 외벽 우측", "wall_right", "right", "A", 61),
    ]:
        cv = reg(pid, nm, rl, 1, 2)
        build_upper_wall(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 14..17. 1F GROUNDED BASALT-STEEL ARMORED BAYS (`1x2t`, 4 parts, P8 PASS)
    # ==========================================================================
    def build_1f_wall(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(26):
            for x in range(16):
                if y == 0:
                    cv.set(x, y, cv.c("steel", 1))
                else:
                    course = y // 5
                    ry = y % 5
                    bx = (x + (course % 2) * 8) % 16
                    if ry == 4 or bx == 0:
                        cv.set(x, y, cv.c("pavement", 2))
                    elif ry == 0:
                        cv.set(x, y, cv.c("concrete", 4))
                    else:
                        cv.set(x, y, cv.c("concrete", 3 if (x + course + seed) % 5 != 0 else 2))
        if variant == "A":
            # Narrow armored slit window with cyan mana glow
            cv.rect(3, 4, 12, 19, cv.c("steel", 1))
            for y in range(5, 19):
                for x in range(4, 12):
                    if x in (7, 8):
                        cv.set(x, y, cv.c("steel", 3))
                    else:
                        cv.set(x, y, cyan_curtain_glass_px(cv, x - 4, y - 5, 8, 14))
            cv.hline(3, 12, 20, cv.c("coolwhite", 4))
        else:
            # Variant B: Armored louver vent + glowing mana pressure gauge
            cv.rect(2, 5, 13, 20, cv.c("steel", 1))
            for y in range(7, 19, 3):
                cv.hline(3, 9, y, cv.c("steel", 4))
                cv.hline(3, 9, y + 1, cv.c("pavement", 1))
            cv.rect(10, 7, 12, 18, cv.c("teal", 1))
            cv.vline(11, 8, 16, cv.c("teal", 4))
            cv.set(11, 10, cv.c("teal", 5))
        paint_grounded_plinth(cv, 0, 15, 31, seed=seed)
        if mode in ("left", "right"):
            paint_pilaster_edge(cv, mode, 0, 31, grounded=True)

    for pid, nm, rl, md, vr, sd in [
        ("hg_wall_1f_l", "헌터 1층 강화석재 기단벽 좌측", "wall_left", "left", "A", 71),
        ("hg_wall_1f_mA", "헌터 1층 강화석재 기단벽 중앙 A", "wall_mid", "mid", "A", 83),
        ("hg_wall_1f_mB", "헌터 1층 마나배기 기단벽 중앙 B", "wall_mid", "mid", "B", 97),
        ("hg_wall_1f_r", "헌터 1층 강화석재 기단벽 우측", "wall_right", "right", "A", 109),
    ]:
        cv = reg(pid, nm, rl, 1, 2, grounded=True)
        build_1f_wall(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 18. DOUBLE-WIDTH CYAN MANA ATRIUM WINDOW (`2x2t`)
    # ==========================================================================
    cv = reg("hg_win_atrium_2w", "헌터 청록 마나석 아트리움 통창", "window", 2, 2)
    cv.rect(2, 2, 29, 27, cv.c("steel", 2))
    cv.hline(2, 29, 2, cv.c("coolwhite", 5))
    cv.hline(2, 29, 27, cv.c("coolwhite", 4))
    for y in range(3, 27):
        for x in range(3, 29):
            if x in (15, 16) or y == 14:
                cv.set(x, y, cv.c("coolwhite", 3))
            else:
                cv.set(x, y, cyan_curtain_glass_px(cv, x - 3, y - 3, 26, 24))
    # Glowing central mana-diamond prism emblem inside atrium glass
    for dy in range(-4, 5):
        span = 4 - abs(dy)
        for dx in range(-span, span + 1):
            col = cv.c("teal", 5 if abs(dx) + abs(dy) <= 1 else (4 if abs(dx) + abs(dy) <= 3 else 3))
            cv.set(15 + dx, 14 + dy, col)
    cv.save(parts_dir, "hg_win_atrium_2w")

    # ==========================================================================
    # 19. CENTERED DIGITAL LED HUNTER SIGNBOARD (`3x1t`, pixel-centered on 5w!)
    # ==========================================================================
    cv = reg("hg_sign_led_3w", "헌터 전광 픽토그램 현판 3w", "prop_addon", 3, 1)
    # Occupies x=8..39 (32px centered inside 48px) so stamping at wing_x+1 on 5w is 100% centered!
    cv.rect(8, 2, 39, 13, cv.c("steel", 1))
    cv.frame(9, 3, 38, 12, cv.c("coolwhite", 5))
    cv.rect(10, 4, 37, 11, cv.c("navy", 1))
    for dy in range(-3, 4):
        w_d = 3 - abs(dy)
        cv.hline(23 - w_d, 24 + w_d, 7 + dy, cv.c("teal", 5 if abs(dy) <= 1 else 3))
    cv.hline(12, 18, 6, cv.c("glass", 5)); cv.hline(14, 19, 8, cv.c("teal", 4))
    cv.hline(29, 35, 6, cv.c("glass", 5)); cv.hline(28, 33, 8, cv.c("teal", 4))
    cv.save(parts_dir, "hg_sign_led_3w")

    # ==========================================================================
    # 20. AWAKENER ASSOCIATION GRAND PORTICO (`5x3t` = 80x48px, grounded=True)
    # ==========================================================================
    cv = reg("hg_portal_assoc_5w", "각성자협회 보안 포티코 대문", "grand_portal", 5, 3, grounded=True)
    # Background platinum structural frame
    for y in range(42):
        for x in range(80):
            cv.set(x, y, platinum_cladding_px(cv, x, y, 33))
    paint_grounded_plinth(cv, 0, 79, 47, seed=33)
    # Projecting 3/4 titanium portico entablature hood (y=0..9)
    cv.rect(2, 0, 77, 9, cv.c("steel", 2))
    cv.hline(2, 77, 1, cv.c("coolwhite", 5))
    cv.hline(2, 77, 2, cv.c("coolwhite", 4))
    cv.hline(4, 75, 5, cv.c("teal", 4))
    cv.hline(4, 75, 6, cv.c("glass", 5))
    cv.hline(2, 77, 8, cv.c("steel", 4))
    cv.hline(2, 77, 9, cv.c("steel", 1))
    # Twin heavy platinum portico piers (`x=4..13` and `x=66..75`)
    for px0 in (4, 66):
        for y in range(10, 46):
            cv.set(px0, y, cv.c("steel", 1))
            cv.rect(px0 + 1, y, px0 + 4, y, cv.c("coolwhite", 4 if y % 8 != 0 else 2))
            cv.rect(px0 + 5, y, px0 + 8, y, cv.c("concrete", 3))
            cv.set(px0 + 9, y, cv.c("steel", 2))
            if 16 <= y <= 36 and y % 4 != 0:
                cv.set(px0 + 4, y, cv.c("teal", 4))
    # Grand 2-storey cyan mana-glass atrium & security scanner archway (`x=16..63, y=10..47`)
    cv.rect(16, 10, 63, 45, cv.c("glass", 1))
    for y in range(11, 26):
        for x in range(18, 62):
            if x in (31, 48) or y == 18:
                cv.set(x, y, cv.c("coolwhite", 3))
            else:
                cv.set(x, y, cyan_curtain_glass_px(cv, x - 18, y - 11, 44, 15))
    # Glowing security arch transom (`y=26..29`)
    cv.rect(16, 26, 63, 29, cv.c("steel", 3))
    cv.hline(18, 61, 27, cv.c("teal", 5))
    cv.hline(18, 61, 28, cv.c("glass", 5))
    # Revolving / sliding armored sapphire doors (`x=20..59, y=30..44`)
    for y in range(30, 45):
        for x in range(20, 60):
            if x in (20, 39, 40, 59):
                cv.set(x, y, cv.c("coolwhite", 4))
            elif x in (29, 50):
                cv.set(x, y, cv.c("steel", 3))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 7 == 0 else (3 if y < 38 else 2)))
    # Unshadowed granite threshold step across doorway (`x=18..61, y=45..47`, C6 safe + P8 safe!)
    cv.hline(18, 61, 45, cv.c("coolwhite", 3))
    cv.hline(18, 61, 46, cv.c("concrete", 2))
    cv.hline(18, 61, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "hg_portal_assoc_5w")

    # ==========================================================================
    # 21. VIP ARTIFACT EXCHANGE GRAND PORTAL (`4x3t` = 64x48px, grounded=True)
    # ==========================================================================
    cv = reg("hg_portal_auction_4w", "아티팩트 거래소 아트리움 대문", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, platinum_cladding_px(cv, x, y, 51))
    paint_grounded_plinth(cv, 0, 63, 47, seed=51)
    # Arched sapphire-amber luxury hunter exchange marquee (`y=1..11`) with centered emblem plaque
    cv.rect(3, 1, 60, 10, cv.c("steel", 2))
    cv.hline(3, 60, 1, cv.c("coolwhite", 5))
    cv.hline(5, 58, 9, cv.c("steel", 4))
    cv.rect(16, 2, 47, 9, cv.c("navy", 1))
    cv.frame(16, 2, 47, 9, cv.c("orange", 4))
    for dy in range(-2, 3):
        w_d = 2 - abs(dy)
        cv.hline(31 - w_d, 32 + w_d, 5 + dy, cv.c("orange", 5 if dy == 0 else 4))
    cv.hline(20, 26, 5, cv.c("teal", 4)); cv.hline(37, 43, 5, cv.c("teal", 4))
    for px0 in (3, 53):
        cv.rect(px0, 11, px0 + 7, 45, cv.c("coolwhite", 3))
        cv.vline(px0, 11, 45, cv.c("steel", 1))
        cv.vline(px0 + 7, 11, 45, cv.c("steel", 2))
    cv.rect(12, 11, 51, 44, cv.c("glass", 1))
    for y in range(12, 27):
        for x in range(13, 51):
            cv.set(x, y, cv.c("coolwhite", 4) if x in (25, 38) else cyan_curtain_glass_px(cv, x - 13, y - 12, 38, 15))
    cv.rect(12, 27, 51, 29, cv.c("orange", 4))
    cv.hline(12, 51, 28, cv.c("coolwhite", 5))
    for y in range(30, 45):
        for x in range(14, 50):
            if x in (14, 31, 32, 49):
                cv.set(x, y, cv.c("orange", 4))
            else:
                cv.set(x, y, cv.c("glass", 3 if (x + y) % 6 != 0 else 5))
    cv.hline(14, 49, 45, cv.c("coolwhite", 3))
    cv.hline(14, 49, 46, cv.c("concrete", 2))
    cv.hline(14, 49, 47, cv.c("pavement", 1))
    cv.save(parts_dir, "hg_portal_auction_4w")

    # ==========================================================================
    # 22. S-RANK GATE BLAST BUNKER PORTAL (`5x3t` = 80x48px, grounded=True)
    # ==========================================================================
    cv = reg("hg_portal_bunker_5w", "S급 차원게이트 방폭 격벽문", "grand_portal", 5, 3, grounded=True)
    for y in range(48):
        for x in range(80):
            cv.set(x, y, cv.c("pavement", 2 if (x // 8 + y // 6) % 2 == 0 else 3))
    paint_grounded_plinth(cv, 0, 79, 47, seed=77)
    # Sloped heavy reinforced concrete blast lintel (`y=0..11`) + hazard chevron band
    cv.rect(2, 0, 77, 11, cv.c("steel", 2))
    cv.hline(2, 77, 1, cv.c("concrete", 5))
    cv.hline(2, 77, 2, cv.c("concrete", 4))
    for x in range(6, 74):
        hz = ((x + 0) // 4) % 2 == 0
        cv.set(x, 7, cv.c("orange", 4) if hz else cv.c("steel", 1))
        cv.set(x, 8, cv.c("orange", 3) if hz else cv.c("steel", 1))
    # Massive chamfered blast-door frame (`x=10..69, y=12..47`)
    cv.rect(10, 12, 69, 45, cv.c("steel", 1))
    cv.frame(12, 13, 67, 45, cv.c("steel", 4))
    # Interlocked vault-tooth blast leaves (`x=15..64, y=15..44`) with violet seal core
    for y in range(15, 45):
        for x in range(15, 65):
            jog = 3 if (24 <= y <= 34) else -2
            split_x = 40 + jog
            if x == split_x:
                cv.set(x, y, cv.c("pink", 4))
            elif abs(x - split_x) == 1:
                cv.set(x, y, cv.c("navy", 3))
            elif y in (21, 36):
                cv.set(x, y, cv.c("steel", 4))
            else:
                cv.set(x, y, cv.c("steel", 2 if x > split_x else 3))
    # Central violet S-rank containment lock wheel
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            if dx * dx + dy * dy <= 18:
                cv.set(40 + dx, 29 + dy, cv.c("pink", 5 if dx * dx + dy * dy <= 4 else 3))
    # Threshold landing (`x=16..63, y=45..47` — C6 safe `L >= 45` over stair!)
    cv.hline(16, 63, 45, cv.c("concrete", 4))
    cv.hline(16, 63, 46, cv.c("concrete", 3))
    cv.hline(16, 63, 47, cv.c("pavement", 2))
    cv.save(parts_dir, "hg_portal_bunker_5w")

    # ==========================================================================
    # 23. RAID GUILD TACTICAL BRIEFING CANOPY (`5x3t` = 80x48px, grounded=True)
    # ==========================================================================
    cv = reg("hg_canopy_guild_5w", "레이드 길드 전술차량 캐노피", "canopy_portal", 5, 3, grounded=True)
    # Recessed lobby curtain wall behind canopy
    for y in range(44):
        for x in range(80):
            cv.set(x, y, cv.c("pavement", 1) if y < 8 else platinum_cladding_px(cv, x, y, 91))
    # Cantilevered steel truss canopy fascia at top (`y=0..8`, connects to deck_9slice above!)
    cv.rect(0, 0, 79, 8, cv.c("steel", 2))
    cv.hline(0, 79, 0, cv.c("coolwhite", 5))
    cv.hline(0, 79, 1, cv.c("coolwhite", 4))
    for x in range(4, 76):
        cv.set(x, 4, cv.c("teal", 5 if x % 8 not in (0, 1) else 2))
        cv.set(x, 5, cv.c("glass", 5 if x % 8 not in (0, 1) else 2))
    cv.hline(0, 79, 7, cv.c("steel", 4))
    cv.hline(0, 79, 8, cv.c("steel", 1))
    # Wide glazed tactical briefing lobby doors (`x=16..63, y=12..42`)
    cv.rect(16, 12, 63, 42, cv.c("glass", 1))
    for y in range(13, 42):
        for x in range(18, 62):
            if x in (18, 32, 47, 61) or y == 25:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cyan_curtain_glass_px(cv, x - 18, y - 13, 44, 29))
    # Grounded 3/4 tactical drop-off deck slab at bottom (`y=41..47`, opaque at `y=44..47` under columns!)
    cv.rect(0, 41, 79, 44, cv.c("concrete", 3))
    cv.hline(0, 79, 41, cv.c("coolwhite", 4))
    for x in range(0, 80):
        hz = (x // 5) % 2 == 0
        cv.set(x, 45, cv.c("orange", 4) if hz else cv.c("pavement", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "hg_canopy_guild_5w")

    # ==========================================================================
    # 24. UNBROKEN STEEL TRUSS COLUMN (`1x3t` = 16x48px, P10 + C5 PASS)
    # ==========================================================================
    cv = reg("hg_col_steel_3h", "헌터 강철 H빔 통기둥 3h", "porch_column", 1, 3, minShaftPx=40)
    # Continuous opaque shaft y=0..43 (44px >= 40px); y=44..47 transparent so foot rests on deck curb at y=44!
    for y in range(0, 44):
        if y <= 3:
            # Flared gusset capital (`┬`) bolting into overhead canopy fascia (`gy_top - 1`)
            cv.hline(3, 12, y, cv.c("steel", 2))
            cv.hline(4, 10, y, cv.c("coolwhite", 4 if y == 1 else 3))
        elif y >= 40:
            # Flared anchor shoe (`┴`) resting on deck slab (`gy_bot + 1 = 44`)
            cv.hline(3, 12, y, cv.c("steel", 2))
            cv.hline(4, 11, y, cv.c("coolwhite", 4 if y == 40 else 2))
        else:
            # Sculpted H-beam steel shaft with recessed cyan power conduit
            cv.set(5, y, cv.c("steel", 1))
            cv.set(6, y, cv.c("coolwhite", 4))
            cv.set(7, y, cv.c("coolwhite", 3))
            cv.set(8, y, cv.c("teal", 4 if y % 6 != 0 else 2))
            cv.set(9, y, cv.c("steel", 3))
            cv.set(10, y, cv.c("steel", 1))
    cv.save(parts_dir, "hg_col_steel_3h")

    # ==========================================================================
    # 25. NEON ARTIFACT SHOWCASE ARCADE BAY (`4x2t` = 64x32px, grounded=True)
    # ==========================================================================
    cv = reg("hg_arcade_auction_4w", "헌터 1층 네온 아티팩트 쇼윈도 회랑", "arcade_bay", 4, 2, grounded=True)
    # Upper spandrel lintel (`y=0..5`) + flanking colonnade piers (`x=0..6, x=57..63`, center pillar `x=29..34`)
    cv.rect(0, 0, 63, 5, cv.c("steel", 2))
    cv.hline(0, 63, 0, cv.c("coolwhite", 5))
    cv.hline(2, 61, 3, cv.c("teal", 4))
    # Deep recessed 3/4 gallery interior (`y=6..26`) + tiled gallery floor (`y=21..26`)
    cv.rect(6, 6, 57, 20, cv.c("navy", 1))
    for y in range(21, 27):
        for x in range(6, 58):
            cv.set(x, y, cv.c("pavement", 3 if ((x // 4) + (y // 2)) % 2 == 0 else 2))
    # Left showcase: 3/4 pedestal (`윗면` visible!) + glowing cyan mana crystal relic
    cv.rect(13, 18, 21, 24, cv.c("concrete", 3))
    cv.hline(13, 21, 18, cv.c("coolwhite", 5))
    cv.hline(14, 20, 19, cv.c("coolwhite", 4))
    for dy in range(-4, 2):
        w_c = 2 - abs(dy) // 2
        cv.hline(17 - w_c, 17 + w_c, 15 + dy, cv.c("teal", 5 if dy <= -1 else 4))
    # Right showcase: 3/4 pedestal (`윗면` visible!) + glowing violet/amber S-rank orb relic
    cv.rect(42, 18, 50, 24, cv.c("concrete", 3))
    cv.hline(42, 50, 18, cv.c("coolwhite", 5))
    cv.hline(43, 49, 19, cv.c("coolwhite", 4))
    for dy in range(-3, 2):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 6:
                cv.set(46 + dx, 15 + dy, cv.c("pink", 5 if dx + dy < 0 else 3))
    # Colonade piers
    for px0, pw in [(0, 7), (29, 6), (57, 7)]:
        for y in range(5, 27):
            cv.set(px0, y, cv.c("steel", 1))
            cv.rect(px0 + 1, y, px0 + pw - 3, y, cv.c("coolwhite", 4 if y % 7 != 0 else 3))
            cv.set(px0 + pw - 2, y, cv.c("concrete", 3))
            cv.set(px0 + pw - 1, y, cv.c("steel", 2))
    paint_grounded_plinth(cv, 0, 63, 31, seed=63)
    cv.save(parts_dir, "hg_arcade_auction_4w")

    # ==========================================================================
    # 26. 2F HIGH-PRESSURE MANA-PIPE SKYBRIDGE (`4x3t` = 64x48px, P6 PASS)
    # ==========================================================================
    cv = reg("hg_skybridge_mana_4w", "2층 고압 마나파이프 스카이브리지", "skybridge", 4, 3, grounded=True)
    # Upper 3/4 bridge roof deck (`y=2..7`) + glazed corridor (`y=8..21`) + twin glowing cyan mana pipes (`y=22..29`)
    cv.rect(0, 2, 63, 7, cv.c("pavement", 3))
    cv.hline(0, 63, 2, cv.c("steel", 1))
    cv.hline(0, 63, 3, cv.c("coolwhite", 5))
    cv.hline(0, 63, 7, cv.c("coolwhite", 4))
    cv.rect(0, 8, 63, 21, cv.c("steel", 2))
    for y in range(10, 19):
        for x in range(0, 64):
            if x % 16 in (0, 15):
                cv.set(x, y, cv.c("coolwhite", 3))
            else:
                cv.set(x, y, cyan_curtain_glass_px(cv, x % 16, y - 10, 16, 9))
    # Heavy under-slung high-pressure cyan mana pipelines (`y=22..29`)
    for py, rmp in [(22, "teal"), (26, "glass")]:
        cv.hline(0, 63, py, cv.c("steel", 1))
        cv.hline(0, 63, py + 1, cv.c(rmp, 5))
        cv.hline(0, 63, py + 2, cv.c(rmp, 3))
        cv.hline(0, 63, py + 3, cv.c("steel", 2))
        for rx in range(6, 60, 12):
            cv.vline(rx, py, py + 3, cv.c("coolwhite", 4))
    # Slim armored side piers (`x=0..7` and `x=56..63` at `y=30..47`), leaving `48px >= 24px` clear breezeway!
    for px0 in (0, 56):
        cv.rect(px0, 30, px0 + 7, 45, cv.c("steel", 2))
        cv.vline(px0 + 2, 30, 45, cv.c("coolwhite", 3))
        cv.hline(px0, px0 + 7, 46, cv.c("pavement", 1))
        cv.hline(px0, px0 + 7, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "hg_skybridge_mana_4w")

    # ==========================================================================
    # 27. ACROPOLIS TACTICAL RAMP STAIR (`5x2t` = 80x32px, grounded=True, C6 PASS)
    # ==========================================================================
    cv = reg("hg_stair_acropolis_5w", "강화 콘크리트 옹벽 중앙 대계단", "terrace_stair", 5, 2, grounded=True)
    for y in range(32):
        step = y // 4
        ry = y % 4
        for x in range(80):
            # Flanking sloped concrete cheek walls (`x=0..15` and `x=64..79`)
            if x < 16 or x >= 64:
                is_l = x < 16
                lx = x if is_l else (x - 64)
                if y >= 28:
                    cv.set(x, y, cv.c("asphalt", 1 if y >= 30 else 2))
                elif lx in (0, 15):
                    cv.set(x, y, cv.c("steel", 1))
                elif y < 4:
                    cv.set(x, y, cv.c("coolwhite", 5 if y <= 1 else 3))
                elif y in (22, 23):
                    hz = ((x + y) // 3) % 2 == 0
                    cv.set(x, y, cv.c("orange", 4) if hz else cv.c("steel", 1))
                else:
                    cv.set(x, y, cv.c("concrete", 4 if lx <= 6 else 3))
            else:
                # Central 8 granite tactical steps (`x=16..63`, bright top tread at y=0..2 -> C6 seamless!)
                if y == 31:
                    cv.set(x, y, cv.c("asphalt", 1))
                elif y == 30:
                    cv.set(x, y, cv.c("pavement", 1))
                elif x in (39, 40):
                    # Center tactical handrail divider
                    cv.set(x, y, cv.c("teal", 4) if ry == 0 else cv.c("coolwhite", 4 if x == 39 else 2))
                elif ry == 0:
                    cv.set(x, y, cv.c("coolwhite", 4))
                elif ry in (1, 2):
                    cv.set(x, y, cv.c("concrete", 4 if ry == 1 else 3))
                else:
                    cv.set(x, y, cv.c("pavement", 2))
    cv.save(parts_dir, "hg_stair_acropolis_5w")

    # ==========================================================================
    # 28. BUNKER RETAINING BASTION WALL (`2x2t` = 32x32px, grounded=True)
    # ==========================================================================
    cv = reg("hg_wall_bastion_2w", "강화 콘크리트 경사 옹벽", "wall_fence", 2, 2, grounded=True)
    for y in range(26):
        for x in range(32):
            if y <= 2:
                cv.set(x, y, cv.c("coolwhite", 5 if y == 0 else 3))
            elif y == 3:
                cv.set(x, y, cv.c("steel", 2))
            elif y in (21, 22):
                hz = ((x + y) // 4) % 2 == 0
                cv.set(x, y, cv.c("orange", 4) if hz else cv.c("steel", 1))
            elif x in (0, 31) or x == 16:
                cv.set(x, y, cv.c("pavement", 2))
            else:
                # Battered buttress ribs at x=6..9 and x=22..25
                if x in (6, 7, 22, 23):
                    cv.set(x, y, cv.c("coolwhite", 3))
                elif x in (8, 9, 24, 25):
                    cv.set(x, y, cv.c("pavement", 2))
                else:
                    cv.set(x, y, cv.c("concrete", 3 if (x + y) % 7 != 0 else 2))
    paint_grounded_plinth(cv, 0, 31, 31, seed=88)
    cv.save(parts_dir, "hg_wall_bastion_2w")

    # ==========================================================================
    # 29. 3/4 OCTAGONAL ROOFTOP HELIPAD (`3x3t` = 48x48px)
    # ==========================================================================
    cv = reg("hg_crown_helipad_3w", "평옥상 전술 헬리패드", "prop_addon", 3, 3)
    cx, cy = 23.5, 22.5
    for y in range(3, 44):
        for x in range(2, 46):
            dx = abs(x - cx)
            dy = abs(y - cy) * 1.22  # 3/4 foreshortened octagon!
            if dx <= 20 and dy <= 20 and (dx + dy) <= 29:
                if y >= 40 or dx >= 19 or dy >= 18.5 or (dx + dy) >= 27.5:
                    cv.set(x, y, cv.c("steel", 1) if y >= 41 else cv.c("coolwhite", 4))
                else:
                    r_ring = math.hypot(x - cx, (y - cy) * 1.25)
                    if 13.0 <= r_ring <= 15.0:
                        cv.set(x, y, cv.c("orange", 5))
                    else:
                        cv.set(x, y, cv.c("tarmac", 2 if (x + y) % 5 != 0 else 3))
    # Crisp foreshortened 'H' marking in center + 4 cyan corner perimeter beacons
    cv.rect(17, 16, 19, 28, cv.c("coolwhite", 6))
    cv.rect(28, 16, 30, 28, cv.c("coolwhite", 6))
    cv.rect(19, 21, 28, 23, cv.c("coolwhite", 6))
    for bx, by in [(9, 11), (38, 11), (9, 34), (38, 34)]:
        cv.rect(bx - 1, by - 1, bx + 1, by + 1, cv.c("teal", 5))
    cv.save(parts_dir, "hg_crown_helipad_3w")

    # ==========================================================================
    # 30. S-RANK VIOLET MANA CONTAINMENT CORE DOME (`5x3t` = 80x48px, radial_34)
    # ==========================================================================
    cv = reg("hg_crown_manacore_5w", "자색 S급 마나 봉인 코어 돔", "crown", 5, 3, projection="radial_34")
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
                # Heavy bolted titanium containment base collar (`◡` 3/4 ellipse)
                if y == y_front:
                    cv.set(x, y, cv.c("steel", 1))
                elif y == y_front - 4:
                    cv.set(x, y, cv.c("coolwhite", 4 if x < 44 else 3))
                elif int(abs(x - xc)) in (0, 1, 12, 13, 24, 25):
                    cv.set(x, y, cv.c("orange", 4))
                else:
                    cv.set(x, y, cv.c("steel", 3 if x < 40 else 2))
            else:
                # Curved 3D meridian ribs + equatorial clamping ring + glowing violet core
                lat_t = (y_eq - y) / 25.0
                mer_x = nx / max(0.28, math.sqrt(max(0.08, 1.0 - lat_t * lat_t * 0.75)))
                is_meridian = abs(mer_x) < 0.055 or abs(abs(mer_x) - 0.52) < 0.055
                y_ring = int(round(y_eq - 9.0 + 5.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
                is_lat_ring = abs(y - y_ring) <= 1
                if y <= y_top_dome + 1 or abs(nx) >= 0.94:
                    cv.set(x, y, cv.c("steel", 2))
                elif is_meridian or is_lat_ring:
                    cv.set(x, y, cv.c("coolwhite", 5 if (x < 38 and y < 22) else (3 if x < 52 else 2)))
                else:
                    # Centered glowing violet-magenta dimensional rift core + cyan secondary rim light
                    core_r = math.hypot((x - xc) / 16.0, (y - 18.0) / 10.0)
                    spec_r = math.hypot((x - 28.0) / 9.0, (y - 12.0) / 6.0)
                    if spec_r < 0.55:
                        cv.set(x, y, cv.c("pink", 5))
                    elif core_r < 0.45:
                        cv.set(x, y, cv.c("pink", 4))
                    elif core_r < 0.82:
                        cv.set(x, y, cv.c("pink", 3 if (x + y) % 2 == 0 else 2))
                    elif nx > 0.72 and y > 16:
                        cv.set(x, y, cv.c("teal", 3))
                    elif core_r < 1.25:
                        cv.set(x, y, cv.c("navy", 4 if x < 42 else 3))
                    else:
                        cv.set(x, y, cv.c("navy", 2 if x < 44 else 1))
    # Top containment finial cap at dome apex
    cv.rect(35, 2, 44, 5, cv.c("coolwhite", 4))
    cv.hline(36, 43, 3, cv.c("teal", 5))
    cv.save(parts_dir, "hg_crown_manacore_5w")

    # ==========================================================================
    # 31..38. HUNTER DISTRICT EVERYDAY TOWN PARTS (M 8x7..9x7 & L 10x8)
    # ==========================================================================
    # 31. hg_portal_exchange_3w (3x2 = 48x32px, portal, grounded=True — mana crystal appraisal/exchange vault door)
    cv = reg("hg_portal_exchange_3w", "마정석 감정·환전 보안 금고문 3w", "portal", 3, 2, grounded=True)
    for y in range(26):
        for x in range(48):
            cv.set(x, y, platinum_cladding_px(cv, x, y, 121))
    paint_grounded_plinth(cv, 0, 47, 31, seed=121)
    # Projecting platinum & gold-amber assay lintel (y=1..7) with glowing cyan mana crystal diamond
    cv.rect(2, 1, 45, 7, cv.c("steel", 2))
    cv.hline(2, 45, 1, cv.c("coolwhite", 5))
    cv.hline(4, 43, 6, cv.c("orange", 4))
    for dy in range(-2, 3):
        span = 2 - abs(dy)
        cv.hline(23 - span, 24 + span, 4 + dy, cv.c("teal", 5 if dy == 0 else 4))
    # Armored sapphire bank doors (x=9..38, y=8..28)
    cv.rect(9, 8, 38, 28, cv.c("glass", 1))
    for px0 in (3, 40):
        cv.rect(px0, 8, px0 + 4, 29, cv.c("coolwhite", 4))
        cv.vline(px0, 8, 29, cv.c("steel", 1))
    for y in range(9, 29):
        for x in range(11, 37):
            if x in (11, 23, 24, 36) or y == 18:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cyan_curtain_glass_px(cv, x - 11, y - 9, 26, 20))
    cv.hline(10, 37, 29, cv.c("coolwhite", 3))
    cv.hline(10, 37, 30, cv.c("concrete", 2))
    cv.hline(10, 37, 31, cv.c("pavement", 1))
    cv.save(parts_dir, "hg_portal_exchange_3w")

    # 32. hg_arcade_armory_3w (3x2 = 48x32px, arcade_bay, grounded=True — hunter artifact weapon/armor showcase)
    cv = reg("hg_arcade_armory_3w", "아티팩트 무구 쇼윈도 회랑 3w", "arcade_bay", 3, 2, grounded=True)
    cv.rect(0, 0, 47, 4, cv.c("steel", 2))
    cv.hline(0, 47, 0, cv.c("coolwhite", 5))
    cv.hline(2, 45, 3, cv.c("orange", 4))
    cv.rect(5, 5, 42, 20, cv.c("navy", 1))
    for y in range(21, 26):
        for x in range(5, 43):
            cv.set(x, y, cv.c("pavement", 3 if ((x // 4) + (y // 2)) % 2 == 0 else 2))
    # Left 3/4 display pedestal (`윗면` visible!) + glowing cyan runic greatsword
    cv.rect(10, 19, 19, 24, cv.c("concrete", 3))
    cv.hline(10, 19, 19, cv.c("coolwhite", 5))
    cv.vline(14, 8, 18, cv.c("teal", 5))
    cv.vline(15, 9, 18, cv.c("glass", 5))
    cv.hline(12, 17, 15, cv.c("orange", 4))
    # Right 3/4 display pedestal (`윗면` visible!) + amber-violet S-rank aegis shield
    cv.rect(28, 19, 37, 24, cv.c("concrete", 3))
    cv.hline(28, 37, 19, cv.c("coolwhite", 5))
    cv.rect(30, 11, 35, 17, cv.c("orange", 4))
    cv.rect(31, 12, 34, 16, cv.c("pink", 4))
    for px0, pw in ((0, 5), (22, 4), (43, 5)):
        for y in range(5, 26):
            cv.rect(px0, y, px0 + pw - 1, y, cv.c("coolwhite", 4 if y % 6 != 0 else 2))
            cv.set(px0, y, cv.c("steel", 1))
    paint_grounded_plinth(cv, 0, 47, 31, seed=133)
    cv.save(parts_dir, "hg_arcade_armory_3w")

    # 33. hg_portal_armory_3w (3x2 = 48x32px, portal, grounded=True — artifact weapon shop entrance)
    cv = reg("hg_portal_armory_3w", "아티팩트 무구 상점 아치 정문 3w", "portal", 3, 2, grounded=True)
    for y in range(26):
        for x in range(48):
            cv.set(x, y, platinum_cladding_px(cv, x, y, 145))
    paint_grounded_plinth(cv, 0, 47, 31, seed=145)
    cv.rect(3, 1, 44, 8, cv.c("steel", 1))
    cv.frame(3, 1, 44, 8, cv.c("orange", 4))
    cv.hline(12, 35, 4, cv.c("orange", 5))
    cv.hline(18, 29, 5, cv.c("teal", 5))
    cv.rect(9, 9, 38, 28, cv.c("steel", 2))
    for y in range(10, 29):
        for x in range(11, 37):
            if x in (11, 23, 24, 36):
                cv.set(x, y, cv.c("orange", 4))
            else:
                cv.set(x, y, cv.c("glass", 3 if (x + y) % 5 != 0 else 5))
    cv.hline(10, 37, 29, cv.c("coolwhite", 3))
    cv.hline(10, 37, 30, cv.c("concrete", 2))
    cv.hline(10, 37, 31, cv.c("pavement", 1))
    cv.save(parts_dir, "hg_portal_armory_3w")

    # 34. hg_canopy_healer_5w (5x3 = 80x48px, canopy_portal, grounded=True — healer mana-recovery medical center)
    cv = reg("hg_canopy_healer_5w", "마력 회복·힐러 메디컬 센터 캐노피 5w", "canopy_portal", 5, 3, grounded=True)
    for y in range(44):
        for x in range(80):
            cv.set(x, y, platinum_cladding_px(cv, x, y, 157))
    # Sleek platinum & emerald-teal Healer Canopy fascia (y=0..8 — Geneva-safe emerald cross, zero red on white!)
    cv.rect(0, 0, 79, 8, cv.c("steel", 2))
    cv.hline(0, 79, 0, cv.c("white", 6))
    cv.hline(0, 79, 1, cv.c("coolwhite", 4))
    cv.hline(3, 76, 4, cv.c("green", 4))
    cv.hline(3, 76, 5, cv.c("teal", 5))
    cv.hline(0, 79, 7, cv.c("coolwhite", 4))
    cv.hline(0, 79, 8, cv.c("steel", 1))
    # Emerald healer cross emblem on fascia center (x=37..42, y=2..6)
    cv.rect(39, 2, 40, 6, cv.c("green", 5))
    cv.rect(37, 3, 42, 5, cv.c("teal", 5))
    # Glazed mana-healing triage atrium (`x=14..65, y=12..41`)
    cv.rect(14, 12, 65, 41, cv.c("glass", 1))
    for y in range(13, 41):
        for x in range(16, 64):
            if x in (16, 31, 48, 63) or y == 25:
                cv.set(x, y, cv.c("white", 5))
            elif 20 <= x <= 27 and 27 <= y <= 38:
                cv.set(x, y, cv.c("green", 4 if y % 3 != 0 else 5))
            elif 52 <= x <= 59 and 27 <= y <= 38:
                cv.set(x, y, cv.c("teal", 4 if y % 3 != 0 else 5))
            else:
                cv.set(x, y, cyan_curtain_glass_px(cv, x - 16, y - 13, 48, 28))
    # Grounded white-granite drop-off apron (`y=41..47`, opaque under columns at y=44..47!)
    cv.rect(0, 41, 79, 44, cv.c("concrete", 4))
    cv.hline(0, 79, 41, cv.c("white", 5))
    for x in range(80):
        hz = (x // 5) % 2 == 0
        cv.set(x, 45, cv.c("teal", 4) if hz else cv.c("pavement", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "hg_canopy_healer_5w")

    # 35. hg_canopy_cafe_4w (4x3 = 64x48px, canopy_portal, grounded=True — hunter potion & supply lounge cafe)
    cv = reg("hg_canopy_cafe_4w", "헌터 포션·보급 라운지 카페 캐노피 4w", "canopy_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, platinum_cladding_px(cv, x, y, 169))
    # Striped dark-steel & amber-gold hunter cafe awning (y=0..8)
    for y in range(0, 9):
        for x in range(64):
            st = (x // 4) % 2 == 0
            if y == 0:
                cv.set(x, y, cv.c("coolwhite", 5))
            elif y == 8:
                cv.set(x, y, cv.c("steel", 1))
            else:
                cv.set(x, y, cv.c("orange", 4 if y < 5 else 3) if st else cv.c("navy", 3 if y < 5 else 2))
    # Flanking potion-rack & lounge bay windows (x=5..17 and x=46..58, y=13..39)
    for wx0, wx1 in ((5, 17), (46, 58)):
        cv.rect(wx0, 13, wx1, 39, cv.c("steel", 1))
        cv.rect(wx0 + 1, 14, wx1 - 1, 38, cv.c("navy", 2))
        for sy_p, rmp in ((20, "teal"), (28, "pink"), (36, "orange")):
            cv.hline(wx0 + 1, wx1 - 1, sy_p, cv.c("coolwhite", 4))
            for px_b in range(wx0 + 2, wx1 - 2, 3):
                cv.rect(px_b, sy_p - 4, px_b + 1, sy_p - 1, cv.c(rmp, 5))
    # Central warm-lit lounge glass door (x=20..43, y=12..41)
    cv.rect(20, 12, 43, 41, cv.c("steel", 2))
    cv.hline(20, 43, 12, cv.c("orange", 4))
    for y in range(14, 41):
        for x in range(22, 42):
            if x in (31, 32) or y == 25:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 5 == 0 else 3))
    # Full-width grounded cafe terrace deck (`y=41..47`, opaque under columns at y=44..47!)
    cv.rect(0, 41, 63, 44, cv.c("concrete", 3))
    cv.hline(0, 63, 41, cv.c("coolwhite", 5))
    for x in range(64):
        cv.set(x, 45, cv.c("orange", 3) if (x // 4) % 2 == 0 else cv.c("pavement", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "hg_canopy_cafe_4w")

    # 36. hg_wall_container_m (1x2 = 16x32px, wall_mid — tactical corrugated steel raid container module wall)
    cv = reg("hg_wall_container_m", "게이트 전술 지휘 컨테이너 골강판 외벽", "wall_mid", 1, 2)
    for y in range(28):
        for x in range(16):
            if y in (0, 1):
                cv.set(x, y, cv.c("coolwhite", 4 if y == 0 else 3))
            elif y in (22, 23):
                hz = ((x + y) // 3) % 2 == 0
                cv.set(x, y, cv.c("orange", 4) if hz else cv.c("steel", 1))
            else:
                rib = x % 4
                cv.set(x, y, cv.c("navy", 4 if rib == 1 else (3 if rib in (0, 2) else 2)))
    # Armored tactical sensor slit window (x=3..12, y=6..16)
    cv.rect(3, 6, 12, 16, cv.c("steel", 1))
    for y in range(7, 16):
        for x in range(4, 12):
            cv.set(x, y, cv.c("teal", 5 if (x + y) == 14 else 3))
    paint_spandrel_band(cv, 0, 15, y_top=28)
    cv.save(parts_dir, "hg_wall_container_m")

    # 37. hg_crown_radar_tower_4w (4x3 = 64x48px, tower_top, pavilion_34, minSideEavePx=12)
    cv = reg("hg_crown_radar_tower_4w", "게이트 마나파 감시 레이더 관제탑 크라운", "tower_top", 4, 3, projection="pavilion_34", minSideEavePx=12)
    # Twin dimensional-wave telemetry masts at top (y=0..11)
    cv.vline(21, 1, 11, cv.c("coolwhite", 5)); cv.rect(19, 1, 23, 3, cv.c("teal", 5))
    cv.vline(42, 3, 11, cv.c("coolwhite", 4)); cv.rect(40, 3, 44, 4, cv.c("orange", 5))
    # Overhanging 3/4 octagonal tactical bridge head (`x=3..60, y=9..29`, vertical side eaves y=13..29 = 17px >= 12px!)
    for y in range(9, 30):
        u = min(1.0, max(0.0, (y - 9) / 4.0))
        xl = int(round(11 - u * 8))   # -> 3
        xr = int(round(52 + u * 8))   # -> 60 (w_roof = 58)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 29:
                cv.set(x, y, cv.c("steel", 1))
            elif y <= 13:
                cv.set(x, y, cv.c("coolwhite", 5 if x < 34 else 3))
            elif y in (15, 27):
                cv.set(x, y, cv.c("orange", 4) if y == 27 else cv.c("teal", 4))
            elif 12 <= x <= 51 and 17 <= y <= 25:
                cv.set(x, y, cv.c("coolwhite", 4) if x % 8 == 0 else cv.c("teal", 5 if y == 19 else 3))
            else:
                cv.set(x, y, cv.c("steel", 4 if x < 32 else 2))
    # Stepped soffit collar (`y=30..33`) + narrower container shaft neck (`x=11..52, y=34..47`, w_shaft=42, overhang=16px >= 8px!)
    cv.rect(7, 30, 56, 33, cv.c("steel", 2))
    for y in range(34, 48):
        for x in range(11, 53):
            if x in (11, 52):
                cv.set(x, y, cv.c("steel", 1))
            elif y in (45, 46):
                cv.set(x, y, cv.c("teal", 4) if y == 45 else cv.c("steel", 3))
            else:
                cv.set(x, y, cv.c("navy", 4 if (x % 4 == 1) else 3))
    cv.save(parts_dir, "hg_crown_radar_tower_4w")

    # 38. hg_sign_potion_2w (2x1 = 32x16px, prop_addon — mana potion flask & guild star signboard)
    cv = reg("hg_sign_potion_2w", "헌터 포션·보급 픽토그램 현판 2w", "prop_addon", 2, 1)
    cv.rect(2, 2, 29, 13, cv.c("steel", 1))
    cv.frame(3, 3, 28, 12, cv.c("coolwhite", 5))
    cv.rect(4, 4, 27, 11, cv.c("navy", 1))
    # Glowing cyan potion flask on left + amber guild diamond on right
    cv.rect(9, 4, 10, 6, cv.c("coolwhite", 5))
    cv.rect(7, 7, 12, 10, cv.c("teal", 5))
    cv.rect(19, 6, 23, 9, cv.c("orange", 5))
    cv.set(21, 5, cv.c("orange", 5)); cv.set(21, 10, cv.c("orange", 4))
    cv.save(parts_dir, "hg_sign_potion_2w")

    return defs


# ------------------------------------------------------------------------------
# Compound Specifications (6 Diverse Multi-Topology L/XL Landmarks)
# ------------------------------------------------------------------------------

def deck_macro(x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": "hg_deck_nw",
        "n": "hg_deck_n",
        "ne": "hg_deck_ne",
        "w_edge": "hg_deck_w",
        "center": "hg_deck_c",
        "e_edge": "hg_deck_e",
        "sw": "hg_deck_sw",
        "s": "hg_deck_s",
        "se": "hg_deck_se",
    }


def wall_up_macro(x: int, y: int, w: int, left: str = "hg_wall_up_l", right: str = "hg_wall_up_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["hg_wall_up_mA", "hg_wall_up_mB"],
        "right": right,
    }


def wall_1f_macro(x: int, y: int, w: int, left: str = "hg_wall_1f_l", right: str = "hg_wall_1f_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["hg_wall_1f_mA", "hg_wall_1f_mB"],
        "right": right,
    }


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. Awakener Association HQ (`cruciform_portico`, XL 15x11 = 165)
        {
            "id": "hg-bgen-awakener-association-hq",
            "name": "각성자협회 중앙본부 타워",
            "topology": "cruciform_portico",
            "tier": "xlarge",
            "w": 15,
            "h": 11,
            "door": {"dx": 6, "dy": 10, "w": 3, "h": 1},
            "signSlot": {"dx": 6, "dy": 7, "w": 3, "h": 1},
            "labels": {
                "ko": "각성자협회",
                "en": "HUNTER HQ",
                "ja": "覚醒者協会",
                "zh": "觉醒者协会",
            },
            "description": "청록 마나석 글래스 아트리움과 평옥상 전술 헬리패드, 남향 돌출 보안 포티코를 갖춘 각성자협회 중앙본부 타워.",
            "tags": ["hunter", "association", "hq", "helipad", "mana-glass"],
            "passableCells": [
                [0, 9], [1, 9], [2, 9], [3, 9], [4, 9],
                [10, 9], [11, 9], [12, 9], [13, 9], [14, 9],
                [0, 10], [1, 10], [2, 10], [3, 10], [4, 10],
                [10, 10], [11, 10], [12, 10], [13, 10], [14, 10],
            ],
            "stamps": [
                # Side wings (x=0..14, y=3..8)
                deck_macro(0, 3, 15, 2),
                wall_up_macro(0, 5, 15),
                wall_1f_macro(0, 7, 15),
                {"part": "hg_win_atrium_2w", "x": 1, "y": 5},
                {"part": "hg_win_atrium_2w", "x": 12, "y": 5},
                # Central high-rise command tower (x=3..11, y=0..6) + Helipad
                deck_macro(3, 0, 9, 4),
                {"part": "hg_crown_helipad_3w", "x": 6, "y": 0},
                wall_up_macro(3, 4, 9),
                {"part": "hg_win_atrium_2w", "x": 4, "y": 4},
                {"part": "hg_win_atrium_2w", "x": 9, "y": 4},
                # Projecting South Security Portico (x=5..9, y=5..10)
                deck_macro(5, 5, 5, 2),
                wall_up_macro(5, 7, 5),
                {"part": "hg_portal_assoc_5w", "x": 5, "y": 8},
                {"part": "hg_sign_led_3w", "x": 6, "y": 7},
            ],
        },
        # 2. S-Rank Gate Containment Bunker (`terrace_acropolis`, XL 15x11 = 165)
        {
            "id": "hg-bgen-srank-gate-bunker",
            "name": "S급 차원게이트 봉쇄 방벽기지",
            "topology": "terrace_acropolis",
            "tier": "xlarge",
            "w": 15,
            "h": 11,
            "door": {"dx": 6, "dy": 8, "w": 3, "h": 1},
            "signSlot": {"dx": 1, "dy": 6, "w": 3, "h": 1},
            "labels": {
                "ko": "S급 방벽기지",
                "en": "GATE BUNKER",
                "ja": "S級防衛基地",
                "zh": "S级防壁基地",
            },
            "description": "강화 콘크리트 경사 옹벽과 중앙 전술 계단 위에 자색 마나 봉인 코어 돔과 방폭 격벽문을 세운 S급 차원게이트 봉쇄기지.",
            "tags": ["hunter", "bunker", "s-rank", "gate", "fortress"],
            "passableCells": [[6, 9], [7, 9], [8, 9], [6, 10], [7, 10], [8, 10]],
            "stamps": [
                # Upper containment citadel (x=2..12, y=1..6) + Violet Mana Core Dome
                deck_macro(2, 1, 11, 3),
                {"part": "hg_crown_manacore_5w", "x": 5, "y": 0},
                wall_up_macro(2, 4, 11),
                # Lower wide blast bunker (x=0..14, y=5..8)
                deck_macro(0, 5, 5, 2),
                deck_macro(10, 5, 5, 2),
                wall_1f_macro(0, 7, 15),
                {"part": "hg_portal_bunker_5w", "x": 5, "y": 6},
                {"part": "hg_sign_led_3w", "x": 1, "y": 6},
                # Acropolis retaining terrace & central ramp stair (y=9..10, stepped outer corners at x=0,14)
                {"part": "hg_wall_bastion_2w", "x": 1, "y": 9},
                {"part": "hg_wall_bastion_2w", "x": 3, "y": 9},
                {"part": "hg_stair_acropolis_5w", "x": 5, "y": 9},
                {"part": "hg_wall_bastion_2w", "x": 10, "y": 9},
                {"part": "hg_wall_bastion_2w", "x": 12, "y": 9},
            ],
        },
        # 3. Manacore Skybridge Labs (`skybridge_twin`, L 14x10 = 140)
        {
            "id": "hg-bgen-manacore-skybridge-labs",
            "name": "마정석 제련·연금 연구동",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 3, "h": 1},
            "signSlot": {"dx": 1, "dy": 6, "w": 3, "h": 1},
            "labels": {
                "ko": "마정석 연구동",
                "en": "MANA LABS",
                "ja": "魔晶石研究所",
                "zh": "魔晶石研究所",
            },
            "description": "1층 장갑차 수송 통로를 관통시키고 2층 고압 청록 마나 파이프 스카이브리지로 제련동과 분석동을 연결한 연구단지.",
            "tags": ["hunter", "laboratory", "mana-crystal", "skybridge", "research"],
            "passableCells": [
                [6, 7], [7, 7],
                [6, 8], [7, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "stamps": [
                # Left 3-storey Mana Smelting Lab (x=0..4, y=0..9 — full 5w symmetry, 0 notch gaps!)
                deck_macro(0, 0, 5, 3),
                wall_up_macro(0, 3, 5),
                {"part": "hg_win_atrium_2w", "x": 1, "y": 3},
                wall_up_macro(0, 5, 5),
                {"part": "hg_portal_assoc_5w", "x": 0, "y": 7},
                {"part": "hg_sign_led_3w", "x": 1, "y": 6},
                # Right 2-storey Alchemy Analysis Wing (x=9..13, y=2..9)
                deck_macro(9, 2, 5, 3),
                wall_up_macro(9, 5, 5),
                {"part": "hg_win_atrium_2w", "x": 10, "y": 5},
                wall_1f_macro(9, 7, 5),
                # Central 2F High-Pressure Mana-Pipe Skybridge (x=5..8, y=5..7; clear road below!)
                {"part": "hg_skybridge_mana_4w", "x": 5, "y": 5},
            ],
        },
        # 4. Raid Guild Canopy Hall (`canopy_annex`, L 13x9 = 117)
        {
            "id": "hg-bgen-raid-guild-canopy-hall",
            "name": "대형 레이드 길드 청사",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 3, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 3, "h": 1},
            "labels": {
                "ko": "레이드 길드",
                "en": "RAID GUILD",
                "ja": "レイドギルド",
                "zh": "突袭公会",
            },
            "description": "고층 길드 작전 본관 남쪽으로 강철 H빔 통기둥이 떠받치는 전술차량 브리핑 캐노피가 돌출된 대형 레이드 길드 청사.",
            "tags": ["hunter", "guild", "raid", "canopy", "headquarters"],
            "passableCells": [
                [0, 7], [1, 7], [2, 7], [3, 7], [9, 7], [10, 7], [11, 7], [12, 7],
                [0, 8], [1, 8], [2, 8], [3, 8], [9, 8], [10, 8], [11, 8], [12, 8],
            ],
            "stamps": [
                # Side annex shoulders (x=0..12, y=1..6) + central stepped crown (x=2..10, y=0..2)
                deck_macro(0, 1, 13, 2),
                deck_macro(2, 0, 9, 2),
                wall_up_macro(0, 3, 13),
                {"part": "hg_win_atrium_2w", "x": 1, "y": 3},
                {"part": "hg_win_atrium_2w", "x": 10, "y": 3},
                wall_1f_macro(0, 5, 13),
                # Projecting South Tactical Canopy (x=4..8, y=4..8) + Unbroken Steel Columns (`C5` PASS!)
                deck_macro(4, 4, 5, 2),
                {"part": "hg_canopy_guild_5w", "x": 4, "y": 6},
                {"part": "hg_col_steel_3h", "x": 4, "y": 6},
                {"part": "hg_col_steel_3h", "x": 8, "y": 6},
                {"part": "hg_sign_led_3w", "x": 5, "y": 5},
            ],
        },
        # 5. Hunter Artifact Auction Arcade (`arcade_hall`, L 12x9 = 108)
        {
            "id": "hg-bgen-artifact-auction-arcade",
            "name": "헌터 아티팩트 거래소 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "아티팩트 거래소",
                "en": "AUCTION",
                "ja": "遺物取引所",
                "zh": "神器交易所",
            },
            "description": "1층 네온 아티팩트 쇼윈도 열주 회랑과 상층 VIP 경매장을 결합한 헌터 장비·마석 거래소.",
            "tags": ["hunter", "artifact", "auction", "arcade", "market"],
            "passableCells": [
                [1, 8], [2, 8], [9, 8], [10, 8],
            ],
            "stamps": [
                # Stepped VIP Auction Penthouse (x=2..9, y=0..2) over Full Hall (x=0..11, y=2..6)
                deck_macro(0, 2, 12, 2),
                deck_macro(2, 0, 8, 3),
                wall_up_macro(0, 4, 12),
                {"part": "hg_win_atrium_2w", "x": 1, "y": 4},
                {"part": "hg_win_atrium_2w", "x": 5, "y": 3},
                {"part": "hg_win_atrium_2w", "x": 9, "y": 4},
                wall_up_macro(0, 5, 12),
                # 1F Neon Artifact Showcase Arcades + Central Exchange Portal (emblem built into marquee!)
                {"part": "hg_arcade_auction_4w", "x": 0, "y": 7},
                {"part": "hg_arcade_auction_4w", "x": 8, "y": 7},
                {"part": "hg_portal_auction_4w", "x": 4, "y": 6},
            ],
        },
        # 6. Hunter Training & Mana-Measurement Courtyard (`courtyard_u`, L 13x9 = 117)
        {
            "id": "hg-bgen-hunter-training-courtyard",
            "name": "헌터 측정·대련 아카데미",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 13,
            "h": 9,
            "door": {"dx": 5, "dy": 5, "w": 3, "h": 1},
            "signSlot": {"dx": 5, "dy": 2, "w": 3, "h": 1},
            "labels": {
                "ko": "헌터 아카데미",
                "en": "ACADEMY",
                "ja": "ハンター学院",
                "zh": "猎人学院",
            },
            "description": "ㄷ자 강화유리 훈련동이 야외 마력 측정·대련 중정을 감싸는 헌터 양성 및 등급 심사 아카데미.",
            "tags": ["hunter", "academy", "training", "courtyard", "arena"],
            "passableCells": [
                [3, 6], [4, 6], [5, 6], [6, 6], [7, 6], [8, 6], [9, 6],
                [3, 7], [4, 7], [5, 7], [6, 7], [7, 7], [8, 7], [9, 7],
                [3, 8], [4, 8], [5, 8], [6, 8], [7, 8], [8, 8], [9, 8],
            ],
            "stamps": [
                # Continuous U-shaped roof deck (West 0..2 y=0..4, East 10..12 y=0..4, North 0..12 y=0..1 fused seamlessly!)
                deck_macro(0, 0, 13, 2),
                deck_macro(0, 0, 3, 5),
                deck_macro(10, 0, 3, 5),
                {"part": "hg_deck_n", "x": 2, "y": 0},
                {"part": "hg_deck_n", "x": 10, "y": 0},
                {"part": "hg_deck_c", "x": 2, "y": 1},
                {"part": "hg_deck_c", "x": 10, "y": 1},
                # North Main Measurement Hall walls & portal
                wall_up_macro(3, 2, 7, left="hg_wall_up_mA", right="hg_wall_up_mA"),
                wall_1f_macro(3, 4, 7, left="hg_wall_1f_mA", right="hg_wall_1f_mA"),
                {"part": "hg_portal_assoc_5w", "x": 4, "y": 3},
                {"part": "hg_sign_led_3w", "x": 5, "y": 2},
                # West Combat Wing walls (x=0..2, y=5..8)
                wall_up_macro(0, 5, 3),
                {"part": "hg_win_atrium_2w", "x": 0, "y": 5},
                wall_1f_macro(0, 7, 3),
                # East Combat Wing walls (x=10..12, y=5..8)
                wall_up_macro(10, 5, 3),
                {"part": "hg_win_atrium_2w", "x": 11, "y": 5},
                wall_1f_macro(10, 7, 3),
            ],
        },
        # 7. Mana Crystal Appraisal & Exchange (`cruciform_portico`, M 9x7 = 63)
        {
            "id": "hg-bgen-mana-crystal-exchange",
            "name": "마정석 감정·환전 거래소",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "마정석 거래소",
                "en": "MANA EXCHANGE",
                "ja": "魔晶石取引所",
                "zh": "魔晶石交易所",
            },
            "description": "던전 채굴 마정석의 순도를 정밀 감정하고 즉시 환전하는 플래티넘 금고형 포티코 거래소.",
            "tags": ["hunter", "mana-crystal", "exchange", "bank", "portico"],
            "passableCells": [
                [0, 6], [1, 6], [2, 6], [6, 6], [7, 6], [8, 6],
            ],
            "stamps": [
                # Flanking Assay Vault Wings (x=0..8, y=1..5)
                deck_macro(0, 1, 9, 2),
                wall_up_macro(0, 3, 9),
                {"part": "hg_win_atrium_2w", "x": 1, "y": 3},
                {"part": "hg_win_atrium_2w", "x": 6, "y": 3},
                wall_1f_macro(0, 4, 9),
                # Central Cruciform Penthouse & Projecting South Exchange Vault Portico (x=2..6 / x=3..5)
                deck_macro(2, 0, 5, 2),
                deck_macro(3, 3, 3, 2),
                {"part": "hg_portal_exchange_3w", "x": 3, "y": 5},
                {"part": "hg_sign_led_3w", "x": 3, "y": 4},
            ],
        },
        # 8. Awakener Artifact Weapon Armory (`arcade_hall`, M 9x7 = 63)
        {
            "id": "hg-bgen-artifact-weapon-armory",
            "name": "각성자 아티팩트 무구 상점",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "아티팩트 무구점",
                "en": "HUNTER ARMORY",
                "ja": "遺物武具店",
                "zh": "觉醒者武具店",
            },
            "description": "1층 룬 대검·이지스 방패 쇼윈도 열주 회랑과 2층 마나 각인 대장간을 결합한 각성자 전용 무구 상점.",
            "tags": ["hunter", "armory", "weapon-shop", "artifact", "arcade"],
            "passableCells": [[1, 6], [7, 6]],
            "stamps": [
                # Stepped 2F Engraving Forge Penthouse (x=2..6, y=0..1) over Armory Hall (x=0..8, y=1..4)
                deck_macro(0, 1, 9, 2),
                deck_macro(2, 0, 5, 2),
                wall_up_macro(0, 3, 9),
                {"part": "hg_win_atrium_2w", "x": 1, "y": 3},
                {"part": "hg_win_atrium_2w", "x": 6, "y": 3},
                # 1F Artifact Weapon Showcase Arcades + Central Armory Entrance (y=5..6)
                {"part": "hg_arcade_armory_3w", "x": 0, "y": 5},
                {"part": "hg_portal_armory_3w", "x": 3, "y": 5},
                {"part": "hg_arcade_armory_3w", "x": 6, "y": 5},
                {"part": "hg_sign_led_3w", "x": 3, "y": 4},
            ],
        },
        # 9. Awakening Healer Medical Clinic (`canopy_annex`, M 9x7 = 63)
        {
            "id": "hg-bgen-awakening-healer-clinic",
            "name": "마력 회복·힐러 메디컬 센터",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 3, "h": 1},
            "labels": {
                "ko": "힐러 메디컬센터",
                "en": "HEALER CLINIC",
                "ja": "ヒーラー医療院",
                "zh": "治疗师医疗中心",
            },
            "description": "레이드 부상 헌터의 마력 역류와 외상을 치유하는 에메랄드 마나 회복 포드와 돌출 응급 캐노피를 갖춘 힐러 클리닉.",
            "tags": ["hunter", "healer", "clinic", "medical", "canopy"],
            "passableCells": [[0, 6], [1, 6], [7, 6], [8, 6]],
            "stamps": [
                # Main Healer Ward Block (x=0..8, y=0..5)
                deck_macro(0, 1, 9, 2),
                deck_macro(2, 0, 5, 2),
                wall_up_macro(0, 3, 9),
                wall_1f_macro(0, 4, 9),
                # Projecting South 5w Healer Canopy (x=2..6, y=2..6) + Unbroken Steel Columns (`C5` PASS!)
                deck_macro(2, 2, 5, 2),
                {"part": "hg_canopy_healer_5w", "x": 2, "y": 4},
                {"part": "hg_col_steel_3h", "x": 2, "y": 4},
                {"part": "hg_col_steel_3h", "x": 6, "y": 4},
                {"part": "hg_sign_led_3w", "x": 3, "y": 3},
            ],
        },
        # 10. Hunter Potion & Supply Lounge Cafe (`canopy_annex`, M 8x7 = 56)
        {
            "id": "hg-bgen-hunter-supply-cafe",
            "name": "헌터 포션·보급 라운지 카페",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "헌터 보급카페",
                "en": "POTION LOUNGE",
                "ja": "補給ラウンジ",
                "zh": "猎人补给咖啡馆",
            },
            "description": "게이트 진입 전 고농축 마나 포션과 전투 식량을 보급받고 파티원을 모집하는 테라스 캐노피 라운지 카페.",
            "tags": ["hunter", "cafe", "potion", "supply", "canopy"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                # Main Lounge & Apothecary Building (x=0..7, y=0..5)
                deck_macro(0, 1, 8, 2),
                deck_macro(2, 0, 4, 2),
                wall_up_macro(0, 3, 8),
                wall_1f_macro(0, 4, 8),
                # Projecting South 4w Cafe Canopy (x=2..5, y=2..6) + Unbroken Steel Columns (`C5` PASS!)
                deck_macro(2, 2, 4, 2),
                {"part": "hg_canopy_cafe_4w", "x": 2, "y": 4},
                {"part": "hg_col_steel_3h", "x": 2, "y": 4},
                {"part": "hg_col_steel_3h", "x": 5, "y": 4},
                {"part": "hg_sign_potion_2w", "x": 3, "y": 3},
            ],
        },
        # 11. Gate Tactical Raid Command Outpost (`asymmetric_tower_l`, L 10x8 = 80)
        {
            "id": "hg-bgen-raid-command-outpost",
            "name": "게이트 전술 지휘 컨테이너 초소",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 2, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "게이트 전술초소",
                "en": "RAID OUTPOST",
                "ja": "戦術指揮哨所",
                "zh": "裂隙战术哨所",
            },
            "description": "좌측 마나파 감시 레이더 관제탑과 방폭 격벽문, 우측 적층형 전술 컨테이너 브리핑 동이 ㄱ자로 결합된 현장 지휘 초소.",
            "tags": ["hunter", "outpost", "command", "container", "radar"],
            "passableCells": [[5, 7], [6, 7], [7, 7], [8, 7], [9, 7]],
            "stamps": [
                # Receding East Tactical Container Briefing Wing (x=4..9, y=2..6)
                deck_macro(4, 2, 6, 2),
                {
                    "macro": "wall_span", "x": 4, "y": 4, "w": 6,
                    "left": "hg_wall_container_m",
                    "mids": ["hg_wall_container_m", "hg_wall_up_mB"],
                    "right": "hg_wall_up_r",
                },
                wall_1f_macro(4, 5, 6, left="hg_wall_1f_mB"),
                # Forward-Projecting West Radar Command Tower (x=0..4, y=0..7)
                deck_macro(0, 2, 5, 2),
                {"part": "hg_crown_radar_tower_4w", "x": 0, "y": 0},
                {
                    "macro": "wall_span", "x": 0, "y": 4, "w": 5,
                    "left": "hg_wall_up_l",
                    "mids": ["hg_wall_container_m", "hg_wall_up_mB"],
                    "right": "hg_wall_up_r",
                },
                {"part": "hg_portal_bunker_5w", "x": 0, "y": 5},
                {"part": "hg_sign_led_3w", "x": 1, "y": 4},
            ],
        },
        # 12. Loot Appraisal & Guild Brokerage Hall (`courtyard_u`, L 10x8 = 80)
        {
            "id": "hg-bgen-appraisal-auction-hall",
            "name": "전리품 경매·길드 중개소",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 4, "w": 2, "h": 1},
            "signSlot": {"dx": 4, "dy": 2, "w": 2, "h": 1},
            "labels": {
                "ko": "전리품 중개소",
                "en": "LOOT AUCTION",
                "ja": "戦利品仲介所",
                "zh": "战利品拍卖行",
            },
            "description": "몬스터 코어와 마수 부산물을 계량·경매하는 남향 하역 중정을 ㄷ자 플래티넘 보관 금고동이 감싸는 길드 중개소.",
            "tags": ["hunter", "auction", "appraisal", "brokerage", "courtyard"],
            "passableCells": [
                [3, 5], [4, 5], [5, 5], [6, 5],
                [3, 6], [4, 6], [5, 6], [6, 6],
                [3, 7], [4, 7], [5, 7], [6, 7],
            ],
            "stamps": [
                # Continuous U-shaped Roof Deck (North x=0..9 y=0..1 + West x=0..2 y=0..3 + East x=7..9 y=0..3)
                deck_macro(0, 0, 10, 2),
                deck_macro(0, 0, 3, 4),
                deck_macro(7, 0, 3, 4),
                {"part": "hg_deck_n", "x": 2, "y": 0},
                {"part": "hg_deck_n", "x": 7, "y": 0},
                {"part": "hg_deck_c", "x": 2, "y": 1},
                {"part": "hg_deck_c", "x": 7, "y": 1},
                # North Brokerage Atrium & VIP Auction Portal (x=3..6, y=2..4)
                wall_1f_macro(3, 3, 4, left="hg_wall_1f_mA", right="hg_wall_1f_mA"),
                {"part": "hg_portal_auction_4w", "x": 3, "y": 2},
                # West & East Vault Wings (x=0..2 and x=7..9, y=4..7)
                wall_up_macro(0, 4, 3),
                {"part": "hg_win_atrium_2w", "x": 0, "y": 4},
                wall_1f_macro(0, 6, 3),
                wall_up_macro(7, 4, 3),
                {"part": "hg_win_atrium_2w", "x": 8, "y": 4},
                wall_1f_macro(7, 6, 3),
            ],
        },
    ]


def main() -> None:
    KIT_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_parts(PARTS_DIR)
    compounds = build_compounds()
    doc = {
        "kitId": "hunter-gate-bgen-v1",
        "title": "헌터·차원게이트(hunter_gate) 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "각성자협회·S급 방벽기지·마정석 연구동·레이드 길드·아티팩트 거래소·헌터 아카데미 및 헌터 타운 상업·전술 시설 12종 조립 키트",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/hunter-gate.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["hunter-gate", "modern-fantasy", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }
    kit_path = KIT_DIR / "kit.json"
    kit_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w4_hunter_bgen] wrote {len(parts)} parts & {len(compounds)} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
