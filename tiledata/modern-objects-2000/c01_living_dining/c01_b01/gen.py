#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2,000 — Batch c01_b01 (소파·리클라이너 10종).
Strict 3/4 orthographic projection (Form-Class A cushions & upholstery), 100% locked to fable-city.json,
binary alpha (0 or 255), 0px pure black (#000000), material-colored dark outlines, top-left warm lighting.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


R = load_palette()


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.img.load()

    def p(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def outline_rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
        round_top: bool = False,
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if round_top and y == y0 and (x == x0 or x == x1):
                    continue
                is_edge = (
                    x == x0
                    or x == x1
                    or y == y0
                    or y == y1
                    or (round_top and y == y0 + 1 and (x == x0 or x == x1))
                )
                self.p(x, y, border if is_edge else fill)

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


def draw_throw_pillow(
    cv: Canvas,
    cx: int,
    cy: int,
    ramp: list[tuple[int, int, int, int]],
    tilt: int = -1,
) -> None:
    """Plump 7x6 angled throw pillow with piping & corner ears."""
    out_c = ramp[0]
    sh_c = ramp[2]
    mid_c = ramp[3]
    lit_c = ramp[4]
    hi_c = ramp[5]
    # Soft diamond-square plump pillow
    rows = [
        (-2, 1, [out_c, hi_c, lit_c, out_c]),
        (-3, 2, [out_c, hi_c, hi_c, lit_c, mid_c, out_c]),
        (-3, 3, [out_c, hi_c, lit_c, lit_c, mid_c, sh_c, out_c]),
        (-3, 3, [out_c, lit_c, lit_c, mid_c, mid_c, sh_c, out_c]),
        (-2, 3, [out_c, mid_c, mid_c, sh_c, sh_c, out_c]),
        (-1, 2, [out_c, out_c, sh_c, out_c]),
    ]
    for dy, (dx0, dx1, cols) in enumerate(rows):
        y = cy - 2 + dy
        shift = (dy // 3) * (1 if tilt > 0 else 0)
        for i, x in enumerate(range(cx + dx0 + shift, cx + dx1 + 1 + shift)):
            if i < len(cols):
                cv.p(x, y, cols[i])


# ---------------------------------------------------------------------------
# 1. mo2k-c01-sofa-fabric-3s (3x2 = 48x32) — 패브릭 3인 소파
# ---------------------------------------------------------------------------
def gen_sofa_fabric_3s() -> Path:
    cv = Canvas(3, 2)
    cr = R["cream"]
    ki = R["kinari"]
    wd = R["cedar"]
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Grounded shadow (opaque, slightly bottom-right biased)
    cv.rect(3, 29, 45, 30, sh1)
    cv.hline(4, 44, 31, sh0)
    cv.rect(4, 28, 44, 29, sh0)

    # Low tapered oak wooden legs (left, center-recessed, right)
    for lx in (4, 41):
        cv.rect(lx, 27, lx + 2, 30, wd[1])
        cv.vline(lx, 27, 29, wd[4])
        cv.vline(lx + 1, 27, 30, wd[3])
    # Center support foot slightly recessed
    cv.rect(23, 27, 24, 29, wd[1])
    cv.p(23, 27, wd[2])

    # Strictly vertical outer sofa frame: x=2..45, y=3..27
    out_d = cr[0]      # #5e4f5c warm dark fabric outline
    out_dd = R["stone"][0]  # #2b203f deep underside outline

    # Backboard outer shell behind 3 plump back cushions
    cv.rect(3, 3, 44, 14, cr[2])
    cv.hline(4, 43, 2, out_d)
    cv.p(3, 3, out_d)
    cv.p(44, 3, out_d)

    # 3 Plump Backrest Cushions aligned cleanly with 3 seat bays: (4..17), (18..29), (30..43)
    # 3/4 Top plane of back cushions: y=3..7 (5px deep plump rounded top!)
    cush_ranges = [(4, 17), (18, 29), (30, 43)]
    for idx, (x0, x1) in enumerate(cush_ranges):
        # Top edge contour
        cv.hline(x0 + 1 if idx == 0 else x0, x1 - 1 if idx == 2 else x1, 2, out_d)
        if idx == 0:
            cv.p(x0, 3, out_d)
        if idx == 2:
            cv.p(x1, 3, out_d)
        # 5px 3/4 backrest top surface (y=3..7)
        for y in range(3, 8):
            for x in range(x0, x1 + 1):
                if (idx == 0 and x == x0) or (idx == 2 and x == x1):
                    cv.p(x, y, out_d)
                elif idx > 0 and x == x0:
                    cv.p(x, y, cr[2] if y >= 4 else out_d)  # crisp 1px cushion seam!
                elif y == 3:
                    col = cr[6] if x < (x0 + x1) // 2 + 2 else cr[5]
                elif y in (4, 5):
                    col = cr[5] if (x + y) % 3 != 0 else ki[4]
                elif y == 6:
                    col = cr[6]  # crisp 3/4 front-top crown highlight
                else:
                    col = cr[4]
                if not ((idx == 0 and x == x0) or (idx == 2 and x == x1) or (idx > 0 and x == x0)):
                    cv.p(x, y, col)
        # Front vertical face of back cushions (y=8..14)
        for y in range(8, 15):
            for x in range(x0, x1 + 1):
                if (idx == 0 and x == x0) or (idx == 2 and x == x1):
                    cv.p(x, y, out_d)
                elif idx > 0 and x == x0:
                    cv.p(x, y, cr[1])  # crisp 1px seam between cushions
                elif y == 8:
                    cv.p(x, y, ki[3] if (x + y) % 2 == 0 else cr[3])
                elif y < 13:
                    cv.p(x, y, cr[3] if (x * 3 + y) % 4 != 0 else ki[2])
                else:
                    cv.p(x, y, cr[2])  # tuck crease shadow into seat
        # Button tuft dimple in center of each back pillow
        mx = (x0 + x1) // 2
        cv.p(mx, 10, cr[1])
        cv.p(mx + 1, 10, cr[2])
        cv.p(mx - 1, 9, cr[4])
        cv.p(mx, 11, cr[4])

    # Deep 3/4 Seat Cushion Top Plane (x=7..40, y=14..19 -> 6px deep!)
    seat_ranges = [(7, 17), (18, 29), (30, 40)]
    for idx, (x0, x1) in enumerate(seat_ranges):
        for y in range(14, 20):
            for x in range(x0, x1 + 1):
                if idx > 0 and x == x0:
                    cv.p(x, y, cr[2] if y < 19 else cr[3])  # single 1px tailored cushion seam
                elif y == 14:
                    cv.p(x, y, cr[2])  # back tuck shadow
                elif y == 15:
                    cv.p(x, y, cr[4])
                elif y in (16, 17, 18):
                    cv.p(x, y, cr[5] if (x + y * 2) % 3 != 0 else ki[4])
                elif y == 19:
                    cv.p(x, y, cr[6] if x < x1 else cr[5])
        # Front vertical thickness of seat cushions (y=20..23, 4px plump cushion front!)
        cv.hline(x0, x1, 20, cr[2])  # piping seam line
        for y in range(21, 24):
            for x in range(x0, x1 + 1):
                if idx > 0 and x == x0:
                    cv.p(x, y, cr[1])
                elif y == 21:
                    cv.p(x, y, cr[4] if x < (x0 + x1) // 2 + 1 else cr[3])
                elif y == 22:
                    cv.p(x, y, cr[3] if (x + y) % 3 != 0 else ki[2])
                else:
                    cv.p(x, y, cr[1])  # bottom crease under seat cushion

    # Lower upholstered base apron rail (x=7..40, y=24..26)
    cv.rect(7, 24, 40, 25, cr[2])
    cv.hline(7, 40, 24, cr[3])
    cv.hline(7, 40, 26, out_dd)

    # 2 Accent Throw Pillows nestled against corners before armrests mask the outer edge
    draw_throw_pillow(cv, 10, 12, R["aka"][1:7], tilt=-1)      # Warm terracotta pillow left
    draw_throw_pillow(cv, 37, 12, R["midori"][1:7], tilt=1)    # Muted sage-teal pillow right
    # Cast slight contact shadow under pillows onto seat
    cv.hline(8, 13, 16, cr[2])
    cv.hline(34, 39, 16, cr[2])

    # Strictly Vertical 3/4 Armrests: Left (x=2..6) and Right (x=41..45)
    # ZERO trapezoid, ZERO isometric side wall!
    for side, (ax0, ax1) in enumerate([(2, 6), (41, 45)]):
        # Armrest outer vertical border
        cv.vline(ax0 if side == 0 else ax1, 8, 26, out_d)
        cv.vline(ax1 if side == 0 else ax0, 9, 25, cr[1])
        cv.hline(ax0 + 1, ax1 - 1, 7, out_d)
        cv.p(ax0, 8, out_d)
        cv.p(ax1, 8, out_d)
        # Armrest 3/4 top plane: y=8..18 (11px front-to-back top plane!)
        for y in range(8, 19):
            for x in range(ax0 + 1, ax1):
                if y == 8:
                    cv.p(x, y, cr[6])
                elif y == 18:
                    cv.p(x, y, cr[6])  # front top knuckle highlight
                else:
                    cv.p(x, y, cr[5] if x == ax0 + 1 else (cr[4] if (x + y) % 2 == 0 else ki[4]))
        # Armrest front vertical face: y=19..26
        cv.hline(ax0 + 1, ax1 - 1, 19, cr[2])  # piping seam
        for y in range(20, 26):
            for x in range(ax0 + 1, ax1):
                if y == 20:
                    cv.p(x, y, cr[4])
                elif y < 24:
                    cv.p(x, y, cr[3] if x == ax0 + 1 else cr[2])
                else:
                    cv.p(x, y, cr[1])
        cv.hline(ax0, ax1, 26, out_dd)
        # Cast shadow from left armrest onto left seat
        if side == 0:
            cv.vline(7, 14, 19, cr[2])

    return cv.save("mo2k-c01-sofa-fabric-3s")


# ---------------------------------------------------------------------------
# 2. mo2k-c01-sofa-leather-3s (3x2 = 48x32) — 브라운 가죽 3인 소파
# ---------------------------------------------------------------------------
def gen_sofa_leather_3s() -> Path:
    cv = Canvas(3, 2)
    ch = R["cha"]        # 8-step warm cognac leather ramp (#24142a .. #e8c890)
    fw = R["floorwood"]  # rich saddle amber accents (#3c1e24 .. #dcb070)
    dw = R["darkwood"]
    br = R["yellow"]     # brass nailheads
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Grounded shadow
    cv.rect(3, 29, 45, 30, sh1)
    cv.hline(4, 44, 31, sh0)
    cv.rect(4, 28, 44, 29, sh0)

    # Turned dark walnut bun feet
    for lx in (4, 41):
        cv.rect(lx, 27, lx + 2, 29, dw[1])
        cv.p(lx, 27, dw[4])
        cv.p(lx + 1, 28, dw[3])
        cv.hline(lx, lx + 2, 29, dw[0])

    out_c = ch[0]  # #24142a rich dark espresso-mahogany outline

    # Rolled Chesterfield Backrest: x=4..43, 3/4 top roll y=2..7 (6px deep!), tufted front y=8..14
    cv.hline(5, 42, 2, out_c)
    cv.p(4, 3, out_c)
    cv.p(43, 3, out_c)
    for y in range(3, 8):
        for x in range(4, 44):
            if x in (4, 43):
                cv.p(x, y, out_c)
                continue
            if y == 3:
                col = ch[5]
            elif y == 4:
                # Crisp leather specular highlight band with subtle tuft scallops
                col = ch[7] if (x % 6 not in (0, 5)) else ch[6]
            elif y == 5:
                col = ch[6] if (x % 6 != 0) else fw[4]
            elif y == 6:
                col = fw[3] if (x % 3 != 0) else ch[4]
            else:
                col = ch[3]
            cv.p(x, y, col)
            # Subtle vertical pleat indents over the top roll
            if x in (11, 17, 24, 30, 36) and y in (3, 6, 7):
                cv.p(x, y, ch[2] if y == 7 else ch[4])

    # Diamond button-tufted backrest front face (y=8..14, x=8..39)
    cv.rect(7, 8, 40, 14, ch[3])
    for y in range(8, 15):
        for x in range(8, 40):
            # Base vertical leather gradient
            if y == 8:
                cv.p(x, y, ch[4])
            elif y < 13:
                cv.p(x, y, fw[2] if (x + y) % 4 == 0 else ch[3])
            else:
                cv.p(x, y, ch[1])  # deep seat tuck
    # Tufted diamond buttons (2 staggered rows)
    tuft_row1 = [11, 17, 23, 29, 35]
    tuft_row2 = [14, 20, 26, 32]
    for bx in tuft_row1:
        cv.p(bx, 9, ch[0])       # deep leather button
        cv.p(bx - 1, 8, ch[6])   # upper-left leather puff highlight
        cv.p(bx, 8, ch[5])
        cv.p(bx + 1, 10, ch[2])  # diagonal diamond fold
        cv.p(bx - 1, 10, ch[2])
    for bx in tuft_row2:
        cv.p(bx, 12, ch[0])
        cv.p(bx - 1, 11, ch[6])
        cv.p(bx, 11, ch[5])
        cv.p(bx + 1, 13, ch[1])
        cv.p(bx - 1, 13, ch[1])

    # 3 Plump Cognac Leather Seat Cushions (x=8..39, 3/4 seat top y=14..19 -> 6px deep!)
    seat_ranges = [(8, 18), (19, 29), (30, 39)]
    for idx, (x0, x1) in enumerate(seat_ranges):
        for y in range(14, 20):
            for x in range(x0, x1 + 1):
                if (idx == 0 and x == x0) or (idx == 2 and x == x1) or (idx > 0 and x == x0):
                    cv.p(x, y, ch[1] if y < 19 else ch[2])
                elif y == 14:
                    cv.p(x, y, ch[1])
                elif y == 15:
                    cv.p(x, y, ch[4])
                elif y in (16, 17):
                    is_sheen = (x - x0 + (y - 16) * 2) in (2, 3, 4)
                    cv.p(x, y, ch[6] if is_sheen else fw[3])
                elif y == 18:
                    cv.p(x, y, fw[4] if x < x1 else ch[4])
                elif y == 19:
                    cv.p(x, y, ch[7] if (x0 + 1 <= x <= x1 - 1) else ch[5])
        # Seat cushion front vertical face (y=20..23)
        cv.hline(x0, x1, 20, ch[2])
        for y in range(21, 24):
            for x in range(x0, x1 + 1):
                if (idx == 0 and x == x0) or (idx == 2 and x == x1) or (idx > 0 and x == x0):
                    cv.p(x, y, ch[1])
                elif y == 21:
                    cv.p(x, y, ch[5] if x < (x0 + x1) // 2 + 1 else ch[4])
                elif y == 22:
                    cv.p(x, y, ch[3])
                else:
                    cv.p(x, y, ch[1])

    # Lower leather rail + brass nailhead trim strip (y=24..26)
    cv.rect(8, 24, 39, 25, ch[2])
    for nx in range(9, 39, 2):
        cv.p(nx, 25, br[3])  # tiny antique brass nailhead row
    cv.hline(8, 39, 26, out_c)

    # Rolled Armrests (strictly vertical outer sides x=1 and x=46, front scroll face!)
    # Left arm: x=1..7, Right arm: x=40..46
    for side, (ax0, ax1) in enumerate([(1, 7), (40, 46)]):
        # Strictly vertical outer wall from y=8 to y=26
        cv.vline(ax0, 9, 25, out_c)
        cv.vline(ax1, 9, 25, out_c if side == 1 else ch[1])
        if side == 1:
            cv.vline(ax0, 9, 25, ch[1])
        cv.hline(ax0 + 1, ax1 - 1, 7, out_c)
        cv.p(ax0, 8, out_c)
        cv.p(ax1, 8, out_c)

        # Cylindrical 3/4 top roll of armrest (y=8..17, 10px front-to-back!)
        for y in range(8, 18):
            for x in range(ax0 + 1, ax1):
                dx = x - ax0
                if dx in (1, 2):
                    col = ch[7] if y in (9, 16, 17) else ch[6]
                elif dx in (3, 4):
                    col = ch[5] if y != 17 else ch[6]
                else:
                    col = ch[3]
                if y == 8:
                    col = ch[5]
                cv.p(x, y, col)

        # Circular front scroll face of rolled arm (y=18..26) with brass nailhead ring!
        cv.rect(ax0 + 1, 18, ax1 - 1, 25, ch[2])
        # Scroll highlight spiral + brass nailheads around scroll perimeter
        cv.hline(ax0 + 2, ax1 - 2, 18, br[4])
        cv.p(ax0 + 1, 19, br[3])
        cv.p(ax1 - 1, 19, br[3])
        cv.p(ax0 + 1, 21, br[3])
        cv.p(ax1 - 1, 21, br[3])
        # Inner leather scroll swirl
        cv.p(ax0 + 2, 19, ch[5])
        cv.p(ax0 + 3, 19, ch[4])
        cv.p(ax0 + 2, 20, ch[4])
        cv.p(ax0 + 3, 20, ch[1])  # center dimple of scroll
        cv.p(ax0 + 4, 20, ch[3])
        # Lower arm pillar below scroll (y=22..25)
        for y in range(22, 26):
            cv.p(ax0 + 1, y, out_c if side == 0 else ch[2])
            cv.p(ax0 + 2, y, ch[4])
            cv.p(ax0 + 3, y, ch[3])
            cv.p(ax0 + 4, y, ch[2])
            cv.p(ax0 + 5, y, ch[1] if side == 0 else out_c)
        cv.hline(ax0 + 1, ax1 - 1, 26, out_c)

    return cv.save("mo2k-c01-sofa-leather-3s")


# ---------------------------------------------------------------------------
# 3. mo2k-c01-sofa-velvet-2s (2x2 = 32x32) — 에메랄드 벨벳 2인 소파
# ---------------------------------------------------------------------------
def gen_sofa_velvet_2s() -> Path:
    cv = Canvas(2, 2)
    tl = R["teal"]    # #0c2a34, #144a50, #20706c, #3c9888, #6cbca0, #a4dcc0
    gr = R["green"]   # #0e2a2c, #164838, #247048, #3c9858
    br = R["yellow"]  # brass hairpin legs & trim
    pk = R["pink"]    # blush velvet accent round cushion
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Grounded shadow
    cv.rect(4, 29, 28, 30, sh1)
    cv.hline(5, 27, 31, sh0)
    cv.hline(5, 27, 28, sh0)

    # Delicate brass V-hairpin legs (left & right front + subtle darker rear hairpin prong)
    # Rear prongs (darker antique brass)
    cv.vline(6, 26, 28, br[1])
    cv.vline(25, 26, 28, br[1])
    # Front V-hairpin legs
    for side_x, tip_x in [(4, 4), (27, 27)]:
        cv.p(side_x, 26, br[4])
        cv.p(side_x, 27, br[4])
        cv.p(side_x, 28, br[3])
        cv.p(tip_x, 29, br[5])
        inner = side_x + 2 if side_x < 16 else side_x - 2
        mid = side_x + 1 if side_x < 16 else side_x - 1
        cv.p(inner, 26, br[3])
        cv.p(mid, 27, br[3])
        cv.p(mid, 28, br[2])

    out_c = tl[0]  # #0c2a34 deep emerald-teal outline

    # 5 Scalloped Shell-Fluted Velvet Backrest Channels across x=4..27
    # Each scallop is 4-5px wide with a rounded 3/4 dome top (y=2..6, 5px deep!) and vertical velvet channel (y=7..14)
    scallops = [(4, 8), (9, 13), (14, 17), (18, 22), (23, 27)]
    for sx0, sx1 in scallops:
        # Scallop rounded arch top outline
        cv.hline(sx0 + 1, sx1 - 1, 2, out_c)
        cv.p(sx0, 3, out_c)
        cv.p(sx1, 3, out_c)
        # 5px 3/4 dome top (y=3..7)
        for y in range(3, 8):
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    col = tl[1] if y > 3 else out_c
                elif x == sx1:
                    col = gr[0] if y > 3 else out_c
                elif y == 3:
                    col = tl[4]
                elif y in (4, 5):
                    # Velvet grazing sheen on left-center of each flute
                    col = tl[5] if x == sx0 + 1 and y == 4 else tl[4] if x <= (sx0 + sx1) // 2 else tl[3]
                elif y == 6:
                    col = tl[4] if x <= (sx0 + sx1) // 2 else tl[3]
                else:
                    col = tl[3] if x == sx0 + 1 else tl[2]
                cv.p(x, y, col)
        # Vertical fluted velvet backrest face (y=8..14)
        for y in range(8, 15):
            for x in range(sx0, sx1 + 1):
                if x == sx0:
                    col = tl[1]
                elif x == sx1:
                    col = out_c
                elif x == sx0 + 1:
                    col = tl[3] if y < 12 else tl[2]  # vertical velvet sheen stripe
                elif x == sx0 + 2:
                    col = tl[2] if y < 13 else tl[1]
                else:
                    col = gr[1] if y < 13 else gr[0]
                cv.p(x, y, col)

    # 2 Plump Emerald Velvet Seat Cushions (x=7..15, x=16..24) with crisp 1px center seam
    for idx, (x0, x1) in enumerate([(7, 15), (16, 24)]):
        for y in range(14, 20):
            for x in range(x0, x1 + 1):
                if (idx == 0 and x == x0) or (idx == 1 and x == x1) or (idx == 1 and x == x0):
                    cv.p(x, y, tl[1] if y < 19 else tl[2])
                elif y == 14:
                    cv.p(x, y, gr[0])
                elif y == 15:
                    cv.p(x, y, tl[2])
                elif y in (16, 17, 18):
                    col = tl[4] if (x - x0 in (1, 2) and y >= 17) else tl[3] if (x + y) % 3 != 0 else tl[2]
                    cv.p(x, y, col)
                elif y == 19:
                    cv.p(x, y, tl[5] if x - x0 in (2, 3, 4) else tl[4])
        # Front vertical face of velvet cushions (y=20..23)
        cv.hline(x0, x1, 20, tl[1])  # stitched piping
        for y in range(21, 24):
            for x in range(x0, x1 + 1):
                if (idx == 0 and x == x0) or (idx == 1 and x == x1) or (idx == 1 and x == x0):
                    cv.p(x, y, out_c)
                elif y == 21:
                    cv.p(x, y, tl[3] if x < (x0 + x1) // 2 + 1 else tl[2])
                elif y == 22:
                    cv.p(x, y, tl[2] if x == x0 + 1 else tl[1])
                else:
                    cv.p(x, y, gr[0])

    # Dainty blush-pink velvet round pearl pillow nestled on left seat
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            px_x, px_y = 10 + dx, 13 + dy
            if abs(dx) == 2 or abs(dy) == 2:
                cv.p(px_x, px_y, pk[1])
            elif dx <= 0 and dy <= 0:
                cv.p(px_x, px_y, pk[5] if (dx == -1 and dy == -1) else pk[4])
            else:
                cv.p(px_x, px_y, pk[3])
    cv.p(10, 13, pk[2])  # central pearl button tuft

    # Curved Shelter Velvet Armrests (strictly vertical outer sides x=2 and x=29!)
    for side, (ax0, ax1) in enumerate([(2, 6), (25, 29)]):
        cv.vline(ax0 if side == 0 else ax1, 8, 24, out_c)
        cv.vline(ax1 if side == 0 else ax0, 9, 24, tl[1] if side == 1 else out_c)
        cv.hline(ax0 + 1, ax1 - 1, 7, out_c)
        cv.p(ax0, 8, out_c)
        cv.p(ax1, 8, out_c)
        # 3/4 top surface of velvet armrest (y=8..18)
        for y in range(8, 19):
            for x in range(ax0 + 1, ax1):
                if y in (8, 18):
                    cv.p(x, y, tl[4] if x == ax0 + 1 else tl[3])
                else:
                    cv.p(x, y, tl[4] if x == ax0 + 1 else (tl[3] if x == ax0 + 2 else tl[2]))
        # Front vertical face of armrest (y=19..24)
        cv.hline(ax0 + 1, ax1 - 1, 19, tl[1])
        for y in range(20, 25):
            for x in range(ax0 + 1, ax1):
                cv.p(x, y, tl[3] if (y == 20 and x == ax0 + 1) else (tl[2] if y < 22 else tl[1]))

    # Slim brushed-brass under-frame trim bar (x=3..28, y=24..25)
    cv.hline(2, 29, 24, out_c)
    for x in range(3, 29):
        cv.p(x, 25, br[4] if x % 5 in (1, 2) else br[3] if x < 24 else br[2])
    cv.p(2, 25, br[1])
    cv.p(29, 25, br[1])

    return cv.save("mo2k-c01-sofa-velvet-2s")


# ---------------------------------------------------------------------------
# 4. mo2k-c01-sofa-sectional-l (3x3 = 48x48) — L자 카우치 소파
# ---------------------------------------------------------------------------
def gen_sofa_sectional_l() -> Path:
    cv = Canvas(3, 3)
    kr = R["kuro"]    # #14121f .. #b9bdbc (8-step charcoal)
    ib = R["ibushi"]  # warm slate weave accents
    ak = R["aka"]     # warm terracotta cushion
    cr = R["cream"]   # draped knit throw blanket & secondary pillow
    wd = R["darkwood"]
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    out_c = kr[0]  # #14121f

    # Grounded shadows for L-shape:
    # Left 2-seat section base ends at y=28 (feet y=29..30, shadow y=30..31)
    cv.rect(3, 30, 30, 31, sh1)
    cv.hline(4, 30, 32, sh0)
    # Right chaise lounge section extends down to y=43 (feet y=44..45, shadow y=45..46)
    cv.rect(30, 30, 46, 46, sh0)
    cv.rect(31, 45, 45, 46, sh1)
    cv.hline(32, 44, 47, sh0)

    # Short dark block legs
    for lx, ly in [(4, 29), (27, 29), (32, 44), (42, 44)]:
        cv.rect(lx, ly, lx + 2, ly + 1, wd[1])
        cv.p(lx, ly, wd[3])

    # Backrest across all 3 bays: x=2..45 (cushions at 7..18, 19..30, 31..40)
    # Outer back frame behind cushions
    cv.rect(3, 4, 44, 15, kr[2])
    cv.hline(3, 44, 3, out_c)
    cv.vline(2, 4, 28, out_c)
    cv.vline(45, 4, 43, out_c)

    back_bays = [(6, 18), (19, 30), (31, 41)]
    for x0, x1 in back_bays:
        cv.hline(x0 + 1, x1 - 1, 3, out_c)
        # 6px 3/4 Backrest Top Plane (y=4..9)
        for y in range(4, 10):
            for x in range(x0, x1 + 1):
                if x in (x0, x1):
                    cv.p(x, y, kr[1] if y > 4 else out_c)
                elif y == 4:
                    cv.p(x, y, kr[5])
                elif y in (5, 6, 7):
                    # Charcoal tweed weave texture
                    cv.p(x, y, kr[4] if (x + y) % 3 != 0 else ib[3])
                elif y == 8:
                    cv.p(x, y, kr[5])  # front crown highlight
                else:
                    cv.p(x, y, kr[4])
        # Backrest Front Face (y=10..16)
        for y in range(10, 17):
            for x in range(x0, x1 + 1):
                if x in (x0, x1):
                    cv.p(x, y, kr[1])
                elif y == 10:
                    cv.p(x, y, kr[3])
                elif y < 15:
                    cv.p(x, y, kr[3] if (x * 2 + y) % 3 != 0 else ib[2])
                else:
                    cv.p(x, y, kr[1])  # tuck crease

    # Left 2-Seat Section (x=7..30):
    # Deep 3/4 Seat Top Plane: y=16..22 (7px deep!)
    for x0, x1 in [(7, 18), (19, 30)]:
        for y in range(16, 23):
            for x in range(x0, x1 + 1):
                if x in (x0, x1):
                    cv.p(x, y, kr[1] if y < 22 else kr[2])
                elif y == 16:
                    cv.p(x, y, kr[1])
                elif y == 17:
                    cv.p(x, y, kr[3])
                elif y in (18, 19, 20, 21):
                    cv.p(x, y, kr[4] if (x + y * 2) % 3 != 0 else ib[3])
                elif y == 22:
                    cv.p(x, y, kr[5] if x < x1 - 1 else kr[4])  # crisp front piping
        # Front vertical cushion face (y=23..26) + lower apron (y=27..28)
        cv.hline(x0, x1, 23, kr[1])
        for y in range(24, 27):
            for x in range(x0, x1 + 1):
                if x in (x0, x1):
                    cv.p(x, y, out_c if x == 30 else kr[1])
                elif y == 24:
                    cv.p(x, y, kr[4] if x < (x0 + x1) // 2 else kr[3])
                elif y == 25:
                    cv.p(x, y, kr[2])
                else:
                    cv.p(x, y, kr[1])
        cv.rect(x0, 27, x1, 27, kr[2])
        cv.hline(x0, x1, 28, out_c)

    # Right Chaise Lounge Section (x=30..40 cushion + x=41..45 armrest):
    # Strictly vertical inner chaise wall at x=30 (y=23..43)!
    cv.vline(30, 23, 43, out_c)
    # Continuous long 3/4 chaise lounge top plane: x=31..40, y=16..37 (22px deep lounge!)
    for y in range(16, 38):
        for x in range(31, 41):
            if x == 40:
                cv.p(x, y, kr[2])
            elif y == 16:
                cv.p(x, y, kr[1])
            elif y in (26,):
                # Subtle stitched quilting seam across mid-chaise!
                cv.p(x, y, kr[2])
            elif y == 27:
                cv.p(x, y, kr[5] if x < 38 else kr[4])
            elif y == 37:
                cv.p(x, y, kr[5])  # front piping highlight of chaise
            else:
                cv.p(x, y, kr[4] if (x + y * 2) % 3 != 0 else ib[3])
        # Subtle inner left piping highlight along free chaise edge (x=31, y=23..37)
        if y >= 23:
            cv.p(31, y, kr[5])

    # Chaise front cushion face (x=31..40, y=38..41) + base apron (y=42..43)
    cv.hline(31, 40, 38, kr[1])
    for y in range(39, 42):
        for x in range(31, 41):
            if y == 39:
                cv.p(x, y, kr[4] if x < 37 else kr[3])
            elif y == 40:
                cv.p(x, y, kr[2])
            else:
                cv.p(x, y, kr[1])
    cv.hline(31, 40, 42, kr[2])
    cv.hline(30, 45, 43, out_c)

    # Folded cream knit throw blanket draped across lower chaise (x=31..40, y=31..37 + front overhang y=38..41)
    for y in range(31, 37):
        for x in range(32, 40):
            if y == 31 or x == 39:
                cv.p(x, y, cr[2])
            else:
                cv.p(x, y, cr[5] if (x + y) % 2 == 0 else cr[4])
    # Blanket hanging over left-front corner of chaise (x=32..37, y=37..41)
    cv.hline(32, 37, 37, cr[6])
    for y in range(38, 41):
        for x in range(32, 38):
            cv.p(x, y, cr[4] if y == 38 else (cr[3] if (x + y) % 2 == 0 else cr[2]))
    # Cute fringe tassels at y=41
    for tx in (32, 34, 36):
        cv.p(tx, 41, cr[4])
        cv.p(tx + 1, 41, cr[1])

    # Accent Cushions: Warm Terracotta pillow at corner of L-junction + small cream lumbar pillow on left
    draw_throw_pillow(cv, 35, 14, ak[1:7], tilt=1)
    draw_throw_pillow(cv, 11, 14, cr[1:7], tilt=-1)
    # Contact shadows under pillows
    cv.hline(32, 38, 18, kr[2])
    cv.hline(8, 14, 18, kr[2])

    # Left Block Armrest (x=2..6, y=9..28) — strictly vertical outer wall x=2
    cv.hline(3, 5, 8, out_c)
    cv.p(2, 9, out_c)
    cv.vline(6, 9, 27, kr[1])
    for y in range(9, 22):
        for x in range(3, 6):
            cv.p(x, y, kr[5] if (y in (9, 21) or x == 3) else (kr[4] if (x + y) % 2 == 0 else ib[3]))
    cv.hline(3, 5, 22, kr[1])
    for y in range(23, 28):
        for x in range(3, 6):
            cv.p(x, y, kr[3] if y == 23 else (kr[2] if y < 26 else kr[1]))
    cv.hline(2, 6, 28, out_c)

    # Right Block Armrest alongside chaise upper half (x=41..45, y=9..33) + chaise side frame (y=34..43)
    cv.hline(42, 44, 8, out_c)
    cv.vline(41, 9, 42, kr[1])
    for y in range(9, 28):
        for x in range(42, 45):
            cv.p(x, y, kr[5] if (y in (9, 27) or x == 42) else (kr[4] if (x + y) % 2 == 0 else ib[3]))
    cv.hline(42, 44, 28, kr[1])
    for y in range(29, 35):
        for x in range(42, 45):
            cv.p(x, y, kr[3] if y == 29 else kr[2])
    # Step down neatly to chaise right base edge (y=35..42) without any angled wall!
    cv.hline(41, 44, 35, out_c)
    # Actually let's make the right armrest extend cleanly down to y=43 OR keep chaise open on lower front?
    # Wait: if right armrest stops at y=35 while x=45 continues to y=43, x=41..45 would expose chaise cushion!
    # Even cleaner: extend chaise cushion across x=31..44 for y=35..42, OR make right armrest a sleek low lounge arm running down to y=43!
    # Let's make the chaise cushion span x=31..44 in front of the shorter right armrest (y=29..37)!
    # Let's refine that right side so it looks like a real designer L-chaise (short right arm at back + wide open chaise footrest in front):
    # Re-trim outer right contour below the short arm:
    for y in range(35, 44):
        cv.p(45, y, (0, 0, 0, 0))  # clear unused outer column below short arm
    # Extend chaise cushion right edge to x=43 (with vertical outer border at x=44) for y=16..43,
    # while the short right armrest sits cleanly on top/side from y=8..29 at x=41..45!
    # Wait — let's check: in strict 3/4, a full-length low block armrest from y=9..43 at x=41..45 OR an armless chaise foot at x=31..44 (both strictly vertical!) — which looks sharper at 48x48?
    # An armless open chaise end (`x=31..44` all the way from `y=16..43`, with the right backrest bay spanning `x=31..44` and NO right arm, OR a full-length sleek side bolster arm) — wait: let's check the brief:
    # "Modern charcoal-grey L-shaped sectional sofa with right-side chaise lounge and warm terracotta cushion"
    # Yes! Designer L-sectionals either have a half-length right arm (`y=8..31`, matching the left arm's depth `y=8..28`!) with the chaise cushion (`x=31..43`) jutting forward past the arm from `y=28..43`!
    # Look how natural & recognizable that is:
    # - Main sofa body (`x=2..45, y=3..28`) has BOTH left (`x=2..6`) and right (`x=41..45`) armrests ending at `y=28`!
    # - And the right-side chaise cushion (`x=30..41`) projects straight forward from `y=16` down to `y=43`!
    # Every single vertical edge (`x=2`, `x=30`, `x=41`, `x=45`) is 100% strictly vertical!
    # Let's draw that exact geometry cleanly!
    # Clean slate for lower chaise projection with ONE continuous outer right L-edge at x=45!
    cv.rect(30, 29, 46, 47, (0, 0, 0, 0))

    # Grounded shadow under projecting wide chaise (x=30..46, y=44..47)
    cv.rect(30, 31, 46, 46, sh0)
    cv.rect(31, 45, 45, 46, sh1)
    cv.hline(32, 44, 47, sh0)

    # Feet at front corners of chaise (x=31, x=42, y=44..45)
    for lx, ly in [(31, 44), (42, 44)]:
        cv.rect(lx, ly, lx + 2, ly + 1, wd[1])
        cv.p(lx, ly, wd[3])

    # Chaise Lounge Cushion projecting straight forward across full right wing:
    # Upper section beside half-armrest (x=31..40, y=16..27) + Full-width open chaise foot (x=31..44, y=28..37)!
    # Strictly vertical inner L-edge x=30 (y=23..43) and outer right edge x=45 (y=9..43)!
    cv.vline(30, 23, 43, out_c)
    cv.vline(45, 9, 43, out_c)

    # Right half-length block armrest along upper chaise (x=41..45, y=8..27)
    cv.hline(42, 44, 8, out_c)
    cv.vline(41, 9, 27, kr[1])
    for y in range(9, 22):
        for x in range(42, 45):
            cv.p(x, y, kr[5] if (y in (9, 21) or x == 42) else (kr[4] if (x + y) % 2 == 0 else ib[3]))
    cv.hline(42, 44, 22, kr[1])
    for y in range(23, 27):
        for x in range(42, 45):
            cv.p(x, y, kr[3] if y == 23 else kr[2])
    cv.hline(41, 45, 27, out_c)

    # Chaise top plane: x=31..40 for y=16..27, widening seamlessly to x=31..44 for y=28..37!
    for y in range(16, 38):
        max_x = 40 if y <= 27 else 44
        for x in range(31, max_x + 1):
            if y == 16:
                cv.p(x, y, kr[1])
            elif y == 28 and x >= 41:
                cv.p(x, y, kr[2])  # subtle contact shadow just in front of half-armrest
            elif y == 26:
                cv.p(x, y, kr[2])  # mid-chaise quilted seam
            elif y == 27 and x <= 40:
                cv.p(x, y, kr[5] if x < 39 else kr[4])
            elif y == 37:
                cv.p(x, y, kr[5] if x < 43 else kr[4])  # front piping highlight
            else:
                cv.p(x, y, kr[4] if (x + y * 2) % 3 != 0 else ib[3])
        if y >= 23:
            cv.p(31, y, kr[5])  # left free piping edge
        if y >= 29:
            cv.p(44, y, kr[3])  # right piping edge

    # Chaise front face (x=31..44, y=38..41) & apron (y=42..43)
    cv.hline(31, 44, 38, kr[1])
    for y in range(39, 42):
        for x in range(31, 45):
            cv.p(x, y, kr[4] if (y == 39 and x < 41) else (kr[3] if y == 39 else (kr[2] if y == 40 else kr[1])))
    cv.hline(31, 44, 42, kr[2])
    cv.hline(30, 45, 43, out_c)

    # Folded cream knit throw blanket draped neatly across lower chaise (x=33..43, y=31..41)
    for y in range(31, 37):
        for x in range(33, 44):
            if y == 31 or x in (33, 43):
                cv.p(x, y, cr[3] if x == 33 else cr[2])
            else:
                cv.p(x, y, cr[5] if (x + y) % 2 == 0 else cr[4])
    cv.hline(34, 42, 37, cr[6])
    for y in range(38, 41):
        for x in range(34, 43):
            cv.p(x, y, cr[4] if y == 38 else (cr[3] if (x + y) % 2 == 0 else cr[2]))
    for tx in (34, 36, 38, 40, 42):
        cv.p(tx, 41, cr[5] if tx % 4 == 2 else cr[2])

    # Re-apply terracotta cushion on top of chaise backrest junction so nothing clipped it
    draw_throw_pillow(cv, 35, 14, ak[1:7], tilt=1)

    return cv.save("mo2k-c01-sofa-sectional-l")


# ---------------------------------------------------------------------------
# 5. mo2k-c01-sofa-modular-1s (2x2 = 32x32) — 모듈형 1인 암체어
# ---------------------------------------------------------------------------
def gen_sofa_modular_1s() -> Path:
    cv = Canvas(2, 2)
    cr = R["cream"]
    ki = R["kinari"]
    wh = R["white"]
    md = R["midori"]
    wd = R["darkwood"]
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Grounded shadow
    cv.rect(3, 29, 29, 30, sh1)
    cv.hline(4, 28, 31, sh0)
    cv.hline(4, 28, 28, sh0)

    # Low recessed block feet
    cv.rect(5, 28, 8, 29, wd[1])
    cv.rect(23, 28, 26, 29, wd[1])

    out_c = cr[0]   # #5e4f5c warm dark taupe outline
    seam_c = cr[1]  # #857466 deep biscuit-tuft channel

    def boucle_col(x: int, y: int, tier: int) -> tuple[int, int, int, int]:
        """Tactile curly boucle wool nub texture across 3 brightness tiers."""
        h = (x * 7 + y * 13) % 5
        if tier == 2:  # bright sunlit 3/4 top plane
            return wh[6] if h == 0 else (cr[6] if h in (1, 2) else ki[5])
        if tier == 1:  # soft midtone front puff
            return cr[5] if h == 0 else (ki[4] if h in (1, 2) else cr[4])
        # shaded lower puff
        return cr[3] if h in (0, 1) else (ki[2] if h in (2, 3) else cr[2])

    # Chunky Chubby Backrest Module (x=4..27, 3/4 top y=2..8 -> 7px deep!, front y=9..14)
    cv.hline(5, 26, 2, out_c)
    cv.p(4, 3, out_c)
    cv.p(27, 3, out_c)
    for y in range(3, 9):
        for x in range(4, 28):
            if x in (4, 27):
                cv.p(x, y, out_c)
            elif x == 15 and y >= 4:
                # Central modular channel tuft crease
                cv.p(x, y, seam_c if y == 8 else cr[3])
            elif y == 3:
                cv.p(x, y, wh[6] if x < 20 else cr[6])
            elif y == 8:
                cv.p(x, y, wh[6])  # plump front-top rim
            else:
                cv.p(x, y, boucle_col(x, y, 2))
    for y in range(9, 15):
        for x in range(5, 27):
            if x == 15:
                cv.p(x, y, seam_c)
            elif y < 13:
                cv.p(x, y, boucle_col(x, y, 1))
            else:
                cv.p(x, y, cr[2])

    # Deep Thick Central Seat Module (x=9..22, 3/4 seat top y=14..20 -> 7px deep!, front y=21..27)
    for y in range(14, 21):
        for x in range(9, 23):
            if y == 14:
                cv.p(x, y, seam_c)
            elif x == 15 and y >= 16:
                # Subtle biscuit tuft indent in seat center
                cv.p(x, y, cr[3] if y < 20 else cr[4])
            elif y == 20:
                cv.p(x, y, wh[6] if x < 20 else cr[6])
            else:
                cv.p(x, y, boucle_col(x, y, 2 if y >= 16 else 1))
    # Biscuit tuft dimple at center of seat (15..16, 17)
    cv.p(15, 17, seam_c)
    cv.p(16, 17, cr[2])
    cv.p(14, 16, wh[6])

    # Small sage-olive lumbar pillow tucked against backrest (x=11..20, y=11..15)
    cv.hline(12, 19, 11, md[1])
    for y in range(12, 15):
        cv.p(11, y, md[1])
        cv.p(20, y, md[1])
        for x in range(12, 20):
            cv.p(x, y, md[6] if (y == 12 and x < 17) else (md[5] if y <= 13 else md[4]))
    cv.hline(12, 19, 15, md[1])

    # Thick chubby front seat cushion face (x=9..22, y=21..27)
    cv.hline(9, 22, 21, cr[2])
    for y in range(22, 27):
        for x in range(9, 23):
            if x == 15 and y < 26:
                cv.p(x, y, cr[2])
            elif y == 22:
                cv.p(x, y, cr[5])
            elif y < 25:
                cv.p(x, y, boucle_col(x, y, 1))
            else:
                cv.p(x, y, boucle_col(x, y, 0))
    cv.hline(9, 22, 27, out_c)

    # Wide Chubby Cushioned Armrest Modules: Left (x=2..8) and Right (x=23..29), 7px wide each!
    # Strictly vertical outer sides x=2 and x=29!
    for side, (ax0, ax1) in enumerate([(2, 8), (23, 29)]):
        cv.hline(ax0 + 1, ax1 - 1, 7, out_c)
        cv.p(ax0, 8, out_c)
        cv.p(ax1, 8, out_c)
        cv.vline(ax0 if side == 0 else ax1, 8, 26, out_c)
        cv.vline(ax1 if side == 0 else ax0, 9, 26, seam_c)
        # Deep chubby 3/4 armrest top (y=8..19 -> 12px deep!)
        for y in range(8, 20):
            for x in range(ax0 + 1, ax1):
                if y == 8 or y == 19:
                    cv.p(x, y, wh[6] if x <= ax0 + 3 else cr[6])
                elif y == 13:
                    # Horizontal modular band stitch across chubby arm!
                    cv.p(x, y, cr[3])
                else:
                    cv.p(x, y, boucle_col(x, y, 2))
        # Plump rounded front face of chubby arm (y=20..27)
        cv.hline(ax0 + 1, ax1 - 1, 20, cr[2])
        for y in range(21, 27):
            for x in range(ax0 + 1, ax1):
                if y == 21:
                    cv.p(x, y, cr[5])
                elif y < 25:
                    cv.p(x, y, boucle_col(x, y, 1))
                else:
                    cv.p(x, y, boucle_col(x, y, 0))
        cv.hline(ax0 + 1, ax1 - 1, 27, out_c)
        cv.p(ax0, 26, out_c)
        cv.p(ax1, 26, out_c)

    return cv.save("mo2k-c01-sofa-modular-1s")


# ---------------------------------------------------------------------------
# 6. mo2k-c01-recliner-leather (2x2 = 32x32) — 가죽 리클라이너 체어
# ---------------------------------------------------------------------------
def gen_recliner_leather() -> Path:
    cv = Canvas(2, 2)
    dw = R["darkwood"]  # #140c14, #22141c, #331e22, #462a28, #5c3a30, #744e3c
    sl = R["soil"]      # #2a1a24 .. #b89a78 (warm espresso leather highlights)
    st = R["steel"]     # side metallic recliner lever
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    out_c = dw[0]  # #140c14 deepest espresso outline (not #000000!)

    # Grounded shadow + heavy recliner rocker base
    cv.rect(4, 29, 28, 30, sh1)
    cv.hline(5, 27, 31, sh0)
    cv.rect(6, 28, 25, 29, st[1])
    cv.hline(7, 24, 28, st[2])

    # Thick Puffy Headrest Pillow + Tiered Lumbar Backrest (x=5..26)
    # 1) Headrest 3/4 plush top plane: y=2..6 (5px deep!)
    cv.hline(7, 24, 1, out_c)
    cv.p(6, 2, out_c)
    cv.p(25, 2, out_c)
    for y in range(2, 7):
        cv.p(5, y, out_c if y >= 3 else (0, 0, 0, 0))
        cv.p(26, y, out_c if y >= 3 else (0, 0, 0, 0))
        for x in range(6, 26):
            if y == 2:
                cv.p(x, y, dw[5] if x < 18 else dw[4])
            elif y in (3, 4):
                # Warm espresso leather crown sheen
                cv.p(x, y, sl[4] if (8 <= x <= 15 and y == 3) else (dw[5] if x < 21 else dw[4]))
            elif y == 5:
                cv.p(x, y, sl[5] if (9 <= x <= 14) else sl[3])
            else:
                cv.p(x, y, dw[4])

    # 2) Thick Headrest Front Pillow (y=7..10) + Horizontal Bolster Crease (y=11) + Lumbar Cushion (y=12..15)
    for y in range(7, 16):
        cv.p(5, y, out_c)
        cv.p(26, y, out_c)
        for x in range(6, 26):
            if x in (8, 23):
                # Vertical stitched headrest ear seams
                cv.p(x, y, dw[1] if y != 11 else out_c)
            elif y == 7:
                cv.p(x, y, dw[4] if x < 19 else dw[3])
            elif y in (8, 9):
                cv.p(x, y, dw[3] if (x + y) % 4 != 0 else dw[4])
            elif y == 10:
                cv.p(x, y, dw[1])
            elif y == 11:
                cv.p(x, y, out_c)  # deep horizontal recliner headrest seam!
            elif y == 12:
                cv.p(x, y, sl[3] if 10 <= x <= 19 else dw[4])  # puffy lumbar top sheen
            elif y in (13, 14):
                cv.p(x, y, dw[3] if x < 20 else dw[2])
            else:
                cv.p(x, y, dw[1])

    # 3) Deep Plush Recliner Seat Top Plane (x=9..22, y=15..20 -> 6px deep!)
    for y in range(15, 21):
        for x in range(9, 23):
            if y == 15:
                cv.p(x, y, dw[1])
            elif y == 16:
                cv.p(x, y, dw[3])
            elif y in (17, 18, 19):
                # Plush padded seat contour with leather sheen on left-front
                is_hi = (10 <= x <= 16) and (y >= 18)
                cv.p(x, y, sl[3] if is_hi else (dw[4] if x < 19 else dw[3]))
            elif y == 20:
                cv.p(x, y, sl[4] if 10 <= x <= 18 else dw[5])  # plump knee-roll highlight!

    # 4) Padded Split Footrest Front Panel (x=9..22, y=21..27)
    cv.hline(9, 22, 21, dw[2])
    for y in range(22, 28):
        for x in range(9, 23):
            if y == 24:
                cv.p(x, y, out_c)  # signature recliner horizontal footrest split seam!
            elif y in (22, 25):
                cv.p(x, y, dw[4] if x < 18 else dw[3])
            elif y in (23, 26):
                cv.p(x, y, dw[2])
            else:
                cv.p(x, y, out_c)

    # 5) Overstuffed Pillow-Top Armrests (Left x=3..8, Right x=23..28) — strictly vertical outer sides!
    for side, (ax0, ax1) in enumerate([(3, 8), (23, 28)]):
        cv.hline(ax0 + 1, ax1 - 1, 10, out_c)
        cv.p(ax0, 11, out_c)
        cv.p(ax1, 11, out_c)
        # Puffy overhanging pillow-pad top (y=11..19 -> 9px deep!)
        for y in range(11, 20):
            cv.p(ax0, y, out_c)
            cv.p(ax1, y, out_c if side == 1 else dw[1])
            if side == 1:
                cv.p(ax0, y, dw[1])
            for x in range(ax0 + 1, ax1):
                if y == 11:
                    cv.p(x, y, dw[5])
                elif y == 19:
                    cv.p(x, y, sl[4] if x <= ax0 + 3 else dw[5])
                elif x in (ax0 + 1, ax0 + 2):
                    cv.p(x, y, sl[3] if y in (13, 14, 17, 18) else dw[5])
                else:
                    cv.p(x, y, dw[4] if x == ax0 + 3 else dw[3])
        # Puffy arm front nose (y=20..22) overhanging slightly over vertical lower base (y=23..27)
        cv.hline(ax0, ax1, 20, out_c if side == 0 else dw[1])
        for y in range(20, 23):
            cv.p(ax0, y, out_c)
            cv.p(ax1, y, out_c)
            for x in range(ax0 + 1, ax1):
                cv.p(x, y, dw[4] if y == 20 else (dw[3] if y == 21 else dw[1]))
        # Lower arm support panel (x=4..8 left, x=23..27 right, y=23..27) — strictly vertical!
        bx0 = ax0 + 1 if side == 0 else ax0
        bx1 = ax1 if side == 0 else ax1 - 1
        for y in range(23, 28):
            cv.p(bx0, y, out_c if side == 0 else dw[1])
            cv.p(bx1, y, dw[1] if side == 0 else out_c)
            for x in range(bx0 + 1, bx1):
                cv.p(x, y, dw[2] if y < 26 else dw[1])
        cv.hline(bx0, bx1, 27, out_c)

    # 6) Signature Chrome/Wood Side Recliner Release Lever on right outer side (x=28..29, y=21..25)
    cv.p(28, 23, st[2])
    cv.p(29, 20, st[1])
    cv.p(29, 21, st[6])  # shiny lever grip top
    cv.p(29, 22, st[5])
    cv.p(29, 23, st[4])
    cv.p(28, 24, st[1])

    return cv.save("mo2k-c01-recliner-leather")


# ---------------------------------------------------------------------------
# 7. mo2k-c01-ottoman-round (1x1 = 16x16) — 원형 패브릭 오토만
# ---------------------------------------------------------------------------
def gen_ottoman_round() -> Path:
    cv = Canvas(1, 1)
    yl = R["yellow"]  # #4a3020, #7a5420, #aa8024, #d4ac38, #ecd060, #f8eca0
    og = R["orange"]  # #4a2028, #783420, #a85420, #d07a2c
    wd = R["wood"]
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Elliptical grounded shadow at base (y=13..15)
    cv.hline(4, 12, 14, sh1)
    cv.hline(5, 11, 15, sh0)
    cv.hline(3, 12, 13, sh0)

    # 3 visible short wooden feet (left x=3..4, front-center-left/right x=11..12, plus center-front peek)
    cv.rect(3, 12, 4, 14, wd[1])
    cv.p(3, 12, wd[4])
    cv.p(3, 13, wd[3])
    cv.rect(11, 12, 12, 14, wd[1])
    cv.p(11, 12, wd[3])

    out_c = yl[0]  # #4a3020 warm dark ochre outline

    # Cylindrical Drum Body below elliptical cap (x=2..13, y=5..12)
    # Bottom curved hem: y=11 at x=3,12; y=12 at x=4..11
    for y in range(5, 13):
        for x in range(2, 14):
            if y == 12 and (x <= 3 or x >= 12):
                continue
            if x in (2, 13):
                if y <= 11:
                    cv.p(x, y, out_c)
                continue
            if (y == 11 and x in (3, 12)) or y == 12:
                cv.p(x, y, out_c)
                continue
            # Cylindrical left-to-right shading + vertical pleated seam texture
            if x in (3, 4):
                col = yl[3]
            elif x in (5, 6, 7):
                col = yl[4] if (x == 5 and y < 10) else yl[3]
            elif x in (8, 9):
                col = yl[2]
            elif x == 10:
                col = og[2]
            else:
                col = yl[1]
            # Subtle vertical upholstery piping seams at x=6 and x=10
            if x == 6 and y >= 8:
                col = yl[2]
            if x == 10 and y >= 8:
                col = yl[1]
            cv.p(x, y, col)

    # TRUE Elliptical 3/4 Top Cushion (y=1..7, 7px tall ellipse — NEVER a flat rectangle!)
    # Row widths for a crisp 12px-wide x 7px-tall ellipse:
    ellipse_spans = {
        1: (5, 10),
        2: (3, 12),
        3: (2, 13),
        4: (2, 13),
        5: (2, 13),
        6: (3, 12),
        7: (5, 10),
    }
    for y, (x0, x1) in ellipse_spans.items():
        for x in range(x0, x1 + 1):
            is_top_rim = (y == 1) or (y == 2 and x in (3, 4, 11, 12)) or (y == 3 and x in (2, 13))
            is_front_piping = (y == 7) or (y == 6 and x in (3, 4, 11, 12)) or (y == 5 and x in (2, 13))
            if is_top_rim:
                cv.p(x, y, out_c)
            elif is_front_piping:
                # Distinct piped bottom rim of elliptical cushion separating top from cylinder body!
                cv.p(x, y, yl[5] if x <= 8 else (yl[4] if x <= 10 else yl[2]))
            else:
                # Rich sunlit mustard-ochre elliptical cushion plane
                if x <= 6 and y <= 4:
                    cv.p(x, y, yl[5] if (x + y) <= 8 else yl[4])
                elif x <= 9:
                    cv.p(x, y, yl[4])
                else:
                    cv.p(x, y, yl[3])

    # Crisp dark separation crease right beneath the front elliptical piping (y=8 at x=5..10, y=7 at x=3..4,11..12)
    for x in range(5, 11):
        cv.p(x, 8, yl[2] if x <= 7 else yl[1])
    cv.p(4, 7, yl[2])
    cv.p(11, 7, yl[1])

    # Central Tufted Button Dimple at (7..8, 4) + 4 subtle radiating tuft creases!
    cv.p(7, 4, yl[1])
    cv.p(8, 4, yl[2])
    cv.p(6, 3, yl[3])
    cv.p(9, 3, yl[3])
    cv.p(6, 5, yl[5])  # puff highlight right below-left of button
    cv.p(7, 5, yl[5])
    cv.p(9, 5, yl[3])

    return cv.save("mo2k-c01-ottoman-round")


# ---------------------------------------------------------------------------
# 8. mo2k-c01-ottoman-storage (2x1 = 32x16) — 수납형 직사각 오토만
# ---------------------------------------------------------------------------
def gen_ottoman_storage() -> Path:
    cv = Canvas(2, 1)
    nv = R["navy"]    # #0e1030, #181c4c, #262e6c, #3a468c, #5a68a8, #8690c4
    bl = R["blue"]    # #101a40 .. #a0c0e0
    br = R["yellow"]  # brass clasp / stitch glint
    wd = R["darkwood"]
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Grounded shadow
    cv.hline(3, 29, 14, sh1)
    cv.hline(4, 28, 15, sh0)

    # Short dark wooden bun feet (y=13..14)
    for lx in (4, 26):
        cv.rect(lx, 13, lx + 1, 14, wd[1])
        cv.p(lx, 13, wd[4])

    out_c = nv[0]  # #0e1030 deep midnight-navy leather outline

    # Hinged Padded Leather Lid (x=2..29, 3/4 top y=1..6 -> 6px deep!, overhanging front lip y=7, hinge shadow y=8)
    # Strictly vertical outer sides x=2 and x=29!
    cv.hline(3, 28, 1, out_c)
    for y in range(2, 7):
        cv.p(2, y, out_c)
        cv.p(29, y, out_c)
        for x in range(3, 29):
            if y == 2:
                cv.p(x, y, nv[4] if x < 22 else nv[3])
            elif y in (3, 4, 5):
                # 3 stitched tufted squares across top: (3..10), (11..20), (21..28)
                if x in (11, 20):
                    cv.p(x, y, nv[2])  # stitched dividing seam
                else:
                    is_sheen = (x in (5, 6, 13, 14, 22, 23)) and y == 3
                    cv.p(x, y, nv[5] if is_sheen else (nv[4] if (x + y) % 4 != 0 else bl[3]))
            elif y == 6:
                # Crisp front-top leather highlight piping!
                cv.p(x, y, nv[5] if x < 25 else nv[4])

    # Tufted leather button dimples in center of the 3 lid squares
    for bx in (7, 15, 24):
        cv.p(bx, 4, nv[1])
        cv.p(bx - 1, 3, nv[5])
        cv.p(bx + 1, 4, nv[2])

    # Lid Front Overhang Lip (y=7) + Recessed Hinge Shadow Seam (y=8)
    cv.p(2, 7, out_c)
    cv.p(29, 7, out_c)
    for x in range(3, 29):
        cv.p(x, 7, nv[3] if x < 20 else nv[2])
    cv.hline(2, 29, 8, out_c)  # unmistakable hinged storage lid overhang crease!

    # Lower Storage Chest Body (x=3..28, y=9..12) — recessed 1px under overhanging padded lid, strictly vertical!
    for y in range(9, 13):
        cv.p(3, y, out_c)
        cv.p(28, y, out_c)
        for x in range(4, 28):
            if y == 12:
                cv.p(x, y, out_c)
            elif y == 9:
                # Contrast stitch line along upper chest rim
                cv.p(x, y, nv[3] if x % 2 == 0 else nv[2])
            elif y == 10:
                cv.p(x, y, nv[2] if x < 20 else nv[1])
            else:
                cv.p(x, y, nv[1])

    # Small brass center pull tab / leather strap clasp at (15..16, 8..10)
    cv.p(15, 8, br[3])
    cv.p(16, 8, br[2])
    cv.p(15, 9, br[5])
    cv.p(16, 9, br[3])
    cv.p(15, 10, nv[0])
    cv.p(16, 10, nv[0])

    return cv.save("mo2k-c01-ottoman-storage")


# ---------------------------------------------------------------------------
# 9. mo2k-c01-daybed-modern (3x2 = 48x32) — 모던 데이베드 소파
# ---------------------------------------------------------------------------
def gen_daybed_modern() -> Path:
    cv = Canvas(3, 2)
    md = R["midori"]     # #12222c .. #d0dcb8 (8-step sage linen)
    cd = R["cedar"]      # warm mid-century oak (#3b2634 .. #e6c898)
    fw = R["floorwood"]  # warm honey oak highlights
    cr = R["cream"]      # woven cream throw
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Grounded shadow
    cv.rect(3, 29, 45, 30, sh1)
    cv.hline(4, 44, 31, sh0)
    cv.hline(5, 43, 28, sh0)

    # Mid-century oak legs: 2 recessed darker rear legs + 2 warm front legs + center support
    for rx in (7, 39):
        cv.rect(rx, 26, rx + 1, 28, cd[0])
        cv.p(rx, 26, cd[1])
    for fx in (4, 41):
        cv.rect(fx, 26, fx + 2, 30, cd[1])
        cv.vline(fx, 26, 29, cd[5])
        cv.vline(fx + 1, 26, 29, cd[3])
        cv.p(fx + 1, 30, cd[0])

    out_sage = md[0]  # #12222c
    out_wood = cd[0]  # #3b2634

    # Wide Tufted Sage Linen Mattress (x=2..45, strictly vertical outer ends!)
    # 3/4 Mattress Top Plane: y=9..18 (10px deep!), Front Mattress Thickness: y=19..22 (4px)
    cv.hline(3, 44, 8, out_sage)
    for y in range(9, 19):
        cv.p(2, y, out_sage)
        cv.p(45, y, out_sage)
        for x in range(3, 45):
            if y == 9:
                cv.p(x, y, md[6])
            elif y == 18:
                cv.p(x, y, md[7] if x < 38 else md[6])  # crisp front piping
            else:
                # Subtle linen slub weave
                cv.p(x, y, md[5] if (x + y * 2) % 3 != 0 else md[4])

    # Neat 2x4 grid of mid-century mattress button tufts across center expanse
    for ty in (12, 15):
        for tx in (13, 20, 27, 34):
            cv.p(tx, ty, md[2])
            cv.p(tx + 1, ty, md[3])
            cv.p(tx - 1, ty - 1, md[6])

    # Mattress Front Vertical Edge (y=19..22)
    cv.hline(3, 44, 19, md[2])  # piping seam
    for y in range(20, 23):
        cv.p(2, y, out_sage)
        cv.p(45, y, out_sage)
        for x in range(3, 45):
            if y == 20:
                cv.p(x, y, md[4] if x < 34 else md[3])
            elif y == 21:
                cv.p(x, y, md[3] if (x + y) % 3 != 0 else md[2])
            else:
                cv.p(x, y, md[1])

    # Solid Mid-Century Oak Platform Apron Rail (x=2..45, y=23..25)
    cv.hline(2, 45, 23, cd[5])  # sunlit wood lip
    for x in range(3, 45):
        # Warm oak grain streaks
        cv.p(x, 23, cd[6] if x % 7 in (1, 2) else cd[5])
        cv.p(x, 24, fw[4] if x % 6 != 0 else cd[3])
        cv.p(x, 25, out_wood)
    cv.vline(2, 23, 25, out_wood)
    cv.vline(45, 23, 25, out_wood)
    # Dovetail/tenon wood joint accents near ends
    for jx in (5, 42):
        cv.p(jx, 24, cd[2])

    # Casual cream-and-ochre throw blanket draped across right-center of daybed (x=27..35, y=9..23)
    for y in range(9, 19):
        for x in range(27, 36):
            if x in (27, 35):
                cv.p(x, y, cr[2])
            elif y in (11, 15):
                cv.p(x, y, R["yellow"][3])  # subtle ochre stripe woven into cream throw!
            else:
                cv.p(x, y, cr[5] if (x + y) % 2 == 0 else cr[4])
    cv.hline(28, 34, 18, cr[6])
    for y in range(19, 24):
        cv.p(27, y, cr[1])
        cv.p(35, y, cr[1])
        for x in range(28, 35):
            if y == 21:
                cv.p(x, y, R["yellow"][2])
            else:
                cv.p(x, y, cr[4] if y == 19 else cr[3])
    for tx in (28, 30, 32, 34):
        cv.p(tx, 24, cr[5])

    # Cylindrical Bolster Pillows on BOTH Ends: Left (x=4..9) and Right (x=38..43)
    # Lying front-to-back in 3/4 view: cylindrical top (y=6..15) + circular pleated front end-cap (y=15..19)!
    for side, (bx0, bx1) in enumerate([(4, 9), (38, 43)]):
        cv.hline(bx0 + 1, bx1 - 1, 5, out_sage)
        # Cylindrical barrel running front-to-back (y=6..15)
        for y in range(6, 16):
            cv.p(bx0, y, out_sage)
            cv.p(bx1, y, out_sage if side == 1 else md[1])
            if side == 1:
                cv.p(bx0, y, md[1])
            cv.p(bx0 + 1, y, md[7] if y < 14 else md[6])  # bright top-left cylinder highlight
            cv.p(bx0 + 2, y, md[6])
            cv.p(bx0 + 3, y, md[5])
            cv.p(bx0 + 4, y, md[3])
        # Circular front end-cap of cylindrical bolster (y=15..19) with central button pleat!
        cv.hline(bx0 + 1, bx1 - 1, 15, md[6])
        for y in range(16, 19):
            cv.p(bx0, y, out_sage)
            cv.p(bx1, y, out_sage)
            for x in range(bx0 + 1, bx1):
                cv.p(x, y, md[4] if x <= bx0 + 2 else md[3])
        # Central button gather on bolster end-cap
        cv.p(bx0 + 2, 17, md[1])
        cv.p(bx0 + 3, 17, md[2])
        cv.p(bx0 + 1, 16, md[6])
        cv.hline(bx0 + 1, bx1 - 1, 19, out_sage)
        # Cast shadow from bolster onto mattress right beside it
        if side == 0:
            cv.vline(10, 10, 18, md[3])
        else:
            cv.vline(37, 10, 18, md[3])

    return cv.save("mo2k-c01-daybed-modern")


# ---------------------------------------------------------------------------
# 10. mo2k-c01-beanbag-lounge (2x2 = 32x32) — 대형 빈백 라운지 체어
# ---------------------------------------------------------------------------
def gen_beanbag_lounge() -> Path:
    cv = Canvas(2, 2)
    ak = R["aka"]    # #2b1430, #4a1c34, #6e2a36, #8e3c38, #ac5640, #c87850, #e0a070, #f0cc9c
    bk = R["brick"]  # #2e1830 .. #dc9c74
    cr = R["cream"]
    sh0, sh1 = R["asphalt"][0], R["pavement"][0]

    # Wide rounded grounded shadow beneath slouchy beanbag belly (y=27..30)
    cv.hline(6, 26, 28, sh0)
    cv.hline(5, 27, 29, sh1)
    cv.hline(7, 25, 30, sh0)

    out_c = ak[0]  # #2b1430 deep terracotta-plum outline

    # Organic Pear / Lounge Beanbag Silhouette (y=3..28):
    # Raised slouchy backrest crown at top (y=3..11) widening smoothly into puffed lounge bolsters & round base (x=3..28, y=12..28)
    row_spans = {
        3: (11, 20),
        4: (9, 22),
        5: (8, 23),
        6: (7, 24),
        7: (7, 24),
        8: (6, 25),
        9: (6, 25),
        10: (5, 26),
        11: (5, 26),
        12: (4, 27),
        13: (4, 27),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
    }

    # Canvas carry-handle loop at peak (x=14..17, y=2)
    cv.hline(14, 17, 2, ak[1])
    cv.p(15, 2, ak[5])
    cv.p(16, 2, ak[4])

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            # Clean 1px organic outline
            prev_span = row_spans.get(y - 1)
            next_span = row_spans.get(y + 1)
            is_border = (
                x == x0
                or x == x1
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_border:
                cv.p(x, y, out_c)
                continue

            # Zones inside the 3/4 lounge beanbag:
            # A) Upper Backrest Crown 3/4 Top & Slouch (y=4..11)
            if y <= 11:
                if y <= 6:
                    col = ak[6] if x < 17 else ak[5]
                    if y == 4 and 11 <= x <= 16:
                        col = ak[7]  # warm sunlit crown highlight
                else:
                    # Front-sloping backrest feeding down into seat cradle
                    col = ak[5] if x < 15 else (ak[4] if x < 21 else ak[3])
                cv.p(x, y, col)

            # B) Deep Sunken 3/4 Seat Cradle (x=8..23, y=12..20) flanked by Puffed Side Bolster Walls!
            elif y <= 20:
                if x <= 7:
                    # Left puffed bolster rim (bright sunlit 3/4 top!)
                    col = ak[7] if x in (4, 5) and y <= 18 else ak[6] if x <= 6 else ak[5]
                elif x >= 24:
                    # Right puffed bolster rim
                    col = ak[5] if x == 24 else (ak[4] if x <= 26 else ak[3])
                else:
                    # Sunken 3/4 seat bowl (9px deep!)
                    dist_center = abs(x - 15.5) + abs(y - 15.5) * 1.2
                    if y == 12:
                        col = ak[3]  # backrest-to-seat fold shadow
                    elif y == 20:
                        col = ak[6] if x < 19 else ak[5]  # puffy front seat lip highlight!
                    elif dist_center < 4.2:
                        col = ak[3] if y <= 16 else ak[4]  # deep cozy sit hollow
                    else:
                        col = bk[5] if (x < 15 and (x + y) % 3 != 0) else ak[4]
                cv.p(x, y, col)

            # C) Plump Bulging Front Belly Squishing onto Floor (y=21..27)
            else:
                if y == 21:
                    col = ak[6] if 7 <= x <= 18 else (ak[5] if x < 23 else ak[3])
                elif y <= 24:
                    col = ak[5] if x < 12 else (ak[4] if x < 20 else (ak[3] if x < 25 else ak[2]))
                elif y <= 26:
                    col = ak[3] if x < 17 else ak[2]
                else:
                    col = ak[1]
                cv.p(x, y, col)

    # Signature Beanbag Cloth Folds, Baseball Double-Stitch Panel Seams, and Compression Wrinkles!
    # Left & Right curved panel seams running from backrest crown down over front belly:
    left_seam = [(10, 5), (9, 7), (8, 9), (8, 11), (7, 13), (7, 15), (7, 17), (8, 19), (8, 21), (9, 23), (10, 25)]
    right_seam = [(21, 5), (22, 7), (23, 9), (23, 11), (24, 13), (24, 15), (24, 17), (23, 19), (23, 21), (22, 23), (21, 25)]
    for sx, sy in left_seam:
        cv.p(sx, sy, ak[3])
        cv.p(sx - 1, sy, ak[6] if sy < 21 else ak[5])
    for sx, sy in right_seam:
        cv.p(sx, sy, ak[2])
        cv.p(sx + 1, sy, ak[5] if sy < 19 else ak[3])

    # Soft radiating cloth tension creases inside the sunken seat cradle
    for cx, cy, cc in [
        (12, 14, ak[2]), (13, 15, ak[2]), (14, 15, ak[5]),
        (19, 14, ak[2]), (18, 15, ak[2]), (17, 16, ak[3]),
        (14, 17, ak[2]), (15, 17, ak[2]), (16, 17, ak[2]),
        (13, 18, ak[5]), (14, 18, ak[6]), (15, 18, ak[6]),
        # Squish gathers near bottom belly
        (11, 25, ak[2]), (12, 26, ak[2]), (11, 24, ak[5]),
        (19, 25, ak[1]), (20, 24, ak[1]),
    ]:
        cv.p(cx, cy, cc)

    # Small cozy cream knit cushion resting casually in the beanbag hollow (x=11..17, y=11..15)
    draw_throw_pillow(cv, 14, 13, cr[1:7], tilt=-1)

    return cv.save("mo2k-c01-beanbag-lounge")


# ---------------------------------------------------------------------------
# 4x Labeled Preview Sheet Generator
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("mo2k-c01-sofa-fabric-3s", "3x2 (48x32)", "Fabric 3S Sofa"),
    ("mo2k-c01-sofa-leather-3s", "3x2 (48x32)", "Cognac Leather 3S"),
    ("mo2k-c01-sofa-velvet-2s", "2x2 (32x32)", "Emerald Velvet 2S"),
    ("mo2k-c01-sofa-sectional-l", "3x3 (48x48)", "Charcoal L-Sectional"),
    ("mo2k-c01-sofa-modular-1s", "2x2 (32x32)", "Cream Boucle 1S"),
    ("mo2k-c01-recliner-leather", "2x2 (32x32)", "Espresso Recliner"),
    ("mo2k-c01-ottoman-round", "1x1 (16x16)", "Round Mustard Ottoman"),
    ("mo2k-c01-ottoman-storage", "2x1 (32x16)", "Navy Storage Ottoman"),
    ("mo2k-c01-daybed-modern", "3x2 (48x32)", "Oak & Sage Daybed"),
    ("mo2k-c01-beanbag-lounge", "2x2 (32x32)", "Terracotta Beanbag"),
]


def render_preview_4x() -> Path:
    cols = 5
    rows = 2
    cell_w = 244
    cell_h = 304
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 54 + rows * cell_h + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (34, 32, 46, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 18),
        "Modern Objects 2,000 - c01_b01 (Sofas & Recliners 10) - 4x Nearest + 1x Preview (16px Grid)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, dim_str, label) in enumerate(ITEMS_META):
        c = idx % cols
        r = idx // cols
        cx = pad + c * cell_w
        cy = 50 + r * cell_h

        # Card background
        draw.rectangle([cx + 4, cy + 4, cx + cell_w - 6, cy + cell_h - 6], fill=(52, 49, 66, 255), outline=(84, 78, 104, 255))

        spr = Image.open(PIECES_DIR / f"{item_id}.png").convert("RGBA")
        up = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)

        # Draw subtle 64px (=16px*4) tile grid inside preview box (guaranteed clear of 1x badge)
        ox = cx + (cell_w - up.width) // 2
        oy = cy + 56 + (196 - up.height) // 2
        for ty in range(spr.height // 16):
            for tx in range(spr.width // 16):
                gx0 = ox + tx * 64
                gy0 = oy + ty * 64
                bg = (72, 68, 88, 255) if (tx + ty) % 2 == 0 else (64, 60, 80, 255)
                draw.rectangle([gx0, gy0, gx0 + 63, gy0 + 63], fill=bg)
        draw.rectangle([ox - 1, oy - 1, ox + up.width, oy + up.height], outline=(112, 106, 128, 255))

        sheet.alpha_composite(up, (ox, oy))

        # 1x true-scale preview neatly framed in top-right header strip
        bx0 = cx + cell_w - spr.width - 18
        by0 = cy + 10
        draw.rectangle([bx0 - 3, by0 - 2, bx0 + spr.width + 2, by0 + spr.height + 2], fill=(64, 60, 80, 255), outline=(92, 86, 112, 255))
        sheet.alpha_composite(spr, (bx0, by0))
        draw.text((cx + 12, cy + 14), f"#{idx + 1:02d}  [Class A]", fill=(164, 220, 192, 255), font=font)

        draw.text((cx + 12, cy + cell_h - 42), f"{label}", fill=(250, 243, 220, 255), font=font)
        draw.text((cx + 12, cy + cell_h - 24), f"{item_id} ({dim_str})", fill=(180, 176, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    generators = [
        gen_sofa_fabric_3s,
        gen_sofa_leather_3s,
        gen_sofa_velvet_2s,
        gen_sofa_sectional_l,
        gen_sofa_modular_1s,
        gen_recliner_leather,
        gen_ottoman_round,
        gen_ottoman_storage,
        gen_daybed_modern,
        gen_beanbag_lounge,
    ]
    for fn in generators:
        out = fn()
        with Image.open(out) as im:
            print(f"Generated {out.name}: {im.width}x{im.height}")
    prev = render_preview_4x()
    print(f"Preview sheet: {prev}")


if __name__ == "__main__":
    main()
