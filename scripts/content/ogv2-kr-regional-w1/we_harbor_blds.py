#!/usr/bin/env python3
"""Worker E: Busan Coastal & Harbor Buildings (5 cool-palette sprites, Wave 1).

Generates 5 authentic 3/4 top-down Korean coastal/harbor buildings into
`tiledata/modern-city/ogv2-kr-regional-w1/pieces/` strictly locked to `fable-city.json`
(`pv=0, av=0, pure_black=0, yellow_bias <= 0.0, warmY <= 2.5%`, zero Latin letters):

  1. mc-bld-kr-fishmarket.png (112x112, 7x7, door dx=2, door_w=3 -> x=32..79) - 남항수산시장
  2. mc-bld-kr-ferryterm.png  (112x128, 7x8, door dx=2, door_w=3 -> x=32..79) - 연안부두 여객터미널
  3. mc-bld-kr-hoehouse.png   (80x112,  5x7, door dx=2, door_w=1 -> x=32..47) - 부산활어횟집
  4. mc-bld-kr-oceancafe.png  (80x96,   5x6, door dx=2, door_w=1 -> x=32..47) - 광안 루프탑 바다카페
  5. mc-bld-kr-driedfish.png  (64x80,   4x5, door dx=1, door_w=2 -> x=16..47) - 남포 건어물점
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from common import (  # noqa: E402
    GLYPHS_10,
    PB,
    Canvas,
    PaletteBank,
    RGBA,
    color_temp_stats,
    draw_ac_unit,
    draw_water_tank_blue,
    h2,
    save_and_verify,
)


# ---------------------------------------------------------------------------
# Shared Coastal Architectural Helpers
# ---------------------------------------------------------------------------
MINI_GLYPHS_5X8: dict[str, tuple[str, ...]] = {
    "횟": (
        "00100",
        "11111",
        "01110",
        "01010",
        "01110",
        "11111",
        "01010",
        "10001",
    ),
    "집": (
        "11111",
        "01011",
        "10101",
        "00001",
        "01010",
        "01110",
        "01010",
        "01110",
    ),
}


def draw_side_return(
    cv: Canvas,
    pb: PaletteBank,
    x_side: int,
    y0: int,
    y1: int,
    ramp: str = "kuro",
    idx_in: int = 2,
    idx_out: int = 1,
) -> None:
    """2px 3/4 right-hand building return shadow wall for solid 3D mass."""
    cv.vline(x_side, y0, y1, pb.c(ramp, idx_in))
    if x_side + 1 < cv.w:
        cv.vline(x_side + 1, y0 + 1, y1, pb.c(ramp, idx_out))
    for y in range(y0 + 5, y1 - 2, 10):
        cv.set(x_side, y, pb.c(ramp, max(0, idx_in - 1)))


def draw_bitmap(
    cv: Canvas,
    x0: int,
    y0: int,
    rows: Sequence[str],
    palette_map: dict[str, RGBA],
) -> None:
    """Plot a multi-character pixel art sprite from string rows."""
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            col = palette_map.get(ch)
            if col is not None:
                cv.set(x0 + dx, y0 + dy, col)


def draw_fascia_with_emblem(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    text: str,
    text_x0: int,
    text_x1: int,
    bg_ramp: str = "navy",
    bg_idx: int = 1,
    accent_ramp: str = "blue",
    trim_col: RGBA | None = None,
) -> None:
    """Grand framed Korean coastal fascia board with dark padding around 9x10 Hangul."""
    cv.frame(x0, y0, x1, y1, pb.c("kuro", 0))
    tcol = trim_col if trim_col is not None else pb.c("steel", 5)
    cv.frame(x0 + 1, y0 + 1, x1 - 1, y1 - 1, tcol)
    cv.hline(x0 + 1, x1 - 1, y0 + 1, pb.c("coolwhite", 5))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, pb.c("steel", 2))

    # Deep high-contrast marine signboard field so white Hangul never touches bright trim
    cv.rect(x0 + 2, y0 + 2, x1 - 2, y1 - 2, pb.c(bg_ramp, bg_idx))
    if (y1 - y0) >= 16:
        cv.hline(x0 + 2, x1 - 2, y0 + 2, pb.c(accent_ramp, 2))
    cv.hline(x0 + 2, x1 - 2, y1 - 2, pb.c(bg_ramp, max(0, bg_idx - 1)))

    for x in range(x0 + 3, x1 - 2, 4):
        cv.set(x, y1 - 2, pb.c(accent_ramp, 2))

    chars = list(text)
    avail = text_x1 - text_x0 + 1
    step = 12 if avail >= len(chars) * 12 else (11 if avail >= len(chars) * 11 else 10)
    total_w = len(chars) * step - (step - 9)
    sx = text_x0 + max(0, (avail - total_w) // 2)
    sy = y0 + (y1 - y0 + 1 - 10) // 2

    fg = pb.c("white", 6)
    glint = pb.c("coolwhite", 5)
    sh = pb.c(bg_ramp, 0)

    for idx, ch in enumerate(chars):
        rows = GLYPHS_10[ch]
        gx = sx + idx * step
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    if sy + dy + 1 <= y1 - 2:
                        cv.set(gx + dx + 1, sy + dy + 1, sh)
                        cv.set(gx + dx, sy + dy + 1, sh)
        for dy, row in enumerate(rows):
            for dx, bit in enumerate(row):
                if bit == "1":
                    cv.set(gx + dx, sy + dy, glint if dy == 9 else fg)


def draw_striped_awning(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    stripe_w: int = 5,
    dark_ramp: str = "blue",
    dark_hi: int = 4,
    dark_mid: int = 3,
    dark_lo: int = 1,
) -> None:
    """Sloped 3/4 coastal market/cafe striped awning with scalloped valance & shadow."""
    cv.hline(x0, x1, y0, pb.c("kuro", 0))
    valance_y = y1 - 1
    for y in range(y0 + 1, y1 + 1):
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.set(x, y, pb.c("kuro", 0))
                continue
            stripe = ((x - x0 - 1) // stripe_w) % 2
            if y == y0 + 1:
                col = pb.c("white", 6) if stripe == 1 else pb.c(dark_ramp, dark_hi)
            elif y < valance_y:
                col = pb.c("coolwhite", 5 if y == y0 + 2 else 4) if stripe == 1 else pb.c(dark_ramp, dark_mid)
            elif y == valance_y:
                col = pb.c("coolwhite", 2) if stripe == 1 else pb.c(dark_ramp, dark_lo)
            else:
                # Scalloped bottom valance edge
                in_pos = (x - x0 - 1) % stripe_w
                if in_pos in (0, stripe_w - 1):
                    col = pb.c("kuro", 1)
                else:
                    col = pb.c("coolwhite", 3) if stripe == 1 else pb.c(dark_ramp, dark_lo)
            cv.set(x, y, col)
    # Cast shadow beneath awning
    cv.hline(x0 + 1, x1 - 1, y1 + 1, pb.c("kuro", 1))


def draw_fish_silhouette(
    cv: Canvas,
    x0: int,
    y0: int,
    body_col: RGBA,
    belly_col: RGBA,
    fin_col: RGBA,
    eye_col: RGBA,
    facing_right: bool = True,
) -> None:
    """6x3 miniature live fish silhouette inside an aquarium."""
    pts = (
        "..BB..",
        ".BBBBT",
        "..ff..",
    )
    for dy, r in enumerate(pts):
        row = r[::-1] if facing_right else r
        for dx, ch in enumerate(row):
            if ch == "B":
                col = belly_col if dy == 1 and dx in (2, 3) else body_col
                cv.set(x0 + dx, y0 + dy, col)
            elif ch == "T":
                cv.set(x0 + dx, y0 + dy, fin_col)
            elif ch == "f":
                cv.set(x0 + dx, y0 + dy, fin_col)
    ex = x0 + (4 if facing_right else 1)
    cv.set(ex, y0 + 1, eye_col)


def draw_coastal_shrub(
    cv: Canvas,
    pb: PaletteBank,
    x0: int,
    y0: int,
    w: int,
    h: int,
    bloom_col: RGBA | None = None,
) -> None:
    """Clustered coastal foliage (midori + teal, zero lollipop ellipses)."""
    for dy in range(h):
        for dx in range(w):
            lobe = ((dx * 5 + 2) % 7) // 3
            if dy == 0 and (dx in (0, w - 1) or lobe == 0):
                continue
            if dy == 1 and dx in (0, w - 1) and lobe == 0:
                continue
            hv = h2(x0 + dx, y0 + dy, 41)
            if dy <= 1:
                col = pb.c("teal", 4) if hv < 35 else pb.c("midori", 5 if dx < (w * 2) // 3 else 4)
            elif dy >= h - 2:
                col = pb.c("midori", 1 if hv < 45 else 2)
            else:
                pocket = ((dx // 2) * 3 + (dy // 2) * 5) % 5
                if pocket == 0:
                    col = pb.c("teal", 4)
                elif pocket in (1, 2):
                    col = pb.c("midori", 4)
                elif pocket == 3:
                    col = pb.c("midori", 3)
                else:
                    col = pb.c("teal", 2)
            cv.set(x0 + dx, y0 + dy, col)
    if bloom_col is not None:
        for dx in range(2, w - 2, 4):
            by = y0 + 1 + ((dx * 3) % max(1, h - 3))
            cv.set(x0 + dx, by, bloom_col)


# ---------------------------------------------------------------------------
# 1. mc-bld-kr-fishmarket.png (112x112, 7x7, door dx=2, door_w=3 -> x=32..79)
#    남항수산시장 (Jagalchi-inspired Busan Seafood Market Hall)
# ---------------------------------------------------------------------------
def build_fishmarket(pb: PaletteBank) -> Canvas:
    w, h = 112, 112
    cv = Canvas(w, h)

    # Right-side 3/4 return shadow wall
    draw_side_return(cv, pb, 109, 11, 110, "kuro", 2, 1)

    # --- 1) Iconic 3-Crest Seagull-Wave Standing-Seam Marine-Blue Roof (y=2..33) ---
    # Back utility curb & twin marine roof vents tucked behind side vaults
    for vx in (12, 95):
        cv.rect(vx, 3, vx + 6, 8, pb.c("steel", 2))
        cv.hline(vx + 1, vx + 5, 3, pb.c("white", 6))
        cv.rect(vx + 1, 4, vx + 5, 6, pb.c("steel", 5))
        cv.hline(vx, vx + 6, 2, pb.c("kuro", 0))

    # Undulating 3-vault gull-wing profile across x=1..108:
    # Left vault: x=1..37, Center grand vault: x=37..73, Right vault: x=73..108
    top_y: dict[int, int] = {}
    front_y: dict[int, int] = {}
    vault_u: dict[int, float] = {}
    for x in range(1, 109):
        if x <= 37:
            u = (x - 19.0) / 18.0  # -1..+1
            arch = math.cos(u * math.pi * 0.5)  # 0 at edges, 1 at crest
            ty = int(round(9.0 - 5.0 * arch))   # y=4 at crest, y=9 at valley
            fy = int(round(28.0 - 4.0 * arch))  # y=24 at crest, y=28 at valley
        elif x <= 73:
            u = (x - 55.0) / 18.0
            arch = math.cos(u * math.pi * 0.5)
            ty = int(round(8.0 - 6.0 * arch))   # y=2 at grand crest, y=8 at valley
            fy = int(round(28.0 - 6.0 * arch))  # y=22 at grand crest, y=28 at valley
        else:
            u = (x - 90.5) / 17.5
            arch = math.cos(u * math.pi * 0.5)
            ty = int(round(9.0 - 5.0 * arch))   # y=4 at crest, y=9 at right eave
            fy = int(round(28.0 - 4.0 * arch))  # y=24 at crest, y=28 at eave
        top_y[x] = ty
        front_y[x] = fy
        vault_u[x] = u

    # Sculpted 3D vaulted metal roof deck with standing seams every 4px
    for x in range(1, 109):
        ty = top_y[x]
        fy = front_y[x]
        u = vault_u[x]
        # Top silhouette outline
        cv.set(x, ty, pb.c("kuro", 0))
        # Rear ridge flashing glint
        cv.set(x, ty + 1, pb.c("white", 6) if u < 0.2 else pb.c("blue", 5))

        span = max(1, fy - 2 - (ty + 2))
        is_seam = ((x - 2) % 4 == 0)
        is_seam_glint = ((x - 3) % 4 == 0)
        is_valley = x in (36, 37, 38, 72, 73, 74)

        for y in range(ty + 2, fy - 1):
            v_prog = (y - (ty + 2)) / span  # 0 (north ridge) -> 1 (south eave)
            if x in (1, 108):
                col = pb.c("kuro", 0)
            elif is_valley:
                col = pb.c("navy", 1 if x in (37, 73) else 2)
            else:
                # 3D cylindrical vault lighting (upper-left sun)
                sun = -u * 0.65 + (0.35 - v_prog * 0.55)
                if abs(u + 0.22) < 0.16 and 0.12 <= v_prog <= 0.48:
                    col = pb.c("white", 6) if v_prog < 0.28 else pb.c("coolwhite", 5)
                elif sun > 0.32:
                    col = pb.c("blue", 5)
                elif sun > 0.02:
                    col = pb.c("blue", 4)
                elif sun > -0.28:
                    col = pb.c("blue", 3)
                elif sun > -0.52:
                    col = pb.c("blue", 2)
                else:
                    col = pb.c("navy", 2)

                # Standing-seam ribs every 4px + mid-deck purlin lap
                if is_seam:
                    col = pb.c("navy", 1) if sun < 0.0 else pb.c("blue", 2)
                elif is_seam_glint and sun > -0.15:
                    col = pb.c("white", 6) if sun > 0.30 else pb.c("blue", 5)
                elif y == ty + 2 + span // 2:
                    col = pb.c("blue", 2) if sun < 0.1 else pb.c("blue", 3)
            cv.set(x, y, col)

        # Crisp undulating silver-white gull-wing front fascia edge
        cv.set(x, fy - 1, pb.c("white", 6) if x not in (1, 108) else pb.c("kuro", 0))
        cv.set(x, fy, pb.c("coolwhite", 4) if u < 0.25 else pb.c("steel", 4))
        cv.set(x, fy + 1, pb.c("kuro", 0))

        # Cantilevered front roof soffit casting deep shadow onto clerestory glass louvers (y=fy+2..33)
        for y in range(fy + 2, 34):
            if x in (1, 2, 107, 108):
                cv.set(x, y, pb.c("kuro", 0) if x in (1, 108) else pb.c("steel", 3))
            elif y <= fy + 3:
                # Deep recessed soffit shadow
                cv.set(x, y, pb.c("navy", 0) if y == fy + 2 else pb.c("tile", 0))
            else:
                # Clerestory glass louvers tucked beneath the vaulted gull wings
                if x in (19, 37, 55, 73, 91):
                    cv.set(x, y, pb.c("steel", 4))
                elif y % 2 == 0:
                    cv.set(x, y, pb.c("steel", 2) if x % 8 == 0 else pb.c("glass", 2))
                else:
                    glint_band = ((x + y) % 13 in (0, 1))
                    cv.set(x, y, pb.c("glass", 5) if glint_band else pb.c("teal", 2 if y > 30 else 3))

    # Diagonal steel Y-struts supporting the gull-wing valleys & crests
    for sx in (19, 37, 55, 73, 91):
        fy = front_y[sx]
        cv.vline(sx, fy + 2, 33, pb.c("coolwhite", 4))
        cv.set(sx - 1, fy + 3, pb.c("steel", 5))
        cv.set(sx + 1, fy + 3, pb.c("steel", 4))
        cv.set(sx - 2, fy + 2, pb.c("steel", 5))
        cv.set(sx + 2, fy + 2, pb.c("steel", 4))

    # --- 2) Brushed Silver-Granite & Marine-Tile 2F Facade (y=34..56) ---
    cv.hline(1, 109, 34, pb.c("white", 6))
    cv.hline(1, 109, 35, pb.c("steel", 4))
    cv.hline(2, 108, 36, pb.c("tile", 1))

    for y in range(37, 57):
        for x in range(2, 109):
            if x in (2, 108):
                cv.set(x, y, pb.c("kuro", 0))
            elif x in (3, 4, 30, 31, 55, 56, 80, 81, 106, 107):
                # Marine-blue ceramic pilaster strips framing the 4 dining bays
                col = pb.c("tile", 3 if (y % 4 != 0) else 2)
                if x in (3, 30, 55, 80, 106):
                    col = pb.c("blue", 3 if (y % 4 != 0) else 2)
                cv.set(x, y, col)
            elif (y - 37) % 5 == 0:
                cv.set(x, y, pb.c("coolwhite", 2))
            else:
                stag = 6 if ((y - 37) // 5) % 2 else 0
                if (x + stag) % 12 == 0:
                    cv.set(x, y, pb.c("coolwhite", 2))
                else:
                    hv = h2(x, y, 17)
                    cv.set(x, y, pb.c("coolwhite", 5 if hv < 42 else (4 if hv < 82 else 3)))

    # 4 Wide 2F Seafood Dining-Hall ("초장집") Windows (y=38..53)
    dining_bays = ((6, 28), (33, 53), (58, 78), (83, 104))
    for bi, (wx0, wx1) in enumerate(dining_bays):
        cv.frame(wx0, 38, wx1, 53, pb.c("kuro", 0))
        cv.frame(wx0 + 1, 39, wx1 - 1, 52, pb.c("steel", 4))
        # Granite sill + shadow
        cv.hline(wx0 - 1, wx1 + 1, 54, pb.c("white", 6))
        cv.hline(wx0, wx1, 55, pb.c("tile", 2))

        mid_x = (wx0 + wx1) // 2
        for wy in range(40, 52):
            for wx in range(wx0 + 2, wx1 - 1):
                d = (wx - wx0) + (wy - 40)
                if d in (5, 6, 17):
                    col = pb.c("glass", 6)
                elif wy <= 43:
                    col = pb.c("blue", 3) if (wx + bi) % 5 == 0 else pb.c("glass", 3)
                elif wy <= 47:
                    col = pb.c("glass", 2)
                else:
                    col = pb.c("navy", 1)
                cv.set(wx, wy, col)

        # Hanging cool-cyan/white pendant lamps inside dining room
        for lx in (wx0 + 6, wx1 - 6):
            cv.vline(lx, 40, 42, pb.c("steel", 4))
            cv.hline(lx - 1, lx + 1, 43, pb.c("white", 6))
            cv.hline(lx - 1, lx + 1, 44, pb.c("glass", 6))
            cv.set(lx, 45, pb.c("teal", 4))

        # Seafood banquet tables with sashimi platters & diner silhouettes
        for tx in (wx0 + 4, wx1 - 9):
            if tx + 5 < wx1 - 1:
                cv.hline(tx, tx + 5, 49, pb.c("white", 5))
                cv.hline(tx, tx + 5, 50, pb.c("coolwhite", 3))
                # Sashimi / hotpot accents on table
                cv.set(tx + 1, 48, pb.c("red", 4))
                cv.set(tx + 2, 48, pb.c("pink", 5))
                cv.set(tx + 4, 48, pb.c("teal", 4))
                # Seated diner shoulders flanking table
                cv.rect(tx - 1, 48, tx - 1, 51, pb.c("kuro", 1))
                cv.rect(tx + 6, 48, tx + 6, 51, pb.c("navy", 2))

        # Center structural mullion + horizontal transom bar
        cv.vline(mid_x, 39, 52, pb.c("steel", 3))
        cv.hline(wx0 + 1, wx1 - 1, 44, pb.c("kuro", 1))

    # --- 3) Grand Cobalt-and-Navy Fascia (`수산시장` + Silver Fish/Wave Crest Icon, y=57..74) ---
    draw_fascia_with_emblem(
        cv, pb, 2, 57, 108, 74, "수산시장", 34, 92,
        bg_ramp="navy", bg_idx=1, accent_ramp="blue", trim_col=pb.c("blue", 4),
    )

    # Left stylized silver leaping fish + ocean wave crest icon (x=7..29, y=60..71)
    fish_emblem = (
        ".......WWWW...........",
        ".....WWssssWW..ww.....",
        "...WWssssssssWwww.....",
        "..WssBssssssssww......",
        "...WWssssssWWW..ww....",
        ".....WWWWWW...cc..cc..",
        "..cccc....ccccCCCCCCcc",
        ".ccCCCCccCCbbbbbbbbbbC",
        "ccbbbbbbbbbbBBBBBBBBbb",
        "bbbbBBBBBBBB..........",
    )
    draw_bitmap(
        cv, 8, 61, fish_emblem,
        {
            "W": pb.c("white", 6),
            "s": pb.c("coolwhite", 4),
            "B": pb.c("navy", 0),
            "w": pb.c("steel", 5),
            "c": pb.c("glass", 6),
            "C": pb.c("teal", 4),
            "b": pb.c("blue", 4),
        },
    )
    # Right decorative double wave crest bars (x=95..104)
    for ry, rc in ((63, pb.c("glass", 6)), (66, pb.c("blue", 4)), (69, pb.c("teal", 4))):
        cv.hline(95, 103, ry, rc)
        cv.set(97, ry - 1, pb.c("white", 6))
        cv.set(101, ry - 1, rc)

    # Blue/white striped market awning (y=75..81)
    draw_striped_awning(cv, pb, 1, 75, 109, 81, stripe_w=6, dark_ramp="blue", dark_hi=4, dark_mid=3, dark_lo=1)

    # --- 4) 1F Market Arcade (y=82..111, central hall strictly x=32..79) ---
    cv.rect(2, 82, 108, 111, pb.c("pavement", 2))
    cv.vline(2, 82, 111, pb.c("kuro", 0))
    cv.vline(108, 82, 111, pb.c("kuro", 0))

    # Central Market Hall Opening (strictly x=32..79, dx=2, door_w=3)
    # Brushed stainless portal piers at x=32..34 and x=77..79
    cv.rect(32, 82, 34, 110, pb.c("steel", 4))
    cv.vline(32, 82, 110, pb.c("kuro", 0))
    cv.vline(33, 82, 110, pb.c("white", 6))
    cv.rect(77, 82, 79, 110, pb.c("steel", 4))
    cv.vline(77, 82, 110, pb.c("white", 6))
    cv.vline(79, 82, 110, pb.c("kuro", 0))

    # Interior bustling market hall backdrop (x=35..76, y=83..108)
    cv.rect(35, 83, 76, 97, pb.c("navy", 0))
    cv.rect(35, 98, 76, 108, pb.c("pavement", 2))
    # Wet aisle reflections down center floor
    for fy in range(99, 109):
        cv.hline(46, 65, fy, pb.c("tile", 2 if fy % 2 == 0 else 3))
        if fy % 3 == 0:
            cv.hline(51, 60, fy, pb.c("glass", 4))

    # Overhead numbered stall plaques & bright cool market lamps inside hall
    for lx in (41, 51, 60, 70):
        cv.vline(lx, 83, 85, pb.c("steel", 3))
        cv.hline(lx - 2, lx + 2, 86, pb.c("coolwhite", 5))
        cv.hline(lx - 1, lx + 1, 87, pb.c("white", 6))
        cv.hline(lx - 2, lx + 2, 88, pb.c("glass", 6))
        cv.set(lx, 89, pb.c("teal", 4))
    cv.rect(46, 84, 50, 86, pb.c("blue", 3))
    cv.set(48, 85, pb.c("white", 6))
    cv.rect(61, 84, 65, 86, pb.c("blue", 3))
    cv.set(63, 85, pb.c("white", 6))

    # Interior receding seafood stalls on left (x=43..50) and right (x=61..68)
    cv.rect(43, 93, 50, 99, pb.c("blue", 3))
    cv.hline(43, 50, 93, pb.c("white", 6))
    cv.set(45, 92, pb.c("red", 4))
    cv.set(47, 92, pb.c("coolwhite", 5))
    cv.rect(61, 93, 68, 99, pb.c("blue", 3))
    cv.hline(61, 68, 93, pb.c("white", 6))
    cv.set(63, 92, pb.c("pink", 4))
    cv.set(66, 92, pb.c("steel", 6))

    # Open sliding glass automatic door leaves at sides of arcade (x=35..43 and x=68..76)
    for gx0, gx1 in ((35, 43), (68, 76)):
        cv.frame(gx0, 84, gx1, 108, pb.c("steel", 5))
        for gy in range(85, 108):
            for gx in range(gx0 + 1, gx1):
                d = (gx - gx0) + (gy - 85)
                if d in (4, 5, 13, 14):
                    col = pb.c("glass", 6)
                elif gy < 95:
                    col = pb.c("glass", 4)
                else:
                    col = pb.c("glass", 3)
                cv.set(gx, gy, col)
        # Stainless safety push bar
        cv.hline(gx0 + 1, gx1 - 1, 97, pb.c("white", 6))
        cv.hline(gx0 + 1, gx1 - 1, 98, pb.c("steel", 3))

    # Arcade threshold apron & wet-market drainage grate (x=32..79, y=109..111)
    cv.rect(32, 109, 79, 111, pb.c("pavement", 3))
    cv.hline(33, 78, 109, pb.c("coolwhite", 4))
    for gx in range(34, 78, 2):
        cv.set(gx, 110, pb.c("steel", 2))
    cv.hline(32, 79, 111, pb.c("kuro", 1))

    # Flanking Stepped 2-Tier Blue Tiled Live-Fish Tanks + Stacked Fish Baskets
    # Left tank wing: x=4..30, Right tank wing: x=81..107
    for side_idx, (tx0, tx1) in enumerate(((4, 30), (81, 107))):
        # White PVC aerator supply pipe overhead (y=83..84)
        cv.hline(tx0 + 1, tx1 - 1, 83, pb.c("white", 5))
        cv.hline(tx0 + 1, tx1 - 1, 84, pb.c("coolwhite", 3))
        for vx in range(tx0 + 4, tx1 - 2, 7):
            cv.set(vx, 83, pb.c("blue", 4))
            cv.set(vx, 85, pb.c("steel", 4))

        # Upper glass live-fish aquarium tier (y=85..95)
        ax0 = tx0 + (5 if side_idx == 0 else 0)
        ax1 = tx1 - (0 if side_idx == 0 else 5)
        cv.frame(ax0, 85, ax1, 95, pb.c("steel", 5))
        cv.hline(ax0 + 1, ax1 - 1, 86, pb.c("glass", 6))
        for ay in range(87, 95):
            for ax in range(ax0 + 1, ax1):
                cv.set(ax, ay, pb.c("glass", 4 if ay < 90 else 3))
        # Aerator bubble streams
        for bx in (ax0 + 5, ax1 - 5):
            for by in range(87, 95, 2):
                cv.set(bx, by, pb.c("white", 6))
                cv.set(bx + (by % 2), by + 1, pb.c("glass", 6))
        # Swimming silver & red sea bream silhouettes
        draw_fish_silhouette(cv, ax0 + 2, 88, pb.c("coolwhite", 5), pb.c("white", 6), pb.c("steel", 4), pb.c("kuro", 0), True)
        draw_fish_silhouette(cv, ax0 + 11, 91, pb.c("red", 4), pb.c("pink", 5), pb.c("red", 3), pb.c("kuro", 0), False)

        # Lower stepped 2x2 blue ceramic tiled trough tank (y=96..109)
        cv.rect(ax0 - 1, 96, ax1, 109, pb.c("blue", 3))
        cv.hline(ax0 - 1, ax1, 96, pb.c("white", 6))
        cv.hline(ax0, ax1 - 1, 97, pb.c("glass", 5))
        cv.hline(ax0, ax1 - 1, 98, pb.c("teal", 3))
        # Red/silver fish heads peeking in lower open trough
        cv.hline(ax0 + 3, ax0 + 6, 98, pb.c("red", 4))
        cv.hline(ax0 + 10, ax0 + 14, 98, pb.c("steel", 6))
        # Crisp 2x2 blue mosaic tile grid on front wall (y=99..109)
        for ty in range(99, 110):
            for tx in range(ax0 - 1, ax1 + 1):
                if tx in (ax0 - 1, ax1) or ty == 109:
                    cv.set(tx, ty, pb.c("navy", 1))
                elif (tx - ax0) % 3 == 0 or (ty - 99) % 3 == 0:
                    cv.set(tx, ty, pb.c("blue", 2))
                else:
                    cv.set(tx, ty, pb.c("blue", 4 if (tx + ty) % 5 == 0 else 3))

        # Outer stacked blue plastic fish baskets (`어상자`) + white icebox
        bx0 = tx0 if side_idx == 0 else tx1 - 5
        bx1 = bx0 + 5
        # Top white styrofoam icebox with blue tape
        cv.rect(bx0, 91, bx1, 96, pb.c("white", 5))
        cv.frame(bx0, 91, bx1, 96, pb.c("coolwhite", 2))
        cv.hline(bx0 + 1, bx1 - 1, 93, pb.c("blue", 4))
        # 3 stacked blue plastic crates (y=97..109)
        for cy in (97, 101, 105):
            cv.rect(bx0, cy, bx1, cy + 3, pb.c("blue", 3))
            cv.hline(bx0, bx1, cy, pb.c("blue", 5))
            cv.hline(bx0, bx1, cy + 3, pb.c("navy", 1))
            cv.set(bx0 + 2, cy + 2, pb.c("navy", 0))
            cv.set(bx0 + 3, cy + 2, pb.c("navy", 0))

    # Ground granite curb outside tanks
    cv.hline(2, 31, 110, pb.c("pavement", 3))
    cv.hline(2, 31, 111, pb.c("kuro", 1))
    cv.hline(80, 108, 110, pb.c("pavement", 3))
    cv.hline(80, 108, 111, pb.c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 2. mc-bld-kr-ferryterm.png (112x128, 7x8, door dx=2, door_w=3 -> x=32..79)
#    연안부두 여객터미널 (Coastal Passenger Ferry Terminal)
# ---------------------------------------------------------------------------
def build_ferryterm(pb: PaletteBank) -> Canvas:
    w, h = 112, 128
    cv = Canvas(w, h)

    # Right-side 3/4 return shadow wall
    draw_side_return(cv, pb, 109, 11, 126, "kuro", 2, 1)

    # --- 1) 3/4 Marine Deck Roof (y=8..34) + Twin HVAC Units ---
    cv.frame(2, 8, 108, 34, pb.c("kuro", 0))
    cv.hline(3, 107, 9, pb.c("white", 6))
    cv.vline(3, 9, 32, pb.c("coolwhite", 4))
    cv.vline(107, 9, 32, pb.c("steel", 3))
    # Inner parapet shadow
    cv.hline(4, 106, 10, pb.c("kawara", 1))
    cv.vline(4, 10, 31, pb.c("kawara", 1))
    # Marine deck surface
    for y in range(11, 32):
        for x in range(5, 107):
            if (x - 5) % 14 == 0 or (y - 11) % 7 == 0:
                col = pb.c("kawara", 2)
            else:
                hv = h2(x // 2, y // 2, 31)
                col = pb.c("kawara", 4 if hv < 35 else 3)
            cv.set(x, y, col)

    # Sleek stepped marine aerofoil front roof cornice (y=31..34)
    cv.hline(1, 109, 31, pb.c("white", 6))
    cv.hline(1, 109, 32, pb.c("coolwhite", 4))
    cv.hline(1, 109, 33, pb.c("blue", 3))
    cv.hline(1, 109, 34, pb.c("kuro", 0))

    # Twin commercial rooftop HVAC units flanking the control tower
    for hx in (9, 82):
        cv.rect(hx + 2, 15, hx + 20, 26, pb.c("kawara", 1))  # shadow
        cv.frame(hx, 13, hx + 18, 24, pb.c("steel", 1))
        cv.hline(hx + 1, hx + 17, 14, pb.c("white", 6))
        cv.rect(hx + 1, 15, hx + 17, 23, pb.c("coolwhite", 4))
        # Dual fan grilles
        for fx in (hx + 2, hx + 9):
            cv.rect(fx, 16, fx + 5, 21, pb.c("kuro", 1))
            cv.set(fx, 16, pb.c("steel", 4))
            cv.set(fx + 5, 16, pb.c("steel", 4))
            cv.set(fx, 21, pb.c("steel", 4))
            cv.set(fx + 5, 21, pb.c("steel", 4))
            cv.hline(fx + 1, fx + 4, 18, pb.c("steel", 4))
            cv.vline(fx + 2, 17, 20, pb.c("steel", 4))
            cv.set(fx + 2, 18, pb.c("white", 6))
        cv.set(hx + 16, 16, pb.c("teal", 4))
        cv.vline(hx + 16, 18, 22, pb.c("steel", 2))
    # Connecting galvanized roof ducts into tower base
    cv.rect(28, 19, 44, 21, pb.c("steel", 4))
    cv.hline(28, 44, 19, pb.c("steel", 6))
    cv.rect(67, 19, 82, 21, pb.c("steel", 4))
    cv.hline(67, 82, 19, pb.c("steel", 6))

    # --- 2) Elevated Harbor Traffic Control Tower (x=42..69, y=0..25) ---
    # Tower cast shadow onto deck
    cv.rect(67, 14, 73, 26, pb.c("kawara", 1))
    # Signal mast + yardarm + nautical flags + white rotating radar scanner bar (y=0..6)
    cv.vline(55, 0, 6, pb.c("steel", 5))
    cv.vline(56, 1, 6, pb.c("kuro", 1))
    cv.set(55, 0, pb.c("red", 4))  # marine beacon
    # Yardarm & halyard nautical signal flags
    cv.hline(45, 66, 4, pb.c("steel", 4))
    # Left nautical flag (blue/white Alpha-style)
    cv.rect(45, 5, 47, 6, pb.c("white", 6))
    cv.rect(48, 5, 49, 6, pb.c("blue", 4))
    # Right nautical flag (red/white Hotel pilot flag + teal pennant)
    cv.rect(62, 5, 63, 6, pb.c("white", 6))
    cv.rect(64, 5, 66, 6, pb.c("red", 4))
    cv.hline(63, 66, 2, pb.c("teal", 4))
    # White rotating marine radar scanner bar (x=49..62, y=2..3)
    cv.hline(49, 62, 2, pb.c("white", 6))
    cv.hline(50, 61, 3, pb.c("coolwhite", 4))
    cv.rect(54, 4, 57, 5, pb.c("steel", 3))

    # Overhanging tower sun visor cap (x=41..70, y=6..8)
    cv.hline(41, 70, 6, pb.c("kuro", 0))
    cv.hline(42, 69, 7, pb.c("white", 6))
    cv.hline(41, 70, 8, pb.c("coolwhite", 3))

    # Wrap-around sloped observation glass cab (x=42..69 narrowing to 44..67, y=9..15)
    for ty in range(9, 16):
        inset = (ty - 9) // 3
        lx = 42 + inset
        rx = 69 - inset
        cv.set(lx, ty, pb.c("kuro", 0))
        cv.set(rx, ty, pb.c("kuro", 0))
        for tx in range(lx + 1, rx):
            if tx in (48, 55, 62):
                col = pb.c("kuro", 1)
            elif (tx + ty) % 9 in (0, 1):
                col = pb.c("glass", 6)
            elif ty <= 11:
                col = pb.c("glass", 4)
            elif ty == 14 and tx in (50, 51, 58, 59):
                col = pb.c("teal", 4)  # glowing VTS radar consoles
            else:
                col = pb.c("glass", 2)
            cv.set(tx, ty, col)
    cv.hline(44, 67, 16, pb.c("white", 6))

    # Control tower concrete/steel base shaft (x=45..66, y=17..26)
    cv.rect(45, 17, 66, 26, pb.c("coolwhite", 4))
    cv.vline(45, 17, 26, pb.c("kuro", 0))
    cv.vline(66, 17, 26, pb.c("kuro", 0))
    cv.hline(45, 66, 26, pb.c("steel", 2))
    for sx in (49, 55, 61):
        cv.vline(sx, 17, 25, pb.c("steel", 3))
    # Roof maintenance door on tower shaft
    cv.rect(51, 20, 54, 25, pb.c("tile", 2))
    cv.set(53, 23, pb.c("white", 6))

    # --- 3) Curved/Stepped Silver-Aluminum & Sea-Reflective Curtain Wall (y=35..76) ---
    # Flanking brushed silver-aluminum wings: left x=2..18, right x=93..108
    for wx0, wx1 in ((2, 18), (93, 108)):
        for y in range(35, 77):
            for x in range(wx0, wx1 + 1):
                if x in (2, 108):
                    col = pb.c("kuro", 0)
                elif (y - 35) % 7 == 0:
                    col = pb.c("steel", 3)
                elif x in (18, 93):
                    col = pb.c("steel", 2)
                else:
                    col = pb.c("coolwhite", 5 if x < 50 else 4)
                    if (x + y) % 11 == 0:
                        col = pb.c("steel", 5)
                cv.set(x, y, col)
        # Vertical marine slot windows in side wings
        sx0 = wx0 + 5 if wx0 == 2 else wx0 + 4
        for wy0 in (38, 59):
            cv.frame(sx0, wy0, sx0 + 6, wy0 + 13, pb.c("kuro", 1))
            for wy in range(wy0 + 1, wy0 + 13):
                for wx in range(sx0 + 1, sx0 + 6):
                    cv.set(wx, wy, pb.c("glass", 5 if (wx + wy) % 5 == 0 else 3))
            cv.hline(sx0, sx0 + 6, wy0 + 14, pb.c("white", 6))

    # Central stepped projecting sea-reflective glass curtain wall (x=19..92, y=35..76)
    cv.vline(19, 35, 76, pb.c("kuro", 0))
    cv.vline(20, 35, 76, pb.c("white", 6))
    cv.vline(91, 35, 76, pb.c("steel", 4))
    cv.vline(92, 35, 76, pb.c("kuro", 0))

    # Horizontal metallic spandrel beam between 3F & 2F (y=53..58)
    cv.hline(20, 91, 35, pb.c("steel", 5))
    cv.rect(20, 53, 91, 58, pb.c("tile", 3))
    cv.hline(20, 91, 53, pb.c("white", 6))
    cv.hline(20, 91, 55, pb.c("navy", 2))
    cv.hline(20, 91, 56, pb.c("blue", 4))
    cv.hline(20, 91, 58, pb.c("kuro", 1))
    cv.hline(20, 91, 76, pb.c("steel", 4))

    # 7 Curtain-wall glass bays across x=21..90 (each 10px pitch)
    mullions = (30, 40, 50, 61, 71, 81)
    # 3F Upper Concourse Curtain Wall (y=36..52)
    for y in range(36, 53):
        for x in range(21, 91):
            if x in mullions:
                col = pb.c("coolwhite", 5) if y < 44 else pb.c("steel", 4)
            elif y == 44:
                col = pb.c("tile", 2)
            else:
                # Curved facade specular gradient (brightest near center-left curve x=36..56)
                curve_d = abs(x - 46)
                diag = (x + y * 2) % 19
                if diag in (0, 1, 2):
                    col = pb.c("glass", 6) if curve_d < 22 else pb.c("glass", 5)
                elif curve_d < 14:
                    col = pb.c("blue", 5 if y < 42 else 4)
                elif curve_d < 26:
                    col = pb.c("glass", 4 if y < 44 else 3)
                else:
                    col = pb.c("glass", 2 if y < 46 else 1)
            cv.set(x, y, col)

    # 2F Departure Waiting-Lounge Curtain Wall (y=59..75) showing seating & indoor palms
    for y in range(59, 76):
        for x in range(21, 91):
            if x in mullions:
                col = pb.c("coolwhite", 5) if y < 67 else pb.c("steel", 4)
            elif y == 66:
                col = pb.c("tile", 2)
            else:
                diag = (x + y) % 17
                if diag in (2, 3) and y < 70:
                    col = pb.c("glass", 6)
                elif y <= 62:
                    # Ceiling linear light strips inside lounge
                    col = pb.c("white", 6) if (y == 60 and x % 10 in (3, 4, 5, 6)) else pb.c("glass", 3)
                elif y <= 69:
                    col = pb.c("glass", 2)
                else:
                    col = pb.c("navy", 1)
            cv.set(x, y, col)

    # Visible 2F waiting-lounge blue seating rows & potted palms inside glass bays
    for bx in (22, 32, 42, 52, 63, 73, 83):
        if bx in (22, 83):
            # Indoor potted coastal palm in end lounge bays
            cv.rect(bx + 2, 72, bx + 4, 74, pb.c("coolwhite", 4))
            cv.rect(bx + 1, 68, bx + 5, 71, pb.c("teal", 3))
            cv.set(bx + 2, 67, pb.c("midori", 5))
            cv.set(bx + 4, 67, pb.c("teal", 4))
        else:
            # Rows of blue ferry waiting-lounge seats
            for sx in (bx + 1, bx + 4):
                cv.rect(sx, 71, sx + 1, 73, pb.c("blue", 4))
                cv.hline(sx, sx + 1, 74, pb.c("steel", 4))

    # --- 4) Deep-Navy Marine Fascia (`연안부두` + Ship-Anchor Emblem, y=77..93) ---
    draw_fascia_with_emblem(
        cv, pb, 2, 77, 108, 93, "연안부두", 30, 88,
        bg_ramp="navy", bg_idx=1, accent_ramp="blue", trim_col=pb.c("coolwhite", 4),
    )

    # Left White Ship-Anchor Emblem in Marine Ring (x=9..25, y=80..90)
    anchor_emblem = (
        ".....bbWWWbb.....",
        "...bbW..W..Wbb...",
        "..b..WWW.WWW..b..",
        ".b......W......b.",
        ".b..WWWWWWWWW..b.",
        ".b......W......b.",
        ".b..W...W...W..b.",
        "..b.WW..W..WW.b..",
        "...b.WWWWWWW.b...",
        ".....bbWWWbb.....",
    )
    draw_bitmap(
        cv, 9, 80, anchor_emblem,
        {
            "W": pb.c("white", 6),
            "b": pb.c("blue", 4),
        },
    )
    # Right sleek ferry-prow silhouette accent (x=91..103, y=82..89)
    ferry_emblem = (
        "....WWWWWW...",
        "..WWbbbbbbW..",
        "WWWWWWWWWWWW.",
        ".bbbbbbbbbbb.",
        "..ccccccccccc",
    )
    draw_bitmap(
        cv, 91, 83, ferry_emblem,
        {
            "W": pb.c("white", 6),
            "b": pb.c("blue", 4),
            "c": pb.c("glass", 6),
        },
    )

    # --- 5) Cantilevered Steel-and-Glass Passenger Drop-off Canopy (y=94..101) ---
    cv.rect(2, 94, 108, 101, pb.c("coolwhite", 3))
    cv.vline(2, 94, 101, pb.c("kuro", 0))
    cv.vline(108, 94, 101, pb.c("kuro", 0))

    # Projecting glass-and-steel canopy across x=18..93, y=94..100
    cv.frame(18, 95, 93, 100, pb.c("kuro", 0))
    for cy in range(96, 99):
        for cx in range(19, 93):
            if (cx - 19) % 9 == 0:
                col = pb.c("steel", 4)
            elif (cx + cy) % 7 in (0, 1):
                col = pb.c("glass", 6)
            else:
                col = pb.c("glass", 4 if cy == 96 else 3)
            cv.set(cx, cy, col)
    # Brushed steel canopy nose beam
    cv.hline(18, 93, 99, pb.c("white", 6))
    cv.hline(18, 93, 100, pb.c("steel", 3))
    cv.hline(19, 92, 101, pb.c("kuro", 1))  # cast shadow
    # Diagonal steel tension tie-rods anchoring canopy
    for rx in (25, 45, 66, 86):
        cv.set(rx, 94, pb.c("steel", 5))
        cv.set(rx, 95, pb.c("white", 6))

    # --- 6) 1F Terminal Concourse & Flanking Ticket/Baggage Windows + Bollards (y=102..127) ---
    for y in range(102, 126):
        for x in range(2, 109):
            if x in (2, 108):
                cv.set(x, y, pb.c("kuro", 0))
            elif (y - 102) % 6 == 0:
                cv.set(x, y, pb.c("coolwhite", 2))
            else:
                cv.set(x, y, pb.c("coolwhite", 4 if h2(x, y, 7) < 60 else 3))

    # Wide 3-Tile Terminal Concourse Doors (strictly x=32..79, dx=2, door_w=3)
    cv.frame(32, 102, 79, 126, pb.c("kuro", 0))
    cv.rect(33, 103, 34, 125, pb.c("steel", 5))
    cv.rect(77, 103, 78, 125, pb.c("steel", 4))

    # Interior lobby ceiling & blue electronic departure timetable board (`출항시간표`)
    cv.rect(35, 103, 76, 124, pb.c("navy", 0))
    cv.rect(35, 119, 76, 124, pb.c("pavement", 4))
    # Blue departure timetable LED board (x=42..69, y=104..111)
    cv.frame(42, 104, 69, 111, pb.c("steel", 5))
    cv.rect(43, 105, 68, 110, pb.c("blue", 1))
    cv.hline(43, 68, 105, pb.c("blue", 4))
    for row_y in (107, 109):
        cv.hline(44, 50, row_y, pb.c("white", 6))
        cv.hline(52, 59, row_y, pb.c("glass", 6))
        cv.hline(61, 64, row_y, pb.c("teal", 4))
        cv.set(66, row_y, pb.c("red", 4) if row_y == 107 else pb.c("teal", 5))

    # 4 Automatic glass concourse doors parted at center (x=49..62 open walkway)
    for dx0, dx1 in ((35, 41), (42, 48), (63, 69), (70, 76)):
        cv.frame(dx0, 112, dx1, 124, pb.c("steel", 4))
        for dy in range(113, 124):
            for dx in range(dx0 + 1, dx1):
                col = pb.c("glass", 6) if (dx + dy) % 8 in (0, 1) else pb.c("glass", 3 if dy < 118 else 2)
                cv.set(dx, dy, col)
        cv.hline(dx0 + 1, dx1 - 1, 118, pb.c("white", 6))

    # Center open concourse mat & granite step (x=32..79, y=125..127)
    cv.rect(32, 125, 79, 127, pb.c("blue", 2))
    cv.hline(33, 78, 125, pb.c("coolwhite", 5))
    cv.hline(32, 79, 127, pb.c("kuro", 1))

    # Left Flanking Ticket Windows + Automated Blue Kiosk (x=5..29, y=104..124)
    cv.frame(5, 104, 20, 118, pb.c("kuro", 1))
    cv.rect(6, 105, 19, 107, pb.c("blue", 3))
    for tx in range(8, 18, 3):
        cv.set(tx, 106, pb.c("white", 6))
    for ty in range(108, 117):
        for tx in range(6, 20):
            col = pb.c("steel", 4) if tx == 13 else pb.c("glass", 5 if (tx + ty) % 7 == 0 else 2)
            cv.set(tx, ty, col)
    cv.hline(5, 20, 117, pb.c("white", 6))  # stainless ticket counter shelf
    cv.hline(5, 20, 118, pb.c("steel", 3))
    # Blue automated ferry ticket kiosk (x=22..28, y=108..123)
    cv.frame(22, 108, 28, 123, pb.c("navy", 1))
    cv.rect(23, 109, 27, 122, pb.c("blue", 3))
    cv.rect(23, 111, 27, 115, pb.c("glass", 6))
    cv.set(25, 113, pb.c("blue", 4))
    cv.hline(24, 26, 117, pb.c("kuro", 1))

    # Right Flanking Baggage/Island Parcel Window + Red/White Life Buoy (x=82..106)
    cv.frame(89, 104, 105, 118, pb.c("kuro", 1))
    cv.rect(90, 105, 104, 107, pb.c("teal", 2))
    for tx in range(92, 103, 3):
        cv.set(tx, 106, pb.c("white", 6))
    for ty in range(108, 117):
        for tx in range(90, 105):
            cv.set(tx, ty, pb.c("glass", 5 if (tx + ty) % 7 == 0 else 2))
    # Visible blue/silver luggage inside baggage window
    cv.rect(92, 113, 96, 116, pb.c("blue", 4))
    cv.rect(98, 112, 102, 116, pb.c("coolwhite", 5))
    cv.hline(89, 105, 117, pb.c("white", 6))
    cv.hline(89, 105, 118, pb.c("steel", 3))

    # Iconic harbor red-and-white circular life ring mounted on pier wall (x=82..87, y=108..113)
    buoy = (
        ".RRRR.",
        "RW..WR",
        "W....W",
        "W....W",
        "RW..WR",
        ".RRRR.",
    )
    draw_bitmap(cv, 82, 108, buoy, {"R": pb.c("red", 4), "W": pb.c("white", 6)})

    # Plinth + Curbside Steel & Blue-Reflective Bollards
    cv.rect(2, 125, 31, 127, pb.c("pavement", 3))
    cv.rect(80, 125, 108, 127, pb.c("pavement", 3))
    cv.hline(2, 31, 127, pb.c("kuro", 1))
    cv.hline(80, 108, 127, pb.c("kuro", 1))
    for bx in (8, 18, 84, 101):
        cv.rect(bx, 120, bx + 2, 126, pb.c("steel", 4))
        cv.vline(bx, 120, 126, pb.c("white", 6))
        cv.vline(bx + 2, 120, 126, pb.c("kuro", 1))
        cv.hline(bx, bx + 2, 122, pb.c("blue", 4))
    return cv


# ---------------------------------------------------------------------------
# 3. mc-bld-kr-hoehouse.png (80x112, 5x7, door dx=2, door_w=1 -> x=32..47)
#    3층 부산활어횟집 (Coastal Raw-Fish Restaurant)
# ---------------------------------------------------------------------------
def build_hoehouse(pb: PaletteBank) -> Canvas:
    w, h = 80, 112
    cv = Canvas(w, h)

    # Symmetric main facade x=3..75 (center=39.0, matching door x=32..47!),
    # right-side 3/4 return shadow x=76..77, and projecting neon sign x=72..78!
    draw_side_return(cv, pb, 76, 6, 110, "kuro", 2, 1)

    # --- 1) 3/4 Tiled Roof (y=2..27, x=3..75) with Blue Water Tank, Twin AC & Exhaust Duct ---
    cv.frame(3, 3, 75, 27, pb.c("kuro", 0))
    cv.hline(4, 74, 4, pb.c("white", 6))
    cv.vline(4, 4, 25, pb.c("coolwhite", 4))
    cv.vline(74, 4, 25, pb.c("kawara", 3))
    cv.hline(5, 73, 5, pb.c("kawara", 1))
    cv.vline(5, 5, 24, pb.c("kawara", 1))
    for y in range(6, 25):
        for x in range(6, 74):
            if (x - 6) % 8 == 0 or (y - 6) % 5 == 0:
                col = pb.c("kawara", 2)
            else:
                col = pb.c("kawara", 4 if h2(x, y, 13) < 40 else 3)
            cv.set(x, y, col)
    cv.hline(4, 74, 25, pb.c("white", 6))
    cv.hline(4, 74, 26, pb.c("coolwhite", 3))
    cv.hline(3, 75, 27, pb.c("kuro", 0))

    # Blue PE rooftop water tank on left
    draw_water_tank_blue(cv, pb, 7, 6, pb.c("kawara", 1))
    cv.hline(20, 25, 14, pb.c("steel", 4))
    # Twin AC condensers in center
    draw_ac_unit(cv, pb, 25, 8, pb.c("kawara", 1))
    draw_ac_unit(cv, pb, 42, 8, pb.c("kawara", 1))
    # Stainless steel kitchen exhaust riser & cowl cap on right (x=60..70, y=2..23)
    cv.rect(63, 7, 71, 23, pb.c("kawara", 1))
    cv.rect(61, 5, 68, 22, pb.c("steel", 4))
    cv.vline(61, 5, 22, pb.c("kuro", 1))
    cv.vline(62, 5, 22, pb.c("white", 6))
    cv.vline(67, 5, 22, pb.c("steel", 2))
    cv.hline(61, 68, 12, pb.c("steel", 2))
    cv.hline(61, 68, 18, pb.c("steel", 2))
    # Hood cap at y=2..4
    cv.hline(59, 70, 3, pb.c("white", 6))
    cv.hline(59, 70, 4, pb.c("steel", 3))
    cv.hline(60, 69, 2, pb.c("kuro", 0))

    # --- 2) Porcelain-White & Slate-Stone 3-Story Facade (y=28..72) ---
    cv.hline(2, 76, 28, pb.c("white", 6))
    cv.hline(2, 76, 29, pb.c("coolwhite", 3))
    cv.hline(3, 75, 30, pb.c("kawara", 1))

    for y in range(31, 73):
        for x in range(3, 76):
            if x in (3, 75):
                cv.set(x, y, pb.c("kuro", 0))
            elif x in (4, 5, 6, 72, 73, 74):
                # Dark slate-stone corner pilasters
                col = pb.c("kawara", 2 if (y % 6 != 0) else 1)
                if x in (6, 72):
                    col = pb.c("kawara", 3)
                cv.set(x, y, col)
            elif y in (50, 51, 52):
                # Mid-story slate spandrel band
                col = pb.c("white", 6) if y == 50 else pb.c("kawara", 2 if y == 51 else 1)
                cv.set(x, y, col)
            elif (y - 31) % 4 == 0:
                cv.set(x, y, pb.c("coolwhite", 3))
            else:
                stag = 4 if ((y - 31) // 4) % 2 else 0
                if (x + stag) % 8 == 0:
                    cv.set(x, y, pb.c("coolwhite", 3))
                else:
                    cv.set(x, y, pb.c("white", 6 if h2(x, y, 5) < 35 else 5))

    # 3F (y=33..48) & 2F (y=54..69) Panoramic Ocean-View Dining Windows
    for floor_idx, wy0 in enumerate((33, 54)):
        wy1 = wy0 + 15
        for bi, (wx0, wx1) in enumerate(((8, 26), (29, 49), (52, 70))):
            cv.frame(wx0, wy0, wx1, wy1, pb.c("kuro", 0))
            cv.hline(wx0, wx1, wy1 + 1, pb.c("coolwhite", 4))
            mid_x = (wx0 + wx1) // 2
            for wy in range(wy0 + 1, wy1):
                for wx in range(wx0 + 1, wx1):
                    d = (wx - wx0) + (wy - wy0)
                    if d in (4, 5):
                        col = pb.c("glass", 6)
                    elif wy < wy0 + 6:
                        col = pb.c("blue", 2) if (wx + floor_idx) % 6 == 0 else pb.c("glass", 2)
                    elif wy < wy0 + 11:
                        col = pb.c("glass", 1)
                    else:
                        col = pb.c("navy", 0)
                    cv.set(wx, wy, col)

            # Hanging cool-white / cyan lanterns inside private dining booths
            for lx in (wx0 + 5, wx1 - 5):
                cv.set(lx, wy0 + 1, pb.c("steel", 3))
                cv.rect(lx - 1, wy0 + 2, lx + 1, wy0 + 4, pb.c("white", 6))
                cv.set(lx - 1, wy0 + 4, pb.c("glass", 6))
                cv.set(lx + 1, wy0 + 4, pb.c("teal", 4))

            # Private dining booth tables, sashimi platters & wooden screen dividers
            cv.vline(wx0 + 2, wy0 + 8, wy1 - 1, pb.c("kawara", 2))
            cv.vline(wx1 - 2, wy0 + 8, wy1 - 1, pb.c("kawara", 2))
            cv.hline(wx0 + 4, wx1 - 4, wy1 - 3, pb.c("white", 5))
            cv.hline(wx0 + 4, wx1 - 4, wy1 - 2, pb.c("coolwhite", 3))
            cv.set(wx0 + 6, wy1 - 4, pb.c("red", 4))
            cv.set(wx0 + 7, wy1 - 4, pb.c("pink", 5))
            cv.set(wx1 - 6, wy1 - 4, pb.c("teal", 4))

            # Center window mullion
            cv.vline(mid_x, wy0 + 1, wy1 - 1, pb.c("steel", 3))

    # Vertical Side Projecting Sign (`횟집` blue/white neon box on right edge x=72..78, y=33..63)
    cv.hline(71, 73, 37, pb.c("kuro", 0))
    cv.hline(71, 73, 58, pb.c("kuro", 0))
    cv.frame(72, 33, 78, 63, pb.c("blue", 4))
    cv.hline(72, 78, 33, pb.c("kuro", 0))
    cv.hline(72, 78, 63, pb.c("kuro", 0))
    cv.rect(73, 34, 77, 62, pb.c("navy", 0))
    cv.hline(73, 77, 34, pb.c("glass", 6))
    cv.hline(73, 77, 62, pb.c("blue", 4))
    # Render crisp 5x8 `횟` (y=36..43) and `집` (y=47..54) inside x=73..77 on dark navy[0]
    for gy0, ch in ((36, "횟"), (47, "집")):
        for dy, row in enumerate(MINI_GLYPHS_5X8[ch]):
            for dx, bit in enumerate(row):
                if bit == "1":
                    cv.set(73 + dx, gy0 + dy, pb.c("white", 6))
    # Tiny cyan wave/fish tail spark at bottom of neon sign (y=57..60)
    cv.hline(74, 76, 58, pb.c("glass", 6))
    cv.set(75, 57, pb.c("white", 6))
    cv.set(74, 59, pb.c("blue", 5))
    cv.set(76, 59, pb.c("blue", 5))

    # --- 3) Bold Deep-Navy & Ocean-Blue Fascia (`활어횟집`, y=72..87) ---
    draw_fascia_with_emblem(
        cv, pb, 3, 72, 75, 87, "활어횟집", 21, 71,
        bg_ramp="navy", bg_idx=1, accent_ramp="blue", trim_col=pb.c("blue", 4),
    )
    # Left silver/cyan sea bream emblem (x=7..19, y=76..84)
    bream_icon = (
        "....WWWW....",
        "..WWssssWW.w",
        ".WssBsssssWw",
        "..WWssssWW.w",
        "....WWWW....",
        ".cccc..cccc.",
        "bbbbbbbbbbbb",
    )
    draw_bitmap(
        cv, 7, 77, bream_icon,
        {
            "W": pb.c("white", 6),
            "s": pb.c("coolwhite", 4),
            "B": pb.c("navy", 0),
            "w": pb.c("steel", 5),
            "c": pb.c("glass", 6),
            "b": pb.c("blue", 4),
        },
    )

    # Slim stainless & marine-blue rain hood (y=88..90)
    cv.hline(2, 76, 88, pb.c("white", 6))
    cv.hline(2, 76, 89, pb.c("blue", 3))
    cv.hline(3, 75, 90, pb.c("kuro", 1))

    # --- 4) 1F Center Glass Entrance (strictly x=32..47) + Flanking Multi-Level Aquariums ---
    cv.rect(3, 91, 75, 111, pb.c("pavement", 2))
    cv.vline(3, 91, 111, pb.c("kuro", 0))
    cv.vline(75, 91, 111, pb.c("kuro", 0))

    # 1F Center Glass Entrance (x=32..47, dx=2, door_w=1)
    cv.frame(32, 91, 47, 110, pb.c("kuro", 0))
    cv.frame(33, 92, 46, 109, pb.c("steel", 5))
    cv.vline(33, 92, 109, pb.c("white", 6))
    for dy in range(93, 109):
        for dx in range(34, 46):
            if dx in (39, 40):
                col = pb.c("steel", 3)
            elif dy <= 95:
                col = pb.c("white", 6) if (dy == 94 and 36 <= dx <= 43) else pb.c("glass", 5)
            elif (dx + dy) % 8 in (0, 1):
                col = pb.c("glass", 6)
            else:
                col = pb.c("glass", 3 if dy < 102 else 2)
            cv.set(dx, dy, col)
    # Door handles & blue welcome mat (x=32..47, y=109..111)
    cv.vline(38, 100, 103, pb.c("white", 6))
    cv.vline(41, 100, 103, pb.c("white", 6))
    cv.rect(32, 109, 47, 111, pb.c("blue", 3))
    cv.frame(32, 109, 47, 111, pb.c("navy", 1))
    cv.hline(34, 45, 110, pb.c("coolwhite", 4))

    # Flanking Multi-Level Glass & Blue-FRP Aquariums: Left x=5..30, Right x=49..73
    for side_idx, (ax0, ax1) in enumerate(((5, 30), (49, 73))):
        # Overhead white PVC aerator manifold pipe + blue air valves (y=91..92)
        cv.hline(ax0, ax1, 91, pb.c("white", 5))
        cv.hline(ax0, ax1, 92, pb.c("coolwhite", 3))
        for vx in range(ax0 + 3, ax1 - 2, 6):
            cv.set(vx, 91, pb.c("blue", 4))
            cv.set(vx, 93, pb.c("glass", 6))

        # Upper glass live-fish tank (y=93..99)
        cv.frame(ax0, 93, ax1, 99, pb.c("steel", 4))
        for ty in range(94, 99):
            for tx in range(ax0 + 1, ax1):
                cv.set(tx, ty, pb.c("glass", 4 if ty <= 95 else 3))
        # PVC bubble columns
        for bx in (ax0 + 4, ax1 - 4):
            for by in (94, 96, 98):
                cv.set(bx, by, pb.c("white", 6))
                cv.set(bx + 1, by + 1 if by < 98 else by, pb.c("glass", 6))

        if side_idx == 0:
            # Swimming silver sea bream & striped rockfish in left upper tank
            draw_fish_silhouette(cv, ax0 + 6, 95, pb.c("coolwhite", 5), pb.c("white", 6), pb.c("pink", 4), pb.c("kuro", 0), True)
            draw_fish_silhouette(cv, ax0 + 15, 96, pb.c("steel", 5), pb.c("coolwhite", 4), pb.c("blue", 4), pb.c("kuro", 0), False)
        else:
            # Octopus accent (`red`/`aka`) clinging to glass + silver sea bass in right upper tank
            octo = (
                ".rrr.",
                "rRWRr",
                "a.r.a",
                "a.a.a",
            )
            draw_bitmap(cv, ax0 + 6, 94, octo, {"r": pb.c("red", 3), "R": pb.c("red", 4), "a": pb.c("aka", 4), "W": pb.c("white", 6)})
            draw_fish_silhouette(cv, ax0 + 14, 95, pb.c("coolwhite", 5), pb.c("white", 6), pb.c("steel", 4), pb.c("kuro", 0), False)

        # Middle stepped glass tank for flatfish / flounder (`광어`, y=100..105)
        cv.frame(ax0, 100, ax1, 105, pb.c("steel", 5))
        for ty in range(101, 105):
            for tx in range(ax0 + 1, ax1):
                cv.set(tx, ty, pb.c("teal", 3 if ty == 101 else 2))
        for bx in (ax0 + 8, ax1 - 7):
            cv.set(bx, 101, pb.c("white", 6))
            cv.set(bx, 103, pb.c("glass", 6))
        # Flatfish silhouettes resting near bottom of middle tank
        cv.hline(ax0 + 3, ax0 + 8, 103, pb.c("ibushi", 3))
        cv.hline(ax0 + 4, ax0 + 7, 104, pb.c("white", 5))
        cv.hline(ax1 - 9, ax1 - 4, 103, pb.c("ibushi", 2))
        cv.hline(ax1 - 8, ax1 - 5, 104, pb.c("coolwhite", 4))

        # Lower moulded cobalt-blue FRP base tub + water chiller louver unit (y=106..110)
        cv.rect(ax0, 106, ax1, 110, pb.c("blue", 3))
        cv.hline(ax0, ax1, 106, pb.c("blue", 5))
        cv.hline(ax0, ax1, 110, pb.c("navy", 1))
        for rx in range(ax0 + 3, ax1 - 7, 4):
            cv.vline(rx, 107, 109, pb.c("blue", 2))
        # Stainless chiller louver box at outer corner
        cx0 = ax0 + 1 if side_idx == 0 else ax1 - 6
        cv.rect(cx0, 107, cx0 + 5, 109, pb.c("steel", 4))
        cv.hline(cx0 + 1, cx0 + 4, 108, pb.c("kuro", 1))

    cv.hline(3, 31, 111, pb.c("kuro", 1))
    cv.hline(48, 75, 111, pb.c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 4. mc-bld-kr-oceancafe.png (80x96, 5x6, door dx=2, door_w=1 -> x=32..47)
#    광안 루프탑 바다카페 (Oceanfront Rooftop Cafe, cool coastal blues & whites)
# ---------------------------------------------------------------------------
def build_oceancafe(pb: PaletteBank) -> Canvas:
    w, h = 80, 96
    cv = Canvas(w, h)

    # Symmetric facade x=3..76 (center=39.5, matching door x=32..47), return wall x=77..78
    draw_side_return(cv, pb, 77, 7, 94, "kuro", 2, 1)

    # --- 1) 3/4 Slate-Plank Rooftop Terrace (y=1..26, x=3..76) ---
    cv.frame(3, 4, 76, 26, pb.c("kuro", 0))
    cv.vline(4, 5, 25, pb.c("white", 6))
    cv.vline(75, 5, 25, pb.c("coolwhite", 3))
    cv.hline(5, 74, 5, pb.c("white", 6))

    # Slate-plank terrace deck (x=5..74, y=6..24)
    for y in range(6, 25):
        for x in range(5, 75):
            if (y - 6) % 3 == 0:
                col = pb.c("kawara", 2)
            else:
                stag = 6 if ((y - 6) // 3) % 2 else 0
                if (x + stag) % 12 == 0:
                    col = pb.c("ibushi", 2)
                else:
                    hv = h2(x, y, 29)
                    col = pb.c("kawara", 4 if hv < 45 else 3) if hv < 78 else pb.c("ibushi", 4)
            cv.set(x, y, col)

    # Rooftop stair penthouse (`옥탑`) on left (x=5..21, y=1..16)
    cv.rect(22, 5, 25, 17, pb.c("kawara", 1))  # cast shadow
    cv.frame(5, 1, 21, 3, pb.c("kuro", 0))
    cv.hline(6, 20, 2, pb.c("white", 6))
    cv.frame(6, 4, 20, 16, pb.c("kuro", 0))
    cv.rect(7, 5, 19, 15, pb.c("coolwhite", 5))
    cv.hline(7, 19, 5, pb.c("blue", 4))
    # Penthouse glass door (x=11..16, y=7..15)
    cv.frame(11, 7, 16, 15, pb.c("navy", 1))
    cv.rect(12, 8, 15, 14, pb.c("glass", 3))
    cv.set(13, 9, pb.c("glass", 6))
    cv.set(15, 11, pb.c("white", 6))

    # Rooftop string-light poles & cool-white LED festoon bulbs
    for px in (26, 50, 73):
        cv.vline(px, 2, 14, pb.c("kuro", 1))
        cv.set(px, 2, pb.c("steel", 5))
    for lx in range(27, 73):
        sag = 1 if (lx % 24) in range(6, 19) else 0
        cv.set(lx, 4 + sag, pb.c("kuro", 2))
        if lx % 5 == 0:
            cv.set(lx, 5 + sag, pb.c("white", 6))
            cv.set(lx, 6 + sag, pb.c("glass", 6))

    # 2 Sculpted Octagonal Cobalt-and-White Parasols + White Cafe Tables & Chairs
    parasol_rows = (
        "......WWWWWW......",
        "...bbWWWWWWWWbb...",
        ".bbbbWWWWWWWWbbbb.",
        "bbbbbbWWWWWWbbbbbb",
        "bbbbbbbWWWWbbbbbbb",
        ".b.b.b.W..W.b.b.b.",
    )
    for px0 in (27, 52):
        # Shadow + white table & 2 coastal chairs underneath (y=14..20)
        cv.rect(px0 + 2, 17, px0 + 15, 20, pb.c("kawara", 1))
        cv.vline(px0 + 8, 13, 19, pb.c("steel", 3))
        cv.vline(px0 + 9, 13, 19, pb.c("kuro", 1))
        # Left & right patio chairs
        cv.rect(px0 + 2, 15, px0 + 4, 19, pb.c("blue", 3))
        cv.hline(px0 + 2, px0 + 4, 15, pb.c("white", 6))
        cv.rect(px0 + 13, 15, px0 + 15, 19, pb.c("blue", 3))
        cv.hline(px0 + 13, px0 + 15, 15, pb.c("white", 6))
        # White cafe tabletop + cyan iced ade glasses
        cv.rect(px0 + 5, 16, px0 + 12, 17, pb.c("white", 6))
        cv.hline(px0 + 5, px0 + 12, 18, pb.c("coolwhite", 3))
        cv.set(px0 + 7, 15, pb.c("glass", 6))
        cv.set(px0 + 10, 15, pb.c("teal", 4))

        # Octagonal cobalt/white parasol canopy (y=8..13)
        draw_bitmap(
            cv, px0, 8, parasol_rows,
            {"W": pb.c("white", 6), "b": pb.c("blue", 4)},
        )
        cv.hline(px0 + 6, px0 + 11, 8, pb.c("coolwhite", 5))
        cv.hline(px0 + 1, px0 + 5, 11, pb.c("blue", 3))
        cv.hline(px0 + 12, px0 + 16, 11, pb.c("blue", 2))

    # Front glass windbreak railing (y=21..25) + flanking potted coastal greenery
    for rx in range(5, 75):
        if (rx - 5) % 14 == 0:
            cv.vline(rx, 21, 24, pb.c("steel", 4))
        else:
            cv.set(rx, 21, pb.c("white", 6))
            cv.set(rx, 22, pb.c("glass", 6) if (rx % 5 == 0) else pb.c("glass", 5))
            cv.set(rx, 23, pb.c("glass", 4))
            cv.set(rx, 24, pb.c("teal", 3))

    # Potted greenery planters on rooftop corners (x=6..18 and x=62..73)
    for gx0, gx1 in ((6, 18), (62, 73)):
        draw_coastal_shrub(cv, pb, gx0, 18, gx1 - gx0 + 1, 5, bloom_col=pb.c("white", 6))
        cv.rect(gx0, 23, gx1, 24, pb.c("coolwhite", 4))
        cv.hline(gx0, gx1, 24, pb.c("tile", 3))
    cv.hline(4, 75, 25, pb.c("white", 6))
    cv.hline(3, 76, 26, pb.c("kuro", 0))

    # --- 2) White-Concrete & Marine-Blue Architectural Frame + 2F Ocean-View Windows (y=27..55) ---
    cv.hline(2, 77, 27, pb.c("white", 6))
    cv.hline(2, 77, 28, pb.c("blue", 4))
    cv.hline(3, 76, 29, pb.c("tile", 1))

    for y in range(30, 56):
        for x in range(3, 77):
            if x in (3, 76):
                cv.set(x, y, pb.c("kuro", 0))
            elif x in (4, 5, 74, 75):
                # Marine-blue outer architectural frame columns
                cv.set(x, y, pb.c("blue", 3 if (y % 5 != 0) else 2))
            elif (y - 30) % 6 == 0:
                cv.set(x, y, pb.c("coolwhite", 3))
            else:
                cv.set(x, y, pb.c("white", 6 if h2(x, y, 19) < 48 else 5))

    # 3 Floor-to-Ceiling Folding Ocean-View Glass Windows (y=31..53)
    cafe_bays = ((8, 25), (30, 49), (54, 71))
    for bi, (wx0, wx1) in enumerate(cafe_bays):
        cv.frame(wx0, 31, wx1, 53, pb.c("navy", 1))
        cv.hline(wx0, wx1, 31, pb.c("blue", 3))
        cv.hline(wx0 - 1, wx1 + 1, 54, pb.c("white", 6))
        cv.hline(wx0, wx1, 55, pb.c("coolwhite", 3))

        for wy in range(32, 53):
            for wx in range(wx0 + 1, wx1):
                d = (wx - wx0) + (wy - 32)
                if d in (5, 6, 16):
                    col = pb.c("glass", 6)
                elif wy <= 38:
                    col = pb.c("blue", 4 if d < 10 else 3)
                elif wy <= 46:
                    col = pb.c("glass", 3 if wy < 43 else 2)
                else:
                    col = pb.c("navy", 1)
                cv.set(wx, wy, col)

        # Coastal dome pendant lights hanging inside 2F
        for lx in (wx0 + 5, wx1 - 5):
            cv.vline(lx, 32, 34, pb.c("steel", 4))
            cv.hline(lx - 1, lx + 1, 35, pb.c("blue", 5))
            cv.hline(lx - 1, lx + 1, 36, pb.c("white", 6))
            cv.set(lx, 37, pb.c("glass", 6))

        if bi == 0:
            # Gleaming chrome espresso machine + cup stack on 2F bar
            cv.hline(wx0 + 2, wx1 - 2, 47, pb.c("coolwhite", 4))
            cv.rect(wx0 + 4, 42, wx0 + 10, 46, pb.c("steel", 5))
            cv.hline(wx0 + 4, wx0 + 10, 42, pb.c("white", 6))
            cv.rect(wx0 + 5, 44, wx0 + 8, 45, pb.c("kuro", 1))
            cv.set(wx0 + 9, 43, pb.c("red", 4))
            cv.rect(wx0 + 12, 44, wx0 + 13, 46, pb.c("white", 6))
        else:
            # Ocean-view counter bar + iced drinks + blue/silver bar stools
            cv.hline(wx0 + 2, wx1 - 2, 46, pb.c("white", 6))
            cv.hline(wx0 + 2, wx1 - 2, 47, pb.c("coolwhite", 3))
            for sx in range(wx0 + 4, wx1 - 3, 5):
                cv.set(sx, 45, pb.c("glass", 6))
                cv.hline(sx - 1, sx + 1, 49, pb.c("blue", 4))
                cv.vline(sx, 50, 52, pb.c("steel", 4))

        # Folding window mullions
        mid_x = (wx0 + wx1) // 2
        cv.vline(mid_x - 3, 32, 52, pb.c("navy", 1))
        cv.vline(mid_x + 3, 32, 52, pb.c("navy", 1))
        cv.hline(wx0 + 1, wx1 - 1, 39, pb.c("blue", 2))

    # --- 3) Ocean-Blue Fascia (`바다카페` + Coffee-Cup/Wave Icon, y=55..70) & Awning (y=71..76) ---
    draw_fascia_with_emblem(
        cv, pb, 3, 55, 76, 70, "바다카페", 23, 73,
        bg_ramp="navy", bg_idx=2, accent_ramp="blue", trim_col=pb.c("blue", 4),
    )
    # Left coffee-cup + ocean wave icon (x=7..20, y=59..66)
    cup_wave = (
        "...c..c......",
        "..c..c.......",
        ".WWWWWWWW....",
        ".WssssssWW...",
        ".WssssssW.W..",
        "..WWWWWWWW...",
        ".cccc..cccc..",
        "CCCCCCCCCCCCC",
    )
    draw_bitmap(
        cv, 7, 59, cup_wave,
        {
            "W": pb.c("white", 6),
            "s": pb.c("coolwhite", 4),
            "c": pb.c("glass", 6),
            "C": pb.c("teal", 4),
        },
    )

    # Striped marine awning (y=71..76)
    draw_striped_awning(cv, pb, 2, 71, 77, 76, stripe_w=5, dark_ramp="blue", dark_hi=4, dark_mid=3, dark_lo=1)

    # --- 4) 1F Streetfront: Center Cafe Door (x=32..47), Left Barista Window, Right Takeaway + Menu + Planter ---
    for y in range(77, 95):
        for x in range(3, 77):
            if x in (3, 76):
                cv.set(x, y, pb.c("kuro", 0))
            elif y >= 91:
                cv.set(x, y, pb.c("tile", 3 if (x + y) % 3 else 2))
            else:
                cv.set(x, y, pb.c("coolwhite", 5 if h2(x, y, 11) < 55 else 4))

    # Center Cafe Door (strictly x=32..47, dx=2, door_w=1)
    cv.frame(32, 77, 47, 94, pb.c("kuro", 0))
    cv.frame(33, 78, 46, 93, pb.c("blue", 3))
    cv.frame(34, 79, 45, 92, pb.c("white", 6))
    for dy in range(80, 92):
        for dx in range(35, 45):
            if (dx + dy) % 7 in (0, 1):
                col = pb.c("glass", 6)
            elif dy <= 84:
                col = pb.c("glass", 4)
            else:
                col = pb.c("glass", 2)
            cv.set(dx, dy, col)
    # Coastal wave door plaque (zero Latin letters!) + pull handle + slate welcome step
    cv.rect(38, 82, 41, 84, pb.c("white", 6))
    cv.hline(38, 41, 83, pb.c("teal", 4))
    cv.vline(43, 84, 88, pb.c("steel", 6))
    cv.rect(32, 93, 47, 95, pb.c("kawara", 3))
    cv.hline(33, 46, 93, pb.c("white", 6))
    cv.hline(32, 47, 95, pb.c("kuro", 1))

    # Left Barista Bar Window (x=6..29, y=78..90)
    cv.frame(6, 78, 29, 90, pb.c("navy", 1))
    cv.frame(7, 79, 28, 89, pb.c("white", 6))
    for wy in range(80, 89):
        for wx in range(8, 28):
            col = pb.c("glass", 5) if (wx + wy) % 8 == 0 else pb.c("glass", 2 if wy < 85 else 1)
            cv.set(wx, wy, col)
    # Barista counter, pour-over drip stand & berry cake showcase inside left window
    cv.hline(8, 27, 86, pb.c("white", 5))
    cv.rect(9, 82, 13, 85, pb.c("steel", 5))
    cv.set(11, 81, pb.c("kuro", 1))
    cv.frame(17, 83, 26, 86, pb.c("glass", 6))
    cv.set(19, 85, pb.c("pink", 4))
    cv.set(20, 85, pb.c("white", 6))
    cv.set(23, 85, pb.c("red", 4))
    cv.set(24, 85, pb.c("white", 6))
    cv.hline(6, 29, 90, pb.c("coolwhite", 4))

    # Right Takeaway Window (x=50..71, y=78..87)
    cv.frame(50, 78, 71, 87, pb.c("navy", 1))
    for wy in range(79, 86):
        for wx in range(51, 71):
            col = pb.c("steel", 4) if wx == 61 else pb.c("glass", 5 if (wx + wy) % 7 == 0 else 3)
            cv.set(wx, wy, col)
    # Stainless takeaway counter ledge + 2 iced coffee cups
    cv.hline(49, 72, 87, pb.c("white", 6))
    cv.hline(50, 71, 88, pb.c("steel", 3))
    cv.rect(55, 84, 56, 86, pb.c("glass", 6))
    cv.set(55, 83, pb.c("blue", 4))
    cv.rect(58, 84, 59, 86, pb.c("white", 6))

    # A-frame chalkboard menu board (x=50..57, y=87..94)
    cv.rect(50, 87, 57, 94, pb.c("ibushi", 4))
    cv.frame(50, 87, 57, 94, pb.c("kuro", 1))
    cv.rect(51, 88, 56, 93, pb.c("navy", 0))
    cv.hline(52, 55, 89, pb.c("white", 6))
    cv.hline(52, 54, 91, pb.c("glass", 6))
    cv.set(55, 92, pb.c("teal", 4))

    # Coastal planter box on right (x=60..74, y=85..94)
    draw_coastal_shrub(cv, pb, 60, 84, 15, 6, bloom_col=pb.c("blue", 5))
    cv.rect(60, 90, 74, 94, pb.c("white", 5))
    cv.frame(60, 90, 74, 94, pb.c("tile", 3))
    cv.hline(61, 73, 91, pb.c("blue", 4))

    cv.hline(3, 31, 95, pb.c("kuro", 1))
    cv.hline(48, 76, 95, pb.c("kuro", 1))
    return cv


# ---------------------------------------------------------------------------
# 5. mc-bld-kr-driedfish.png (64x80, 4x5, door dx=1, door_w=2 -> x=16..47)
#    남포 건어물점 (Harbor Dried-Seafood & Tackle Merchant)
# ---------------------------------------------------------------------------
def build_driedfish(pb: PaletteBank) -> Canvas:
    w, h = 64, 80
    cv = Canvas(w, h)

    # Right-side 3/4 return shadow wall
    draw_side_return(cv, pb, 61, 6, 78, "kuro", 2, 1)

    # --- 1) 3/4 Slate Roof (y=2..21, x=2..60) with Angled Mesh Seafood-Drying Rack + AC ---
    cv.frame(2, 2, 60, 21, pb.c("kuro", 0))
    cv.hline(3, 59, 3, pb.c("coolwhite", 5))
    cv.vline(3, 3, 19, pb.c("ibushi", 5))
    cv.vline(59, 3, 19, pb.c("ibushi", 3))
    cv.hline(4, 58, 4, pb.c("kawara", 1))
    cv.vline(4, 4, 18, pb.c("kawara", 1))
    for y in range(5, 19):
        for x in range(5, 59):
            if (x - 5) % 9 == 0 or (y - 5) % 5 == 0:
                col = pb.c("ibushi", 2)
            else:
                col = pb.c("ibushi", 4 if h2(x, y, 37) < 42 else 3)
            cv.set(x, y, col)
    cv.hline(3, 59, 19, pb.c("coolwhite", 5))
    cv.hline(3, 59, 20, pb.c("ibushi", 3))
    cv.hline(2, 60, 21, pb.c("kuro", 0))

    # Angled mesh seafood-drying rack (`발`, x=6..40, y=4..18)
    cv.rect(8, 15, 41, 18, pb.c("kawara", 1))  # rack shadow on roof
    cv.frame(6, 5, 40, 16, pb.c("steel", 2))
    cv.hline(6, 40, 5, pb.c("coolwhite", 4))
    # Support legs at front
    cv.vline(8, 16, 18, pb.c("darkwood", 3))
    cv.vline(22, 16, 18, pb.c("darkwood", 3))
    cv.vline(38, 16, 18, pb.c("darkwood", 3))
    # Blue/slate mesh net interior
    for ry in range(6, 16):
        for rx in range(7, 40):
            cv.set(rx, ry, pb.c("blue", 2) if (rx + ry) % 2 == 0 else pb.c("tile", 2))
    cv.vline(22, 6, 15, pb.c("steel", 3))
    # Left mesh section (x=8..20): 3 neat rows of glinting silver anchovies (`멸치`)
    for ay in (7, 10, 13):
        for ax in range(8, 20, 3):
            cv.set(ax, ay, pb.c("white", 6))
            cv.set(ax + 1, ay, pb.c("steel", 5))
            cv.set(ax, ay + 1, pb.c("blue", 4))
    # Right mesh section (x=24..38): 4 distinct pale dried squid silhouettes drying in sun
    for sx in (24, 28, 32, 36):
        cv.set(sx + 1, 7, pb.c("pink", 4))       # triangular fin apex
        cv.hline(sx, sx + 2, 8, pb.c("pink", 5))
        cv.rect(sx, 9, sx + 2, 12, pb.c("white", 5))
        cv.set(sx + 1, 10, pb.c("coolwhite", 4))
        cv.set(sx, 13, pb.c("coolwhite", 3))     # tentacles
        cv.set(sx + 2, 13, pb.c("white", 5))

    # Rooftop AC condenser unit on right (x=43..56, y=6..15)
    draw_ac_unit(cv, pb, 43, 6, pb.c("kawara", 1))

    # --- 2) Weathered Granite-Grey Shophouse Clerestory (y=22..28) ---
    for y in range(22, 29):
        for x in range(2, 61):
            if x in (2, 60):
                cv.set(x, y, pb.c("kuro", 0))
            elif y == 22:
                cv.set(x, y, pb.c("pavement", 5))
            else:
                stag = 5 if (y // 3) % 2 else 0
                if (x + stag) % 10 == 0 or y == 25:
                    cv.set(x, y, pb.c("pavement", 2))
                else:
                    cv.set(x, y, pb.c("pavement", 4 if h2(x, y, 43) < 50 else 3))

    # Upper storage transom windows (x=6..27 and x=35..56, y=23..27)
    for wx0, wx1 in ((6, 27), (35, 56)):
        cv.frame(wx0, 23, wx1, 26, pb.c("kuro", 1))
        for wx in range(wx0 + 1, wx1):
            for wy in range(24, 26):
                col = pb.c("steel", 3) if wx == (wx0 + wx1) // 2 else pb.c("glass", 4 if (wx + wy) % 5 == 0 else 2)
                cv.set(wx, wy, col)
        # Visible stacked storage cartons inside transom
        cv.hline(wx0 + 2, wx0 + 6, 25, pb.c("coolwhite", 4))
        cv.hline(wx1 - 6, wx1 - 2, 25, pb.c("blue", 4))

    # --- 3) Deep-Navy Fascia (`건어물점`, y=29..42) & Striped Market Awning (y=43..48) ---
    draw_fascia_with_emblem(
        cv, pb, 2, 28, 60, 43, "건어물점", 15, 57,
        bg_ramp="navy", bg_idx=1, accent_ramp="blue", trim_col=pb.c("steel", 5),
    )
    # Left miniature dried-squid emblem on signboard (x=6..12, y=31..40)
    squid_icon = (
        "...W...",
        "..WWW..",
        ".WWpWW.",
        "..WWW..",
        "..WsW..",
        "..WsW..",
        "..WWW..",
        ".W.W.W.",
        "W..W..W",
    )
    draw_bitmap(
        cv, 6, 31, squid_icon,
        {"W": pb.c("white", 6), "s": pb.c("coolwhite", 4), "p": pb.c("pink", 4)},
    )

    # Navy/white striped market awning (y=44..49)
    draw_striped_awning(cv, pb, 1, 44, 61, 49, stripe_w=4, dark_ramp="navy", dark_hi=3, dark_mid=2, dark_lo=1)

    # --- 4) Rich 1F Harbor Merchant Display (y=50..79, entrance strictly x=16..47) ---
    cv.rect(2, 50, 60, 79, pb.c("pavement", 2))
    cv.vline(2, 50, 79, pb.c("kuro", 0))
    cv.vline(60, 50, 79, pb.c("kuro", 0))

    # Central Sliding Glass Entrance (strictly dx=1, door_w=2 -> x=16..47; glass opening x=17..45)
    cv.frame(16, 50, 47, 77, pb.c("kuro", 0))
    cv.vline(17, 50, 76, pb.c("steel", 5))
    cv.vline(45, 50, 76, pb.c("steel", 5))
    cv.vline(46, 50, 76, pb.c("steel", 3))
    cv.hline(17, 45, 50, pb.c("steel", 5))

    # Bright merchant shop interior (x=18..44, y=51..76)
    cv.rect(18, 51, 44, 67, pb.c("navy", 0))
    cv.rect(18, 68, 44, 76, pb.c("pavement", 3))
    # Overhead cool fluorescent tube light
    cv.hline(25, 37, 52, pb.c("white", 6))
    cv.hline(26, 36, 53, pb.c("glass", 6))
    # Interior shelves of dried laver (`김`) & kelp packs + counter scale
    for sy in (56, 60):
        cv.hline(24, 38, sy + 2, pb.c("steel", 3))
        cv.rect(25, sy, 28, sy + 1, pb.c("midori", 2))
        cv.rect(30, sy, 33, sy + 1, pb.c("blue", 4))
        cv.rect(35, sy, 37, sy + 1, pb.c("coolwhite", 5))
    cv.rect(26, 65, 36, 70, pb.c("blue", 2))
    cv.hline(26, 36, 65, pb.c("white", 5))
    cv.rect(29, 63, 32, 64, pb.c("steel", 6))  # merchant scale

    # Sliding glass door panels at x=18..24 and x=38..44 (leaving open center doorway x=25..37)
    for gx0, gx1 in ((18, 24), (38, 44)):
        cv.frame(gx0, 51, gx1, 76, pb.c("steel", 4))
        for gy in range(52, 76):
            for gx in range(gx0 + 1, gx1):
                col = pb.c("glass", 6) if (gx + gy) % 7 in (0, 1) else pb.c("glass", 3 if gy < 63 else 2)
                cv.set(gx, gy, col)
        cv.vline(gx1 - 1 if gx0 == 18 else gx0 + 1, 61, 65, pb.c("white", 6))

    # Entrance stone threshold & mat (x=16..47, y=77..79)
    cv.rect(16, 77, 47, 79, pb.c("pavement", 4))
    cv.hline(17, 46, 77, pb.c("coolwhite", 4))
    cv.hline(23, 40, 78, pb.c("navy", 2))
    cv.hline(16, 47, 79, pb.c("kuro", 1))

    # --- Left Merchant Rack (x=4..16, y=50..78): Dried Squid Garlands + Anchovy Bins + Cartons ---
    cv.hline(4, 16, 50, pb.c("steel", 4))
    # 3 hanging dried squid garlands (`오징어 축`, x=4..16, y=51..62)
    for sx in (4, 8, 12):
        # Triangular fin hood + pale mantle + tiny pink/aka dry-cured tint + tentacles
        cv.set(sx + 2, 51, pb.c("steel", 5))
        cv.hline(sx + 1, sx + 3, 52, pb.c("pink", 4))
        cv.hline(sx, sx + 4, 53, pb.c("aka", 5) if sx == 8 else pb.c("pink", 5))
        cv.rect(sx + 1, 54, sx + 3, 58, pb.c("white", 5))
        cv.vline(sx + 2, 54, 58, pb.c("coolwhite", 4))
        cv.set(sx + 1, 59, pb.c("coolwhite", 4))
        cv.set(sx + 2, 60, pb.c("white", 5))
        cv.set(sx + 3, 59, pb.c("coolwhite", 3))
        cv.set(sx + 1, 61, pb.c("coolwhite", 3))
        cv.set(sx + 3, 61, pb.c("white", 5))

    # Tilted silver anchovy & dried shrimp display bins (x=4..15, y=63..71)
    for bx0, bx1, is_shrimp in ((4, 9, False), (10, 15, True)):
        cv.frame(bx0, 63, bx1, 70, pb.c("blue", 3))
        for by in range(64, 70):
            for bx in range(bx0 + 1, bx1):
                if is_shrimp:
                    col = pb.c("pink", 4 if (bx + by) % 2 == 0 else 5)
                else:
                    col = pb.c("white", 6) if (bx + by) % 3 == 0 else pb.c("steel", 5 if (bx + by) % 2 else 4)
                cv.set(bx, by, col)
        # Tiny white price card stuck in bin
        cv.rect(bx0 + 1, 62, bx0 + 3, 63, pb.c("white", 6))
        cv.set(bx0 + 2, 63, pb.c("blue", 3))

    # Blue-taped shipping cartons at left base (x=4..15, y=71..78)
    cv.rect(4, 71, 15, 78, pb.c("coolwhite", 4))
    cv.frame(4, 71, 15, 78, pb.c("pavement", 2))
    cv.vline(10, 71, 78, pb.c("pavement", 2))
    cv.hline(5, 9, 74, pb.c("blue", 4))
    cv.vline(7, 72, 77, pb.c("blue", 4))
    cv.hline(11, 14, 74, pb.c("blue", 3))

    # --- Right Merchant Rack (x=46..59, y=50..78): Dark Kelp + Squid + Anchovy Bins + Tackle ---
    cv.hline(46, 59, 50, pb.c("steel", 4))
    # Hanging dark kelp fronds (`다시마/미역`, x=46..52, y=51..62)
    for kx in (47, 50):
        cv.set(kx + 1, 51, pb.c("blue", 4))  # binding cord
        for ky in range(52, 62):
            wob = (ky % 3) - 1
            cv.set(kx + max(0, wob), ky, pb.c("kuro", 1))
            cv.set(kx + 1, ky, pb.c("midori", 2 if ky % 2 == 0 else 1))
            cv.set(kx + 2, ky, pb.c("midori", 3 if ky < 57 else 1))
    # Hanging pale dried squid / pollack garland on outer right (x=54..58, y=51..61)
    cv.set(56, 51, pb.c("steel", 5))
    cv.hline(55, 57, 52, pb.c("pink", 4))
    cv.hline(54, 58, 53, pb.c("aka", 5))
    cv.rect(55, 54, 57, 58, pb.c("white", 5))
    cv.vline(56, 54, 58, pb.c("coolwhite", 4))
    cv.set(55, 59, pb.c("coolwhite", 4))
    cv.set(57, 59, pb.c("white", 5))
    cv.set(56, 60, pb.c("coolwhite", 3))

    # Silver anchovy bin + black laver (`김`) bundle stack (x=47..58, y=63..70)
    cv.frame(47, 63, 52, 70, pb.c("blue", 3))
    for by in range(64, 70):
        for bx in range(48, 52):
            cv.set(bx, by, pb.c("white", 6) if (bx + by) % 3 == 0 else pb.c("steel", 5))
    cv.rect(48, 62, 50, 63, pb.c("white", 6))
    # Bundled dark seaweed laver (`김 톳`) wrapped in blue band (x=53..58, y=63..70)
    cv.rect(53, 63, 58, 70, pb.c("kuro", 1))
    cv.hline(53, 58, 65, pb.c("midori", 2))
    cv.hline(53, 58, 67, pb.c("blue", 4))

    # Stacked styrofoam & shipping cartons with blue tape + tackle float (x=47..59, y=71..78)
    cv.rect(47, 71, 58, 78, pb.c("white", 5))
    cv.frame(47, 71, 58, 78, pb.c("coolwhite", 2))
    cv.hline(47, 58, 74, pb.c("coolwhite", 2))
    cv.hline(48, 57, 72, pb.c("blue", 4))
    cv.hline(48, 57, 76, pb.c("blue", 4))
    # Harbor fishing tackle buoy accent on right post (x=57..59, y=58..61)
    cv.rect(58, 58, 59, 60, pb.c("red", 4))
    cv.hline(58, 59, 59, pb.c("white", 6))

    cv.hline(2, 15, 79, pb.c("kuro", 1))
    cv.hline(48, 60, 79, pb.c("kuro", 1))
    return cv


def main() -> None:
    specs = (
        ("mc-bld-kr-fishmarket.png", build_fishmarket, 38),
        ("mc-bld-kr-ferryterm.png", build_ferryterm, 38),
        ("mc-bld-kr-hoehouse.png", build_hoehouse, 38),
        ("mc-bld-kr-oceancafe.png", build_oceancafe, 36),
        ("mc-bld-kr-driedfish.png", build_driedfish, 36),
    )
    for fname, builder, min_colors in specs:
        cv = builder(PB)
        rep = save_and_verify(cv.img, fname, max_bias=0.0)
        bias, wy_pct = color_temp_stats(cv.img)
        assert wy_pct <= 2.5, f"{fname}: warmY={wy_pct:.2f}% exceeds 2.5% limit"
        assert rep.unique_colors >= min_colors, (
            f"{fname}: unique_colors={rep.unique_colors} < target {min_colors}"
        )


if __name__ == "__main__":
    main()
