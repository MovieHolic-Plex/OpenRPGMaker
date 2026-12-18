#!/usr/bin/env python3
"""Wave-4 Cyberpunk-City Modular Building Kit (`cyberpunk-city-bgen-v1`).

Authors 30 crisp 16px-grid 3/4 architectural parts locked 100% to
`harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`)
and assembles 5 multi-topology L/XL Cyberpunk Megacity compounds:
  1. `cp-bgen-megacorp-arcology-spire` (`asymmetric_tower_l`, XL 15x12)
  2. `cp-bgen-kowloon-skybridge-hab`   (`skybridge_twin`,     L  14x10)
  3. `cp-bgen-nightmarket-tech-arcade` (`arcade_hall`,        L  12x9)
  4. `cp-bgen-trauma-ripperdoc-clinic` (`canopy_annex`,       L  12x9)
  5. `cp-bgen-syndicate-club-courtyard`(`courtyard_u`,        L  13x10)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness" / "building-gen" / "palettes" / "fable-city.json"
KIT_DIR = ROOT / "tiledata" / "cyberpunk-city" / "bgen-v1"
PARTS_DIR = KIT_DIR / "parts"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def load_ramps(path: Path = PAL_PATH) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


def hhash(x: int, y: int, seed: int = 19) -> int:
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
# Cyberpunk Material Shaders (Dark Gunmetal + Electric Cyan / Magenta Neon)
# Note: Never fill interiors with index 0 of dark ramps (`kuro[0]`, `glass[0]`, `navy[0]`)
# so `interior_dark0_ratio` stays near 0.00!
# ------------------------------------------------------------------------------

def gunmetal_panel_px(cv: PartCanvas, x: int, y: int, seed: int = 17) -> Color:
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


def kowloon_concrete_px(cv: PartCanvas, x: int, y: int, seed: int = 31) -> Color:
    """Weathered Kowloon ferroconcrete panel with rain-stain variation."""
    course = y // 5
    ry = y % 5
    bx = (x + (course % 2) * 8) % 16
    hh = hhash(x // 4, course, seed)
    if ry == 4 or bx == 0:
        return cv.c("ibushi", 2)
    if ry == 0:
        return cv.c("ibushi", 4)
    if hh % 6 == 0:
        return cv.c("pavement", 2)
    return cv.c("ibushi", 3)


def cyber_glass_px(cv: PartCanvas, lx: int, ly: int, accent: str = "cyan") -> Color:
    """Dark night-reflective cyber curtain glass with neon cyan or magenta sheen."""
    if lx == 0 or ly == 0:
        return cv.c("navy", 1)
    diag = lx + ly
    if accent == "magenta":
        if diag in (3, 4):
            return cv.c("pink", 4)
        if diag == 5:
            return cv.c("pink", 3)
        return cv.c("navy", 2 if lx < 4 else 1)
    if diag in (3, 4):
        return cv.c("glass", 5)
    if diag in (5, 9):
        return cv.c("teal", 3)
    return cv.c("glass", 2 if lx < 4 else 1)


def paint_neon_spandrel(cv: PartCanvas, x0: int, x1: int, y_top: int = 28, neon: str = "cyan") -> None:
    """4px dark steel spandrel with continuous neon bus-bar."""
    n_col = cv.c("teal", 4) if neon == "cyan" else cv.c("pink", 4)
    n_dim = cv.c("teal", 2) if neon == "cyan" else cv.c("pink", 2)
    for x in range(x0, x1 + 1):
        cv.set(x, y_top, cv.c("steel", 4))
        cv.set(x, y_top + 1, n_dim if (x % 8 == 0) else n_col)
        cv.set(x, y_top + 2, cv.c("kuro", 3))
        cv.set(x, y_top + 3, cv.c("kuro", 1))


def paint_cyber_plinth(cv: PartCanvas, x0: int, x1: int, y_bot: int, seed: int = 41) -> None:
    """Rain-slick dark armored street curb & plinth (`botLum ~ 34 <= 95`, P8 PASS)."""
    y0 = y_bot - 5
    for x in range(x0, x1 + 1):
        j = ((x + seed) % 8 == 0)
        cv.set(x, y0, cv.c("steel", 3 if not j else 2))
        cv.set(x, y0 + 1, cv.c("kuro", 3))
        cv.set(x, y0 + 2, cv.c("kuro", 2))
        cv.set(x, y0 + 3, cv.c("asphalt", 2 if not j else 1))
        cv.set(x, y0 + 4, cv.c("kuro", 1))
        cv.set(x, y0 + 5, cv.c("asphalt", 1 if (x + seed) % 3 != 0 else 0))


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
    # 1..9. 9-SLICE ARCOLOGY GUNMETAL & NEON-TRIM ROOF DECK (`1x1t`, 9 parts)
    # ==========================================================================
    def fill_cyber_deck(cv: PartCanvas, x0: int, y0: int, x1: int, y1: int, sh_n: bool = False, sh_w: bool = False) -> None:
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

    def cp_cop_n(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            cv.set(x, 0, cv.c("kuro", 1))
            cv.set(x, 1, cv.c("steel", 5 if x % 8 != 0 else 3))
            cv.set(x, 2, cv.c("steel", 3))
            cv.set(x, 3, cv.c("teal", 4 if x in (5, 6, 9, 10) else 2))

    def cp_cop_w(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            cv.set(0, y, cv.c("kuro", 1))
            cv.set(1, y, cv.c("steel", 5 if y % 8 != 0 else 3))
            cv.set(2, y, cv.c("steel", 3))
            cv.set(3, y, cv.c("kuro", 2))

    def cp_cop_e(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            cv.set(11, y, cv.c("kuro", 2))
            cv.set(12, y, cv.c("steel", 4 if y % 8 != 0 else 2))
            cv.set(13, y, cv.c("steel", 2))
            cv.set(14, y, cv.c("kuro", 2))
            cv.set(15, y, cv.c("kuro", 1))

    def cp_cop_s(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            cv.set(x, 11, cv.c("kuro", 2))
            cv.set(x, 12, cv.c("steel", 5 if x % 8 != 0 else 3))
            # Signature dual-tone neon roof rim (cyan + magenta alternating segments!)
            is_mag = (x // 8) % 2 == 1
            cv.set(x, 13, cv.c("pink", 4) if is_mag else cv.c("teal", 4))
            cv.set(x, 14, cv.c("kuro", 3))
            cv.set(x, 15, cv.c("kuro", 1))

    cv = reg("cp_deck_nw", "사이버 루프데크 북서", "deck_corner", 1, 1)
    fill_cyber_deck(cv, 4, 4, 15, 15, sh_n=True, sh_w=True)
    cp_cop_n(cv, 0, 15); cp_cop_w(cv, 0, 15)
    cv.set(0, 0, cv.c("kuro", 1)); cv.hline(1, 3, 1, cv.c("steel", 5)); cv.vline(1, 1, 3, cv.c("steel", 5))
    cv.save(parts_dir, "cp_deck_nw")

    cv = reg("cp_deck_n", "사이버 루프데크 북측", "deck_edge", 1, 1)
    fill_cyber_deck(cv, 0, 4, 15, 15, sh_n=True)
    cp_cop_n(cv, 0, 15)
    cv.save(parts_dir, "cp_deck_n")

    cv = reg("cp_deck_ne", "사이버 루프데크 북동", "deck_corner", 1, 1)
    fill_cyber_deck(cv, 0, 4, 10, 15, sh_n=True)
    cp_cop_n(cv, 0, 15); cp_cop_e(cv, 1, 15)
    cv.set(15, 0, cv.c("kuro", 1))
    cv.save(parts_dir, "cp_deck_ne")

    cv = reg("cp_deck_w", "사이버 루프데크 서측", "deck_edge", 1, 1)
    fill_cyber_deck(cv, 4, 0, 15, 15, sh_w=True)
    cp_cop_w(cv, 0, 15)
    cv.save(parts_dir, "cp_deck_w")

    cv = reg("cp_deck_c", "사이버 루프데크 중앙", "deck_fill", 1, 1)
    fill_cyber_deck(cv, 0, 0, 15, 15)
    cv.save(parts_dir, "cp_deck_c")

    cv = reg("cp_deck_e", "사이버 루프데크 동측", "deck_edge", 1, 1)
    fill_cyber_deck(cv, 0, 0, 10, 15)
    cp_cop_e(cv, 0, 15)
    cv.save(parts_dir, "cp_deck_e")

    cv = reg("cp_deck_sw", "사이버 루프데크 남서", "deck_corner", 1, 1)
    fill_cyber_deck(cv, 4, 0, 15, 10, sh_w=True)
    cp_cop_w(cv, 0, 14); cp_cop_s(cv, 1, 15)
    cv.vline(0, 11, 15, cv.c("kuro", 1))
    cv.save(parts_dir, "cp_deck_sw")

    cv = reg("cp_deck_s", "사이버 루프데크 남측", "deck_edge", 1, 1)
    fill_cyber_deck(cv, 0, 0, 15, 10)
    cp_cop_s(cv, 0, 15)
    cv.save(parts_dir, "cp_deck_s")

    cv = reg("cp_deck_se", "사이버 루프데크 남동", "deck_corner", 1, 1)
    fill_cyber_deck(cv, 0, 0, 10, 10)
    cp_cop_e(cv, 0, 14); cp_cop_s(cv, 0, 14)
    cv.vline(15, 11, 15, cv.c("kuro", 1))
    cv.save(parts_dir, "cp_deck_se")

    # ==========================================================================
    # 10..13. MEGACORP DARK-STEEL & NEON CURTAIN WALLS (`1x2t`, 4 parts)
    # ==========================================================================
    def build_corp_wall(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(28):
            for x in range(16):
                cv.set(x, y, cv.c("kuro", 1) if y == 0 else gunmetal_panel_px(cv, x, y, seed))
        wx0 = 4 if mode == "left" else 2
        wx1 = 11 if mode == "right" else 13
        cv.rect(wx0 - 1, 3, wx1 + 1, 25, cv.c("kuro", 1))
        accent = "magenta" if variant == "B" else "cyan"
        for y in range(4, 25):
            for x in range(wx0, wx1 + 1):
                if y == 14:
                    cv.set(x, y, cv.c("pink", 4) if variant == "B" else cv.c("teal", 4))
                elif x == (wx0 + wx1) // 2:
                    cv.set(x, y, cv.c("steel", 3))
                else:
                    cv.set(x, y, cyber_glass_px(cv, x - wx0, y - 4, accent=accent))
        # Vertical neon data bus along mullion
        if mode == "mid":
            nx = 1 if variant == "A" else 14
            ncol = cv.c("teal", 5) if variant == "A" else cv.c("pink", 4)
            for y in range(3, 26, 2):
                cv.set(nx, y, ncol)
        paint_neon_spandrel(cv, 0, 15, y_top=28, neon="magenta" if variant == "B" else "cyan")
        if mode in ("left", "right"):
            paint_chrome_edge(cv, mode, 0, 31, grounded=False)

    for pid, nm, rl, md, vr, sd in [
        ("cp_wall_corp_l", "메가코프 다크스틸 외벽 좌측", "wall_left", "left", "A", 11),
        ("cp_wall_corp_mA", "메가코프 시안 커튼월 중앙 A", "wall_mid", "mid", "A", 23),
        ("cp_wall_corp_mB", "메가코프 마젠타 커튼월 중앙 B", "wall_mid", "mid", "B", 37),
        ("cp_wall_corp_r", "메가코프 다크스틸 외벽 우측", "wall_right", "right", "A", 53),
    ]:
        cv = reg(pid, nm, rl, 1, 2)
        build_corp_wall(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 14..17. KOWLOON CAPSULE HAB & COOLANT-PIPE WALLS (`1x2t`, 4 parts)
    # ==========================================================================
    def build_hab_wall(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(28):
            for x in range(16):
                cv.set(x, y, cv.c("kuro", 2) if y == 0 else kowloon_concrete_px(cv, x, y, seed))
        if variant == "A":
            # Stacked twin capsule porthole windows (warm amber top, synth-pink bottom) + AC unit
            cv.rect(3, 3, 11, 11, cv.c("kuro", 1))
            cv.rect(4, 4, 10, 10, cv.c("orange", 4))
            cv.hline(5, 8, 5, cv.c("yellow", 5))
            cv.rect(3, 15, 9, 23, cv.c("kuro", 1))
            cv.rect(4, 16, 8, 22, cv.c("pink", 3))
            cv.hline(5, 7, 17, cv.c("pink", 5))
            # 3/4 exterior AC condenser unit (`윗면` visible at y=16..17!)
            cv.rect(10, 16, 14, 23, cv.c("steel", 3))
            cv.hline(10, 14, 16, cv.c("coolwhite", 4))
            cv.rect(11, 19, 13, 21, cv.c("kuro", 1))
        else:
            # Variant B: Cyan netrunner shutter window + vertical copper/neon conduit bundle
            cv.rect(2, 4, 10, 22, cv.c("kuro", 1))
            for y in range(5, 22):
                for x in range(3, 10):
                    cv.set(x, y, cv.c("teal", 4 if y % 3 == 0 else 2))
            # External vertical coolant pipes (`x=12..13`)
            cv.vline(12, 1, 27, cv.c("orange", 4))
            cv.vline(13, 1, 27, cv.c("cha", 3))
            for py in (6, 14, 22):
                cv.hline(11, 14, py, cv.c("steel", 4))
        paint_neon_spandrel(cv, 0, 15, y_top=28, neon="cyan" if variant == "A" else "magenta")
        if mode in ("left", "right"):
            paint_chrome_edge(cv, mode, 0, 31, grounded=False)

    for pid, nm, rl, md, vr, sd in [
        ("cp_wall_hab_l", "구룡 캡슐합 외벽 좌측", "wall_left", "left", "A", 67),
        ("cp_wall_hab_mA", "구룡 캡슐창·실외기 외벽 중앙 A", "wall_mid", "mid", "A", 79),
        ("cp_wall_hab_mB", "구룡 배관·넷러너창 외벽 중앙 B", "wall_mid", "mid", "B", 97),
        ("cp_wall_hab_r", "구룡 캡슐합 외벽 우측", "wall_right", "right", "A", 113),
    ]:
        cv = reg(pid, nm, rl, 1, 2)
        build_hab_wall(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 18..21. 1F GROUNDED CYBER STREETFRONT BAYS (`1x2t`, 4 parts, P8 PASS)
    # ==========================================================================
    def build_1f_cyber(cv: PartCanvas, mode: str, variant: str, seed: int) -> None:
        for y in range(26):
            for x in range(16):
                cv.set(x, y, gunmetal_panel_px(cv, x, y, seed))
        if variant == "A":
            # Recessed glowing neon cyber-vending / data-kiosk bay
            cv.rect(3, 4, 12, 23, cv.c("kuro", 1))
            cv.frame(3, 4, 12, 23, cv.c("steel", 4))
            cv.rect(5, 6, 10, 13, cv.c("pink", 4))
            cv.hline(6, 9, 8, cv.c("pink", 5))
            cv.rect(5, 15, 10, 21, cv.c("teal", 3))
            cv.hline(6, 9, 17, cv.c("teal", 5))
        else:
            # Heavy corrugated security roller shutter + hazard kickplate
            cv.rect(3, 5, 12, 24, cv.c("kuro", 1))
            for y in range(6, 22):
                cv.hline(4, 11, y, cv.c("steel", 3 if y % 2 == 0 else 2))
            cv.hline(4, 11, 9, cv.c("teal", 4))
            for x in range(4, 12):
                cv.set(x, 23, cv.c("yellow", 4) if (x // 2) % 2 == 0 else cv.c("kuro", 1))
        paint_cyber_plinth(cv, 0, 15, 31, seed=seed)
        if mode in ("left", "right"):
            paint_chrome_edge(cv, mode, 0, 31, grounded=True)

    for pid, nm, rl, md, vr, sd in [
        ("cp_wall_1f_l", "사이버 1층 어두운 기단벽 좌측", "wall_left", "left", "A", 127),
        ("cp_wall_1f_mA", "사이버 1층 네온키오스크 기단벽 A", "wall_mid", "mid", "A", 139),
        ("cp_wall_1f_mB", "사이버 1층 보안셔터 기단벽 B", "wall_mid", "mid", "B", 151),
        ("cp_wall_1f_r", "사이버 1층 어두운 기단벽 우측", "wall_right", "right", "A", 163),
    ]:
        cv = reg(pid, nm, rl, 1, 2, grounded=True)
        build_1f_cyber(cv, md, vr, sd)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 22. HOLOGRAPHIC NEON SIGNBOARD (`3x1t`, pixel-centered on 5w!)
    # ==========================================================================
    cv = reg("cp_sign_holo_3w", "사이버 홀로그램 픽토그램 현판 3w", "prop_addon", 3, 1)
    cv.rect(8, 2, 39, 13, cv.c("kuro", 1))
    cv.frame(9, 3, 38, 12, cv.c("pink", 4))
    cv.rect(10, 4, 37, 11, cv.c("navy", 1))
    # Synth-wave equalizer + glowing cyan cyber-prism pictogram (zero text)
    for bx, bh, rmp in [(13, 3, "pink"), (16, 5, "pink"), (19, 4, "teal"), (23, 6, "teal"), (27, 4, "teal"), (30, 5, "pink"), (33, 3, "pink")]:
        cv.vline(bx, 10 - bh, 10, cv.c(rmp, 5))
        cv.vline(bx + 1, 10 - bh + 1, 10, cv.c(rmp, 3))
    cv.save(parts_dir, "cp_sign_holo_3w")

    # ==========================================================================
    # 23. TRAUMA RIPPERDOC NEON CROSS SIGNBOARD (`2x1t`, centered on 4w! Geneva-safe!)
    # ==========================================================================
    cv = reg("cp_sign_trauma_2w", "트라우마 시안·에메랄드 십자 네온 현판", "prop_addon", 2, 1)
    # Dark obsidian-chrome frame + glowing electric emerald/cyan medical cross & magenta pulse wave!
    cv.rect(1, 1, 30, 14, cv.c("kuro", 1))
    cv.frame(2, 2, 29, 13, cv.c("steel", 5))
    cv.rect(3, 3, 28, 12, cv.c("navy", 1))
    # Glowing Cyber-Teal Cross (`x=7..13, y=4..10` — NEVER red on white!)
    cv.rect(9, 4, 11, 10, cv.c("teal", 5))
    cv.rect(7, 6, 13, 8, cv.c("teal", 5))
    cv.set(10, 7, cv.c("coolwhite", 5))
    # Continuous Glowing Magenta ECG Heartbeat Wave (`x=15..26`)
    ecg_pts = [(15, 8), (17, 8), (18, 6), (19, 4), (20, 10), (21, 7), (22, 5), (23, 8), (26, 8)]
    for (x0_e, y0_e), (x1_e, y1_e) in zip(ecg_pts, ecg_pts[1:]):
        if x0_e == x1_e:
            cv.vline(x0_e, y0_e, y1_e, cv.c("pink", 5))
        elif y0_e == y1_e:
            cv.hline(x0_e, x1_e, y0_e, cv.c("pink", 4))
        else:
            cv.vline(x0_e, y0_e, (y0_e + y1_e) // 2, cv.c("pink", 5))
            cv.vline(x1_e, (y0_e + y1_e) // 2, y1_e, cv.c("pink", 5))
    cv.save(parts_dir, "cp_sign_trauma_2w")

    # ==========================================================================
    # 24. MEGACORP & SYNDICATE NEON GRAND PORTAL (`5x3t` = 80x48px, grounded=True)
    # ==========================================================================
    cv = reg("cp_portal_arcology_5w", "메가코프·신디케이트 네온 대문 5w", "grand_portal", 5, 3, grounded=True)
    for y in range(42):
        for x in range(80):
            cv.set(x, y, gunmetal_panel_px(cv, x, y, 43))
    paint_cyber_plinth(cv, 0, 79, 47, seed=43)
    # Cantilevered chrome & dual-neon marquee (`y=1..9`)
    cv.rect(3, 1, 76, 9, cv.c("kuro", 2))
    cv.hline(3, 76, 1, cv.c("steel", 5))
    cv.hline(5, 74, 4, cv.c("pink", 5))
    cv.hline(5, 74, 5, cv.c("teal", 5))
    cv.hline(3, 76, 8, cv.c("steel", 4))
    # Twin vertical neon security pylons (`x=5..14` and `x=65..74`)
    for px0, rmp in [(5, "teal"), (65, "pink")]:
        cv.rect(px0, 10, px0 + 9, 45, cv.c("kuro", 2))
        cv.vline(px0, 10, 45, cv.c("steel", 4))
        cv.vline(px0 + 9, 10, 45, cv.c("steel", 3))
        cv.vline(px0 + 4, 12, 42, cv.c(rmp, 5))
        cv.vline(px0 + 5, 12, 42, cv.c(rmp, 3))
    # Recessed 2-storey cyber-glass security lobby (`x=16..63, y=10..44`)
    cv.rect(16, 10, 63, 44, cv.c("navy", 1))
    for y in range(11, 26):
        for x in range(18, 62):
            if x in (32, 47) or y == 18:
                cv.set(x, y, cv.c("steel", 4))
            else:
                cv.set(x, y, cyber_glass_px(cv, x - 18, y - 11, accent="magenta" if x > 40 else "cyan"))
    cv.rect(16, 26, 63, 28, cv.c("kuro", 3))
    cv.hline(18, 61, 27, cv.c("pink", 4))
    for y in range(29, 45):
        for x in range(20, 60):
            if x in (20, 39, 40, 59):
                cv.set(x, y, cv.c("teal", 4))
            else:
                cv.set(x, y, cv.c("glass", 3 if (x + y) % 6 != 0 else 5))
    # Wet neon-reflected granite threshold (`x=18..61, y=45..47`, C6 safe!)
    cv.hline(18, 61, 45, cv.c("steel", 4))
    cv.hline(18, 61, 46, cv.c("pavement", 2))
    cv.hline(18, 61, 47, cv.c("kuro", 2))
    cv.save(parts_dir, "cp_portal_arcology_5w")

    # ==========================================================================
    # 25. NIGHT-MARKET BAZAAR PORTAL (`4x3t` = 64x48px, grounded=True)
    # ==========================================================================
    cv = reg("cp_portal_bazaar_4w", "사이버 야시장 전자상가 아치문 4w", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, kowloon_concrete_px(cv, x, y, 59))
    paint_cyber_plinth(cv, 0, 63, 47, seed=59)
    # Built-in centered neon marquee (`x=12..51, y=1..10` -> signSlot dx+1, w=2!)
    cv.rect(4, 1, 59, 10, cv.c("kuro", 1))
    cv.frame(5, 2, 58, 9, cv.c("teal", 4))
    cv.rect(16, 3, 47, 8, cv.c("navy", 1))
    cv.frame(16, 3, 47, 8, cv.c("pink", 4))
    for dx in range(-3, 4):
        cv.set(31 + dx, 5, cv.c("yellow", 5))
        cv.set(31 + dx, 6, cv.c("pink", 4))
    # Neon-draped cyber bazaar gateway (`x=10..53, y=12..45`)
    cv.rect(10, 12, 53, 44, cv.c("navy", 1))
    for px0 in (4, 54):
        cv.rect(px0, 11, px0 + 5, 45, cv.c("steel", 3))
        cv.vline(px0 + 2, 13, 43, cv.c("yellow", 4))
    # Hanging neon banner lanterns under lintel (`y=13..19`)
    for lx0, rmp in [(14, "pink"), (24, "teal"), (34, "yellow"), (44, "pink")]:
        cv.rect(lx0, 13, lx0 + 5, 19, cv.c(rmp, 4))
        cv.hline(lx0 + 1, lx0 + 4, 15, cv.c(rmp, 5))
    # Glowing interior tech corridor & open market threshold
    for y in range(22, 45):
        for x in range(14, 50):
            if x in (14, 31, 32, 49):
                cv.set(x, y, cv.c("teal", 4))
            else:
                cv.set(x, y, cv.c("glass", 2 if y < 36 else 3))
    cv.hline(12, 51, 45, cv.c("steel", 4))
    cv.hline(12, 51, 46, cv.c("pavement", 2))
    cv.hline(12, 51, 47, cv.c("kuro", 2))
    cv.save(parts_dir, "cp_portal_bazaar_4w")

    # ==========================================================================
    # 26. TRAUMA RIPPERDOC AV-AMBULANCE CANOPY (`4x3t` = 64x48px, grounded=True)
    # ==========================================================================
    cv = reg("cp_canopy_trauma_4w", "트라우마 AV 구급 돌출 캐노피 4w", "canopy_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, gunmetal_panel_px(cv, x, y, 73))
    # Sleek white-chrome & bio-teal Trauma Team cantilevered canopy fascia (`y=0..8`)
    cv.rect(0, 0, 63, 8, cv.c("steel", 3))
    cv.hline(0, 63, 0, cv.c("coolwhite", 5))
    cv.hline(0, 63, 1, cv.c("coolwhite", 4))
    cv.hline(2, 61, 4, cv.c("teal", 5))
    cv.hline(2, 61, 5, cv.c("green", 4))
    cv.hline(0, 63, 7, cv.c("steel", 5))
    cv.hline(0, 63, 8, cv.c("kuro", 1))
    # Pressurized sterile bio-glass trauma bay doors (`x=14..49, y=12..41`)
    cv.rect(14, 12, 49, 41, cv.c("glass", 1))
    for y in range(13, 41):
        for x in range(16, 48):
            if x in (16, 31, 32, 47) or y == 24:
                cv.set(x, y, cv.c("coolwhite", 5))
            else:
                cv.set(x, y, cyber_glass_px(cv, x - 16, y - 13, accent="cyan"))
    # Grounded AV drop-off deck pad (`y=41..47`, opaque under columns at `y=44..47`!)
    cv.rect(0, 41, 63, 44, cv.c("steel", 4))
    cv.hline(0, 63, 41, cv.c("coolwhite", 5))
    for x in range(0, 64):
        hz = (x // 4) % 2 == 0
        cv.set(x, 45, cv.c("teal", 4) if hz else cv.c("kuro", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp_canopy_trauma_4w")

    # ==========================================================================
    # 27. UNBROKEN CHROME & NEON-CONDUIT COLUMN (`1x3t` = 16x48px, P10 + C5 PASS)
    # ==========================================================================
    cv = reg("cp_col_chrome_3h", "사이버 크롬 통기둥 3h", "porch_column", 1, 3, minShaftPx=40)
    for y in range(0, 44):
        if y <= 3:
            cv.hline(3, 12, y, cv.c("kuro", 2))
            cv.hline(4, 11, y, cv.c("coolwhite", 5 if y == 1 else 3))
        elif y >= 40:
            cv.hline(3, 12, y, cv.c("kuro", 2))
            cv.hline(4, 11, y, cv.c("steel", 5 if y == 40 else 3))
        else:
            cv.set(5, y, cv.c("kuro", 1))
            cv.set(6, y, cv.c("coolwhite", 5))
            cv.set(7, y, cv.c("steel", 4))
            cv.set(8, y, cv.c("teal", 5 if y % 5 != 0 else 3))
            cv.set(9, y, cv.c("steel", 3))
            cv.set(10, y, cv.c("kuro", 1))
    cv.save(parts_dir, "cp_col_chrome_3h")

    # ==========================================================================
    # 28. NIGHT-MARKET HOLOGRAM TECH STALL ARCADE (`4x2t` = 64x32px, grounded=True)
    # ==========================================================================
    cv = reg("cp_arcade_nightmarket_4w", "1층 개방 홀로그램 전자상가 아케이드", "arcade_bay", 4, 2, grounded=True)
    cv.rect(0, 0, 63, 5, cv.c("kuro", 2))
    cv.hline(0, 63, 0, cv.c("steel", 4))
    cv.hline(2, 61, 3, cv.c("pink", 4))
    # Deep nightmarket interior + 3/4 tiled floor (`y=20..26`)
    cv.rect(6, 6, 57, 20, cv.c("navy", 1))
    for y in range(20, 27):
        for x in range(6, 58):
            cv.set(x, y, cv.c("tarmac", 2 if ((x // 4) + (y // 2)) % 2 == 0 else 1))
    # Left tech stall: 3/4 counter (`윗면` visible!) + glowing cyan cyberdeck CRT screens
    cv.rect(10, 18, 25, 24, cv.c("steel", 2))
    cv.hline(10, 25, 18, cv.c("coolwhite", 4))
    cv.hline(11, 24, 19, cv.c("teal", 4))
    cv.rect(12, 11, 17, 16, cv.c("teal", 5))
    cv.rect(19, 12, 23, 16, cv.c("pink", 4))
    # Right tech stall: 3/4 counter (`윗면` visible!) + magenta/amber implant canisters
    cv.rect(38, 18, 53, 24, cv.c("steel", 2))
    cv.hline(38, 53, 18, cv.c("coolwhite", 4))
    cv.hline(39, 52, 19, cv.c("pink", 4))
    cv.rect(40, 11, 44, 16, cv.c("yellow", 5))
    cv.rect(46, 10, 51, 16, cv.c("pink", 5))
    # Chrome arcade pillars
    for px0, pw in [(0, 6), (29, 6), (58, 6)]:
        for y in range(5, 27):
            cv.set(px0, y, cv.c("kuro", 1))
            cv.rect(px0 + 1, y, px0 + pw - 2, y, cv.c("steel", 4 if y % 6 != 0 else 2))
            cv.set(px0 + pw - 1, y, cv.c("kuro", 2))
    paint_cyber_plinth(cv, 0, 63, 31, seed=85)
    cv.save(parts_dir, "cp_arcade_nightmarket_4w")

    # ==========================================================================
    # 29. KOWLOON NEON PIPE & TRUSS SKYBRIDGE (`4x3t` = 64x48px, P6 PASS)
    # ==========================================================================
    cv = reg("cp_skybridge_kowloon_4w", "2층 배관·네온 철골 구름다리", "skybridge", 4, 3, grounded=True)
    # Corrugated bridge roof (`y=2..6`) + caged neon catwalk (`y=7..20`) + coolant pipes & hanging neon bar (`y=21..30`)
    cv.rect(0, 2, 63, 6, cv.c("tarmac", 2))
    cv.hline(0, 63, 2, cv.c("steel", 4))
    cv.hline(0, 63, 6, cv.c("pink", 4))
    cv.rect(0, 7, 63, 20, cv.c("kuro", 2))
    for x in range(0, 64):
        # Diagonal steel X-truss lattice over lit amber/cyan walkway
        if (x % 8) in (0, 7):
            cv.vline(x, 8, 19, cv.c("steel", 4))
        else:
            for y in range(9, 19):
                if (x + y) % 8 == 0 or (x - y) % 8 == 0:
                    cv.set(x, y, cv.c("steel", 3))
                else:
                    cv.set(x, y, cv.c("teal", 3) if y < 14 else cv.c("orange", 3))
    # Heavy yellow/cyan industrial pipes (`y=21..27`)
    cv.hline(0, 63, 21, cv.c("yellow", 4))
    cv.hline(0, 63, 22, cv.c("orange", 3))
    cv.hline(0, 63, 24, cv.c("teal", 5))
    cv.hline(0, 63, 25, cv.c("glass", 3))
    cv.hline(0, 63, 27, cv.c("steel", 2))
    # Hanging under-bridge neon sign bar (`x=18..45, y=28..32`, leaving bottom row 48px transparent!)
    cv.rect(18, 28, 45, 32, cv.c("kuro", 1))
    cv.hline(20, 43, 30, cv.c("pink", 5))
    for px0 in (0, 56):
        cv.rect(px0, 28, px0 + 7, 45, cv.c("kuro", 2))
        cv.vline(px0 + 2, 28, 45, cv.c("steel", 4))
        cv.hline(px0, px0 + 7, 46, cv.c("pavement", 1))
        cv.hline(px0, px0 + 7, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp_skybridge_kowloon_4w")

    # ==========================================================================
    # 30. MEGACORP ASYMMETRIC HOLO-ANTENNA CROWN (`4x4t` = 64x64px, pavilion_34)
    # ==========================================================================
    cv = reg("cp_crown_holo_spire_4w", "사이버 안테나·홀로그램 타워 크라운", "tower_top", 4, 4, projection="pavilion_34", minSideEavePx=12)
    # Overhanging 3/4 octagonal cyber-projector deck (`x=3..60`, `w_roof=58`, vertical side eaves `y=14..38` = 25px >= 12px!)
    # Stepping inward at `y=46..63` to structural core neck (`x=10..53`, `w_shaft=44`, overhang = `14px >= 8px`!)
    # Twin high-gain cyber communication spires rising above top well (`y=0..16`)
    cv.vline(20, 1, 15, cv.c("steel", 5)); cv.vline(21, 3, 15, cv.c("teal", 5))
    cv.vline(43, 4, 15, cv.c("steel", 5)); cv.vline(42, 6, 15, cv.c("pink", 5))
    cv.rect(19, 1, 21, 2, cv.c("teal", 5))
    cv.rect(42, 4, 44, 5, cv.c("pink", 5))
    # 3/4 Top Holo-Projector Emitter Well (`x=12..51, y=8..17`)
    cv.rect(12, 8, 51, 17, cv.c("steel", 4))
    cv.frame(12, 8, 51, 17, cv.c("kuro", 1))
    cv.rect(15, 10, 48, 15, cv.c("navy", 2))
    # Glowing 3D magenta-cyan hologram ring floating over emitter well (`cx=31.5, cy=12`)
    for y in range(5, 17):
        for x in range(21, 43):
            r = math.hypot((x - 31.5) / 9.5, (y - 11.0) / 4.8)
            if 0.65 <= r <= 1.0:
                cv.set(x, y, cv.c("pink", 5 if y < 11 else 4))
            elif r < 0.45:
                cv.set(x, y, cv.c("teal", 5))
    # Overhanging 3/4 beveled megacorp crown head (`x=3..60, y=14..39`)
    for y in range(14, 40):
        u = min(1.0, (y - 14) / 4.0)
        xl = int(round(11 - u * 8))   # -> 3
        xr = int(round(52 + u * 8))   # -> 60 (vertical span at x=4 and x=59 is y=18..39 = 22px!)
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y == 39:
                cv.set(x, y, cv.c("kuro", 1))
            elif y in (18, 37):
                cv.set(x, y, cv.c("teal", 4) if y == 18 else cv.c("pink", 4))
            elif x < xl + 8:
                cv.set(x, y, cv.c("steel", 4 if y % 4 != 0 else 3))
            elif x > xr - 8:
                cv.set(x, y, cv.c("kuro", 3 if y % 4 != 0 else 2))
            else:
                # Lit cyber-core louver bay on crown face
                if 22 <= y <= 34 and (x % 6 in (2, 3)):
                    cv.set(x, y, cv.c("teal", 5 if y < 28 else 3))
                else:
                    cv.set(x, y, cv.c("kuro", 3 if x < 34 else 2))
    # Stepped soffit transition (`y=40..44`) + narrower core neck (`x=10..53, y=45..63`, w_shaft=44!)
    cv.rect(6, 40, 57, 42, cv.c("steel", 3))
    cv.rect(8, 43, 55, 44, cv.c("kuro", 2))
    for y in range(45, 64):
        for x in range(10, 54):
            if x in (10, 53):
                cv.set(x, y, cv.c("kuro", 1))
            elif x in (11, 12, 51, 52):
                cv.set(x, y, cv.c("steel", 4 if x < 30 else 2))
            elif y in (61, 62):
                cv.set(x, y, cv.c("pink", 4) if y == 61 else cv.c("steel", 3))
            elif 16 <= x <= 47 and (x % 8 in (2, 3, 4, 5)) and 48 <= y <= 58:
                cv.set(x, y, cyber_glass_px(cv, x % 8, y - 48, accent="cyan"))
            else:
                cv.set(x, y, cv.c("kuro", 3))
    cv.save(parts_dir, "cp_crown_holo_spire_4w")

    # ==========================================================================
    # 31..38. NEON STREET EVERYDAY DISTRICT PARTS (M 8x7..9x7 & L 10x8)
    # ==========================================================================
    # 31. cp_arcade_ramen_2w (2x2 = 32x32px, arcade_bay, grounded=True — open neon ramen/izakaya counter stall)
    cv = reg("cp_arcade_ramen_2w", "홀로그램 라멘·이자카야 포장마차 회랑 2w", "arcade_bay", 2, 2, grounded=True)
    cv.rect(0, 0, 31, 4, cv.c("kuro", 2))
    cv.hline(0, 31, 0, cv.c("steel", 4))
    cv.hline(2, 29, 3, cv.c("pink", 4))
    cv.rect(4, 5, 27, 25, cv.c("navy", 1))
    # Hanging crimson-orange Japanese/cyber izakaya noren curtain flaps (`y=5..11`)
    for nx0 in (5, 11, 17, 22):
        cv.rect(nx0, 5, nx0 + 4, 11, cv.c("red", 4 if nx0 % 2 == 1 else 3))
        cv.hline(nx0 + 1, nx0 + 3, 7, cv.c("yellow", 5))
    # 3/4 warm wood ramen bar counter (`윗면` visible at y=18..19!) + steaming bowls & neon lantern
    cv.rect(6, 18, 25, 24, cv.c("wood", 4))
    cv.hline(6, 25, 18, cv.c("cedar", 6))
    cv.hline(6, 25, 19, cv.c("cedar", 5))
    cv.rect(9, 16, 12, 17, cv.c("white", 6))
    cv.rect(18, 16, 21, 17, cv.c("teal", 5))
    for px0 in (0, 28):
        cv.rect(px0, 5, px0 + 3, 25, cv.c("steel", 3))
        cv.vline(px0 + 1, 5, 25, cv.c("steel", 5))
    paint_cyber_plinth(cv, 0, 31, 31, seed=171)
    cv.save(parts_dir, "cp_arcade_ramen_2w")

    # 32. cp_portal_izakaya_4w (4x3 = 64x48px, grand_portal, grounded=True — hologram neon ramen izakaya portal)
    cv = reg("cp_portal_izakaya_4w", "네온 라멘·이자카야 노렌 대문 4w", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, kowloon_concrete_px(cv, x, y, 179))
    paint_cyber_plinth(cv, 0, 63, 47, seed=179)
    # Hologram Ramen Bowl & Chopsticks Neon Marquee (`x=6..57, y=1..10`)
    cv.rect(6, 1, 57, 10, cv.c("kuro", 1))
    cv.frame(7, 2, 56, 9, cv.c("pink", 4))
    cv.rect(18, 3, 45, 8, cv.c("navy", 1))
    cv.hline(26, 37, 6, cv.c("orange", 5))
    cv.hline(28, 35, 7, cv.c("red", 4))
    cv.hline(27, 36, 4, cv.c("teal", 5))
    # Warm cedar-framed izakaya entrance (`x=12..51, y=12..44`) with glowing crimson paper lanterns
    cv.rect(12, 12, 51, 44, cv.c("darkwood", 2))
    for lx0 in (7, 52):
        cv.rect(lx0, 14, lx0 + 4, 22, cv.c("red", 4))
        cv.hline(lx0 + 1, lx0 + 3, 17, cv.c("yellow", 5))
    for nx0 in (14, 23, 32, 41):
        cv.rect(nx0, 13, nx0 + 7, 20, cv.c("red", 3))
        cv.hline(nx0 + 1, nx0 + 6, 16, cv.c("orange", 5))
    for y in range(22, 45):
        for x in range(15, 49):
            if x in (15, 31, 32, 48) or y in (30, 38):
                cv.set(x, y, cv.c("cedar", 5))
            else:
                cv.set(x, y, cv.c("yellow", 4 if (x + y) % 5 == 0 else 3) if y < 38 else cv.c("wood", 3))
    cv.hline(14, 49, 45, cv.c("steel", 4))
    cv.hline(14, 49, 46, cv.c("pavement", 2))
    cv.hline(14, 49, 47, cv.c("kuro", 2))
    cv.save(parts_dir, "cp_portal_izakaya_4w")

    # 33. cp_canopy_blackmarket_4w (4x3 = 64x48px, canopy_portal, grounded=True — netrunner cyberdeck blackmarket canopy)
    cv = reg("cp_canopy_blackmarket_4w", "넷러너 사이버덱 암시장 캐노피 4w", "canopy_portal", 4, 3, grounded=True)
    for y in range(44):
        for x in range(64):
            cv.set(x, y, gunmetal_panel_px(cv, x, y, 187))
    # Cable-draped gunmetal & magenta-cyan canopy header (`y=0..8`)
    cv.rect(0, 0, 63, 8, cv.c("kuro", 2))
    cv.hline(0, 63, 0, cv.c("steel", 5))
    cv.hline(2, 61, 3, cv.c("pink", 5))
    cv.hline(2, 61, 5, cv.c("teal", 4))
    cv.hline(0, 63, 7, cv.c("steel", 4))
    cv.hline(0, 63, 8, cv.c("kuro", 1))
    # Flanking CRT & cyberdeck rig display cages (`x=4..17` and `x=46..59, y=12..39`)
    for wx0, wx1 in ((4, 17), (46, 59)):
        cv.rect(wx0, 12, wx1, 39, cv.c("kuro", 1))
        cv.frame(wx0, 12, wx1, 39, cv.c("steel", 3))
        cv.rect(wx0 + 2, 15, wx1 - 2, 22, cv.c("teal", 4))
        cv.hline(wx0 + 3, wx1 - 3, 17, cv.c("glass", 6))
        cv.rect(wx0 + 2, 26, wx1 - 2, 35, cv.c("pink", 4))
        cv.hline(wx0 + 3, wx1 - 3, 29, cv.c("yellow", 5))
    # Central encrypted airlock shop entrance (`x=20..43, y=12..41`)
    cv.rect(20, 12, 43, 41, cv.c("navy", 1))
    for y in range(13, 41):
        for x in range(21, 43):
            if x in (21, 31, 32, 42) or y == 25:
                cv.set(x, y, cv.c("teal", 4))
            else:
                cv.set(x, y, cyber_glass_px(cv, x - 21, y - 13, accent="magenta" if x > 31 else "cyan"))
    # Grounded wet chrome-curb apron (`y=41..47`, opaque under columns at y=44..47!)
    cv.rect(0, 41, 63, 44, cv.c("steel", 3))
    cv.hline(0, 63, 41, cv.c("steel", 5))
    for x in range(64):
        cv.set(x, 45, cv.c("pink", 4) if (x // 4) % 2 == 0 else cv.c("kuro", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp_canopy_blackmarket_4w")

    # 34. cp_arcade_chrome_3w (3x2 = 48x32px, arcade_bay, grounded=True — chrome prosthetic tuning garage bay)
    cv = reg("cp_arcade_chrome_3w", "크롬 의체 튜닝 정비 베이 회랑 3w", "arcade_bay", 3, 2, grounded=True)
    cv.rect(0, 0, 47, 4, cv.c("kuro", 2))
    cv.hline(0, 47, 0, cv.c("steel", 5))
    for x in range(2, 46):
        cv.set(x, 3, cv.c("yellow", 4) if (x // 3) % 2 == 0 else cv.c("kuro", 1))
    cv.rect(5, 5, 42, 25, cv.c("navy", 1))
    # 3/4 hydraulic cyber-workbench (`윗면` visible at y=18..19!) + chrome cyber-arm & diagnostic monitor
    cv.rect(9, 18, 26, 24, cv.c("steel", 2))
    cv.hline(9, 26, 18, cv.c("coolwhite", 5))
    cv.hline(10, 25, 19, cv.c("teal", 4))
    cv.rect(13, 12, 21, 17, cv.c("coolwhite", 5))
    cv.hline(14, 20, 14, cv.c("steel", 3))
    cv.rect(30, 10, 39, 17, cv.c("teal", 4))
    cv.rect(31, 11, 38, 16, cv.c("teal", 5))
    for px0 in (0, 43):
        cv.rect(px0, 5, px0 + 4, 25, cv.c("steel", 3))
        cv.vline(px0 + 1, 5, 25, cv.c("coolwhite", 4))
    paint_cyber_plinth(cv, 0, 47, 31, seed=199)
    cv.save(parts_dir, "cp_arcade_chrome_3w")

    # 35. cp_portal_chrome_3w (3x2 = 48x32px, portal, grounded=True — chrome mod workshop hydraulic gate)
    cv = reg("cp_portal_chrome_3w", "크롬 의체 공방 셔터 출입구 3w", "portal", 3, 2, grounded=True)
    for y in range(26):
        for x in range(48):
            cv.set(x, y, gunmetal_panel_px(cv, x, y, 211))
    paint_cyber_plinth(cv, 0, 47, 31, seed=211)
    cv.rect(3, 1, 44, 7, cv.c("kuro", 1))
    cv.frame(3, 1, 44, 7, cv.c("yellow", 4))
    cv.hline(14, 33, 4, cv.c("teal", 5))
    # Half-raised steel garage shutter (y=8..13) over lit workshop glass entrance (x=8..39, y=14..28)
    for y in range(8, 14):
        cv.hline(8, 39, y, cv.c("steel", 4 if y % 2 == 0 else 2))
    for y in range(14, 29):
        for x in range(8, 40):
            if x in (8, 23, 24, 39):
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 5 == 0 else 2))
    cv.hline(8, 39, 29, cv.c("steel", 4))
    cv.hline(8, 39, 30, cv.c("pavement", 2))
    cv.hline(8, 39, 31, cv.c("kuro", 2))
    cv.save(parts_dir, "cp_portal_chrome_3w")

    # 36. cp_portal_arcade_4w (4x3 = 64x48px, grand_portal, grounded=True — retro holo arcade center portal)
    cv = reg("cp_portal_arcade_4w", "레트로 홀로 오락실 네온 포털 4w", "grand_portal", 4, 3, grounded=True)
    for y in range(42):
        for x in range(64):
            cv.set(x, y, gunmetal_panel_px(cv, x, y, 223))
    paint_cyber_plinth(cv, 0, 63, 47, seed=223)
    # Synthwave magenta-yellow-cyan arcade marquee (`x=4..59, y=1..10`)
    cv.rect(4, 1, 59, 10, cv.c("kuro", 1))
    cv.frame(5, 2, 58, 9, cv.c("yellow", 5))
    cv.hline(8, 55, 4, cv.c("pink", 5))
    cv.hline(10, 53, 6, cv.c("teal", 5))
    # Open neon arcade foyer (`x=10..53, y=12..44`) lined with glowing CRT arcade cabinets!
    cv.rect(10, 12, 53, 44, cv.c("navy", 1))
    for cx0, rmp in ((13, "pink"), (20, "teal"), (37, "yellow"), (44, "pink")):
        cv.rect(cx0, 22, cx0 + 5, 42, cv.c("kuro", 3))
        cv.rect(cx0 + 1, 24, cx0 + 4, 30, cv.c(rmp, 5))
        cv.hline(cx0 + 1, cx0 + 4, 32, cv.c("coolwhite", 5))
    # Central glowing holo-carpet walkway (`x=27..36, y=16..44`)
    for y in range(16, 45):
        for x in range(27, 37):
            cv.set(x, y, cv.c("teal", 4) if x in (27, 36) else cv.c("navy", 3 if y % 4 != 0 else 4))
    cv.hline(12, 51, 45, cv.c("steel", 4))
    cv.hline(12, 51, 46, cv.c("pavement", 2))
    cv.hline(12, 51, 47, cv.c("kuro", 2))
    cv.save(parts_dir, "cp_portal_arcade_4w")

    # 37. cp_canopy_precinct_6w (6x3 = 96x48px, canopy_portal, grounded=True — Megacorp drone security precinct canopy)
    cv = reg("cp_canopy_precinct_6w", "메가코프 치안 드론 분소 장갑 캐노피 6w", "canopy_portal", 6, 3, grounded=True)
    for y in range(44):
        for x in range(96):
            cv.set(x, y, gunmetal_panel_px(cv, x, y, 239))
    # Armored Megacorp Security Canopy Fascia (`y=0..8`) with blue/red tactical beacons & hazard trim
    cv.rect(0, 0, 95, 8, cv.c("kuro", 2))
    cv.hline(0, 95, 0, cv.c("coolwhite", 5))
    cv.hline(0, 95, 1, cv.c("steel", 4))
    cv.hline(16, 79, 4, cv.c("blue", 5))
    cv.hline(16, 79, 5, cv.c("teal", 4))
    cv.rect(6, 3, 13, 6, cv.c("blue", 5))
    cv.rect(82, 3, 89, 6, cv.c("red", 4))
    cv.hline(0, 95, 8, cv.c("kuro", 1))
    # Flanking security drone charging bays (`x=6..25` and `x=70..89, y=12..39`)
    for wx0, wx1 in ((6, 25), (70, 89)):
        cv.rect(wx0, 12, wx1, 39, cv.c("navy", 1))
        cv.frame(wx0, 12, wx1, 39, cv.c("steel", 4))
        cv.rect(wx0 + 4, 20, wx1 - 4, 26, cv.c("coolwhite", 4))
        cv.hline(wx0 + 6, wx1 - 6, 22, cv.c("teal", 5))
    # Central reinforced checkpoint blast-glass doors (`x=30..65, y=12..41`)
    cv.rect(30, 12, 65, 41, cv.c("glass", 1))
    for y in range(13, 41):
        for x in range(32, 64):
            if x in (32, 47, 48, 63) or y == 25:
                cv.set(x, y, cv.c("coolwhite", 4))
            else:
                cv.set(x, y, cyber_glass_px(cv, x - 32, y - 13, accent="cyan"))
    # Full-width grounded tactical drop-off deck (`y=41..47`, opaque under columns at y=44..47!)
    cv.rect(0, 41, 95, 44, cv.c("steel", 3))
    cv.hline(0, 95, 41, cv.c("coolwhite", 4))
    for x in range(96):
        hz = (x // 4) % 2 == 0
        cv.set(x, 45, cv.c("yellow", 4) if hz else cv.c("kuro", 2))
        cv.set(x, 46, cv.c("pavement", 1))
        cv.set(x, 47, cv.c("asphalt", 1))
    cv.save(parts_dir, "cp_canopy_precinct_6w")

    # 38. cp_sign_cyberdeck_2w (2x1 = 32x16px, prop_addon — netrunner cyberdeck/circuit hologram sign)
    cv = reg("cp_sign_cyberdeck_2w", "넷러너 사이버덱 픽토그램 현판 2w", "prop_addon", 2, 1)
    cv.rect(1, 1, 30, 14, cv.c("kuro", 1))
    cv.frame(2, 2, 29, 13, cv.c("teal", 4))
    cv.rect(3, 3, 28, 12, cv.c("navy", 1))
    cv.rect(11, 5, 20, 10, cv.c("pink", 5))
    cv.rect(13, 6, 18, 9, cv.c("teal", 5))
    for px_pin in (7, 9, 22, 24):
        cv.hline(px_pin, px_pin + 1, 7, cv.c("yellow", 5))
    cv.save(parts_dir, "cp_sign_cyberdeck_2w")

    return defs


# ------------------------------------------------------------------------------
# Compound Specifications (5 Multi-Topology Cyberpunk Landmarks)
# ------------------------------------------------------------------------------

def deck_macro(x: int, y: int, w: int, h: int) -> dict[str, Any]:
    return {
        "macro": "deck_9slice",
        "x": x,
        "y": y,
        "w": w,
        "h": h,
        "nw": "cp_deck_nw",
        "n": "cp_deck_n",
        "ne": "cp_deck_ne",
        "w_edge": "cp_deck_w",
        "center": "cp_deck_c",
        "e_edge": "cp_deck_e",
        "sw": "cp_deck_sw",
        "s": "cp_deck_s",
        "se": "cp_deck_se",
    }


def corp_wall(x: int, y: int, w: int, left: str = "cp_wall_corp_l", right: str = "cp_wall_corp_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["cp_wall_corp_mA", "cp_wall_corp_mB"],
        "right": right,
    }


def hab_wall(x: int, y: int, w: int, left: str = "cp_wall_hab_l", right: str = "cp_wall_hab_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["cp_wall_hab_mA", "cp_wall_hab_mB"],
        "right": right,
    }


def street_1f(x: int, y: int, w: int, left: str = "cp_wall_1f_l", right: str = "cp_wall_1f_r") -> dict[str, Any]:
    return {
        "macro": "wall_span",
        "x": x,
        "y": y,
        "w": w,
        "left": left,
        "mids": ["cp_wall_1f_mA", "cp_wall_1f_mB"],
        "right": right,
    }


def build_compounds() -> list[dict[str, Any]]:
    return [
        # 1. Megacorp Neon Arcology Spire (`asymmetric_tower_l`, XL 15x12 = 180)
        {
            "id": "cp-bgen-megacorp-arcology-spire",
            "name": "메가코프 네온 아콜로지 타워",
            "topology": "asymmetric_tower_l",
            "tier": "xlarge",
            "w": 15,
            "h": 12,
            "door": {"dx": 2, "dy": 11, "w": 3, "h": 1},
            "signSlot": {"dx": 2, "dy": 8, "w": 3, "h": 1},
            "labels": {
                "ko": "메가코프 타워",
                "en": "MEGACORP",
                "ja": "メガコープ",
                "zh": "巨企生态塔",
            },
            "description": "비대칭 고층 사이버 안테나·홀로그램 크라운과 다크 스틸 커튼월, 시안·마젠타 네온 루프데크를 결합한 메가코프 본사 아콜로지.",
            "tags": ["cyberpunk", "megacorp", "arcology", "skyscraper", "neon"],
            "passableCells": [
                [7, 10], [8, 10], [9, 10], [10, 10], [11, 10], [12, 10], [13, 10], [14, 10],
                [7, 11], [8, 11], [9, 11], [10, 11], [11, 11], [12, 11], [13, 11], [14, 11],
            ],
            "stamps": [
                # East stepped corporate data-podium wing (x=6..14, y=5..9; 0-inset join at x=6!)
                deck_macro(6, 5, 9, 2),
                corp_wall(6, 7, 9, left="cp_wall_corp_mA"),
                street_1f(6, 8, 9, left="cp_wall_1f_mA"),
                # West soaring 5-storey Arcology Tower (x=0..6, y=0..11) + Holo Antenna Spire
                deck_macro(0, 3, 7, 3),
                {"part": "cp_crown_holo_spire_4w", "x": 1, "y": 0},
                corp_wall(0, 6, 7),
                corp_wall(0, 8, 7),
                street_1f(0, 10, 7),
                {"part": "cp_portal_arcology_5w", "x": 1, "y": 9},
                {"part": "cp_sign_holo_3w", "x": 2, "y": 8},
            ],
        },
        # 2. Kowloon Capsule-Hab Skybridge Block (`skybridge_twin`, L 14x10 = 140)
        {
            "id": "cp-bgen-kowloon-skybridge-hab",
            "name": "구룡 네온 캡슐합 스카이브리지 블록",
            "topology": "skybridge_twin",
            "tier": "large",
            "w": 14,
            "h": 10,
            "door": {"dx": 1, "dy": 9, "w": 3, "h": 1},
            "signSlot": {"dx": 1, "dy": 6, "w": 3, "h": 1},
            "labels": {
                "ko": "구룡 캡슐합",
                "en": "KOWLOON HAB",
                "ja": "九龍カプセル棟",
                "zh": "九龙胶囊楼",
            },
            "description": "1층 젖은 야시장 뒷골목이 관통하고 2층 냉각 배관·네온 철골 구름다리로 이어진 고밀도 구룡 캡슐 아파트 단지.",
            "tags": ["cyberpunk", "kowloon", "hab-block", "skybridge", "slums"],
            "passableCells": [
                [6, 7], [7, 7],
                [6, 8], [7, 8],
                [5, 9], [6, 9], [7, 9], [8, 9],
            ],
            "stamps": [
                # Left 3-storey Kowloon Capsule Tower (x=0..4, y=0..9)
                deck_macro(0, 0, 5, 3),
                hab_wall(0, 3, 5),
                hab_wall(0, 5, 5),
                {"part": "cp_portal_arcology_5w", "x": 0, "y": 7},
                {"part": "cp_sign_holo_3w", "x": 1, "y": 6},
                # Right 2-storey Hab & Netrunner Block (x=9..13, y=2..9)
                deck_macro(9, 2, 5, 3),
                hab_wall(9, 5, 5),
                street_1f(9, 8, 5),
                hab_wall(9, 6, 5),
                street_1f(9, 8, 5),
                # Central 2F Pipe-Truss Neon Skybridge (x=5..8, y=5..7)
                {"part": "cp_skybridge_kowloon_4w", "x": 5, "y": 5},
            ],
        },
        # 3. Night-Market Tech Arcade (`arcade_hall`, L 12x9 = 108)
        {
            "id": "cp-bgen-nightmarket-tech-arcade",
            "name": "사이버 야시장 전자상가 아케이드",
            "topology": "arcade_hall",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 6, "w": 2, "h": 1},
            "labels": {
                "ko": "사이버 전자상가",
                "en": "TECH ARCADE",
                "ja": "電脳市場",
                "zh": "赛博电子城",
            },
            "description": "1층 개방형 홀로그램 노점 기둥 아케이드와 상층 넷러너 서버·부품 도매층을 적층한 사이버 야시장 전자상가.",
            "tags": ["cyberpunk", "nightmarket", "arcade", "electronics", "netrunner"],
            "passableCells": [
                [1, 8], [2, 8], [9, 8], [10, 8],
            ],
            "stamps": [
                # Stepped Netrunner Server Penthouse (x=2..9, y=0..2) over Market Block (x=0..11, y=2..6)
                deck_macro(0, 2, 12, 2),
                hab_wall(0, 4, 12),
                deck_macro(2, 0, 8, 3),
                corp_wall(2, 3, 8),
                hab_wall(0, 5, 12),
                # 1F Open Hologram Tech Stalls + Central Bazaar Archway
                {"part": "cp_arcade_nightmarket_4w", "x": 0, "y": 7},
                {"part": "cp_arcade_nightmarket_4w", "x": 8, "y": 7},
                {"part": "cp_portal_bazaar_4w", "x": 4, "y": 6},
            ],
        },
        # 4. Trauma Ripperdoc Emergency Clinic (`canopy_annex`, L 12x9 = 108)
        {
            "id": "cp-bgen-trauma-ripperdoc-clinic",
            "name": "트라우마 리퍼닥 응급 클리닉",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 12,
            "h": 9,
            "door": {"dx": 5, "dy": 8, "w": 2, "h": 1},
            "signSlot": {"dx": 5, "dy": 5, "w": 2, "h": 1},
            "labels": {
                "ko": "트라우마 클리닉",
                "en": "RIPPERDOC",
                "ja": "リパードク医院",
                "zh": "创伤义体诊所",
            },
            "description": "AV 구급차 돌출 캐노피와 크롬 통기둥, 시안·에메랄드 십자 맥박 네온 픽토그램을 갖춘 사이버웨어 응급 수술 클리닉.",
            "tags": ["cyberpunk", "clinic", "ripperdoc", "trauma", "hospital"],
            "passableCells": [
                [0, 7], [1, 7], [2, 7], [3, 7], [8, 7], [9, 7], [10, 7], [11, 7],
                [0, 8], [1, 8], [2, 8], [3, 8], [8, 8], [9, 8], [10, 8], [11, 8],
            ],
            "stamps": [
                # Surgical Ward Main Block (x=0..11, y=1..6) + Central Cryo-Roof Deck (x=2..9, y=0..2)
                deck_macro(0, 1, 12, 2),
                deck_macro(2, 0, 8, 2),
                corp_wall(0, 3, 12),
                street_1f(0, 5, 12),
                # Projecting 4w AV Emergency Canopy (x=4..7, y=4..8) + Unbroken Chrome Columns (`C5` PASS!)
                deck_macro(4, 4, 4, 2),
                {"part": "cp_canopy_trauma_4w", "x": 4, "y": 6},
                {"part": "cp_col_chrome_3h", "x": 4, "y": 6},
                {"part": "cp_col_chrome_3h", "x": 7, "y": 6},
                {"part": "cp_sign_trauma_2w", "x": 5, "y": 5},
            ],
        },
        # 5. Syndicate Synth Nightclub Courtyard (`courtyard_u`, L 13x10 = 130)
        {
            "id": "cp-bgen-syndicate-club-courtyard",
            "name": "신디케이트 신스 나이트클럽 중정",
            "topology": "courtyard_u",
            "tier": "large",
            "w": 13,
            "h": 10,
            "door": {"dx": 5, "dy": 6, "w": 3, "h": 1},
            "signSlot": {"dx": 5, "dy": 3, "w": 3, "h": 1},
            "labels": {
                "ko": "신디케이트 클럽",
                "en": "SYNTH CLUB",
                "ja": "シンセクラブ",
                "zh": "辛迪加夜店",
            },
            "description": "ㄷ자 시안·마젠타 네온 VIP 라운지 윙이 중앙 홀로그램 대기 중정과 보안 게이트를 감싸는 언더월드 신스 나이트클럽.",
            "tags": ["cyberpunk", "nightclub", "syndicate", "courtyard", "lounge"],
            "passableCells": [
                [3, 7], [4, 7], [5, 7], [6, 7], [7, 7], [8, 7], [9, 7],
                [3, 8], [4, 8], [5, 8], [6, 8], [7, 8], [8, 8], [9, 8],
                [3, 9], [4, 9], [5, 9], [6, 9], [7, 9], [8, 9], [9, 9],
            ],
            "stamps": [
                # Continuous U-shaped Neon Roof Deck (North 0..12 y=0..2 + West 0..2 y=0..5 + East 10..12 y=0..5)
                deck_macro(0, 0, 13, 3),
                deck_macro(0, 0, 3, 6),
                deck_macro(10, 0, 3, 6),
                {"part": "cp_deck_n", "x": 2, "y": 0},
                {"part": "cp_deck_n", "x": 10, "y": 0},
                {"part": "cp_deck_c", "x": 2, "y": 1},
                {"part": "cp_deck_c", "x": 10, "y": 1},
                {"part": "cp_deck_c", "x": 2, "y": 2},
                {"part": "cp_deck_c", "x": 10, "y": 2},
                # North Main Dancefloor Facade & VIP Security Portal (x=3..9, y=3..6)
                corp_wall(3, 3, 7, left="cp_wall_corp_mB", right="cp_wall_corp_mB"),
                street_1f(3, 5, 7, left="cp_wall_1f_mA", right="cp_wall_1f_mA"),
                {"part": "cp_portal_arcology_5w", "x": 4, "y": 4},
                {"part": "cp_sign_holo_3w", "x": 5, "y": 3},
                # West & East Neon VIP Lounge Wings (y=6..9)
                corp_wall(0, 6, 3),
                street_1f(0, 8, 3),
                corp_wall(10, 6, 3),
                street_1f(10, 8, 3),
            ],
        },
        # 6. Hologram Neon Ramen & Izakaya (`arcade_hall`, M 8x7 = 56)
        {
            "id": "cp-bgen-neon-ramen-izakaya",
            "name": "홀로그램 네온 라멘·이자카야",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 2, "h": 1},
            "labels": {
                "ko": "네온 라멘주점",
                "en": "NEON RAMEN",
                "ja": "電脳ラーメン酒場",
                "zh": "霓虹拉面居酒屋",
            },
            "description": "1층 개방형 노렌 포장마차 바 카운터 회랑과 라멘 홀로그램 간판 위로 구룡식 다락 주방이 적층된 사이버 이자카야.",
            "tags": ["cyberpunk", "ramen", "izakaya", "arcade", "food"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                # Stepped 2F Kitchen & Hab Loft (x=1..6, y=0..1) over Street Block (x=0..7, y=1..4)
                deck_macro(0, 1, 8, 2),
                deck_macro(1, 0, 6, 2),
                hab_wall(0, 3, 8),
                # 1F Open Neon Ramen Bar Stalls + Central Izakaya Noren Portal
                {"part": "cp_arcade_ramen_2w", "x": 0, "y": 5},
                {"part": "cp_arcade_ramen_2w", "x": 6, "y": 5},
                {"part": "cp_portal_izakaya_4w", "x": 2, "y": 4},
            ],
        },
        # 7. Netrunner Cyberdeck Blackmarket Shop (`canopy_annex`, M 8x7 = 56)
        {
            "id": "cp-bgen-cyberdeck-blackmarket-shop",
            "name": "넷러너 사이버덱 암시장 상가",
            "topology": "canopy_annex",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "사이버덱 암시장",
                "en": "CYBERDECK SHOP",
                "ja": "電脳闇商店",
                "zh": "赛博黑市商行",
            },
            "description": "불법 개조 사이버덱과 아이스브레이커 칩을 밀거래하는 넷러너 서버 은신처와 크롬 통기둥 차양 상가.",
            "tags": ["cyberpunk", "cyberdeck", "blackmarket", "netrunner", "canopy"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                # Main Netrunner Server Den (x=0..7, y=0..5)
                deck_macro(0, 1, 8, 2),
                deck_macro(2, 0, 4, 2),
                hab_wall(0, 3, 8),
                street_1f(0, 4, 8),
                # Projecting South 4w Blackmarket Canopy (x=2..5, y=2..6) + Unbroken Chrome Columns (`C5` PASS!)
                deck_macro(2, 2, 4, 2),
                {"part": "cp_canopy_blackmarket_4w", "x": 2, "y": 4},
                {"part": "cp_col_chrome_3h", "x": 2, "y": 4},
                {"part": "cp_col_chrome_3h", "x": 5, "y": 4},
                {"part": "cp_sign_cyberdeck_2w", "x": 3, "y": 3},
            ],
        },
        # 8. Synthwave Neon Bar & Nightclub (`asymmetric_tower_l`, L 10x8 = 80)
        {
            "id": "cp-bgen-synth-bar-nightclub",
            "name": "신스웨이브 네온 클럽 바",
            "topology": "asymmetric_tower_l",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 2, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 1, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "신스웨이브 클럽",
                "en": "SYNTHWAVE BAR",
                "ja": "シンセバー",
                "zh": "合成波霓虹酒吧",
            },
            "description": "좌측 홀로그램 안테나 크라운 타워와 이퀄라이저 네온 정문, 우측 마젠타 VIP 칵테일 라운지가 ㄱ자로 맞물린 나이트클럽 바.",
            "tags": ["cyberpunk", "nightclub", "bar", "synthwave", "neon"],
            "passableCells": [[5, 7], [6, 7], [7, 7], [8, 7], [9, 7]],
            "stamps": [
                # Receding East Magenta Synth-Lounge Wing (x=4..9, y=2..6)
                deck_macro(4, 2, 6, 2),
                corp_wall(4, 4, 6, left="cp_wall_corp_mB"),
                street_1f(4, 5, 6, left="cp_wall_1f_mA"),
                # Forward-Projecting West Holo-Spire Club Tower (x=0..4, y=0..7)
                deck_macro(0, 2, 5, 2),
                {"part": "cp_crown_holo_spire_4w", "x": 0, "y": 0},
                corp_wall(0, 4, 5),
                {"part": "cp_portal_arcology_5w", "x": 0, "y": 5},
                {"part": "cp_sign_holo_3w", "x": 1, "y": 4},
            ],
        },
        # 9. Chrome Prosthetic Mod Workshop (`arcade_hall`, M 9x7 = 63)
        {
            "id": "cp-bgen-chrome-mod-workshop",
            "name": "크롬 의체 튜닝 정비 공방",
            "topology": "arcade_hall",
            "tier": "medium",
            "w": 9,
            "h": 7,
            "door": {"dx": 4, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "크롬 의체공방",
                "en": "CHROME MODS",
                "ja": "義体整備工房",
                "zh": "义体改装工坊",
            },
            "description": "1층 개방형 크롬 의체 튜닝 작업대 아케이드와 유압 셔터 게이트 위로 냉각 배관 연구층을 얹은 사이버웨어 공방.",
            "tags": ["cyberpunk", "chrome", "cyberware", "workshop", "arcade"],
            "passableCells": [[1, 6], [7, 6]],
            "stamps": [
                # Stepped 2F Cyberware Tuning Lab (x=2..6, y=0..1) over Workshop Hall (x=0..8, y=1..4)
                deck_macro(0, 1, 9, 2),
                deck_macro(2, 0, 5, 2),
                hab_wall(0, 3, 9),
                # 1F Open Chrome Prosthetic Garage Bays + Central Hydraulic Shutter Portal (y=5..6)
                {"part": "cp_arcade_chrome_3w", "x": 0, "y": 5},
                {"part": "cp_portal_chrome_3w", "x": 3, "y": 5},
                {"part": "cp_arcade_chrome_3w", "x": 6, "y": 5},
                {"part": "cp_sign_holo_3w", "x": 3, "y": 4},
            ],
        },
        # 10. Retro Holo Arcade Parlor (`cruciform_portico`, M 8x7 = 56)
        {
            "id": "cp-bgen-holo-arcade-parlor",
            "name": "레트로 홀로 오락실 센터",
            "topology": "cruciform_portico",
            "tier": "medium",
            "w": 8,
            "h": 7,
            "door": {"dx": 3, "dy": 6, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 3, "w": 2, "h": 1},
            "labels": {
                "ko": "홀로 오락실",
                "en": "HOLO ARCADE",
                "ja": "ホロゲーム場",
                "zh": "全息电玩城",
            },
            "description": "CRT 아케이드 캐비닛들이 도열한 네온 포티코 로비와 중앙 홀로그램 옥탑을 갖춘 레트로 사이버 오락실 센터.",
            "tags": ["cyberpunk", "arcade-parlor", "game-center", "holo", "portico"],
            "passableCells": [[0, 6], [1, 6], [6, 6], [7, 6]],
            "stamps": [
                # Flanking VR & Retro Game Wings (x=0..7, y=1..5)
                deck_macro(0, 1, 8, 2),
                corp_wall(0, 3, 8),
                street_1f(0, 4, 8),
                # Central Cruciform Crown & Projecting South Neon Arcade Portico (x=2..5, y=0..6)
                deck_macro(2, 0, 4, 2),
                deck_macro(2, 2, 4, 2),
                {"part": "cp_portal_arcade_4w", "x": 2, "y": 4},
                {"part": "cp_sign_cyberdeck_2w", "x": 3, "y": 3},
            ],
        },
        # 11. Megacorp Drone Security Precinct (`canopy_annex`, L 10x8 = 80)
        {
            "id": "cp-bgen-corp-security-precinct",
            "name": "메가코프 치안 드론 분소",
            "topology": "canopy_annex",
            "tier": "large",
            "w": 10,
            "h": 8,
            "door": {"dx": 4, "dy": 7, "w": 2, "h": 1},
            "signSlot": {"dx": 3, "dy": 4, "w": 3, "h": 1},
            "labels": {
                "ko": "메가코프 치안분소",
                "en": "CORP PRECINCT",
                "ja": "企業治安分署",
                "zh": "巨企治安分署",
            },
            "description": "순찰 드론 충전 도크와 경광등 장갑 캐노피, 다크 스틸 장갑 외벽으로 무장한 메가코프 지역 치안 통제 분소.",
            "tags": ["cyberpunk", "security", "precinct", "megacorp", "drone"],
            "passableCells": [[0, 7], [1, 7], [8, 7], [9, 7]],
            "stamps": [
                # Main 3-storey Megacorp Enforcer Block (x=0..9, y=0..6)
                deck_macro(0, 1, 10, 2),
                deck_macro(2, 0, 6, 2),
                corp_wall(0, 3, 10),
                street_1f(0, 5, 10),
                # Projecting South 6w Drone Security Canopy (x=2..7, y=3..7) + Unbroken Chrome Columns (`C5` PASS!)
                deck_macro(2, 3, 6, 2),
                {"part": "cp_canopy_precinct_6w", "x": 2, "y": 5},
                {"part": "cp_col_chrome_3h", "x": 2, "y": 5},
                {"part": "cp_col_chrome_3h", "x": 7, "y": 5},
                {"part": "cp_sign_holo_3w", "x": 3, "y": 4},
            ],
        },
    ]


def main() -> None:
    KIT_DIR.mkdir(parents=True, exist_ok=True)
    parts = generate_parts(PARTS_DIR)
    compounds = build_compounds()
    doc = {
        "kitId": "cyberpunk-city-bgen-v1",
        "title": "사이버펑크 시티(cyberpunk_city) 조립형 중·대형(M·L·XL) 건축 키트 v1",
        "summary": "메가코프 아콜로지·구룡 캡슐합·사이버 야시장·트라우마 클리닉·신디케이트 클럽 및 네온 거리 상업·치안 시설 11종 조립 키트",
        "model": "gemini-4-carbon (thought_level: medium)",
        "license": "CC0",
        "palette": "../../../harness/building-gen/palettes/fable-city.json",
        "partsDir": "parts",
        "assembledDir": "assembled",
        "tags": ["cyberpunk", "neon", "buildings", "modular", "3/4", "building-gen"],
        "parts": parts,
        "compounds": compounds,
    }
    kit_path = KIT_DIR / "kit.json"
    kit_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[w4_cyberpunk_bgen] wrote {len(parts)} parts & {len(compounds)} compounds -> {kit_path}")


if __name__ == "__main__":
    main()
