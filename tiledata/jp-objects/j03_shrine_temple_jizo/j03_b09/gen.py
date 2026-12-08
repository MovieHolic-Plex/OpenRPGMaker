#!/usr/bin/env python3
"""
1-Pass Pixel-Art Generator for J03 (j03_shrine_temple_jizo) — Batch j03_b09:
폐신사·봉인·오컬트·요괴 신앙 바리에이션 10종 (Abandoned Shrine, Occult Seals & Folklore Variations)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Rules:
  - Binary alpha only (0 or 255), av = 0
  - Zero pure black (#000000 = 0px), pv = 0
  - Material-native dark outlines from fable-city ramps (kuro, darkwood, ink, navy, asphalt)
  - Authentic 3/4 top-down RPG orthographic perspective (Class A & Class C)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int, int]] = set()
    for k, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(h) for h in hex_list]
        ramps[k] = cols
        for c in cols:
            assert c[:3] != (0, 0, 0), f"Pure black found in ramp {k}"
            allowed.add(c)
    return ramps, allowed


P, ALLOWED_RGBA = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col != TRANSPARENT:
                assert col in ALLOWED_RGBA, f"Color {col} not in fable-city.json!"
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out, "PNG")
        return out


# ---------------------------------------------------------------------------
# Reusable Micro-Helpers for Authentic Japanese Occult / Shrine Details
# ---------------------------------------------------------------------------

def draw_ofuda_v(cv: Canvas, x: int, y: int, h: int = 6, bright: bool = True) -> None:
    """Draw a vertical paper ofuda talisman (3px wide x h tall) with glowing crimson rune."""
    cm = P["cream"]
    wh = P["white"]
    rd = P["red"]
    mp = P["maple"]
    paper_hi = wh[5] if bright else cm[5]
    paper_mid = cm[5] if bright else cm[4]
    paper_lo = cm[3] if bright else cm[2]
    for dy in range(h):
        py = y + dy
        cv.set(x, py, paper_hi if dy < h - 1 else paper_mid)
        cv.set(x + 1, py, paper_mid)
        cv.set(x + 2, py, paper_lo)
    # Glowing red-ink vertical seal brushwork down center
    if h >= 5:
        cv.set(x + 1, y + 1, rd[4] if bright else rd[3])
        cv.set(x + 1, y + 2, rd[2])
        cv.set(x + 1, y + 3, rd[4] if bright else mp[3])
        if h >= 6:
            cv.set(x + 1, y + 4, mp[2])


def draw_ofuda_h(cv: Canvas, x: int, y: int, w: int = 5) -> None:
    """Draw a horizontal/tilted paper ofuda talisman (w wide x 3px tall)."""
    cm = P["cream"]
    wh = P["white"]
    rd = P["red"]
    for dx in range(w):
        cv.set(x + dx, y, wh[5] if dx < w - 1 else cm[4])
        cv.set(x + dx, y + 1, cm[5])
        cv.set(x + dx, y + 2, cm[3])
    for dx in range(1, w - 1):
        cv.set(x + dx, y + 1, rd[4] if dx % 2 == 1 else rd[2])


def draw_shide(cv: Canvas, x: int, y: int, tattered: bool = False) -> None:
    """Draw a white zigzag Shinto shide lightning paper fold hanging from (x, y)."""
    wh = P["white"]
    cw = P["coolwhite"]
    cv.set(x, y, wh[5])
    cv.set(x + 1, y + 1, wh[6])
    cv.set(x, y + 1, cw[3])
    cv.set(x, y + 2, wh[5])
    cv.set(x - 1, y + 2, cw[4])
    if not tattered:
        cv.set(x, y + 3, wh[6])
        cv.set(x + 1, y + 3, cw[3])
        cv.set(x + 1, y + 4, wh[4])
    else:
        cv.set(x - 1, y + 3, cw[2])
        cv.set(x + 1, y + 4, wh[3])


def draw_moss_patch(cv: Canvas, cx: int, cy: int, pts: list[tuple[int, int, int]]) -> None:
    """Stamp organic moss pixel clusters using moss[idx]."""
    ms = P["moss"]
    for dx, dy, idx in pts:
        cv.set(cx + dx, cy + dy, ms[idx])


# ---------------------------------------------------------------------------
# 1. jp-j03-sealed-ofuda-door (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------

def gen_sealed_ofuda_door() -> None:
    """
    Chilling Japanese occult dark weathered wooden shrine sanctum doors crisscrossed
    with heavy shimenawa rope and plastered with glowing red-ink paper ofuda talismans.
    - Class A: 9px deep 3/4 kawara-tiled sanctum eave roof (y=2..10), 1px front eave lip (y=11),
      2px deep eave shadow & lintel (y=12..13), straight vertical cedar door frame (x=4..43, y=13..41),
      3/4 stone threshold plinth (y=41..45) + ground cast shadow (y=46).
    """
    cv = Canvas(48, 48)
    kw = P["kawara"]
    ib = P["ibushi"]
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    sw = P["straw"]
    kr = P["kuro"]
    rd = P["red"]
    mp = P["maple"]
    ms = P["moss"]
    ap = P["asphalt"]

    # Ground cast shadow (bottom-right offset from top-left light)
    cv.hline(4, 45, 46, ap[0])
    cv.hline(5, 45, 45, ap[1])

    # 1. Class A 3/4 Weathered Kawara Tile Sanctum Lintel Roof (x=2..45, y=2..11)
    # Ridge pole & top flashing (y=2..3)
    cv.hline(3, 44, 2, kw[0])
    for x in range(4, 44):
        cv.set(x, 3, kw[4] if x % 3 != 0 else kw[2])
    cv.set(3, 3, kw[1])
    cv.set(44, 3, kw[1])

    # 7px deep 3/4 sloping kawara roof plane (y=4..10) with vertical tile ribs
    for y in range(4, 11):
        # Slight flared eave width at bottom two rows (still clean symmetric eave overhang)
        x0 = 3 if y < 8 else 2
        x1 = 44 if y < 8 else 45
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                col = kw[0]
            elif (x - 4) % 4 == 0:
                # Raised round tile rib (marugawara)
                col = kw[4] if y < 8 else kw[5]
            elif (x - 4) % 4 == 1:
                col = kw[2] if y < 9 else kw[3]
            else:
                # Concave pan tile (hiragawara)
                col = kw[1] if y < 6 else (kw[2] if y < 9 else kw[3])
            # Slight right-side shadow falloff
            if x > 34 and col == kw[4]:
                col = kw[3]
            elif x > 36 and col == kw[3]:
                col = kw[2]
            cv.set(x, y, col)

    # Front 1px eave tile lip (nokigawara roundels, y=11) + 2px deep eave shadow (y=12..13)
    cv.hline(2, 45, 11, kw[1])
    for x in range(3, 45):
        cv.set(x, 11, ib[5] if (x - 4) % 4 == 0 else kw[3])
    cv.hline(4, 43, 12, dw[0])
    cv.hline(4, 43, 13, dw[1])

    # Creeping damp moss patches on the neglected kawara roof
    draw_moss_patch(cv, 8, 5, [(0, 0, 2), (1, 0, 3), (2, 1, 2), (0, 1, 1), (-1, 1, 1), (1, 2, 1)])
    draw_moss_patch(cv, 35, 6, [(0, 0, 1), (1, 0, 2), (2, 0, 3), (1, 1, 2), (3, 1, 1), (2, 2, 1)])
    draw_moss_patch(cv, 21, 4, [(0, 0, 1), (1, 0, 2), (1, 1, 1)])

    # 2. Outer Dark-Cedar Sanctum Pillars & Lintel Beam (x=4..43, y=13..41)
    # Strictly straight vertical outer sides x=4 and x=43!
    cv.vline(4, 12, 41, dw[0])
    cv.vline(43, 12, 41, dw[0])

    # Left heavy pillar (x=5..8) & Right heavy pillar (x=39..42)
    for y in range(13, 42):
        # Left pillar
        cv.set(5, y, dw[4] if y > 14 else dw[1])
        cv.set(6, y, wd[3] if y % 7 != 0 else dw[2])
        cv.set(7, y, dw[3])
        cv.set(8, y, dw[1])
        # Right pillar
        cv.set(39, y, dw[1])
        cv.set(40, y, dw[3] if y % 6 != 0 else dw[2])
        cv.set(41, y, dw[2])
        cv.set(42, y, dw[1])

    # Oxidized bronze/iron pillar bands (kanagu) at y=18..19 and y=36..37
    for by in (18, 36):
        for px in (5, 6, 7, 8, 39, 40, 41, 42):
            cv.set(px, by, kr[2])
            cv.set(px, by + 1, kr[1])
        cv.set(6, by, kr[4])
        cv.set(40, by, kr[3])

    # Upper wooden lintel beam (nageshi, x=9..38, y=13..15)
    cv.hline(9, 38, 13, dw[0])
    cv.hline(9, 38, 14, dw[3])
    cv.hline(9, 38, 15, dw[1])

    # 3. Double Weathered Dark-Cedar Sanctum Doors (x=9..38, y=16..41)
    # Center seam at x=23..24 with ominous crimson occult seepage!
    for y in range(16, 42):
        for x in range(9, 39):
            if x in (9, 38):
                col = dw[0]
            elif x == 23:
                col = kr[0]                  # deep dark seam crack
            elif x == 24:
                col = dw[0]
            elif y in (16, 27, 28, 40, 41):
                # Horizontal framed door rails (kamachi)
                col = dw[3] if y in (16, 27, 40) else dw[1]
            elif x in (10, 22, 25, 37):
                # Vertical door stiles
                col = wd[2] if x in (10, 25) else dw[2]
            else:
                # Vertical weathered cedar plank grain inside door panels
                grain = (x * 3 + y // 4) % 4
                if grain == 0:
                    col = dw[1]
                elif grain == 1:
                    col = dw[3]
                elif grain == 2:
                    col = dw[2]
                else:
                    col = wd[2] if x < 24 else dw[2]
            cv.set(x, y, col)

    # Eerie crimson occult glow seeping through the sealed center door gap!
    for gy, c_idx in [(21, 3), (22, 4), (23, 2), (32, 2), (33, 4), (34, 3), (35, 1)]:
        cv.set(23, gy, rd[c_idx])
        if c_idx >= 3:
            cv.set(22, gy, mp[1])
            cv.set(24, gy, mp[1])

    # Tarnished iron/bronze studded bosses (chichi-kanagu) & ring knockers
    for sy in (19, 38):
        for sx in (12, 16, 20, 27, 31, 35):
            cv.set(sx, sy, kr[4])
    # Dark ring knockers (x=20..21 and x=26..27, y=28..30)
    for rx in (20, 26):
        cv.rect(rx, 28, rx + 1, 30, kr[2])
        cv.set(rx, 28, sw[2])

    # 4. Stone Threshold Step & Base Plinth (x=3..44, y=41..45)
    # 2px 3/4 flat top stone step (y=41..42) + 3px front riser (y=43..45)
    cv.hline(3, 44, 41, ib[1])
    for x in range(4, 44):
        cv.set(x, 41, ib[4] if x % 8 != 0 else ib[2])
        cv.set(x, 42, ib[5] if x < 34 else ib[3])
    for y in range(43, 46):
        for x in range(3, 45):
            if x in (3, 44) or y == 45:
                col = kr[1]
            elif (x - 3) % 10 == 0:
                col = kr[1]
            else:
                col = ib[2] if y == 43 else ib[1]
            cv.set(x, y, col)
    draw_moss_patch(cv, 6, 42, [(0, 0, 2), (1, 0, 3), (0, 1, 1), (2, 1, 2)])
    draw_moss_patch(cv, 39, 43, [(0, 0, 1), (1, 0, 2), (2, 1, 1)])

    # 5. Heavy Braided Shimenawa Ropes Sealing the Doors!
    # Upper horizontal thick shimenawa across lintel (x=5..42, y=15..17)
    for x in range(5, 43):
        sag = 1 if 14 <= x <= 33 else 0
        ry = 15 + sag
        twist = (x // 2) % 2
        cv.set(x, ry, sw[4] if twist == 0 else sw[3])
        cv.set(x, ry + 1, sw[2] if twist == 0 else sw[4])
        cv.set(x, ry + 2, dw[0])             # rope contact shadow

    # Crisscrossed X-shaped exorcism shimenawa cords across both door leaves!
    for step in range(31):
        # Diagonal 1: top-left (8, 19) -> bottom-right (38, 39)
        dx1 = 8 + step
        dy1 = 19 + (step * 20) // 30
        twist = (step // 2) % 2
        cv.set(dx1, dy1, sw[4] if twist == 0 else sw[3])
        cv.set(dx1, dy1 + 1, sw[2] if twist == 0 else sw[1])
        cv.set(dx1, dy1 + 2, dw[0])

        # Diagonal 2: top-right (39, 19) -> bottom-left (9, 39)
        dx2 = 39 - step
        dy2 = 19 + (step * 20) // 30
        cv.set(dx2, dy2, sw[4] if twist == 1 else sw[3])
        cv.set(dx2, dy2 + 1, sw[2] if twist == 1 else sw[1])
        cv.set(dx2, dy2 + 2, dw[0])

    # Central heavy rope knot binding at X intersection (x=22..25, y=28..30)
    cv.rect(22, 28, 25, 30, sw[3])
    cv.set(22, 28, sw[5])
    cv.set(23, 29, sw[4])
    cv.set(25, 30, sw[1])

    # Tattered white shide hanging from upper shimenawa
    for sx, tat in [(11, False), (18, True), (29, False), (36, True)]:
        draw_shide(cv, sx, 17, tattered=tat)

    # 6. Dense Plastered Glowing Red-Ink Paper Ofuda Talismans!
    # Vertical ofuda plastering pillars, door panels, and center crack
    ofuda_v_positions = [
        (6, 21, 6, True),    # left pillar upper
        (5, 29, 5, False),   # left pillar lower
        (13, 19, 6, True),   # left door upper
        (15, 30, 6, True),   # left door lower
        (11, 33, 5, False),  # left door corner
        (22, 18, 6, True),   # center seam top seal!
        (23, 25, 6, True),   # center knot seal!
        (21, 34, 6, True),   # center seam bottom-left
        (32, 20, 6, True),   # right door upper
        (29, 31, 6, True),   # right door lower
        (34, 33, 5, False),  # right door corner
        (40, 22, 6, True),   # right pillar upper
    ]
    for ox, oy, oh, ob in ofuda_v_positions:
        draw_ofuda_v(cv, ox, oy, h=oh, bright=ob)

    # Horizontal sealing ofuda bridging directly across the center door crack!
    draw_ofuda_h(cv, 21, 24, w=6)
    draw_ofuda_h(cv, 21, 36, w=6)

    # One fallen/peeling ofuda on the stone threshold step (x=14..17, y=41..42)
    cv.hline(14, 17, 41, P["cream"][5])
    cv.set(15, 41, rd[3])
    cv.set(16, 41, rd[4])
    cv.hline(15, 17, 42, P["cream"][3])

    cv.save("jp-j03-sealed-ofuda-door")


# ---------------------------------------------------------------------------
# 2. jp-j03-sealed-cave-shime (48x48, 3x3, Class A)
# ---------------------------------------------------------------------------

def gen_sealed_cave_shime() -> None:
    """
    Ominous mossy rock-cut mountain cave shrine entrance sealed with a thick sacred
    straw rope, tattered white shide, and flickering dark abyss (48x48, 3x3, Class A).
    - Class A: 12px deep 3/4 mossy mountain boulder crown & hewn stone lintel top (y=2..13),
      1px sunlit stone brow lip (y=14), deep rock overhang shadow (y=15..16),
      massive rock-cut flank piers (x=2..14 & x=33..45), pitch-dark flickering cave sanctuary
      abyss (x=14..33, y=16..40), thick braided shimenawa rope + tattered shide + stone steps.
    """
    cv = Canvas(48, 48)
    st = P["stone"]
    ib = P["ibushi"]
    pv = P["pavement"]
    kr = P["kuro"]
    ik = P["ink"]
    nv = P["navy"]
    ms = P["moss"]
    fl = P["foliage"]
    sw = P["straw"]
    rd = P["red"]
    mp = P["maple"]
    gl = P["glass"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.hline(3, 45, 46, ap[0])
    cv.hline(4, 45, 45, ap[1])

    # 1. Massive 3/4 Rock-Cut Mountain Outcrop Silhouette & Top Brow (y=2..15)
    # Organic terraced mountain rock profile across top (wide stable rock mass, no trapezoid box)
    top_spans = {
        2: (12, 35),
        3: (8, 39),
        4: (6, 41),
        5: (5, 42),
        6: (4, 43),
        7: (3, 44),
        8: (3, 44),
        9: (2, 45),
        10: (2, 45),
        11: (2, 45),
        12: (2, 45),
        13: (2, 45),
        14: (2, 45),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 2:
                col = kr[1]
            elif y <= 6:
                # Upper mossy mountain crown
                if (x + y * 2) % 5 == 0:
                    col = ms[3] if x < 30 else ms[2]
                elif (x * 3 + y) % 4 == 0:
                    col = fl[2] if y <= 4 else ms[1]
                else:
                    col = ms[2] if x < 28 else fl[1]
            elif y <= 11:
                # Exposed 3/4 top granite slab & moss seams
                ridge = ((x // 5) + (y // 3)) % 3
                if y == 7 and (x % 3 != 0):
                    col = ms[1] if x > 26 else ms[2]
                elif ridge == 0:
                    col = st[4] if x < 32 else ib[3]
                elif ridge == 1:
                    col = ib[4] if x < 30 else ib[2]
                else:
                    col = st[3] if x < 34 else pv[2]
            else:
                # Hewn sacred cave lintel top shelf (y=12..13) + 1px front brow lip (y=14)
                if y == 14 and 8 <= x <= 39:
                    col = st[5] if x < 30 else ib[4]
                elif y == 12 and 9 <= x <= 38:
                    col = kr[2]              # carved lintel groove
                else:
                    col = ib[4] if x < 32 else ib[3]
            cv.set(x, y, col)

    # Extra lush 3/4 moss & fern clusters draping over the upper rock brow
    for cx, cy in [(9, 6), (17, 5), (26, 6), (35, 7), (6, 10), (39, 9)]:
        draw_moss_patch(
            cv, cx, cy,
            [(0, 0, 3), (1, 0, 4), (-1, 1, 2), (0, 1, 3), (1, 1, 2), (2, 1, 1), (0, 2, 1)],
        )

    # 2. Left & Right Hewn Rock Cave Piers + Deep Dark Abyss (y=15..43)
    for y in range(15, 44):
        # Slight rugged outer rock contour (x=2..3 on left, x=44..45 on right)
        lx0 = 2 if (y % 9 != 0) else 3
        rx1 = 45 if (y % 11 != 0) else 44
        # Arch mouth opening narrows cleanly at top corners (y=15..19)
        arch_inset = max(0, 19 - y)
        mouth_l = 14 + arch_inset
        mouth_r = 33 - arch_inset

        for x in range(lx0, rx1 + 1):
            if x == lx0 or x == rx1:
                cv.set(x, y, kr[0])
            elif x < mouth_l:
                # Left rock pier (lit from top-left, stratified carved rock facets)
                if x == mouth_l - 1:
                    col = kr[1]              # inner jamb bevel
                elif (y - 15) % 7 == 0 and x > lx0 + 1:
                    col = kr[1]              # horizontal rock strata crack
                elif x <= lx0 + 3:
                    col = ib[4] if (y % 5 != 0) else st[4]
                elif x <= lx0 + 7:
                    col = ib[3] if (x + y) % 3 != 0 else st[2]
                else:
                    col = ib[2]
                cv.set(x, y, col)
            elif x > mouth_r:
                # Right rock pier (deeper shadow on right side, inner jamb catches slight light)
                if x == mouth_r + 1:
                    col = ib[3] if y < 32 else ib[2]
                elif (y - 17) % 8 == 0 and x < rx1 - 1:
                    col = kr[0]              # rock fissure
                elif x <= mouth_r + 5:
                    col = ib[3] if (x + y) % 4 == 0 else ib[2]
                else:
                    col = ib[1] if y < 35 else kr[1]
                cv.set(x, y, col)
            else:
                # Deep dark cave abyss!
                dist_edge = min(x - mouth_l, mouth_r - x, y - 15)
                if dist_edge == 0:
                    col = kr[1]              # faint recessed inner stone arch rim
                elif dist_edge == 1 and y < 22:
                    col = ik[0]
                else:
                    col = kr[0] if (x + y) % 7 != 0 else nv[0]
                cv.set(x, y, col)

    # Damp creeping moss along rock jamb crevices
    draw_moss_patch(cv, 5, 19, [(0, 0, 2), (1, 0, 3), (0, 1, 1), (1, 2, 1)])
    draw_moss_patch(cv, 4, 33, [(0, 0, 2), (1, 1, 3), (2, 1, 2), (1, 2, 1)])
    draw_moss_patch(cv, 39, 24, [(0, 0, 1), (1, 0, 2), (1, 1, 1)])
    draw_moss_patch(cv, 37, 36, [(0, 0, 2), (1, 0, 2), (0, 1, 1), (2, 1, 1)])

    # 3. Flickering Occult Spirit Wisps / Glowing Seal Embers Deep Inside the Abyss!
    # Eerie faint crimson-and-cyan spirit flicker deep inside darkness (x=18..29, y=28..36)
    # Left abyssal flicker (faint ghostly cyan-blue ember)
    cv.set(19, 31, gl[1])
    cv.set(20, 30, gl[2])
    cv.set(20, 31, gl[4])
    cv.set(20, 32, gl[2])
    cv.set(21, 31, gl[1])
    # Right abyssal flicker (faint ominous crimson-ember seal glow)
    cv.set(27, 29, ik[1])
    cv.set(27, 30, rd[2])
    cv.set(28, 30, rd[4])
    cv.set(28, 31, rd[1])
    cv.set(29, 30, mp[1])
    # Subtle lower mist tendrils above cave floor
    for mx, my in [(17, 38), (18, 38), (22, 37), (23, 37), (24, 38), (29, 38), (30, 37)]:
        cv.set(mx, my, ik[1])

    # 4. Rock-Cut Threshold Steps & Sacred Stone Sill (x=9..38, y=40..45)
    # Upper recessed cave floor lip (y=40..41)
    for x in range(13, 35):
        cv.set(x, 40, kr[1] if x % 5 == 0 else ib[1])
        cv.set(x, 41, ib[3] if x < 28 else ib[2])
    # Lower protruding 3/4 stone shrine step (x=9..38, y=42..45)
    for x in range(10, 38):
        cv.set(x, 42, ib[4] if x < 30 else ib[3])
        cv.set(x, 43, st[4] if (x % 6 != 0 and x < 29) else ib[3])
        cv.set(x, 44, ib[1] if x % 6 != 0 else kr[0])
        cv.set(x, 45, kr[0])
    draw_moss_patch(cv, 11, 42, [(0, 0, 2), (1, 0, 3), (0, 1, 1)])
    draw_moss_patch(cv, 33, 43, [(0, 0, 2), (1, 0, 1), (2, 0, 2)])

    # 5. Thick Sacred Shimenawa Straw Rope Sealing the Cave Mouth (x=8..39, y=20..25)
    # Wooden anchor pegs driven into rock piers at (8..10, 20..22) and (37..39, 20..22)
    cv.rect(8, 20, 10, 22, P["darkwood"][3])
    cv.set(8, 20, P["wood"][4])
    cv.rect(37, 20, 39, 22, P["darkwood"][2])
    cv.set(37, 20, P["wood"][3])

    # Heavy tapered shimenawa rope sagging across the abyss
    for x in range(9, 39):
        dist_mid = abs(x - 23.5)
        sag = 2 if dist_mid < 6 else (1 if dist_mid < 11 else 0)
        ry = 20 + sag
        thick = 3 if dist_mid < 9 else 2
        twist = (x // 2) % 2
        cv.set(x, ry, sw[5] if twist == 0 else sw[3])
        cv.set(x, ry + 1, sw[3] if twist == 0 else sw[4])
        if thick == 3:
            cv.set(x, ry + 2, sw[1] if twist == 0 else sw[2])
        # Rope end tassels hanging at x=9 and x=38
    cv.vline(9, 22, 26, sw[2])
    cv.vline(38, 22, 26, sw[1])

    # Four tattered white shide zigzags hanging across the dark abyss!
    for sx, sy, tat in [(14, 22, True), (19, 23, False), (27, 23, True), (32, 22, False)]:
        draw_shide(cv, sx, sy, tattered=tat)

    # Weathered red-ink ofuda talismans pasted onto the rock jambs & center rope!
    draw_ofuda_v(cv, 10, 25, h=6, bright=True)
    draw_ofuda_v(cv, 35, 26, h=6, bright=False)
    draw_ofuda_v(cv, 22, 23, h=5, bright=True)

    cv.save("jp-j03-sealed-cave-shime")


# ---------------------------------------------------------------------------
# 3. jp-j03-ruined-hokora-ivy (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_ruined_hokora_ivy() -> None:
    """
    Collapsed crooked miniature wooden mountain-shrine box swallowed by dark ivy
    with snapped roof planks and an eerie glowing interior (32x32, 2x2, Class A).
    - Class A: 8px deep 3/4 weathered cedar roof (y=4..11) with snapped right roof planks
      exposing dark rafters, 1px eave edge (y=12), hollow wooden shrine body (x=8..23, y=13..22)
      with broken lattice door & eerie spectral cyan spirit glow inside, resting on a 3/4
      mossy cracked stone pedestal (x=4..27, y=22..29) wrapped in dark ivy vines.
    """
    cv = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    ib = P["ibushi"]
    st = P["stone"]
    kr = P["kuro"]
    fl = P["foliage"]
    md = P["midori"]
    ms = P["moss"]
    tl = P["teal"]
    gl = P["glass"]
    cw = P["coolwhite"]
    rd = P["red"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.hline(4, 28, 30, ap[0])
    cv.hline(5, 28, 29, ap[1])

    # 1. Class A Cracked Stone Plinth Pedestal (x=4..27, y=22..29)
    # 3px visible 3/4 stone platform top (y=22..24) + 1px front bevel (y=25) + 4px cracked front (y=26..29)
    for y in range(22, 25):
        for x in range(4, 28):
            if x in (4, 27) or y == 22:
                col = kr[1]
            else:
                col = ib[4] if x < 20 else ib[3]
            cv.set(x, y, col)
    cv.hline(4, 27, 25, st[5])
    cv.set(4, 25, kr[1])
    cv.set(27, 25, kr[1])
    # Missing chipped corner notch on stone pedestal (x=21..23, y=25)
    cv.hline(21, 23, 25, kr[1])

    for y in range(26, 30):
        for x in range(4, 28):
            if x in (4, 27) or y == 29:
                col = kr[0]
            elif (x == 19 and y in (26, 27)) or (x == 20 and y in (27, 28)):
                col = kr[0]                  # diagonal crack in stone base
            else:
                col = ib[2] if x < 19 else ib[1]
            cv.set(x, y, col)

    # 2. Miniature Wooden Hokora Sanctum Box (x=8..23, y=12..23)
    # Straight vertical outer walls x=8 and x=23 (with slightly leaning broken door on left)
    for y in range(13, 24):
        for x in range(8, 24):
            if x in (8, 23):
                col = dw[0]
            elif x in (9, 10):
                col = wd[3] if x == 9 else dw[3]
            elif x in (21, 22):
                col = dw[2] if x == 21 else dw[1]
            elif y == 23:
                col = dw[2]                  # wooden floor sill
            else:
                # Deep hollow shrine interior (x=11..20, y=13..22)!
                col = kr[0]
            cv.set(x, y, col)

    # Eerie glowing spirit light inside the hollow dark sanctum (x=13..19, y=15..22)!
    # Outer eerie teal-cyan aura inside chamber
    for gx in range(12, 20):
        for gy in range(15, 22):
            dist = abs(gx - 15.5) + abs(gy - 18.5)
            if dist <= 1.5:
                cv.set(gx, gy, cw[5])        # white-hot spectral core
            elif dist <= 2.6:
                cv.set(gx, gy, gl[6])        # bright ice-cyan spirit light
            elif dist <= 3.8:
                cv.set(gx, gy, tl[4])
            elif dist <= 4.8:
                cv.set(gx, gy, gl[2])
    # Cyan bounce light spilling onto the wooden sill & stone pedestal front!
    cv.hline(13, 18, 23, tl[3])
    cv.hline(12, 19, 24, gl[3])
    cv.hline(14, 17, 25, gl[5])

    # Broken left wooden lattice door hanging crooked off bottom hinge (x=6..11, y=15..23)
    for dy in range(8):
        lx = 7 if dy < 4 else 6
        py = 15 + dy
        cv.set(lx, py, dw[0])
        cv.set(lx + 1, py, wd[3] if dy % 2 == 0 else dw[2])
        cv.set(lx + 2, py, cd[3] if dy in (0, 3, 7) else kr[0])
        cv.set(lx + 3, py, dw[3])

    # Peeling weathered red-ink ofuda on right shrine post (x=21..23, y=16..20)
    draw_ofuda_v(cv, 21, 16, h=5, bright=False)

    # 3. Class A 8px Deep 3/4 Crooked & Snapped Wooden Cedar Roof (x=5..26, y=4..12)
    # Tilted slightly right (+1px drop on right half) with snapped missing planks at x=19..24!
    # Broken ridge beam (x=6..23, y=4..5): snapped cleanly at x=19!
    for x in range(7, 19):
        cv.set(x, 4, dw[1])
        cv.set(x, 5, wd[4] if x < 15 else wd[3])
    # Splintered snapped ridge end at x=19..20
    cv.set(19, 5, cd[5])
    cv.set(20, 6, cd[4])
    # Detached sagging right ridge fragment (x=21..24, y=6)
    cv.hline(21, 24, 6, dw[2])

    # 3/4 Cedar Plank Roof Slope (y=6..12)
    for y in range(6, 13):
        tilt = 1 if y >= 9 else 0
        for x in range(5, 27):
            ry = y + (1 if x >= 18 else 0)
            if ry > 13:
                continue
            # Snapped roof hole on right side (x=18..22, y=7..10) exposing dark rafters!
            if 18 <= x <= 22 and 7 <= y <= 10:
                if x == 20:
                    cv.set(x, ry, dw[2])     # exposed inner wooden rafter rib!
                else:
                    cv.set(x, ry, kr[0])     # dark hole into attic!
                continue
            # Jagged splintered wood plank tips bordering the roof hole
            if (x == 17 and 8 <= y <= 10) or (x == 23 and 8 <= y <= 10):
                cv.set(x, ry, cd[4])
                continue
            if x in (5, 26):
                col = dw[0]
            elif ry == (12 if x < 18 else 13):
                # Crisp 1px front eave plank edge
                col = cd[3] if x < 17 else wd[3]
            elif (x - 5) % 3 == 0:
                col = dw[1]                  # vertical roof plank seam
            else:
                col = wd[3] if (x < 16 and y < 10) else dw[3]
            cv.set(x, ry, col)

    # Under-eave shadow row right below roof lip
    cv.hline(8, 17, 13, dw[0])
    cv.hline(18, 23, 14, dw[0])

    # 4. Swallowed by Dark Creeping Ivy Vines & Moss!
    # Main dark woody vine climbing from front-left ground up over the left roof & draping right
    ivy_leaves = [
        # Left base & pedestal climb
        (4, 28, 0), (5, 27, 1), (6, 27, 2), (5, 26, 2), (6, 25, 3), (7, 25, 1),
        (5, 24, 1), (6, 23, 2), (7, 22, 3), (6, 21, 1), (7, 20, 2), (8, 19, 3),
        # Crawling up left post & onto roof slope
        (7, 14, 1), (8, 13, 2), (6, 12, 2), (7, 11, 3), (8, 11, 4), (9, 10, 2),
        (8, 9, 3), (10, 9, 4), (11, 8, 2), (10, 7, 3), (12, 7, 4), (13, 8, 2),
        (12, 6, 2), (14, 6, 3), (15, 7, 1),
        # Hanging ivy tendrils cascading down right broken roof & right pedestal!
        (23, 7, 1), (24, 8, 2), (25, 9, 3), (24, 10, 2), (25, 11, 3), (24, 12, 1),
        (25, 13, 2), (24, 14, 3), (25, 15, 1), (24, 16, 2), (24, 18, 1),
        (25, 23, 2), (26, 24, 3), (24, 24, 1), (26, 26, 2), (25, 27, 1),
    ]
    for ix, iy, shade in ivy_leaves:
        cv.set(ix, iy, fl[shade])
    # Highlight & moss accents on ivy clusters
    for mx, my in [(8, 10), (11, 7), (25, 10), (6, 26), (26, 25)]:
        cv.set(mx, my, md[3])
    for mx, my in [(15, 27), (16, 28), (17, 28)]:
        cv.set(mx, my, ms[2])

    cv.save("jp-j03-ruined-hokora-ivy")


# ---------------------------------------------------------------------------
# 4. jp-j03-foxmask-tree-eerie (32x48, 2x3, Class C)
# ---------------------------------------------------------------------------

def draw_kitsune_mask(cv: Canvas, x: int, y: int, facing: int = 0) -> None:
    """
    Draw an uncanny 6x7 painted white Japanese fox mask (kitsune-men) at (x, y).
    facing: -1 slightly left, 0 front, +1 slightly right.
    """
    wh = P["white"]
    cw = P["coolwhite"]
    rd = P["red"]
    kr = P["kuro"]

    # Pointed fox ears at top row (y, y+1)
    cv.set(x, y, wh[6])
    cv.set(x + 1, y + 1, rd[3])              # red inner left ear paint
    cv.set(x, y + 1, wh[5])

    cv.set(x + 5, y, wh[5])
    cv.set(x + 4, y + 1, rd[3])              # red inner right ear paint
    cv.set(x + 5, y + 1, cw[3])

    # Forehead & upper cheeks (y+2, y+3)
    for dx in range(6):
        col = wh[6] if dx <= 2 else (wh[5] if dx <= 4 else cw[3])
        cv.set(x + dx, y + 2, col)
        cv.set(x + dx, y + 3, col)
    # Red forehead crescent/flame mark
    cv.set(x + 2 + max(0, facing), y + 2, rd[4])

    # Narrow uncanny dark slit fox eyes (y+3)
    cv.set(x + 1, y + 3, kr[0])
    cv.set(x + 4, y + 3, kr[0])

    # Tapered fox cheeks & red whisker markings (y+4)
    cv.set(x + 1, y + 4, rd[4])
    cv.set(x + 2, y + 4, wh[6])
    cv.set(x + 3, y + 4, wh[5])
    cv.set(x + 4, y + 4, rd[3])

    # Narrow pointed fox snout & black/red nose tip (y+5, y+6)
    cv.set(x + 2, y + 5, wh[5])
    cv.set(x + 3, y + 5, cw[3])
    cv.set(x + 2 + (1 if facing > 0 else 0), y + 6, kr[1])


def gen_foxmask_tree_eerie() -> None:
    """
    Uncanny Japanese folklore dead/twisted tree hung with white painted fox masks
    (kitsune-men), fluttering crimson ribbons, and talismans (32x48, 2x3, Class C).
    - Class C: 3/4 gnarled root flare with back roots higher/darker (y=37..40) and front
      roots lower/brighter (y=41..45), sinuous furrowed dead hinoki trunk & bare twisted limbs,
      shimenawa belt, crimson ribbons, ofuda, and 3 eerie white painted fox masks!
    """
    cv = Canvas(32, 48)
    dw = P["darkwood"]
    wd = P["wood"]
    ch = P["cha"]
    kr = P["kuro"]
    sw = P["straw"]
    rd = P["red"]
    mp = P["maple"]
    ms = P["moss"]
    ap = P["asphalt"]

    # 1. Ground Shadow & 3/4 Gnarled Root Mound (y=38..46)
    cv.hline(5, 27, 46, ap[0])
    cv.hline(4, 28, 45, ap[1])
    cv.hline(7, 25, 44, ap[1])

    # Back roots (higher y=38..41, darker tones for 3/4 depth)
    for rx, ry in [
        (9, 39), (10, 38), (11, 38), (8, 40), (7, 40),
        (20, 38), (21, 39), (22, 39), (23, 40), (24, 40),
    ]:
        cv.set(rx, ry, dw[1])
        cv.set(rx, ry + 1, dw[0])
    draw_moss_patch(cv, 8, 40, [(0, 0, 2), (1, 0, 3), (2, 1, 1)])
    draw_moss_patch(cv, 22, 40, [(0, 0, 1), (1, 0, 2), (0, 1, 2)])

    # Main Sinuous Twisted Dead Tree Trunk (y=12..43)
    # Centerline bends organically: x_mid shifts from 15 (base) -> 13 (mid) -> 16 (upper)
    for y in range(13, 44):
        if y >= 39:
            half_w = 4 + (y - 39)
            cx = 15
        elif y >= 28:
            half_w = 4
            cx = 14 if y < 35 else 15
        elif y >= 19:
            half_w = 3
            cx = 14
        else:
            half_w = 3
            cx = 15
        x0, x1 = cx - half_w, cx + half_w
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                col = dw[0]
            elif x == x0 + 1:
                col = wd[3] if y % 5 != 0 else dw[3]
            elif x == x0 + 2:
                col = ch[4] if (y + x) % 4 != 0 else dw[2]
            elif (x + y // 3) % 3 == 0:
                col = dw[1]                  # twisted bark furrow
            else:
                col = dw[3] if x <= cx else dw[2]
            cv.set(x, y, col)

    # Flaring foreground claw-like roots (y=42..45, brighter top ridge!)
    # Left front root claw (x=4..12, y=42..45)
    for step, (rx, ry) in enumerate([(12, 42), (10, 43), (8, 43), (6, 44), (4, 45)]):
        cv.set(rx, ry, wd[3] if step < 4 else dw[3])
        cv.set(rx + 1, ry, ch[4] if step < 3 else dw[2])
        cv.set(rx, ry + 1, dw[0])
    # Center-front root toe (x=14..17, y=43..45)
    cv.hline(14, 16, 44, wd[3])
    cv.hline(14, 17, 45, dw[1])
    # Right front root claw (x=18..27, y=42..45)
    for step, (rx, ry) in enumerate([(18, 42), (20, 43), (22, 43), (24, 44), (26, 45)]):
        cv.set(rx, ry, dw[3])
        cv.set(rx - 1, ry, wd[2])
        cv.set(rx, ry + 1, dw[0])

    # Dark eerie hollow knot-hole in lower trunk (x=14..16, y=33..36)
    cv.rect(14, 33, 16, 36, kr[0])
    cv.set(13, 34, dw[4])
    cv.set(17, 34, dw[1])

    # 2. Gnarled Crooked Dead Branches & Jagged Twigs (y=2..24)
    def draw_branch(pts: list[tuple[int, int, int]]) -> None:
        """pts = [(x, y, thickness)]"""
        for bx, by, th in pts:
            cv.set(bx, by, wd[3])
            cv.set(bx, by - 1, dw[1])
            if th >= 2:
                cv.set(bx, by + 1, dw[2])
                cv.set(bx, by + 2, dw[0])
            else:
                cv.set(bx, by + 1, dw[0])

    # Left sweeping crooked bough (from (13, 18) out to (2, 10))
    draw_branch([
        (12, 17, 2), (11, 16, 2), (10, 15, 2), (9, 14, 2), (8, 13, 2),
        (7, 12, 2), (6, 12, 2), (5, 11, 1), (4, 10, 1), (3, 9, 1), (2, 8, 1),
    ])
    # Left lower twig fork
    draw_branch([(7, 13, 1), (5, 13, 1), (3, 14, 1)])
    # Upper-left dead spire branch (from (14, 13) up to (9, 3))
    draw_branch([
        (14, 12, 2), (13, 10, 2), (13, 8, 2), (12, 7, 1), (11, 5, 1), (10, 4, 1), (9, 2, 1),
    ])
    cv.set(14, 5, dw[2])
    cv.set(15, 4, dw[1])
    # Upper-right sweeping bough (from (16, 14) out to (29, 7))
    draw_branch([
        (17, 13, 2), (18, 12, 2), (19, 11, 2), (20, 10, 2), (21, 9, 2),
        (22, 9, 2), (23, 8, 2), (24, 8, 2), (25, 7, 1), (26, 7, 1), (27, 6, 1), (29, 5, 1),
    ])
    # Upper-right claw fork reaching up
    draw_branch([(21, 8, 1), (20, 6, 1), (21, 4, 1), (22, 3, 1)])
    # Mid-right crooked limb (from (17, 22) out to (28, 20))
    draw_branch([
        (18, 22, 2), (19, 21, 2), (20, 21, 2), (22, 20, 1), (24, 20, 1), (26, 21, 1), (28, 22, 1),
    ])

    # Eerie hanging lichen/moss wisps on dead branches
    for lx, ly in [(4, 11), (11, 8), (27, 8), (28, 9), (26, 22)]:
        cv.set(lx, ly, ms[2])
        cv.set(lx, ly + 1, ms[1])

    # 3. Shimenawa Rope Bound Around Trunk + Fluttering Crimson Ribbons & Ofuda (y=27..31)
    for x in range(11, 19):
        twist = x % 2
        cv.set(x, 28, sw[4] if twist == 0 else sw[3])
        cv.set(x, 29, sw[2] if twist == 0 else sw[4])
        cv.set(x, 30, dw[0])
    draw_shide(cv, 11, 30, tattered=True)
    draw_ofuda_v(cv, 15, 29, h=5, bright=True)

    # Long fluttering crimson cloth ribbons tied to upper branches!
    # Left branch crimson streamer (x=10..11, y=16..24)
    for dy, dx in enumerate([0, 0, -1, -1, 0, 0, -1]):
        cv.set(10 + dx, 17 + dy, rd[4] if dy % 2 == 0 else mp[3])
    # Top-center branch crimson ribbon (x=13, y=9..14)
    for dy in range(5):
        cv.set(15 + (dy % 2), 8 + dy, rd[3] if dy < 3 else mp[2])

    # 4. Three Uncanny White Painted Fox Masks (Kitsune-men)!
    # Mask 1: Hanging by red silk cord from left bough (x=3..8, y=15..21)
    cv.vline(6, 13, 15, rd[3])               # crimson hanging cord
    draw_kitsune_mask(cv, 3, 15, facing=-1)
    # Fluttering crimson ribbon tail below Mask 1
    cv.set(5, 22, rd[4])
    cv.set(4, 23, rd[3])
    cv.set(4, 24, mp[2])

    # Mask 2: Hanging from upper-right bough (x=22..27, y=11..17)
    cv.vline(24, 9, 11, rd[3])               # crimson hanging cord
    draw_kitsune_mask(cv, 22, 11, facing=1)
    cv.set(25, 18, rd[4])
    cv.set(26, 19, mp[3])

    # Mask 3: Mounted eerily over mid-right trunk fork (x=17..22, y=22..28)
    draw_kitsune_mask(cv, 17, 22, facing=0)
    # Crimson cord & hanging ofuda beside Mask 3
    cv.set(20, 29, rd[4])
    cv.set(21, 30, rd[3])
    cv.set(21, 31, mp[3])
    cv.set(22, 32, mp[2])
    draw_ofuda_v(cv, 24, 22, h=5, bright=True)

    cv.save("jp-j03-foxmask-tree-eerie")


# ---------------------------------------------------------------------------
# 5. jp-j03-broken-lantern-st (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def draw_fern_cluster(cv: Canvas, cx: int, cy: int, scale: int = 1) -> None:
    """Draw serrated wild forest fern fronds radiating from (cx, cy)."""
    fl = P["foliage"]
    gn = P["green"]
    ms = P["moss"]
    # Arching fronds: left, up-left, up-right, right
    fronds = [
        [(-1, 0, 2), (-2, -1, 3), (-3, -1, 4), (-4, 0, 3), (-2, 0, 1)],
        [(0, -1, 2), (-1, -2, 4), (-1, -3, 5), (-2, -4, 4), (0, -2, 1)],
        [(1, -1, 2), (1, -2, 3), (2, -3, 4), (3, -3, 3), (2, -1, 1)],
        [(1, 0, 1), (2, 0, 3), (3, 1, 4), (4, 1, 2)],
    ]
    cv.set(cx, cy, fl[1])
    for frond in fronds:
        for dx, dy, s in frond:
            if scale == 1 and abs(dx) > 3:
                continue
            col = fl[min(5, s)] if (dx + dy) % 2 == 0 else gn[min(3, max(1, s - 1))]
            cv.set(cx + dx, cy + dy, col)
    cv.set(cx, cy - 1, ms[3])


def gen_broken_lantern_st() -> None:
    """
    Toppled mossy stone shrine lantern head and cracked weathered guardian-lion
    pedestal lying amid wild forest ferns (32x32, 2x2, Class C).
    - Class C 3/4 ruin composition:
      - Back-left (x=3..15, y=7..22): Cracked stone guardian-lion (komainu) pedestal
        with 4px 3/4 fractured stone top plane + remaining broken stone lion paws & tail stump!
      - Front-right (x=13..29, y=13..28): Toppled stone tōrō lantern head (hexagonal kasa
        umbrella roof + hollow cracked hibukuro fire-box lying tilted on mossy ground).
      - Wild serrated forest ferns framing back, gap, and foreground corners.
    """
    cv = Canvas(32, 32)
    ib = P["ibushi"]
    st = P["stone"]
    kw = P["kawara"]
    kr = P["kuro"]
    ms = P["moss"]
    ap = P["asphalt"]

    # Background wild forest ferns (higher y=8..13 for 3/4 depth)
    draw_fern_cluster(cv, 5, 10, scale=2)
    draw_fern_cluster(cv, 19, 10, scale=2)
    draw_fern_cluster(cv, 26, 12, scale=1)

    # Ground shadows under back pedestal & front toppled lantern
    cv.hline(3, 17, 23, ap[0])
    cv.hline(12, 30, 29, ap[0])
    cv.hline(13, 29, 28, ap[1])

    # 1. Back-Left Cracked Guardian-Lion (Komainu) Stone Pedestal (x=3..15, y=6..22)
    # 4px 3/4 rectangular stone pedestal top surface (y=11..14)
    for y in range(11, 15):
        for x in range(3, 16):
            if x in (3, 15) or y == 11:
                col = kr[1]
            elif y == 14:
                col = st[5] if x < 12 else ib[4]     # 1px sunlit front stone bevel
            else:
                col = ib[4] if (x + y) % 3 != 0 else st[3]
            cv.set(x, y, col)

    # Broken stone Komainu guardian-lion lower body & forepaws atop pedestal (y=6..12)!
    # Curled stone lion chest/mane stump & jagged diagonal break across torso (x=5..13, y=6..11)
    cv.rect(6, 8, 12, 11, ib[3])
    cv.hline(7, 10, 7, st[4])                # jagged pale stone break plane!
    cv.set(8, 6, st[5])
    cv.set(11, 7, ib[4])
    cv.set(6, 8, st[5])                      # carved stone lion mane curl on left
    cv.set(6, 9, ib[5])
    cv.set(12, 9, kr[1])
    # Two carved stone lion forepaws planted firmly on front of plinth (x=5..7 & x=9..11, y=10..12)
    for px in (5, 9):
        cv.rect(px, 10, px + 1, 12, st[4])
        cv.set(px, 10, st[5])                # sunlit stone paw knuckle
        cv.set(px + 2, 11, kr[1])            # deep paw separation shadow
    # Curled stone tail stump at back-right (x=12..14, y=8..11)
    cv.vline(13, 8, 10, ib[4])
    cv.set(14, 9, kr[1])

    # Cracked vertical stone pedestal body (x=3..15, y=15..22)
    for y in range(15, 23):
        for x in range(3, 16):
            if x in (3, 15) or y == 22:
                col = kr[0]
            elif (x - y == -7) or (x - y == -6 and y in (17, 18)):
                col = kr[0]                  # deep diagonal fracture splitting pedestal!
            elif y == 15:
                col = ib[1]                  # under-molding shadow
            elif 5 <= x <= 13 and 17 <= y <= 20 and x - y != -7:
                # Recessed carved panel on pedestal front
                col = ib[2] if x < 11 else ib[1]
            else:
                col = ib[3] if x < 12 else ib[2]
            cv.set(x, y, col)

    # Moss cushions growing over cracked pedestal
    draw_moss_patch(cv, 4, 13, [(0, 0, 3), (1, 0, 4), (0, 1, 2), (1, 2, 2), (0, 3, 1)])
    draw_moss_patch(cv, 11, 11, [(0, 0, 2), (1, 0, 3)])

    # Shattered stone lion head/fragment rubble on ground at (x=6..10, y=24..27)
    cv.rect(6, 24, 9, 26, ib[3])
    cv.set(6, 24, st[5])
    cv.set(7, 24, st[4])
    cv.set(9, 26, kr[1])
    cv.hline(6, 9, 27, ap[0])

    # 2. Front-Right Toppled Mossy Stone Lantern Head (Tōrō Kasa + Hibukuro, x=12..30, y=13..28)
    # Crisp dark occlusion border separating foreground fallen lantern from back pedestal!
    # Left part: Toppled hollow carved Hibukuro fire-box (x=12..19, y=18..27)
    for y in range(18, 28):
        for x in range(12, 20):
            if x == 12 or y in (18, 27):
                col = kr[0]
            elif y in (19, 20):
                # 3/4 top stone facet of the fallen fire-box
                col = st[5] if y == 20 and x < 18 else ib[4]
            elif 14 <= x <= 17 and 22 <= y <= 25:
                # Hollow dark lantern flame window with stone mullion bar!
                col = ib[2] if (x == 16 and y == 23) else kr[0]
            else:
                col = ib[3] if x < 17 else ib[2]
            cv.set(x, y, col)

    # Right part: Flared Hexagonal Pagoda-Umbrella Kasa Roof tilted on its side (x=19..28, y=13..28)!
    kasa_spans = {
        13: (20, 23),
        14: (19, 25),
        15: (19, 26),
        16: (19, 27),
        17: (19, 28),
        18: (19, 28),
        19: (19, 28),
        20: (19, 28),
        21: (19, 28),
        22: (19, 28),
        23: (19, 28),
        24: (19, 27),
        25: (19, 27),
        26: (19, 26),
        27: (19, 25),
        28: (20, 23),
    }
    for y, (kx0, kx1) in kasa_spans.items():
        for x in range(kx0, kx1 + 1):
            if x == kx0:
                # Raised flared eave rim of the stone lantern umbrella roof!
                col = kr[0] if y in (13, 28) else (st[5] if y < 21 else ib[3])
            elif x == kx0 + 1 and 15 <= y <= 26:
                col = kr[1]                  # crisp undercut groove behind kasa eave rim!
            elif x == kx1 or y in (13, 28):
                col = kr[0]
            elif y <= 17:
                # Sunlit upper 3/4 stone facet of hexagonal kasa
                col = ib[6] if (x + y) % 3 != 0 else st[5]
            elif y <= 22:
                if y == 18:
                    col = ib[6]              # sharp hexagonal stone ridge rib!
                else:
                    col = ib[4] if x < 26 else ib[3]
            else:
                if y == 23:
                    col = kr[1]              # lower hexagonal stone rib
                else:
                    col = ib[2] if x < 25 else ib[1]
            cv.set(x, y, col)

    # Carved lotus-bud finial (hōju) tipping right at apex of fallen kasa (x=28..30, y=19..22)
    cv.rect(28, 19, 29, 22, ib[4])
    cv.set(28, 19, ib[6])
    cv.set(30, 20, ib[5])
    cv.set(30, 21, kr[0])

    # Thick forest moss blanketing the top of the fallen stone kasa
    draw_moss_patch(
        cv, 22, 14,
        [(0, 0, 3), (1, 0, 4), (2, 0, 3), (-1, 1, 2), (0, 1, 3), (1, 1, 2), (3, 1, 2), (2, 2, 1)],
    )

    # 3. Foreground Wild Ferns overlapping bases for rich 3/4 depth!
    draw_fern_cluster(cv, 4, 25, scale=1)
    draw_fern_cluster(cv, 28, 26, scale=1)
    draw_moss_patch(cv, 15, 27, [(0, 0, 2), (1, 0, 3), (2, 0, 1)])

    cv.save("jp-j03-broken-lantern-st")


# ---------------------------------------------------------------------------
# 6. jp-j03-lycoris-stele-dark (32x32, 2x2, Class C)
# ---------------------------------------------------------------------------

def draw_higanbana(cv: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """
    Draw a blazing crimson spider lily (higanbana / Lycoris radiata) bloom at (cx, cy)
    with leafless green stalk below and spidery recurved crimson stamens!
    """
    rd = P["red"]
    mp = P["maple"]
    ak = P["aka"]
    fl = P["foliage"]

    # Slender leafless dark-green flower stalk descending 4..5px
    for dy in range(1, 5):
        cv.set(cx, cy + dy, fl[2] if bright else fl[1])

    # Blazing starburst crimson petals & arching spider-like stamens!
    c_core = mp[2] if bright else mp[1]
    c_mid = rd[3] if bright else mp[3]
    c_hi = rd[4] if bright else rd[3]
    c_tip = ak[5] if bright else rd[4]

    cv.set(cx, cy, c_core)
    cv.set(cx - 1, cy, c_hi)
    cv.set(cx + 1, cy, c_mid)
    cv.set(cx, cy - 1, c_hi)
    # Spidery radiating petal curls & long sweeping stamens
    cv.set(cx - 2, cy - 1, c_hi)
    cv.set(cx + 2, cy - 1, c_hi)
    cv.set(cx - 1, cy - 2, c_tip)
    cv.set(cx + 1, cy - 2, c_tip)
    cv.set(cx - 2, cy + 1, c_mid)
    cv.set(cx + 2, cy + 1, c_mid)
    if bright:
        cv.set(cx, cy - 2, rd[4])


def gen_lycoris_stele_dark() -> None:
    """
    Tall moss-streaked ancient dark granite seal stele wrapped in tattered rope and
    encircled by blazing crimson spider lilies (higanbana) (32x32, 2x2, Class C).
    - Back ring of higanbana blooms (y=16..22), ancient rough-hewn dark basalt/granite
      seal stele (x=10..21, y=2..26) with 5px 3/4 beveled stone top crown (y=2..6),
      cinnabar-red engraved occult kanji seal, tattered shimenawa + shide + ofuda,
      and lush foreground ring of blazing scarlet higanbana spider lilies (y=21..29)!
    """
    cv = Canvas(32, 32)
    kr = P["kuro"]
    ib = P["ibushi"]
    ap = P["asphalt"]
    sw = P["straw"]
    rd = P["red"]
    mp = P["maple"]
    ms = P["moss"]
    fl = P["foliage"]

    # Ground shadow ring
    cv.hline(5, 27, 29, ap[0])
    cv.hline(4, 28, 28, ap[1])
    cv.hline(7, 25, 27, ap[1])

    # 1. Back Half of Encircled Crimson Spider Lilies (rooted around stele base flanks, y=19..24)
    draw_higanbana(cv, 4, 20, bright=False)
    draw_higanbana(cv, 8, 19, bright=False)
    draw_higanbana(cv, 23, 19, bright=False)
    draw_higanbana(cv, 27, 20, bright=False)

    # 2. Ancient Dark Granite Seal Stele (x=10..21, y=2..26)
    # 5px 3/4 rough-hewn pointed dark granite crown/top bevel (y=2..6)
    crown_spans = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (10, 21),
        6: (10, 21),
    }
    for y, (x0, x1) in crown_spans.items():
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 2:
                col = kr[0]
            elif y == 6:
                col = ib[4] if x < 18 else kr[3]     # 1px front top bevel edge!
            else:
                col = kr[4] if x < 16 else kr[3]
            cv.set(x, y, col)

    # Tall vertical dark basalt/granite stele face (x=10..21, y=7..26)
    for y in range(7, 27):
        for x in range(10, 22):
            if x in (10, 21) or y == 26:
                col = kr[0]
            elif x == 11:
                col = kr[3] if y % 4 != 0 else kr[2] # left stone chamfer
            elif x == 20:
                col = kr[1]                          # right shaded chamfer
            elif (x == 18 and y in (8, 9, 10)) or (x == 19 and y == 10):
                col = kr[0]                          # weathered rock crack
            else:
                col = kr[2] if (x + y * 2) % 5 != 0 else ap[2]
            cv.set(x, y, col)

    # Engraved ancient cinnabar-red occult Sanskrit/Bonji seal glyph down center (x=14..17, y=8..22)
    glyph_pixels = [
        (15, 8, 4), (16, 8, 3),
        (14, 9, 3), (17, 9, 2),
        (15, 10, 4), (16, 10, 4),
        (15, 11, 3),
        # (y=12..14 covered by shimenawa)
        (15, 16, 4), (16, 16, 3),
        (14, 17, 3), (15, 17, 4),
        (15, 18, 3), (16, 19, 4),
        (15, 20, 3), (15, 21, 2),
    ]
    for gx, gy, r_idx in glyph_pixels:
        cv.set(gx, gy, rd[r_idx])

    # Moss streaks creeping down the ancient dark stone crown & left flank!
    draw_moss_patch(
        cv, 12, 4,
        [(0, 0, 3), (1, 0, 4), (2, 1, 3), (-1, 1, 2), (0, 2, 2), (-1, 3, 2), (-1, 4, 1), (-1, 6, 2)],
    )
    draw_moss_patch(cv, 19, 18, [(0, 0, 1), (0, 1, 2), (-1, 2, 1)])

    # Tattered braided shimenawa rope bound around upper-mid stele (x=9..22, y=12..14)
    for x in range(9, 23):
        twist = x % 2
        if x in (9, 22):
            cv.set(x, 13, sw[2])
        else:
            cv.set(x, 12, sw[4] if twist == 0 else sw[3])
            cv.set(x, 13, sw[2] if twist == 0 else sw[4])
            cv.set(x, 14, kr[0])
    # Torn hanging shide & weathered ofuda on the stele
    draw_shide(cv, 12, 14, tattered=True)
    draw_ofuda_v(cv, 17, 14, h=5, bright=True)

    # 3. Lush Foreground Ring of Blazing Crimson Spider Lilies (Higanbana, y=22..28)!
    # Dark narrow arching higanbana basal grass blades around soil base
    for gx, gy in [(5, 26), (8, 27), (12, 27), (15, 28), (19, 27), (23, 27), (27, 26)]:
        cv.set(gx, gy, fl[1])
        cv.set(gx + 1, gy - 1, fl[2])

    for hx, hy in [(5, 23), (10, 25), (15, 25), (21, 25), (26, 23)]:
        draw_higanbana(cv, hx, hy, bright=True)

    cv.save("jp-j03-lycoris-stele-dark")


# ---------------------------------------------------------------------------
# 7. jp-j03-occult-candle-altar (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def gen_occult_candle_altar() -> None:
    """
    Eerie dark-wood abandoned shrine ritual altar table with melting tall white candles,
    sacred mirror, salt cones, and paper talismans (32x32, 2x2, Class A).
    - Class A: 7px deep flat 3/4 dark-cedar tabletop (x=3..28, y=11..17) with strictly
      vertical side edges, 1px front lip (y=18), 1px apron undercut shadow (y=19),
      3/4 front & recessed back legs (y=20..29), purple-crimson occult altar cloth plastered
      with ofuda, topped with sacred bronze/silver mirror (shinkyō), melting white wax
      candles with flickering flames, and twin white morishio salt cones!
    """
    cv = Canvas(32, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    kr = P["kuro"]
    ik = P["ink"]
    mp = P["maple"]
    rd = P["red"]
    wh = P["white"]
    cw = P["coolwhite"]
    cm = P["cream"]
    sl = P["steel"]
    gl = P["glass"]
    sw = P["straw"]
    yl = P["yellow"]
    og = P["orange"]
    ap = P["asphalt"]

    # Ground contact shadow
    cv.hline(3, 29, 30, ap[0])
    cv.hline(4, 28, 29, ap[1])

    # 1. Class A Dark-Wood Ritual Altar Table (x=3..28, y=11..29)
    # Strictly straight vertical side edges x=3 and x=28 (zero trapezoid!)
    cv.hline(3, 28, 11, dw[0])               # rear tabletop edge
    for y in range(12, 18):
        for x in range(3, 29):
            if x in (3, 28):
                col = dw[0]
            elif y == 14 and x % 4 != 0:
                col = dw[2]                  # subtle plank join seam on tabletop
            else:
                col = dw[4] if (x < 21 and y < 17) else dw[3]
            cv.set(x, y, col)

    # Crisp 1px sunlit front tabletop lip (y=18) + 1px deep under-lip shadow (y=19)
    cv.hline(3, 28, 18, wd[4])
    cv.set(3, 18, dw[1])
    cv.set(28, 18, dw[1])
    cv.hline(4, 27, 19, dw[0])

    # Carved ritual apron rail (y=20..21) & 3/4 offset front/back legs (y=20..29)
    cv.hline(4, 27, 20, dw[3])
    cv.hline(4, 27, 21, dw[1])

    # Recessed inner/back legs (darker, stopping at y=27 for true 3/4 depth!)
    for bx in (8, 22):
        cv.vline(bx, 21, 27, dw[1])
        cv.vline(bx + 1, 21, 27, dw[0])
    # Horizontal lower leg stretchers connecting front & back legs
    cv.hline(6, 9, 26, dw[1])
    cv.hline(22, 25, 26, dw[1])

    # Foreground outer ritual legs (x=4..6 and x=25..27, y=20..29)
    for lx in (4, 25):
        for y in range(20, 30):
            cv.set(lx, y, dw[0])
            cv.set(lx + 1, y, wd[3] if lx == 4 else dw[3])
            cv.set(lx + 2, y, dw[2] if lx == 4 else dw[0])
        cv.hline(lx, lx + 2, 29, dw[0])

    # 2. Occult Dark-Crimson / Indigo Ritual Cloth Runner & Hanging Ofuda (x=11..20, y=15..27)
    # Draped across front half of 3/4 tabletop (y=15..17) and hanging down front (y=18..27)
    for y in range(15, 28):
        for x in range(11, 21):
            if y == 27 and x in (11, 20):
                continue                     # pointed brocade hem corners
            if x in (11, 20):
                col = ik[0]
            elif y == 18:
                col = mp[4]                  # cloth fold highlight over front table edge!
            elif y < 18:
                col = mp[2] if (x + y) % 2 == 0 else ik[2]
            else:
                col = ik[1] if y == 19 else (mp[2] if x < 17 else ik[1])
            cv.set(x, y, col)
    # Frayed golden-straw hem thread at y=27
    for x in range(12, 20, 2):
        cv.set(x, 27, sw[3])

    # Three hanging paper ofuda talismans sealing the front of the altar!
    draw_ofuda_v(cv, 7, 20, h=5, bright=False)
    draw_ofuda_v(cv, 14, 20, h=6, bright=True)
    draw_ofuda_v(cv, 21, 20, h=5, bright=False)

    # 3. Sacred Circular Bronze/Silver Mirror (Shinkyō, x=11..20, y=3..14) on Carved Stand
    # Dark carved wooden cloud-wave mirror stand on tabletop (x=11..20, y=11..14)
    cv.hline(12, 19, 14, dw[0])              # stand shadow on tabletop
    cv.hline(11, 20, 13, wd[3])
    cv.hline(12, 19, 12, dw[2])
    cv.set(11, 12, cd[3])                    # carved flame/cloud wing tips of stand
    cv.set(20, 12, cd[2])

    # Circular sacred mirror disc (center=(15.5, 7.5), radius ~4px, y=3..12, x=11..20)
    for y in range(3, 12):
        for x in range(11, 21):
            dx = x - 15.5
            dy = y - 7.5
            r2 = dx * dx + dy * dy
            if r2 <= 18.5:
                if r2 >= 11.5:
                    # Tarnished silver/bronze mirror bezel rim
                    col = sl[5] if (dx + dy < 0) else (sl[3] if dx < 2 else sl[1])
                else:
                    # Eerie dark sky/spirit reflection crossed by cold metallic gleam!
                    if -1.8 <= (dx + dy) <= -0.2:
                        col = cw[5]          # bright diagonal silver reflection!
                    elif 0.0 <= (dx + dy) <= 1.5:
                        col = gl[5]
                    else:
                        col = gl[1] if dy < 1 else gl[0]
                cv.set(x, y, col)

    # 4. Tall Melting White Ritual Candles (Left x=5..8, Right x=23..26)
    candles = [
        (6, 6, 13),                          # Left taller candle (flame at y=2..5)
        (24, 7, 13),                         # Right slightly shorter melted candle (flame at y=3..6)
    ]
    for cx, top_y, base_y in candles:
        # Dark bronze candlestick saucer & pricket base on tabletop (y=13..14)
        cv.hline(cx - 1, cx + 2, 14, dw[0])
        cv.hline(cx - 1, cx + 2, 13, sw[2])
        cv.set(cx, 13, sw[4])
        # Melting white wax shaft (2px wide + dripping wax rivulets!)
        for y in range(top_y, base_y):
            cv.set(cx, y, wh[6] if y % 3 != 0 else wh[5])
            cv.set(cx + 1, y, cw[3] if y > top_y else wh[5])
        # Dripping melted wax blobs down sides!
        cv.set(cx - 1, top_y + 1, wh[5])
        cv.set(cx - 1, top_y + 2, cw[4])
        cv.set(cx + 2, top_y + 2, cw[3])
        cv.set(cx - 1, base_y - 1, wh[5])
        # Dark wick + bright flickering golden-orange candle flame!
        cv.set(cx, top_y - 1, og[4])
        cv.set(cx + 1, top_y - 1, rd[3])
        cv.set(cx, top_y - 2, yl[5])         # bright flame heart
        cv.set(cx + 1, top_y - 2, og[4])
        cv.set(cx, top_y - 3, yl[4])         # flickering flame tip
        cv.set(cx - 1, top_y - 2, og[3])

    # 5. Twin White Purification Salt Cones (Morishio) & Loose Talisman on 3/4 Tabletop!
    for sx in (8, 20):
        # Small dark ritual saucer (y=16) + crisp white salt cone (y=14..15)
        cv.hline(sx, sx + 2, 16, kr[2])
        cv.set(sx, 15, wh[5])
        cv.set(sx + 1, 15, wh[6])
        cv.set(sx + 2, 15, cw[3])
        cv.set(sx + 1, 14, wh[6])            # pointed salt cone apex!

    # Loose red-ink paper ofuda lying flat on front-center tabletop (x=14..17, y=15..16)
    cv.hline(14, 17, 15, cm[5])
    cv.set(15, 15, rd[3])
    cv.set(16, 15, rd[4])
    cv.hline(14, 17, 16, cm[3])

    cv.save("jp-j03-occult-candle-altar")


# ---------------------------------------------------------------------------
# 8. jp-j03-dry-chozuya-leaves (48x32, 3x2, Class A)
# ---------------------------------------------------------------------------

def gen_dry_chozuya_leaves() -> None:
    """
    Neglected abandoned shrine stone purification basin choked with dry brown autumn
    leaves, broken bamboo pipe, and mossy cracks (48x32, 3x2, Class A).
    - Class A: Massive rectangular carved granite chōzubachi basin (x=4..35, y=8..28)
      with strictly straight vertical side walls, 10px deep 3/4 stone rim & dry leaf-choked
      interior cavity (y=8..17), 1px front chipped bevel (y=18), 10px cracked mossy carved
      granite front face (y=19..28), flanked on right by a weathered bamboo standpipe
      with a snapped hanging horizontal bamboo spout (x=31..43, y=3..28) & discarded ladle!
    """
    cv = Canvas(48, 32)
    ib = P["ibushi"]
    st = P["stone"]
    kr = P["kuro"]
    ms = P["moss"]
    fl = P["foliage"]
    sw = P["straw"]
    ch = P["cha"]
    cd = P["cedar"]
    rt = P["rooftile"]
    mp = P["maple"]
    dw = P["darkwood"]
    ap = P["asphalt"]

    # Ground cast shadow & scattered dry autumn leaves around base
    cv.hline(3, 45, 29, ap[0])
    cv.hline(4, 44, 28, ap[1])

    # 1. Class A Carved Granite Chōzubachi Stone Basin (x=4..35, y=8..28)
    # Strictly straight vertical side walls x=4 and x=35!
    # 10px deep 3/4 stone top rim & dry sunken trough (y=8..17)
    for y in range(8, 18):
        for x in range(4, 36):
            if x in (4, 35) or y == 8:
                col = kr[1]
            elif y in (9, 10) or y in (16, 17) or x in (5, 6, 33, 34):
                # Thick 2~3px chiseled granite rim!
                if y == 17:
                    col = ib[5] if x < 28 else ib[4]
                elif x in (5, 6):
                    col = st[4] if y < 15 else ib[5]
                else:
                    col = ib[4] if (x + y) % 4 != 0 else st[3]
            else:
                # Dry hollow interior cavity (x=7..32, y=11..15)
                # Inner rear/left stone shadow drop at y=11 and x=7..8
                if y == 11 or x == 7:
                    col = kr[0]
                elif y == 12 and x % 3 == 0:
                    col = ib[1]              # exposed dry dark granite bottom patch
                else:
                    # Choked with heaped dry brown, russet, ochre & withered crimson autumn leaves!
                    leaf_hash = (x * 5 + y * 7) % 9
                    if leaf_hash in (0, 1):
                        col = ch[4]          # dry brown oak/zelkova leaf
                    elif leaf_hash == 2:
                        col = ch[5]          # curled tan leaf edge
                    elif leaf_hash == 3:
                        col = ch[2]          # dark leaf shadow pocket
                    elif leaf_hash == 4:
                        col = rt[4]          # ochre-orange dry leaf
                    elif leaf_hash == 5:
                        col = mp[3]          # withered dark-crimson maple leaf
                    elif leaf_hash == 6:
                        col = sw[3]          # dry yellowish-brown leaf
                    elif leaf_hash == 7:
                        col = cd[3]
                    else:
                        col = dw[2]
            cv.set(x, y, col)

    # Extra dry leaves spilling slightly over the front/left stone rim!
    for lx, ly, lcol in [
        (11, 16, ch[4]), (12, 16, rt[4]), (12, 17, ch[3]),
        (25, 16, mp[3]), (26, 16, ch[5]), (27, 17, ch[3]),
    ]:
        cv.set(lx, ly, lcol)

    # Crisp 1px front stone bevel (y=18) with a broken chipped notch at x=19..21!
    for x in range(4, 36):
        if x in (4, 35):
            col = kr[0]
        elif 19 <= x <= 21:
            col = kr[1]                      # chipped missing stone chunk on rim!
        else:
            col = st[5] if x < 27 else ib[4]
        cv.set(x, 18, col)

    # 10px Vertical Rough-Hewn Granite Front Wall (y=19..28) with Cracks, Moss & Faded Kanji
    for y in range(19, 29):
        for x in range(4, 36):
            if x in (4, 35) or y == 28:
                col = kr[0]
            elif y == 19:
                col = ib[1] if not (19 <= x <= 21) else ib[3]
            # Jagged structural cracks descending from chipped notch & right corner!
            elif (x == 20 and y in (19, 20, 21)) or (x == 21 and y in (21, 22, 23)) or (x == 22 and y in (23, 24, 25)):
                col = kr[0]
            elif (x == 10 and y in (23, 24)) or (x == 11 and y in (24, 25, 26)):
                col = kr[0]
            elif x <= 6:
                col = ib[3]                  # left sunlit corner block
            elif x >= 32:
                col = ib[1]                  # right shaded corner block
            else:
                col = ib[2] if (x * 3 + y * 2) % 5 != 0 else st[2]
            cv.set(x, y, col)

    # Faded engraved shrine purification kanji relief (`奉納` / `洗` motif at x=15..18, y=21..25)
    for kx, ky in [(15, 21), (17, 21), (16, 22), (15, 23), (16, 23), (17, 23), (15, 25), (17, 25)]:
        cv.set(kx, ky, kr[1])

    # Creeping damp moss patches along cracks, corners, and top rim
    draw_moss_patch(cv, 6, 9, [(0, 0, 3), (1, 0, 4), (2, 0, 2), (0, 1, 2), (1, 1, 1)])
    draw_moss_patch(cv, 31, 15, [(0, 0, 2), (1, 0, 3), (2, 1, 2), (1, 1, 1)])
    draw_moss_patch(cv, 6, 24, [(0, 0, 2), (1, 1, 3), (0, 2, 2), (2, 2, 3), (3, 3, 1)])
    draw_moss_patch(cv, 22, 25, [(0, 0, 1), (1, 0, 2), (1, 1, 3), (2, 1, 2)])

    # 2. Broken Bamboo Water Standpipe (Kakei) at Right (x=30..43, y=3..28) — Completely Dry!
    # Upright weathered bamboo post (x=39..41, y=3..28)
    for y in range(3, 29):
        if y == 3:
            cv.hline(39, 41, y, sw[3])       # dry bamboo top cut
        elif y == 28:
            cv.hline(39, 41, y, kr[0])
        elif y in (9, 16, 23):
            # Bamboo node rings (fushi)
            cv.set(39, y, sw[3])
            cv.set(40, y, ms[3])
            cv.set(41, y, fl[1])
        else:
            cv.set(39, y, ms[3])
            cv.set(40, y, ms[2])
            cv.set(41, y, fl[0])

    # Right half of horizontal bamboo cross-arm still tied to post (x=36..43, y=6..8)
    for x in range(36, 44):
        cv.set(x, 6, ms[3] if x != 36 else sw[4])
        cv.set(x, 7, ms[2] if x != 36 else sw[3])
        cv.set(x, 8, fl[0])
    # Black hemp cord lashing cross-arm to upright post (x=39..41, y=6..8)
    cv.rect(39, 6, 41, 8, kr[1])
    cv.set(39, 6, kr[3])

    # Snapped left half of bamboo spout dangling down crookedly over basin rim! (x=29..35, y=8..14)
    # Frayed black hemp twine holding the snapped spout piece
    cv.set(36, 8, kr[1])
    cv.set(35, 9, kr[2])
    for step, (bx, by) in enumerate([(35, 10), (34, 10), (33, 11), (32, 12), (31, 12), (30, 13), (29, 14)]):
        # Splintered pale bamboo pith at snapped right end (step 0) & dry empty mouth (step 6)
        if step in (0, 6):
            cv.set(bx, by, sw[4])
            cv.set(bx, by + 1, kr[0])        # hollow dry spout opening (zero water!)
        else:
            cv.set(bx, by, ms[3])
            cv.set(bx, by + 1, ms[1])
            cv.set(bx, by + 2, fl[0])

    # 3. Overturned Broken Wooden Hishaku Ladle & Scattered Dry Autumn Leaves on Ground!
    # Discarded upside-down wooden ladle cup (x=37..39, y=25..27) + snapped handle (x=40..44, y=26..27)
    cv.rect(37, 25, 39, 27, cd[3])
    cv.set(37, 25, cd[5])
    cv.set(39, 27, dw[1])
    cv.set(40, 26, cd[4])
    cv.set(41, 26, cd[3])
    cv.set(43, 27, cd[4])                    # snapped handle fragment!
    cv.set(44, 27, dw[2])

    # Scattered dry fallen autumn leaves on ground left & right of stone basin
    for lx, ly, lcol in [
        (2, 27, ch[4]), (3, 28, rt[4]), (14, 29, mp[3]), (15, 29, ch[4]),
        (28, 29, sw[3]), (36, 28, mp[4]), (42, 28, ch[4]), (45, 27, rt[3]),
    ]:
        cv.set(lx, ly, lcol)

    cv.save("jp-j03-dry-chozuya-leaves")


# ---------------------------------------------------------------------------
# 9. jp-j03-barrier-stakes-jp (48x32, 3x2, Class C)
# ---------------------------------------------------------------------------

def draw_bamboo_stake(cv: Canvas, x: int, top_y: int, bot_y: int, front: bool = True) -> None:
    """
    Draw a 3px-wide sharpened green bamboo exorcism stake (x..x+2, top_y..bot_y)
    with oblique pale bamboo pith spear-cut at top, horizontal bamboo nodes,
    bound red-ink ofuda band, and mossy soil tuft at base.
    """
    gn = P["green"]
    fl = P["foliage"]
    ms = P["moss"]
    cm = P["cream"]
    sw = P["straw"]
    rd = P["red"]
    sl = P["soil"]
    kr = P["kuro"]
    ap = P["asphalt"]

    c_hi = gn[3] if front else gn[2]
    c_mid = fl[4] if front else fl[3]
    c_sh = fl[1] if front else fl[0]

    # Ground shadow & mossy soil mound where stake is driven in (bot_y-1 .. bot_y+1)
    cv.hline(x - 2, x + 4, bot_y + 1, ap[0])
    cv.hline(x - 2, x + 3, bot_y, sl[1])
    cv.set(x - 1, bot_y - 1, ms[2] if front else ms[1])
    cv.set(x + 3, bot_y, sl[0])
    # Tiny white ritual salt scatter at stake base
    cv.set(x + 2, bot_y, P["white"][4] if front else P["coolwhite"][2])

    # Sharpened oblique diagonal spear-cut bamboo top (top_y .. top_y+3)
    # Reveals bright cream inner bamboo wall & hollow dark pith center!
    cv.set(x, top_y, cm[6] if front else cm[5])
    cv.set(x, top_y + 1, cm[5])
    cv.set(x + 1, top_y + 1, sw[4])
    cv.set(x, top_y + 2, cm[5])
    cv.set(x + 1, top_y + 2, kr[1])          # hollow dark bamboo bore!
    cv.set(x + 2, top_y + 2, sw[3])
    cv.set(x, top_y + 3, c_hi)
    cv.set(x + 1, top_y + 3, cm[4])
    cv.set(x + 2, top_y + 3, c_sh)

    # Cylindrical green bamboo culm shaft (top_y+4 .. bot_y-1)
    for y in range(top_y + 4, bot_y):
        if (y - top_y) % 6 == 0:
            # Raised bamboo node ring (fushi)
            cv.set(x, y, ms[5] if front else ms[4])
            cv.set(x + 1, y, c_hi)
            cv.set(x + 2, y, fl[2])
        else:
            cv.set(x, y, c_hi)
            cv.set(x + 1, y, c_mid)
            cv.set(x + 2, y, c_sh)

    # Red-ink paper ofuda seal wrapped directly around stake mid-shaft!
    oy = top_y + 8
    for dy in range(4):
        cv.set(x, oy + dy, cm[5] if front else cm[4])
        cv.set(x + 1, oy + dy, rd[3] if dy in (1, 2) else cm[4])
        cv.set(x + 2, oy + dy, cm[2])


def gen_barrier_stakes_jp() -> None:
    """
    Four sharpened green bamboo exorcism barrier stakes linked by sacred cord and
    fluttering crimson-lettered paper ofuda seals (48x32, 3x2, Class C).
    - Class C 3/4 Kekkai (four-corner ritual perimeter):
      - Back pair of bamboo stakes higher & slightly darker: x=11..13 (y=2..20) & x=34..36 (y=2..20)
      - Front pair of bamboo stakes lower & brighter: x=4..6 (y=8..28) & x=41..43 (y=8..28)
      - Linked in a complete 4-sided 3/4 perimeter loop by braided sacred straw-and-crimson cord,
        hung with fluttering crimson-runed paper ofuda talismans & crisp white shide!
    """
    cv = Canvas(48, 32)
    sw = P["straw"]
    rd = P["red"]
    cm = P["cream"]
    wh = P["white"]
    kr = P["kuro"]

    # 1. Back Sacred Cord & Smaller Hanging Back Ofuda/Shide (x=13..34, y=6..12)
    for x in range(13, 35):
        sag = 1 if 18 <= x <= 29 else 0
        ry = 6 + sag
        cv.set(x, ry, sw[3] if x % 3 != 0 else rd[2])
        cv.set(x, ry + 1, sw[1])

    # Smaller distant hanging ofuda & shide on back cord for unmistakable 3/4 depth!
    for bx in (17, 29):
        for dy in range(4):
            cv.set(bx, 7 + dy, cm[4])
            cv.set(bx + 1, 7 + dy, rd[2] if dy in (1, 2) else cm[3])
    draw_shide(cv, 23, 8, tattered=True)

    # 2. Back Pair of Sharpened Bamboo Stakes (x=11 & x=34, y=2..20)
    draw_bamboo_stake(cv, 11, top_y=2, bot_y=20, front=False)
    draw_bamboo_stake(cv, 34, top_y=2, bot_y=20, front=False)
    # Red binding knots tying cord around back stakes at y=6
    cv.hline(11, 13, 6, rd[3])
    cv.hline(34, 36, 6, rd[3])

    # 3. Left & Right 3/4 Side Perspective Cords Connecting Back Stakes to Front Stakes!
    # Left side cord: (6, 12) -> (11, 6)
    for step, (lx, ly) in enumerate([(6, 12), (7, 11), (8, 10), (9, 9), (10, 7), (11, 6)]):
        cv.set(lx, ly, sw[4] if step % 2 == 0 else rd[3])
        cv.set(lx, ly + 1, sw[2])
    # Hanging side shide on left receding cord (x=8, y=11)
    cv.set(8, 11, wh[5])
    cv.set(9, 12, wh[4])
    cv.set(8, 13, wh[5])

    # Right side cord: (36, 6) -> (41, 12)
    for step, (rx, ry) in enumerate([(36, 6), (37, 7), (38, 9), (39, 10), (40, 11), (41, 12)]):
        cv.set(rx, ry, sw[4] if step % 2 == 0 else rd[3])
        cv.set(rx, ry + 1, sw[2])
    cv.set(39, 11, wh[4])
    cv.set(38, 12, wh[5])
    cv.set(39, 13, wh[3])

    # 4. Foreground Main Sacred Braided Cord (x=6..41, y=12..16)
    for x in range(6, 42):
        dist = abs(x - 23.5)
        sag = 3 if dist < 6 else (2 if dist < 12 else (1 if dist < 16 else 0))
        ry = 12 + sag
        twist = (x // 2) % 3
        top_c = rd[3] if twist == 0 else (sw[5] if twist == 1 else sw[4])
        bot_c = sw[3] if twist != 0 else sw[2]
        cv.set(x, ry, top_c)
        cv.set(x, ry + 1, bot_c)

    # 5. Fluttering Foreground Crimson-Lettered Paper Ofuda Seals & White Shide!
    # Three crisp 3x6 paper ofuda talismans fluttering from the front cord
    draw_ofuda_v(cv, 15, 15, h=6, bright=True)
    draw_ofuda_v(cv, 22, 16, h=6, bright=True)
    draw_ofuda_v(cv, 30, 15, h=6, bright=True)
    # Small red binding clips at top of each hanging ofuda
    for rx in (16, 23, 31):
        cv.set(rx, 15 if rx != 23 else 16, rd[4])

    # Two crisp white zigzag shide flanking the ofuda on the front cord
    draw_shide(cv, 10, 14, tattered=False)
    draw_shide(cv, 36, 14, tattered=False)

    # 6. Front Pair of Sharpened Green Bamboo Stakes (x=4 & x=41, y=8..28)
    draw_bamboo_stake(cv, 4, top_y=8, bot_y=28, front=True)
    draw_bamboo_stake(cv, 41, top_y=8, bot_y=28, front=True)
    # Crisp crimson cord wraps tying the perimeter rope at y=12..13 on front stakes
    for fx in (4, 41):
        cv.hline(fx, fx + 2, 12, rd[4])
        cv.hline(fx, fx + 2, 13, rd[2])
        cv.set(fx + 2, 13, kr[1])

    cv.save("jp-j03-barrier-stakes-jp")


# ---------------------------------------------------------------------------
# 10. jp-j03-willowisp-shrine (32x32, 2x2, Class A)
# ---------------------------------------------------------------------------

def draw_kitsunebi_wisp(cv: Canvas, cx: int, cy: int, lean: int = 1) -> None:
    """
    Draw a luminous cyan-blue foxfire spirit wisp (kitsunebi) centered around (cx, cy)
    using pure binary-alpha (255) layered pixel flame tongues (no semi-transparency!).
    lean: +1 curls slightly right, -1 curls slightly left.
    """
    gl = P["glass"]
    tl = P["teal"]
    cw = P["coolwhite"]
    wh = P["white"]

    # Outer deep midnight cyan-teal pixel flame silhouette (10px tall, teardrop + twin curling tips)
    outer_pts = [
        (0, 3), (-1, 3), (1, 3),
        (-2, 2), (2, 2), (-3, 1), (3, 1),
        (-3, 0), (3, 0), (-3, -1), (3, -1),
        (-2, -2), (2, -2), (-2, -3), (2, -3),
        (-1, -4), (1, -4), (0, -5), (lean, -6),
        (-lean, -5), (lean * 2, -4),
    ]
    for dx, dy in outer_pts:
        cv.set(cx + dx, cy + dy, gl[2] if dy > -3 else tl[2])

    # Mid vibrant electric cyan flame body
    mid_pts = [
        (-1, 2), (0, 2), (1, 2),
        (-2, 1), (-1, 1), (0, 1), (1, 1), (2, 1),
        (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0),
        (-2, -1), (-1, -1), (0, -1), (1, -1), (2, -1),
        (-1, -2), (0, -2), (1, -2),
        (-1, -3), (0, -3), (lean, -3),
        (0, -4), (lean, -5),
    ]
    for dx, dy in mid_pts:
        cv.set(cx + dx, cy + dy, gl[4] if (dx + dy) % 2 == 0 else tl[4])

    # Inner glowing ice-cyan flame heart
    inner_pts = [
        (-1, 1), (0, 1), (1, 1),
        (-1, 0), (0, 0), (1, 0),
        (-1, -1), (0, -1), (1, -1),
        (0, -2), (0, -3),
    ]
    for dx, dy in inner_pts:
        cv.set(cx + dx, cy + dy, gl[6] if dy >= -1 else tl[5])

    # Brilliant white-hot spirit core!
    for dx, dy in [(0, 1), (0, 0), (-1, 0), (0, -1)]:
        cv.set(cx + dx, cy + dy, wh[6] if (dx == 0 and dy >= 0) else cw[5])


def gen_willowisp_shrine() -> None:
    """
    Mystical midnight miniature stone mountain shrine orbited by two luminous
    cyan-blue foxfire spirit wisps (kitsunebi) (32x32, 2x2, Class A).
    - Class A: Miniature carved granite mountain hokora shrine (x=7..24, y=5..29) shaded
      in cool midnight slate tones with luminous cyan foxfire rim-lighting!
      Features 8px deep 3/4 carved stone gable/hipped roof (y=5..12), 1px front eave lip (y=13),
      1px deep eave shadow (y=14), straight vertical stone chamber walls (x=9..22, y=15..23)
      with miniature shimenawa & sacred spirit orb niche, resting on a 3/4 stepped stone
      pedestal (x=6..25, y=24..29), orbited in 3/4 space by TWO blazing cyan kitsunebi wisps!
    """
    cv = Canvas(32, 32)
    kw = P["kawara"]
    ti = P["tile"]
    ib = P["ibushi"]
    kr = P["kuro"]
    nv = P["navy"]
    gl = P["glass"]
    tl = P["teal"]
    md = P["midori"]
    sw = P["straw"]
    cw = P["coolwhite"]

    # Midnight ground cast shadow
    cv.hline(6, 26, 30, nv[0])
    cv.hline(7, 25, 29, kr[0])

    # 1. Class A Carved Stone Mountain Shrine Pedestal (x=6..25, y=24..29)
    # 3px 3/4 stone platform top (y=24..26) + 3px front stone riser (y=27..29)
    for y in range(24, 27):
        for x in range(6, 26):
            if x in (6, 25) or y == 24:
                col = nv[0]
            elif y == 26:
                # 1px front stone lip — left side catches luminous cyan bounce from Wisp 1!
                col = gl[5] if x <= 11 else (kw[5] if x < 21 else kw[3])
            else:
                col = ti[4] if x <= 11 else (kw[3] if x < 20 else kw[2])
            cv.set(x, y, col)

    for y in range(27, 30):
        for x in range(6, 26):
            if x in (6, 25) or y == 29:
                col = kr[0]
            elif x <= 9 and y < 29:
                col = ti[3]                  # cyan rim light on lower-left stone plinth!
            elif x in (13, 18):
                col = kr[1]                  # carved stone block joint
            else:
                col = kw[2] if x < 19 else kw[1]
            cv.set(x, y, col)

    # 2. Stone Shrine Chamber Body (x=9..22, y=14..24) — Straight Vertical Walls!
    cv.hline(9, 22, 14, nv[0])               # deep under-eave shadow
    for y in range(15, 25):
        for x in range(9, 23):
            if x in (9, 22):
                # Left wall edge (x=9) glows cyan where lit by foreground-left Wisp 1!
                if x == 9 and 16 <= y <= 23:
                    col = gl[5]
                elif x == 22 and 15 <= y <= 18:
                    col = gl[4]              # upper-right wall edge lit by Wisp 2!
                else:
                    col = kr[0]
            elif 13 <= x <= 18 and 18 <= y <= 23:
                # Arched dark sanctum niche!
                if y == 18 and x in (13, 18):
                    col = kw[2]              # rounded stone arch corners
                else:
                    col = nv[0] if y > 19 else kr[0]
            elif x == 10:
                col = ti[4] if y >= 16 else kw[3]
            elif x == 21:
                col = ti[3] if y <= 18 else kw[1]
            else:
                col = kw[3] if (x < 17 and (x + y) % 4 != 0) else kw[2]
            cv.set(x, y, col)

    # Glowing sacred spirit jewel/offering sitting inside the dark stone niche (x=15..16, y=21..22)
    cv.set(15, 21, gl[6])
    cv.set(16, 21, tl[4])
    cv.set(15, 22, gl[4])
    cv.set(16, 22, gl[2])
    cv.hline(14, 17, 24, ti[3])              # niche sill catching soft cyan glow

    # Miniature sacred straw shimenawa + white shide across shrine chamber brow (x=9..22, y=15..16)
    for x in range(10, 22):
        cv.set(x, 15, sw[3] if x % 2 == 0 else sw[2])
    cv.set(12, 16, cw[5])
    cv.set(12, 17, cw[3])
    cv.set(19, 16, cw[4])
    cv.set(19, 17, cw[2])

    # 3. Class A 8px Deep 3/4 Carved Midnight-Stone Roof (x=7..24, y=5..13)
    # Stone roof ridge bar & finial caps (x=9..22, y=5..6)
    cv.hline(10, 21, 5, kw[1])
    for x in range(9, 23):
        if x in (9, 22):
            col = gl[5] if x == 22 else kw[4]
        else:
            col = kw[4] if x < 18 else ti[4]
        cv.set(x, 6, col)

    # Sloping 3/4 carved granite roof plane (y=7..12) + 1px front eave lip (y=13)
    roof_spans = {
        7: (8, 23),
        8: (8, 23),
        9: (7, 24),
        10: (7, 24),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
    }
    for y, (rx0, rx1) in roof_spans.items():
        for x in range(rx0, rx1 + 1):
            if y == 13:
                # Crisp 1px front stone eave lip with cyan foxfire reflections at both ends!
                if x in (rx0, rx1):
                    col = kr[1]
                elif x <= 10 or x >= 21:
                    col = gl[5]              # luminous cyan reflection from both wisps!
                else:
                    col = kw[5]
            elif x == rx0:
                col = gl[3] if y >= 11 else kr[1]
            elif x == rx1:
                # Right roof edge brightly rim-lit by nearby upper-right Wisp 2!
                col = gl[6] if y <= 11 else gl[4]
            elif (x - 7) % 4 == 0:
                # Carved stone roof ribs
                col = ti[5] if x >= 19 else kw[4]
            else:
                col = ti[3] if x >= 20 else (kw[3] if y < 11 else kw[2])
            cv.set(x, y, col)

    # Cool midnight-green moss clusters on the ancient stone roof (`midori` cool moss tones!)
    for mx, my, idx in [(11, 8, 3), (12, 8, 4), (12, 9, 2), (10, 9, 2), (18, 10, 2), (19, 11, 3)]:
        cv.set(mx, my, md[idx])

    # 4. Two Luminous Cyan-Blue Foxfire Spirit Wisps (Kitsunebi) Orbiting in 3/4 Depth!
    # Trailing orbital cyan ember path curving behind/around shrine
    for ex, ey, ecol in [
        (24, 16, gl[3]), (25, 15, tl[4]), (23, 18, gl[2]),
        (9, 25, gl[2]), (7, 24, tl[3]),
    ]:
        cv.set(ex, ey, ecol)

    # Wisp 1: Foreground-Left Spirit Flame (centered at x=5, y=19, curling upward-left)
    draw_kitsunebi_wisp(cv, 5, 19, lean=-1)
    # Detached rising cyan foxfire sparks above Wisp 1
    cv.set(3, 11, gl[5])
    cv.set(6, 12, tl[4])
    cv.set(2, 13, gl[3])

    # Wisp 2: Upper-Right Spirit Flame (centered at x=27, y=9, curling upward-right)
    draw_kitsunebi_wisp(cv, 27, 9, lean=1)
    # Detached rising cyan foxfire sparks around Wisp 2
    cv.set(29, 2, gl[5])
    cv.set(25, 3, tl[4])
    cv.set(30, 13, gl[3])

    cv.save("jp-j03-willowisp-shrine")


# ---------------------------------------------------------------------------
# QA 4x Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j03-sealed-ofuda-door", 3, 3, "A"),
    ("jp-j03-sealed-cave-shime", 3, 3, "A"),
    ("jp-j03-ruined-hokora-ivy", 2, 2, "A"),
    ("jp-j03-foxmask-tree-eerie", 2, 3, "C"),
    ("jp-j03-broken-lantern-st", 2, 2, "C"),
    ("jp-j03-lycoris-stele-dark", 2, 2, "C"),
    ("jp-j03-occult-candle-altar", 2, 2, "A"),
    ("jp-j03-dry-chozuya-leaves", 3, 2, "A"),
    ("jp-j03-barrier-stakes-jp", 3, 2, "C"),
    ("jp-j03-willowisp-shrine", 2, 2, "A"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 300
    stage_box_h = 212
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 32, 40, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "J03 (j03_shrine_temple_jizo) / Batch j03_b09 - Abandoned Shrine, Occult Seals & Folklore 4x QA Sheet (fable-city)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = pad + col * cell_w
        y0 = header_h + pad + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(42, 48, 58, 255),
            outline=(74, 84, 98, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (stage_box_h - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (58, 78, 56, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (50, 68, 49, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 114, 78, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 114, 78, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 150, 140, 255))

        # 1x corner thumbnail cleanly aligned in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 8
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 116, 110, 255))

        short_label = name.replace("jp-j03-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 30),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_sealed_ofuda_door()
    gen_sealed_cave_shime()
    gen_ruined_hokora_ivy()
    gen_foxmask_tree_eerie()
    gen_broken_lantern_st()
    gen_lycoris_stele_dark()
    gen_occult_candle_altar()
    gen_dry_chozuya_leaves()
    gen_barrier_stakes_jp()
    gen_willowisp_shrine()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
