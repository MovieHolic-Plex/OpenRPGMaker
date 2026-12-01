#!/usr/bin/env python3
"""Floor-180 Phase-1 Worker A03 — sengoku-edo Props & Interiors (18 pieces).

Authors 18 authentic 3/4 top-down Sengoku / Edo-period interior structures,
furniture, armory racks, and outdoor props strictly locked to `fable-city.json`
(zero pure black, binary alpha 0/255, crisp `c("ink", 0)` silhouette contours,
top-left lighting, clear 3/4 top + front planes, opaque contact shadows).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _pal import Canvas, TRANSPARENT, c, verify_and_publish  # noqa: E402


# ---------------------------------------------------------------------------
# Shared Pixel-Art Sculpting Primitives
# ---------------------------------------------------------------------------

INK = c("ink", 0)
INK_MID = c("ink", 1)
SHADOW = c("asphalt", 0)


def line_px(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    col: tuple[int, int, int, int],
) -> None:
    """Integer Bresenham line."""
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        cv.px(x, y, col)
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy


def oval_shadow(cv: Canvas, cx: float, cy: float, rx: float, ry: float) -> None:
    """Opaque bottom-right elliptical ground contact shadow on transparent pixels."""
    for y in range(max(0, int(cy - ry - 1)), min(cv.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(cv.w, int(cx + rx + 2))):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if cv.get(x, y)[3] == 0:
                    cv.px(x, y, SHADOW)


def ellipse_outlined(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    fill_col: tuple[int, int, int, int],
    hi_col: tuple[int, int, int, int] | None = None,
    sh_col: tuple[int, int, int, int] | None = None,
    border_col: tuple[int, int, int, int] = INK,
) -> None:
    """Draw a 3/4 ellipse with crisp border and top-left / bottom-right shading."""
    if rx <= 0 or ry <= 0:
        return
    irx = max(0.4, rx - 1.0)
    iry = max(0.4, ry - 1.0)
    for y in range(max(0, int(cy - ry - 2)), min(cv.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 2)), min(cv.w, int(cx + rx + 3))):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d_out <= 1.0:
                d_in = ((x - cx) / irx) ** 2 + ((y - cy) / iry) ** 2
                if d_in >= 1.0:
                    cv.px(x, y, border_col)
                else:
                    bias = (x - cx) / max(1.0, rx) + (y - cy) / max(1.0, ry)
                    if hi_col is not None and bias < -0.35:
                        cv.px(x, y, hi_col)
                    elif sh_col is not None and bias > 0.40:
                        cv.px(x, y, sh_col)
                    else:
                        cv.px(x, y, fill_col)


def seal_silhouette(cv: Canvas, skip_rect: tuple[int, int, int, int] | None = None) -> None:
    """Ensure outer silhouette pixels bordering transparency have crisp dark ink edge."""
    to_ink: list[tuple[int, int]] = []
    for y in range(cv.h):
        for x in range(cv.w):
            if skip_rect and skip_rect[0] <= x < skip_rect[2] and skip_rect[1] <= y < skip_rect[3]:
                continue
            r, g, b, a = cv.get(x, y)
            if a == 0:
                continue
            # Keep intentional contact shadow untouched
            if (r, g, b, a) == SHADOW:
                continue
            # If already dark contour, keep material dark tone
            if r + g + b <= 145:
                continue
            touches_air = (
                x == 0
                or y == 0
                or x == cv.w - 1
                or y == cv.h - 1
                or cv.get(x - 1, y)[3] == 0
                or cv.get(x + 1, y)[3] == 0
                or cv.get(x, y - 1)[3] == 0
                or cv.get(x, y + 1)[3] == 0
            )
            if touches_air:
                to_ink.append((x, y))
    for x, y in to_ink:
        cv.px(x, y, INK)


def wood_plank_fill(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    ramp: str = "cedar",
    base_i: int = 3,
    vertical: bool = True,
    plank_step: int = 4,
) -> None:
    """Fill a region with textured Japanese timber planks."""
    for y in range(y0, y1):
        for x in range(x0, x1):
            if vertical:
                k = (x - x0) % plank_step
                idx_p = (x - x0) // plank_step
                if k == 0:
                    col = c(ramp, max(0, base_i - 2))
                elif k == 1 and (y + idx_p * 3) % 5 != 0:
                    col = c(ramp, min(len(c_ramp_check(ramp)) - 1, base_i + 1))
                else:
                    grain = -1 if ((y + idx_p * 5) % 7 == 0) else 0
                    col = c(ramp, max(0, base_i + grain))
            else:
                k = (y - y0) % plank_step
                idx_p = (y - y0) // plank_step
                if k == plank_step - 1:
                    col = c(ramp, max(0, base_i - 2))
                elif k == 0 and (x + idx_p * 3) % 6 != 0:
                    col = c(ramp, min(len(c_ramp_check(ramp)) - 1, base_i + 1))
                else:
                    grain = -1 if ((x + idx_p * 7) % 9 == 0) else 0
                    col = c(ramp, max(0, base_i + grain))
            cv.px(x, y, col)


def c_ramp_check(ramp: str) -> list[int]:
    # All ramps in fable-city.json have 6..8 entries; probe safely via c()
    out = []
    prev = None
    for i in range(10):
        val = c(ramp, i)
        if val == prev:
            break
        out.append(i)
        prev = val
    return out


# ---------------------------------------------------------------------------
# 1. se-f18-in-shoji-wall-bay (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------

def build_shoji_wall_bay() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 3/4 Top lintel beam (kamoi + nageshi top plane y=2..9)
    cv.outline_box(1, 2, 63, 9, c("cedar", 4), INK, hi=c("cedar", 6), sh=c("cedar", 2))
    # Subtle wood grain along top plane
    for gx in range(5, 59, 7):
        cv.hline(gx, gx + 4, 5, c("cedar", 5))
        cv.px(gx + 2, 6, c("cedar", 3))
    # Left & right structural hashira pillar 3/4 square top caps (protruding 1px forward)
    cv.outline_box(1, 1, 9, 10, c("wood", 5), INK, hi=c("cedar", 6), sh=c("wood", 3))
    cv.outline_box(55, 1, 63, 10, c("wood", 4), INK, hi=c("cedar", 5), sh=c("wood", 2))

    # Front elevation frame (x=1..63, y=9..45)
    cv.rect(1, 9, 63, 45, INK)

    # Left & right sturdy hinoki/cedar hashira pillars (x=2..8, x=56..62)
    for px0, lit_shift in ((2, 1), (56, 0)):
        for y in range(10, 44):
            cv.px(px0, y, c("wood", 4 + lit_shift))
            cv.px(px0 + 1, y, c("cedar", 4 + lit_shift))
            cv.px(px0 + 2, y, c("cedar", 3 + lit_shift))
            cv.px(px0 + 3, y, c("wood", 3 + lit_shift))
            cv.px(px0 + 4, y, c("wood", 2 + lit_shift))
            cv.px(px0 + 5, y, c("darkwood", 2))
            if y % 9 == 4:
                cv.px(px0 + 2, y, c("wood", 3))

    # Upper ranma (carved wooden transom lattice) frieze y=10..15, x=9..55
    cv.rect(9, 10, 55, 15, c("cream", 3))
    cv.hline(9, 55, 10, c("wood", 1))
    cv.hline(9, 55, 15, c("wood", 4))
    cv.hline(9, 55, 16, INK)
    for rx in range(11, 54, 3):
        cv.vline(rx, 11, 15, c("cedar", 3) if rx % 2 else c("wood", 2))
    # Central mullion post in ranma
    cv.rect(30, 10, 34, 16, c("wood", 3))
    cv.vline(31, 10, 16, c("cedar", 4))

    # Twin sliding shoji panels: Panel L (x=9..31), Panel R (x=32..55), y=17..42
    for panel_idx, (sx0, sx1) in enumerate(((9, 32), (32, 55))):
        # Outer cedar stile of sliding leaf
        cv.rect(sx0, 17, sx1, 34, c("cedar", 3))
        # White translucent washi paper field (y=18..33)
        px_a, px_b = sx0 + 1, sx1 - 1
        for y in range(18, 33):
            for x in range(px_a, px_b):
                # Top-left bright paper, subtle warm lantern glow in middle, soft cool shade bottom-right
                dist = (x - px_a) + (y - 18)
                if dist < 11:
                    wcol = c("white", 6)
                elif 4 <= (x - px_a) <= 16 and 3 <= (y - 18) <= 10:
                    wcol = c("cream", 6) if (x + y) % 3 else c("white", 6)
                elif dist < 24:
                    wcol = c("white", 5)
                else:
                    wcol = c("white", 4)
                cv.px(x, y, wcol)

        # Fine cedar kumiko lattice bars (3 vertical mullions, 3 horizontal rails)
        span = px_b - px_a
        for k in (1, 2, 3):
            kx = px_a + (span * k) // 4
            cv.vline(kx, 18, 33, c("cedar", 3 if k < 3 else 2))
        for ky in (21, 25, 29):
            cv.hline(px_a, px_b, ky, c("cedar", 3 if ky < 29 else 2))

        # Black lacquer hikite (oval finger pull) near meeting stiles
        hx = sx1 - 4 if panel_idx == 0 else sx0 + 2
        cv.rect(hx, 26, hx + 2, 29, c("kuro", 1))
        cv.px(hx, 26, c("kuro", 3))

        # Dark cedar wainscot base (koshi-ita, y=34..42)
        cv.hline(sx0, sx1, 33, c("wood", 2))
        cv.hline(sx0, sx1, 34, c("cedar", 4))
        wood_plank_fill(cv, sx0 + 1, 35, sx1 - 1, 42, ramp="darkwood", base_i=3, vertical=True, plank_step=4)
        # Subtle warm cedar highlight on upper wainscot
        for wx in range(sx0 + 2, sx1 - 2, 4):
            cv.vline(wx, 35, 38, c("wood", 3))
        cv.hline(sx0, sx1, 42, c("darkwood", 1))

    # Central sliding door overlap shadow seam (x=31..33)
    cv.vline(31, 17, 43, INK)
    cv.vline(32, 17, 43, c("wood", 4))

    # Bottom grooved wooden sill track (shikii, y=42..45)
    cv.rect(2, 43, 62, 45, c("wood", 4))
    cv.hline(8, 56, 43, c("cedar", 5))
    cv.hline(8, 56, 44, c("darkwood", 2))
    cv.hline(1, 63, 45, INK)

    seal_silhouette(cv)
    cv.drop_shadow(3, 46, 64, 48)
    cv.drop_shadow(63, 5, 64, 47)

    return {
        "id": "se-f18-in-shoji-wall-bay",
        "name": "장지문 쇼지 실내 벽면 칸",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "wall", "shoji", "cedar", "hashira"],
        "description": "기둥(하시라)과 흰 창호 격자 장지문, 삼나무 요판이 결합된 4x3 센고쿠·에도 실내 벽면 칸",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 2. se-f18-in-tokonoma-alcove (4x3 = 64x48, structure)
# ---------------------------------------------------------------------------

def build_tokonoma_alcove() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # Top lintel beam (otoshi-gake + ceiling frame, y=2..9)
    cv.outline_box(1, 2, 63, 9, c("wood", 4), INK, hi=c("cedar", 5), sh=c("darkwood", 2))
    # Pillars top caps: left hashira (x=1..8), center natural tokobashira (x=41..47), right hashira (x=56..63)
    cv.outline_box(1, 1, 8, 10, c("wood", 5), INK, hi=c("cedar", 6), sh=c("wood", 3))
    cv.outline_box(41, 1, 47, 10, c("cedar", 4), INK, hi=c("cedar", 6), sh=c("wood", 2))
    cv.outline_box(56, 1, 63, 10, c("wood", 4), INK, hi=c("cedar", 5), sh=c("wood", 2))

    # Main alcove body frame
    cv.rect(1, 9, 63, 45, INK)

    # Left hashira post (x=2..7, y=10..44) & Right hashira post (x=57..62, y=10..44)
    for px0, s in ((2, 1), (57, 0)):
        for y in range(10, 44):
            cv.px(px0, y, c("cedar", 4 + s))
            cv.px(px0 + 1, y, c("cedar", 3 + s))
            cv.px(px0 + 2, y, c("wood", 3 + s))
            cv.px(px0 + 3, y, c("wood", 2 + s))
            cv.px(px0 + 4, y, c("darkwood", 2))

    # Recessed Tokonoma earthen plaster back wall (juraku-kabe, x=8..41, y=10..34)
    for y in range(10, 35):
        for x in range(8, 41):
            if y <= 11 or x <= 9:
                col = c("cream", 1)  # Deep alcove recess shadow
            elif y <= 13 or x <= 11:
                col = c("cream", 2)
            else:
                speck = -1 if ((x * 5 + y * 3) % 13 == 0) else (1 if ((x * 7 + y) % 17 == 0) else 0)
                col = c("cream", max(2, min(4, 3 + speck)))
            cv.px(x, y, col)

    # Hanging ink-wash scroll (kakemono, x=15..27, y=11..32)
    # Hanging silk cord to nail
    cv.px(21, 10, c("yellow", 3))
    line_px(cv, 21, 10, 17, 12, c("straw", 3))
    line_px(cv, 21, 10, 25, 12, c("straw", 3))
    # Top & bottom wooden rollers (jiku) with gold end knobs
    cv.rect(14, 12, 28, 14, c("darkwood", 1))
    cv.px(14, 12, c("yellow", 4))
    cv.px(27, 12, c("yellow", 3))
    cv.rect(14, 31, 28, 33, c("darkwood", 1))
    cv.px(13, 31, c("yellow", 4))
    cv.px(28, 31, c("yellow", 3))
    # Celadon/brocade silk mounting (hyoso)
    cv.outline_box(15, 13, 27, 32, c("midori", 4), INK, hi=c("midori", 5), sh=c("midori", 2))
    # Inner white sumi-e paper (honshi, x=17..25, y=16..29)
    cv.rect(17, 16, 25, 29, c("white", 6))
    cv.vline(24, 16, 29, c("white", 4))
    # Sumi-e mountain peaks, misty pine & red hanko seal
    line_px(cv, 18, 23, 20, 18, c("kuro", 2))
    line_px(cv, 20, 18, 22, 22, c("kuro", 3))
    line_px(cv, 21, 24, 23, 20, c("kuro", 4))
    cv.rect(18, 22, 22, 24, c("kuro", 5))
    cv.hline(18, 24, 25, c("white", 5))  # Mist band
    cv.vline(18, 17, 20, c("kuro", 1))  # Vertical kanji calligraphy strokes
    cv.px(23, 27, c("red", 3))  # Vermilion artist hanko stamp

    # Natural gnarled tokobashira trunk divider post (x=41..46, y=10..42)
    for y in range(10, 42):
        wobble = 1 if (y // 5) % 2 == 0 else 0
        cv.px(41, y, INK)
        cv.px(42, y, c("cedar", 5 - wobble))
        cv.px(43, y, c("cedar", 4))
        cv.px(44, y, c("wood", 3 + wobble))
        cv.px(45, y, c("darkwood", 2))
        cv.px(46, y, INK)

    # Right-side chigaidana (staggered alcove shelves, x=47..57, y=10..36)
    cv.rect(47, 10, 57, 36, c("cream", 2))
    # Upper staggered shelf (x=49..57, y=18..20) + bronze koro incense burner
    cv.rect(49, 18, 57, 20, c("darkwood", 2))
    cv.hline(49, 57, 18, c("floorwood", 4))
    cv.rect(51, 14, 55, 18, c("teal", 2))
    cv.px(52, 14, c("teal", 4))
    cv.px(53, 13, c("yellow", 3))
    # Lower staggered shelf (x=47..54, y=26..28) + red lacquer scroll box
    cv.rect(47, 26, 55, 28, c("darkwood", 2))
    cv.hline(47, 55, 26, c("floorwood", 4))
    cv.outline_box(48, 23, 53, 26, c("red", 3), INK, hi=c("red", 4))
    # Small bottom cabinet (fukurotodana, y=31..38)
    cv.outline_box(47, 31, 57, 38, c("cedar", 3), INK, hi=c("cedar", 4), sh=c("wood", 2))
    cv.vline(52, 32, 37, c("darkwood", 2))

    # Raised polished keyaki dais floor (toko-ita, y=34..45)
    # 3/4 top surface (y=34..40)
    wood_plank_fill(cv, 7, 34, 57, 40, ramp="floorwood", base_i=3, vertical=False, plank_step=3)
    cv.hline(7, 57, 34, c("darkwood", 1))
    # Front lacquered框 (toko-gamachi riser, y=40..45)
    cv.outline_box(2, 40, 62, 45, c("kuro", 1), INK, hi=c("darkwood", 4), sh=c("kuro", 0))
    for kx in (12, 32, 52):
        cv.rect(kx, 42, kx + 2, 43, c("yellow", 3))

    # Ikebana celadon vase + red camellia branch on left of alcove (x=9..15, y=26..38)
    oval_shadow(cv, 12.5, 37.5, 3.5, 1.5)
    # Plum/camellia branch
    line_px(cv, 12, 31, 9, 26, c("darkwood", 1))
    line_px(cv, 12, 31, 15, 27, c("darkwood", 2))
    cv.rect(8, 25, 10, 27, c("red", 4))
    cv.px(8, 25, c("red", 5))
    cv.rect(14, 26, 16, 28, c("red", 3))
    cv.px(11, 28, c("foliage", 4))
    cv.px(13, 29, c("foliage", 3))
    # Vase body
    ellipse_outlined(cv, 12, 35, 3.2, 3.2, c("teal", 3), hi_col=c("teal", 5), sh_col=c("teal", 1))
    cv.rect(11, 31, 14, 33, c("teal", 4))
    cv.hline(10, 15, 31, INK)

    # Pine Bonsai (kuromatsu) in glazed navy tray pot on right-center (x=28..40, y=22..38)
    oval_shadow(cv, 34.5, 37.8, 5.5, 1.8)
    # Shallow rectangular bonsai pot
    cv.outline_box(29, 34, 39, 38, c("navy", 2), INK, hi=c("navy", 4), sh=c("navy", 0))
    cv.hline(30, 38, 34, c("moss", 3))  # Mossy soil top
    # Twisted pine trunk & branches
    line_px(cv, 34, 34, 32, 29, c("wood", 3))
    line_px(cv, 35, 34, 33, 29, c("darkwood", 2))
    line_px(cv, 32, 29, 36, 26, c("wood", 4))
    line_px(cv, 32, 30, 29, 28, c("wood", 3))
    # Three cloud-pruned pine needle pads
    ellipse_outlined(cv, 30, 28, 3.8, 2.2, c("foliage", 3), hi_col=c("foliage", 5), sh_col=c("foliage", 1))
    ellipse_outlined(cv, 37, 27, 3.8, 2.2, c("foliage", 3), hi_col=c("foliage", 4), sh_col=c("foliage", 1))
    ellipse_outlined(cv, 34, 24, 4.4, 2.5, c("foliage", 4), hi_col=c("foliage", 5), sh_col=c("foliage", 2))

    seal_silhouette(cv)
    cv.drop_shadow(3, 45, 64, 48)
    cv.drop_shadow(63, 4, 64, 46)

    return {
        "id": "se-f18-in-tokonoma-alcove",
        "name": "도코노마 족자·분재 벽감",
        "type": "structure",
        "w": 4,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "tokonoma", "scroll", "bonsai", "alcove"],
        "description": "수묵 산수 족자와 동백 화병, 소나무 분재 및 어긋난 선반(지가이다나)을 갖춘 4x3 도코노마 벽감",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 3. se-f18-in-daimyo-dais (4x3 = 64x48, low_furniture)
# ---------------------------------------------------------------------------

def build_daimyo_dais() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # Raised jodan-no-ma tatami dais platform:
    # 3/4 Top plane: x=2..62, y=6..36 (30px deep!)
    # Front lacquered riser + center step: y=36..45
    cv.outline_box(2, 6, 62, 44, c("kuro", 1), INK)

    # Woven igusa tatami surface (two side-by-side mats: x=3..32 and x=32..61, y=7..36)
    for y in range(7, 36):
        for x in range(3, 61):
            # Subtle 2px woven rush texture
            weave = ((x // 2) + y) % 2
            shade = 4 if (x + y < 52) else 3
            if y % 4 == 0 and x % 3 == 0:
                col = c("moss", 4)
            else:
                col = c("straw", shade + (1 if weave == 0 and shade == 4 else 0))
            cv.px(x, y, col)

    # Crimson & gold brocade heri borders (top, bottom, left, right, and center mat seam)
    # Left border (x=3..6), Right border (x=58..61), Center seam (x=31..33), Back (y=7..9), Front (y=33..36)
    for y in range(7, 36):
        for bx in (3, 4, 5, 31, 32, 58, 59, 60):
            cv.px(bx, y, c("red", 2 if bx in (5, 32, 60) else 3))
        if y % 3 == 1:
            cv.px(4, y, c("yellow", 4))
            cv.px(31, y, c("yellow", 3))
            cv.px(59, y, c("yellow", 3))
    for x in range(3, 61):
        for by in (7, 8, 34, 35):
            cv.px(x, by, c("red", 3 if by in (7, 34) else 2))
        if x % 4 == 2:
            cv.px(x, 7, c("yellow", 4))
            cv.px(x, 34, c("yellow", 4))

    # Front black-and-vermilion lacquered dais skirt (y=36..44) with gold kanagu fittings
    cv.hline(2, 62, 36, INK)
    cv.hline(3, 61, 37, c("darkwood", 4))
    cv.rect(3, 38, 61, 43, c("kuro", 1))
    # Recessed decorative panels on riser
    for px0 in (6, 42):
        cv.outline_box(px0, 38, px0 + 14, 43, c("red", 1), c("kuro", 0), hi=c("red", 2))
    # Gold corner & middle kanagu metal plates
    for gx in (3, 21, 40, 58):
        cv.rect(gx, 37, gx + 3, 40, c("yellow", 3))
        cv.px(gx, 37, c("yellow", 5))
    cv.hline(2, 62, 43, INK)

    # Center front mounting step (x=23..41, y=39..46)
    cv.outline_box(23, 39, 41, 46, c("darkwood", 2), INK, hi=c("floorwood", 4), sh=c("kuro", 0))
    cv.rect(24, 40, 40, 43, c("straw", 4))
    cv.hline(24, 40, 43, c("red", 2))

    # Plump Daimyo brocade Zabuton cushion (center-back x=20..42, y=13..29)
    oval_shadow(cv, 31.5, 28.0, 11.5, 4.0)
    # Lower white/gold ceremonial silk mat (shitone)
    cv.outline_box(19, 14, 43, 30, c("cream", 5), INK, hi=c("white", 6), sh=c("straw", 3))
    # Upper rich crimson & gold brocade zabuton
    cv.outline_box(21, 12, 41, 28, c("red", 3), INK, hi=c("red", 5), sh=c("red", 1))
    cv.rect(23, 14, 39, 25, c("red", 4))
    # Gold Takeda-ishi / diamond clan crest weave in center of cushion
    for dy, dx_span in ((-3, 1), (-2, 2), (-1, 3), (0, 4), (1, 3), (2, 2), (3, 1)):
        for dx in range(-dx_span, dx_span + 1):
            if abs(dx) + abs(dy) in (dx_span, dx_span - 1):
                cv.px(31 + dx, 19 + dy, c("yellow", 4))
    cv.px(31, 19, c("yellow", 5))
    # Four gold silk corner tassels (fusa)
    for tx, ty in ((20, 12), (41, 12), (20, 27), (41, 27)):
        cv.rect(tx, ty, tx + 2, ty + 2, c("yellow", 4))

    # Right side: Curved lacquer armrest `kyosoku` (x=42..53, y=17..29)
    oval_shadow(cv, 48.0, 28.0, 5.5, 2.2)
    # Two curved black-lacquer legs + base runner
    cv.rect(44, 22, 46, 28, c("kuro", 1))
    cv.rect(50, 22, 52, 28, c("kuro", 1))
    cv.hline(43, 53, 27, c("kuro", 2))
    cv.px(45, 25, c("yellow", 3))
    cv.px(50, 25, c("yellow", 3))
    # Padded curved top rail in vermilion & gold lacquer
    cv.outline_box(42, 17, 54, 22, c("red", 3), INK, hi=c("red", 5), sh=c("red", 1))
    cv.px(43, 18, c("yellow", 4))
    cv.px(52, 18, c("yellow", 4))

    # Left side: Daimyo's war fan (gunbai) & black-lacquer suzuribako box (x=9..18, y=18..28)
    cv.outline_box(9, 19, 17, 27, c("kuro", 2), INK, hi=c("kuro", 4), sh=c("kuro", 0))
    # Gold maki-e moon/wave on box lid
    cv.px(12, 21, c("yellow", 4))
    cv.px(13, 22, c("yellow", 3))
    # Vermilion gunbai fan resting beside it
    ellipse_outlined(cv, 14, 27, 3.2, 2.2, c("red", 3), hi_col=c("red", 5), sh_col=c("red", 1))
    cv.px(14, 27, c("yellow", 4))
    line_px(cv, 11, 29, 13, 28, c("yellow", 3))

    seal_silhouette(cv)
    cv.drop_shadow(4, 44, 63, 47)
    cv.drop_shadow(24, 46, 42, 48)
    cv.drop_shadow(62, 8, 64, 45)

    return {
        "id": "se-f18-in-daimyo-dais",
        "name": "영주 상석 다다미 단상",
        "type": "low_furniture",
        "w": 4,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "daimyo", "tatami", "dais", "zabuton", "kyosoku"],
        "description": "붉은 금란 가장자리 다다미 단상 위에 비단 방석(자부톤)과 옻칠 팔걸이(교소쿠)를 놓은 4x3 영주 상석",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 4. se-f18-in-gold-byobu-screen (4x3 = 64x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_gold_byobu_screen() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 6-panel zig-zag folding screen (rokkyoku byobu)
    # Fold x-vertices for 6 panels across x=3..60:
    xs = [3, 12, 22, 32, 41, 51, 60]
    # Alternating y-offsets for unmistakable 3/4 accordion zig-zag!
    top_ys = [7, 3, 8, 3, 8, 3, 7]
    bot_ys = [41, 37, 42, 37, 42, 37, 41]

    # First draw continuous Kano-school gold-leaf panels
    for p in range(6):
        x0, x1 = xs[p], xs[p + 1]
        ty0, ty1 = top_ys[p], top_ys[p + 1]
        by0, by1 = bot_ys[p], bot_ys[p + 1]
        # Even panels (0, 2, 4) angle forward-left (brighter gold); odd panels (1, 3, 5) angle right (warmer shaded gold)
        lit = (p % 2 == 0)
        span = max(1, x1 - x0)

        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            yt = int(round(ty0 + (ty1 - ty0) * t))
            yb = int(round(by0 + (by1 - by0) * t))

            # Contact shadow under bottom zig-zag edge
            for sy in range(yb + 1, min(cv.h, yb + 4)):
                if cv.get(x + 1, sy)[3] == 0:
                    cv.px(x + 1, sy, SHADOW)

            for y in range(yt, yb + 1):
                # 2px black-lacquer outer frame at top and bottom of panel
                if y <= yt + 1:
                    cv.px(x, y, INK if y == yt else c("kuro", 3 if lit else 2))
                elif y >= yb - 1:
                    cv.px(x, y, INK if y == yb else c("kuro", 1))
                elif y == yt + 2 or y == yb - 2:
                    # Brocade silk inner border (navy/midori silk trim)
                    cv.px(x, y, c("midori", 2 if lit else 1))
                else:
                    # Gold-leaf (kinpaku) square leaf grid!
                    leaf_seam = ((x - x0) % 5 == 0) or ((y - yt) % 6 == 0)
                    if lit:
                        if y - yt < 10 and not leaf_seam:
                            gcol = c("yellow", 5) if (x + y) % 4 != 0 else c("yellow", 4)
                        elif leaf_seam:
                            gcol = c("yellow", 3)
                        else:
                            gcol = c("yellow", 4) if (y - yt) < 22 else c("straw", 4)
                    else:
                        if leaf_seam:
                            gcol = c("yellow", 2)
                        elif y - yt < 12:
                            gcol = c("yellow", 3)
                        else:
                            gcol = c("straw", 3) if (x + y) % 3 == 0 else c("yellow", 2)
                    cv.px(x, y, gcol)

    # Paint sweeping Kano-school Pine Tree (Matsu) & stylized gold mist clouds across the gold leaf
    # Helper to paint only inside the gold interior (preserving frame & brocade border)
    def is_gold_canvas(x: int, y: int) -> bool:
        if not (5 <= x <= 58 and 6 <= y <= 39):
            return False
        rgba = cv.get(x, y)
        return rgba in (
            c("yellow", 2), c("yellow", 3), c("yellow", 4), c("yellow", 5),
            c("straw", 3), c("straw", 4),
        )

    def paint_inner(x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if is_gold_canvas(x, y):
            cv.px(x, y, col)

    # Stylized pale mist cloud bands (suyari-gasumi)
    for cx0, cx1, cy0 in ((6, 25, 11), (36, 56, 30)):
        for y in range(cy0, cy0 + 3):
            for x in range(cx0, cx1):
                paint_inner(x, y, c("cream", 6 if y == cy0 else 5))

    # Gnarled ancient pine trunk rising on panels 4-5 (x=44..49, y=18..38) and sweeping left across panels 1-4!
    trunk_pts = [
        (48, 37), (47, 34), (45, 30), (43, 26), (39, 23),
        (33, 22), (27, 20), (21, 22), (15, 20), (10, 22),
    ]
    for i in range(len(trunk_pts) - 1):
        ax, ay = trunk_pts[i]
        bx, by = trunk_pts[i + 1]
        thick = 3 if i < 3 else (2 if i < 6 else 1)
        for dy in range(-thick, thick + 1):
            for steps in range(12):
                px = int(round(ax + (bx - ax) * steps / 11.0))
                py = int(round(ay + (by - ay) * steps / 11.0)) + dy
                if dy == -thick:
                    paint_inner(px, py, c("cedar", 4))
                elif dy == thick:
                    paint_inner(px, py, c("darkwood", 1))
                else:
                    paint_inner(px, py, c("wood", 3 if (px + py) % 2 else 2))

    # Secondary upper pine branch reaching right (panel 5-6)
    for steps in range(14):
        px = 41 + steps
        py = 24 - steps // 2
        paint_inner(px, py, c("wood", 3))
        paint_inner(px, py + 1, c("darkwood", 2))

    # Lush horizontal Kano pine-needle clusters (foliage[1..5])
    pine_pads = [
        (11, 19, 5, 2.5),
        (19, 17, 6, 2.8),
        (28, 16, 6.5, 3.0),
        (37, 19, 5.5, 2.6),
        (45, 16, 6.0, 2.8),
        (53, 18, 4.5, 2.4),
        (23, 25, 4.5, 2.2),
    ]
    for pcx, pcy, prx, pry in pine_pads:
        for y in range(int(pcy - pry - 1), int(pcy + pry + 2)):
            for x in range(int(pcx - prx - 1), int(pcx + prx + 2)):
                if ((x - pcx) / prx) ** 2 + ((y - pcy) / pry) ** 2 <= 1.0:
                    if not (5 <= x <= 58 and 7 <= y <= 38):
                        continue
                    # Preserve outer frame
                    cur = cv.get(x, y)
                    if cur in (INK, c("kuro", 1), c("kuro", 2), c("kuro", 3), c("midori", 1), c("midori", 2)):
                        continue
                    if y < pcy - 0.6 and (x + y) % 2 == 0:
                        ncol = c("foliage", 5)
                    elif y < pcy + 0.4:
                        ncol = c("foliage", 3 if (x % 3 == 0) else 4)
                    else:
                        ncol = c("foliage", 1 if y > pcy + 1.1 else 2)
                    cv.px(x, y, ncol)

    # Re-stamp crisp vertical fold seams + black lacquer side borders + gold kanagu hinges
    for idx, fx in enumerate(xs):
        yt = top_ys[idx]
        yb = bot_ys[idx]
        if idx in (0, 6):
            cv.vline(fx, yt, yb + 1, INK)
            inner_x = fx + 1 if idx == 0 else fx - 1
            cv.vline(inner_x, yt + 1, yb, c("kuro", 2))
            # Gold corner fittings (kanagu)
            cv.px(inner_x, yt + 2, c("yellow", 5))
            cv.px(inner_x, yb - 2, c("yellow", 4))
            cv.px(inner_x, (yt + yb) // 2, c("yellow", 4))
        else:
            # Interior accordion fold crease
            y_lo = min(top_ys[idx], top_ys[idx])
            cv.vline(fx, yt + 1, yb, c("kuro", 1) if idx % 2 == 1 else c("yellow", 1))
            # Paper/metal hinge tabs
            for hy in (yt + 5, (yt + yb) // 2, yb - 5):
                cv.px(fx, hy, c("yellow", 4))

    seal_silhouette(cv)

    return {
        "id": "se-f18-in-gold-byobu-screen",
        "name": "금박 소나무 육곡병풍",
        "type": "tall_furniture",
        "w": 4,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "byobu", "screen", "gold", "pine", "folding"],
        "description": "지그재그로 접힌 6폭 금박 바탕 위에 푸른 노송과 운무를 그린 4x3 가노파 금병풍",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 5. se-f18-in-gusoku-armor-stand (2x3 = 32x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_gusoku_armor_stand() -> dict:
    cv = Canvas(2, 3)  # 32x48

    oval_shadow(cv, 16.5, 44.5, 11.5, 2.8)

    # 1) Black-lacquer Yoroi-bitsu (armor storage chest, x=5..27, y=31..45)
    # 3/4 Top lid (y=31..35)
    cv.outline_box(5, 31, 27, 36, c("kuro", 3), INK, hi=c("kuro", 4), sh=c("kuro", 1))
    # Chest front elevation (y=35..45)
    cv.outline_box(6, 35, 26, 45, c("kuro", 1), INK, hi=c("kuro", 2), sh=c("kuro", 0))
    # Gold clan mon (circle & cross-bit crest) on chest front + brass corners
    ellipse_outlined(cv, 16, 40, 3.0, 2.6, c("yellow", 4), hi_col=c("yellow", 5), border_col=c("yellow", 2))
    cv.px(16, 40, c("kuro", 1))
    for cx_k in (7, 24):
        cv.px(cx_k, 36, c("yellow", 3))
        cv.px(cx_k, 43, c("yellow", 3))

    # 2) Kusazuri (4 flared lamellar skirt tassets draped over chest front, y=27..35)
    for tx0 in (7, 12, 17, 21):
        cv.outline_box(tx0, 27, tx0 + 5, 35, c("red", 3), INK, hi=c("red", 4), sh=c("red", 1))
        for ly in (29, 31, 33):
            cv.hline(tx0 + 1, tx0 + 4, ly, c("kuro", 1))
        cv.hline(tx0 + 1, tx0 + 4, 34, c("yellow", 3))

    # 3) Sode (large rectangular 3/4 shoulder shields, left x=3..9, right x=23..29, y=17..27)
    for sx0, is_left in ((3, True), (23, False)):
        cv.outline_box(
            sx0, 17, sx0 + 6, 27,
            c("red", 3 if is_left else 2),
            INK,
            hi=c("yellow", 4),
            sh=c("red", 1),
        )
        for ly in (19, 21, 23, 25):
            cv.hline(sx0 + 1, sx0 + 5, ly, c("kuro", 1))

    # 4) Do (cuirass torso armor, x=9..23, y=17..28)
    cv.outline_box(9, 17, 23, 28, c("kuro", 2), INK, hi=c("kuro", 4), sh=c("kuro", 0))
    # Crimson odoshi lacing bands across chest + gold agemaki bow knot in center
    for ly in (19, 22, 25):
        cv.hline(10, 22, ly, c("red", 3))
    cv.rect(14, 19, 18, 22, c("yellow", 4))
    cv.px(15, 20, c("red", 4))
    # Sash belt (uwa-obi) at waist
    cv.hline(9, 23, 27, c("cream", 5))

    # 5) Kabuto helmet, Shikoro neck guard, Menpo mask & Crescent Maedate (y=2..18)
    # Flared crimson-laced shikoro neck plates (x=6..26, y=10..16)
    for dy, half_w in ((10, 7), (11, 8), (12, 9), (13, 10), (14, 10), (15, 9)):
        cv.hline(16 - half_w, 16 + half_w, dy, c("red", 3 if dy % 2 == 0 else 1))
        cv.px(16 - half_w, dy, INK)
        cv.px(16 + half_w - 1, dy, INK)
    # Fierce crimson/iron Menpo face mask (x=12..20, y=11..17)
    cv.outline_box(12, 11, 20, 17, c("red", 2), INK, hi=c("red", 3), sh=c("kuro", 0))
    cv.px(14, 13, c("yellow", 4))  # Glinting eye slit
    cv.px(17, 13, c("yellow", 4))
    cv.hline(13, 19, 15, c("white", 5))  # Bristling white mustache

    # Domed black-iron suji-kabuto bowl (cx=16, cy=9, rx=6, ry=4.2)
    ellipse_outlined(cv, 16, 9, 6.0, 4.2, c("kuro", 2), hi_col=c("kuro", 5), sh_col=c("kuro", 1))
    # Sweeping golden Date-style crescent moon maedate crest (y=2..9, x=7..25)!
    for x in range(7, 25):
        dx = (x - 15.5) / 8.5
        y_outer = int(round(8.2 - 5.2 * (1.0 - dx * dx)))
        y_inner = int(round(6.6 - 4.8 * (1.0 - dx * dx)))
        # Horns curve up at left (x=7..10) and right (x=21..24)
        horn_y = int(round(2.5 + 5.8 * (1.0 - abs(dx))))
        if abs(dx) > 0.35:
            y0 = max(2, horn_y - 2)
            y1 = min(9, horn_y + 1)
            for y in range(y0, y1 + 1):
                col = c("yellow", 5 if x < 16 and y == y0 else (4 if y <= y0 + 1 else 2))
                cv.px(x, y, col)
    # Central maedate jewel clasp on brow
    cv.rect(14, 6, 18, 9, c("yellow", 4))
    cv.px(15, 7, c("yellow", 5))

    seal_silhouette(cv)
    cv.drop_shadow(7, 45, 28, 47)

    return {
        "id": "se-f18-in-gusoku-armor-stand",
        "name": "오오요로이 갑주 거치대",
        "type": "tall_furniture",
        "w": 2,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "armor", "samurai", "kabuto", "gusoku"],
        "description": "초승달 전립(마에다테) 투구와 붉은 오도시 찰갑을 옻칠 갑주함 위에 전시한 2x3 갑주 거치대",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 6. se-f18-in-katana-rack-triple (2x2 = 32x32, low_furniture)
# ---------------------------------------------------------------------------

def build_katana_rack_triple() -> dict:
    cv = Canvas(2, 2)  # 32x32

    oval_shadow(cv, 16.5, 29.0, 12.0, 2.2)

    # 1) 3/4 Stepped black-lacquer Katana-kake base (x=5..27, y=22..29)
    cv.outline_box(5, 22, 27, 26, c("kuro", 3), INK, hi=c("kuro", 4), sh=c("kuro", 1))
    cv.outline_box(4, 25, 28, 29, c("kuro", 1), INK, hi=c("kuro", 2), sh=c("kuro", 0))
    # Gold maki-e scroll dots on base apron
    for gx in (8, 15, 16, 23):
        cv.px(gx, 27, c("yellow", 4))

    # 2) Two sculpted upright cradle posts (x=9..12 and x=20..23, y=5..24)
    for ux in (9, 20):
        cv.outline_box(ux, 5, ux + 3, 24, c("kuro", 2), INK, hi=c("kuro", 4))
        cv.px(ux + 1, 6, c("red", 3))

    # Helper to draw a curved Japanese sword in scabbard (handle on left = peacetime indoor display)
    def draw_mounted_blade(
        x_start: int,
        x_end: int,
        y_base: int,
        saya_ramp: str,
        saya_i: int,
        wrap_col: tuple[int, int, int, int],
        tsuba_x: int,
    ) -> None:
        mid = (x_start + x_end) / 2.0
        half = max(1.0, (x_end - x_start) / 2.0)
        for x in range(x_start, x_end + 1):
            # Subtle upward sori curve (lowest in middle, curving up 1-2px at ends)
            norm = (x - mid) / half
            cy = int(round(y_base + 1.2 * (1.0 - norm * norm)))
            cv.px(x, cy - 1, INK)
            cv.px(x, cy + 2, INK)
            if x < tsuba_x:
                # Tsuka (diamond-braided hilt over white samegawa ray-skin)
                is_knot = (x - x_start) % 2 == 0
                cv.px(x, cy, wrap_col if is_knot else c("white", 5))
                cv.px(x, cy + 1, c("kuro", 1) if is_knot else wrap_col)
            elif x == tsuba_x:
                # Gold round tsuba handguard (taller by 1px top & bottom)
                cv.vline(x, cy - 2, cy + 4, INK)
                cv.vline(x, cy - 1, cy + 3, c("yellow", 4))
                cv.px(x, cy - 1, c("yellow", 5))
            else:
                # Lacquered saya scabbard with gold/metal kojiri end-cap
                if x >= x_end - 1:
                    cv.px(x, cy, c("yellow", 4))
                    cv.px(x, cy + 1, c("yellow", 2))
                else:
                    cv.px(x, cy, c(saya_ramp, saya_i + 1))
                    cv.px(x, cy + 1, c(saya_ramp, max(0, saya_i - 1)))
        cv.vline(x_start - 1, y_base - 1, y_base + 2, INK)
        cv.vline(x_end + 1, y_base - 1, y_base + 2, INK)

    # Top tier: Long ceremonial Tachi (crimson/gold brocade saya, x=2..29, y=6)
    draw_mounted_blade(2, 29, 6, "red", 3, c("yellow", 3), tsuba_x=9)
    # Tachi gold ashi suspension rings
    cv.px(14, 7, c("yellow", 4))
    cv.px(22, 7, c("yellow", 4))

    # Middle tier: Classic Katana (glossy jet-black roiro saya, x=3..28, y=12)
    draw_mounted_blade(3, 28, 12, "kuro", 3, c("navy", 3), tsuba_x=9)
    # Draped crimson sageo silk cord hanging from kurikata knob
    line_px(cv, 13, 14, 15, 18, c("red", 4))
    cv.px(15, 19, c("red", 3))

    # Bottom tier: Shorter Wakizashi companion sword (vermilion aka saya, x=6..25, y=18)
    draw_mounted_blade(6, 25, 18, "aka", 4, c("kuro", 2), tsuba_x=11)

    seal_silhouette(cv)

    return {
        "id": "se-f18-in-katana-rack-triple",
        "name": "삼단 일본도 거치대",
        "type": "low_furniture",
        "w": 2,
        "h": 2,
        "tags": ["sengoku-edo", "indoor", "katana", "tachi", "wakizashi", "weapon", "rack"],
        "description": "흑칠 금마키에 좌대 위에 태도·타치, 카타나, 와키자시 삼단 도검을 거치한 2x2 칼걸이",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 7. se-f18-in-irori-hearth (3x3 = 48x48, low_furniture)
# ---------------------------------------------------------------------------

def build_irori_hearth() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # 1) Sunken/framed square wooden Irori hearth curb (x=3..45, y=15..45)
    # Outer curb box + front keyaki timber elevation (y=39..45)
    cv.outline_box(3, 15, 45, 45, c("wood", 3), INK)
    # 3/4 Top mitred keyaki frame border (robuti, 4px wide around ash pit)
    # Top rail (y=16..20), Bottom rail (y=36..40), Left rail (x=4..8), Right rail (x=40..44)
    wood_plank_fill(cv, 4, 16, 44, 20, ramp="floorwood", base_i=4, vertical=False, plank_step=4)
    wood_plank_fill(cv, 4, 36, 44, 40, ramp="floorwood", base_i=4, vertical=False, plank_step=4)
    wood_plank_fill(cv, 4, 16, 8, 40, ramp="floorwood", base_i=4, vertical=True, plank_step=4)
    wood_plank_fill(cv, 40, 16, 44, 40, ramp="floorwood", base_i=3, vertical=True, plank_step=4)
    # Mitre corner lines
    for (ax, ay, bx, by) in ((4, 16, 8, 20), (43, 16, 39, 20), (4, 39, 8, 36), (43, 39, 39, 36)):
        line_px(cv, ax, ay, bx, by, c("darkwood", 2))
    # Front vertical timber face of hearth frame (y=40..44)
    cv.hline(4, 44, 40, INK)
    wood_plank_fill(cv, 4, 41, 44, 44, ramp="wood", base_i=2, vertical=False, plank_step=3)
    for mx in (10, 24, 37):
        cv.rect(mx, 42, mx + 2, 43, c("kuro", 1))

    # 2) Inner sunken ash pit (x=8..40, y=20..36)
    cv.outline_box(8, 20, 40, 36, c("concrete", 3), INK)
    # Inner north & west sunken wooden wall reveal (2px shadow lip)
    cv.rect(9, 21, 39, 23, c("darkwood", 1))
    cv.rect(9, 21, 11, 35, c("darkwood", 2))
    # Combed hearth ash (raked horizontal grooves)
    for y in range(23, 35):
        for x in range(11, 39):
            comb = c("concrete", 4) if (y % 2 == 0) else c("stone", 3)
            if x > 32 or y > 32:
                comb = c("concrete", 2)
            cv.px(x, y, comb)

    # Small corner ceramic sake warmer bottle (tokkuri) & tongs (hibashi) stuck in ash
    line_px(cv, 13, 31, 16, 26, c("steel", 3))
    line_px(cv, 14, 32, 17, 27, c("steel", 2))
    ellipse_outlined(cv, 34, 31, 2.5, 2.5, c("stone", 5), hi_col=c("white", 5), sh_col=c("stone", 2))
    cv.px(34, 28, c("stone", 6))

    # 3) Glowing Binchotan charcoal bed (cx=24, cy=30, rx=7.5, ry=3.8)
    ellipse_outlined(cv, 24, 30, 7.5, 3.6, c("orange", 2), hi_col=c("orange", 4), sh_col=c("red", 1), border_col=c("kuro", 0))
    # Hot ember heart + dark charcoal chunks
    cv.ellipse_fill(24, 30, 5.2, 2.4, c("red", 4))
    cv.ellipse_fill(24, 30, 3.4, 1.5, c("orange", 5))
    cv.rect(23, 29, 26, 31, c("yellow", 5))
    for cx_c, cy_c in ((18, 30), (21, 32), (27, 32), (29, 29)):
        cv.rect(cx_c, cy_c, cx_c + 3, cy_c + 2, c("kuro", 1))
        cv.px(cx_c + 1, cy_c, c("red", 4))

    # 4) Cast-iron Tetsubin kettle suspended above embers (cx=24, cy=23)
    # Arched wrought-iron bail handle (y=15..21)
    for hx in range(20, 29):
        hy = 15 if 22 <= hx <= 26 else (16 if hx in (21, 27) else 18)
        cv.px(hx, hy, c("kuro", 0))
        cv.px(hx, hy + 1, c("steel", 3) if hx < 25 else c("kuro", 2))
    cv.vline(20, 17, 21, c("kuro", 1))
    cv.vline(28, 17, 21, c("kuro", 1))
    # Kettle body (hobnailed arare cast iron + warm firelight underbelly)
    ellipse_outlined(cv, 24, 24, 5.8, 4.4, c("kuro", 2), hi_col=c("steel", 4), sh_col=c("kuro", 1))
    for ky in range(22, 27):
        for kx in range(20, 29):
            if (kx + ky) % 2 == 0 and ((kx - 24) / 4.8) ** 2 + ((ky - 24) / 3.4) ** 2 <= 1.0:
                cv.px(kx, ky, c("steel", 3) if kx < 24 else c("kuro", 1))
    # Warm orange fire reflection on bottom curve of kettle
    cv.hline(21, 27, 27, c("orange", 3))
    # Spout on right (x=29..32, y=21..24)
    line_px(cv, 29, 24, 32, 21, c("kuro", 2))
    line_px(cv, 29, 23, 31, 21, c("steel", 4))
    cv.px(32, 20, INK)
    # Bronze lid & finial knob
    ellipse_outlined(cv, 24, 21, 3.5, 1.8, c("wood", 4), hi_col=c("cedar", 5), border_col=INK)
    cv.px(24, 20, c("yellow", 4))
    # Delicate white steam puffs from spout
    cv.px(33, 18, c("white", 5))
    cv.px(34, 16, c("white", 6))
    cv.px(33, 15, c("white", 4))

    # 5) Jizaikagi bamboo pothook & carved wooden Tai (sea-bream) lever (y=1..16)
    # Bamboo vertical shaft (x=23..26, y=1..14)
    cv.outline_box(23, 1, 26, 13, c("straw", 4), INK, hi=c("straw", 5))
    for ny in (4, 9):
        cv.hline(23, 26, ny, c("straw", 2))
    # Iron hook rod descending from bamboo into kettle handle (y=12..16)
    cv.vline(24, 12, 16, c("steel", 2))
    cv.px(25, 15, c("steel", 4))
    # Diagonal tension cord
    line_px(cv, 25, 3, 31, 9, c("straw", 3))
    # Carved red-and-wood lucky Tai fish lever (x=22..34, y=8..13)
    ellipse_outlined(cv, 27, 10, 4.8, 2.5, c("red", 3), hi_col=c("red", 5), sh_col=c("red", 1))
    # Fish tail fin on right (x=31..34)
    cv.vline(32, 9, 12, c("red", 3))
    cv.vline(33, 8, 13, INK)
    cv.px(32, 8, INK)
    cv.px(32, 12, INK)
    cv.px(24, 10, c("yellow", 5))  # Fish eye

    seal_silhouette(cv, skip_rect=(32, 14, 36, 20))
    cv.drop_shadow(5, 45, 46, 47)
    cv.drop_shadow(45, 17, 47, 46)

    return {
        "id": "se-f18-in-irori-hearth",
        "name": "이로리 화로와 무쇠 주전자",
        "type": "low_furniture",
        "w": 3,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "irori", "hearth", "tetsubin", "jizaikagi", "fire"],
        "description": "느티나무 틀과 잿더미 숯불 위에 대나무 지자이카기와 무쇠 주전자(데쓰빈)가 걸린 3x3 이로리 화로",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 8. se-f18-in-tansu-step-chest (3x3 = 48x48, tall_furniture)
# ---------------------------------------------------------------------------

def build_tansu_step_chest() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # 4-step ascending Kaidan-dansu (zelkova stepped chest of drawers)
    # Steps ascend left -> right:
    # Step 1: x=3..13, top y=28..33
    # Step 2: x=13..23, top y=20..25
    # Step 3: x=23..33, top y=12..17
    # Step 4 (top landing): x=33..45, top y=4..9
    steps = [
        (3, 14, 28),
        (13, 24, 20),
        (23, 34, 12),
        (33, 45, 4),
    ]

    # First draw solid front cabinet elevation under all steps down to y=45
    for sx0, sx1, sy in steps:
        # Front zelkova cabinet body from sy+4 to 45
        cv.outline_box(sx0, sy + 4, sx1, 45, c("floorwood", 3), INK)
        wood_plank_fill(cv, sx0 + 1, sy + 5, sx1 - 1, 44, ramp="floorwood", base_i=3, vertical=False, plank_step=5)

    # Unify interior body cleanly (remove extra inner vertical ink walls except crisp 1px cabinet dividers)
    wood_plank_fill(cv, 4, 33, 44, 44, ramp="floorwood", base_i=3, vertical=False, plank_step=6)
    wood_plank_fill(cv, 14, 25, 44, 33, ramp="floorwood", base_i=3, vertical=False, plank_step=6)
    wood_plank_fill(cv, 24, 17, 44, 25, ramp="floorwood", base_i=3, vertical=False, plank_step=6)
    wood_plank_fill(cv, 34, 9, 44, 17, ramp="floorwood", base_i=3, vertical=False, plank_step=6)

    # Draw 3/4 horizontal wooden step treads on top of each step (5px deep!)
    for idx, (sx0, sx1, sy) in enumerate(steps):
        cv.outline_box(sx0, sy, sx1, sy + 6, c("floorwood", 4), INK, hi=c("floorwood", 5), sh=c("floorwood", 2))
        # Step nosing overhang highlight
        cv.hline(sx0 + 1, sx1 - 1, sy + 4, c("cedar", 5))
        # Left vertical riser of upper steps
        if idx > 0:
            prev_sy = steps[idx - 1][2]
            cv.vline(sx0, sy, prev_sy + 1, INK)
            cv.vline(sx0 + 1, sy + 5, prev_sy + 1, c("floorwood", 4))

    # Carve drawers, sliding hikido doors, open display cubby, and black iron kanagu fittings!
    def draw_drawer(x0: int, y0: int, x1: int, y1: int) -> None:
        cv.outline_box(x0, y0, x1, y1, c("floorwood", 3), c("darkwood", 1), hi=c("floorwood", 4), sh=c("floorwood", 1))
        # Black wrought-iron corner brackets (kuro)
        for cx_k in (x0 + 1, x1 - 2):
            cv.px(cx_k, y0 + 1, c("kuro", 1))
            cv.px(cx_k, y1 - 2, c("kuro", 1))
        # Center black iron lock plate & warabite pull handle
        mx = (x0 + x1) // 2
        my = (y0 + y1) // 2
        cv.rect(mx - 1, my - 1, mx + 2, my + 1, c("kuro", 0))
        cv.px(mx, my, c("steel", 4))

    # Step 1 bottom drawer
    draw_drawer(5, 34, 13, 42)
    # Step 2 drawers
    draw_drawer(14, 26, 23, 33)
    draw_drawer(14, 34, 23, 42)
    # Step 3: open display cubby with blue-and-white porcelain bottle (y=18..26) + sliding door compartment (y=27..42)
    cv.outline_box(24, 18, 33, 26, c("darkwood", 1), INK)
    # White & cobalt tokuri bottle inside cubby
    cv.rect(27, 21, 30, 25, c("white", 5))
    cv.px(28, 20, c("white", 6))
    cv.hline(27, 30, 23, c("blue", 3))
    # Sliding hikido double doors below cubby
    cv.outline_box(24, 27, 33, 35, c("wood", 3), c("darkwood", 1), hi=c("floorwood", 4))
    cv.vline(28, 28, 34, c("darkwood", 1))
    cv.px(27, 31, c("kuro", 0))
    cv.px(29, 31, c("kuro", 0))
    draw_drawer(24, 35, 33, 42)

    # Step 4 tall column: 4 stacked drawers with heavy iron corner straps
    draw_drawer(34, 10, 43, 17)
    draw_drawer(34, 18, 43, 25)
    draw_drawer(34, 26, 43, 34)
    draw_drawer(34, 35, 43, 42)

    # Bottom heavy darkwood base plinth & iron corner shoes (y=42..45)
    cv.outline_box(3, 42, 45, 45, c("darkwood", 2), INK, hi=c("darkwood", 4))
    for kx in (4, 13, 23, 33, 42):
        cv.rect(kx, 42, kx + 2, 44, c("kuro", 1))

    seal_silhouette(cv)
    cv.drop_shadow(5, 45, 46, 47)
    cv.drop_shadow(45, 6, 47, 46)

    return {
        "id": "se-f18-in-tansu-step-chest",
        "name": "카이단단스 계단 장식장",
        "type": "tall_furniture",
        "w": 3,
        "h": 3,
        "tags": ["sengoku-edo", "indoor", "tansu", "kaidan-dansu", "stairs", "chest", "zelkova"],
        "description": "느티나무 나뭇결과 검은 무쇠 장식(카나구)이 돋보이는 4단 계단식 수납장 3x3 카이단단스",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 9. se-f18-in-matchlock-rack (3x2 = 48x32, tall_furniture)
# ---------------------------------------------------------------------------

def build_matchlock_rack() -> dict:
    cv = Canvas(3, 2)  # 48x32

    # 1) Sturdy 3/4 Sengoku armory timber rack (teppo-kake)
    # Slotted bottom trough base (x=4..44, y=22..29)
    cv.outline_box(4, 22, 44, 26, c("wood", 4), INK, hi=c("cedar", 5), sh=c("wood", 2))
    cv.outline_box(3, 25, 45, 29, c("wood", 2), INK, hi=c("wood", 3), sh=c("darkwood", 1))
    # Iron corner bolts on base
    for bx in (5, 42):
        cv.px(bx, 27, c("steel", 4))

    # Left & right A-frame side posts (x=5..8 and x=40..43, y=8..26)
    for px0 in (5, 40):
        cv.outline_box(px0, 8, px0 + 3, 25, c("wood", 3), INK, hi=c("wood", 5))

    # Upper notched horizontal rail holding barrels (x=5..43, y=11..14)
    cv.outline_box(5, 11, 43, 14, c("wood", 4), INK, hi=c("cedar", 5), sh=c("darkwood", 2))

    # 2) Five upright Tanegashima matchlock arquebuses (hinawaju) at x = 10, 16, 22, 28, 34
    musket_xs = [10, 16, 22, 28, 34]
    for mx in musket_xs:
        # Octagonal steel barrel rising above top rail (y=2..21)
        cv.vline(mx - 1, 2, 22, INK)
        cv.vline(mx, 2, 21, c("steel", 5))      # Crisp top-left steel highlight
        cv.vline(mx + 1, 2, 21, c("steel", 2))  # Shaded steel facet
        cv.vline(mx + 2, 5, 23, INK)
        # Flared muzzle collar at y=2..3
        cv.hline(mx - 1, mx + 2, 2, INK)
        cv.px(mx, 3, c("steel", 6))
        cv.px(mx + 1, 3, c("steel", 3))

        # Long cherry/oak wooden fore-stock alongside barrel (y=6..22)
        cv.vline(mx + 1, 7, 22, c("floorwood", 3))
        cv.vline(mx, 14, 23, c("floorwood", 4))
        # Three brass barrel bands (domaki)
        for by in (7, 13, 18):
            cv.px(mx, by, c("yellow", 4))
            cv.px(mx + 1, by, c("yellow", 3))

        # Brass matchlock serpentine lockplate (karakuri, y=19..21)
        cv.rect(mx + 1, 19, mx + 3, 21, c("yellow", 4))
        cv.px(mx + 2, 19, c("yellow", 5))

        # Distinctive curved Japanese pistol-like buttstock (dai) resting forward in trough (y=21..26)
        cv.rect(mx - 1, 22, mx + 2, 26, c("floorwood", 3))
        cv.px(mx - 1, 24, c("floorwood", 4))
        cv.px(mx - 2, 25, c("floorwood", 2))
        cv.px(mx - 2, 26, INK)

    # 3) Coiled hemp matchcord (hinawa) & red lacquer powder flask hung on right post (x=38..44, y=13..21)
    ellipse_outlined(cv, 41, 16, 2.5, 2.8, c("straw", 4), hi_col=c("straw", 5), sh_col=c("straw", 2))
    ellipse_outlined(cv, 39, 19, 2.2, 2.2, c("red", 3), hi_col=c("red", 5), sh_col=c("red", 1))
    cv.px(39, 17, c("yellow", 4))

    seal_silhouette(cv)
    cv.drop_shadow(5, 29, 46, 31)
    cv.drop_shadow(45, 26, 47, 30)

    return {
        "id": "se-f18-in-matchlock-rack",
        "name": "조총 다네가시마 총기 거치대",
        "type": "tall_furniture",
        "w": 3,
        "h": 2,
        "tags": ["sengoku-edo", "indoor", "armory", "matchlock", "tanegashima", "weapon", "rack"],
        "description": "다섯 정의 다네가시마 화승총(조총)과 화약통·화승줄을 거치한 3x2 센고쿠 무기고 총기 거치대",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 10. se-f18-in-shinobi-karakuri-chest (2x2 = 32x32, container)
# ---------------------------------------------------------------------------

def build_shinobi_karakuri_chest() -> dict:
    cv = Canvas(2, 2)  # 32x32

    oval_shadow(cv, 16.5, 28.5, 13.0, 2.4)

    # 1) Main heavy iron-bound dark cryptomeria chest body (x=3..27, y=7..28)
    # 3/4 Top plane (y=7..15)
    cv.outline_box(3, 7, 27, 16, c("darkwood", 3), INK, hi=c("darkwood", 5), sh=c("darkwood", 1))
    # Secret false-top compartment! Right half of top lid slides out 3px right (x=16..30, y=6..15),
    # exposing a dark crimson-lined hidden weapon/scroll well at x=12..19, y=8..14!
    cv.outline_box(11, 8, 20, 15, c("red", 1), INK)
    cv.rect(12, 9, 19, 14, c("kuro", 0))
    # Rolled secret shinobi cipher scroll (makimono) in hidden tray (x=12..18, y=9..12)
    cv.rect(12, 9, 18, 11, c("cream", 5))
    cv.px(12, 9, c("teal", 4))
    cv.px(18, 9, c("yellow", 4))
    cv.px(15, 10, c("red", 4))  # Red binding ribbon
    # Gleaming 4-point steel shuriken beside scroll (x=13..16, y=12..14)
    cv.px(14, 12, c("steel", 6))
    cv.px(13, 13, c("steel", 4))
    cv.px(15, 13, c("steel", 5))
    cv.px(14, 13, c("kuro", 1))

    # Slid-open trick lid panel shifted right (x=19..30, y=6..15)
    cv.outline_box(19, 6, 30, 15, c("darkwood", 4), INK, hi=c("wood", 4), sh=c("darkwood", 2))
    cv.vline(28, 7, 14, c("kuro", 2))

    # Iron bands across left half of top lid
    cv.vline(5, 8, 15, c("kuro", 2))
    cv.vline(10, 8, 15, c("kuro", 2))
    cv.px(5, 9, c("steel", 4))
    cv.px(10, 9, c("steel", 4))

    # 2) Front elevation of Karakuri chest (x=3..27, y=15..28)
    cv.outline_box(3, 15, 27, 28, c("darkwood", 2), INK, hi=c("darkwood", 3), sh=c("darkwood", 0))
    # Heavy vertical & horizontal black-iron reinforcing straps with steel rivets
    for vx in (4, 5, 24, 25):
        cv.vline(vx, 16, 27, c("kuro", 2 if vx in (4, 24) else 1))
    cv.hline(4, 26, 20, c("kuro", 1))
    for rx, ry in ((5, 17), (5, 25), (24, 17), (24, 25)):
        cv.px(rx, ry, c("steel", 4))

    # Central rotating brass Karakuri puzzle lock dial (x=13..18, y=17..22)
    ellipse_outlined(cv, 15, 19, 2.8, 2.5, c("yellow", 3), hi_col=c("yellow", 5), sh_col=c("yellow", 1))
    cv.px(15, 19, c("kuro", 0))

    # Lower-left secret spring drawer popped slightly ajar (x=6..15, y=22..28) with glinting kunai!
    cv.outline_box(5, 22, 16, 28, c("darkwood", 3), INK, hi=c("wood", 4), sh=c("darkwood", 1))
    cv.rect(7, 22, 14, 24, c("kuro", 0))
    # Kunai blade & red cord ring peeking out of secret drawer
    line_px(cv, 8, 23, 11, 23, c("steel", 6))
    cv.px(12, 23, c("red", 4))
    cv.px(10, 25, c("kuro", 1))

    seal_silhouette(cv)

    return {
        "id": "se-f18-in-shinobi-karakuri-chest",
        "name": "닌자 비밀 장치 궤짝",
        "type": "container",
        "w": 2,
        "h": 2,
        "tags": ["sengoku-edo", "indoor", "shinobi", "ninja", "karakuri", "chest", "container"],
        "description": "이중 슬라이드 상판과 비밀 서랍 속에 비전 두루마리와 수리검·쿠나이를 숨긴 2x2 가라쿠리 궤짝",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 11. se-f18-prop-sake-komodaru-stack (3x3 = 48x48, prop)
# ---------------------------------------------------------------------------

def build_sake_komodaru_stack() -> dict:
    cv = Canvas(3, 3)  # 48x48

    # 1) Sturdy dark cedar display rack stand (uma, x=2..45, y=38..45)
    cv.outline_box(2, 38, 46, 42, c("wood", 4), INK, hi=c("cedar", 5), sh=c("wood", 2))
    for lx in (5, 21, 39):
        cv.outline_box(lx, 41, lx + 4, 45, c("darkwood", 2), INK, hi=c("wood", 3))

    # Helper to sculpt one ceremonial straw-wrapped Komodaru sake cask (w=20, h=19)
    def draw_komodaru(x0: int, y0: int, crest_style: int = 0) -> None:
        w, h = 20, 19
        cx = x0 + w / 2.0
        # Barrel curved body (y0+4 .. y0+h-1)
        for dy in range(4, h):
            y = y0 + dy
            bulge = 1.0 if 7 <= dy <= 14 else 0.0
            xa = int(x0 + 1 - bulge)
            xb = int(x0 + w - 1 + bulge)
            cv.px(xa - 1, y, INK)
            cv.px(xb, y, INK)
            for x in range(xa, xb):
                rel_x = x - xa
                lit_bias = 1 if rel_x < 6 else (-1 if rel_x > 14 else 0)
                # Central white ceremonial cloth/paper label band (dy = 7..15, central x)
                if 7 <= dy <= 15 and 3 <= rel_x <= (xb - xa - 4):
                    col = c("white", max(3, min(6, 5 + lit_bias)))
                else:
                    # Woven komo straw rush mat with horizontal fiber lines
                    base_s = 4 if dy % 2 == 0 else 3
                    col = c("straw", max(1, min(5, base_s + lit_bias)))
                cv.px(x, y, col)

        # Bottom curved rim outline
        cv.hline(x0 + 1, x0 + w - 1, y0 + h, INK)

        # Bold indigo/navy calligraphy & brewery crest on the white belly band!
        bx = int(cx)
        by = y0 + 11
        # Navy circular wave crest + calligraphy strokes + red hanko seal
        ellipse_outlined(cv, bx - 2, by, 3.2, 2.8, c("white", 6), border_col=c("navy", 2))
        if crest_style == 0:
            cv.px(bx - 2, by, c("navy", 1))
            cv.hline(bx - 3, bx - 1, by + 1, c("navy", 3))
        else:
            cv.px(bx - 2, by - 1, c("red", 3))
            cv.px(bx - 2, by, c("red", 4))
        # Vertical bold brush kanji strokes on right side of label
        cv.vline(bx + 3, y0 + 8, y0 + 14, c("navy", 1))
        cv.px(bx + 2, y0 + 9, c("navy", 2))
        cv.px(bx + 4, y0 + 11, c("navy", 2))
        cv.px(bx + 4, y0 + 14, c("red", 3))  # Red brewer seal

        # Tightly bound vertical & horizontal taru ropes (nawa, kuro/straw)
        for rx in (x0 + 3, x0 + 9, x0 + 16):
            for ry in range(y0 + 5, y0 + h):
                if ry % 2 == 0:
                    cv.px(rx, ry, c("kuro", 1))
                else:
                    cv.px(rx, ry, c("straw", 2))
        cv.hline(x0 + 1, x0 + w - 1, y0 + 6, c("kuro", 1))
        cv.hline(x0 + 1, x0 + w - 1, y0 + 16, c("kuro", 1))

        # 3/4 Elliptical straw-crowned barrel top lid (cy = y0 + 4, rx = 9.5, ry = 3.8)
        ellipse_outlined(cv, cx, y0 + 4, 9.5, 3.8, c("straw", 4), hi_col=c("straw", 5), sh_col=c("straw", 2))
        # Inner cedar wooden lid (kagami-ita) + cross binding ropes
        ellipse_outlined(cv, cx, y0 + 4, 6.2, 2.2, c("cedar", 5), hi_col=c("cedar", 6), border_col=c("straw", 2))
        cv.hline(int(cx - 7), int(cx + 7), y0 + 4, c("kuro", 2))
        cv.vline(int(cx), y0 + 1, y0 + 7, c("kuro", 2))

    # 2) Bottom row: two side-by-side Komodaru casks (x=3..23, x=25..45, y=20..39)
    draw_komodaru(3, 20, crest_style=0)
    draw_komodaru(25, 20, crest_style=0)

    # 3) Top row: centered pyramid Komodaru cask (x=14..34, y=3..22)
    oval_shadow(cv, 24.5, 22.5, 9.5, 2.5)
    draw_komodaru(14, 3, crest_style=1)

    # 4) Fresh green cedar-needle brewer's ball `Sugidama` resting on right cask shoulder (cx=38, cy=16)
    ellipse_outlined(cv, 38, 16, 4.5, 4.2, c("foliage", 3), hi_col=c("foliage", 5), sh_col=c("foliage", 1))
    # Prickly cedar needle clusters + brown hanging rope knot on top
    cv.px(36, 14, c("foliage", 5))
    cv.px(39, 15, c("moss", 4))
    cv.px(37, 18, c("foliage", 1))
    cv.rect(37, 11, 40, 13, c("wood", 3))
    cv.px(38, 10, c("straw", 4))

    seal_silhouette(cv)
    cv.drop_shadow(4, 45, 47, 47)

    return {
        "id": "se-f18-prop-sake-komodaru-stack",
        "name": "스기다마 청주 술통 더미",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": ["sengoku-edo", "prop", "sake", "komodaru", "barrel", "sugidama", "izakaya"],
        "description": "짚 거적과 남색 가문 인장이 감긴 2단 청주 술통(고모다루) 더미와 삼나무 스기다마 장식 3x3",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 12. se-f18-prop-dango-chaya-stall (4x3 = 64x48, prop)
# ---------------------------------------------------------------------------

def build_dango_chaya_stall() -> dict:
    cv = Canvas(4, 3)  # 64x48

    # 1) Left side: Red-cloth roadside bench (endai, x=4..29, y=31..45)
    oval_shadow(cv, 17.0, 44.5, 13.0, 2.5)
    # Wooden bench legs (y=39..45)
    for lx in (6, 16, 25):
        cv.outline_box(lx, 39, lx + 3, 45, c("wood", 3), INK, hi=c("wood", 4))
    # Crimson wool mosen cloth 3/4 seat top (x=4..29, y=31..37) + draped front skirt (y=37..41)
    cv.outline_box(4, 31, 29, 37, c("red", 3), INK, hi=c("red", 5), sh=c("red", 2))
    cv.outline_box(4, 36, 29, 41, c("red", 2), INK, sh=c("red", 0))
    # Gold corner weights/trim on red cloth
    for gx in (6, 26):
        cv.px(gx, 39, c("yellow", 4))

    # Tea tray + green yunomi cup & dango skewer served on the bench (x=19..27, y=31..35)
    cv.outline_box(19, 32, 27, 36, c("darkwood", 2), INK, hi=c("wood", 4))
    cv.rect(21, 31, 23, 34, c("teal", 4))
    cv.px(21, 31, c("white", 5))
    cv.px(24, 33, c("pink", 4))
    cv.px(25, 33, c("white", 6))

    # 2) Tall vermilion Nodate-gasa umbrella shading the bench (pole x=15..17, canopy cx=16, cy=11)
    # Bamboo center pole rising behind/through bench (y=16..44)
    cv.outline_box(15, 16, 18, 44, c("straw", 4), INK, hi=c("straw", 5))
    cv.hline(15, 18, 24, c("straw", 2))
    # Ribbed vermilion oiled-paper umbrella canopy (cx=16, cy=11, rx=14, ry=8)
    ellipse_outlined(cv, 16, 11, 14.0, 7.8, c("red", 3), hi_col=c("red", 5), sh_col=c("red", 1))
    # White decorative inner ring on umbrella + radial bamboo ribs
    for angle_deg in range(0, 360, 30):
        rad = math.radians(angle_deg)
        x_end = int(round(16 + 12.8 * math.cos(rad)))
        y_end = int(round(11 + 6.8 * math.sin(rad)))
        line_px(cv, 16, 9, x_end, y_end, c("red", 1) if angle_deg < 180 else c("red", 2))
    # Inner white concentric ring & wooden top cap finial (rokuro)
    for angle_deg in range(0, 360, 12):
        rad = math.radians(angle_deg)
        wx = int(round(16 + 5.5 * math.cos(rad)))
        wy = int(round(10 + 2.8 * math.sin(rad)))
        cv.px(wx, wy, c("white", 5))
    cv.outline_box(14, 6, 18, 10, c("wood", 4), INK, hi=c("yellow", 4))

    # 3) Right side: Wooden Chaya Counter + Steaming Kamado Tea Cauldron (x=31..61, y=20..45)
    # Counter wooden body (x=31..49, y=22..45)
    cv.outline_box(31, 22, 50, 29, c("cedar", 4), INK, hi=c("cedar", 6), sh=c("wood", 3))
    cv.outline_box(31, 28, 50, 45, c("wood", 3), INK, sh=c("darkwood", 1))
    wood_plank_fill(cv, 32, 29, 49, 44, ramp="cedar", base_i=3, vertical=True, plank_step=4)
    # White menu fuda wooden/paper tags hanging along front apron (y=29..36)
    for fx in (34, 39, 44):
        cv.outline_box(fx, 29, fx + 4, 36, c("white", 5), INK, hi=c("white", 6))
        cv.vline(fx + 1, 31, 35, c("kuro", 1))

    # Three-color Hanami Dango skewers display platter on counter top (x=33..46, y=17..26)!
    cv.outline_box(33, 21, 45, 26, c("darkwood", 2), INK, hi=c("wood", 4))
    # Three angled skewers of pink (sakura) - white (rice) - green (yomogi) dango dumplings!
    for idx, sx in enumerate((35, 39, 43)):
        sy = 17 + (idx % 2)
        cv.px(sx, sy + 6, c("straw", 5))  # Bamboo skewer stick
        # Green dumpling (bottom)
        cv.rect(sx - 1, sy + 4, sx + 1, sy + 6, c("foliage", 4))
        cv.px(sx - 1, sy + 4, c("foliage", 5))
        # White dumpling (middle)
        cv.rect(sx - 1, sy + 2, sx + 1, sy + 4, c("white", 6))
        # Pink dumpling (top)
        cv.rect(sx - 1, sy, sx + 1, sy + 2, c("pink", 4))
        cv.px(sx - 1, sy, c("pink", 5))

    # Earthen clay stove `kamado` on right end of counter (x=49..61, y=22..45)
    cv.outline_box(49, 22, 61, 29, c("stone", 4), INK, hi=c("stone", 5), sh=c("stone", 2))
    cv.outline_box(49, 28, 61, 45, c("stone", 3), INK, hi=c("stone", 4), sh=c("stone", 1))
    # Glowing orange firebox arch at bottom of kamado (x=52..58, y=37..44)
    cv.outline_box(52, 37, 58, 44, c("orange", 4), INK, hi=c("yellow", 5), sh=c("red", 2))
    cv.rect(54, 40, 56, 43, c("yellow", 5))

    # Steaming black iron `hagama` tea釜 cauldron seated in kamado (cx=55, cy=21)
    # Wide iron flange wing (tsuba) + round cauldron body + thick cedar lid
    cv.hline(50, 60, 23, INK)
    cv.hline(50, 60, 22, c("kuro", 3))
    ellipse_outlined(cv, 55, 21, 4.8, 3.6, c("kuro", 2), hi_col=c("steel", 4), sh_col=c("kuro", 0))
    ellipse_outlined(cv, 55, 19, 3.6, 2.0, c("cedar", 4), hi_col=c("cedar", 6), border_col=INK)
    cv.rect(54, 17, 56, 19, c("wood", 3))  # Wooden lid handle
    # Rising curls of white tea steam (y=9..16)
    for sx, sy, wi in ((54, 15, 5), (56, 14, 6), (55, 12, 6), (53, 10, 5), (56, 9, 4)):
        cv.rect(sx, sy, sx + 2, sy + 2, c("white", wi))

    seal_silhouette(cv, skip_rect=(52, 8, 59, 17))
    cv.drop_shadow(32, 45, 62, 47)
    cv.drop_shadow(61, 24, 63, 46)

    return {
        "id": "se-f18-prop-dango-chaya-stall",
        "name": "고개 찻집 당고 매대",
        "type": "prop",
        "w": 4,
        "h": 3,
        "tags": ["sengoku-edo", "prop", "chaya", "dango", "tea", "stall", "umbrella"],
        "description": "주홍색 야외 우산(노다테가사)과 모센 평상, 삼색 당고 꼬치와 김 오르는 무쇠 찻솥을 갖춘 4x3 고개 찻집 매대",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 13. se-f18-prop-rice-tawara-pallet (3x2 = 48x32, container)
# ---------------------------------------------------------------------------

def build_rice_tawara_pallet() -> dict:
    cv = Canvas(3, 2)  # 48x32

    # 1) Raised cedar warehouse slatted pallet (sunoko, x=2..46, y=24..29)
    cv.outline_box(2, 24, 46, 27, c("cedar", 4), INK, hi=c("cedar", 5), sh=c("wood", 3))
    for sx in range(6, 44, 5):
        cv.vline(sx, 25, 27, c("darkwood", 2))
    # Support skids underneath
    for kx in (4, 22, 40):
        cv.outline_box(kx, 26, kx + 5, 30, c("wood", 2), INK, hi=c("wood", 3))

    # Helper to draw a cylindrical woven straw Tawara rice bale (horizontal, 3/4 view)
    # Shows plump woven straw cylinder + 4 tight rope rings + circular spoked `sanbashi` end cap on left!
    def draw_tawara(x0: int, y0: int, w: int = 21, h: int = 12) -> None:
        # Main cylinder body (x0+3 .. x0+w, y0 .. y0+h)
        for dy in range(h):
            y = y0 + dy
            inset = 1 if dy in (0, h - 1) else 0
            xa = x0 + 3 + inset
            xb = x0 + w - inset
            cv.px(xa - 1, y, INK)
            cv.px(xb, y, INK)
            if dy in (0, h - 1):
                cv.hline(xa, xb, y, INK)
                continue
            for x in range(xa, xb):
                # Cylindrical top-to-bottom shading + horizontal straw stalk weave
                if dy <= 2:
                    si = 5 if (x + dy) % 3 != 0 else 4
                elif dy <= 5:
                    si = 4 if (x % 2 == 0) else 3
                elif dy <= 8:
                    si = 3 if (x % 3 != 0) else 2
                else:
                    si = 1 if dy >= h - 2 else 2
                cv.px(x, y, c("straw", si))

        # Five tight vertical rope bindings (nawagake) cinching the bale!
        for rx_off in (6, 10, 14, 18):
            rx = x0 + rx_off
            if rx < x0 + w - 1:
                for dy in range(1, h - 1):
                    cv.px(rx, y0 + dy, c("wood", 2) if dy > 5 else c("straw", 1))
                # Slight cinch notch highlight right next to rope
                cv.px(rx + 1, y0 + 2, c("straw", 5))
        # Longitudinal ridge rope running across middle
        cv.hline(x0 + 4, x0 + w - 1, y0 + 5, c("straw", 2))

        # Left 3/4 circular spoked straw end-cap (`sanbashi`)
        ellipse_outlined(cv, x0 + 4, y0 + h // 2, 3.6, h / 2.0 - 0.3, c("straw", 3), hi_col=c("straw", 5), sh_col=c("straw", 1))
        cv.px(x0 + 4, y0 + h // 2, c("wood", 2))  # Center knot of radial end cap
        for dx, dy in ((-1, -2), (1, -2), (-1, 2), (1, 2)):
            cv.px(x0 + 4 + dx, y0 + h // 2 + dy, c("straw", 4))

    # 2) Bottom row: two Tawara bales side by side on pallet (y=13..25)
    draw_tawara(3, 13, w=21, h=12)
    draw_tawara(24, 13, w=21, h=12)

    # 3) Top row: centered Tawara bale resting in saddle (x=13..35, y=3..15)
    oval_shadow(cv, 24.5, 14.8, 10.5, 2.0)
    draw_tawara(13, 3, w=22, h=12)

    # Wooden tax-rice clan inspection tag (fuda) tucked into top bale rope (x=24..28, y=5..11)
    cv.outline_box(24, 5, 28, 11, c("cream", 6), INK, hi=c("white", 6))
    cv.vline(25, 6, 10, c("kuro", 1))
    cv.px(26, 9, c("red", 3))  # Official seal

    seal_silhouette(cv)
    cv.drop_shadow(4, 29, 47, 31)

    return {
        "id": "se-f18-prop-rice-tawara-pallet",
        "name": "연공 쌀가마니 다와라 더미",
        "type": "container",
        "w": 3,
        "h": 2,
        "tags": ["sengoku-edo", "prop", "container", "rice", "tawara", "bale", "pallet"],
        "description": "나무 파렛트 위에 새끼줄로 단단히 묶어 쌓아 올린 3x2 센고쿠 연공 쌀가마니(다와라) 더미",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 14. se-f18-prop-tsukubai-bamboo (2x2 = 32x32, prop)
# ---------------------------------------------------------------------------

def build_tsukubai_bamboo() -> dict:
    cv = Canvas(2, 2)  # 32x32

    oval_shadow(cv, 16.0, 28.5, 12.5, 2.5)

    # 1) Companion mossy river stones around base (x=3..28, y=20..29)
    ellipse_outlined(cv, 8, 25, 4.8, 3.2, c("stone", 3), hi_col=c("stone", 5), sh_col=c("stone", 1))
    ellipse_outlined(cv, 23, 24, 4.8, 3.4, c("moss", 3), hi_col=c("moss", 4), sh_col=c("moss", 1))
    # Lush moss cushions tucked between rocks
    cv.ellipse_fill(16, 27, 4.2, 1.8, c("moss", 2))
    cv.ellipse_fill(15, 26, 3.0, 1.2, c("moss", 4))

    # 2) Main hollowed granite Chozubachi water basin boulder (cx=13.5, cy=19, rx=9.2, ry=7.2)
    ellipse_outlined(cv, 13.5, 19.5, 9.2, 7.0, c("stone", 3), hi_col=c("stone", 5), sh_col=c("stone", 1))
    # Upper 3/4 flat chiseled rim face (cx=13.5, cy=16.5, rx=8.0, ry=4.8)
    ellipse_outlined(cv, 13.5, 16.5, 8.0, 4.8, c("stone", 5), hi_col=c("stone", 6), sh_col=c("stone", 3))
    # Velvety green moss patches on lower-right shoulder of boulder
    for mx, my in ((18, 21), (19, 22), (17, 22), (7, 21), (8, 22)):
        cv.px(mx, my, c("moss", 3 if (mx + my) % 2 else 4))

    # Hollowed square/oval water cavity filled with clear turquoise water (x=9..18, y=14..19)
    ellipse_outlined(cv, 13.5, 16.5, 5.0, 2.9, c("teal", 3), hi_col=c("teal", 5), sh_col=c("teal", 1), border_col=c("stone", 1))
    # Sparkling concentric water ripple where droplet lands
    cv.px(15, 16, c("white", 6))
    cv.px(13, 16, c("teal", 5))
    cv.px(14, 17, c("teal", 4))

    # 3) Upright green bamboo post & angled Kakei spout (x=15..28, y=3..23)
    # Upright thick bamboo stalk (x=23..27, y=3..23)
    cv.outline_box(23, 3, 27, 23, c("moss", 4), INK, hi=c("moss", 5), sh=c("moss", 2))
    for ny in (7, 13, 19):
        cv.hline(23, 27, ny, c("moss", 1))
    # Black palm-fiber rope knot (`shuro-nawa`) lashing spout to post (x=22..28, y=7..11)
    cv.rect(22, 8, 28, 11, c("kuro", 1))
    cv.px(24, 9, c("kuro", 3))

    # Angled green bamboo water pipe jutting left over the basin (x=15..24, y=8..12)
    for x in range(15, 24):
        y_pipe = 8 + (23 - x) // 4
        cv.px(x, y_pipe - 1, INK)
        cv.px(x, y_pipe, c("moss", 5))
        cv.px(x, y_pipe + 1, c("moss", 3))
        cv.px(x, y_pipe + 2, INK)
    # Beveled bamboo spout mouth & pouring crystal water stream (x=15, y=11..16)!
    cv.px(15, 10, c("straw", 5))
    cv.vline(15, 11, 16, c("teal", 5))
    cv.px(15, 12, c("white", 6))
    cv.px(15, 15, c("white", 6))

    # Delicate pale bamboo dipper ladle (`hishaku`) resting across front basin rim (x=6..18, y=19..21)
    line_px(cv, 6, 20, 17, 19, c("straw", 5))
    line_px(cv, 6, 21, 17, 20, INK)
    cv.outline_box(8, 18, 12, 21, c("straw", 4), INK, hi=c("cream", 6))

    seal_silhouette(cv, skip_rect=(14, 11, 17, 17))

    return {
        "id": "se-f18-prop-tsukubai-bamboo",
        "name": "시시오도시 대나무 수반",
        "type": "prop",
        "w": 2,
        "h": 2,
        "tags": ["sengoku-edo", "prop", "garden", "tsukubai", "bamboo", "water", "zen"],
        "description": "이끼 낀 자연석 수반(쓰쿠바이) 위로 대나무 물받이와 국자가 놓이고 맑은 물줄기가 흐르는 2x2 정원 기물",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 15. se-f18-prop-yukimi-lantern (2x2 = 32x32, prop)
# ---------------------------------------------------------------------------

def build_yukimi_lantern() -> dict:
    cv = Canvas(2, 2)  # 32x32

    oval_shadow(cv, 16.5, 28.5, 11.5, 2.4)

    # 1) Mossy garden stone pad & 3 arched tripod stone legs (`ashi`, y=22..29)
    ellipse_outlined(cv, 16, 27, 10.0, 2.5, c("moss", 2), hi_col=c("moss", 3), border_col=INK)
    # Left leg (x=7..11), Center-front leg (x=14..18), Right leg (x=21..25)
    for lx0, dx_flare in ((8, -2), (14, 0), (20, 2)):
        for dy in range(5):
            y = 23 + dy
            x = lx0 + (dx_flare * dy) // 4
            cv.px(x - 1, y, INK)
            cv.px(x, y, c("stone", 5 if dx_flare <= 0 else 4))
            cv.px(x + 1, y, c("stone", 3))
            cv.px(x + 2, y, c("stone", 2))
            cv.px(x + 3, y, INK)
        cv.hline(lx0 + dx_flare - 1, lx0 + dx_flare + 3, 28, INK)

    # 2) Hexagonal middle stone shelf (`chudai`, cx=16, cy=22, rx=7.5, ry=2.6) bathed in warm lantern light!
    ellipse_outlined(cv, 16, 22, 7.5, 2.6, c("stone", 4), hi_col=c("cream", 5), sh_col=c("stone", 2))

    # 3) Hexagonal paper-screened firebox (`hibukuro`, x=10..22, y=15..22) with warm glowing flame!
    cv.outline_box(10, 15, 22, 22, c("stone", 3), INK, hi=c("stone", 4), sh=c("stone", 1))
    # Glowing left & right shoji windows inside stone mullions (x=11..15 and x=17..21, y=16..21)
    for wx0 in (11, 17):
        cv.rect(wx0, 16, wx0 + 4, 21, c("orange", 4))
        cv.rect(wx0 + 1, 17, wx0 + 3, 20, c("yellow", 5))
        cv.px(wx0 + 1, 18, c("white", 6))  # Bright candle core
    # Central stone mullion pillar
    cv.vline(15, 16, 21, c("stone", 3))
    cv.vline(16, 16, 21, c("stone", 1))

    # 4) Broad 6-faceted hexagonal snow-viewing roof (`kasa`, x=3..29, y=6..16)
    # Sculpt wide umbrella dome with distinct top-left lit stone facets & upturned corner scrolls (`warabite`)
    for y in range(6, 16):
        t = (y - 6) / 9.0
        half_w = int(round(3.0 + 10.0 * (t ** 0.72)))
        x0, x1 = 16 - half_w, 16 + half_w
        cv.px(x0 - 1, y, INK)
        cv.px(x1, y, INK)
        for x in range(x0, x1):
            rel = (x - 16) / max(1.0, half_w)
            if y == 15:
                col = c("stone", 1)  # Underside eave lip shadow
            elif rel < -0.35:
                col = c("stone", 6 if y < 12 else 5)  # Sunlit left facet
            elif rel < 0.25:
                col = c("stone", 5 if y < 11 else 4)  # Center facet
            else:
                col = c("stone", 3 if y < 12 else 2)  # Shaded right facet
            # Hexagonal ridge ribs
            if abs(rel + 0.35) < 0.08 or abs(rel - 0.28) < 0.08:
                col = c("stone", 5 if rel < 0 else 4)
            cv.px(x, y, col)
    cv.hline(3, 29, 16, INK)
    # Upturned hexagonal eave corner volutes (warabite) on left, center, right
    for vx, vy in ((3, 13), (16, 15), (28, 13)):
        cv.rect(vx, vy, vx + 2, vy + 2, c("stone", 5 if vx < 20 else 3))
        cv.px(vx, vy - 1, INK)
    # Subtle green moss flecks on shaded right slope
    cv.px(22, 12, c("moss", 4))
    cv.px(23, 13, c("moss", 3))

    # 5) Top sacred lotus jewel finial (`hoju`, x=14..18, y=2..7)
    cv.outline_box(14, 4, 18, 7, c("stone", 4), INK, hi=c("stone", 6))
    cv.rect(15, 2, 17, 5, c("stone", 5))
    cv.px(15, 2, c("stone", 6))

    seal_silhouette(cv)

    return {
        "id": "se-f18-prop-yukimi-lantern",
        "name": "유키미 석등",
        "type": "prop",
        "w": 2,
        "h": 2,
        "tags": ["sengoku-edo", "prop", "lantern", "yukimi", "stone", "garden", "light"],
        "description": "넓은 육각 삿갓 지붕(카사)과 세 다리 위에 따뜻한 등불이 켜진 2x2 일본 정원 유키미 석등",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 16. se-f18-prop-matsuri-yagura-drum (3x3 = 48x48, prop)
# ---------------------------------------------------------------------------

def build_matsuri_yagura_drum() -> dict:
    cv = Canvas(3, 3)  # 48x48

    oval_shadow(cv, 24.5, 44.5, 16.5, 2.8)

    # 1) Angled wooden Yagura X/A-frame drum stand (x=8..40, y=26..45)
    # Back support legs (darker wood)
    for lx0, lx1 in ((15, 11), (33, 38)):
        for steps in range(18):
            px = int(round(lx0 + (lx1 - lx0) * steps / 17.0))
            py = 27 + steps
            cv.rect(px - 1, py, px + 2, py + 1, c("darkwood", 2))
            cv.px(px - 2, py, INK)
            cv.px(px + 2, py, INK)

    # Front X/A-frame heavy keyaki legs (left x=14->8, right x=31->37, y=26..45)
    for lx0, lx1 in ((15, 9), (30, 36)):
        for steps in range(19):
            px = int(round(lx0 + (lx1 - lx0) * steps / 18.0))
            py = 26 + steps
            cv.px(px - 2, py, INK)
            cv.px(px - 1, py, c("cedar", 5))
            cv.px(px, py, c("floorwood", 3))
            cv.px(px + 1, py, c("wood", 2))
            cv.px(px + 2, py, INK)
        cv.hline(lx1 - 2, lx1 + 3, 45, INK)

    # Horizontal cross-beam + Festive Red-and-White (`kohaku`) draped bunting cloth (x=10..38, y=32..38)!
    cv.outline_box(10, 32, 38, 36, c("wood", 3), INK, hi=c("cedar", 4))
    for x in range(11, 37):
        stripe_red = ((x - 11) // 3) % 2 == 0
        sag = 1 if 16 <= x <= 31 else 0
        for dy in range(4):
            y = 33 + dy + sag
            if dy == 3:
                cv.px(x, y, INK)
            else:
                cv.px(x, y, c("red", 4 - dy) if stripe_red else c("white", 6 - dy))

    # Pair of pale hinoki `bachi` drumsticks resting on lower front rack (x=15..29, y=39..42)
    line_px(cv, 15, 40, 27, 39, c("cream", 6))
    line_px(cv, 16, 41, 28, 40, c("cream", 5))
    cv.hline(15, 28, 42, INK)

    # 2) Grand O-Daiko studded barrel drum in dynamic 3/4 view (x=9..39, y=5..32)!
    # Barrel body extending from front-left head (cx=18, cy=19) to back-right head (cx=30, cy=16)
    for step in range(28, -1, -1):
        t = step / 28.0
        cx = 18.0 + 12.5 * t
        cy = 19.0 - 2.8 * t
        # Barrel bulges proudly in the middle (sin curve)!
        bulge = 1.16 * math.sin(math.pi * t)
        rx = 8.2 + 1.2 * bulge
        ry = 11.2 + 1.8 * bulge
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    # Rich crimson-lacquered zelkova staves with top-left light & wood grain
                    v_rel = (y - cy) / ry
                    stave_seam = (int(round((y - cy) * 1.3)) % 4 == 0)
                    if stave_seam:
                        bcol = c("red", 1)
                    elif v_rel < -0.45:
                        bcol = c("red", 4) if (x + y) % 3 != 0 else c("cedar", 4)
                    elif v_rel < 0.15:
                        bcol = c("red", 3)
                    elif v_rel < 0.60:
                        bcol = c("red", 2)
                    else:
                        bcol = c("red", 0)
                    cv.px(x, y, bcol)

    # Heavy black iron carrying ring (`kan`) & gold plate on right flank of barrel (cx=30, cy=19)
    cv.outline_box(28, 16, 33, 21, c("kuro", 2), INK, hi=c("yellow", 4))
    ellipse_outlined(cv, 30, 21, 2.6, 2.6, c("red", 2), border_col=c("kuro", 1))
    # Festive red-and-white braided rope (`kazari-imo`) slung over top of barrel
    line_px(cv, 22, 6, 29, 15, c("white", 6))
    line_px(cv, 23, 6, 30, 15, c("red", 4))

    # 3) Taut stretched cowhide front-left Drumhead (cx=18, cy=19, rx=8.2, ry=11.2)
    ellipse_outlined(cv, 18, 19, 8.5, 11.4, c("cream", 5), hi_col=c("white", 6), sh_col=c("cream", 3))
    # Ring of black iron dome studs (`byo`) around collar of hide!
    for angle_deg in range(0, 360, 24):
        rad = math.radians(angle_deg)
        sx = int(round(18.5 + 7.4 * math.cos(rad)))
        sy = int(round(19.0 + 10.0 * math.sin(rad)))
        cv.px(sx, sy, c("kuro", 0))
        if angle_deg < 180:
            cv.px(sx, sy - 1, c("steel", 4))

    # Iconic swirling black `Mitsudomoe` (3-comma thunder crest) painted in center of drumhead!
    ellipse_outlined(cv, 17.5, 19.0, 4.8, 6.4, c("cream", 5), hi_col=c("white", 6), border_col=c("kuro", 2))
    for bx, by in ((17, 15), (18, 15), (16, 16), (15, 20), (16, 21), (19, 20), (20, 19), (18, 22)):
        cv.px(bx, by, c("kuro", 1))
    cv.px(17, 19, c("cream", 6))

    seal_silhouette(cv)

    return {
        "id": "se-f18-prop-matsuri-yagura-drum",
        "name": "마쓰리 큰북 타이코 대",
        "type": "prop",
        "w": 3,
        "h": 3,
        "tags": ["sengoku-edo", "prop", "matsuri", "taiko", "drum", "yagura", "festival"],
        "description": "홍백 천을 두른 목재 거치대 위에 삼파문(미쓰도모에) 가죽면과 징 장식이 돋보이는 3x3 오다이코 큰북",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 17. se-f18-prop-jinmaku-camp-screen (4x2 = 64x32, structure)
# ---------------------------------------------------------------------------

def build_jinmaku_camp_screen() -> dict:
    cv = Canvas(4, 2)  # 64x32

    # Sengoku headquarters Jinmaku war-camp cloth curtain hung on 3 black-lacquered poles
    # Slight 3/4 perspective: side wings angle 2px back at outer poles (x=5, 32, 58) with front guy-ropes & stakes!
    pole_xs = [5, 32, 58]
    pole_top_ys = [2, 4, 2]
    pole_bot_ys = [26, 28, 26]

    # 1) Taut 2-bay striped cloth curtain (Bay 1: x=7..31, Bay 2: x=34..57)
    for bay_idx, (bx0, bx1, ty_l, ty_r) in enumerate(((7, 31, 6, 8), (34, 57, 8, 6))):
        span = max(1, bx1 - bx0)
        for x in range(bx0, bx1 + 1):
            t = (x - bx0) / span
            # Gentle catenary sag (+1px in center of bay)
            sag = 1 if 0.25 <= t <= 0.75 else 0
            y_top = int(round(ty_l + (ty_r - ty_l) * t)) + sag
            y_bot = y_top + 18

            # Contact shadow beneath cloth hem
            if cv.get(x + 1, y_bot + 2)[3] == 0:
                cv.px(x + 1, y_bot + 2, SHADOW)

            # Top hanging loop tabs (`chi`) along black suspension rope
            rope_y = y_top - 2
            cv.px(x, rope_y, INK)
            cv.px(x, rope_y + 1, c("kuro", 2))
            if (x - bx0) % 4 in (1, 2):
                cv.px(x, y_top - 1, c("navy", 2))

            cv.px(x, y_top, INK)
            cv.px(x, y_bot, INK)
            # 5 horizontal Sengoku Jinmaku bands (white - navy - white - navy - white)
            fold = -1 if ((x - bx0) % 6 == 5) else (1 if ((x - bx0) % 6 == 1) else 0)
            for y in range(y_top + 1, y_bot):
                band = (y - (y_top + 1)) * 5 // 17
                if band in (1, 3):
                    cv.px(x, y, c("navy", max(1, min(4, 2 + fold))))
                else:
                    cv.px(x, y, c("white", max(3, min(6, 5 + fold))))

        # Bold circular Clan Kamon crest centered on each curtain bay!
        mcx = (bx0 + bx1) // 2
        mcy = 16
        ellipse_outlined(cv, mcx, mcy, 5.2, 5.2, c("white", 6), border_col=c("navy", 1))
        # Takeda four-diamond (`waribishi`) / Oda clan crest in crisp deep indigo
        for dx, dy in (
            (0, -3), (-1, -2), (1, -2), (0, -1),
            (-3, 0), (-2, -1), (-2, 1), (-1, 0),
            (3, 0), (2, -1), (2, 1), (1, 0),
            (0, 3), (-1, 2), (1, 2), (0, 1),
        ):
            cv.px(mcx + dx, mcy + dy, c("navy", 1))

    # Central viewing slit / overlap between bays (x=31..34)
    cv.vline(31, 8, 26, INK)
    cv.vline(34, 8, 26, INK)

    # 2) Three black-lacquered iron-shod camp poles (`maku-gushi`) + gilded finials + 3/4 guy-ropes!
    for idx, px in enumerate(pole_xs):
        yt, yb = pole_top_ys[idx], pole_bot_ys[idx]
        oval_shadow(cv, px + 1.0, yb + 1.5, 3.2, 1.5)
        cv.outline_box(px - 1, yt + 2, px + 2, yb + 1, c("kuro", 2), INK, hi=c("kuro", 4))
        # Gilded brass finial cap at pole tip
        cv.outline_box(px - 1, yt, px + 2, yt + 3, c("yellow", 4), INK, hi=c("yellow", 5))
        # Forward-angled hemp guy-rope pegged to wooden stake in front for unmistakable 3/4 ground depth!
        stake_x = px - 3 if idx == 0 else (px + 3 if idx == 2 else px + 2)
        stake_y = min(30, yb + 2)
        line_px(cv, px, yt + 5, stake_x, stake_y, c("straw", 4))
        cv.rect(stake_x - 1, stake_y - 1, stake_x + 1, stake_y + 1, c("wood", 3))
        cv.px(stake_x, stake_y + 1, INK)

    seal_silhouette(cv)

    return {
        "id": "se-f18-prop-jinmaku-camp-screen",
        "name": "본진 가문 문장 진막",
        "type": "structure",
        "w": 4,
        "h": 2,
        "tags": ["sengoku-edo", "structure", "war-camp", "jinmaku", "curtain", "crest", "battlefield"],
        "description": "검은 옻칠 기둥과 당김줄에 흰색·남색 줄무늬 및 가문 문장(가몬)을 새겨 친 4x2 센고쿠 본진 진막",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# 18. se-f18-prop-bamboo-spear-fence (3x2 = 48x32, structure)
# ---------------------------------------------------------------------------

def build_bamboo_spear_fence() -> dict:
    cv = Canvas(3, 2)  # 48x32

    # Nagashino-style Sengoku anti-cavalry lashed bamboo spear barricade (`sakamogi` / `yari-yarai`)
    # 1) Ground shadows along trestle footprint
    cv.rect(4, 28, 45, 30, SHADOW)

    # 2) Two heavy timber X-trestles anchoring the barricade (x=8..15 and x=33..40, y=12..29)
    for tx in (11, 36):
        # Back-sloping brace leg
        for s in range(15):
            px = tx - 3 + (s * 6) // 14
            py = 13 + s
            cv.rect(px - 1, py, px + 2, py + 1, c("darkwood", 2))
            cv.px(px - 2, py, INK)
            cv.px(px + 2, py, INK)
        # Forward-sloping main timber post
        for s in range(16):
            px = tx + 3 - (s * 6) // 15
            py = 12 + s
            cv.px(px - 2, py, INK)
            cv.px(px - 1, py, c("wood", 5))
            cv.px(px, py, c("wood", 3))
            cv.px(px + 1, py, c("darkwood", 2))
            cv.px(px + 2, py, INK)

    # 3) Two horizontal bamboo cross-rails binding the fence width (x=3..45, y=15..18 and y=22..25)
    for ry, ramp_r in ((15, "moss"), (22, "straw")):
        cv.outline_box(3, ry, 45, ry + 3, c(ramp_r, 3), INK, hi=c(ramp_r, 5), sh=c(ramp_r, 1))
        for nx in range(9, 43, 8):
            cv.vline(nx, ry, ry + 3, c(ramp_r, 1))

    # 4) Nine angled sharpened bamboo spears (`take-yari` & iron-headed `su-yari`) jutting upward-forward!
    # Bases rooted back-right (y=27..29), sharp tips thrusting up-left/forward (y=2..7)
    spear_specs = [
        (6, 4, "moss", False),
        (11, 2, "straw", True),
        (16, 5, "moss", False),
        (21, 3, "moss", False),
        (25, 2, "straw", True),
        (30, 4, "moss", False),
        (35, 3, "straw", False),
        (40, 2, "moss", True),
        (44, 5, "straw", False),
    ]
    for sx_tip, sy_tip, sramp, iron_head in spear_specs:
        sx_base = sx_tip + 2
        sy_base = 28
        steps = sy_base - sy_tip
        for s in range(steps + 1):
            px = int(round(sx_tip + (sx_base - sx_tip) * s / max(1, steps)))
            py = sy_tip + s
            if s <= 3:
                # Sharpened beveled bamboo point OR gleaming steel yari blade!
                if iron_head:
                    cv.px(px - 1, py, INK)
                    cv.px(px, py, c("steel", 6 if s <= 1 else 5))
                    cv.px(px + 1, py, c("steel", 3))
                    cv.px(px + 2, py, INK)
                else:
                    cv.px(px - 1, py, INK)
                    cv.px(px, py, c("cream", 6 if s <= 1 else 5))
                    cv.px(px + 1, py, c("straw", 4))
                    cv.px(px + 2, py, INK)
            else:
                is_node = (s % 6 == 0)
                cv.px(px - 1, py, INK)
                cv.px(px, py, c(sramp, 2 if is_node else 5))
                cv.px(px + 1, py, c(sramp, 1 if is_node else 3))
                cv.px(px + 2, py, INK)

        # Red tassel / iron collar below iron yari spearheads!
        if iron_head:
            cv.rect(sx_tip, sy_tip + 4, sx_tip + 2, sy_tip + 6, c("red", 4))

        # Crisp hemp rope X-lashings where each spear crosses the upper & lower rails!
        for ry in (15, 22):
            lx = int(round(sx_tip + (sx_base - sx_tip) * (ry - sy_tip) / max(1, steps)))
            cv.rect(lx, ry, lx + 2, ry + 3, c("straw", 5))
            cv.px(lx + 1, ry + 1, c("wood", 3))

    # Secondary short forward-jutting ankle stakes along front base (`y=23..29`) for extra 3/4 depth!
    for fx in (9, 19, 28, 38):
        line_px(cv, fx, 28, fx - 2, 23, c("straw", 5))
        line_px(cv, fx + 1, 28, fx - 1, 23, c("wood", 3))
        cv.px(fx - 2, 22, INK)

    seal_silhouette(cv)
    cv.drop_shadow(4, 28, 46, 31)

    return {
        "id": "se-f18-prop-bamboo-spear-fence",
        "name": "야리 대나무 창 방책",
        "type": "structure",
        "w": 3,
        "h": 2,
        "tags": ["sengoku-edo", "structure", "barricade", "bamboo", "yari", "spear", "battlefield"],
        "description": "목재 받침틀에 날카롭게 깎은 죽창과 철창(야리)을 새끼줄로 촘촘히 엮어 세운 3x2 센고쿠 야전 방책",
        "canvas": cv,
    }


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    items = [
        build_shoji_wall_bay(),
        build_tokonoma_alcove(),
        build_daimyo_dais(),
        build_gold_byobu_screen(),
        build_gusoku_armor_stand(),
        build_katana_rack_triple(),
        build_irori_hearth(),
        build_tansu_step_chest(),
        build_matchlock_rack(),
        build_shinobi_karakuri_chest(),
        build_sake_komodaru_stack(),
        build_dango_chaya_stall(),
        build_rice_tawara_pallet(),
        build_tsukubai_bamboo(),
        build_yukimi_lantern(),
        build_matsuri_yagura_drum(),
        build_jinmaku_camp_screen(),
        build_bamboo_spear_fence(),
    ]
    verify_and_publish("a03", "sengoku-edo", items)


if __name__ == "__main__":
    main()
