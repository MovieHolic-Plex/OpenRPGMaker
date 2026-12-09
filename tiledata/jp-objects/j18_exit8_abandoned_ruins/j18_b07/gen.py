#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b07
(폐유원지·폐호텔·폐상점가 10종:
 잡초 속 기울어진 폐유원지 관람차 곤돌라·칠 벗겨진 폐유원지 판다 동전 놀이기구·
 화면 깨진 먼지 쌓인 80년대 폐오락기·폐온천호텔 로비 먼지 쌓인 프런트·열쇠장·
 스프링 튀어나온 폐호텔 찢긴 벨벳 소파·유리 깨지고 덩굴 감긴 방치된 폐자판기·
 낙서·낡은 전단 붙은 폐상점가 셔터·전선 늘어진 부서진 스낵바 네온 간판·
 이끼·풀 돋은 80년대 녹슨 폐세단 잔해·금간 폐아스팔트를 뚫고 자란 잡초 데칼)

Palette: 100% locked to harness/object-gen-v2/palettes/fable-city.json
Hard Constraints:
  - pv = 0 (strict palette lock)
  - av = 0 (binary alpha 0 or 255 only)
  - #000000 pure black = 0px
  - ZERO baked-in people
  - True 3/4 top-down orthographic perspective matching Fable City / Beodeul-hang style
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def hex_to_rgba(h: str) -> RGBA:
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    assert (r, g, b) != (0, 0, 0), "Pure black #000000 is strictly forbidden"
    return (r, g, b, 255)


def load_palette() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    return {name: [hex_to_rgba(c) for c in ramp] for name, ramp in data["ramps"].items()}


P = load_palette()
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class PixelCanvas:
    """Strict palette-locked, binary-alpha pixel canvas for 1-pass pixel authoring."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self._px = self.img.load()

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            assert c[3] in (0, 255), f"Alpha violation: {c}"
            if c[3] == 255:
                assert c[:3] != (0, 0, 0), "Pure black #000000 violation"
                assert c[:3] in ALLOWED_RGB, f"Palette violation: {c}"
            self._px[x, y] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self._px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.px(x, y, c)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, c)

    def box(self, x1: int, y1: int, x2: int, y2: int, c: RGBA) -> None:
        self.hline(x1, x2, y1, c)
        self.hline(x1, x2, y2, c)
        self.vline(x1, y1, y2, c)
        self.vline(x2, y1, y2, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if ((x - cx) / max(rx, 0.01)) ** 2 + ((y - cy) / max(ry, 0.01)) ** 2 <= 1.0:
                    self.px(x, y, c)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# Shared Haikyo Decay, Moss & Overgrowth Helpers
# ---------------------------------------------------------------------------
def _draw_weed_tuft(c: PixelCanvas, cx: int, by: int, height: int = 5, dandelion: str = "") -> None:
    """Draws a crisp layered 3/4 green weed blade cluster sprouting from (cx, by)."""
    fl = P["foliage"]
    gn = P["green"]
    lw = P["lawn"]
    yl = P["yellow"]
    wh = P["white"]
    cw = P["coolwhite"]

    # Dark base root shadow
    c.hline(cx - 2, cx + 2, by, fl[0])
    c.hline(cx - 1, cx + 1, by - 1, fl[1])
    # Left arching blade
    c.line(cx - 1, by - 1, cx - 3, by - max(2, height - 2), fl[2])
    c.px(cx - 3, by - max(2, height - 1), fl[4])
    # Center tall blade
    c.vline(cx, by - height, by - 1, lw[3])
    c.px(cx, by - height, fl[5])
    # Right arching blades
    c.line(cx + 1, by - 1, cx + 3, by - max(2, height - 2), gn[2])
    c.px(cx + 2, by - max(2, height - 1), gn[4])
    if height >= 5:
        c.line(cx - 1, by - 2, cx - 2, by - height + 1, fl[3])
        c.px(cx - 2, by - height + 1, fl[5])
        c.px(cx + 1, by - height + 2, lw[4])

    if dandelion == "yellow":
        fy = by - height - 1
        c.px(cx, fy, yl[4])
        c.px(cx - 1, fy, yl[5])
        c.px(cx + 1, fy, yl[3])
        c.px(cx, fy - 1, yl[5])
    elif dandelion == "puff":
        fy = by - height - 1
        c.px(cx, fy, wh[5])
        c.px(cx - 1, fy, cw[4])
        c.px(cx + 1, fy, cw[3])
        c.px(cx, fy - 1, wh[6])


def _draw_ivy_leaf(c: PixelCanvas, cx: int, cy: int, size: int = 2) -> None:
    """Draws a crisp emerald ivy leaf cluster (2-4px)."""
    fl = P["foliage"]
    gn = P["green"]
    c.px(cx, cy, fl[2])
    c.px(cx - 1, cy, fl[3])
    c.px(cx + 1, cy, fl[1])
    c.px(cx, cy - 1, fl[4])
    c.px(cx, cy + 1, fl[1])
    if size >= 2:
        c.px(cx - 1, cy - 1, fl[5])
        c.px(cx + 1, cy - 1, gn[3])
        c.px(cx - 1, cy + 1, fl[2])


def _draw_moss(c: PixelCanvas, x0: int, y0: int, w: int, h: int) -> None:
    """Draws velvety green-olive moss patch on damp steel, wood or concrete."""
    ms = P["moss"]
    fl = P["foliage"]
    for dy in range(h):
        for dx in range(w):
            if w > 2 and dx in (0, w - 1) and dy in (0, h - 1):
                continue
            v = (dx * 5 + dy * 3) % 4
            tone = ms[4] if (dy == 0 and v < 2) else (ms[3] if v != 3 else fl[2])
            if dy == h - 1:
                tone = ms[1]
            c.px(x0 + dx, y0 + dy, tone)


# ---------------------------------------------------------------------------
# 1. jp-j18-ruin-ferris-cab (3x3 = 48x48, Class A)
# Faded peeling pastel-blue abandoned amusement-park Ferris wheel gondola
# resting tilted in tall green weeds.
# ---------------------------------------------------------------------------
def gen_ruin_ferris_cab() -> None:
    c = PixelCanvas(48, 48)
    tl = P["tile"]
    gl = P["glass"]
    bl = P["blue"]
    cr = P["cream"]
    st = P["steel"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    rd = P["red"]
    pk = P["pink"]
    yl = P["yellow"]
    fl = P["foliage"]
    lw = P["lawn"]

    # --- GROUND BED OF TALL WEEDS & CONTACT SHADOW (y=36..46) ---
    c.ellipse_fill(24.0, 41.5, 19.5, 4.0, kr[1])
    c.ellipse_fill(24.5, 42.5, 16.5, 2.8, fl[0])

    # Background tall weeds behind gondola sides
    for wx, wh_h, flw in ((6, 7, ""), (9, 8, "yellow"), (38, 7, ""), (41, 8, "puff"), (43, 5, "")):
        _draw_weed_tuft(c, wx, 41, wh_h, flw)

    # --- RUSTED TOP SUSPENSION YOKE & SNAPPED AXLE BRACKET (x=17..31, y=2..10) ---
    # Bent steel A-frame hanger arm bolted to gondola roof crown
    c.box(21, 2, 26, 5, st[0])
    c.rect(22, 3, 25, 4, ch[3])
    c.px(23, 3, kr[0])  # snapped hollow axle ring
    c.px(24, 2, st[4])  # metallic catchlight on broken hanger ear
    # Diagonal yoke struts down to roof mounting collar (slightly canted right)
    c.line(21, 5, 16, 9, st[2])
    c.line(22, 5, 17, 9, ch[3])
    c.line(26, 5, 31, 10, ch[2])
    c.line(25, 5, 30, 10, st[3])
    # Roof mounting flange plate (x=15..32, y=8..10)
    c.rect(16, 8, 31, 10, st[1])
    c.hline(17, 30, 9, ch[3])
    c.px(18, 9, st[4])
    c.px(29, 9, st[4])

    # --- CLASS A 3/4 DOMED PASTEL-BLUE GONDOLA ROOF CAP (8px deep: y=9..16) ---
    # Slight 1px settle tilt down toward the right while keeping crisp vertical cabin walls
    def tilt(x: int) -> int:
        return 1 if x >= 27 else 0

    # Roof top plane (x=9..39, y=9..16) with retro amusement-park cream & pastel-blue radial ribs
    for x in range(9, 40):
        ty = tilt(x)
        inset = 0
        if x in (9, 39):
            inset = 3
        elif x in (10, 38):
            inset = 2
        elif x in (11, 37):
            inset = 1
        y_top = 9 + inset + ty
        y_bot = 15 + ty
        c.px(x, y_top, tl[0])  # crisp non-black outer roof contour
        for y in range(y_top + 1, y_bot + 1):
            # Alternating pastel-blue and faded cream radial canopy stripes
            stripe = ((x - 9) // 5) % 2
            if stripe == 0:
                tone = gl[6] if (y <= y_top + 2 and x < 26) else (gl[5] if y < y_bot else tl[4])
            else:
                tone = cr[5] if (y <= y_top + 2 and x < 26) else (cr[4] if y < y_bot else cr[3])
            c.px(x, y, tone)
        # 1px crisp front canopy rim highlight + 1px dark under-eave shadow
        c.px(x, y_bot + 1, gl[6] if x < 27 else tl[5])
        c.px(x, y_bot + 2, tl[1])

    # Peeling paint & rust patches on roof cap
    c.rect(28, 12, 32, 14, ch[3])
    c.px(29, 13, br[2])
    c.px(33, 13, cr[6])  # curled peeling paint edge
    _draw_moss(c, 12, 11, 5, 3)

    # --- UPPER PANORAMIC WINDOW BAND & 3/4 INTERIOR (x=10..38, y=17..28) ---
    for x in range(10, 39):
        ty = tilt(x)
        c.vline(x, 18 + ty, 27 + ty, gl[1])

    # 3/4 Interior visible through open/broken gondola windows (NO people!)
    # Faded pink-red vinyl bench seats curving along back wall + center spinning tea-cup pole
    c.rect(13, 21, 21, 25, pk[2])
    c.hline(13, 21, 21, pk[4])  # 3/4 top edge of rear bench backrest
    c.hline(13, 21, 24, rd[2])
    c.rect(27, 22, 35, 26, pk[2])
    c.hline(27, 35, 22, pk[3])
    # Center round safety wheel / table knob inside cabin
    c.vline(24, 23, 27, st[2])
    c.hline(22, 26, 23, cr[4])
    c.hline(23, 25, 24, cr[3])

    # Vertical pastel-blue window mullions & outer pillars (left x=10..11, mid-left x=18..19, mid-right x=29..30, right x=37..38)
    pillars = [(10, 11, tl[0], gl[5]), (18, 19, tl[1], gl[5]), (29, 30, tl[1], tl[4]), (37, 38, tl[2], tl[0])]
    for px1, px2, c_l, c_r in pillars:
        ty = tilt(px1)
        c.vline(px1, 17 + ty, 28 + ty, c_l)
        c.vline(px2, 17 + ty, 28 + ty, c_r)

    # Cracked & jagged broken window glass shards clinging to frames
    # Left pane intact dusty glass with diagonal reflection
    c.line(12, 20, 16, 24, gl[4])
    c.line(13, 25, 17, 21, gl[3])
    # Center door pane shattered open (dark void + sharp glass teeth at corners)
    c.px(20, 18, gl[5])
    c.px(21, 18, gl[4])
    c.px(20, 19, gl[6])
    c.px(28, 19, gl[4])
    c.px(28, 26, gl[5])
    c.px(27, 27, gl[4])
    # Right pane cracked spiderweb
    c.line(31, 19, 36, 26, gl[4])
    c.line(36, 20, 32, 25, gl[5])

    # --- LOWER ROUNDED PASTEL-BLUE FIBERGLASS GONDOLA TUB (x=10..38, y=27..41) ---
    for x in range(10, 39):
        ty = tilt(x)
        bot_trim = 0
        if x in (10, 38):
            bot_trim = 3
        elif x in (11, 37):
            bot_trim = 2
        elif x in (12, 36):
            bot_trim = 1
        y0 = 28 + ty
        y1 = 40 + ty - bot_trim

        # Waistline cream bumper moulding at y0..y0+1
        c.px(x, y0, cr[5] if x < 28 else cr[3])
        c.px(x, y0 + 1, cr[3] if x < 28 else cr[2])

        for y in range(y0 + 2, y1):
            if x in (10, 38):
                c.px(x, y, tl[0])
            elif x < 16:
                c.px(x, y, gl[5] if y < y1 - 3 else tl[4])
            elif x > 32:
                c.px(x, y, tl[3] if y < y1 - 3 else tl[2])
            else:
                c.px(x, y, gl[4] if y < y1 - 3 else tl[3])
        c.px(x, y1, tl[0])

    # Central cabin door (x=19..29, slightly ajar with 1px dark gap on right seam!)
    c.vline(19, 28, 40, tl[1])
    c.vline(29, 29, 41, kr[0])  # ajar dark door gap
    c.vline(28, 29, 40, tl[2])
    c.rect(26, 31, 27, 32, ch[3])  # rusted door latch handle

    # Faded retro yellow/cream star-circle amusement emblem on center gondola door (x=22..25, y=33..36)
    c.rect(22, 33, 25, 36, yl[3])
    c.px(23, 34, yl[5])
    c.px(24, 34, cr[5])
    c.px(25, 36, ch[3])  # rust eating into emblem

    # Peeling pastel-blue paint flakes & heavy rust stains along lower hull
    c.rect(13, 35, 16, 37, ch[3])
    c.px(14, 36, br[2])
    c.px(16, 34, gl[6])  # curled peeling paint flake highlight
    c.rect(31, 34, 35, 38, ch[2])
    c.px(33, 36, ch[4])
    _draw_moss(c, 15, 37, 6, 3)

    # --- FOREGROUND TALL GREEN WEEDS & DANDELIONS SWALLOWING TILTED BASE ---
    for wx, by, wh_h, flw in (
        (11, 42, 6, ""),
        (15, 43, 5, "yellow"),
        (20, 44, 5, ""),
        (26, 44, 6, ""),
        (31, 44, 7, "yellow"),
        (36, 43, 6, "puff"),
        (40, 42, 5, ""),
    ):
        _draw_weed_tuft(c, wx, by, wh_h, flw)

    # Creeping ivy tendril climbing left gondola corner
    c.line(11, 40, 12, 31, fl[2])
    _draw_ivy_leaf(c, 12, 34, 2)
    _draw_ivy_leaf(c, 13, 30, 1)

    c.save("jp-j18-ruin-ferris-cab")


# ---------------------------------------------------------------------------
# 2. jp-j18-ruin-kiddie-rd (3x2 = 48x32, Class B)
# Eerie weathered chipped-paint retro panda coin-operated rooftop kiddie ride
# with cracked visor.
# ---------------------------------------------------------------------------
def gen_ruin_kiddie_rd() -> None:
    c = PixelCanvas(48, 32)
    wh = P["white"]
    sn = P["stone"]
    kr = P["kuro"]
    ib = P["ibushi"]
    rd = P["red"]
    br = P["brick"]
    cr = P["cream"]
    yl = P["yellow"]
    pk = P["pink"]
    gl = P["glass"]
    st = P["steel"]
    ch = P["cha"]

    # --- GROUND CONTACT SHADOW (x=5..43, y=26..30) ---
    c.rect(6, 27, 42, 29, kr[1])
    c.hline(8, 40, 30, kr[2])

    # --- CLASS B METAL ROCKER PLATFORM BASE (x=6..41, y=20..28) ---
    # 4px deep 3/4 platform top mat (y=20..23) + 1px front lip (y=24) + 3px front skirt (y=25..27)
    c.box(6, 20, 41, 28, br[0])
    for y in range(21, 24):
        for x in range(7, 41):
            # Faded retro red & cream checkerboard non-slip deck mat
            chk = ((x - 7) // 4 + (y - 21) // 2) % 2
            c.px(x, y, rd[3] if chk == 0 else cr[3])
    # Dust & rust patches on platform deck
    c.rect(11, 21, 16, 22, sn[3])
    c.rect(26, 22, 31, 23, ch[3])
    _draw_moss(c, 7, 22, 4, 3)

    # Crisp 1px front deck lip (y=24) + front metal base apron (y=25..27)
    c.hline(7, 40, 24, cr[4])
    c.hline(25, 31, 24, ch[4])
    c.rect(7, 25, 40, 27, rd[2])
    c.hline(7, 40, 25, br[1])  # under-lip eave shadow
    # Chipped paint & rust spots on base skirt
    c.rect(13, 26, 17, 27, ch[2])
    c.rect(29, 25, 34, 27, st[2])
    c.px(31, 26, ch[3])

    # Accordion rubber spring boot under panda belly (x=19..26, y=18..22)
    c.rect(19, 18, 26, 22, kr[0])
    for sy in (19, 21):
        c.hline(20, 25, sy, ib[2])
    c.hline(20, 25, 20, kr[1])

    # --- RETRO COIN-MECH PEDESTAL POST ON FRONT-RIGHT OF BASE (x=35..40, y=14..24) ---
    c.box(35, 14, 40, 23, st[0])
    c.rect(36, 15, 39, 16, yl[4])  # 2px 3/4 yellow coin-box cap
    c.hline(36, 39, 17, yl[5])     # front edge
    c.rect(36, 18, 39, 22, st[3])  # brushed metal coin faceplate
    c.vline(37, 19, 20, kr[0])     # 100-yen coin slot
    c.px(38, 21, rd[3])            # tiny faded coin-return button
    c.px(39, 19, ch[3])            # rust streak

    # --- RETRO FIBERGLASS PANDA BODY (x=8..35, y=4..21, facing right-front in 3/4) ---
    # Rear rounded white haunch & dark stubby tail (x=8..16, y=10..20)
    c.ellipse_fill(13.0, 15.0, 4.5, 4.8, ib[1])  # non-black dark outline
    c.ellipse_fill(13.5, 15.0, 3.6, 3.9, wh[4])
    c.ellipse_fill(13.0, 13.0, 2.5, 1.8, wh[5])  # 3/4 top rump highlight
    # Dark stubby tail bump on far left
    c.rect(8, 14, 9, 16, kr[1])
    c.px(8, 14, ib[2])
    # Dark rear panda leg molded onto side of body (x=11..15, y=17..21)
    c.rect(11, 17, 15, 20, kr[1])
    c.hline(12, 14, 17, ib[2])
    c.hline(11, 15, 21, kr[0])

    # Mid torso & open 3/4 child cockpit saddle (x=14..26, y=9..20) — ZERO people!
    c.rect(14, 11, 25, 19, wh[3])
    c.hline(14, 25, 10, ib[1])
    c.hline(14, 25, 20, ib[0])
    # Chipped fiberglass flake on white flank exposing raw ochre resin
    c.rect(17, 16, 19, 17, ch[4])
    c.px(16, 16, wh[5])
    c.rect(20, 18, 22, 19, sn[3])  # grime stain

    # Recessed faded-red vinyl kiddie seat inside back cutout (x=14..21, y=9..14)
    c.rect(14, 9, 16, 13, rd[2])   # seat backrest
    c.hline(14, 16, 9, rd[4])      # 3/4 backrest top rim
    c.rect(16, 12, 21, 14, rd[3])  # 3/4 horizontal seat cushion
    c.hline(17, 20, 12, rd[4])
    c.hline(15, 21, 14, br[1])
    # Mini red steering wheel / handlebar inside cockpit (x=22..24, y=10..13)
    c.line(21, 13, 23, 11, st[3])
    c.px(23, 10, rd[4])
    c.px(24, 11, rd[3])

    # Panda dark shoulder & front-leg band wrapping down front chest (x=22..28, y=12..21)
    c.rect(23, 13, 27, 20, kr[1])
    c.vline(23, 13, 19, ib[2])
    c.hline(23, 27, 21, kr[0])

    # --- EERIE WEATHERED PANDA HEAD (x=25..37, y=3..18) ---
    # Left/rear round dark panda ear (x=26..29, y=3..6)
    c.rect(26, 3, 29, 6, kr[0])
    c.rect(27, 4, 28, 5, kr[2])
    # Right/far round dark panda ear (x=34..37, y=4..7)
    c.rect(34, 4, 37, 7, kr[0])
    c.rect(35, 5, 36, 6, kr[1])

    # Rounded 3/4 fiberglass panda head dome (cx=31.0, cy=11.5)
    c.ellipse_fill(31.0, 11.5, 5.8, 6.2, ib[1])
    c.ellipse_fill(31.0, 11.5, 4.9, 5.3, wh[4])
    # 3/4 Top cranium highlight + grey rainwater grime streaks
    c.ellipse_fill(30.5, 8.2, 3.6, 2.0, wh[6])
    c.px(32, 7, sn[3])
    c.vline(29, 13, 16, sn[3])  # eerie dark tear-like rainwater stain under eye!

    # Uncanny retro dark eye patches & staring glassy pupils
    # Near eye patch (x=28..30, y=10..12)
    c.rect(28, 10, 30, 12, kr[0])
    c.px(29, 11, yl[4])  # yellowed eerie plastic pupil
    c.px(29, 10, wh[5])
    # Far eye patch (x=34..36, y=10..12)
    c.rect(34, 10, 36, 12, kr[0])
    c.px(35, 11, yl[3])
    # Molded snout, dark nose button & chipped painted red smile
    c.rect(32, 13, 35, 15, wh[5])
    c.rect(33, 13, 34, 14, kr[0])  # panda nose
    c.hline(31, 34, 16, rd[3])     # eerie faded painted grin
    c.px(28, 13, pk[3])            # faded rosy cheek circle
    c.px(30, 8, ch[4])             # chipped forehead paint spot

    # --- CRACKED ACRYLIC BUBBLE VISOR / WINDSHIELD IN FRONT OF COCKPIT (x=19..24, y=6..10) ---
    # Translucent cyan-blue retro bubble windshield mounted cleanly on handlebar cowl
    c.box(19, 6, 24, 10, gl[2])
    c.rect(20, 7, 23, 9, gl[4])
    c.hline(20, 23, 6, gl[6])  # bright top curved acrylic rim
    # Jagged crack splitting the visor!
    c.line(21, 6, 23, 10, kr[0])
    c.px(20, 8, gl[6])
    c.px(22, 7, gl[1])  # missing chipped notch

    # Tiny weed sprouting by rear base corner
    _draw_weed_tuft(c, 7, 28, 4, "")

    c.save("jp-j18-ruin-kiddie-rd")


# ---------------------------------------------------------------------------
# 3. jp-j18-ruin-arcade-ab (2x3 = 32x48, Class A)
# Dusty abandoned 1980s CRT arcade cabinet with shattered dark screen and
# sagging joystick.
# ---------------------------------------------------------------------------
def gen_ruin_arcade_ab() -> None:
    c = PixelCanvas(32, 48)
    nv = P["navy"]
    bl = P["blue"]
    cr = P["cream"]
    wh = P["white"]
    sn = P["stone"]
    st = P["steel"]
    gl = P["glass"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    ib = P["ibushi"]
    rd = P["red"]
    og = P["orange"]
    yl = P["yellow"]
    tl = P["teal"]
    ch = P["cha"]
    wd = P["wood"]

    # --- GROUND CONTACT SHADOW (x=4..28, y=43..46) ---
    c.rect(4, 44, 28, 45, kr[1])
    c.hline(6, 26, 46, kr[2])

    # --- CLASS A UPRIGHT CABINET OUTER FRAME (x=5..26, y=3..44, strict vertical sides!) ---
    c.box(5, 3, 26, 44, nv[0])

    # --- 6px DEEP 3/4 CABINET TOP ROOF PLANE (y=4..9) + 1px FRONT EDGE (y=10) ---
    c.rect(6, 4, 25, 9, cr[3])
    # Classic 80s T-molding blue side rails visible along left & right edges of top plane
    c.vline(6, 4, 10, bl[3])
    c.vline(25, 4, 10, bl[2])
    # Heavy grey dust blanket & cobweb grime across cabinet top
    c.rect(8, 5, 22, 8, sn[4])
    c.rect(10, 6, 18, 7, sn[5])
    c.rect(21, 7, 24, 8, ch[3])  # rust/water stain on top-right
    # Crisp 1px front overhang edge (y=10)
    c.hline(7, 24, 10, cr[5])

    # --- FADED 1980s MARQUEE HEADER BOX (x=6..25, y=11..14) ---
    c.vline(6, 11, 14, bl[3])
    c.vline(25, 11, 14, bl[2])
    c.rect(7, 11, 24, 14, og[2])
    c.hline(7, 24, 11, kr[0])  # under-roof eave shadow
    # Retro pixel logo bands on unlit yellowed acrylic marquee + dark cracked right corner
    c.hline(9, 18, 12, yl[4])
    c.hline(10, 16, 13, og[4])
    c.px(12, 12, tl[4])
    c.px(15, 12, tl[4])
    c.rect(20, 12, 24, 14, kr[0])  # broken missing marquee corner
    c.line(19, 11, 21, 14, cr[5])  # cracked acrylic edge

    # --- RECESSED DARK HOODED CRT MONITOR BAY (x=6..25, y=15..27) ---
    c.vline(6, 15, 27, bl[2])
    c.vline(25, 15, 27, bl[1])
    # Dark smoked plastic monitor bezel
    c.rect(7, 15, 24, 27, kr[1])
    c.hline(7, 24, 15, kr[0])

    # Curved 4:3 CRT glass tube (x=9..22, y=17..25)
    c.rect(9, 17, 22, 25, gl[1])
    c.hline(10, 21, 16, gl[0])
    c.hline(10, 21, 26, ib[2])  # lower inner bezel catchlight
    # Faint dead-phosphor dusty sheen on surviving upper-left glass
    c.line(10, 18, 13, 21, gl[3])
    c.px(11, 18, gl[4])

    # SHATTERED CRT SCREEN IMPLOSION HOLE & RADIAL SPIDERWEB CRACKS (center-right x=14..21, y=18..24)
    c.rect(15, 20, 19, 23, kr[0])
    c.px(17, 21, st[2])  # glinting exposed electron-gun shadow mask deep inside!
    # Sharp glass fracture lines radiating to corners
    c.line(15, 20, 11, 17, gl[5])
    c.line(19, 20, 22, 18, cw[4])
    c.line(15, 23, 10, 25, gl[4])
    c.line(19, 23, 22, 25, gl[5])
    c.px(14, 21, cw[5])  # bright jagged glass tooth around hole
    c.px(20, 22, gl[6])

    # --- PROTRUDING 3/4 CONTROL PANEL DECK (5px deep top: y=28..32 + 1px front lip y=33) ---
    # Slight 1px forward projection (x=4..27) typical of 1980s upright cabinets
    c.box(4, 28, 27, 33, nv[0])
    c.rect(5, 28, 26, 32, wh[3])
    c.vline(5, 28, 32, bl[3])
    c.vline(26, 28, 32, bl[2])
    # Retro blue/red decorative stripe + thick dust patch on deck
    c.hline(7, 24, 28, bl[4])
    c.rect(18, 29, 24, 31, sn[3])
    # Crisp 1px front control-panel bullnose lip (y=33) + 1px under-panel shadow (y=34)
    c.hline(5, 26, 33, cr[5])
    c.hline(6, 25, 34, kr[0])

    # SAGGING BROKEN 1P JOYSTICK (shaft bent limp toward front-left, faded red ball-top resting low!)
    c.px(10, 30, kr[0])        # torn rubber dust-washer hole
    c.line(10, 30, 8, 32, st[4])  # bent chrome shaft sagging sideways
    c.rect(7, 31, 8, 32, rd[3])   # faded red ball-top resting limp
    c.px(7, 31, rd[4])

    # 1P & 2P arcade buttons (faded red, yellow, and one missing popped-out button hole)
    c.px(13, 30, rd[3])
    c.px(15, 29, yl[4])
    c.px(15, 31, kr[0])  # missing button cavity!
    c.px(20, 30, bl[3])
    c.px(22, 30, rd[2])

    # --- LOWER FRONT CABINET BODY & AJAR STEEL COIN DOOR (x=6..25, y=35..43) ---
    c.rect(6, 35, 25, 43, cr[2])
    c.vline(6, 35, 43, bl[2])
    c.vline(25, 35, 43, bl[1])
    # Chipped particle-board wood & rust rot along bottom corners
    c.rect(7, 41, 10, 43, wd[3])
    c.px(8, 42, wd[4])
    c.rect(21, 40, 24, 43, ch[2])
    _draw_moss(c, 6, 41, 4, 3)

    # Central steel coin-mech door (x=11..20, y=35..42), pried slightly open on right
    c.box(11, 35, 20, 42, st[0])
    c.rect(12, 36, 19, 41, st[2])
    c.vline(19, 36, 41, kr[0])  # dark pried-open door gap
    c.px(14, 37, rd[3])         # faded red 100-yen coin slot lamp
    c.px(17, 37, rd[2])
    c.rect(13, 39, 15, 40, kr[1])  # coin return chute
    c.px(17, 40, ch[3])            # rusted lock cylinder

    c.save("jp-j18-ruin-arcade-ab")


# ---------------------------------------------------------------------------
# 4. jp-j18-ruin-hotel-desk (4x2 = 64x32, Class B)
# Unmanned decayed abandoned Japanese hot-spring hotel lobby counter with
# dusty wooden key-cubby wall and cracked desk bell. NO people.
# ---------------------------------------------------------------------------
def gen_ruin_hotel_desk() -> None:
    c = PixelCanvas(64, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    cr = P["cream"]
    sn = P["stone"]
    cn = P["concrete"]
    yl = P["yellow"]
    tl = P["teal"]
    nv = P["navy"]
    ch = P["cha"]
    kr = P["kuro"]
    og = P["orange"]

    # --- GROUND CONTACT SHADOW (x=3..61, y=28..31) ---
    c.rect(3, 29, 61, 30, kr[1])
    c.hline(5, 59, 31, kr[2])

    # --- REAR WOODEN HOTEL KEY-CUBBY WALL CABINET (x=8..55, y=1..14) — NO PEOPLE! ---
    c.box(8, 1, 55, 14, dw[0])
    # 3px 3/4 upper cornice shelf of rear key cabinet (y=2..4) + 1px lip (y=5)
    c.rect(9, 2, 54, 4, wd[3])
    c.hline(9, 54, 2, cd[4])
    c.rect(14, 2, 24, 3, sn[4])  # dust on top of key rack
    c.rect(41, 2, 50, 3, sn[4])
    c.hline(9, 54, 5, cd[4])

    # Retro brass/cream "FRONT / フロント" header plaque centered at (x=25..38, y=4..6)
    c.box(25, 3, 38, 6, dw[1])
    c.rect(26, 4, 37, 5, cr[4])
    for tx in (28, 30, 32, 35):
        c.px(tx, 4, dw[3])

    # 8x2 Grid of recessed dark wooden room-key cubbyholes (x=10..53, y=7..13)
    c.rect(9, 6, 54, 13, wd[2])
    for row_idx, ry in enumerate((7, 10)):
        for col_idx in range(8):
            kx = 11 + col_idx * 5
            c.rect(kx, ry, kx + 3, ry + 1, dw[0])
            # Dangling vintage translucent-green/amber acrylic room-key stick in select slots
            if (row_idx + col_idx) in (1, 4, 6):
                c.px(kx + 1, ry + 1, tl[4])
                c.px(kx + 2, ry + 1, yl[4])
            elif (row_idx * 3 + col_idx) == 5:
                c.px(kx + 1, ry + 1, cr[4])
    # Cobweb strands clinging to top-right corner of key-cubby rack
    c.line(50, 6, 54, 9, sn[5])
    c.px(52, 6, sn[4])

    # --- FOREGROUND CLASS B RECEPTION COUNTER (x=3..60, y=13..29) ---
    # Deep 7px 3/4 polished mahogany countertop (y=13..19) + 1px bullnose edge (y=20) + 1px eave (y=21)
    c.box(3, 13, 60, 29, dw[0])
    c.rect(4, 14, 59, 19, wd[4])
    c.hline(4, 59, 14, cd[4])
    # Woodgrain & fallen white ceiling plaster dust patches across unoccupied counter
    c.hline(6, 30, 16, wd[3])
    c.hline(34, 57, 18, cd[3])
    c.rect(20, 15, 25, 17, cn[4])
    c.px(22, 16, cn[5])
    c.rect(40, 14, 45, 16, sn[4])

    # Crisp 1px front countertop bullnose highlight (y=20) + deep under-lip shadow (y=21)
    c.hline(4, 59, 20, cd[5])
    c.hline(20, 25, 20, cn[5])  # dusty break on lip
    c.hline(4, 59, 21, dw[0])

    # --- PROPS ON THE 3/4 COUNTERTOP ---
    # 1) Dusty open Showa guest register ledger (yadicho, x=8..18, y=14..18)
    c.box(8, 14, 18, 18, nv[0])
    c.rect(9, 15, 12, 17, cr[4])   # left page
    c.rect(14, 15, 17, 17, cr[5])  # right page
    c.vline(13, 15, 17, sn[2])     # book spine crease
    c.hline(10, 11, 16, sn[3])     # faded ink entries
    c.hline(15, 16, 16, sn[3])

    # 2) Cracked brass reception desk call-bell (x=28..33, y=14..18)
    c.hline(28, 33, 18, kr[1])     # dark circular bell base
    c.rect(29, 15, 32, 17, yl[3])  # tarnished brass dome
    c.hline(30, 31, 15, yl[5])     # brass highlight
    c.px(30, 14, ch[4])            # top plunger button
    c.line(31, 15, 30, 17, kr[0])  # sharp dark crack splitting the bell dome!

    # 3) Loose acrylic hot-spring room key tag abandoned on counter (x=36..40, y=17..18)
    c.hline(36, 38, 17, tl[4])
    c.px(39, 17, yl[4])

    # 4) Tipped wooden sightseeing brochure rack & scattered yellowed flyers (x=47..56, y=13..18)
    c.box(48, 13, 55, 17, dw[1])
    c.rect(49, 14, 51, 16, og[3])  # faded orange onsen flyer
    c.rect(52, 14, 54, 16, cr[4])
    c.rect(45, 17, 48, 18, cr[5])  # fallen flyer flat on counter

    # --- FRONT SHOWA VERTICAL WOOD-SLAT WAINSCOT PANELING (x=4..59, y=22..28) ---
    c.rect(4, 22, 59, 27, wd[2])
    for sx in range(6, 58, 3):
        c.vline(sx, 22, 27, wd[3])
        c.vline(sx + 1, 22, 27, dw[2])
    # Missing/splintered wood slat gap near right-center (x=42..44, y=23..27)
    c.rect(42, 24, 43, 27, dw[0])
    c.px(42, 23, cd[4])
    # Tarnished brass bottom kickplate (y=28) + damp green moss at corners
    c.hline(4, 59, 28, ch[3])
    c.hline(14, 26, 28, ch[4])
    _draw_moss(c, 4, 25, 7, 4)
    _draw_moss(c, 53, 26, 6, 3)

    c.save("jp-j18-ruin-hotel-desk")


# ---------------------------------------------------------------------------
# 5. jp-j18-ruin-sofa-torn (4x2 = 64x32, Class B)
# Sagging torn burgundy velvet Showa hotel lobby sofa with exposed foam
# springs and fallen plaster dust. NO people.
# ---------------------------------------------------------------------------
def gen_ruin_sofa_torn() -> None:
    c = PixelCanvas(64, 32)
    mp = P["maple"]
    ak = P["aka"]
    br = P["brick"]
    dw = P["darkwood"]
    wd = P["wood"]
    sw = P["straw"]
    cr = P["cream"]
    st = P["steel"]
    ch = P["cha"]
    cn = P["concrete"]
    wh = P["white"]
    kr = P["kuro"]

    # --- GROUND CONTACT SHADOW & FALLEN CEILING PLASTER CHUNKS (y=26..30) ---
    c.rect(5, 27, 59, 29, kr[1])
    c.hline(7, 57, 30, kr[2])
    # Short wooden Showa sofa legs (left x=7..8, center x=31..32, right x=55..56)
    for lx in (7, 31, 55):
        c.rect(lx, 26, lx + 1, 28, dw[2])
        c.px(lx, 27, wd[3])
    # Fallen white plaster rubble crumbs on floor
    c.rect(14, 29, 16, 30, cn[5])
    c.px(18, 28, wh[4])
    c.rect(46, 29, 47, 29, cn[4])

    # --- THICK TUFTED BURGUNDY VELVET BACKREST (x=8..55, y=4..14) — NO PEOPLE! ---
    # 5px rounded 3/4 top crest (y=4..8), dipping 1px in center (x=24..39) to read as sagging!
    for x in range(8, 56):
        sag = 1 if 24 <= x <= 39 else 0
        y_top = 4 + sag
        c.px(x, y_top, mp[0])
        c.px(x, y_top + 1, ak[4] if x < 42 else mp[4])
        c.px(x, y_top + 2, mp[4] if x < 44 else mp[3])
        c.px(x, y_top + 3, mp[3])
        c.px(x, y_top + 4, mp[2])
        # Front tufted vertical cushion face of backrest (y_top+5 .. 14)
        for y in range(y_top + 5, 15):
            c.px(x, y, mp[2] if y < 13 else mp[1])

    # Vertical 3-cushion seam grooves on backrest (x=23, x=40)
    c.vline(23, 5, 14, mp[0])
    c.vline(40, 5, 14, mp[0])
    # Classic Showa diamond button-tufting dimples across backrest face
    for tx, ty in ((13, 10), (18, 11), (28, 11), (35, 11), (45, 10), (50, 10)):
        c.px(tx, ty, mp[0])
        c.px(tx, ty - 1, ak[4])
    # Plaster dust smudge across upper-left backrest crest
    c.rect(12, 5, 17, 6, cn[4])
    c.px(14, 5, wh[4])

    # --- LEFT & RIGHT PLUSH ROLLED VELVET ARMRESTS (Class B 6px 3/4 top: y=10..15 + front y=16..25) ---
    for ax1, ax2 in ((4, 10), (53, 59)):
        c.box(ax1, 10, ax2, 25, mp[0])
        # 3/4 Top armrest surface (y=11..15)
        c.rect(ax1 + 1, 11, ax2 - 1, 15, mp[4])
        c.hline(ax1 + 1, ax2 - 1, 11, ak[4])
        c.hline(ax1 + 1, ax2 - 1, 16, ak[5])  # front roll highlight
        # Front rounded armrest face + carved Showa wood trim accent (y=17..24)
        c.rect(ax1 + 1, 17, ax2 - 1, 24, mp[2])
        c.rect(ax1 + 2, 20, ax2 - 2, 23, wd[3])
        c.px(ax1 + 2, 20, wd[5])
    # Frayed corner & dust on left armrest
    c.rect(5, 12, 7, 13, cn[4])

    # --- 3-CUSHION DEEP 3/4 SEAT DECK (x=11..52, y=14..21 = 8px deep!) & FRONT SKIRT (y=22..26) ---
    c.rect(11, 14, 52, 21, mp[3])
    c.hline(11, 52, 14, mp[1])  # crease shadow where seat meets backrest
    c.hline(11, 52, 21, ak[4])  # front rounded cushion lip
    c.rect(11, 22, 52, 25, mp[1])
    c.hline(11, 52, 26, mp[0])
    # Seat cushion dividers
    c.vline(24, 14, 25, mp[0])
    c.vline(39, 14, 25, mp[0])

    # Left seat cushion (x=11..23): dusty velvet + fallen white ceiling plaster chunks
    c.rect(14, 16, 20, 19, cn[4])
    c.rect(16, 17, 18, 18, wh[5])
    c.px(13, 18, cn[3])

    # CENTER SEAT CUSHION (x=25..38): SAGGING & RIPPED WIDE OPEN WITH EXPOSED FOAM + 2 COIL SPRINGS!
    # Depressed sagging front skirt line
    c.hline(26, 37, 22, mp[0])
    c.hline(26, 37, 26, mp[1])
    c.hline(27, 36, 27, mp[0])
    # Dark jagged velvet tear opening (x=26..37, y=15..21)
    c.rect(26, 15, 37, 20, mp[0])
    # Yellowed decaying polyurethane foam lining inside rip
    c.rect(27, 16, 36, 19, sw[3])
    c.hline(28, 35, 16, cr[4])
    c.px(27, 20, sw[4])
    c.px(36, 20, cr[3])
    # Two rusted steel coil upholstery springs popping up through the torn foam!
    # Spring 1 (x=29..30, y=14..18)
    c.px(29, 18, ch[2])
    c.hline(29, 30, 17, st[3])
    c.px(30, 16, st[5])
    c.hline(29, 30, 15, st[4])
    c.px(29, 14, ch[4])
    # Spring 2 (x=33..34, y=15..19)
    c.px(33, 19, ch[2])
    c.hline(33, 34, 18, st[3])
    c.px(34, 17, st[5])
    c.hline(33, 34, 16, ch[3])

    # Right seat cushion (x=40..52): diagonal velvet slash spilling pale cotton batting + damp stain
    c.rect(46, 15, 51, 18, mp[2])
    c.line(42, 16, 47, 20, mp[0])
    c.line(43, 16, 46, 19, cr[4])
    c.px(44, 17, wh[5])
    # Torn hanging velvet skirt flap at bottom center-right
    c.rect(37, 25, 39, 27, br[2])
    c.px(38, 28, mp[0])

    c.save("jp-j18-ruin-sofa-torn")


# ---------------------------------------------------------------------------
# 6. jp-j18-ruin-vend-dead (2x3 = 32x48, Class A)
# Dead rusted overgrown street vending machine with smashed plastic display
# front and empty drink slots.
# ---------------------------------------------------------------------------
def gen_ruin_vend_dead() -> None:
    c = PixelCanvas(32, 48)
    wh = P["white"]
    cw = P["coolwhite"]
    sn = P["stone"]
    st = P["steel"]
    gl = P["glass"]
    rd = P["red"]
    br = P["brick"]
    bl = P["blue"]
    ch = P["cha"]
    kr = P["kuro"]
    fl = P["foliage"]
    gn = P["green"]

    # --- GROUND CONTACT SHADOW (x=3..29, y=43..46) ---
    c.rect(3, 44, 29, 45, kr[1])
    c.hline(5, 27, 46, kr[2])

    # --- CLASS A UPRIGHT STEEL VENDING CABINET (x=4..27, y=3..44, strict vertical walls!) ---
    c.box(4, 3, 27, 44, st[0])
    # Rubber leveling feet
    c.rect(6, 44, 8, 45, kr[0])
    c.rect(23, 44, 25, 45, kr[0])

    # --- 6px DEEP 3/4 CABINET ROOF PLANE (y=4..9) + 1px FRONT EDGE (y=10) + 1px EAVE (y=11) ---
    c.rect(5, 4, 26, 9, wh[2])
    c.hline(5, 26, 4, wh[3])
    # Heavy rust corrosion & grime eating across flat steel roof
    c.rect(14, 5, 22, 8, sn[3])
    c.rect(19, 4, 25, 8, ch[3])
    c.rect(21, 5, 24, 7, br[2])
    # Crisp 1px front roof lip (y=10) + 1px overhang shadow (y=11)
    c.hline(5, 19, 10, wh[4])
    c.hline(20, 26, 10, ch[4])
    c.hline(5, 26, 11, st[1])

    # --- FRONT CABINET BODY (faded weathered off-white + rusted red lower trim) ---
    c.rect(5, 12, 26, 43, wh[2])
    c.vline(5, 12, 43, wh[3])
    c.vline(26, 12, 43, sn[2])

    # --- UPPER DISPLAY WINDOW BAY (x=6..25, y=12..26) — DEAD, UNLIT, SMASHED! ---
    c.box(6, 12, 25, 26, st[1])
    c.rect(7, 13, 24, 25, kr[1])  # unlit dead interior recess

    # Two rows of EMPTY drink sample slots (row 1: y=14..18, row 2: y=20..24)
    for ry in (14, 20):
        # Empty curved metal can-holder dividers
        for sx in (8, 11, 14, 17, 20):
            c.rect(sx, ry, sx + 1, ry + 2, st[2])
            c.px(sx, ry + 2, kr[0])  # empty hollow slot shadow
        # Unlit dark price/button bar beneath each sample shelf
        c.hline(7, 24, ry + 3, st[3])
        c.hline(8, 23, ry + 4, kr[0])

    # Only 2 lone fallen/tipped faded cans left rattling inside empty shelves
    c.rect(11, 16, 13, 16, bl[3])   # fallen faded blue soda can lying sideways
    c.rect(20, 21, 21, 22, rd[2])   # lone rusted red coffee can tilted in corner

    # SMASHED PLASTIC DISPLAY FRONT: dark central breach + jagged pale acrylic shards around edges!
    c.rect(11, 16, 19, 22, kr[0])
    # Re-draw empty slot glimpse inside the breach so the hollow interior reads crisply
    c.hline(12, 18, 17, st[1])
    c.px(13, 16, bl[2])
    # Surviving cracked outer acrylic shards clinging to display frame
    c.line(7, 13, 11, 16, cw[4])
    c.line(7, 14, 10, 17, gl[4])
    c.line(24, 13, 19, 16, gl[5])
    c.px(23, 14, cw[5])
    c.line(7, 25, 11, 22, gl[4])
    c.line(24, 25, 19, 21, cw[4])
    c.px(10, 19, cw[5])
    c.px(20, 19, gl[5])

    # --- MIDDLE DEAD CONTROL / COIN BAND (x=5..26, y=27..33) ---
    c.rect(5, 27, 26, 33, br[3])   # faded Showa red accent band
    c.hline(5, 26, 27, rd[3])
    # Dead 7-segment display window & rusted coin/bill mechanism on right (x=18..24, y=28..32)
    c.rect(18, 28, 24, 32, st[2])
    c.rect(19, 29, 21, 29, kr[0])  # dead dark LED price window
    c.px(23, 29, st[4])            # coin slot
    c.hline(19, 22, 31, kr[0])     # bill slot
    # Peeling faded brand stripe & heavy rust on left
    c.hline(7, 15, 29, wh[3])
    c.rect(12, 30, 16, 33, ch[3])
    c.px(14, 31, ch[2])

    # --- LOWER BROKEN DISPENSING CHUTE & CORRODED BASE (x=5..26, y=34..43) ---
    c.rect(7, 36, 20, 40, kr[0])   # dark retrieval chute mouth (flap broken open)
    c.hline(7, 20, 35, st[2])
    c.hline(8, 18, 37, st[1])      # dangling bent plastic flap inside chute
    # Heavy rust corrosion across lower panel
    c.rect(5, 41, 26, 43, ch[2])
    c.rect(19, 38, 26, 43, ch[3])
    c.rect(22, 40, 25, 42, br[1])

    # --- OVERGROWN IVY VINES & WEEDS WRAPPING CABINET ---
    # Moss & creeping vine draping from top-left roof down left side
    _draw_moss(c, 5, 4, 8, 4)
    c.line(6, 8, 8, 15, fl[2])
    _draw_ivy_leaf(c, 6, 10, 2)
    _draw_ivy_leaf(c, 8, 14, 1)
    # Thick vine climbing from bottom-right weeds up across chute & middle panel
    c.line(26, 44, 22, 35, fl[1])
    c.line(22, 35, 16, 32, fl[2])
    _draw_ivy_leaf(c, 24, 39, 2)
    _draw_ivy_leaf(c, 21, 35, 2)
    _draw_ivy_leaf(c, 16, 32, 1)
    # Weeds sprouting out of ground & right base
    _draw_weed_tuft(c, 6, 45, 4, "")
    _draw_weed_tuft(c, 26, 45, 5, "yellow")
    c.px(11, 39, gn[3])  # weed leaf poking out of broken drink chute!

    c.save("jp-j18-ruin-vend-dead")


# ---------------------------------------------------------------------------
# 7. jp-j18-ruin-shutter-gr (4x3 = 64x48, Class A)
# Rusted closed Japanese abandoned shotengai storefront rolling shutter
# covered in weathered graffiti and faded posters.
# ---------------------------------------------------------------------------
def gen_ruin_shutter_gr() -> None:
    c = PixelCanvas(64, 48)
    st = P["steel"]
    ib = P["ibushi"]
    cn = P["concrete"]
    pv = P["pavement"]
    tl = P["teal"]
    pk = P["pink"]
    yl = P["yellow"]
    cr = P["cream"]
    wh = P["white"]
    rd = P["red"]
    bl = P["blue"]
    nv = P["navy"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]

    # --- GROUND CONTACT SHADOW & THRESHOLD STEP (x=2..61, y=43..46) ---
    c.rect(2, 44, 61, 46, kr[1])
    c.hline(4, 59, 46, kr[2])

    # --- CLASS A 3/4 STOREFRONT SHUTTER HOOD BOX & LINTEL (7px top: y=3..9, lip y=10..12, eave y=13) ---
    c.box(2, 3, 61, 12, st[0])
    # 3/4 Top metal housing roof (x=3..60, y=4..9)
    c.rect(3, 4, 60, 9, st[4])
    c.hline(3, 60, 4, st[5])
    # Sheet-metal panel seams, rust puddles & moss on shutter housing top
    for sx in (17, 32, 47):
        c.vline(sx, 4, 9, st[2])
    c.rect(19, 5, 28, 8, ch[3])
    c.rect(21, 6, 25, 7, ch[2])
    c.rect(48, 5, 56, 7, st[3])
    _draw_moss(c, 5, 4, 9, 4)
    _draw_moss(c, 51, 6, 7, 3)

    # Faded green-teal Showa shotengai fascia trim front (y=10..12) + crisp 1px top bevel (y=10)
    c.hline(3, 60, 10, st[6])
    c.hline(20, 28, 10, ch[4])
    c.rect(3, 11, 60, 12, tl[2])
    # Faded ghost shop-name blocks & rust streaks on fascia band
    for fx in range(16, 46, 6):
        c.rect(fx, 11, fx + 3, 12, cr[3] if fx != 28 else ch[3])
    c.rect(38, 11, 43, 12, ch[2])
    # Deep overhang eave shadow directly beneath shutter box (y=13)
    c.hline(3, 60, 13, kr[0])

    # --- LEFT & RIGHT TILED STOREFRONT PILLARS (x=3..7 & x=56..60, y=14..44) ---
    for px1, px2 in ((3, 7), (56, 60)):
        c.box(px1, 14, px2, 44, pv[0])
        c.rect(px1 + 1, 14, px2 - 1, 43, cn[3] if px1 < 10 else cn[2])
        for ty in range(17, 43, 4):
            c.hline(px1 + 1, px2 - 1, ty, pv[2])  # dirty ceramic pillar tile joints
    # Rusted vertical shutter guide channels at x=7 and x=56
    c.vline(7, 14, 43, ch[2])
    c.vline(56, 14, 43, ch[1])

    # --- CLOSED CORRUGATED STEEL ROLLING SHUTTER (x=8..55, y=14..43) ---
    for y in range(14, 42):
        mod = (y - 14) % 3
        if mod == 0:
            tone = st[4]  # lit top ridge of slat
        elif mod == 1:
            tone = st[3]  # flat slat face
        else:
            tone = ib[1]  # dark slat groove
        c.hline(8, 55, y, tone)

    # Heavy bottom steel locking bar & rusted sill (y=42..44)
    c.hline(8, 55, 42, st[2])
    c.hline(8, 55, 43, ch[1])
    c.hline(3, 60, 44, pv[2])  # cracked concrete threshold step
    c.rect(29, 41, 34, 42, ch[2])  # center shutter latch plate

    # --- DRIPPING RUST CORROSION ACROSS SHUTTER SLATS ---
    # Top rust drips under shutter box + heavy bottom rust skirt
    for rx, rlen in ((11, 6), (23, 8), (24, 5), (39, 7), (52, 9)):
        for dy in range(rlen):
            ry = 14 + dy
            c.px(rx, ry, ch[2] if (ry - 14) % 3 == 2 else ch[3])
    for y in range(37, 43):
        groove = (y - 14) % 3 == 2
        for x in range(8, 56):
            if (x * 7 + y * 3) % 5 < (3 if y >= 40 else 2):
                c.px(x, y, ch[1] if groove else (ch[3] if (x + y) % 2 == 0 else br[2]))

    # --- WEATHERED MULTI-COLOR GRAFFITI TAG PAINTED OVER CORRUGATED SLATS (x=11..40, y=21..36) ---
    # Helper modulates paint brightness by shutter slat groove so corrugation stays visible!
    def spray(x: int, y: int, hi: RGBA, mid: RGBA, lo: RGBA) -> None:
        m = (y - 14) % 3
        c.px(x, y, lo if m == 2 else (hi if m == 0 else mid))

    # Bold angular street-tag shapes: cyan-teal throw-up (x=12..25, y=22..34) + magenta-pink wildstyle (x=25..39, y=21..34)
    teal_coords = [
        # Stylized blocky 'S / K' throw-up glyph
        (13, 23), (14, 23), (15, 23), (16, 23), (12, 24), (13, 24), (12, 25), (13, 25),
        (13, 26), (14, 26), (15, 26), (16, 27), (17, 27), (16, 28), (17, 28),
        (12, 29), (13, 29), (14, 29), (15, 29), (16, 29),
        (19, 22), (20, 22), (19, 23), (20, 23), (19, 24), (20, 24), (23, 23), (24, 23),
        (21, 25), (22, 25), (19, 26), (20, 26), (21, 26), (19, 27), (22, 27), (23, 27),
        (19, 28), (20, 28), (23, 28), (24, 28), (19, 29), (24, 29),
    ]
    # Dark purple-navy drop outline behind teal tag
    for gx, gy in teal_coords:
        for ox, oy in ((-1, 0), (1, 0), (0, 1)):
            if 8 <= gx + ox <= 55 and 15 <= gy + oy <= 41:
                spray(gx + ox, gy + oy, bl[2], bl[1], nv[0])
    for gx, gy in teal_coords:
        spray(gx, gy, tl[5], tl[4], tl[2])
    # Spray paint drips hanging below teal letters
    c.vline(14, 30, 33, tl[3])
    c.vline(23, 30, 32, tl[3])

    pink_coords = [
        # Stylized jagged magenta-pink tag + crown accent
        (27, 24), (28, 23), (29, 23), (30, 24), (31, 25), (27, 25), (27, 26), (28, 26), (29, 26), (30, 26),
        (26, 27), (27, 27), (30, 27), (31, 27), (26, 28), (31, 28), (26, 29), (31, 29),
        (33, 23), (34, 23), (35, 23), (36, 24), (37, 24), (34, 25), (35, 25),
        (34, 26), (35, 26), (36, 27), (37, 27), (33, 28), (34, 28), (37, 28), (34, 29), (35, 29), (36, 29),
    ]
    for gx, gy in pink_coords:
        for ox, oy in ((-1, 0), (1, 0), (0, 1)):
            spray(gx + ox, gy + oy, pk[2], pk[1], kr[1])
    for gx, gy in pink_coords:
        spray(gx, gy, pk[5], pk[4], pk[2])
    # Yellow spray crown / underline accent
    for yx in (28, 30, 32):
        spray(yx, 20, yl[5], yl[4], yl[2])
    c.hline(28, 32, 21, yl[4])
    c.vline(35, 30, 34, pk[3])  # pink paint drip

    # --- FADED PEELING SHOTENGAI POSTERS ON RIGHT SHUTTER (x=43..53, y=18..34) ---
    # Poster 1 (upper yellowed "閉店" closure notice, x=43..50, y=18..26)
    c.rect(43, 18, 50, 26, cr[4])
    c.hline(43, 49, 18, rd[3])      # faded red header bar
    c.px(50, 18, ib[1])             # torn missing top-right corner
    c.px(49, 19, cr[6])             # curled paper flap highlight
    for py in (20, 22, 24):
        c.hline(44, 48, py, pv[3])  # faded printed text lines

    # Poster 2 (lower overlapping torn white flyer hanging crooked, x=46..53, y=25..33)
    c.rect(46, 25, 53, 31, wh[3])
    c.hline(47, 52, 26, bl[3])
    c.hline(47, 51, 28, pv[2])
    # Torn triangular lower flap peeling downward + dark shadow behind it
    c.rect(47, 32, 50, 33, kr[1])
    c.line(48, 31, 52, 33, wh[4])
    c.px(51, 32, wh[2])

    # Small weeds sprouting through cracked storefront threshold corners
    _draw_weed_tuft(c, 5, 45, 4, "")
    _draw_weed_tuft(c, 58, 45, 5, "yellow")

    c.save("jp-j18-ruin-shutter-gr")


# ---------------------------------------------------------------------------
# 8. jp-j18-ruin-neon-brkn (3x2 = 48x32, Class A)
# Crooked half-broken vintage Japanese snack-bar neon wall signboard dangling
# loose electrical wires.
# ---------------------------------------------------------------------------
def gen_ruin_neon_brkn() -> None:
    c = PixelCanvas(48, 32)
    st = P["steel"]
    ch = P["cha"]
    kr = P["kuro"]
    ik = P["ink"]
    pk = P["pink"]
    tl = P["teal"]
    yl = P["yellow"]
    cr = P["cream"]
    cw = P["coolwhite"]
    rd = P["red"]
    bl = P["blue"]
    og = P["orange"]
    pv = P["pavement"]

    # Crooked tilt helper: left side sits higher, right side sags down 2px because right bracket snapped!
    def sag(x: int) -> int:
        if x < 18:
            return 0
        if x < 31:
            return 1
        return 2

    # --- RUSTED WALL MOUNTING BRACKETS AT TOP (y=1..7) ---
    # Left bracket intact & bolted to weathered backing plate (x=10..14, y=1..5)
    c.rect(10, 1, 14, 3, pv[2])
    c.rect(11, 2, 13, 5, st[2])
    c.px(12, 2, ch[3])
    # Right bracket SNAPPED in half! Upper wall plate stays at y=1..2, broken strap sags at y=4..7
    c.rect(34, 1, 38, 2, pv[2])
    c.px(36, 2, ch[3])
    c.line(37, 5, 35, 7, ch[2])  # bent broken bracket ear attached to sagging sign roof

    # --- CLASS A 5px DEEP 3/4 METAL SIGN HOUSING TOP PLANE + CROOKED BOX (x=5..42, y=4..24) ---
    for x in range(5, 43):
        sy = sag(x)
        y_top = 4 + sy
        # Outer contour top & bottom
        c.px(x, y_top, st[0])
        # 5px deep 3/4 sheet-metal box top surface (y_top+1 .. y_top+5)
        for dy in range(1, 6):
            tone = st[4] if dy <= 2 else st[3]
            if 24 <= x <= 33 and dy >= 2:
                tone = ch[3] if (x + dy) % 2 == 0 else ch[2]  # rusted patch on box roof
            c.px(x, y_top + dy, tone)
        # 1px crisp front bezel lip (y_top+6) + 1px inner eave recess shadow (y_top+7)
        c.px(x, y_top + 6, st[5] if x < 28 else ch[4])
        c.px(x, y_top + 7, kr[0])
        # Bottom metal sign bezel lip (y_top+17) & outer bottom contour (y_top+18)
        c.px(x, y_top + 17, st[3] if x < 27 else ch[3])
        c.px(x, y_top + 18, st[0])
        c.px(x, y_top + 19, kr[1])  # subtle drop shadow under sign box

    # Vertical left & right box side rims (strictly vertical walls!)
    c.vline(5, 4, 22, st[0])
    c.vline(6, 10, 21, st[4])
    c.vline(42, 6, 24, st[0])
    c.vline(41, 12, 23, ch[3])
    _draw_moss(c, 7, 5, 5, 3)

    # --- VINTAGE SHOWA SNACK-BAR SIGN FACE: INTACT LEFT HALF vs SMASHED RIGHT HALF ---
    # Left & center-left intact vintage acrylic face (x=7..27)
    for x in range(7, 28):
        sy = sag(x)
        c.vline(x, 12 + sy, 20 + sy, ik[1])

    # Unlit / faintly residual vintage pink & teal neon border tubes on left half
    c.hline(8, 17, 12, tl[4])
    c.hline(18, 25, 13, tl[3])
    c.vline(8, 12, 20, tl[4])
    c.hline(8, 17, 20, pk[3])
    c.hline(18, 24, 21, pk[2])

    # Retro Showa cocktail-glass / crescent moon emblem on left (x=10..14, y=14..18)
    c.hline(10, 14, 14, yl[4])
    c.hline(11, 13, 15, yl[5])
    c.vline(12, 16, 18, yl[3])
    c.hline(11, 13, 18, yl[4])
    c.px(13, 13, pk[4])  # tiny cocktail cherry dot!

    # Bold retro katakana lettering ("スナック" motif) on center-left (x=16..26, y=15..19)
    # 'ス'
    c.hline(16, 18, 15, pk[5])
    c.line(18, 15, 16, 18, pk[4])
    c.px(18, 18, pk[4])
    # 'ナ'
    c.hline(20, 22, 16, cr[5])
    c.vline(21, 15, 19, cr[5])
    # 'ッ' (half-broken at the fracture edge!)
    c.px(24, 16, cr[4])
    c.px(25, 16, cr[4])
    c.px(25, 18, cr[3])

    # --- SMASHED RIGHT HALF EXPOSING INTERNAL BALLAST, DEAD FLUORESCENT TUBE & BROKEN NEON (x=27..40) ---
    for x in range(27, 41):
        sy = sag(x)
        c.vline(x, 12 + sy, 20 + sy, kr[0])

    # Jagged cracked acrylic edges framing the broken cavity
    c.line(26, 13, 28, 16, cr[5])
    c.line(28, 16, 25, 20, pk[4])
    c.line(39, 14, 40, 17, cr[3])
    c.line(38, 22, 40, 20, cr[4])

    # Exposed rusted internal steel backplate, dead white fluorescent tube & ballast transformer
    c.rect(29, 15, 39, 21, st[1])
    # Dead horizontal fluorescent bulb inside sign ( one end snapped!)
    c.hline(28, 36, 17, cw[3])
    c.hline(29, 35, 18, cw[2])
    c.px(37, 17, kr[0])  # snapped bulb end
    # Rusted brown transformer ballast brick inside right cavity
    c.rect(34, 19, 38, 21, ch[2])
    c.px(35, 20, ch[3])
    # Broken pink neon glass tube stub jutting diagonally
    c.line(27, 14, 31, 16, pk[3])

    # --- DANGLING LOOSE ELECTRICAL WIRES BENEATH BROKEN RIGHT HALF (y=22..30) ---
    # Tangled red, blue & dark rubber wires hanging down with bare copper tips!
    c.line(30, 22, 29, 27, kr[1])
    c.line(29, 27, 31, 30, kr[1])
    c.px(31, 30, og[4])  # bare copper wire tip

    c.line(34, 22, 35, 28, rd[3])
    c.px(36, 29, rd[4])
    c.px(36, 30, og[5])  # bare copper spark/tip

    c.line(38, 23, 39, 27, bl[3])
    c.line(39, 27, 37, 29, bl[2])

    c.save("jp-j18-ruin-neon-brkn")


# ---------------------------------------------------------------------------
# 9. jp-j18-ruin-car-wreck (4x2 = 64x32, Class B, urbanClass: car-side)
# Rusted mossy abandoned 1980s Japanese sedan wreck with shattered windshield
# and green grass sprouting from its hood. NO people.
# ---------------------------------------------------------------------------
def gen_ruin_car_wreck() -> None:
    c = PixelCanvas(64, 32)
    cw = P["coolwhite"]
    st = P["steel"]
    ib = P["ibushi"]
    gl = P["glass"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    rd = P["red"]
    og = P["orange"]
    fl = P["foliage"]
    gn = P["green"]

    # --- HEAVY GROUND CHASSIS SHADOW FOR SUNKEN FLAT-TIRE SEDAN (x=4..60, y=25..30) ---
    c.rect(5, 26, 59, 29, kr[1])
    c.hline(7, 57, 30, kr[2])
    c.hline(4, 60, 28, kr[1])

    # --- 1980s BOXY 3-BOX JAPANESE SEDAN BODY (x=3..60, facing right, true 3/4 top-down side view!) ---
    # 1) 3/4 CABIN ROOF TOP PLANE (6px deep: x=19..40, y=5..10) — ZERO PEOPLE!
    c.box(19, 5, 40, 10, st[0])
    c.rect(20, 6, 39, 9, cw[3])
    c.hline(20, 39, 6, cw[4])
    c.hline(20, 39, 10, cw[4])  # crisp roof drip-rail highlight facing viewer
    # Heavy oxidised rust patches & moss blanket across roof slab
    c.rect(25, 6, 33, 8, ch[3])
    c.rect(27, 7, 31, 8, br[2])
    _draw_moss(c, 20, 6, 6, 4)

    # 2) SLOPED REAR BACKLIGHT WINDOW (x=14..19, y=6..14)
    for dx in range(6):
        wx = 14 + dx
        y0 = 11 - (dx * 5) // 5
        c.vline(wx, y0, 14, gl[1])
        c.px(wx, y0, st[0])
    c.line(15, 12, 18, 8, gl[3])  # cracked rear glass streak

    # 3) SLOPED FRONT WINDSHIELD — SHATTERED SPIDERWEB & IMPLODED HOLE (x=40..46, y=6..15)
    for dx in range(7):
        wx = 40 + dx
        y0 = 6 + (dx * 6) // 6
        c.vline(wx, y0, 15, gl[1])
        c.px(wx, y0, st[0])
    # Dark jagged hole in windshield + bright safety-glass spiderweb cracks!
    c.rect(42, 10, 44, 13, kr[0])
    c.line(40, 7, 42, 10, cw[4])
    c.line(41, 14, 43, 13, gl[5])
    c.line(45, 11, 46, 14, cw[5])
    c.px(42, 9, gl[6])

    # 4) 3/4 REAR TRUNK DECK TOP PLANE (5px deep: x=4..15, y=12..16)
    c.box(4, 12, 15, 16, st[0])
    c.rect(5, 13, 14, 15, cw[2])
    c.hline(5, 14, 13, cw[3])
    c.rect(8, 13, 12, 15, ch[3])  # rust patch on trunk lid
    _draw_moss(c, 5, 13, 4, 3)

    # 5) 3/4 FRONT HOOD TOP PLANE (6px deep: x=45..59, y=12..17, popped slightly ajar!)
    c.box(45, 12, 59, 17, st[0])
    c.rect(46, 13, 58, 16, cw[2])
    c.hline(46, 58, 13, cw[3])
    # Rust corrosion eating across hood
    c.rect(48, 14, 56, 16, ch[3])
    c.rect(51, 14, 54, 15, br[2])
    # Dark 1px popped-hood engine-bay seam along front & cowl!
    c.hline(47, 58, 17, kr[0])

    # 6) SIDE GREENHOUSE WINDOWS (x=19..41, y=11..15) — DARK UNMANNED INTERIOR, BROKEN GLASS!
    c.rect(19, 11, 40, 15, kr[0])
    # Rear C-pillar (x=17..19), center B-pillar (x=29..30), front A-pillar (x=40..41)
    c.rect(17, 11, 19, 15, cw[2])
    c.rect(29, 11, 30, 15, st[2])
    c.line(39, 10, 42, 15, cw[3])
    # Jagged surviving door-glass shards along rear & front side windows (NO silhouettes/people!)
    c.line(20, 11, 23, 13, gl[4])
    c.px(21, 15, gl[5])
    c.px(32, 11, gl[4])
    c.px(36, 15, cw[4])
    c.px(37, 14, gl[5])

    # 7) LOWER SIDE BODY, DOORS, RUSTED ROCKER PANELS & 80s BUMPERS (x=3..60, y=16..25)
    c.rect(4, 16, 59, 24, cw[2])
    c.hline(5, 58, 16, cw[4])     # crisp beltline shoulder highlight
    c.hline(5, 57, 20, kr[1])     # classic 1980s black rubber side protector strip
    # Door vertical shut-lines (x=19, x=30, x=41) & tiny dark door handles
    for dx in (19, 30, 41):
        c.vline(dx, 16, 23, st[1])
    c.hline(21, 22, 18, kr[0])
    c.hline(32, 33, 18, kr[0])

    # Rusted corrosion holes along lower doors, wheel arches & rocker sill
    c.rect(20, 22, 28, 24, ch[2])
    c.rect(31, 21, 41, 24, ch[3])
    c.hline(22, 39, 24, br[1])
    _draw_moss(c, 33, 18, 6, 3)

    # Rear taillight (x=3..5, y=17..20) & sagging rear grey urethane bumper (x=2..7, y=21..24)
    c.vline(3, 16, 21, st[0])
    c.rect(3, 17, 4, 18, og[3])
    c.rect(3, 19, 4, 20, rd[3])
    c.rect(2, 21, 7, 24, ib[2])
    c.hline(2, 7, 21, ib[3])
    c.hline(2, 7, 24, kr[0])

    # Front smashed headlight/blinker (x=58..60, y=17..20) & drooping front bumper (x=56..61, y=21..25)
    c.rect(58, 17, 60, 19, gl[4])
    c.px(59, 18, kr[0])           # cracked headlamp glass
    c.rect(57, 19, 58, 20, og[4])  # amber corner turn-signal
    # Sagging crooked front urethane bumper hanging down 1px at nose
    c.rect(56, 21, 60, 24, ib[2])
    c.rect(58, 22, 61, 25, ib[1])
    c.hline(56, 59, 21, ib[3])

    # 8) DEFLATED FLAT TIRES & RUSTED STEEL RIMS (rear cx=14, front cx=49, y=21..28)
    for wx in (14, 49):
        # Dark wheel well cutout
        c.rect(wx - 5, 21, wx + 5, 25, kr[0])
        c.hline(wx - 4, wx + 4, 20, ch[2])  # rusted fender arch lip
        # Deflated tire (squashed flat bottom at y=27..28, bulging sidewalls)
        c.rect(wx - 4, 22, wx + 4, 27, kr[1])
        c.hline(wx - 5, wx + 5, 27, kr[0])  # flat pancaked rubber belly on pavement
        c.hline(wx - 3, wx + 3, 22, ib[2])
        # Rusted 80s steel hubcap/rim (3x3 center)
        c.rect(wx - 2, 23, wx + 2, 26, st[2])
        c.px(wx - 1, 24, st[4])
        c.px(wx + 1, 25, ch[3])
        c.px(wx, 24, kr[0])

    # --- GREEN GRASS & WEEDS SPROUTING FROM POPPED HOOD SEAM & AROUND FLAT TIRES! ---
    # Lush grass blades bursting straight out of the ajar hood & cowl vent!
    _draw_weed_tuft(c, 48, 14, 5, "")
    _draw_weed_tuft(c, 53, 15, 6, "yellow")
    c.line(55, 16, 57, 12, gn[4])
    c.px(57, 11, fl[5])
    # Ground weeds hugging flat tires & rusted rocker sill
    _draw_weed_tuft(c, 7, 28, 4, "")
    _draw_weed_tuft(c, 26, 28, 5, "yellow")
    _draw_weed_tuft(c, 42, 28, 4, "")
    _draw_weed_tuft(c, 56, 28, 5, "puff")

    c.save("jp-j18-ruin-car-wreck")


# ---------------------------------------------------------------------------
# 10. jp-j18-ruin-weeds-crk (4x2 = 64x32, Class C)
# Walkable ground decal of overgrown green weeds and dandelions bursting
# through cracked abandoned asphalt.
# ---------------------------------------------------------------------------
def gen_ruin_weeds_crk() -> None:
    c = PixelCanvas(64, 32)
    ap = P["asphalt"]
    tm = P["tarmac"]
    pv = P["pavement"]
    sn = P["stone"]
    fl = P["foliage"]
    lw = P["lawn"]
    ms = P["moss"]

    # --- TRANSPARENT-EDGED CRACKED ASPHALT FAULT NETWORK (NO rectangular fill!) ---
    def draw_crack_seg(x1: int, y1: int, x2: int, y2: int, thick: bool = True) -> None:
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for i in range(steps + 1):
            x = round(x1 + (x2 - x1) * i / steps)
            y = round(y1 + (y2 - y1) * i / steps)
            # Heaved/chipped asphalt slab rim around fissure (low-contrast tarmac tones)
            if thick:
                c.px(x, y - 1, tm[4])
                c.px(x - 1, y, tm[3])
                c.px(x + 1, y + 1, tm[2])
                c.px(x, y + 1, ap[2])
            else:
                c.px(x, y - 1, tm[3])
                c.px(x, y + 1, tm[1])
            # Deep asphalt crack fissure core (no pure black!)
            c.px(x, y, ap[0])

    # Main jagged fault spine running across 64x32 decal
    main_pts = [(5, 19), (14, 16), (23, 18), (33, 15), (43, 18), (52, 14), (59, 16)]
    for (x1, y1), (x2, y2) in zip(main_pts, main_pts[1:]):
        draw_crack_seg(x1, y1, x2, y2, thick=True)

    # Branching secondary hairline asphalt fractures
    branches = [
        (14, 16, 9, 9, False),
        (16, 17, 19, 25, True),
        (19, 25, 26, 27, False),
        (33, 15, 28, 7, True),
        (28, 7, 22, 5, False),
        (35, 16, 39, 25, True),
        (39, 25, 46, 27, False),
        (48, 16, 45, 8, False),
        (52, 14, 57, 23, False),
    ]
    for x1, y1, x2, y2, thk in branches:
        draw_crack_seg(x1, y1, x2, y2, thick=thk)

    # Small broken asphalt slab chips & pebbles pushed aside along fault junctions
    for cx, cy in ((12, 18), (25, 16), (31, 17), (41, 20), (50, 17)):
        c.rect(cx, cy, cx + 2, cy + 1, tm[3])
        c.px(cx, cy, pv[3])
        c.px(cx + 2, cy + 1, ap[1])
    for px_x, px_y in ((8, 21), (22, 23), (36, 12), (48, 22), (56, 12)):
        c.px(px_x, px_y, sn[2])

    # Low moss & broad plantain/clover leaves hugging the damp crack lips
    for mx, my, mw, mh in ((12, 15, 5, 3), (22, 17, 4, 3), (31, 14, 6, 3), (42, 17, 5, 3), (50, 13, 4, 3)):
        _draw_moss(c, mx, my, mw, mh)

    # Broad 3/4 rosette weed leaves lying flat against the cracked tarmac before upright blades
    for rx, ry in ((15, 17), (33, 16), (44, 19)):
        c.hline(rx - 3, rx + 3, ry, fl[2])
        c.hline(rx - 2, rx + 2, ry - 1, lw[3])
        c.hline(rx - 2, rx + 2, ry + 1, fl[1])

    # --- OVERGROWN GREEN WEEDS, DANDELION BLOSSOMS & SEED PUFFS BURSTING FROM CRACKS ---
    tufts = [
        (9, 19, 4, ""),
        (15, 17, 6, "yellow"),
        (19, 25, 5, ""),
        (28, 9, 5, "puff"),
        (33, 16, 7, "yellow"),
        (37, 17, 5, ""),
        (39, 25, 5, "yellow"),
        (44, 19, 6, ""),
        (52, 15, 6, "puff"),
        (56, 22, 4, "yellow"),
    ]
    for wx, wy, wh_h, flw in tufts:
        _draw_weed_tuft(c, wx, wy, wh_h, flw)

    c.save("jp-j18-ruin-weeds-crk")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-ruin-ferris-cab", 3, 3, "A"),
    ("jp-j18-ruin-kiddie-rd", 3, 2, "B"),
    ("jp-j18-ruin-arcade-ab", 2, 3, "A"),
    ("jp-j18-ruin-hotel-desk", 4, 2, "B"),
    ("jp-j18-ruin-sofa-torn", 4, 2, "B"),
    ("jp-j18-ruin-vend-dead", 2, 3, "A"),
    ("jp-j18-ruin-shutter-gr", 4, 3, "A"),
    ("jp-j18-ruin-neon-brkn", 3, 2, "A"),
    ("jp-j18-ruin-car-wreck", 4, 2, "B | car-side"),
    ("jp-j18-ruin-weeds-crk", 4, 2, "C"),
]


def build_preview_4x() -> None:
    cols = 5
    rows = 2
    cell_w = 340
    cell_h = 320
    header_h = 44
    scale = 4

    sheet_w = cols * cell_w
    sheet_h = header_h + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 26, 34, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    except OSError:
        font = ImageFont.load_default()

    draw.text(
        (16, 13),
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b07 Abandoned Theme Park, Hotel & Shotengai (4x QA + 1x | fable-city.json)",
        fill=(238, 242, 246, 255),
        font=font,
    )

    for idx, (name, tw, th, fcls) in enumerate(ITEMS):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = header_h + row * cell_h

        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(38, 42, 54, 255),
            outline=(72, 80, 96, 255),
        )

        sprite = Image.open(PIECES_DIR / f"{name}.png").convert("RGBA")
        assert sprite.size == (tw * 16, th * 16), f"Size mismatch for {name}: {sprite.size}"
        up = sprite.resize((sprite.width * scale, sprite.height * scale), Image.Resampling.NEAREST)

        sx = x0 + (cell_w - up.width) // 2
        sy = y0 + 12 + (256 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (54, 60, 74, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(88, 98, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(88, 98, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(126, 138, 154, 255))

        # 1x corner thumbnail in footer right
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(98, 110, 124, 255))

        short_label = name.replace("jp-j18-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 28),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_ruin_ferris_cab()
    gen_ruin_kiddie_rd()
    gen_ruin_arcade_ab()
    gen_ruin_hotel_desk()
    gen_ruin_sofa_torn()
    gen_ruin_vend_dead()
    gen_ruin_shutter_gr()
    gen_ruin_neon_brkn()
    gen_ruin_car_wreck()
    gen_ruin_weeds_crk()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
