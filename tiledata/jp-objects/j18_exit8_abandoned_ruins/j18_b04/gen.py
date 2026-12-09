#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pure Pixel Generator for J18 Exit 8 & Abandoned Ruins — Batch j18_b04
(폐병원 약국·영안실·검사장비·복도 10종:
 환자 차트(카르테) 쏟아진 녹슨 철제 선반, 폐병원 지하 영안실 스테인리스 냉장고,
 찢어지고 누렇게 바랜 3단 병실 파티션, 폐치과 녹슨 민트색 진료 의자와 조명암,
 폐병원 임상검사 현미경·시험관 실험대, 노란 의료폐기물 통(바이오해저드)과 상자,
 폐병원 로비 수화기 매달린 공중전화, 폐병원 복도 천장 '수술실·제3병동' 안내판,
 이끼 낀 수술실 2구 스테인리스 손세척대, 바닥에 흩어진 진료기록지·깨진 시험관)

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

    def ellipse_fill(self, cx: int, cy: int, rx: int, ry: int, c: RGBA) -> None:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                nx = (x - cx) / max(0.5, rx + 0.35)
                ny = (y - cy) / max(0.5, ry + 0.35)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. jp-j18-hosp-chart-rk (3x3 = 48x48, Class A)
# Leaning rusted steel medical-records shelf overflowing with yellowed
# Japanese patient karute paper folders.
# ---------------------------------------------------------------------------
def gen_hosp_chart_rk() -> None:
    c = PixelCanvas(48, 48)
    st = P["steel"]
    md = P["midori"]
    cr = P["cream"]
    sw = P["straw"]
    kn = P["kinari"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    ap = P["asphalt"]
    rd = P["red"]
    bl = P["blue"]
    gr = P["green"]
    yl = P["yellow"]
    cd = P["cedar"]

    # Ground contact shadow (top-left light -> bottom-right shadow)
    c.rect(5, 41, 44, 44, ap[0])
    c.hline(7, 45, 45, ap[0])
    c.hline(14, 43, 46, ap[0])

    # Main 3/4 orthographic steel records shelf cabinet (x=4..42, y=4..42)
    # 3/4 Top metal shelf surface (7px deep: y=4..10)
    c.box(4, 4, 42, 42, st[0])
    c.rect(5, 5, 41, 10, md[3])
    c.hline(5, 41, 5, md[4])
    c.hline(5, 34, 6, md[4])
    # Dust & rust patches on top plane
    c.rect(14, 6, 21, 9, st[3])
    c.rect(33, 6, 39, 9, ch[3])
    c.px(35, 7, br[3])
    c.px(37, 8, ch[4])
    c.px(9, 8, ch[3])

    # Cardboard archive box sitting on top-left of the shelf (x=7..18, y=1..8)
    c.box(7, 1, 18, 8, cd[0])
    c.rect(8, 2, 17, 4, cd[5])  # 3px top
    c.hline(12, 13, 2, sw[4])   # tape
    c.hline(8, 17, 5, cd[6])    # front lip
    c.rect(8, 6, 17, 7, cd[3])  # front face
    c.rect(10, 6, 15, 7, cr[5])  # label
    c.hline(11, 14, 6, rd[3])

    # Tied bundle of yellowed karute charts stacked on top-right (x=24..34, y=3..9)
    c.box(24, 3, 34, 9, cr[0])
    c.rect(25, 4, 33, 6, cr[5])
    c.hline(25, 33, 7, cr[3])
    c.hline(25, 33, 8, sw[3])
    c.vline(29, 4, 8, rd[2])  # red twine

    # Crisp 1px front bevel edge (y=11) + 1px eave shadow (y=12)
    c.hline(5, 41, 11, md[5])
    c.hline(32, 39, 11, ch[5])  # rusted top lip section
    c.hline(5, 41, 12, kr[0])

    # Outer steel uprights & center vertical partition post
    c.vline(5, 11, 41, md[3])
    c.vline(41, 11, 41, md[2])
    c.vline(23, 12, 40, st[2])
    c.vline(22, 13, 40, md[3])
    # Rust corrosion along uprights
    for rx, ry in [(5, 16), (5, 17), (5, 29), (5, 30), (41, 19), (41, 20), (41, 34), (22, 24), (23, 25)]:
        c.px(rx, ry, ch[3])
    c.px(5, 18, br[3])
    c.px(41, 35, ch[4])

    # Dark interior backplane of the 3 shelf bays
    c.rect(6, 13, 21, 39, kr[0])
    c.rect(24, 13, 40, 39, kr[0])

    # Helper to draw packed & leaning karute paper folders in a bay
    folder_tones = [
        (cr[4], cr[5], rd[3]),
        (sw[3], sw[4], bl[3]),
        (kn[3], kn[4], gr[3]),
        (cr[3], cr[4], yl[4]),
        (sw[4], cr[6], rd[4]),
        (cr[2], sw[3], bl[2]),
    ]

    def fill_karute_bay(x0: int, x1: int, y_top: int, y_bot: int, lean_dir: int, seed: int) -> None:
        idx = seed
        x = x0
        while x <= x1:
            ft_body, ft_hi, tab_c = folder_tones[idx % len(folder_tones)]
            h_off = (idx * 3) % 3
            top_y = y_top + 1 + (0 if h_off < 2 else 1)
            if idx % 5 == 3:
                # Gap or deeply pushed-back folder
                c.vline(x, top_y + 1, y_bot, cr[1])
                x += 1
            elif idx % 4 == 2 and x + 1 <= x1:
                # Slightly leaning/wider folder spine
                dx = lean_dir if (y_bot - top_y >= 5) else 0
                c.line(x, top_y, x + dx, y_bot, ft_hi)
                c.line(x + 1, top_y, x + 1 + dx, y_bot, ft_body)
                c.px(x, top_y + 2, tab_c)
                c.px(x + 1, top_y + 2, tab_c)
                # Overhanging corner jutting forward
                if idx % 2 == 0:
                    c.px(x + dx, y_bot + 1, cr[5])
                x += 2
            else:
                c.vline(x, top_y, y_bot, ft_body)
                c.px(x, top_y, ft_hi)
                c.px(x, top_y + 2 + (idx % 2), tab_c)
                x += 1
            idx += 1

    # Shelf planks:
    # Tier 1 bay: y=13..20, plank at y=21..22 (right side sagging 1px at y=22..23!)
    fill_karute_bay(6, 21, 13, 20, 0, 0)
    fill_karute_bay(24, 39, 13, 21, 1, 2)
    c.hline(6, 21, 21, md[4])
    c.hline(6, 21, 22, st[1])
    # Right Tier 1 shelf sagging slightly rightwards from weight
    c.hline(24, 31, 21, md[4])
    c.hline(24, 31, 22, st[1])
    c.hline(32, 40, 22, ch[4])  # rusted bent right half
    c.hline(32, 40, 23, st[0])
    # Cascading loose sheets hanging over Tier 1 right lip
    c.rect(34, 20, 37, 24, cr[5])
    c.vline(34, 21, 24, sw[3])
    c.px(36, 22, rd[3])

    # Tier 2 bay: y=23..30, plank at y=31..32
    fill_karute_bay(6, 21, 23, 30, -1, 4)
    fill_karute_bay(24, 40, 24, 30, 1, 1)
    c.hline(6, 21, 31, md[4])
    c.hline(6, 21, 32, st[1])
    c.hline(24, 40, 31, st[4])
    c.hline(29, 36, 31, ch[4])
    c.hline(24, 40, 32, st[1])
    # Jumbled horizontal stack on Tier 2 left protruding out
    c.rect(9, 28, 15, 31, cr[5])
    c.hline(9, 15, 29, sw[3])
    c.px(14, 28, rd[3])

    # Tier 3 bay: y=33..39, bottom kickplate y=40..42
    fill_karute_bay(6, 21, 33, 39, 0, 3)
    fill_karute_bay(24, 39, 33, 39, 1, 5)
    c.hline(5, 41, 40, md[4])
    c.hline(5, 41, 41, md[1])
    c.hline(16, 26, 40, ch[3])
    c.hline(17, 24, 41, br[2])

    # Overflowing spilled karute folders & patient sheets on the floor in front!
    # Folder 1 (left-center floor, x=12..20, y=41..45)
    c.rect(12, 41, 19, 44, sw[4])
    c.hline(12, 19, 45, cr[0])
    c.rect(13, 42, 18, 43, cr[6])
    c.px(18, 41, rd[3])
    c.px(15, 42, st[3])

    # Folder 2 & fanned sheets (right-front floor, x=25..42, y=39..46)
    c.rect(26, 40, 34, 44, sw[3])
    c.box(25, 40, 34, 45, cr[0])
    c.rect(27, 41, 33, 43, cr[5])
    c.hline(28, 32, 42, st[3])
    c.px(33, 41, bl[3])

    c.rect(35, 42, 42, 45, cr[5])
    c.hline(35, 42, 46, sw[1])
    c.hline(36, 40, 43, st[3])
    c.px(41, 43, rd[4])

    c.save("jp-j18-hosp-chart-rk")


# ---------------------------------------------------------------------------
# 2. jp-j18-hosp-morgue-dr (4x3 = 64x48, Class A)
# Cold brushed-steel mortuary cold-storage 4-drawer wall cabinet with one
# heavy steel drawer cracked slightly open.
# ---------------------------------------------------------------------------
def gen_hosp_morgue_dr() -> None:
    c = PixelCanvas(64, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    tl = P["tile"]
    gl = P["glass"]
    kr = P["kuro"]
    ap = P["asphalt"]
    ch = P["cha"]
    br = P["brick"]
    cr = P["cream"]
    yl = P["yellow"]
    rd = P["red"]
    te = P["teal"]

    # Ground contact shadow
    c.rect(4, 43, 61, 45, ap[0])
    c.rect(33, 45, 59, 47, ap[0])  # extended shadow under open drawer #4

    # Main cold-storage stainless wall bank (x=3..60, y=4..43)
    c.box(3, 4, 60, 43, st[0])

    # 3/4 Top brushed-steel slab (7px deep: y=5..11)
    c.rect(4, 5, 59, 11, st[4])
    c.hline(4, 59, 5, st[5])
    c.hline(5, 48, 6, cw[3])
    # Brushed steel grain & cold condensation patches on top
    for sx, sy in [(10, 8), (11, 8), (12, 8), (26, 7), (27, 7), (28, 7), (41, 9), (42, 9)]:
        c.px(sx, sy, st[5])
    c.rect(32, 7, 37, 9, tl[4])
    c.rect(51, 8, 57, 10, st[3])
    c.px(54, 9, ch[3])

    # Top-left refrigeration louver duct unit (x=7..21, y=2..7)
    c.box(7, 2, 21, 7, st[0])
    c.rect(8, 3, 20, 4, st[5])   # top of duct
    c.hline(8, 20, 5, cw[4])     # front lip
    c.rect(8, 6, 20, 6, st[2])   # louver slot

    # Top-right analog temperature gauge pod (x=45..53, y=2..8)
    c.box(45, 2, 53, 8, st[0])
    c.rect(46, 3, 52, 4, st[5])
    c.rect(46, 5, 52, 7, st[2])
    c.rect(47, 5, 49, 7, cw[5])  # dial face
    c.px(48, 6, rd[3])           # needle
    c.px(51, 6, gl[5])           # cold status LED

    # Crisp 1px front bevel (y=12) + 2px eave shadow (y=13..14)
    c.hline(4, 59, 12, cw[5])
    c.hline(4, 59, 13, st[2])
    c.hline(4, 59, 14, st[1])

    # Front brushed-steel cabinet frame (y=15..42)
    c.rect(4, 15, 59, 42, st[3])
    c.vline(4, 15, 42, st[4])
    c.vline(31, 15, 42, st[2])
    c.vline(32, 15, 42, st[4])
    c.hline(4, 59, 28, st[2])
    c.hline(4, 59, 42, st[1])

    def draw_closed_morgue_door(x1: int, y1: int, x2: int, y2: int, latch_left: bool) -> None:
        # Dark rubber cold-seal gasket
        c.box(x1, y1, x2, y2, kr[0])
        # Raised insulated stainless door face
        c.rect(x1 + 1, y1 + 1, x2 - 1, y2 - 1, st[4])
        c.hline(x1 + 1, x2 - 1, y1 + 1, cw[4])
        c.vline(x1 + 1, y1 + 1, y2 - 1, cw[3])
        c.hline(x1 + 1, x2 - 1, y2 - 1, st[2])
        c.vline(x2 - 1, y1 + 1, y2 - 1, st[2])
        # Brushed cold sheen
        c.hline(x1 + 4, x1 + 11, y1 + 3, cw[4])
        c.hline(x1 + 6, x1 + 14, y1 + 4, tl[6])
        c.hline(x1 + 13, x2 - 4, y2 - 3, tl[4])
        # Nameplate tag slot in upper center
        mx = (x1 + x2) // 2
        c.box(mx - 3, y1 + 3, mx + 3, y1 + 6, st[1])
        c.rect(mx - 2, y1 + 4, mx + 2, y1 + 5, cr[5])
        c.px(mx - 1, y1 + 4, kr[2])
        c.px(mx + 1, y1 + 4, kr[2])
        # Central heavy D-handle bar
        c.hline(mx - 4, mx + 4, y1 + 8, cw[5])
        c.hline(mx - 4, mx + 4, y1 + 9, st[1])
        c.px(mx - 4, y1 + 8, st[2])
        c.px(mx + 4, y1 + 8, st[2])
        # Heavy cam-lock hinges & compression latch
        if latch_left:
            # Hinges on left, cam latch lever on right
            c.rect(x1 - 1, y1 + 2, x1 + 1, y1 + 4, st[5])
            c.rect(x1 - 1, y2 - 4, x1 + 1, y2 - 2, st[5])
            c.rect(x2 - 3, y1 + 5, x2, y1 + 7, cw[4])
            c.px(x2 - 3, y1 + 6, st[1])
        else:
            # Hinges on right, cam latch lever on left
            c.rect(x2 - 1, y1 + 2, x2 + 1, y1 + 4, st[5])
            c.rect(x2 - 1, y2 - 4, x2 + 1, y2 - 2, st[5])
            c.rect(x1, y1 + 5, x1 + 3, y1 + 7, cw[4])
            c.px(x1 + 3, y1 + 6, st[1])

    # Door 1 (Upper-Left), Door 2 (Upper-Right), Door 3 (Lower-Left)
    draw_closed_morgue_door(6, 16, 29, 27, latch_left=True)
    draw_closed_morgue_door(34, 16, 57, 27, latch_left=False)
    draw_closed_morgue_door(6, 30, 29, 41, latch_left=True)

    # Subtle rust & frost streaks on closed doors
    c.vline(7, 25, 28, ch[3])
    c.px(28, 41, ch[3])
    c.px(28, 42, br[3])
    c.hline(9, 14, 41, gl[5])  # frost crust at bottom gasket

    # Door 4 (Lower-Right, x=34..57, y=30..41) -> CRACKED SLIGHTLY OPEN forward in 3/4!
    # Pitch-dark refrigerated chamber cavity exposed at y=30..35
    c.rect(34, 30, 57, 36, kr[0])
    c.rect(35, 31, 56, 34, gl[0])
    # Eerie pale-cyan cold vapor / frost wisps inside opening & along upper gasket
    c.hline(36, 42, 31, gl[4])
    c.hline(47, 54, 31, gl[5])
    c.px(39, 32, cw[4])
    c.px(50, 32, gl[6])

    # Sliding stainless mortuary tray rails & 5px visible 3/4 top interior before front door face!
    c.vline(35, 32, 35, st[4])
    c.vline(56, 32, 35, st[3])
    c.rect(36, 33, 55, 35, st[2])  # cold steel tray floor
    # Empty corner of a folded pale surgical sheet on the tray (strictly NO body/person!)
    c.rect(41, 33, 49, 35, te[4])
    c.hline(42, 47, 33, cw[4])

    # Heavy pulled-forward drawer #4 front face shifted down-forward (x=34..57, y=35..45)
    c.box(34, 35, 57, 45, st[0])
    c.hline(35, 56, 35, cw[5])  # 1px top thickness of heavy insulated door slab
    c.rect(35, 36, 56, 44, st[4])
    c.vline(35, 36, 44, cw[3])
    c.hline(35, 56, 44, st[1])
    # Frost crystals & rust drip on open door face
    c.hline(37, 43, 37, gl[6])
    c.px(38, 38, gl[5])
    c.vline(54, 41, 44, ch[3])
    # Tag #4 & central handle + unlatched hanging cam-lever on left
    mx4 = 45
    c.box(mx4 - 3, 37, mx4 + 3, 40, st[1])
    c.rect(mx4 - 2, 38, mx4 + 2, 39, cr[5])
    c.px(mx4, 38, rd[3])
    c.hline(mx4 - 4, mx4 + 4, 42, cw[5])
    c.hline(mx4 - 4, mx4 + 4, 43, st[1])
    # Unlatched cam lever drooping at left edge
    c.rect(33, 39, 36, 41, cw[4])
    c.px(33, 41, st[2])

    c.save("jp-j18-hosp-morgue-dr")


# ---------------------------------------------------------------------------
# 3. jp-j18-hosp-privacy-s (3x3 = 48x48, Class A)
# Dusty yellowed folding 3-panel hospital privacy screen with ripped faded
# fabric and rusted chrome frame.
# ---------------------------------------------------------------------------
def gen_hosp_privacy_s() -> None:
    c = PixelCanvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    cr = P["cream"]
    sw = P["straw"]
    md = P["midori"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # 3-panel zig-zag floor contact shadows under the 4 T-bar caster legs
    c.hline(4, 18, 44, ap[0])
    c.hline(17, 31, 42, ap[0])
    c.hline(30, 44, 44, ap[0])
    c.rect(3, 43, 8, 45, ap[0])
    c.rect(16, 41, 21, 43, ap[0])
    c.rect(28, 41, 33, 43, ap[0])
    c.rect(40, 43, 45, 45, ap[0])

    # Helper to draw each 3/4 caster T-foot (front/back wheel offset showing true 3/4 depth)
    def draw_caster_foot(cx: int, base_y: int) -> None:
        # Back wheel (higher & darker)
        c.rect(cx - 1, base_y - 2, cx, base_y - 1, kr[1])
        # Diagonal 3/4 stabilizer bar from back-left to front-right
        c.line(cx - 1, base_y - 2, cx + 1, base_y + 2, st[4])
        c.line(cx, base_y - 2, cx + 2, base_y + 2, st[2])
        # Front wheel (lower & highlighted)
        c.rect(cx + 1, base_y + 2, cx + 2, base_y + 3, kr[0])
        c.px(cx + 1, base_y + 2, st[3])

    draw_caster_foot(5, 41)
    draw_caster_foot(18, 39)
    draw_caster_foot(30, 39)
    draw_caster_foot(42, 41)

    # Panel bounds in zig-zag accordion layout:
    # Panel 1 (left, forward): x=5..17, frame y=5..39
    # Panel 2 (center, stepped back 3px): x=18..30, frame y=2..36
    # Panel 3 (right, forward): x=31..42, frame y=5..39

    def draw_frame_bar_h(x1: int, x2: int, y: int) -> None:
        c.hline(x1, x2, y, st[0])
        c.hline(x1, x2, y + 1, cw[4])
        c.hline(x1, x2, y + 2, st[2])

    # Top & bottom tubular chrome rails
    draw_frame_bar_h(5, 17, 5)
    draw_frame_bar_h(5, 17, 37)

    draw_frame_bar_h(18, 30, 2)
    draw_frame_bar_h(18, 30, 34)

    draw_frame_bar_h(31, 42, 5)
    draw_frame_bar_h(31, 42, 37)

    # Vertical tubular uprights with chrome highlight & rust patches
    uprights = [
        (5, 5, 41),
        (17, 3, 39),
        (30, 3, 39),
        (42, 5, 41),
    ]
    for ux, uy1, uy2 in uprights:
        c.vline(ux - 1, uy1 + 1, uy2, st[0])
        c.vline(ux, uy1, uy2, cw[4])
        c.vline(ux + 1, uy1, uy2, st[2])

    # Rust flaking on chrome frame
    for rx, ry in [
        (5, 14), (5, 15), (6, 15), (5, 31), (17, 10), (18, 11),
        (17, 26), (30, 18), (31, 19), (42, 12), (42, 28), (43, 29),
        (11, 6), (24, 3), (36, 38),
    ]:
        c.px(rx, ry, ch[3])
    c.px(5, 16, br[3])
    c.px(30, 19, ch[4])
    c.px(42, 29, br[3])

    # Fabric Panel 1 (Left: x=7..15, y=9..36) — dusty yellowed cream with faded mint top stripe
    c.box(7, 9, 15, 36, cr[1])
    for x in range(8, 15):
        tone = cr[4] if (x % 3 == 0) else (cr[5] if (x % 3 == 1) else sw[4])
        c.vline(x, 10, 35, tone)
    # Faded hospital mint header band
    c.rect(8, 10, 14, 12, md[6])
    c.hline(8, 14, 13, sw[3])
    # Curtain loops attaching to top rod
    for lx in (8, 11, 14):
        c.vline(lx, 7, 9, cr[3])
    # Damp mildew stain at lower-left hem
    c.rect(8, 31, 12, 35, sw[2])
    c.rect(9, 33, 11, 35, sw[1])

    # Fabric Panel 2 (Center, recessed: x=19..28, y=6..33) — heavily ripped diagonal gash!
    c.box(19, 6, 28, 33, cr[1])
    for x in range(20, 28):
        tone = cr[3] if (x % 3 == 0) else (sw[4] if (x % 3 == 1) else cr[4])
        c.vline(x, 7, 32, tone)
    c.rect(20, 7, 27, 9, md[5])
    for lx in (20, 23, 27):
        c.vline(lx, 4, 6, cr[3])
    # Jagged diagonal rip revealing transparent void & drooping torn cloth flap
    tear_coords = [
        (21, 16), (22, 16), (22, 17), (23, 17), (24, 17),
        (23, 18), (24, 18), (25, 18), (24, 19), (25, 19), (26, 19),
        (25, 20), (26, 20),
    ]
    for tx, ty in tear_coords:
        c.px(tx, ty, TRANSPARENT)
    # Frayed dark cloth border around the tear + drooping triangular flap below
    for bx, by in [(20, 16), (21, 15), (22, 15), (23, 16), (25, 17), (26, 18), (27, 19), (27, 20), (26, 21)]:
        c.px(bx, by, cr[0])
    # Drooping torn flap hanging down (x=21..25, y=18..24)
    c.line(21, 17, 24, 21, cr[0])
    c.line(21, 18, 23, 23, sw[3])
    c.line(22, 19, 24, 22, cr[5])
    c.px(23, 24, cr[1])
    # Dirty water stain near bottom
    c.rect(23, 29, 27, 32, sw[2])

    # Fabric Panel 3 (Right: x=32..40, y=9..36) — torn lower corner & faded stain
    c.box(32, 9, 40, 36, cr[1])
    for x in range(33, 40):
        tone = sw[4] if (x % 3 == 0) else (cr[4] if (x % 3 == 1) else sw[3])
        c.vline(x, 10, 35, tone)
    c.rect(33, 10, 39, 12, md[6])
    for lx in (33, 36, 39):
        c.vline(lx, 7, 9, cr[3])
    # Ripped hole & tattered bottom-right corner
    for hx, hy in [(35, 25), (36, 25), (36, 26), (39, 34), (40, 34), (38, 35), (39, 35), (40, 35), (38, 36), (39, 36), (40, 36)]:
        c.px(hx, hy, TRANSPARENT)
    for fx, fy in [(34, 25), (35, 24), (37, 25), (36, 27), (37, 34), (38, 33), (39, 33)]:
        c.px(fx, fy, cr[0])
    c.px(37, 36, sw[2])  # dangling thread

    c.save("jp-j18-hosp-privacy-s")


# ---------------------------------------------------------------------------
# 4. jp-j18-hosp-dental-ch (3x3 = 48x48, Class A)
# Eerie dusty vintage mint-green dental examination chair with articulated
# overhead lamp and rusted tray arm. NO people.
# ---------------------------------------------------------------------------
def gen_hosp_dental_ch() -> None:
    c = PixelCanvas(48, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    te = P["teal"]
    md = P["midori"]
    cr = P["cream"]
    sw = P["straw"]
    ch = P["cha"]
    br = P["brick"]
    gl = P["glass"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]
    wd = P["wood"]

    # Ground contact shadows under dental pedestal & left spittoon column
    c.ellipse_fill(25, 42, 10, 4, ap[0])
    c.ellipse_fill(9, 40, 5, 3, ap[0])

    # 1. Left-side vintage cream dental utility post & ceramic spittoon bowl (x=4..13, y=18..41)
    c.box(6, 20, 12, 40, cr[0])
    c.rect(7, 21, 11, 39, cr[3])
    c.vline(7, 21, 39, cr[5])
    c.vline(11, 21, 39, cr[2])
    # Rust streaks down utility column
    c.vline(9, 31, 38, ch[3])
    c.px(10, 36, br[3])
    # Round 3/4 elliptical ceramic cuspidor (spittoon bowl) at x=4..13, y=22..28
    c.ellipse_fill(8, 25, 4, 3, st[1])
    c.ellipse_fill(8, 24, 4, 2, cw[4])
    c.rect(7, 24, 9, 25, ms[1])  # mossy dark drain inside bowl
    c.px(8, 24, kr[0])
    # Tiny chrome water spout arching into bowl
    c.px(11, 21, cw[5])
    c.px(10, 22, st[4])

    # 2. Articulated overhead dental exam lamp (rising from left post -> top center: x=6..23, y=2..19)
    c.vline(8, 9, 19, st[2])
    c.vline(7, 9, 19, st[5])
    c.px(7, 14, ch[3])
    # Angled upper boom arm (7,9) -> (15,3)
    c.line(7, 9, 14, 3, st[5])
    c.line(8, 9, 15, 4, st[1])
    c.rect(6, 8, 8, 10, ch[4])  # rusted elbow joint
    # Iconic vintage oval scialytic dental lamp head (x=13..23, y=2..9)
    c.box(14, 2, 22, 8, st[0])
    c.rect(15, 3, 21, 4, cr[4])   # upper dome hood
    c.rect(15, 5, 21, 7, gl[5])   # dusty reflector glass face
    c.rect(17, 5, 19, 6, cw[5])   # dim focal bulb mirror
    c.px(16, 7, sw[3])            # dust smudge
    # Twin side grab-handles on lamp head
    c.vline(13, 4, 7, st[3])
    c.vline(23, 4, 7, st[3])

    # 3. Heavy circular hydraulic chair pedestal base (x=17..33, y=35..43)
    c.ellipse_fill(25, 40, 8, 3, st[0])
    c.ellipse_fill(25, 39, 7, 2, cr[3])
    c.hline(20, 29, 38, cr[5])
    c.rect(22, 34, 28, 38, st[2])  # hydraulic cylinder
    c.vline(23, 34, 38, st[5])

    # 4. Main Vintage Mint-Green Dental Examination Chair (3/4 front-facing top-down! NO people!)
    # Twin round vintage headrest pads at top (x=20..30, y=8..13)
    c.hline(22, 28, 12, st[4])  # chrome headrest yoke
    c.vline(25, 11, 14, st[3])
    for hx in (20, 26):
        c.box(hx, 8, hx + 4, 12, te[0])
        c.hline(hx + 1, hx + 3, 9, md[6])    # 3/4 top rim
        c.rect(hx + 1, 10, hx + 3, 11, te[3])

    # Contoured mint-green backrest (x=17..33, y=14..25)
    c.box(17, 14, 33, 25, te[0])
    c.rect(18, 15, 32, 17, md[5])  # 3px thick 3/4 top shoulder edge!
    c.hline(19, 30, 15, md[6])
    c.rect(18, 18, 32, 24, te[3])  # front cushioned backrest
    c.vline(18, 18, 24, te[4])
    c.vline(32, 18, 24, te[2])
    c.hline(19, 31, 21, te[1])     # horizontal upholstery pleat
    # Cracked vinyl tear on backrest exposing yellowed foam
    c.line(23, 19, 26, 20, wd[1])
    c.px(24, 19, sw[4])
    c.px(25, 20, sw[3])

    # Left & Right curved armrests (x=13..16 & x=34..37, y=21..30) with 5px 3/4 top pads
    for ax in (13, 34):
        c.box(ax, 21, ax + 3, 26, kr[0])
        c.rect(ax + 1, 22, ax + 2, 25, kr[3])  # 4px dark phenolic armrest top
        c.px(ax + 1, 22, st[4])
        c.vline(ax + 1, 27, 30, st[3])
        c.vline(ax + 2, 27, 30, st[1])

    # Deep 3/4 Mint-Green Seat Pan (7px deep top plane: x=16..34, y=25..31)
    c.box(16, 25, 34, 33, te[0])
    c.rect(17, 26, 33, 30, te[4])
    c.hline(18, 31, 26, md[5])
    c.rect(19, 27, 29, 29, md[5])
    # Dusty stain on empty seat
    c.rect(26, 28, 30, 30, md[3])
    # 1px bright front seat cushion roll + 1px front seat apron
    c.hline(17, 33, 31, md[6])
    c.hline(17, 33, 32, te[2])

    # Sloped Leg-Rest & Ribbed Metal Footrest extending forward (x=18..32, y=33..44)
    c.box(18, 33, 32, 44, te[0])
    c.rect(19, 34, 31, 38, te[3])  # mint calf cushion
    c.hline(19, 31, 36, te[2])
    # Brushed steel & dark rubber toe-plate at front bottom (y=39..43)
    c.rect(19, 39, 31, 43, st[4])
    c.hline(20, 30, 40, kr[2])
    c.hline(20, 30, 42, kr[2])
    c.px(29, 39, ch[3])

    # 5. Right-side rusted articulated instrument tray arm (x=35..46, y=16..26)
    c.hline(34, 37, 24, st[2])
    c.vline(37, 19, 24, ch[3])  # rusted pivot post
    # Rectangular 3/4 stainless dental instrument tray (x=36..46, y=16..23 -> 6px top!)
    c.box(36, 16, 46, 23, st[0])
    c.rect(37, 17, 45, 21, cw[3])
    c.hline(37, 45, 17, cw[5])
    c.hline(37, 45, 22, st[3])  # front lip
    # Rust spot & tiny glinting stainless dental picks + paper cup on tray
    c.px(43, 20, ch[4])
    c.vline(38, 18, 20, st[2])
    c.vline(40, 18, 20, st[2])
    c.px(38, 18, cw[5])
    c.rect(42, 17, 44, 19, cr[5])

    c.save("jp-j18-hosp-dental-ch")


# ---------------------------------------------------------------------------
# 5. jp-j18-hosp-incu-lab (3x2 = 48x32, Class B)
# Abandoned clinical laboratory table holding a cracked microscope, dusty
# test-tube rack and yellowed specimen jars.
# ---------------------------------------------------------------------------
def gen_hosp_incu_lab() -> None:
    c = PixelCanvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    ib = P["ibushi"]
    cr = P["cream"]
    sw = P["straw"]
    ch = P["cha"]
    br = P["brick"]
    cd = P["cedar"]
    wd = P["wood"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]
    og = P["orange"]
    ms = P["moss"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 44, 29, ap[0])
    c.hline(6, 43, 30, ap[0])

    # Lower clinical bench legs & lower stretcher shelf (y=21..29)
    # Back legs (slightly darker, inset)
    c.rect(7, 22, 8, 27, st[1])
    c.rect(39, 22, 40, 27, st[1])
    # Lower storage crossbar shelf (x=7..40, y=25..27)
    c.hline(7, 40, 25, st[3])
    c.hline(7, 40, 26, st[1])
    # Rusty reagent bottle box on lower shelf
    c.rect(13, 23, 20, 25, cd[3])
    c.hline(13, 20, 23, cd[5])
    # Front steel legs (x=5..6 & x=41..42, y=21..29)
    for lx in (5, 41):
        c.vline(lx, 21, 29, st[0])
        c.vline(lx + 1, 21, 29, st[4])
        c.px(lx + 1, 27, ch[3])  # rust near floor

    # Clinical Lab Workbench Body & Deep 3/4 Dark Chemical-Slate Top (x=3..44, y=10..22)
    c.box(3, 10, 44, 18, kr[0])
    # 7px deep 3/4 slate tabletop (y=11..17)
    c.rect(4, 11, 43, 17, ib[2])
    c.hline(4, 43, 11, ib[3])
    # Chemical stain rings & dust on slate top
    c.rect(15, 14, 18, 16, ib[3])
    c.px(27, 15, rd[2])
    c.px(28, 16, rd[1])
    c.rect(30, 12, 34, 14, ms[1])
    # 1px front tabletop bevel (y=18)
    c.hline(4, 43, 18, ib[5])

    # Under-top hospital cream steel drawer apron (x=4..43, y=19..22)
    c.box(4, 19, 43, 22, st[0])
    c.rect(5, 20, 42, 21, cr[3])
    c.vline(23, 20, 21, st[1])
    c.vline(24, 20, 21, cr[4])
    # Drawer handles & rust stain
    c.hline(12, 16, 20, st[1])
    c.hline(31, 35, 20, st[1])
    c.px(20, 21, ch[3])
    c.px(38, 21, ch[4])

    # --- Prop 1: Cracked Clinical Microscope (Left, x=6..15, y=2..15) ---
    # Horseshoe dark metal base on tabletop
    c.rect(7, 13, 14, 15, kr[1])
    c.hline(8, 13, 13, kr[3])
    # Sub-stage mirror
    c.px(12, 13, gl[5])
    # Curved vintage cream-enamel C-arm (x=7..10, y=5..13)
    c.vline(7, 6, 12, st[0])
    c.vline(8, 5, 12, cr[5])
    c.vline(9, 5, 12, cr[3])
    c.px(8, 8, kr[2])  # focus knob
    # Flat black specimen stage (x=10..15, y=10..11) + cracked cyan glass slide
    c.hline(9, 15, 11, kr[0])
    c.hline(10, 15, 10, gl[5])
    c.px(13, 10, cw[5])
    c.px(15, 12, gl[4])  # broken slide shard on table
    # Objective turret & angled binocular eyepiece tube (y=2..8)
    c.rect(10, 5, 12, 7, cr[4])
    c.vline(11, 8, 9, st[5])
    c.vline(12, 8, 9, st[2])
    # Tilted ocular tubes reaching up-right (x=11..14, y=2..4)
    c.line(11, 5, 13, 2, kr[1])
    c.line(12, 5, 14, 2, kr[2])
    c.px(13, 2, gl[5])
    c.px(14, 2, cw[4])

    # --- Prop 2: Dusty Test-Tube Rack & Broken Tube (Center, x=18..29, y=6..16) ---
    # Wooden rack frame (x=18..28, y=10..15)
    c.vline(18, 10, 15, wd[1])
    c.vline(28, 10, 15, wd[1])
    c.hline(18, 28, 14, cd[3])  # bottom deck
    c.hline(18, 28, 15, wd[1])
    c.hline(18, 28, 10, cd[5])  # 3/4 upper bar
    c.hline(18, 28, 11, wd[2])
    # 4 vertical glass test tubes with aged clinical samples
    tubes = [
        (20, 6, rd[2], rd[3]),   # dried blood sample
        (22, 7, yl[3], yl[4]),   # yellowed serum
        (24, 6, ms[2], ms[3]),   # moldy green culture
        (26, 8, sw[3], cr[5]),   # cloudy reagent
    ]
    for tx, ty, c_low, c_hi in tubes:
        c.px(tx, ty, cw[5])          # glass lip
        c.vline(tx, ty + 1, 9, gl[5])
        c.vline(tx, 12, 13, c_low)
        c.px(tx, 12, c_hi)
    # Shattered test tube spilled at front-center (x=25..30, y=15..16)
    c.px(26, 16, gl[5])
    c.px(29, 15, cw[5])
    c.px(30, 16, gl[4])

    # --- Prop 3: Yellowed Formalin Specimen Jars (Right, x=32..42, y=3..16) ---
    # Tall specimen jar (x=32..37, y=3..15)
    c.box(32, 5, 37, 15, gl[1])
    # Rusted metal screw lid (3px elliptical top: y=3..5)
    c.hline(33, 36, 3, st[4])
    c.hline(32, 37, 4, ch[4])
    c.hline(32, 37, 5, st[1])
    # Murky yellowed formalin interior & dark coiled organic specimen
    c.rect(33, 6, 36, 14, sw[4])
    c.vline(33, 6, 14, yl[5])   # left glass specular
    c.vline(36, 6, 14, sw[2])   # shaded right fluid
    c.rect(34, 9, 35, 12, br[2])
    c.px(34, 8, ch[2])
    c.px(35, 13, ch[1])
    # Peeled paper tag on jar
    c.rect(33, 12, 35, 13, cr[5])

    # Smaller amber specimen jar in front-right (x=38..42, y=8..16)
    c.hline(39, 41, 8, st[3])
    c.hline(38, 42, 9, ch[3])
    c.box(38, 10, 42, 16, wd[1])
    c.rect(39, 10, 41, 15, og[3])
    c.vline(39, 10, 15, yl[4])
    c.px(40, 13, br[1])

    c.save("jp-j18-hosp-incu-lab")


# ---------------------------------------------------------------------------
# 6. jp-j18-hosp-bio-bin (2x2 = 32x32, Class B)
# Weathered yellow biohazard medical-waste pedal bin standing beside damp
# stacked cardboard IV supply boxes.
# ---------------------------------------------------------------------------
def gen_hosp_bio_bin() -> None:
    c = PixelCanvas(32, 32)
    yl = P["yellow"]
    sw = P["straw"]
    rd = P["red"]
    cd = P["cedar"]
    ch = P["cha"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    bl = P["blue"]
    ms = P["moss"]
    st = P["steel"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(3, 27, 30, 29, ap[0])
    c.hline(5, 29, 30, ap[0])

    # --- Left: Weathered Yellow Biohazard Step-Pedal Bin (x=2..15, y=4..28) ---
    # 3/4 Domed Lid (6px deep: y=4..9)
    c.hline(4, 13, 4, yl[0])
    c.box(2, 5, 15, 10, yl[0])
    c.rect(3, 5, 14, 8, yl[4])
    c.hline(4, 12, 5, yl[5])
    c.hline(4, 10, 6, yl[5])
    # Grime smudge on lid
    c.rect(10, 7, 13, 8, sw[3])
    # 1px bright front lid lip (y=9) + 1px ajar dark gap (y=10) with red biohazard liner corner
    c.hline(3, 14, 9, yl[5])
    c.hline(3, 14, 10, kr[0])
    c.rect(11, 10, 14, 12, rd[3])  # red medical waste bag peeking out!
    c.px(12, 10, rd[4])

    # Vertical Yellow Bin Body (x=3..14, y=11..26)
    c.box(3, 11, 14, 26, yl[0])
    c.rect(4, 11, 13, 25, yl[3])
    c.vline(4, 11, 25, yl[4])     # left highlight
    c.vline(12, 12, 25, yl[2])    # right shade
    c.vline(13, 12, 25, sw[2])    # grimy edge
    # Red liner overhang at top-right
    c.px(13, 11, rd[3])
    c.px(14, 11, rd[2])

    # Crisp Biohazard Trefoil Emblem + Red Hazard Band on front face (x=6..11, y=13..22)
    # 3-ring trefoil pixel glyph around center (8..9, 16)
    c.px(8, 13, kr[0])
    c.px(9, 13, kr[0])
    c.px(7, 14, kr[0])
    c.px(10, 14, kr[0])
    c.px(6, 16, kr[0])
    c.px(7, 17, kr[0])
    c.px(6, 18, kr[0])
    c.px(11, 16, kr[0])
    c.px(10, 17, kr[0])
    c.px(11, 18, kr[0])
    c.px(8, 18, kr[0])
    c.px(9, 18, kr[0])
    c.px(8, 15, rd[2])
    c.px(9, 15, rd[2])
    # Red warning stripe below emblem
    c.hline(5, 12, 21, rd[3])
    c.hline(5, 12, 22, rd[2])
    # Dirty drip stain near base
    c.vline(6, 23, 25, sw[1])

    # Protruding dark steel foot pedal at bottom center (x=6..11, y=26..28)
    c.box(6, 26, 11, 28, kr[0])
    c.hline(7, 10, 27, st[3])

    # --- Right: Damp Stacked Cardboard IV Supply Boxes (x=16..29, y=8..28) ---
    # Bottom larger soggy box (x=16..29, y=17..27)
    c.box(16, 17, 29, 27, dw[1])
    c.hline(17, 28, 18, cd[4])    # visible 3/4 rim ledge
    c.rect(17, 19, 28, 26, cd[3])
    c.vline(27, 19, 26, cd[2])
    c.vline(28, 19, 26, wd[2])
    # Dark damp water-rot soaking up from the bottom + green mold specks
    c.rect(17, 24, 28, 26, wd[2])
    c.hline(18, 27, 26, dw[2])
    c.px(21, 23, wd[2])
    c.px(25, 23, wd[2])
    c.px(19, 25, ms[2])
    c.px(26, 25, ms[1])
    # Faded blue IV symbol on bottom box
    c.rect(19, 20, 23, 22, cr[4])
    c.hline(20, 22, 21, bl[3])

    # Upper smaller IV supply box (x=17..28, y=8..18)
    c.box(17, 8, 28, 18, wd[1])
    # 5px deep 3/4 top flaps (y=9..13)
    c.rect(18, 9, 27, 13, cd[5])
    c.hline(18, 27, 9, cd[6])
    c.hline(18, 27, 11, sw[4])    # central packing tape strip
    c.px(25, 12, cd[3])           # damp spot on top
    # 1px front top crease (y=14) + front vertical face (y=15..17)
    c.hline(18, 27, 14, cd[6])
    c.rect(18, 15, 27, 17, cd[3])
    c.vline(27, 15, 17, ch[3])
    # Medical cross / red-blue shipping sticker on upper box front
    c.rect(19, 15, 24, 17, cr[5])
    c.px(20, 16, rd[3])
    c.px(21, 15, rd[3])
    c.px(21, 16, rd[3])
    c.px(21, 17, rd[3])
    c.px(22, 16, rd[3])
    c.px(23, 16, bl[3])

    c.save("jp-j18-hosp-bio-bin")


# ---------------------------------------------------------------------------
# 7. jp-j18-hosp-phone-ab (2x3 = 32x48, Class A)
# Dusty abandoned Japanese hospital lobby payphone booth with dangling green
# handset and torn directory.
# ---------------------------------------------------------------------------
def gen_hosp_phone_ab() -> None:
    c = PixelCanvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    cn = P["concrete"]
    gr = P["green"]
    md = P["midori"]
    gl = P["glass"]
    cr = P["cream"]
    yl = P["yellow"]
    sw = P["straw"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(5, 43, 28, 45, ap[0])
    c.hline(7, 27, 46, ap[0])

    # Lower steel pedestal cabinet (x=6..25, y=28..44)
    c.box(6, 28, 25, 44, st[0])
    c.rect(7, 29, 24, 43, cn[3])
    c.vline(7, 29, 43, cn[4])
    c.vline(24, 29, 43, cn[2])
    # Recessed dark front knee/alcove bay inside lower pedestal (x=9..22, y=30..41)
    c.box(9, 30, 22, 41, st[0])
    c.rect(10, 31, 21, 40, kr[1])
    c.hline(10, 21, 39, st[1])
    c.hline(10, 21, 40, st[2])
    # Rust streaks & heavy base kickplate
    c.hline(7, 24, 42, st[2])
    c.hline(7, 24, 43, st[1])
    c.vline(8, 39, 43, ch[3])
    c.px(22, 42, ch[4])
    c.px(23, 43, br[3])

    # Upper Acoustic Half-Booth Hood (x=4..27, y=2..28)
    c.box(4, 2, 27, 28, st[0])

    # 6px deep 3/4 rectangular booth roof (y=3..8)
    c.rect(5, 3, 26, 8, st[4])
    c.hline(5, 26, 3, st[5])
    c.rect(8, 4, 18, 6, cn[4])
    c.rect(20, 5, 24, 7, ch[3])  # rust patch on dusty top
    c.px(22, 6, br[3])
    # 1px crisp front roof bezel (y=9)
    c.hline(5, 26, 9, st[6])

    # Faded Japanese green '公衆電話' header fascia band (y=10..13)
    c.rect(5, 10, 17, 12, gr[2])
    c.rect(18, 10, 26, 12, md[2])  # darkened dead-bulb right half
    # Crisp pixel phone glyph + kanji strokes on fascia
    c.px(8, 11, cw[5])
    c.px(9, 10, cw[4])
    c.px(9, 12, cw[4])
    for kx in (12, 14, 16, 19, 22):
        c.hline(kx, kx + 1, 11, cr[5] if kx < 18 else cn[4])
    c.hline(5, 26, 13, kr[0])  # eave shadow under header

    # Booth side acrylic cheek panels (x=5..7 & x=24..26, y=14..25)
    for sx in (5, 24):
        c.rect(sx, 14, sx + 2, 25, gl[2])
        c.vline(sx + 1, 15, 24, gl[4])
        c.px(sx + 1, 17, cw[4])

    # Dark recessed acoustic back wall (x=8..23, y=14..25)
    c.rect(8, 14, 23, 25, st[1])
    c.vline(8, 14, 25, kr[0])
    c.vline(23, 14, 25, kr[0])

    # Iconic NTT-style bright green public payphone body mounted inside (x=10..21, y=15..24)
    c.box(10, 15, 21, 24, gr[0])
    c.hline(11, 20, 15, gr[4])  # 3/4 top bevel of phone unit
    c.rect(11, 16, 20, 23, gr[3])
    c.vline(11, 16, 23, gr[4])
    c.vline(20, 16, 23, gr[2])
    # Dark digital LCD screen (x=12..16, y=16..17)
    c.rect(12, 16, 16, 17, gl[0])
    c.px(13, 17, gl[4])
    # Metallic keypad 3x3 grid (x=12..16, y=19..21)
    c.rect(12, 19, 16, 21, cw[3])
    c.px(13, 19, cw[5])
    c.px(15, 20, cw[5])
    # Coin slot, red emergency button & coin return cup on right
    c.px(18, 17, cw[5])
    c.px(18, 19, rd_btn := P["red"][3])
    c.rect(18, 21, 19, 22, kr[0])
    # Empty chrome handset cradle hook on left side of phone!
    c.px(9, 17, cw[5])
    c.px(9, 18, st[4])

    # 3/4 Stainless Writing Shelf (y=25..28)
    c.rect(5, 25, 26, 27, st[4])
    c.hline(5, 26, 25, st[5])
    c.hline(5, 26, 28, cw[4])  # bright front shelf lip

    # Torn yellowed Japanese phone directory book drooping off right shelf (x=16..24, y=24..32)
    c.box(16, 24, 24, 28, cr[0])
    c.rect(17, 25, 23, 27, yl[4])
    c.hline(17, 22, 26, cr[5])
    # Ripped dog-eared pages dangling down over shelf edge (y=28..32)
    c.rect(17, 28, 22, 30, cr[5])
    c.px(18, 31, cr[4])
    c.px(19, 31, sw[4])
    c.px(21, 31, cr[5])
    c.px(19, 32, cr[3])

    # Coiled dark cord & dangling green telephone handset swaying inside dark alcove (x=11..15, y=23..38)
    for cy in range(23, 32):
        cx = 11 if (cy % 2 == 0) else 12
        c.px(cx, cy, kr[0] if cy < 29 else st[3])
    # Dangling curved green handset hanging in mid-air inside dark alcove (x=11..15, y=31..38)
    c.rect(11, 31, 14, 33, gr[0])
    c.rect(12, 31, 13, 32, gr[4])  # upper earpiece cup
    c.px(11, 32, kr[0])
    c.vline(13, 33, 36, gr[4])     # curved receiver grip
    c.vline(14, 33, 36, gr[2])
    c.rect(11, 36, 14, 38, gr[0])
    c.rect(12, 36, 13, 37, gr[3])  # lower mouthpiece cup
    c.px(11, 37, gr[4])
    c.px(12, 38, cw[3])            # tiny mouthpiece grille glint

    c.save("jp-j18-hosp-phone-ab")


# ---------------------------------------------------------------------------
# 8. jp-j18-hosp-sign-dept (4x2 = 64x32, Class A)
# Hanging faded Japanese hospital corridor directional department sign
# pointing toward surgery, ward 3 and radiology.
# ---------------------------------------------------------------------------
def gen_hosp_sign_dept() -> None:
    c = PixelCanvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    cn = P["concrete"]
    cr = P["cream"]
    sw = P["straw"]
    rd = P["red"]
    te = P["teal"]
    bl = P["blue"]
    yl = P["yellow"]
    ch = P["cha"]
    br = P["brick"]
    kr = P["kuro"]

    # Twin rusted ceiling suspension rods & flange mounts (x=11..15 & x=48..52, y=1..6)
    for rx in (12, 49):
        c.rect(rx - 2, 1, rx + 3, 2, st[2])
        c.hline(rx - 1, rx + 2, 1, st[4])
        c.vline(rx, 2, 6, st[4])
        c.vline(rx + 1, 2, 6, st[1])
    c.px(50, 4, ch[3])  # rust on right hanger

    # Main Corridor Ceiling Sign Housing (x=2..61, y=6..28)
    c.box(2, 6, 61, 28, st[0])

    # 3/4 Top metal casing (5px deep: y=7..11)
    c.rect(3, 7, 60, 11, st[4])
    c.hline(3, 60, 7, st[5])
    c.rect(18, 8, 34, 10, cn[3])  # dust accumulation on top
    c.rect(44, 8, 55, 10, ch[3])  # brown water/rust leak on right top
    c.px(48, 9, br[3])

    # Crisp 1px front casing bevel (y=12) + 1px inner recess shadow (y=13)
    c.hline(3, 60, 12, cw[4])
    c.hline(50, 58, 12, ch[5])
    c.hline(3, 60, 13, st[1])

    # Outer left/right/bottom aluminum frame trim
    c.vline(3, 13, 27, st[3])
    c.vline(60, 13, 27, st[2])
    c.hline(3, 60, 27, st[2])

    # Front Acrylic Signboard Face (x=4..59, y=14..26 -> 56x13px)
    # Left & center yellowed clinical acrylic, right third darkened/flickering & water-stained
    c.rect(4, 14, 41, 26, cr[5])
    c.hline(4, 41, 14, cr[4])
    c.rect(42, 14, 59, 26, cr[3])
    c.rect(50, 14, 59, 26, sw[2])
    c.rect(54, 21, 59, 26, cn[2])

    # Vertical compartment dividers
    c.vline(22, 14, 26, cn[2])
    c.vline(41, 14, 26, cn[2])

    # --- Bay 1 (Left, x=4..21): ← SURGERY (手術室, Red Cross & Left Arrow) ---
    c.rect(4, 14, 21, 15, rd[3])  # crimson department color header
    # Bold Left Arrow '←' (x=5..9, y=18..22)
    c.hline(5, 9, 20, kr[1])
    c.px(6, 19, kr[1])
    c.px(7, 18, kr[1])
    c.px(6, 21, kr[1])
    c.px(7, 22, kr[1])
    # Red Surgical Cross badge (x=11..15, y=17..21)
    c.rect(11, 17, 15, 21, rd[3])
    c.hline(12, 14, 19, cr[6])
    c.vline(13, 18, 20, cr[6])
    # Crisp pixel kanji strokes for '手術' (x=17..20, y=17..24)
    c.hline(17, 20, 17, kr[2])
    c.hline(17, 20, 19, kr[2])
    c.vline(18, 17, 20, kr[2])
    c.hline(17, 20, 22, kr[2])
    c.px(17, 24, kr[2])
    c.px(20, 24, kr[2])

    # --- Bay 2 (Center, x=23..40): ↑ WARD 3 (第3病棟, Teal Badge '3' & Up Arrow) ---
    c.rect(23, 14, 40, 15, te[3])  # clinical teal department header
    # Bold Up Arrow '↑' (x=25..29, y=17..24)
    c.vline(27, 17, 24, kr[1])
    c.px(26, 18, kr[1])
    c.px(28, 18, kr[1])
    c.px(25, 19, kr[1])
    c.px(29, 19, kr[1])
    # Teal Ward '3' Placard (x=31..39, y=17..25)
    c.rect(31, 17, 39, 25, te[2])
    # Crisp 5x7 white numeral '3' centered at x=33..37, y=18..24
    c.hline(33, 36, 18, cr[6])
    c.px(37, 19, cr[6])
    c.px(37, 20, cr[6])
    c.hline(34, 36, 21, cr[6])
    c.px(37, 22, cr[6])
    c.px(37, 23, cr[6])
    c.hline(33, 36, 24, cr[6])

    # --- Bay 3 (Right, x=42..59): → RADIOLOGY (放射線, Radiation Trefoil & Right Arrow) ---
    c.rect(42, 14, 59, 15, bl[2])  # faded radiology blue header
    # Yellow/Dark Radiation Hazard Badge (x=43..49, y=17..23)
    c.rect(43, 17, 49, 23, yl[4])
    c.box(43, 17, 49, 23, yl[1])
    c.px(45, 18, kr[1])
    c.px(47, 18, kr[1])
    c.px(46, 20, kr[0])
    c.px(44, 21, kr[1])
    c.px(48, 21, kr[1])
    c.px(46, 22, kr[1])
    # Bold Right Arrow '→' (x=52..57, y=18..22)
    c.hline(52, 57, 20, kr[1])
    c.px(56, 19, kr[1])
    c.px(55, 18, kr[1])
    c.px(56, 21, kr[1])
    c.px(55, 22, kr[1])

    # Diagonal fracture crack & rust drip across right radiology bay
    c.line(49, 14, 54, 25, kr[2])
    c.vline(51, 14, 18, ch[3])

    # Loose frayed electrical wire dangling under bottom-right corner (y=29..30)
    c.px(56, 29, kr[1])
    c.px(57, 30, kr[1])
    c.px(58, 30, rd[3])

    c.save("jp-j18-hosp-sign-dept")


# ---------------------------------------------------------------------------
# 9. jp-j18-hosp-sink-scrb (3x2 = 48x32, Class B)
# Rusted twin stainless surgical scrub sink with dripping gooseneck faucet
# and mossy dark drain.
# ---------------------------------------------------------------------------
def gen_hosp_sink_scrb() -> None:
    c = PixelCanvas(48, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    gl = P["glass"]
    ms = P["moss"]
    fl = P["foliage"]
    ch = P["cha"]
    br = P["brick"]
    sw = P["straw"]
    kr = P["kuro"]
    ap = P["asphalt"]

    # Ground contact shadow
    c.rect(4, 28, 44, 29, ap[0])
    c.hline(6, 43, 30, ap[0])

    # Under-sink tubular steel support legs, surgical knee-paddles & rusted P-trap (y=24..29)
    for lx in (5, 41):
        c.vline(lx, 24, 29, st[0])
        c.vline(lx + 1, 24, 29, st[4])
        c.px(lx + 1, 28, ch[3])
    # Back shadow legs
    c.vline(8, 24, 27, st[1])
    c.vline(39, 24, 27, st[1])
    # Two surgical knee-operated water paddle levers (x=13..15 & x=32..34, y=24..27)
    for px0 in (13, 32):
        c.vline(px0 + 1, 24, 25, st[2])
        c.rect(px0, 26, px0 + 2, 27, st[4])
        c.px(px0, 26, cw[4])
    # Central rusted drain manifold & P-trap pipe (x=20..27, y=24..28)
    c.hline(17, 30, 25, st[2])
    c.rect(22, 25, 25, 28, ch[2])
    c.vline(23, 25, 28, st[3])
    c.px(24, 28, ms[2])  # mossy drip on pipe

    # Raised Stainless Backsplash Ledge (x=4..43, y=5..10)
    c.box(4, 5, 43, 10, st[0])
    c.rect(5, 6, 42, 7, st[5])   # 3/4 top ledge of backsplash
    c.hline(5, 42, 8, cw[4])     # front lip
    c.rect(5, 9, 42, 10, st[3])  # vertical backsplash face
    c.rect(31, 8, 36, 10, ch[3])

    # Small dusty surgical soap dispenser mounted center-back (x=22..25, y=4..9)
    c.box(22, 4, 25, 9, st[1])
    c.rect(23, 5, 24, 7, cw[3])
    c.px(23, 8, sw[3])  # yellowed soap gauge

    # Twin Tall Gooseneck Surgical Faucets arching up to y=2!
    # Left faucet (dripping cyan water droplet!)
    c.vline(13, 3, 9, st[4])
    c.vline(14, 3, 9, st[1])
    c.hline(14, 16, 2, cw[5])
    c.hline(14, 16, 3, st[2])
    c.vline(17, 3, 5, st[4])
    c.px(17, 6, st[1])
    c.px(17, 8, gl[6])   # falling water droplet!
    c.px(17, 10, gl[5])

    # Right faucet (rusted dry)
    c.vline(32, 3, 9, st[4])
    c.vline(33, 3, 9, st[1])
    c.hline(33, 35, 2, cw[4])
    c.hline(33, 35, 3, st[2])
    c.vline(36, 3, 5, st[3])
    c.px(36, 6, ch[3])
    c.px(32, 8, ch[4])

    # Deep 3/4 Twin Scrub Sink Top Rim & Recessed Trough Basins (x=3..44, y=10..19)
    c.box(3, 10, 44, 24, st[0])
    c.rect(4, 10, 43, 19, st[4])
    c.hline(4, 43, 10, st[5])
    # Center stainless partition wall between twin basins
    c.rect(23, 11, 24, 18, st[4])

    # Left Recessed Scrub Basin (x=6..22, y=11..17) — stagnant drip puddle + mossy drain
    c.box(6, 11, 22, 17, st[1])
    c.rect(7, 11, 21, 13, st[2])   # inner back shaded stainless wall
    c.rect(7, 14, 21, 16, st[1])   # sunken basin floor
    # Rust & moss clinging to inner corner
    c.rect(7, 12, 9, 14, ms[2])
    c.px(10, 12, ch[3])
    # Pooled water ripple under dripping faucet + dark mossy drain
    c.rect(15, 14, 19, 16, gl[3])
    c.px(16, 15, gl[5])
    c.px(18, 15, gl[5])
    c.rect(12, 15, 13, 16, kr[0])  # dark drain
    c.px(11, 15, ms[2])
    c.px(14, 16, ms[1])

    # Right Recessed Scrub Basin (x=25..41, y=11..17) — heavily overgrown with moss & rust!
    c.box(25, 11, 41, 17, st[1])
    c.rect(26, 11, 40, 13, st[2])
    c.rect(26, 14, 40, 16, st[1])
    # Creeping dark green moss & rust scale choking the right drain
    c.rect(30, 13, 37, 16, ms[2])
    c.rect(31, 14, 35, 15, ms[3])
    c.px(32, 13, fl[3])
    c.px(36, 15, ms[1])
    c.rect(33, 15, 34, 16, kr[0])  # dark mossy drain hole
    c.rect(27, 12, 29, 14, ch[3])
    c.px(38, 12, br[3])

    # Crisp 1px bright front rim highlight (y=18) + bevel (y=19)
    c.hline(4, 43, 18, cw[4])
    c.hline(30, 37, 18, ch[5])
    c.hline(4, 43, 19, st[3])

    # Front Stainless Trough Apron (y=20..23) with rust streaks
    c.rect(4, 20, 43, 23, st[3])
    c.hline(4, 43, 20, st[4])
    c.hline(4, 43, 23, st[1])
    # Rust runs weeping down the front stainless apron
    c.vline(11, 20, 22, ch[3])
    c.vline(31, 19, 23, ch[3])
    c.px(32, 21, br[3])
    c.px(31, 23, ch[2])
    c.px(23, 21, ms[2])

    c.save("jp-j18-hosp-sink-scrb")


# ---------------------------------------------------------------------------
# 10. jp-j18-hosp-broken-t (3x2 = 48x32, Class C)
# Walkable ground decal of scattered yellowed medical records, broken glass
# vials and muddy footprints.
# ---------------------------------------------------------------------------
def gen_hosp_broken_t() -> None:
    c = PixelCanvas(48, 32)
    cr = P["cream"]
    sw = P["straw"]
    kn = P["kinari"]
    cn = P["concrete"]
    cw = P["coolwhite"]
    gl = P["glass"]
    rd = P["red"]
    bl = P["blue"]
    og = P["orange"]
    yl = P["yellow"]
    pk = P["pink"]
    sl = P["soil"]
    ea = P["earth"]
    st = P["steel"]

    # 1. Splayed open yellowed Japanese medical folder (karute) on left-center (x=5..22, y=8..19)
    # Soft aged-paper shadow outline (no #000000!)
    c.rect(5, 9, 21, 18, sw[1])
    c.rect(6, 8, 20, 17, sw[3])   # manila folder jacket
    c.vline(13, 8, 17, sw[2])     # center folder crease
    c.rect(20, 10, 21, 13, rd[3]) # red index tab sticking out on right
    # Left inner patient chart sheet (x=7..12, y=9..16)
    c.rect(7, 9, 12, 16, cr[5])
    c.hline(8, 11, 10, cn[3])
    c.hline(8, 11, 12, cn[3])
    c.hline(8, 10, 14, cn[3])
    c.px(11, 14, rd[3])           # tiny red hanko stamp
    # Right inner chart sheet (x=14..19, y=9..16)
    c.rect(14, 9, 19, 16, cr[6])
    c.hline(15, 18, 10, bl[3])    # blue clinical graph header
    c.hline(15, 18, 12, cn[3])
    c.hline(15, 17, 14, cn[3])

    # 2. Loose skewed medical record sheet at lower-center-right (x=21..34, y=16..25)
    c.rect(21, 17, 33, 25, cr[1])
    c.rect(22, 16, 33, 24, cr[4])
    c.rect(23, 17, 31, 22, cr[5])
    # Damp brown corner stain & faint chart grid lines
    c.rect(30, 21, 33, 24, sw[2])
    c.hline(24, 29, 18, cn[3])
    c.hline(24, 30, 20, cn[3])
    c.hline(24, 28, 22, cn[3])
    c.px(30, 18, rd[3])

    # 3. Small folded prescription / lab slip at bottom-left (x=7..15, y=21..27)
    c.rect(7, 22, 15, 27, cn[1])
    c.rect(8, 21, 14, 26, cw[4])
    c.hline(9, 13, 23, bl[3])
    c.hline(9, 12, 25, cn[3])

    # 4. Broken amber medicine bottle, chemical stain & shattered glass vial shards
    # Dried amber chemical puddle at upper-right (x=26..35, y=7..12)
    c.ellipse_fill(31, 10, 4, 2, sw[2])
    c.rect(29, 9, 33, 10, sl[2])
    # Tipped cracked amber glass vial (x=26..32, y=5..9)
    c.rect(27, 5, 31, 8, og[1])
    c.rect(28, 6, 31, 7, og[3])
    c.hline(28, 30, 6, yl[4])     # amber glass highlight
    c.rect(26, 6, 27, 7, st[4])   # silver crimp neck cap
    c.px(32, 7, og[2])            # jagged broken bottom edge
    # Spilled tiny pills around vial
    c.px(33, 12, cw[5])
    c.px(35, 11, pk[4])
    c.px(25, 11, cw[5])

    # Shattered clear-cyan glass test-tube shards (x=35..43, y=6..14 & x=16..20, y=22..26)
    # Upper-right broken tube collar & shards
    c.rect(36, 7, 40, 9, gl[3])
    c.hline(36, 39, 7, cw[5])
    c.px(40, 8, gl[5])
    for gx, gy, gc in [
        (42, 9, gl[5]), (43, 10, gl[3]), (41, 12, cw[5]), (42, 12, gl[4]),
        (37, 12, gl[5]), (38, 13, gl[3]), (17, 23, cw[5]), (18, 23, gl[4]),
        (16, 25, gl[4]), (19, 25, gl[3]),
    ]:
        c.px(gx, gy, gc)

    # 5. Muddy boot footprints tracking diagonally across floor & papers!
    # Print 1 (Top-Left: heel x=6..8, y=4..6 + sole x=9..13, y=3..6)
    c.rect(6, 4, 8, 6, sl[1])
    c.px(7, 5, ea[0])
    c.rect(10, 3, 13, 6, sl[1])
    c.hline(10, 12, 4, ea[0])
    c.px(14, 4, sl[2])

    # Print 2 (Center: muddy boot stomped right across the open karute folder! x=17..24, y=11..15)
    c.rect(17, 12, 19, 14, sl[1])  # muddy heel on paper
    c.rect(20, 11, 24, 14, sl[1])  # muddy lugged forefoot
    c.px(21, 12, ea[0])
    c.px(23, 13, ea[0])
    c.px(18, 15, sl[2])
    c.px(25, 13, sl[2])

    # Print 3 (Bottom-Right: x=35..44, y=20..26)
    c.rect(35, 21, 37, 24, sl[1])  # heel
    c.px(36, 22, ea[0])
    c.rect(39, 21, 43, 25, sl[1])  # forefoot tread
    c.px(40, 22, ea[1])
    c.px(42, 23, ea[0])
    c.px(44, 23, sl[1])
    # Tiny dried mud flecks trailing off
    c.px(33, 19, sl[2])
    c.px(38, 26, sl[2])
    c.px(45, 25, sl[2])

    c.save("jp-j18-hosp-broken-t")


# ---------------------------------------------------------------------------
# QA Sheet Builder (preview_4x.png) & Entrypoint
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j18-hosp-chart-rk", 3, 3, "A"),
    ("jp-j18-hosp-morgue-dr", 4, 3, "A"),
    ("jp-j18-hosp-privacy-s", 3, 3, "A"),
    ("jp-j18-hosp-dental-ch", 3, 3, "A"),
    ("jp-j18-hosp-incu-lab", 3, 2, "B"),
    ("jp-j18-hosp-bio-bin", 2, 2, "B"),
    ("jp-j18-hosp-phone-ab", 2, 3, "A"),
    ("jp-j18-hosp-sign-dept", 4, 2, "A"),
    ("jp-j18-hosp-sink-scrb", 3, 2, "B"),
    ("jp-j18-hosp-broken-t", 3, 2, "C"),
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
        "J18 Exit 8 & Abandoned Ruins - Batch j18_b04 Abandoned Hospital Morgue, Lab & Corridor Props (4x QA + 1x | fable-city.json)",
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
    gen_hosp_chart_rk()
    gen_hosp_morgue_dr()
    gen_hosp_privacy_s()
    gen_hosp_dental_ch()
    gen_hosp_incu_lab()
    gen_hosp_bio_bin()
    gen_hosp_phone_ab()
    gen_hosp_sign_dept()
    gen_hosp_sink_scrb()
    gen_hosp_broken_t()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
