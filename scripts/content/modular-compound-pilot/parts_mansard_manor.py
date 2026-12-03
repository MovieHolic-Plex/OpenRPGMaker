#!/usr/bin/env python3
"""
Fable / Mother-3 / Beodeul-Grade Hand-Sculpted Mansard & Brick/Quoin Manor Kit
==============================================================================
Standalone modular part generator (`generate_mansard_parts(parts_dir: Path) -> list[dict]`)
locked 100% to `harness/building-gen/palettes/fable-city.json` (`pv=0, av=0, pb=0`).

Key Craft Upgrades over v1:
  1. ZERO `#14121f` (`kuro[0]`) black cartoon wireframes — all outer silhouettes use
     material-colored sel-out (`kawara[1]`/`tile[0]` slate, `pavement[1]`/`stone[0]` stone,
     `brick[0]`/`cha[1]` brick), and internal boundaries separate via value/hue contrast
     + 1–3px soft cast shadows.
  2. Calm, painterly flat zinc/concrete roof deck (`m_deck_*`, 11 parts) with 4px soft
     North/West parapet shadow gradient, faint hairline slab joints + 1px corner glints,
     3px cream-limestone parapet coping, subtle organic moss/patina on `_b` variants,
     and seamless East curb (`x=6..8`) + receding shaded East slate skirt (`x=9..15`).
  3. Organic scalloped fish-scale slate mansard skirts (`m_skirt_*`, 4 parts), 3/4 square
     pavilion turret (`m_turret_top`), and zero-seam `╱╲` cross-gable parts (`m_gable_cap`,
     `m_gable_slope`, `m_gable_front`) with 16px-periodic diagonal scalloped courses.
  4. Irregular staggered Flemish-bond brick & dressed limestone quoins (`m_wall_*`, 6 parts),
     segmental arched-keystone windows with 1px cream muntins & diagonal sky-blue glints,
     flowerbox variant (`m_wall_win_m_b`), seamless `4x2t` courtyard portal (`m_door_portal_4w`)
     with 3/4 pitched slate entrance hood, dark-granite semi-basement plinths (`m_plinth_*`),
     sculpted 2F stone balustrade terrace stair (`m_side_stair`), and 3/4 top-down brick
     chimney (`addon_chimney_brick`).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PAL_PATH = ROOT / "harness/building-gen/palettes/fable-city.json"


def load_ramps(pal_path: Path = PAL_PATH) -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(pal_path.read_text(encoding="utf-8"))["ramps"]
    out: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        out[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return out


def hhash(x: int, y: int, seed: int = 17) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return (n ^ (n >> 16)) & 0xFFFFFFFF


class PartCanvas:
    def __init__(self, tw: int, th: int, ramps: dict[str, list[tuple[int, int, int, int]]]):
        self.tw = tw
        self.th = th
        self.w = tw * 16
        self.h = th * 16
        self.ramps = ramps
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r = self.ramps[ramp]
        return r[max(0, min(len(r) - 1, idx))]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0) if col is None else col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.set(x, y, col)

    def save(self, parts_dir: Path, pid: str) -> None:
        self.img.save(parts_dir / f"{pid}.png", format="PNG")


# ------------------------------------------------------------------------------
# Shared Material Sculpting Helpers
# ------------------------------------------------------------------------------

def east_shaded_slate_px(cv: PartCanvas, x: int, y: int, x_outer: int = 15) -> tuple[int, int, int, int]:
    """Receding shaded East mansard slate scales (4px vertical period -> seamless across 16px tiles)."""
    if x >= x_outer:
        return cv.c("tile", 0)  # #1e2440 slate sel-out
    ym = y % 16
    course = ym // 4
    ry = ym % 4
    sx = (x + (course % 2) * 2) % 4
    if x == 9:
        # 1px soft cast shadow right next to the East cream parapet coping
        return cv.c("kawara", 1)
    if ry == 0:
        return cv.c("kawara", 1 if sx in (0, 3) else 2)
    if ry == 1:
        return cv.c("kawara", 1) if sx == 0 else cv.c("tile", 2 if (course + x) % 5 == 0 else 1)
    if ry == 2:
        return cv.c("kawara", 2 if sx == 0 else (3 if sx in (1, 2) else 2))
    # ry == 3: rounded scallop lip
    return cv.c("kawara", 2 if sx in (1, 2) else 1)


def south_scallop_slate_px(
    cv: PartCanvas,
    x: int,
    y: int,
    seed: int = 19,
    moss_tuft: tuple[int, int] | None = None,
) -> tuple[int, int, int, int]:
    """Front-facing overlapping rounded fish-scale slates (4px course height, staggered by 2px, zero dazzle)."""
    if y == 0:
        # Soft cast shadow directly beneath the South limestone parapet coping
        return cv.c("kawara", 1 if x % 4 == 0 else 2)
    if y == 1:
        return cv.c("kawara", 2 if x % 2 == 0 else 3)

    course = y // 4
    ry = y % 4
    shingle_idx = (x + (course % 2) * 2) // 4
    sx = (x + (course % 2) * 2) % 4
    hh = hhash(shingle_idx, course, seed)

    if moss_tuft is not None:
        mx, my = moss_tuft
        if abs(x - mx) <= 1 and abs(y - my) <= 1 and (x - mx, y - my) not in ((1, -1), (-1, 1)):
            return cv.c("moss", 3 if (x == mx and y == my) else 2)

    if y == 20:
        # Scalloped bottom eave drip resting on the sunlit limestone cornice
        return cv.c("kawara", 3 if sx in (1, 2) else 1)

    if ry == 0:
        # Tucked shadow cusp beneath the rounded scale row above
        return cv.c("kawara", 2 if sx in (1, 2) else 1)
    if ry == 1:
        if sx == 0:
            return cv.c("kawara", 2)
        if hh % 7 == 0:
            return cv.c("tile", 3)
        return cv.c("kawara", 3)
    if ry == 2:
        if sx == 0:
            return cv.c("kawara", 2)
        if sx == 3:
            return cv.c("kawara", 3)
        if hh % 11 == 0 and sx == 1:
            return cv.c("coolwhite", 2)  # weathered pale slate sheen
        if hh % 5 == 0:
            return cv.c("tile", 4)
        return cv.c("kawara", 4)
    # ry == 3: rounded lower scale belly
    if sx in (1, 2):
        if hh % 8 == 0 and sx == 1:
            return cv.c("kawara", 5)
        return cv.c("kawara", 4 if hh % 3 != 0 else 3)
    return cv.c("kawara", 2)


# Irregular Flemish-bond course definitions summing to 16px per tile so bays tile with 0 sliced bricks!
_FLEMISH_COURSES: tuple[tuple[tuple[int, int, str], ...], ...] = (
    # (start_x, width, kind: 'S'=stretcher, 'H'=header)
    ((0, 6, "S"), (6, 3, "H"), (9, 7, "S")),
    ((0, 3, "H"), (3, 6, "S"), (9, 4, "H"), (13, 3, "H")),
    ((0, 7, "S"), (7, 3, "H"), (10, 6, "S")),
    ((0, 4, "H"), (4, 6, "S"), (10, 3, "H"), (13, 3, "S")),
)


def flemish_brick_px(cv: PartCanvas, x: int, y: int, seed: int = 41) -> tuple[int, int, int, int]:
    """Warm, calm irregular Flemish-bond cocoa-terracotta brickwork (cohesive like Reference 2, zero camo!)."""
    course = y // 4
    ry = y % 4
    layout = _FLEMISH_COURSES[(course + seed) % len(_FLEMISH_COURSES)]
    xm = x % 16
    tile_x = x // 16

    bx0, bw, kind = 0, 6, "S"
    b_idx = 0
    for idx, (sx, sw, k) in enumerate(layout):
        if sx <= xm < sx + sw:
            bx0, bw, kind = sx, sw, k
            b_idx = idx
            break
    local_x = xm - bx0
    bh = hhash(tile_x * 8 + b_idx, course, seed)

    # Subtle broken warm mortar (1-step down in `cha[2]`, never harsh grey/black stripes!)
    if local_x == 0 and (bh % 3 == 0):
        return cv.c("cha", 2)
    if ry == 3 and local_x > 0 and (bh % 4 == 0):
        return cv.c("cha", 2)

    # Cohesive warm cocoa-terracotta brick field (75%+ `cha[3]`, gentle `brick[2]`/`cha[2]`/`cha[4]` accents)
    if kind == "H":
        if bh % 5 == 0:
            base = cv.c("cha", 2)
        elif bh % 4 == 0:
            base = cv.c("brick", 2)
        else:
            base = cv.c("cha", 3)
    else:
        if bh % 7 == 0:
            base = cv.c("brick", 2)
        elif bh % 9 == 0:
            base = cv.c("brick", 3)
        else:
            base = cv.c("cha", 3)

    # Subtle warm top-edge catchlight on ~12% of stretchers
    if ry == 0 and 1 <= local_x <= min(3, bw - 2) and bh % 8 == 0:
        return cv.c("cha", 4)
    return base


def paint_stringcourse(cv: PartCanvas, x0: int, x1: int, y_top: int = 29, right_shaded: bool = False) -> None:
    """Continuous 3px dressed cream-limestone stringcourse at y=29..31 across all manor wall bays."""
    for x in range(x0, x1 + 1):
        joint = (x % 8 == 4)
        if right_shaded and x >= x1 - 3:
            cv.set(x, y_top, cv.c("cream", 4))
            cv.set(x, y_top + 1, cv.c("stone", 3) if joint else cv.c("cream", 3))
            cv.set(x, y_top + 2, cv.c("stone", 1))
        else:
            cv.set(x, y_top, cv.c("cream", 4) if joint else cv.c("cream", 5))
            cv.set(x, y_top + 1, cv.c("stone", 4) if joint else cv.c("cream", 4))
            cv.set(x, y_top + 2, cv.c("stone", 2))


def paint_quoin_col(cv: PartCanvas, y: int, side: str) -> None:
    """Alternating long (6px) / short (4px) dressed cream-limestone corner quoins with soft shadow onto brick."""
    if y >= 29:
        if side == "left":
            cv.set(0, y, cv.c("pavement", 1))
        else:
            cv.set(cv.w - 1, y, cv.c("pavement", 1))
        return

    block_idx = y // 5
    ry = y % 5
    is_long = (block_idx % 2 == 0)
    qw = 6 if is_long else 4

    if side == "left":
        cv.set(0, y, cv.c("pavement", 1) if ry < 4 else cv.c("stone", 0))
        for x in range(1, qw):
            if ry == 0:
                col = cv.c("cream", 6 if x <= 2 else 5)
            elif ry == 4:
                col = cv.c("stone", 2)
            elif x == 1:
                col = cv.c("cream", 5)
            elif x == qw - 1:
                col = cv.c("cream", 3)
            else:
                col = cv.c("cream", 4)
            cv.set(x, y, col)
        # 1px soft cast shadow onto adjacent brickwork (NO black line!)
        cv.set(qw, y, cv.c("cha", 1) if ry > 0 else cv.c("brick", 1))
    else:
        rx0 = cv.w - qw
        cv.set(cv.w - 1, y, cv.c("stone", 0) if ry == 4 else cv.c("pavement", 1))
        for x in range(rx0, cv.w - 1):
            if ry == 0:
                col = cv.c("cream", 4)
            elif ry == 4:
                col = cv.c("stone", 1)
            elif x == rx0:
                col = cv.c("cream", 4)
            else:
                col = cv.c("cream", 3 if x < cv.w - 2 else 2)
            cv.set(x, y, col)
        # Subtle step-transition shadow on brick to the left of right quoin
        cv.set(rx0 - 1, y, cv.c("cha", 2) if ry < 4 else cv.c("cha", 1))


def paint_arched_window(cv: PartCanvas, ox: int = 0, flowerbox: bool = False) -> None:
    """
    Reference-2 style segmental arched cream-stone window with raised central keystone,
    razor-sharp 1px cream muntin cross, dark reveal, diagonal sky-blue reflection,
    and projecting stone sill (or lush wooden flowerbox on `_b`).
    """
    # 1. Segmental arched stone hood (x=ox+1..ox+13, y=3..6) + raised central keystone (x=ox+6..ox+8, y=2..6)
    for x in range(ox + 2, ox + 13):
        dx = abs(x - (ox + 7))
        y_top = 3 if dx <= 3 else 4
        for y in range(y_top, 7):
            if y == y_top:
                col = cv.c("cream", 5 if x <= ox + 8 else 4)
            elif dx == 3 and y == 4:
                col = cv.c("stone", 3)  # radial voussoir joint hint
            else:
                col = cv.c("cream", 4 if x <= ox + 7 else 3)
            cv.set(x, y, col)

    # Hood ear projections at x=ox+1 and x=ox+13 (y=5..6) + 1px under-ear shadow
    cv.set(ox + 1, 5, cv.c("cream", 5)); cv.set(ox + 1, 6, cv.c("stone", 2)); cv.set(ox + 1, 7, cv.c("cha", 1))
    cv.set(ox + 13, 5, cv.c("cream", 3)); cv.set(ox + 13, 6, cv.c("stone", 1)); cv.set(ox + 13, 7, cv.c("cha", 1))

    # Central raised keystone (x=ox+6..ox+8, y=2..6)
    cv.hline(ox + 6, ox + 8, 2, cv.c("cream", 6))
    for y in range(3, 6):
        cv.set(ox + 6, y, cv.c("cream", 5))
        cv.set(ox + 7, y, cv.c("cream", 5 if y == 3 else 4))
        cv.set(ox + 8, y, cv.c("cream", 3))
    cv.hline(ox + 6, ox + 8, 6, cv.c("stone", 3))

    # 2. Carved limestone jambs (x=ox+2..ox+3 left, x=ox+11..ox+12 right, y=7..22) + 1px cast shadow at ox+13
    for y in range(7, 23):
        ashlar_j = (y in (11, 17))
        cv.set(ox + 2, y, cv.c("stone", 4) if ashlar_j else cv.c("cream", 5))
        cv.set(ox + 3, y, cv.c("stone", 3) if ashlar_j else cv.c("cream", 3))
        cv.set(ox + 11, y, cv.c("stone", 2))
        cv.set(ox + 12, y, cv.c("stone", 3) if ashlar_j else cv.c("cream", 3))
        cv.set(ox + 13, y, cv.c("cha", 1))  # soft cast shadow onto Flemish brick

    # 3. Glazed aperture (x=ox+4..ox+10, y=6..22 -> 7px wide so x=ox+7 is a crisp 1px muntin!)
    for y in range(6, 23):
        for x in range(ox + 4, ox + 11):
            lx = x - (ox + 4)  # 0..6 (muntin at lx == 3)
            # Curved segmental arch top corners
            if y == 6 and lx in (0, 6):
                cv.set(x, y, cv.c("stone", 2))
                continue
            if y == 6 and lx in (1, 5):
                cv.set(x, y, cv.c("glass", 0))
                continue
            # 1px cream muntin cross (lx == 3 vertical, y == 13 horizontal transom)
            if lx == 3:
                cv.set(x, y, cv.c("stone", 3) if y == 6 else cv.c("cream", 4 if y < 18 else 3))
                continue
            if y == 13:
                cv.set(x, y, cv.c("cream", 4 if lx < 3 else 3))
                continue
            # Deep top/left recessed reveal shadow
            if y == 7 or (lx in (0, 4) and y == 8):
                cv.set(x, y, cv.c("glass", 0))
                continue
            # Diagonal sky-blue glass reflection
            diag = lx + (y - 7)
            if diag in (3, 4):
                col = cv.c("glass", 5 if (lx == 1 and y == 9) else 4)
            elif diag in (5, 9, 10):
                col = cv.c("glass", 3)
            elif y >= 19:
                col = cv.c("glass", 2 if lx in (1, 2, 5) else 1)
            else:
                col = cv.c("glass", 2 if lx < 3 else 1)
            cv.set(x, y, col)

    # 4. Projecting stone sill + corbels (or flowerbox on `_b`)
    if not flowerbox:
        cv.hline(ox + 1, ox + 13, 23, cv.c("cream", 6))
        cv.set(ox + 13, 23, cv.c("cream", 4))
        cv.hline(ox + 1, ox + 13, 24, cv.c("cream", 3))
        cv.set(ox + 13, 24, cv.c("stone", 2))
        # Soft cast shadow + two small stone sill corbels
        cv.hline(ox + 2, ox + 14, 25, cv.c("cha", 1))
        cv.set(ox + 3, 25, cv.c("cream", 3)); cv.set(ox + 11, 25, cv.c("stone", 3))
        cv.set(ox + 3, 26, cv.c("cha", 1)); cv.set(ox + 4, 26, cv.c("cha", 1))
        cv.set(ox + 11, 26, cv.c("cha", 1)); cv.set(ox + 12, 26, cv.c("cha", 1))
    else:
        # Lush pixel-art foliage + blossoms spilling from a cedar planter box on the stone sill!
        leaf_map = [
            (ox + 3, 21, ("foliage", 3)), (ox + 4, 20, ("foliage", 5)), (ox + 5, 21, ("red", 4)),
            (ox + 6, 20, ("foliage", 4)), (ox + 7, 21, ("foliage", 5)), (ox + 8, 20, ("yellow", 4)),
            (ox + 9, 21, ("foliage", 4)), (ox + 10, 20, ("pink", 4)), (ox + 11, 21, ("foliage", 2)),
        ]
        for lx, ly, (rmp, ridx) in leaf_map:
            cv.set(lx, ly, cv.c(rmp, ridx))
        for x in range(ox + 2, ox + 13):
            if x in (ox + 4, ox + 9):
                cv.set(x, 22, cv.c("red", 3 if x == ox + 4 else 4))
            else:
                cv.set(x, 22, cv.c("foliage", 4 if x < ox + 8 else 2))
        # Carved cedar flowerbox (y=23..24) + stone sill support (y=25) + cast shadow (y=26)
        for x in range(ox + 2, ox + 13):
            cv.set(x, 23, cv.c("cedar", 5 if x < ox + 9 else 3))
            cv.set(x, 24, cv.c("wood", 3 if x % 3 != 0 else 2))
        cv.hline(ox + 1, ox + 13, 25, cv.c("cream", 4))
        cv.set(ox + 13, 25, cv.c("stone", 2))
        cv.hline(ox + 2, ox + 14, 26, cv.c("cha", 1))


# ------------------------------------------------------------------------------
# Main Generator Entry Point
# ------------------------------------------------------------------------------

def generate_mansard_parts(parts_dir: Path) -> list[dict[str, Any]]:
    parts_dir = Path(parts_dir)
    parts_dir.mkdir(parents=True, exist_ok=True)
    R = load_ramps()
    defs: list[dict[str, Any]] = []

    def reg(pid: str, role: str, tw: int, th: int, **extra: Any) -> PartCanvas:
        defs.append({"id": pid, "file": f"{pid}.png", "role": role, "w": tw, "h": th, **extra})
        return PartCanvas(tw, th, R)

    # ==========================================================================
    # 1. CALM PAINTERLY FLAT ROOF DECK (`1x1t` = 16x16px, 11 parts)
    # ==========================================================================
    def fill_calm_slab(
        cv: PartCanvas,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        *,
        shadow_n: bool = False,
        shadow_w: bool = False,
        variant: str = "a",
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dn = (y - y0) if shadow_n else 99
                dw = (x - x0) if shadow_w else 99
                d_min = min(dn, dw)
                # 4px soft parapet cast shadow gradient along North & West
                if d_min == 0:
                    col = cv.c("steel", 2)
                elif d_min == 1:
                    col = cv.c("coolwhite", 0)
                elif d_min == 2:
                    col = cv.c("steel", 3)
                elif d_min == 3:
                    col = cv.c("coolwhite", 1)
                else:
                    # 80%+ uniform calm zinc-concrete slab (`coolwhite[1]`) + faint hairline cross-tick at x=10, y=10
                    on_v_seam = (x == 10 and (y in (0, 5, 9, 10, 11, 15)))
                    on_h_seam = (y == 10 and (x in (0, 5, 9, 10, 11, 15)))
                    if x == 11 and y == 11:
                        col = cv.c("coolwhite", 2)  # 1px crisp corner glint
                    elif on_v_seam or on_h_seam:
                        col = cv.c("steel", 3)
                    else:
                        col = cv.c("coolwhite", 1)
                cv.set(x, y, col)

        if variant == "b":
            # Subtle 3px organic rainwater/moss patina cluster tucked near expansion seam
            mx, my = min(x1 - 1, max(x0 + 1, 9)), min(y1 - 1, max(y0 + 1, 9))
            cv.set(mx, my, cv.c("moss", 2))
            cv.set(mx - 1, my, cv.c("moss", 3))
            cv.set(mx, my - 1, cv.c("flagstone", 3))

    def paint_north_coping(cv: PartCanvas, x0: int, x1: int, joint_offset: int = 0) -> None:
        for x in range(x0, x1 + 1):
            j = ((x + joint_offset) % 8 == 5)
            cv.set(x, 0, cv.c("stone", 0) if j else cv.c("pavement", 1))
            cv.set(x, 1, cv.c("cream", 4) if j else (cv.c("cream", 6) if (x + joint_offset) % 8 == 6 else cv.c("cream", 5)))
            cv.set(x, 2, cv.c("stone", 3) if j else cv.c("cream", 3))
            cv.set(x, 3, cv.c("stone", 2))

    def paint_west_coping(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 5)
            cv.set(0, y, cv.c("stone", 0) if j else cv.c("pavement", 1))
            cv.set(1, y, cv.c("cream", 4) if j else cv.c("cream", 5))
            cv.set(2, y, cv.c("stone", 3) if j else cv.c("cream", 3))
            cv.set(3, y, cv.c("stone", 2))

    def paint_south_coping(cv: PartCanvas, x0: int, x1: int) -> None:
        for x in range(x0, x1 + 1):
            j = (x % 8 == 3)
            cv.set(x, 12, cv.c("steel", 3))  # subtle 1px inner foot contact
            cv.set(x, 13, cv.c("cream", 4) if j else cv.c("cream", 5))
            cv.set(x, 14, cv.c("stone", 3) if j else cv.c("cream", 3))
            cv.set(x, 15, cv.c("stone", 1))  # warm dark stone under-lip (NOT black!)

    def paint_east_coping(cv: PartCanvas, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            j = (y % 8 == 4)
            cv.set(6, y, cv.c("stone", 2))  # inner shaded west face of East parapet
            cv.set(7, y, cv.c("cream", 4) if j else cv.c("cream", 5))
            cv.set(8, y, cv.c("stone", 3) if j else cv.c("cream", 3))

    # 1. m_deck_nw
    cv = reg("m_deck_nw", "deck_corner", 1, 1)
    fill_calm_slab(cv, 4, 4, 15, 15, shadow_n=True, shadow_w=True)
    paint_north_coping(cv, 0, 15)
    paint_west_coping(cv, 0, 15)
    # Mitre NW coping corner cleanly
    cv.set(0, 0, cv.c("pavement", 1))
    cv.hline(1, 3, 1, cv.c("cream", 6)); cv.vline(1, 1, 3, cv.c("cream", 6))
    cv.set(2, 2, cv.c("cream", 5))
    cv.set(3, 3, cv.c("stone", 2))
    cv.save(parts_dir, "m_deck_nw")

    # 2..3. m_deck_n_a, m_deck_n_b
    for suf, j_off in [("a", 0), ("b", 4)]:
        pid = f"m_deck_n_{suf}"
        cv = reg(pid, "deck_edge", 1, 1)
        fill_calm_slab(cv, 0, 4, 15, 15, shadow_n=True, variant=suf)
        paint_north_coping(cv, 0, 15, joint_offset=j_off)
        cv.save(parts_dir, pid)

    # 4. m_deck_ne (North coping x=0..8 + East coping x=6..8 + receding shaded East slate skirt x=9..15)
    cv = reg("m_deck_ne", "deck_corner", 1, 1)
    fill_calm_slab(cv, 0, 4, 5, 15, shadow_n=True)
    paint_north_coping(cv, 0, 8)
    paint_east_coping(cv, 3, 15)
    cv.set(8, 0, cv.c("pavement", 1))
    cv.set(7, 1, cv.c("cream", 5)); cv.set(8, 1, cv.c("cream", 3))
    cv.set(6, 2, cv.c("cream", 3)); cv.set(7, 2, cv.c("cream", 5)); cv.set(8, 2, cv.c("stone", 2))
    # Receding NE mansard hip flaring from x=9 at y=1 out to x=15 by y=13..15 (seamless into m_deck_e!)
    for y in range(1, 16):
        rx_end = min(15, 9 + (y - 1) // 2)
        for x in range(9, rx_end + 1):
            cv.set(x, y, east_shaded_slate_px(cv, x, y, x_outer=rx_end))
    cv.save(parts_dir, "m_deck_ne")

    # 5. m_deck_w
    cv = reg("m_deck_w", "deck_edge", 1, 1)
    fill_calm_slab(cv, 4, 0, 15, 15, shadow_w=True)
    paint_west_coping(cv, 0, 15)
    cv.save(parts_dir, "m_deck_w")

    # 6..7. m_deck_c_a, m_deck_c_b (P3 seamless!)
    for suf in ("a", "b"):
        pid = f"m_deck_c_{suf}"
        cv = reg(pid, "deck_fill", 1, 1)
        fill_calm_slab(cv, 0, 0, 15, 15, variant=suf)
        cv.save(parts_dir, pid)

    # 8. m_deck_e (slab x=0..5 + East curb x=6..8 + shaded East slate skirt x=9..15)
    cv = reg("m_deck_e", "deck_edge", 1, 1)
    fill_calm_slab(cv, 0, 0, 5, 15)
    cv.vline(5, 0, 15, cv.c("steel", 3))
    paint_east_coping(cv, 0, 15)
    for y in range(16):
        for x in range(9, 16):
            cv.set(x, y, east_shaded_slate_px(cv, x, y, x_outer=15))
    cv.save(parts_dir, "m_deck_e")

    # 9. m_deck_sw
    cv = reg("m_deck_sw", "deck_corner", 1, 1)
    fill_calm_slab(cv, 4, 0, 15, 11, shadow_w=True)
    paint_west_coping(cv, 0, 15)
    paint_south_coping(cv, 3, 15)
    cv.set(0, 15, cv.c("pavement", 1))
    cv.set(1, 13, cv.c("cream", 5)); cv.set(2, 13, cv.c("cream", 5))
    cv.set(1, 14, cv.c("cream", 4)); cv.set(2, 14, cv.c("cream", 3))
    cv.set(1, 15, cv.c("stone", 1)); cv.set(2, 15, cv.c("stone", 1))
    cv.save(parts_dir, "m_deck_sw")

    # 10. m_deck_s
    cv = reg("m_deck_s", "deck_edge", 1, 1)
    fill_calm_slab(cv, 0, 0, 15, 11)
    paint_south_coping(cv, 0, 15)
    cv.save(parts_dir, "m_deck_s")

    # 11. m_deck_se (mitred SE parapet corner x=6..8, y=13..15 + continuous East slate skirt x=9..15)
    cv = reg("m_deck_se", "deck_corner", 1, 1)
    fill_calm_slab(cv, 0, 0, 5, 11)
    cv.vline(5, 0, 11, cv.c("steel", 3))
    paint_east_coping(cv, 0, 13)
    paint_south_coping(cv, 0, 8)
    cv.set(7, 13, cv.c("cream", 5)); cv.set(8, 13, cv.c("cream", 3))
    cv.set(8, 14, cv.c("stone", 2))
    for y in range(16):
        for x in range(9, 16):
            cv.set(x, y, east_shaded_slate_px(cv, x, y, x_outer=15))
    cv.save(parts_dir, "m_deck_se")

    # ==========================================================================
    # 2. SCALLOPED SLATE MANSARD SKIRTS (`1x2t` = 16x32px, 4 parts)
    # ==========================================================================
    def build_mansard_skirt(cv: PartCanvas, mode: str, seed: int = 19, moss_tuft: tuple[int, int] | None = None) -> None:
        # y=0..20: overlapping rounded fish-scale slates
        for y in range(21):
            hip_x = 8 + int(round(y * 7.0 / 20.0))  # 8 at y=0 -> 15 at y=20 (exact SE corner miter!)
            for x in range(16):
                if mode == "left" and x == 0:
                    cv.set(x, y, cv.c("kawara", 1))
                elif mode == "left" and x == 1:
                    cv.set(x, y, cv.c("kawara", 4 if y % 4 != 0 else 3))
                elif mode == "right" and x >= hip_x:
                    if x == 15:
                        cv.set(x, y, cv.c("tile", 0))
                    elif x == hip_x:
                        # Bevelled slate/lead SE hip roll
                        cv.set(x, y, cv.c("kawara", 4 if y % 4 != 0 else 3))
                    elif x == hip_x + 1:
                        cv.set(x, y, cv.c("kawara", 1))
                    else:
                        cv.set(x, y, east_shaded_slate_px(cv, x, y, x_outer=15))
                else:
                    cv.set(x, y, south_scallop_slate_px(cv, x, y, seed=seed, moss_tuft=moss_tuft))

        # y=21..24: richly moulded cream-limestone entablature cornice with dentils
        for x in range(16):
            if mode == "left" and x == 0:
                for y in range(21, 25):
                    cv.set(x, y, cv.c("pavement", 1))
                continue
            if mode == "right" and x == 15:
                for y in range(21, 25):
                    cv.set(x, y, cv.c("pavement", 1))
                continue
            dentil = (x % 4 in (1, 2))
            right_shade = (mode == "right" and x >= 12)
            cv.set(x, 21, cv.c("cream", 4 if right_shade else (6 if x % 8 == 2 else 5)))
            cv.set(x, 22, cv.c("cream", 3 if right_shade else 4))
            cv.set(x, 23, cv.c("cream", 3 if right_shade else 4) if dentil else cv.c("stone", 2))
            cv.set(x, 24, cv.c("stone", 2 if right_shade else 3))

        # y=25..31: 3px deep cornice cast shadow (y=25..27) onto Flemish-bond brick frieze + right pilaster cap
        for y in range(25, 32):
            for x in range(16):
                if mode == "left" and x == 0:
                    cv.set(x, y, cv.c("brick", 0))
                    continue
                if mode == "right" and x >= 10:
                    # Dressed stone corner pilaster/quoin cap matching m_wall_quoin_r (x=10..15)
                    if x == 15:
                        cv.set(x, y, cv.c("pavement", 1))
                    elif y == 25:
                        cv.set(x, y, cv.c("stone", 1))
                    elif y == 26:
                        cv.set(x, y, cv.c("stone", 2))
                    elif y == 29:
                        cv.set(x, y, cv.c("stone", 2))
                    else:
                        cv.set(x, y, cv.c("cream", 4 if x == 10 else 3))
                    continue

                if y == 25:
                    cv.set(x, y, cv.c("cha", 1))
                elif y == 26:
                    cv.set(x, y, cv.c("brick", 1) if (x + seed) % 4 != 0 else cv.c("cha", 1))
                elif y == 27:
                    cv.set(x, y, cv.c("cha", 2))
                else:
                    cv.set(x, y, flemish_brick_px(cv, x, y, seed=seed))
            if mode == "right":
                cv.set(9, y, cv.c("cha", 1 if y <= 27 else 2))

    cv = reg("m_skirt_l", "mansard_left", 1, 2)
    build_mansard_skirt(cv, "left", seed=13)
    cv.save(parts_dir, "m_skirt_l")

    cv = reg("m_skirt_m_a", "mansard_mid", 1, 2)
    build_mansard_skirt(cv, "mid", seed=23)
    cv.save(parts_dir, "m_skirt_m_a")

    cv = reg("m_skirt_m_b", "mansard_mid", 1, 2)
    build_mansard_skirt(cv, "mid", seed=37, moss_tuft=(6, 17))
    cv.save(parts_dir, "m_skirt_m_b")

    cv = reg("m_skirt_r", "mansard_right", 1, 2)
    build_mansard_skirt(cv, "right", seed=53)
    cv.save(parts_dir, "m_skirt_r")

    # ==========================================================================
    # 3. SQUARE 3/4 PAVILION TURRET TOP (`m_turret_top`, 3x3t = 48x48px)
    # ==========================================================================
    cv = reg("m_turret_top", "tower_top", 3, 3, projection="pavilion_34", minSideEavePx=12)
    # Square limestone top well □ (x=13..34, y=2..11) with recessed shadowed lead deck
    cv.rect(13, 2, 34, 11, cv.c("cream", 4))
    cv.hline(13, 34, 2, cv.c("pavement", 1))
    cv.hline(13, 34, 11, cv.c("stone", 1))
    cv.vline(13, 2, 11, cv.c("pavement", 1))
    cv.vline(34, 2, 11, cv.c("pavement", 1))
    cv.hline(14, 33, 3, cv.c("cream", 6))
    cv.vline(14, 3, 10, cv.c("cream", 5))
    cv.hline(14, 33, 10, cv.c("cream", 5))
    cv.vline(33, 3, 10, cv.c("cream", 3))
    cv.hline(15, 32, 4, cv.c("stone", 2))
    cv.vline(15, 4, 9, cv.c("stone", 2))
    # Recessed lead well interior (x=16..31, y=5..9)
    for y in range(5, 10):
        for x in range(16, 32):
            if y == 5 or x == 16:
                cv.set(x, y, cv.c("steel", 2))
            elif y == 6 or x == 17:
                cv.set(x, y, cv.c("coolwhite", 0))
            else:
                cv.set(x, y, cv.c("coolwhite", 1) if (x + y) % 5 != 0 else cv.c("steel", 4))

    # 4-slope scalloped slate mansard skirt:
    # Flares x=13..34 at y=12 -> x=1..46 by y=17, then 17px vertical side eaves y=17..33
    # (14px inside y=0..30 -> passes pavilion_34 minSideEavePx=12!)
    for y in range(12, 34):
        u = min(1.0, (y - 12) / 5.0)
        xl = int(round(13 - u * 12))  # 13 -> 1
        xr = int(round(34 + u * 12))  # 34 -> 46
        v = (y - 12) / 21.0
        hlx = int(round(13 - v * 9))  # 13 -> 4 (West sunlit hip roll)
        hrx = int(round(34 + v * 9))  # 34 -> 43 (East shaded hip roll)
        course = (y - 12) // 4
        ry = (y - 12) % 4
        for x in range(xl, xr + 1):
            sx = (x + (course % 2) * 2) % 4
            if x == xl:
                cv.set(x, y, cv.c("kawara", 1))
            elif x == xr:
                cv.set(x, y, cv.c("tile", 0))
            elif y == 33:
                cv.set(x, y, cv.c("kawara", 2 if sx in (1, 2) else 1))
            elif x == hlx:
                cv.set(x, y, cv.c("coolwhite", 3) if ry in (1, 2) else cv.c("kawara", 5))
            elif x == hrx:
                cv.set(x, y, cv.c("kawara", 3 if ry in (1, 2) else 2))
            elif x == hrx + 1:
                cv.set(x, y, cv.c("kawara", 1))
            elif x < hlx:
                # Sunlit West facet (`kawara[4..6]`, `tile[4..5]`)
                if ry == 0:
                    cv.set(x, y, cv.c("kawara", 4 if sx in (1, 2) else 3))
                elif ry == 2 and sx in (1, 2):
                    cv.set(x, y, cv.c("kawara", 6 if (course + x) % 3 == 0 else 5))
                else:
                    cv.set(x, y, cv.c("tile", 4) if (course + x) % 4 == 0 else cv.c("kawara", 5))
            elif x > hrx + 1:
                # Shaded East facet (`kawara[1..3]`)
                if ry == 0:
                    cv.set(x, y, cv.c("kawara", 1))
                elif ry == 2 and sx in (1, 2):
                    cv.set(x, y, cv.c("kawara", 3))
                else:
                    cv.set(x, y, cv.c("kawara", 2 if sx != 0 else 1))
            else:
                # Front facet matching m_skirt_*
                cv.set(x, y, south_scallop_slate_px(cv, x, y - 11, seed=61))

    # Moulded cream-limestone turret cornice (y=34..36)
    for x in range(2, 46):
        if x in (2, 45):
            cv.set(x, 34, cv.c("pavement", 1))
        else:
            cv.set(x, 34, cv.c("cream", 5 if x < 36 else 4))
    for x in range(3, 45):
        dentil = (x % 4 in (1, 2))
        cv.set(x, 35, cv.c("pavement", 1) if x in (3, 44) else (cv.c("cream", 4 if x < 36 else 3) if dentil else cv.c("stone", 2)))
    for x in range(5, 43):
        cv.set(x, 36, cv.c("pavement", 1) if x in (5, 42) else cv.c("stone", 2))

    # Narrower Flemish-bond brick + stone-quoin neck (x=6..41, y=37..47 -> w_shaft=36 vs w_roof=46, overhang=10px!)
    for y in range(37, 48):
        for x in range(6, 42):
            if x in (6, 41):
                cv.set(x, y, cv.c("pavement", 1))
            elif y == 37:
                cv.set(x, y, cv.c("stone", 1) if (x <= 10 or x >= 37) else cv.c("cha", 1))
            elif y == 38:
                cv.set(x, y, cv.c("stone", 2) if (x <= 10 or x >= 37) else cv.c("brick", 1))
            elif x <= 10:
                cv.set(x, y, cv.c("stone", 2) if y % 4 == 3 else cv.c("cream", 5 if x <= 8 else 4))
            elif x >= 37:
                cv.set(x, y, cv.c("stone", 1) if y % 4 == 3 else cv.c("cream", 3 if x <= 39 else 2))
            elif x in (11, 36):
                cv.set(x, y, cv.c("cha", 1))
            elif 14 <= x <= 21 or 26 <= x <= 33:
                # Reference-2 recessed blind brick arch panels on turret neck
                if y == 40 and x in (14, 21, 26, 33):
                    cv.set(x, y, cv.c("cha", 3))
                elif y >= 40:
                    cv.set(x, y, cv.c("cha", 1) if (y == 40 or x in (14, 26)) else cv.c("brick", 1))
                else:
                    cv.set(x, y, flemish_brick_px(cv, x, y, seed=71))
            else:
                cv.set(x, y, flemish_brick_px(cv, x, y, seed=71))
    cv.save(parts_dir, "m_turret_top")

    # ==========================================================================
    # 4. 3-TILE `╱╲` SCALLOPED SLATE GABLE WING (`48px` wide, ZERO 16px SEAM!)
    # ==========================================================================
    def gable_slate_px(cv: PartCanvas, x: int, y: int) -> tuple[int, int, int, int]:
        """
        16px-periodic diagonal scalloped slate courses (`ym = y % 16`) so
        `m_gable_cap` -> `m_gable_slope` (0..N) -> `m_gable_front` has 0px seam!
        """
        ym = y % 16
        if x == 0:
            return cv.c("kawara", 1)  # West slate sel-out
        if x == 47:
            return cv.c("tile", 0)    # East slate sel-out
        if x == 1:
            return cv.c("kawara", 5 if ym % 4 != 0 else 4)  # sunlit West eave trim
        # Center 3px bevelled lead/stone ridge roll at x=22..24 + 1px East ridge shadow at x=25
        if x == 22:
            return cv.c("coolwhite", 4) if ym % 8 != 0 else cv.c("kawara", 4)
        if x == 23:
            return cv.c("kawara", 5) if ym % 8 != 0 else cv.c("kawara", 3)
        if x == 24:
            return cv.c("kawara", 2)
        if x == 25:
            return cv.c("kawara", 1)

        if x < 22:
            # Sunlit Left `╱` slope (`kawara[4..6]` / `tile[4..5]`)
            u = (ym + int(round((22 - x) * 0.75))) % 16
            course = u // 4
            ru = u % 4
            shingle = (x + (course % 2) * 2) // 4
            sx = (x + (course % 2) * 2) % 4
            hh = hhash(shingle, course, 83)
            if ru == 0:
                return cv.c("kawara", 4 if sx in (1, 2) else 3)
            if ru == 1:
                if sx == 0:
                    return cv.c("kawara", 4)
                return cv.c("tile", 4) if hh % 4 == 0 else cv.c("kawara", 5)
            if ru == 2:
                if sx == 0:
                    return cv.c("kawara", 4)
                if sx in (1, 2) and hh % 6 == 0:
                    return cv.c("kawara", 6)
                if sx == 1 and hh % 9 == 0:
                    return cv.c("coolwhite", 2)
                return cv.c("tile", 5) if hh % 7 == 0 else cv.c("kawara", 5)
            # ru == 3
            return cv.c("kawara", 5 if sx in (1, 2) else 4)
        else:
            # Shaded Right `╲` slope (`kawara[1..3]` / `tile[1..2]`)
            u = (ym + int(round((x - 24) * 0.75))) % 16
            course = u // 4
            ru = u % 4
            shingle = (x + (course % 2) * 2) // 4
            sx = (x + (course % 2) * 2) % 4
            hh = hhash(shingle, course, 97)
            if ru == 0:
                return cv.c("kawara", 1 if sx in (0, 3) else 2)
            if ru == 1:
                if sx == 0:
                    return cv.c("kawara", 1)
                return cv.c("tile", 2) if hh % 5 == 0 else cv.c("kawara", 2)
            if ru == 2:
                if sx in (1, 2):
                    return cv.c("kawara", 3) if hh % 3 != 0 else cv.c("tile", 2)
                return cv.c("kawara", 2)
            return cv.c("kawara", 2 if sx in (1, 2) else 1)

    # 16. m_gable_cap (`3x2t` = 48x32px, role: gable_valley — top corners 100% transparent above ^!)
    cv = reg("m_gable_cap", "gable_valley", 3, 2)
    for x in range(48):
        dx = abs(x - 23)
        yt = 2 + int(round(dx * 0.72))  # apex y=2, outer corners y=19 -> tl=1.00, tr=1.00 >= 0.65!
        for y in range(yt, 32):
            if y == yt:
                cv.set(x, y, cv.c("kawara", 1) if x <= 23 else cv.c("tile", 0))
            elif y == yt + 1 and 1 < x < 22:
                cv.set(x, y, cv.c("kawara", 5))  # crisp sunlit valley/hip trim
            else:
                cv.set(x, y, gable_slate_px(cv, x, y))
    cv.save(parts_dir, "m_gable_cap")

    # 17. m_gable_slope (`3x1t` = 48x16px, role: gable_slope — stackable 0..N with 0px seam!)
    cv = reg("m_gable_slope", "gable_slope", 3, 1)
    for y in range(16):
        for x in range(48):
            cv.set(x, y, gable_slate_px(cv, x, y))
    cv.save(parts_dir, "m_gable_slope")

    # 18. m_gable_front (`3x2t` = 48x32px, role: gable_front — cream raking cornice + 3px shadow + bullseye oculus + quoins!)
    cv = reg("m_gable_front", "gable_front", 3, 2)
    for x in range(48):
        dx = abs(x - 23)
        yb = 5 + int(round(dx * 0.75))  # pediment apex y=5, eaves y=22..23
        for y in range(32):
            if y < yb:
                cv.set(x, y, gable_slate_px(cv, x, y))
            elif y == yb:
                cv.set(x, y, cv.c("kawara", 1) if x <= 23 else cv.c("tile", 0))
            elif y == yb + 1:
                cv.set(x, y, cv.c("pavement", 1) if x in (0, 47) else cv.c("cream", 6 if x < 23 else (5 if x == 23 else 4)))
            elif y == yb + 2:
                cv.set(x, y, cv.c("pavement", 1) if x in (0, 47) else cv.c("cream", 4 if x <= 23 else 3))
            elif y == yb + 3:
                cv.set(x, y, cv.c("pavement", 1) if x in (0, 47) else cv.c("stone", 2))
            else:
                # Flemish-bond brick pediment with 3px soft under-rake cast shadow
                d_sh = y - (yb + 3)
                if d_sh == 1:
                    cv.set(x, y, cv.c("cha", 1))
                elif d_sh == 2:
                    cv.set(x, y, cv.c("brick", 1))
                elif d_sh == 3:
                    cv.set(x, y, cv.c("cha", 2))
                else:
                    cv.set(x, y, flemish_brick_px(cv, x, y, seed=101))

    # Classical horizontal eave cornice returns + alternating corner quoins on x=0..5 and x=42..47
    for y in range(25, 32):
        paint_quoin_col(cv, y, "left")
        paint_quoin_col(cv, y, "right")
    paint_stringcourse(cv, 1, 46, y_top=29, right_shaded=True)
    cv.vline(0, 29, 31, cv.c("pavement", 1))
    cv.vline(47, 29, 31, cv.c("pavement", 1))

    # Carved circular stone bullseye oculus (centered at cx=23, cy=18 -> crisp 1px muntins & generous brick margin!)
    ocx, ocy = 23, 18
    for y in range(12, 25):
        for x in range(17, 30):
            dx_o, dy_o = x - ocx, y - ocy
            r = math.hypot(dx_o, dy_o)
            if 3.3 <= r <= 4.8:
                is_key = (abs(dx_o) <= 1 and abs(dy_o) >= 3) or (abs(dy_o) <= 1 and abs(dx_o) >= 3)
                if is_key:
                    cv.set(x, y, cv.c("cream", 6 if (dx_o + dy_o) <= 0 else 4))
                else:
                    cv.set(x, y, cv.c("cream", 5 if (dx_o + dy_o) < 0 else (3 if (dx_o + dy_o) <= 3 else 2)))
            elif 4.8 < r <= 5.6 and (dx_o >= 0 and dy_o >= 0):
                cv.set(x, y, cv.c("cha", 1))  # 1px bottom-right cast shadow onto brick
            elif r < 3.3:
                if dx_o == 0 or dy_o == 0:
                    cv.set(x, y, cv.c("cream", 4 if (dx_o + dy_o) <= 0 else 3))  # 1px cross muntin!
                elif dx_o < 0 and dy_o < 0:
                    cv.set(x, y, cv.c("glass", 4 if (dx_o == -1 and dy_o == -1) else 3))
                elif dx_o + dy_o in (-1, 0, 1):
                    cv.set(x, y, cv.c("glass", 5 if (dx_o == -1 and dy_o == 1) else 2))
                else:
                    cv.set(x, y, cv.c("glass", 0 if (dy_o == -2) else 1))
    cv.save(parts_dir, "m_gable_front")

    # ==========================================================================
    # 5. FLEMISH-BOND BRICK & ARCHED-KEYSTONE WINDOWS (`1x2t` = 16x32px, 6 parts)
    # ==========================================================================
    def build_wall_bay(cv: PartCanvas, mode: str, seed: int, feat: str = "") -> None:
        for y in range(29):
            for x in range(16):
                if y == 0:
                    cv.set(x, y, cv.c("cha", 1))  # 1px soft shadow beneath upper stringcourse
                else:
                    cv.set(x, y, flemish_brick_px(cv, x, y, seed=seed))

        if feat == "pilaster_b":
            # Subtle heritage wrought-iron S-anchor wall tie + recessed brick vertical strip on `_b`
            for y in range(5, 25):
                cv.set(7, y, cv.c("cha", 2))
                cv.set(8, y, cv.c("brick", 2 if y % 4 != 3 else 1))
            for dx, dy, cidx in [(0, -2, 4), (-1, -1, 3), (0, 0, 5), (1, 1, 3), (0, 2, 2)]:
                cv.set(8 + dx, 14 + dy, cv.c("steel", cidx))
                cv.set(9 + dx, 15 + dy, cv.c("cha", 1))
        elif feat == "win_a":
            paint_arched_window(cv, ox=0, flowerbox=False)
        elif feat == "win_b":
            paint_arched_window(cv, ox=0, flowerbox=True)

        paint_stringcourse(cv, 0, 15, y_top=29, right_shaded=(mode == "right"))
        if mode == "left":
            for y in range(32):
                paint_quoin_col(cv, y, "left")
        elif mode == "right":
            for y in range(32):
                paint_quoin_col(cv, y, "right")

    for pid, role, mode, sd, ft in [
        ("m_wall_quoin_l", "wall_left", "left", 11, ""),
        ("m_wall_brick_m_a", "wall_mid", "mid", 29, ""),
        ("m_wall_brick_m_b", "wall_mid", "mid", 47, "pilaster_b"),
        ("m_wall_win_m_a", "wall_mid", "mid", 67, "win_a"),
        ("m_wall_win_m_b", "wall_mid", "mid", 89, "win_b"),
        ("m_wall_quoin_r", "wall_right", "right", 107, ""),
    ]:
        cv = reg(pid, role, 1, 2)
        build_wall_bay(cv, mode, sd, ft)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 6. SEAMLESS `4w` COURTYARD PORTAL (`m_door_portal_4w`, 4x2t = 64x32px)
    # ==========================================================================
    cv = reg("m_door_portal_4w", "portal", 4, 2)
    for y in range(29):
        for x in range(64):
            cv.set(x, y, cv.c("cha", 1) if y == 0 else flemish_brick_px(cv, x, y, seed=59))
    paint_stringcourse(cv, 0, 63, y_top=29, right_shaded=False)
    # Matching arched-keystone windows at x=0..15 and x=48..63 (exact same y=3..25 height!)
    paint_arched_window(cv, ox=0, flowerbox=False)
    paint_arched_window(cv, ox=48, flowerbox=False)

    # Center 32px (`x=16..47`): 3/4 pitched slate entrance hood (like manor.png) + limestone pilasters + double walnut doors!
    # 3/4 Pitched Slate Entrance Hood (y=0..8, flaring x=19..44 -> x=15..48)
    for y in range(0, 8):
        xl = 19 - y // 2  # 19 -> 16
        xr = 44 + y // 2  # 44 -> 47
        ry = y % 4
        for x in range(xl, xr + 1):
            sx = (x + (y // 4) * 2) % 4
            if y == 0:
                cv.set(x, y, cv.c("cream", 4 if x < 38 else 3))  # lead wall flashing
            elif x == xl:
                cv.set(x, y, cv.c("kawara", 1))
            elif x == xr:
                cv.set(x, y, cv.c("tile", 0))
            elif x == xl + 1:
                cv.set(x, y, cv.c("kawara", 5))
            elif ry == 0:
                cv.set(x, y, cv.c("kawara", 2 if sx in (1, 2) else 1))
            elif ry == 2 and sx in (1, 2):
                cv.set(x, y, cv.c("kawara", 5 if x < 34 else 4))
            else:
                cv.set(x, y, cv.c("tile", 4 if x < 28 else 3) if (x + y) % 5 == 0 else cv.c("kawara", 4 if x < 36 else 3))
    # Moulded hood cornice (y=8..9, x=15..48) + 2px deep canopy shadow (y=10..11)
    cv.hline(15, 48, 8, cv.c("cream", 5)); cv.set(15, 8, cv.c("pavement", 1)); cv.set(48, 8, cv.c("pavement", 1))
    cv.hline(15, 48, 9, cv.c("cream", 3)); cv.set(15, 9, cv.c("pavement", 1)); cv.set(48, 9, cv.c("pavement", 1))
    cv.hline(16, 49, 10, cv.c("cha", 1))
    cv.hline(16, 48, 11, cv.c("brick", 1))

    # Classical 3D cylindrical limestone columns (`┬` flared capitals y=10..12, 4px round shaft y=13..26, `┴` bases y=27..28)
    for y in range(10, 29):
        if y == 10:
            # Abacus top slab under canopy shadow (`6px` wide: 16..21 left, 42..47 right)
            cv.hline(16, 21, y, cv.c("stone", 3))
            cv.hline(42, 47, y, cv.c("stone", 2))
            cv.set(48, y, cv.c("cha", 1))
        elif y == 11:
            # Sunlit carved abacus flare (`┬`)
            cv.set(16, y, cv.c("cream", 6)); cv.hline(17, 19, y, cv.c("cream", 5)); cv.set(20, y, cv.c("cream", 3)); cv.set(21, y, cv.c("stone", 2))
            cv.set(42, y, cv.c("cream", 5)); cv.hline(43, 45, y, cv.c("cream", 4)); cv.set(46, y, cv.c("stone", 3)); cv.set(47, y, cv.c("stone", 2))
            cv.set(48, y, cv.c("cha", 1))
        elif y == 12:
            # Echinus necking ring
            cv.set(16, y, cv.c("stone", 2)); cv.set(17, y, cv.c("cream", 5)); cv.set(18, y, cv.c("cream", 4)); cv.set(19, y, cv.c("stone", 3)); cv.set(20, y, cv.c("stone", 2))
            cv.set(43, y, cv.c("cream", 4)); cv.set(44, y, cv.c("cream", 3)); cv.set(45, y, cv.c("stone", 3)); cv.set(46, y, cv.c("stone", 2)); cv.set(47, y, cv.c("cha", 1))
        elif y == 27:
            # Moulded torus ring (`┴`)
            cv.set(16, y, cv.c("cream", 6)); cv.hline(17, 19, y, cv.c("cream", 5)); cv.set(20, y, cv.c("stone", 3))
            cv.set(43, y, cv.c("cream", 5)); cv.hline(44, 46, y, cv.c("cream", 4)); cv.set(47, y, cv.c("stone", 2)); cv.set(48, y, cv.c("cha", 1))
        elif y == 28:
            # Wide square stone plinth block (`6px` wide: 16..21 left, 42..47 right)
            cv.set(16, y, cv.c("cream", 5)); cv.hline(17, 19, y, cv.c("cream", 4)); cv.set(20, y, cv.c("stone", 3)); cv.set(21, y, cv.c("stone", 2))
            cv.set(42, y, cv.c("cream", 4)); cv.hline(43, 45, y, cv.c("cream", 3)); cv.set(46, y, cv.c("stone", 2)); cv.set(47, y, cv.c("pavement", 1))
            cv.set(48, y, cv.c("cha", 1))
        else:
            # Smooth 3D cylindrical limestone shafts (NO split double-toothpick stripes!)
            drum = y == 19
            cv.set(16, y, cv.c("cha", 2))  # crisp warm brick separation on left
            cv.set(17, y, cv.c("cream", 5 if drum else 6))
            cv.set(18, y, cv.c("cream", 4 if drum else 5))
            cv.set(19, y, cv.c("stone", 4) if drum else cv.c("cream", 3))
            cv.set(20, y, cv.c("stone", 2 if drum else 3))

            cv.set(43, y, cv.c("cream", 4 if drum else 5))
            cv.set(44, y, cv.c("cream", 3 if drum else 4))
            cv.set(45, y, cv.c("stone", 3) if drum else cv.c("cream", 3))
            cv.set(46, y, cv.c("stone", 2))
            cv.set(47, y, cv.c("cha", 1))  # 1px cast shadow onto brick

    # Arched stone transom + glazed fanlight (x=21..42, y=10..15)
    for y in range(10, 16):
        for x in range(21, 43):
            dx = abs(x - 31.5)
            if y == 10 or (y == 11 and dx > 7.5):
                cv.set(x, y, cv.c("cream", 4 if x < 32 else 3))
            elif y == 15:
                cv.set(x, y, cv.c("cream", 4 if x < 34 else 3))  # stone transom bar
            elif x in (21, 42):
                cv.set(x, y, cv.c("stone", 2))
            elif x in (27, 31, 32, 36):
                cv.set(x, y, cv.c("cream", 3))  # fanlight muntin bars
            else:
                cv.set(x, y, cv.c("glass", 4 if (x + y) % 5 == 0 else (2 if x < 32 else 1)))

    # Panelled double walnut doors (x=21..42, y=16..28) with brass knockers
    for y in range(16, 29):
        for x in range(21, 43):
            if x in (21, 42) or y == 16:
                cv.set(x, y, cv.c("wood", 0))  # deep recessed door reveal
            elif x == 31:
                cv.set(x, y, cv.c("darkwood", 1))  # center door split
            elif x == 32:
                cv.set(x, y, cv.c("wood", 5))  # sunlit astragal lip
            else:
                lx = (x - 22) if x < 31 else (x - 33)  # 0..8 inside each leaf
                in_panel = (1 <= lx <= 7) and (18 <= y <= 21 or 23 <= y <= 27)
                if in_panel:
                    if lx == 1 or y in (18, 23):
                        cv.set(x, y, cv.c("darkwood", 2))
                    elif lx == 7 or y in (21, 27):
                        cv.set(x, y, cv.c("wood", 5))
                    else:
                        cv.set(x, y, cv.c("wood", 3 if x > 32 else 4))
                else:
                    cv.set(x, y, cv.c("wood", 4 if x < 32 else 3))

    # Gleaming brass knockers / handles
    cv.set(29, 22, cv.c("yellow", 5)); cv.set(29, 23, cv.c("yellow", 3))
    cv.set(34, 22, cv.c("yellow", 5)); cv.set(34, 23, cv.c("yellow", 3))

    # Seamless Dressed Limestone Landing Threshold (`y=29..31, x=16..47`) — ZERO dark shadow cut line above stairs!
    for y_th in (29, 30, 31):
        # Left cheek-pedestal continuation (`x=16..20`, aligns seamlessly with `m_portal_stair_2w` `x=0..4`!)
        cv.set(16, y_th, cv.c("pavement", 1))
        cv.set(17, y_th, cv.c("cream", 6 if y_th == 29 else 5))
        cv.set(18, y_th, cv.c("cream", 5 if y_th == 29 else 4))
        cv.set(19, y_th, cv.c("cream", 4))
        cv.set(20, y_th, cv.c("stone", 2))
        # Right cheek-pedestal continuation (`x=43..47`, aligns seamlessly with `m_portal_stair_2w` `x=27..31`!)
        cv.set(43, y_th, cv.c("pavement", 1))
        cv.set(44, y_th, cv.c("cream", 5 if y_th == 29 else 4))
        cv.set(45, y_th, cv.c("cream", 4 if y_th == 29 else 3))
        cv.set(46, y_th, cv.c("cream", 3))
        cv.set(47, y_th, cv.c("pavement", 1))
        cv.set(48, y_th, cv.c("cha", 1))
    # Central landing tread (`x=21..42`): sunlit top (`y=29..30`) + warm 1-step limestone riser (`y=31`, NO dark cut!)
    cv.hline(21, 42, 29, cv.c("cream", 6))
    cv.hline(21, 42, 30, cv.c("cream", 5))
    cv.hline(21, 42, 31, cv.c("stone", 3))
    cv.save(parts_dir, "m_door_portal_4w")

    # ==========================================================================
    # 7. SEMI-BASEMENT DARK-GRANITE PLINTHS (`1x1t` = 16x16px, grounded=True)
    # ==========================================================================
    def build_plinth(cv: PartCanvas, mode: str, seed: int, grille: bool = False, moss: bool = False) -> None:
        # y=0..4: upper 5px Flemish brick (+ quoin base on left/right)
        for y in range(5):
            for x in range(16):
                cv.set(x, y, cv.c("cha", 1) if y == 0 else flemish_brick_px(cv, x, y + 12, seed=seed))
            if mode == "left":
                cv.set(0, y, cv.c("pavement", 1))
                for x in range(1, 5):
                    cv.set(x, y, cv.c("stone", 2) if y == 4 else cv.c("cream", 5 if x <= 2 else 4))
                cv.set(5, y, cv.c("cha", 1))
            elif mode == "right":
                cv.set(15, y, cv.c("pavement", 1))
                for x in range(11, 15):
                    cv.set(x, y, cv.c("stone", 1) if y == 4 else cv.c("cream", 4 if x == 11 else 3))
                cv.set(10, y, cv.c("cha", 2))

        # y=5..6: 2px bevelled limestone water-table moulding
        for x in range(16):
            if (mode == "left" and x == 0) or (mode == "right" and x == 15):
                cv.set(x, 5, cv.c("pavement", 1))
                cv.set(x, 6, cv.c("pavement", 1))
            else:
                r_sh = (mode == "right" and x >= 12)
                cv.set(x, 5, cv.c("cream", 4 if (r_sh or x % 8 == 3) else 5))
                cv.set(x, 6, cv.c("stone", 3 if r_sh else 4))

        # y=7..15: 9px heavy dressed dark-granite semi-basement ashlar (`botLum <= 55`!)
        for y in range(7, 16):
            course = (y - 7) // 4
            ry = (y - 7) % 4
            stagger = (course % 2) * 4
            for x in range(16):
                if (mode == "left" and x == 0) or (mode == "right" and x == 15):
                    cv.set(x, y, cv.c("pavement", 0) if y >= 14 else cv.c("kuro", 2))
                    continue
                if y == 15:
                    cv.set(x, y, cv.c("kuro", 1) if (x + seed) % 3 == 0 else cv.c("pavement", 0))
                    continue
                if y == 14:
                    cv.set(x, y, cv.c("pavement", 0) if (x + stagger) % 8 == 0 else cv.c("kuro", 2))
                    continue
                bx = (x + stagger) % 8
                if y == 7:
                    cv.set(x, y, cv.c("kuro", 2))  # 1px shadow under water-table
                elif bx == 0 or ry == 3:
                    cv.set(x, y, cv.c("kuro", 2))  # dressed ashlar joint
                elif ry == 0 and bx in (1, 2, 3):
                    cv.set(x, y, cv.c("pavement", 2))  # chiseled top bevel
                else:
                    cv.set(x, y, cv.c("pavement", 1) if (x + y + seed) % 5 != 0 else cv.c("kuro", 3))

        if moss:
            cv.set(5, 13, cv.c("moss", 1)); cv.set(6, 13, cv.c("moss", 2)); cv.set(6, 14, cv.c("moss", 1))

        if grille:
            # Segmental arched iron-barred semi-basement cellar window (x=2..13, y=8..14)
            for y in range(8, 15):
                for x in range(2, 14):
                    dx = abs(x - 7.5)
                    if y == 8 and dx > 4.0:
                        continue
                    if y == 8 or (y == 9 and dx > 4.0) or x in (2, 13):
                        cv.set(x, y, cv.c("stone", 4 if (y == 8 or x == 2) else 2))
                    elif x in (5, 7, 9, 11):
                        cv.set(x, y, cv.c("steel", 4 if y in (10, 11) else 3))  # wrought-iron vertical bars
                    elif y == 12:
                        cv.set(x, y, cv.c("steel", 2))  # horizontal iron tie-bar
                    else:
                        cv.set(x, y, cv.c("kuro", 1))

    for pid, role, mode, sd, gr, ms in [
        ("m_plinth_l", "band_left", "left", 13, False, False),
        ("m_plinth_m_a", "band_mid", "mid", 31, False, False),
        ("m_plinth_m_b", "band_mid", "mid", 53, False, True),
        ("m_plinth_grille", "band_mid", "mid", 73, True, False),
        ("m_plinth_r", "band_right", "right", 91, False, False),
    ]:
        cv = reg(pid, role, 1, 1, grounded=True)
        build_plinth(cv, mode, sd, grille=gr, moss=ms)
        cv.save(parts_dir, pid)

    # ==========================================================================
    # 8. SCULPTED 2F STONE BALUSTRADE TERRACE & STAIR (`m_side_stair`, 2x5t = 32x80px)
    # ==========================================================================
    cv = reg("m_side_stair", "terrace_stair", 2, 5, grounded=True)

    def paint_newel_post(x0: int, y0: int, y1: int) -> None:
        """Carved corner limestone newel pier with ball/pyramidal finial."""
        cv.hline(x0 + 1, x0 + 3, y0, cv.c("cream", 6))
        cv.hline(x0, x0 + 4, y0 + 1, cv.c("cream", 5))
        cv.set(x0, y0 + 1, cv.c("pavement", 1)); cv.set(x0 + 4, y0 + 1, cv.c("stone", 2))
        for yy in range(y0 + 2, y1 + 1):
            cv.set(x0, yy, cv.c("pavement", 1))
            cv.set(x0 + 1, yy, cv.c("cream", 5))
            cv.set(x0 + 2, yy, cv.c("cream", 4 if yy not in (y0 + 2, y1) else 3))
            cv.set(x0 + 3, yy, cv.c("cream", 3))
            cv.set(x0 + 4, yy, cv.c("stone", 2))

    def paint_balustrade_span(x0: int, x1: int, y_rail: int, bg_col: tuple[int, int, int, int]) -> None:
        """3D vase-shaped stone balusters between top handrail & bottom plinth."""
        cv.hline(x0, x1, y_rail, cv.c("cream", 6))
        cv.hline(x0, x1, y_rail + 1, cv.c("cream", 3))
        for xx in range(x0, x1 + 1):
            m = (xx - x0) % 4
            for dy in range(2, 6):
                yy = y_rail + dy
                if m == 1:
                    cv.set(xx, yy, cv.c("cream", 5 if dy in (3, 4) else 4))
                elif m == 2:
                    cv.set(xx, yy, cv.c("cream", 3 if dy in (3, 4) else 2))
                elif m == 0 and dy == 4:
                    cv.set(xx, yy, cv.c("stone", 3))  # 3D vase belly swell!
                else:
                    cv.set(xx, yy, bg_col)
        cv.hline(x0, x1, y_rail + 6, cv.c("cream", 4))
        cv.hline(x0, x1, y_rail + 7, cv.c("stone", 2))

    # Walkable 2F stone terrace deck `윗면` (x=5..31, y=8..19)
    for y in range(8, 20):
        for x in range(5, 32):
            if y <= 9 or x <= 7:
                cv.set(x, y, cv.c("steel", 3) if (y == 8 or x == 5) else cv.c("coolwhite", 0))
            elif x % 8 == 0 or y == 14:
                cv.set(x, y, cv.c("steel", 3))
            else:
                cv.set(x, y, cv.c("coolwhite", 1) if (x + y) % 7 != 0 else cv.c("steel", 4))

    # Rear (North) balustrade (y=1..8), West rail (x=1..4, y=8..17), Front (South) balustrade (y=16..23)
    paint_balustrade_span(6, 31, 1, cv.c("pavement", 1))
    paint_newel_post(1, 0, 8)
    for y in range(8, 17):
        cv.set(1, y, cv.c("pavement", 1))
        cv.set(2, y, cv.c("cream", 5))
        cv.set(3, y, cv.c("cream", 4))
        cv.set(4, y, cv.c("stone", 2))
    paint_balustrade_span(6, 31, 16, cv.c("cha", 1))
    paint_newel_post(1, 15, 23)

    # Terrace entablature cornice (y=24..26) + porch ceiling shadow
    for x in range(1, 32):
        if x == 1:
            cv.vline(1, 24, 26, cv.c("pavement", 1))
        else:
            cv.set(x, 24, cv.c("cream", 5))
            cv.set(x, 25, cv.c("cream", 3) if x % 4 in (1, 2) else cv.c("stone", 2))
            cv.set(x, 26, cv.c("stone", 2))

    # Shaded side porch loggia (y=27..47) + sculpted classical limestone column (`┬` capital + drummed shaft + `┴` base)
    for y in range(27, 48):
        for x in range(7, 32):
            if y in (27, 28) or x in (7, 8):
                cv.set(x, y, cv.c("cha", 1))
            else:
                cv.set(x, y, cv.c("brick", 1) if (x + y) % 5 == 0 else cv.c("cha", 2))

        if y == 27:
            # Projecting Doric abacus top (`x=1..7`, 7px wide `┬`)
            cv.set(1, y, cv.c("pavement", 1))
            cv.hline(2, 5, y, cv.c("cream", 5))
            cv.set(6, y, cv.c("stone", 3))
            cv.set(7, y, cv.c("pavement", 1))
        elif y == 28:
            cv.set(1, y, cv.c("pavement", 1))
            cv.set(2, y, cv.c("cream", 6)); cv.hline(3, 5, y, cv.c("cream", 4)); cv.set(6, y, cv.c("stone", 2))
            cv.set(7, y, cv.c("pavement", 1))
        elif y == 29:
            # Echinus necking collar (`x=2..6`)
            cv.set(2, y, cv.c("pavement", 1)); cv.set(3, y, cv.c("stone", 4)); cv.set(4, y, cv.c("stone", 3)); cv.set(5, y, cv.c("stone", 2)); cv.set(6, y, cv.c("pavement", 1))
        elif y == 45:
            # Torus ring above plinth (`x=2..6`)
            cv.set(2, y, cv.c("pavement", 1)); cv.set(3, y, cv.c("cream", 6)); cv.set(4, y, cv.c("cream", 5)); cv.set(5, y, cv.c("cream", 3)); cv.set(6, y, cv.c("stone", 2))
        elif y in (46, 47):
            # Flared square column plinth block (`x=1..7`, 7px wide `┴`)
            cv.set(1, y, cv.c("pavement", 1))
            cv.set(2, y, cv.c("cream", 6 if y == 46 else 4))
            cv.hline(3, 5, y, cv.c("cream", 5 if y == 46 else 3))
            cv.set(6, y, cv.c("stone", 3 if y == 46 else 2))
            cv.set(7, y, cv.c("pavement", 1))
        else:
            # Recessed 5px dressed-stone column shaft (`x=2..6`) with ashlar drum joints (`y=35, 40`)
            drum_j = y in (35, 40)
            cv.set(2, y, cv.c("pavement", 1))
            cv.set(3, y, cv.c("cream", 4 if drum_j else 6))
            cv.set(4, y, cv.c("stone", 4) if drum_j else cv.c("cream", 5))
            cv.set(5, y, cv.c("stone", 3) if drum_j else cv.c("cream", 3))
            cv.set(6, y, cv.c("pavement", 1) if drum_j else cv.c("stone", 2))

    # Side entrance oak door with arched stone surround & upper glass window (Reference 2!)
    for y in range(29, 48):
        for x in range(10, 25):
            if y == 29 or (y == 30 and x in (10, 24)):
                cv.set(x, y, cv.c("cream", 5 if x < 18 else 3))
            elif x in (10, 11):
                cv.set(x, y, cv.c("cream", 4 if x == 10 else 3))
            elif x in (23, 24):
                cv.set(x, y, cv.c("stone", 2) if x == 23 else cv.c("cream", 3))
            elif x == 12 or y == 30:
                cv.set(x, y, cv.c("wood", 0))
            elif 14 <= x <= 20 and 32 <= y <= 38:
                if x == 17 or y == 35:
                    cv.set(x, y, cv.c("cedar", 4))
                elif x == 14 or y == 32:
                    cv.set(x, y, cv.c("glass", 0))
                else:
                    cv.set(x, y, cv.c("glass", 4 if (x + y) == 49 else 2))
            elif 14 <= x <= 20 and 40 <= y <= 45:
                if x == 14 or y == 40:
                    cv.set(x, y, cv.c("darkwood", 2))
                elif x == 20 or y == 45:
                    cv.set(x, y, cv.c("wood", 5))
                else:
                    cv.set(x, y, cv.c("wood", 3))
            else:
                cv.set(x, y, cv.c("wood", 4))
    cv.set(21, 40, cv.c("yellow", 5))  # brass doorknob

    # 8 Crisp Dressed-Limestone Steps (y=48..79) + Pedestal-Capped Ashlar Cheek-Wall & Bottom Newel Pier!
    for y in range(48, 80):
        s_idx = (y - 48) // 4
        ry_s = (y - 48) % 4
        for x in range(7, 32):
            if y == 79:
                cv.set(x, y, cv.c("kuro", 1) if x % 3 == 0 else cv.c("pavement", 0))
            elif y == 78:
                cv.set(x, y, cv.c("kuro", 2) if x % 4 == 0 else cv.c("pavement", 1))
            elif ry_s == 0:
                if x == 7:
                    cv.set(x, y, cv.c("stone", 2))
                elif x in (8, 30, 31):
                    cv.set(x, y, cv.c("cream", 3))
                elif (x + s_idx * 3) % 9 == 0:
                    cv.set(x, y, cv.c("cream", 4))
                else:
                    cv.set(x, y, cv.c("cream", 5))
            elif ry_s == 1:
                cv.set(x, y, cv.c("stone", 2) if x == 7 else cv.c("cream", 4 if x < 29 else 3))
            elif ry_s == 2:
                cv.set(x, y, cv.c("stone", 2) if x == 7 else cv.c("cream", 3))
            else:
                # Warm 1-step limestone riser (NO dark purple-grey slot between steps!)
                cv.set(x, y, cv.c("stone", 2) if x == 7 else cv.c("stone", 3))

        # Sculpted stair cheek-wall: top pedestal cap (`y=48..50`), ashlar cheek (`y=51..66`), terminal newel pier (`y=67..79`)
        if y in (48, 49):
            cv.set(1, y, cv.c("pavement", 1))
            cv.hline(2, 5, y, cv.c("cream", 6 if y == 48 else 4))
            cv.set(6, y, cv.c("stone", 3 if y == 48 else 2))
            cv.set(7, y, cv.c("pavement", 1))
        elif y == 50:
            cv.set(2, y, cv.c("pavement", 1))
            cv.hline(3, 6, y, cv.c("stone", 2))
        elif y < 67:
            joint_c = y in (55, 60, 65)
            cv.set(2, y, cv.c("pavement", 1))
            cv.set(3, y, cv.c("stone", 4) if joint_c else cv.c("cream", 5))
            cv.set(4, y, cv.c("stone", 3) if joint_c else cv.c("cream", 4))
            cv.set(5, y, cv.c("stone", 2) if joint_c else cv.c("cream", 3))
            cv.set(6, y, cv.c("pavement", 1) if joint_c else cv.c("stone", 2))
        elif y in (67, 68):
            # Carved bottom newel cap (`x=1..7`)
            cv.set(1, y, cv.c("pavement", 1))
            cv.set(2, y, cv.c("cream", 6 if y == 67 else 5))
            cv.hline(3, 5, y, cv.c("cream", 5 if y == 67 else 4))
            cv.set(6, y, cv.c("stone", 3 if y == 67 else 2))
            cv.set(7, y, cv.c("pavement", 1))
        elif y <= 72:
            # Square limestone newel pier body (`x=2..6`)
            cv.set(2, y, cv.c("pavement", 1))
            cv.set(3, y, cv.c("cream", 5))
            cv.set(4, y, cv.c("cream", 4))
            cv.set(5, y, cv.c("cream", 3))
            cv.set(6, y, cv.c("stone", 2))
        elif y == 73:
            cv.set(1, y, cv.c("pavement", 1))
            cv.hline(2, 6, y, cv.c("cream", 5))
            cv.set(7, y, cv.c("pavement", 1))
        elif y >= 78:
            cv.hline(1, 7, y, cv.c("pavement", 0) if y == 78 else cv.c("kuro", 1))
        else:
            cv.set(1, y, cv.c("pavement", 0))
            cv.hline(2, 6, y, cv.c("pavement", 2 if y == 74 else 1))
            cv.set(7, y, cv.c("kuro", 2))
    cv.save(parts_dir, "m_side_stair")

    # ==========================================================================
    # 8b. COURTYARD PORTAL ENTRANCE STAIR (`m_portal_stair_2w`, 2x1t = 32x16px, grounded=True)
    #     Grounds `m_door_portal_4w` across the semi-basement plinth band (like manor.png!)
    # ==========================================================================
    cv = reg("m_portal_stair_2w", "terrace_stair", 2, 1, grounded=True)
    for y in range(16):
        s_idx = y // 4
        ry_s = y % 4
        for x in range(32):
            # Flanking dressed-limestone cheek piers (`x=0..4` left, `x=27..31` right) under portico columns!
            if x <= 4 or x >= 27:
                is_l = x <= 4
                lx = x if is_l else (x - 27)
                if y in (0, 1):
                    # Moulded stone cheek cap directly under column base
                    if lx in (0, 4):
                        cv.set(x, y, cv.c("pavement", 1))
                    else:
                        cv.set(x, y, cv.c("cream", (6 if lx == 1 else 5) if y == 0 else 4))
                elif y <= 9:
                    if lx == 0:
                        cv.set(x, y, cv.c("pavement", 1))
                    elif lx == 4:
                        cv.set(x, y, cv.c("stone", 2) if is_l else cv.c("pavement", 1))
                    elif y == 6:
                        cv.set(x, y, cv.c("stone", 3 if lx == 1 else 2))
                    else:
                        cv.set(x, y, cv.c("cream", (5 if lx == 1 else 4) if is_l else (4 if lx == 1 else 3)))
                elif y == 10:
                    cv.set(x, y, cv.c("pavement", 1) if lx in (0, 4) else cv.c("stone", 4))
                elif y >= 14:
                    cv.set(x, y, cv.c("pavement", 0) if y == 14 else cv.c("kuro", 1))
                else:
                    cv.set(x, y, cv.c("pavement", 0 if lx in (0, 4) else (2 if y == 11 else 1)))
                continue

            # Central 4 dressed-limestone courtyard steps (`x=5..26`)
            if y == 15:
                cv.set(x, y, cv.c("kuro", 1) if x % 3 == 0 else cv.c("pavement", 0))
            elif y == 14:
                cv.set(x, y, cv.c("kuro", 2) if x % 4 == 0 else cv.c("pavement", 1))
            elif ry_s == 0:
                if x == 5:
                    cv.set(x, y, cv.c("stone", 2))
                elif x in (6, 25, 26):
                    cv.set(x, y, cv.c("cream", 4))
                else:
                    cv.set(x, y, cv.c("cream", 6 if (x + s_idx) % 7 != 0 else 5))
            elif ry_s == 1:
                cv.set(x, y, cv.c("stone", 3) if x == 5 else cv.c("cream", 4 if x < 24 else 3))
            elif ry_s == 2:
                cv.set(x, y, cv.c("cream", 3))
            else:
                cv.set(x, y, cv.c("stone", 3))
    cv.save(parts_dir, "m_portal_stair_2w")

    # ==========================================================================
    # 9. 3/4 TOP-DOWN BRICK CHIMNEY (`addon_chimney_brick`, 1x2t = 16x32px, P9 PASS)
    # ==========================================================================
    cv = reg("addon_chimney_brick", "chimney_topdown", 1, 2)
    # 6px-deep 3/4 cream-stone cap rim □ (y=1..6, x=2..13) enclosing deep soot flue hole ■ (x=5..10, y=3..4)
    cv.hline(3, 12, 1, cv.c("pavement", 1))
    for y in range(2, 7):
        cv.set(2, y, cv.c("pavement", 1))
        cv.set(13, y, cv.c("pavement", 1))
    cv.hline(3, 12, 2, cv.c("cream", 6))  # maxL = 242.4 >= 95!
    cv.set(12, 2, cv.c("cream", 4))
    for y in (3, 4, 5):
        cv.set(3, y, cv.c("cream", 6 if y < 5 else 5))
        cv.set(4, y, cv.c("stone", 3))
        cv.set(11, y, cv.c("cream", 3))
        cv.set(12, y, cv.c("cream", 3 if y == 3 else 2))
        for x in range(5, 11):
            if y == 5:
                cv.set(x, y, cv.c("kuro", 1))
            else:
                # Deep soot-darkened rectangular flue hole ■ (`kuro[0..1]`, minL = 18.6 <= 50!)
                cv.set(x, y, cv.c("kuro", 0 if x <= 9 else 1))
    cv.hline(3, 12, 6, cv.c("cream", 5))
    cv.set(11, 6, cv.c("cream", 4)); cv.set(12, 6, cv.c("cream", 3))
    # Projecting cap front fascia (y=7) + overhang shadow (y=8)
    cv.set(2, 7, cv.c("pavement", 1)); cv.set(13, 7, cv.c("pavement", 1))
    for x in range(3, 13):
        cv.set(x, 7, cv.c("cream", 3 if x <= 8 else 2))
    cv.hline(3, 12, 8, cv.c("cha", 1))

    # Staggered cocoa-terracotta brick shaft (y=9..28, x=3..12) with Reference-2 recessed flue niches + stone necking!
    for y in range(9, 29):
        for x in range(3, 13):
            # Stepped diagonal flashing cut at base (y=25..28) like Reference 2 chimneys!
            if y >= 25 and x < 3 + (y - 24) * 2:
                if x == 3 + (y - 24) * 2 - 1:
                    cv.set(x, y, cv.c("kawara", 1))  # soft roof contact shadow along stepped base
                continue
            if x == 3:
                cv.set(x, y, cv.c("brick", 0))
            elif x == 12:
                cv.set(x, y, cv.c("cha", 1))
            elif y == 15:
                # Projecting cream-stone necking band mid-shaft
                cv.set(x, y, cv.c("cream", 5 if x <= 8 else 3))
            elif y == 16:
                cv.set(x, y, cv.c("cha", 1))
            elif y in (10, 11, 13, 14) and x in (6, 7, 8):
                # Reference-2 recessed vertical flue niches in upper stack
                cv.set(x, y, cv.c("cha", 1) if (x == 6 or y in (10, 13)) else cv.c("cha", 2))
            elif y == 28:
                cv.set(x, y, cv.c("kawara", 1))
            else:
                course = y // 3
                ry = y % 3
                stagger = (course % 2) * 2
                joint = (ry == 2 and (x + course) % 2 == 0) or ((x + stagger) % 4 == 0 and ry != 2)
                if x <= 8:
                    # Sunlit West/South warm cocoa-terracotta brick matching manor walls
                    cv.set(x, y, cv.c("cha", 2) if joint else cv.c("cha", 4 if (x <= 5 and ry == 0) else 3))
                else:
                    # Shaded East brick return
                    cv.set(x, y, cv.c("cha", 1) if joint else cv.c("cha", 2))
    # Projecting necking ears at y=15
    cv.set(2, 15, cv.c("pavement", 1)); cv.set(3, 15, cv.c("cream", 5))
    cv.set(12, 15, cv.c("cream", 3)); cv.set(13, 15, cv.c("pavement", 1))
    cv.save(parts_dir, "addon_chimney_brick")

    return defs


if __name__ == "__main__":
    import tempfile
    pdir = Path(tempfile.mkdtemp(prefix="mansard_parts_"))
    generated = generate_mansard_parts(pdir)
    print(f"Generated {len(generated)} parts in {pdir}")
