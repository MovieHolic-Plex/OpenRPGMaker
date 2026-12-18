#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b07 (철도차량기지·화물역·광산·채석장 기물 10종)
Blank-slate 1-Pass Carbon Medium pixel-art generator locked 100% to fable-city.json.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_ramps() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, cols in data["ramps"].items():
        lst = [hex_to_rgba(c) for c in cols]
        ramps[name] = lst
        for rgba in lst:
            if rgba[:3] != (0, 0, 0):
                allowed.add(rgba[:3])
    return ramps, allowed


R, ALLOWED_RGB = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.1)
                ny = (y - cy) / max(ry, 0.1)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        sc = c or R["asphalt"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if self.get(x, y)[3] == 0:
                    self.set(x, y, sc)


def draw_rock_cluster(cv: Canvas, cx: int, cy: int, rw: int, rh: int, ramp: list[tuple[int, int, int, int]], hi_idx: int = 5, mid_idx: int = 3, lo_idx: int = 1) -> None:
    """Faceted 3/4 angular boulder/gravel chunk (top-left lit, bottom-right shaded)."""
    for dy in range(-rh, rh + 1):
        for dx in range(-rw, rw + 1):
            # Octagonal faceted cut instead of smooth circle
            if abs(dx) * rh + abs(dy) * rw <= rw * rh + max(rw, rh) // 2:
                if dx + dy < -max(1, (rw + rh) // 3):
                    col = ramp[hi_idx]
                elif dx + dy <= max(0, (rw + rh) // 4):
                    col = ramp[mid_idx]
                else:
                    col = ramp[lo_idx]
                cv.set(cx + dx, cy + dy, col)


# ==============================================================================
# 1. mo2k-c18-rail-buffer-stp (2x2 = 32x32, Form-Class C)
# Heavy weathered steel railway track end buffer-stop with red/white warning
# stripes and twin round bumpers
# ==============================================================================
def gen_rail_buffer_stp() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    rd = R["red"]
    wh = R["white"]
    wd = R["darkwood"]
    sn = R["stone"]
    ch = R["cha"]
    asph = R["asphalt"]

    # Crushed ballast stones under track end
    ballast_pts = [
        (4, 21, 1), (5, 22, 2), (11, 21, 2), (14, 22, 3), (17, 21, 2), (20, 22, 1), (27, 22, 2),
        (3, 27, 1), (11, 28, 2), (15, 28, 3), (18, 29, 1), (20, 28, 2), (28, 28, 1),
        (5, 8, 2), (11, 7, 1), (20, 7, 2), (26, 8, 1),
    ]
    for bx, by, bi in ballast_pts:
        cv.rect(bx, by, bx + 1, by + 1, sn[bi])
        cv.set(bx, by, sn[min(5, bi + 2)])

    # Ground contact shadow (bottom-right bias)
    cv.rect(4, 28, 29, 30, asph[0])
    cv.rect(6, 20, 27, 22, asph[0])

    # Rear railway sleeper (y=6..9) & Front railway sleeper (y=24..27)
    for sy in (6, 24):
        cv.rect(3, sy, 28, sy + 3, wd[1])
        cv.hline(4, 27, sy, wd[4])       # 3/4 sleeper top lit edge
        cv.hline(4, 27, sy + 1, wd[3])   # sleeper top face
        cv.hline(4, 27, sy + 2, wd[2])   # sleeper front face
        cv.hline(3, 28, sy + 3, wd[0])   # sleeper bottom shadow
        # Wood grain cracks
        for gx in (5, 13, 17, 26):
            cv.set(gx, sy + 1, wd[2])

    # Parallel heavy steel rails (x=6..9 left, x=22..25 right, y=4..30)
    for rx in (6, 22):
        cv.rect(rx, 4, rx + 3, 30, st[1])
        cv.vline(rx + 1, 4, 29, st[5])   # gleaming machined rail crown
        cv.vline(rx + 2, 4, 29, st[4])
        cv.vline(rx, 4, 30, st[2])
        # Tie plates & rail spikes on sleepers
        for sy in (6, 24):
            cv.rect(rx - 1, sy + 1, rx + 4, sy + 2, st[2])
            cv.set(rx - 1, sy + 1, st[4])
            cv.set(rx + 4, sy + 2, ku[1])
            cv.vline(rx + 1, sy, sy + 3, st[5])
            cv.vline(rx + 2, sy, sy + 3, st[4])

    # Rear tension steel struts rising from rear rail anchors (y=5..12)
    for rx in (7, 23):
        cv.rect(rx - 1, 4, rx + 2, 6, st[2])
        cv.set(rx, 4, ch[3])
        cv.line(rx, 5, rx, 12, st[2])
        cv.line(rx + 1, 5, rx + 1, 12, st[3])
        cv.line(rx - 1, 6, rx - 1, 12, ku[1])

    # Rear horizontal steel cross-brace & central X-gusset behind beam (Class C open frame)
    cv.hline(9, 22, 9, st[1])
    cv.hline(9, 22, 10, st[2])
    cv.line(9, 19, 22, 25, st[2])
    cv.line(22, 19, 9, 25, st[2])
    cv.line(9, 20, 22, 26, ku[1])
    cv.line(22, 20, 9, 26, ku[1])
    cv.rect(14, 21, 17, 23, st[3])
    cv.set(15, 22, ch[3])

    # Front diagonal compression A-frame legs descending to front rail shoes (y=18..28)
    for lx, shoe_x in ((7, 6), (23, 22)):
        # Angled heavy I-beam leg
        for dy in range(0, 9):
            yy = 19 + dy
            cv.set(lx - 1, yy, ku[1])
            cv.set(lx, yy, st[4])
            cv.set(lx + 1, yy, st[3])
            cv.set(lx + 2, yy, st[1])
        # Rust patch on leg
        cv.set(lx + 1, 21, ch[3])
        cv.set(lx, 22, ch[4])
        # Heavy bolted rail-clamp shoe at bottom (y=25..28)
        cv.rect(shoe_x - 1, 25, shoe_x + 4, 28, st[2])
        cv.hline(shoe_x, shoe_x + 3, 25, st[4])
        cv.set(shoe_x, 27, ku[0])
        cv.set(shoe_x + 3, 27, ku[0])

    # Main Horizontal Buffer Stop Cross-Beam (x=2..29, y=10..17)
    # 3/4 Top Flange (3px deep: y=10..12) + 1px lip (y=13) + front plate (y=14..17)
    cv.rect(2, 10, 29, 17, ku[1])
    # Warning stripe pattern across x=3..28 (4px wide alternating red / white blocks)
    for x in range(3, 29):
        block = ((x - 3) // 4) % 2
        is_red = (block == 0)
        # Top face of I-beam (weathered steel flange + stripe wraparound at front)
        cv.set(x, 10, st[3])
        cv.set(x, 11, st[4] if x % 3 else ch[4])
        cv.set(x, 12, rd[4] if is_red else wh[5])
        # 1px front top bevel
        cv.set(x, 13, rd[5] if is_red else wh[6])
        # Vertical warning plate (y=14..17)
        cv.set(x, 14, rd[3] if is_red else wh[4])
        cv.set(x, 15, rd[3] if is_red else wh[4])
        cv.set(x, 16, rd[2] if is_red else wh[3])
        cv.set(x, 17, ku[0])
    # Weathered rust chips & rivet bolts on cross-beam
    for rx in (4, 15, 16, 27):
        cv.set(rx, 14, ch[3])
        cv.set(rx, 16, ch[2])
    for bx in range(4, 29, 4):
        cv.set(bx, 11, ku[1])
    # Center red rectangular warning lamp box on top of beam (x=14..17, y=9..12)
    cv.rect(14, 9, 17, 12, ku[0])
    cv.rect(15, 10, 16, 11, rd[4])
    cv.set(15, 10, rd[5])

    # Twin Protruding Round Steel Hydraulic Bumpers (left cx=8, right cx=23, cy=19)
    for bcx in (8, 23):
        # Heavy cylindrical hydraulic plunger stalk emerging from beam
        cv.rect(bcx - 2, 14, bcx + 2, 17, ku[0])
        cv.rect(bcx - 1, 14, bcx + 1, 16, st[3])
        cv.set(bcx - 1, 14, st[5])
        # Round convex steel bumper disc (7x7 protruding forward at cy=19)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d2 = dx * dx + dy * dy
                if d2 <= 10:
                    px, py = bcx + dx, 19 + dy
                    if d2 >= 7:
                        col = ku[0]
                    elif d2 <= 1:
                        col = ku[2]  # dark greased impact center
                    elif dx + dy < -1:
                        col = st[6]  # top-left machined gleam
                    elif dx + dy <= 1:
                        col = st[4]
                    else:
                        col = st[2]
                    cv.set(px, py, col)
        cv.set(bcx - 1, 18, st[6])
        cv.set(bcx, 19, ku[1])

    return cv.img


# ==============================================================================
# 2. mo2k-c18-rail-signal-mast (1x4 = 16x64, Form-Class C)
# Slender railway steel mast mounting a black hooded 3-aspect red/amber/green
# signal head, ladder rungs, and relay cabinet
# ==============================================================================
def gen_rail_signal_mast() -> Image.Image:
    cv = Canvas(16, 64)
    st = R["steel"]
    ku = R["kuro"]
    cw = R["coolwhite"]
    co = R["concrete"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    gr = R["green"]
    tl = R["teal"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground contact shadow (bottom-right)
    cv.rect(4, 60, 14, 62, asph[0])
    cv.rect(6, 61, 15, 63, asph[0])

    # Concrete foundation pedestal (x=3..12, y=56..61)
    cv.rect(3, 56, 12, 61, co[1])
    cv.rect(4, 56, 11, 58, co[4])      # 3/4 concrete top face (3px)
    cv.hline(4, 11, 56, co[5])
    cv.hline(4, 11, 58, co[6])         # front top bevel
    cv.rect(4, 59, 11, 60, co[2])      # concrete front face
    cv.set(4, 57, ku[1])               # anchor bolts
    cv.set(11, 57, ku[1])

    # Slender galvanized steel signal mast (x=6..9, y=4..57)
    for y in range(4, 58):
        cv.set(6, y, st[1])
        cv.set(7, y, st[5])
        cv.set(8, y, st[3])
        cv.set(9, y, st[1])
    # Mast base flange plate
    cv.rect(5, 55, 10, 57, st[2])
    cv.hline(6, 9, 55, st[4])

    # Maintenance steel ladder on left side of mast (x=2..5, y=8..44)
    cv.vline(2, 9, 44, st[1])
    cv.vline(3, 8, 44, st[3])
    for ry in range(10, 44, 4):
        cv.hline(3, 6, ry, st[4])
        cv.hline(3, 6, ry + 1, ku[1])

    # Black armored signal power cable snaking down right side (x=10, y=26..44)
    for cy in range(26, 45):
        cv.set(10, cy, ku[1] if cy % 3 else st[3])

    # Trackside Electrical Relay Cabinet (x=3..12, y=43..54)
    cv.rect(3, 43, 12, 54, st[1])
    # 3/4 sloped galvanized top cap (y=43..45)
    cv.rect(4, 43, 11, 44, cw[4])
    cv.hline(4, 11, 43, cw[5])
    cv.hline(3, 12, 45, st[5])         # overhanging rain lip
    cv.hline(4, 11, 46, ku[1])         # eave shadow
    # Front cabinet door (y=47..53)
    cv.rect(4, 47, 11, 53, cw[2])
    cv.vline(4, 47, 53, cw[3])
    cv.vline(10, 50, 51, st[5])        # door latch handle
    # High-voltage yellow hazard diamond decal
    cv.rect(6, 48, 8, 50, yl[3])
    cv.set(7, 48, yl[5])
    cv.set(7, 49, rd[3])
    # Louver vents at bottom of door
    cv.hline(5, 9, 52, st[2])

    # Cantilevered upper service platform cage & yellow toe-board (x=2..13, y=25..28)
    cv.hline(3, 12, 24, st[3])         # top safety rail hoop
    cv.vline(2, 24, 27, st[2])
    cv.vline(13, 24, 27, st[2])
    cv.rect(2, 26, 13, 27, yl[3])      # safety-yellow platform toe-kick
    cv.hline(3, 12, 26, yl[4])
    cv.hline(3, 12, 28, ku[1])         # grating underside shadow
    for gx in (4, 6, 8, 10, 12):
        cv.set(gx, 27, ku[1])          # yellow/black hazard ticks

    # Black Hooded 3-Aspect Railway Signal Head (x=3..12, y=2..23)
    # 3/4 top cap (y=2..3) + matte charcoal backboard with crisp white sight border
    cv.rect(4, 2, 11, 3, ku[3])
    cv.hline(4, 11, 2, st[3])
    cv.rect(3, 4, 12, 23, wh[4])       # white railway target border
    cv.rect(4, 3, 11, 23, wh[5])
    cv.rect(4, 4, 11, 22, ku[0])       # matte pitch-charcoal signal face

    # Helper for hooded signal aspect
    def draw_aspect(top_y: int, dark_c, mid_c, bright_c, core_c) -> None:
        # Projecting black sun-hood visor arching over top
        cv.hline(5, 10, top_y, ku[3])
        cv.hline(5, 10, top_y + 1, ku[0])
        cv.set(5, top_y + 2, ku[0])
        cv.set(10, top_y + 2, ku[0])
        # Glowing circular lens (4x3 core inside bezel)
        cv.rect(6, top_y + 1, 9, top_y + 4, dark_c)
        cv.rect(6, top_y + 2, 9, top_y + 3, mid_c)
        cv.rect(7, top_y + 2, 8, top_y + 3, bright_c)
        cv.set(7, top_y + 2, core_c)

    # Top: Red Stop | Mid: Amber Caution | Bottom: Emerald Clear
    draw_aspect(5, rd[1], rd[3], rd[4], rd[5])
    draw_aspect(11, og[1], og[3], yl[4], yl[5])
    draw_aspect(17, gr[1], gr[3], gr[4], tl[5])

    # Number plate 'S-7' below signal head (x=5..10, y=23..24)
    cv.rect(5, 22, 10, 24, wh[5])
    cv.set(6, 23, ku[0])
    cv.set(8, 23, ku[0])
    cv.set(9, 23, rd[3])

    return cv.img


# ==============================================================================
# 3. mo2k-c18-rail-switch-lev (2x2 = 32x32, Form-Class C)
# Classic yellow-and-black weighted cast-iron railway yard manual track switch
# throw-lever beside steel rail sleepers
# ==============================================================================
def gen_rail_switch_lev() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    wh = R["white"]
    wd = R["darkwood"]
    sn = R["stone"]
    pv = R["pavement"]
    ch = R["cha"]
    asph = R["asphalt"]

    # Crushed quarry stone ballast bed along left track edge & under switch ties
    for y in range(3, 30):
        for x in range(1, 13):
            if (x * 7 + y * 11) % 5 != 0:
                idx = 1 + ((x * 3 + y * 5) % 3)
                cv.set(x, y, pv[idx] if (x + y) % 2 == 0 else sn[idx])
    for bx, by in ((3, 6), (9, 10), (2, 15), (10, 27), (15, 28), (22, 28)):
        cv.rect(bx, by, bx + 1, by + 1, sn[4])
        cv.set(bx, by, sn[5])

    # Bottom-right contact shadow under extended headblock sleepers & weighted lever
    cv.rect(3, 28, 29, 29, asph[0])
    cv.rect(14, 26, 30, 29, asph[0])

    # Regular short sleepers on left (y=5..7, y=11..13)
    for sy in (5, 11):
        cv.rect(1, sy, 12, sy + 2, wd[2])
        cv.hline(1, 12, sy, wd[4])
        cv.hline(1, 12, sy + 2, wd[0])

    # Two long extended switch headblock timber sleepers spanning to right (y=17..20, y=24..27)
    for sy in (17, 24):
        cv.rect(1, sy, 28, sy + 3, wd[1])
        cv.hline(2, 27, sy, wd[4])      # 3/4 lit top edge
        cv.hline(2, 27, sy + 1, wd[3])  # timber top surface
        cv.hline(2, 27, sy + 2, wd[2])  # vertical front
        cv.hline(1, 28, sy + 3, wd[0])
        for gx in (6, 13, 20, 25):
            cv.set(gx, sy + 1, wd[2])

    # Steel switch connecting / throw rods between rail points and switch stand (y=15, y=21..22)
    for ry in (15, 21):
        cv.hline(6, 17, ry, st[4])
        cv.hline(6, 17, ry + 1, ku[1])
        cv.set(11, ry, ch[3])          # greased clevis pin

    # Main Steel Stock Rail (x=3..5) & Tapered Switch Point Rail (x=8..10) on left (y=2..29)
    for y in range(2, 30):
        # Main stock rail
        cv.set(3, y, st[1])
        cv.set(4, y, st[5])
        cv.set(5, y, st[3])
        # Movable switch point blade (slightly angled / tapered toward top)
        px = 8 if y < 14 else 9
        cv.set(px, y, ku[1])
        cv.set(px + 1, y, st[6] if y % 4 else st[5])
        if y >= 10:
            cv.set(px + 2, y, st[2])
    # Slide baseplates & rail clips on sleepers
    for sy in (5, 11, 17, 24):
        cv.rect(2, sy + 1, 11, sy + 2, st[2])
        cv.set(4, sy + 1, st[5])
        cv.set(9, sy + 1, st[5])

    # Heavy Bolted Cast-Iron Switch Stand Gear Housing (x=14..24, y=16..26)
    cv.rect(14, 18, 24, 26, ku[1])
    cv.rect(15, 16, 23, 19, ku[3])      # 3/4 top housing cover
    cv.hline(15, 23, 16, st[3])
    cv.hline(15, 23, 19, ku[0])         # front lip shadow
    cv.rect(15, 20, 23, 25, ku[2])      # cast-iron front housing
    # Corner hold-down bolts onto timber headblocks
    for bx, by in ((14, 18), (24, 18), (14, 25), (24, 25)):
        cv.set(bx, by, st[4])
    # Yellow grease cap & direction arrow plate
    cv.set(19, 17, yl[4])
    cv.hline(17, 21, 22, st[3])

    # Rotating Vertical Switch Target Spindle & High-Vis Red/White Vane (x=13..18, y=4..16)
    cv.vline(16, 4, 16, st[2])
    cv.vline(15, 4, 16, st[4])
    # Switch target chevron flag (x=12..18, y=5..10)
    cv.rect(12, 5, 18, 10, ku[0])
    cv.rect(13, 6, 17, 9, wh[5])
    cv.rect(14, 6, 16, 9, rd[3])
    cv.set(15, 7, rd[5])
    cv.set(13, 6, wh[6])
    cv.set(17, 6, wh[6])

    # Classic Weighted Cast-Iron Throw-Lever ("Cheese-Weight" Tumbler, x=19..30, y=7..22)
    # Curved cast-iron throw arm rising from pivot (19, 21) up-right to counterweight (26, 14)
    arm_pts = [(19, 21), (20, 20), (21, 19), (22, 18), (23, 17), (24, 16)]
    for ax, ay in arm_pts:
        cv.rect(ax, ay - 1, ax + 1, ay + 1, ku[1])
        cv.set(ax, ay - 1, yl[3])
        cv.set(ax, ay, st[3])

    # Heavy Rounded Tumbler Counterweight Ball (cx=26, cy=14, r=4)
    # Top-left half painted vivid safety yellow, bottom-right half painted matte charcoal-black!
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            d2 = dx * dx + dy * dy
            if d2 <= 17:
                px, py = 26 + dx, 14 + dy
                if d2 >= 13:
                    col = ku[0]
                elif dx + dy <= 0:
                    # Vivid safety-yellow upper half
                    if dx + dy <= -3:
                        col = yl[5]
                    elif dx + dy <= -1:
                        col = yl[4]
                    else:
                        col = yl[3]
                else:
                    # Matte black lower half
                    col = ku[2] if (dx == -1 or dy == -1) else ku[1]
                cv.set(px, py, col)

    # Upright manual hand-grip throw handle & latch loop (x=21..24, y=6..11)
    cv.line(24, 11, 22, 7, st[4])
    cv.line(25, 11, 23, 7, ku[1])
    cv.rect(21, 6, 23, 7, rd[3])        # red grip knob
    cv.set(21, 6, rd[5])

    return cv.img


# ==============================================================================
# 4. mo2k-c18-mine-ore-cart (2x2 = 32x32, Form-Class A)
# Rugged rusted-steel narrow-gauge tunnel excavation rail tipper cart brimming
# with crushed grey granite boulders and gravel
# ==============================================================================
def gen_mine_ore_cart() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    ib = R["ibushi"]
    ch = R["cha"]
    br = R["brick"]
    sn = R["stone"]
    co = R["concrete"]
    wd = R["wood"]
    yl = R["yellow"]
    asph = R["asphalt"]

    # Ground contact shadow
    cv.rect(3, 28, 29, 30, asph[0])

    # Narrow-gauge mine track sleepers & twin steel rails (y=24..29)
    for tx in (3, 10, 18, 25):
        cv.rect(tx, 24, tx + 3, 29, wd[1])
        cv.hline(tx, tx + 3, 24, wd[4])
        cv.rect(tx + 1, 25, tx + 2, 28, wd[2])
    # Rear narrow-gauge rail (y=24..25) & Front rail (y=28..29)
    cv.hline(1, 30, 24, st[4])
    cv.hline(1, 30, 25, ku[1])
    cv.hline(1, 30, 28, st[5])
    cv.hline(1, 30, 29, st[1])

    # Heavy rusted channel-steel undercarriage frame & coupler hitches (x=1..30, y=21..25)
    cv.rect(5, 21, 26, 25, ku[1])
    cv.hline(5, 26, 22, ch[2])
    cv.hline(5, 26, 23, st[2])
    # Left & right coupler hitch pins + chain links
    cv.rect(1, 22, 4, 24, st[2])
    cv.set(2, 22, st[4])
    cv.set(1, 23, ku[0])
    cv.rect(27, 22, 30, 24, st[2])
    cv.set(28, 22, st[4])
    cv.set(30, 23, ch[3])

    # Twin Heavy Flanged Cast-Iron Rail Wheels (front pair x=7..12 & x=19..24, y=23..29)
    for wx in (7, 19):
        # Wheel disc
        for dy in range(0, 7):
            for dx in range(0, 6):
                cx_d = dx - 2.5
                cy_d = dy - 3.0
                d2 = cx_d * cx_d + cy_d * cy_d
                if d2 <= 9.5:
                    px, py = wx + dx, 23 + dy
                    if d2 >= 6.0:
                        col = st[5] if (dx + dy < 5) else st[2]  # gleaming flanged steel tread
                    elif d2 <= 1.2:
                        col = ch[4]  # greased rusted axle cap
                    else:
                        col = ku[1] if (dx + dy) % 2 else ib[2]
                    cv.set(px, py, col)
        cv.set(wx + 2, 26, ch[5])

    # Class A Riveted Rusted-Steel Tipper Tub (x=4..27, y=5..21)
    # STRICTLY VERTICAL left/right outer walls (x=4 and x=27) — zero trapezoid!
    cv.rect(4, 6, 27, 21, ku[0])

    # Deep 3/4 Top Rim Plane (y=6..12, 7px deep rim + heaped granite up to y=2 => 10px 3/4 top!)
    cv.rect(4, 6, 27, 12, st[2])
    cv.hline(5, 26, 6, st[4])           # back rim top highlight
    cv.vline(4, 6, 12, st[3])           # left rim top
    cv.vline(27, 6, 12, st[1])          # right rim top
    # Dark interior ore trough
    cv.rect(6, 7, 25, 11, ku[1])

    # Brimming Heap of Angular Crushed Grey Granite Boulders & Gravel (y=2..11)
    boulders = [
        (9, 7, 3, 2, sn, 5, 3, 1),
        (15, 6, 4, 3, co, 5, 3, 1),
        (21, 7, 3, 2, ib, 6, 4, 2),
        (12, 5, 3, 2, sn, 6, 4, 2),
        (18, 5, 3, 2, sn, 5, 3, 1),
        (8, 9, 2, 2, ib, 5, 3, 1),
        (14, 9, 3, 2, sn, 6, 4, 2),
        (20, 9, 3, 2, co, 5, 3, 2),
        (24, 9, 2, 2, sn, 4, 2, 1),
    ]
    for bx, by, bw, bh, ramp, hi, mid, lo in boulders:
        draw_rock_cluster(cv, bx, by, bw, bh, ramp, hi, mid, lo)
    # Crisp dark crevices between boulders & bright quartz glints
    for qx, qy in ((11, 4), (15, 4), (13, 8), (19, 8)):
        cv.set(qx, qy, co[6])
    for cx_p, cy_p in ((11, 7), (17, 7), (16, 10), (22, 8)):
        cv.set(cx_p, cy_p, ku[1])

    # 1px Front Rolled Steel Rim Lip (y=12) + 1px Under-Rim Eave Shadow (y=13)
    for x in range(4, 28):
        cv.set(x, 12, ch[5] if x in (8, 9, 19, 20) else st[5])
        cv.set(x, 13, ku[0])

    # Vertical Front Tub Wall (y=14..21, x=4..27) — gritty dark steel + rust patina
    for y in range(14, 22):
        for x in range(5, 27):
            base = ib[3] if y < 18 else ib[2]
            if x > 22:
                base = st[1]
            cv.set(x, y, base)
    cv.vline(4, 13, 21, ku[0])
    cv.vline(5, 14, 20, st[3])
    cv.vline(27, 13, 21, ku[0])
    cv.hline(4, 27, 21, ku[0])

    # Oxidized rust streaks & patches on weathered steel tub
    rust_patches = [
        (7, 14, ch[4]), (8, 14, ch[3]), (7, 15, ch[3]), (8, 16, br[2]),
        (13, 14, ch[3]), (13, 15, ch[2]), (18, 18, ch[3]), (19, 19, ch[2]), (20, 20, br[2]),
        (24, 15, ch[3]), (24, 16, ch[2]), (6, 19, ch[2]), (7, 20, ch[2]),
    ]
    for rx, ry, rc in rust_patches:
        cv.set(rx, ry, rc)

    # Vertical riveted reinforcement straps (x=10, 16, 21)
    for sx in (10, 16, 21):
        cv.vline(sx, 14, 20, st[3])
        cv.vline(sx + 1, 14, 20, ku[1])
        for ry in (15, 17, 19):
            cv.set(sx, ry, st[4])

    # Side tipping trunnion pivot brackets (x=2..3 and x=28..29, y=14..19)
    cv.rect(2, 15, 3, 19, st[2])
    cv.set(2, 15, st[4])
    cv.set(3, 17, ch[4])
    cv.rect(28, 15, 29, 19, st[1])
    cv.set(28, 15, st[3])
    cv.set(28, 17, ch[3])

    # Faded yellow stencil number '7' on right panel (x=23..25, y=15..18)
    cv.hline(23, 25, 15, yl[4])
    cv.set(25, 16, yl[3])
    cv.set(24, 17, yl[3])
    cv.set(24, 18, yl[2])

    return cv.img


# ==============================================================================
# 5. mo2k-c18-hopper-chute-gr (3x3 = 48x48, Form-Class A)
# Elevated weathered steel quarry gravel-loading funnel hopper on braced H-beam
# legs pouring a neat pyramid of pale crushed stone
# ==============================================================================
def gen_hopper_chute_gr() -> Image.Image:
    cv = Canvas(48, 48)
    st = R["steel"]
    ku = R["kuro"]
    tl = R["tile"]
    sn = R["stone"]
    co = R["concrete"]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground contact shadow under legs & crushed-stone pyramid
    cv.rect(6, 44, 44, 46, asph[0])
    cv.ellipse_fill(25, 44, 14, 2.5, asph[0])

    # Rear H-beam support legs (3/4 depth offset: x=11..13 & x=34..36, y=21..40, darker tone)
    for rx in (11, 34):
        cv.rect(rx, 21, rx + 2, 39, ku[1])
        cv.vline(rx + 1, 22, 38, st[1])
        # Rear concrete footing pad (y=38..40)
        cv.rect(rx - 1, 38, rx + 3, 40, co[1])
        cv.hline(rx - 1, rx + 3, 38, co[3])

    # Rear steel cross-bracing between legs
    cv.line(10, 25, 37, 37, st[1])
    cv.line(37, 25, 10, 37, st[1])

    # Discharged Pale Crushed-Stone Pyramid on Quarry Floor (x=12..36, y=35..45)
    for py_row in range(35, 46):
        t = (py_row - 35) / 10.0
        half_w = int(2 + t * 11.5)
        cx = 24
        for x in range(cx - half_w, cx + half_w + 1):
            # Left slope sunlit pale limestone, right slope shaded cool stone
            rel = x - cx
            h_hash = (x * 7 + py_row * 13) % 5
            if rel < -2:
                col = cr[5] if h_hash == 0 else (co[6] if h_hash < 3 else sn[5])
            elif rel <= 2:
                col = co[5] if h_hash < 2 else sn[4]
            else:
                col = sn[3] if h_hash < 2 else (sn[2] if h_hash < 4 else co[2])
            cv.set(x, py_row, col)
    # Faceted gravel clumps on pyramid surface
    pile_chunks = [
        (21, 38, 2, 1, co, 6, 5, 3),
        (25, 39, 2, 1, sn, 5, 3, 2),
        (18, 41, 3, 1, co, 6, 5, 4),
        (23, 42, 3, 2, sn, 6, 4, 2),
        (29, 42, 3, 1, sn, 4, 3, 1),
        (16, 43, 2, 1, cr, 5, 4, 3),
        (26, 44, 3, 1, sn, 4, 2, 1),
    ]
    for bx, by, bw, bh, ramp, hi, mid, lo in pile_chunks:
        draw_rock_cluster(cv, bx, by, bw, bh, ramp, hi, mid, lo)
    cv.hline(13, 35, 45, sn[1])

    # Active Stream of Pale Gravel Pouring from Chute Mouth (x=22..25, y=32..36)
    for gy in range(32, 37):
        cv.set(22 + (gy % 2), gy, co[6])
        cv.set(23, gy, cr[4] if gy % 2 else sn[5])
        cv.set(24, gy, sn[4])
        if gy % 2 == 0:
            cv.set(25, gy, sn[3])
    # Dust / stray pebbles
    cv.set(20, 35, co[5])
    cv.set(27, 36, sn[4])

    # Lower Pyramidal Funnel Hopper Chute & Clamshell Gate (x=11..36, y=22..32)
    for dy in range(0, 8):
        yy = 22 + dy
        inset = int(dy * 1.1)
        lx = 10 + inset
        rx = 37 - inset
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = ku[0]
            elif x < lx + 4:
                col = tl[4]
            elif x < 24:
                col = tl[3]
            elif x < rx - 3:
                col = tl[2]
            else:
                col = tl[1]
            cv.set(x, yy, col)
        # Riveted diagonal seam lines & rust
        cv.set(lx + 1, yy, st[4])
        cv.set(24, yy, ku[1])
        if dy in (2, 5):
            cv.set(23, yy, ch[3])
    # Bottom square clamshell discharge gate box (x=19..28, y=29..32)
    cv.rect(19, 29, 28, 32, ku[1])
    cv.hline(20, 27, 29, st[3])
    cv.rect(20, 30, 27, 31, st[2])
    # Crimson gate control handwheel & lever arm on right (x=29..33, y=28..32)
    cv.hline(28, 30, 30, st[3])
    cv.rect(30, 28, 33, 32, rd[2])
    cv.set(31, 28, rd[5])
    cv.set(32, 29, rd[4])
    cv.set(31, 30, ku[0])

    # Front Heavy Braced H-Beam Columns (x=6..10 left, x=37..41 right, y=22..44)
    # Diagonal steel cross-struts to mid-column
    cv.line(10, 28, 19, 29, st[3])
    cv.line(37, 28, 28, 29, st[2])
    cv.line(10, 34, 17, 26, st[3])
    cv.line(37, 34, 30, 26, st[2])

    for fx in (6, 37):
        # H-beam vertical flanges & web
        for y in range(22, 43):
            cv.set(fx, y, ku[0])
            cv.set(fx + 1, y, st[5])     # left lit flange
            cv.set(fx + 2, y, st[2])     # recessed H-web
            cv.set(fx + 3, y, st[4])     # right flange
            cv.set(fx + 4, y, ku[0])
        # Safety-yellow lower column collision guard sleeve (y=38..42)
        for y in range(38, 43):
            stripe = ((y - 38) % 2 == 0)
            cv.set(fx + 1, y, yl[4] if stripe else ku[1])
            cv.set(fx + 2, y, yl[3] if stripe else ku[1])
            cv.set(fx + 3, y, yl[2] if stripe else ku[0])
        # Concrete pier footing (y=43..45)
        cv.rect(fx - 1, 43, fx + 5, 45, co[2])
        cv.hline(fx, fx + 4, 43, co[5])
        cv.hline(fx - 1, fx + 5, 45, co[0])

    # Left-side steel maintenance ladder ascending hopper (x=3..5, y=5..37)
    cv.vline(3, 5, 37, st[2])
    cv.vline(5, 5, 22, st[3])
    for ry in range(7, 37, 4):
        cv.hline(3, 5, ry, st[4])
        cv.set(4, ry + 1, ku[1])

    # ==========================================================================
    # Class A Upper Rectangular Hopper Bin (x=6..41, y=2..21)
    # STRICTLY VERTICAL outer walls x=6 and x=41 + 9px deep 3/4 Top Opening!
    # ==========================================================================
    cv.rect(6, 2, 41, 21, ku[0])

    # 3/4 Rectangular Top Collar & Brimming Crushed-Stone Load (y=2..10, 9px deep!)
    cv.rect(6, 2, 41, 10, st[3])
    cv.hline(7, 40, 2, st[5])           # rear top flange highlight
    cv.vline(7, 2, 10, st[4])           # left top flange
    cv.vline(40, 2, 10, st[2])          # right top flange
    # Corner gusset plates with rivets
    for gx, gy in ((7, 3), (39, 3), (7, 9), (39, 9)):
        cv.rect(gx, gy, gx + 1, gy, st[4])
        cv.set(gx, gy, ku[1])

    # Recessed hopper throat + heaped pale crushed quarry gravel inside (x=8..39, y=3..9)
    cv.rect(8, 3, 39, 9, ku[1])
    for y in range(4, 10):
        for x in range(9, 39):
            v = (x * 5 + y * 9) % 6
            if x < 24:
                col = co[6] if v == 0 else (cr[4] if v < 3 else sn[5])
            else:
                col = co[5] if v == 0 else (sn[4] if v < 4 else sn[3])
            cv.set(x, y, col)
    # Mound crests rising to y=2..3 near center
    draw_rock_cluster(cv, 17, 5, 4, 2, co, 6, 5, 3)
    draw_rock_cluster(cv, 25, 4, 5, 2, cr, 5, 4, 2)
    draw_rock_cluster(cv, 32, 6, 4, 2, sn, 6, 4, 2)

    # 1px Bright Front Rim Lip (y=10) + 1px Eave Shadow (y=11)
    cv.hline(6, 41, 10, st[5])
    cv.hline(7, 30, 10, st[6])
    cv.hline(6, 41, 11, ku[0])

    # Vertical Front Bin Wall (y=12..21, x=6..41) — weathered slate-blue steel + quarry dust
    for y in range(12, 21):
        for x in range(7, 41):
            if x < 16:
                c = tl[4] if y < 16 else tl[3]
            elif x < 33:
                c = tl[3] if y < 17 else tl[2]
            else:
                c = tl[2] if y < 16 else tl[1]
            cv.set(x, y, c)
    # Bottom flange & hazard yellow/black stripe bar (y=19..21)
    for x in range(7, 41):
        stripe = ((x // 3) % 2 == 0)
        cv.set(x, 19, yl[4] if stripe else ku[1])
        cv.set(x, 20, yl[3] if stripe else ku[0])
    cv.hline(6, 41, 21, ku[0])

    # 4 Vertical I-beam stiffener ribs across front wall (x=13, 20, 27, 34)
    for sx in (13, 20, 27, 34):
        cv.vline(sx, 12, 18, st[4])
        cv.vline(sx + 1, 12, 18, tl[1])
        cv.set(sx, 13, st[5])
        cv.set(sx, 17, st[5])

    # Quarry limestone dust streaks & rust patina
    for dx, dy in ((9, 13), (10, 14), (23, 12), (24, 13), (30, 14)):
        cv.set(dx, dy, sn[4])
    for rx, ry in ((14, 15), (14, 16), (28, 14), (28, 15), (35, 16), (35, 17)):
        cv.set(rx, ry, ch[3])

    # White/black quarry bin stencil placard 'H-2' (x=22..25, y=14..17)
    cv.rect(22, 14, 25, 17, ku[1])
    cv.vline(22, 14, 17, co[6])
    cv.vline(24, 14, 17, co[6])
    cv.set(23, 15, co[6])

    return cv.img


# ==============================================================================
# 6. mo2k-c18-conveyor-bulk (4x2 = 64x32, Form-Class C)
# Inclined steel truss industrial bulk-aggregate conveyor belt carrying dark
# gravel upward over rubber idler rollers
# ==============================================================================
def gen_conveyor_bulk() -> Image.Image:
    cv = Canvas(64, 32)
    st = R["steel"]
    ku = R["kuro"]
    tl = R["tile"]
    yl = R["yellow"]
    bl = R["blue"]
    pv = R["pavement"]
    sn = R["stone"]
    co = R["concrete"]
    ch = R["cha"]
    asph = R["asphalt"]

    # Ground contact shadow spanning tail skid, middle trestles, and discharged ore pile
    cv.rect(4, 28, 62, 30, asph[0])
    cv.rect(12, 28, 22, 29, TRANSPARENT)
    cv.rect(32, 28, 42, 29, TRANSPARENT)

    # Helper: belt y-top at any x along x=5..56 (smooth incline from y=19 down to y=4)
    def belt_y(x: int) -> int:
        t = max(0.0, min(1.0, (x - 5) / 51.0))
        return int(round(19.0 - t * 15.0))

    # 1. Steel A-Frame Trestle Support Bents (with 3/4 rear/front leg depth offset!)
    # Tail skid frame (x=4..11, y=23..28)
    cv.rect(4, 24, 11, 28, st[1])
    cv.hline(5, 10, 24, st[4])
    cv.rect(4, 27, 11, 28, co[3])

    # Mid-span Trestle Bent (around x=25..30) & Tall Head Trestle Bent (around x=44..50)
    for bx, top_y in ((26, 17), (45, 11)):
        # Rear leg (offset 2px left & ending 2px higher, darker steel for 3/4 depth)
        cv.line(bx - 1, top_y, bx - 3, 26, st[1])
        cv.line(bx, top_y, bx - 2, 26, st[2])
        cv.rect(bx - 4, 25, bx - 1, 27, co[2])
        # Front A-frame legs (brighter steel + concrete footing pad)
        cv.line(bx + 1, top_y + 1, bx, 27, st[4])
        cv.line(bx + 2, top_y + 1, bx + 1, 27, st[2])
        cv.line(bx + 3, top_y + 1, bx + 5, 27, st[3])
        # Cross horizontal & diagonal tie struts
        mid_y = (top_y + 27) // 2
        cv.hline(bx - 1, bx + 4, mid_y, st[3])
        cv.line(bx - 2, 25, bx + 2, mid_y, st[2])
        # Front concrete footing
        cv.rect(bx - 1, 27, bx + 6, 28, co[4])
        cv.hline(bx - 1, bx + 6, 28, co[2])

    # 2. Falling Dark Crushed Basalt Stream & Stockpile Cone at Right Head (x=52..62, y=13..29)
    for fy in range(13, 23):
        cv.set(57 + (fy % 2), fy, asph[3])
        cv.set(58, fy, pv[3] if fy % 2 else asph[4])
        if fy % 2 == 0:
            cv.set(56, fy, sn[3])
    # Discharged dark gravel mound (x=52..62, y=22..29)
    for py_r in range(22, 30):
        hw = int(1 + (py_r - 22) * 0.75)
        for gx in range(57 - hw, min(63, 57 + hw + 1)):
            rel = gx - 57
            v = (gx * 5 + py_r * 7) % 4
            if rel < 0:
                col = pv[4] if v == 0 else (asph[5] if v < 3 else asph[3])
            else:
                col = asph[3] if v == 0 else (asph[2] if v < 3 else ku[1])
            cv.set(gx, py_r, col)

    # 3. Lower Return Belt & Return Idler Rollers Underneath Truss
    for x in range(8, 54):
        by = belt_y(x)
        cv.set(x, by + 9, ku[1])
        if x % 8 == 0:
            cv.rect(x, by + 8, x + 1, by + 10, st[4])

    # 4. Inclined 3/4 Troughed Rubber Belt + Continuous Dark Gravel Load + Steel Lattice Truss
    for x in range(5, 57):
        by = belt_y(x)
        # Rear belt rim & yellow rear idler bracket tips
        cv.set(x, by, ku[1])
        cv.set(x, by + 1, asph[2])
        if x % 6 == 1:
            cv.set(x, by - 1, yl[4])
            cv.set(x + 1, by - 1, st[4])

        # 3/4 Belt Top Plane loaded thickly with dark crushed basalt/gravel (by+1 .. by+4)
        h1 = (x * 7) % 5
        h2 = (x * 11 + 3) % 5
        cv.set(x, by + 1, pv[4] if h1 == 0 else (asph[4] if h1 < 3 else asph[2]))
        cv.set(x, by + 2, sn[4] if h2 == 0 else (pv[3] if h2 < 3 else asph[3]))
        cv.set(x, by + 3, asph[4] if h1 == 2 else (asph[2] if h2 < 3 else ku[2]))
        if x % 4 == 0 and 9 <= x <= 53:
            # Raised gravel chunks breaking belt profile
            cv.set(x, by, pv[3])
            cv.set(x + 1, by, asph[4])

        # Front belt edge + front yellow troughing roller brackets (by+4 .. by+5)
        cv.set(x, by + 4, st[3])
        if x % 6 in (1, 2):
            cv.set(x, by + 4, yl[4])
            cv.set(x, by + 5, yl[3])
        else:
            cv.set(x, by + 5, tl[4])    # Top chord of front steel truss girder

        # Open-web Warren Steel Lattice Truss Side Frame (by+6 .. by+8)
        phase = x % 6
        if phase == 0:
            # Vertical truss post
            cv.set(x, by + 6, tl[3])
            cv.set(x, by + 7, tl[2])
        elif phase in (2, 3):
            # Diagonal steel brace
            dy_off = 6 if phase == 2 else 7
            cv.set(x, by + dy_off, st[4])
        # Bottom chord of steel truss girder
        cv.set(x, by + 8, tl[2])
        cv.set(x, by + 9, ku[0])

    # 5. Lower-Left Tail Feed Boot / Skirtboard Hopper (x=3..12, y=14..24)
    cv.rect(3, 15, 11, 23, ku[1])
    cv.rect(4, 14, 11, 17, yl[4])       # 3/4 safety-yellow feed hopper flare
    cv.hline(4, 11, 14, yl[5])
    cv.rect(5, 15, 10, 17, asph[2])     # dark gravel inside feed boot
    cv.set(6, 16, pv[4])
    cv.set(8, 15, sn[4])
    cv.rect(4, 18, 10, 22, yl[3])       # front hopper skirt plate
    cv.hline(4, 10, 22, ch[3])          # rusted wear edge
    # Tail drum pulley end (x=4..6, y=21..24)
    cv.rect(4, 21, 6, 24, st[3])
    cv.set(5, 22, st[5])

    # Mid-span yellow safety pull-cord emergency stop box (x=31..33, y=15..17)
    by_mid = belt_y(32)
    cv.rect(31, by_mid + 5, 33, by_mid + 7, yl[4])
    cv.set(32, by_mid + 6, R["red"][4])

    # 6. Upper-Right Head Drive Drum, Blue Electric Motor & Discharge Hood (x=52..61, y=2..14)
    cv.rect(54, 2, 61, 13, ku[1])
    cv.rect(55, 2, 60, 5, st[4])        # 3/4 curved steel discharge hood top
    cv.hline(55, 60, 2, st[6])
    cv.rect(55, 6, 60, 12, st[3])       # front hood cheek plate
    cv.vline(60, 4, 12, st[2])
    # Blue industrial electric drive motor + gear reducer mounted on front (x=50..55, y=6..11)
    cv.rect(50, 6, 55, 11, bl[1])
    cv.hline(51, 54, 6, bl[4])          # cooling fins top
    cv.hline(51, 54, 8, bl[3])
    cv.hline(51, 54, 10, bl[2])
    cv.rect(55, 7, 57, 10, st[5])       # drive shaft coupling guard

    return cv.img


# ==============================================================================
# 7. mo2k-c18-train-wheelset (3x2 = 48x32, Form-Class A)
# Heavy industrial machined-steel locomotive wheelset axle assembly resting on
# yellow safety chocks in a rail maintenance depot
# ==============================================================================
def gen_train_wheelset() -> Image.Image:
    cv = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    ib = R["ibushi"]
    tl = R["tile"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["darkwood"]
    co = R["concrete"]
    asph = R["asphalt"]

    # Depot ground contact shadow
    cv.rect(4, 28, 45, 30, asph[0])

    # Depot Concrete/Timber Storage Sleepers (6 ties across x=4..43, y=20..29)
    for tx in (4, 11, 18, 26, 33, 40):
        cv.rect(tx, 20, tx + 3, 29, co[1])
        cv.hline(tx, tx + 3, 20, co[4])
        cv.rect(tx + 1, 21, tx + 2, 28, co[2])
        cv.hline(tx, tx + 3, 29, wd[0])

    # Rear Storage Rail (y=20..21)
    cv.hline(2, 45, 20, st[4])
    cv.hline(2, 45, 21, ku[1])

    # Helper to draw a heavy forged-steel 3/4 locomotive wheel (11x14 ellipse)
    def draw_loco_wheel(cx: int, cy: int, is_rear: bool) -> None:
        rx, ry = 5.5, 6.5
        for dy in range(-7, 8):
            for dx in range(-6, 7):
                nx = dx / rx
                ny = dy / ry
                d = nx * nx + ny * ny
                if d <= 1.05:
                    px, py = cx + dx, cy + dy
                    if d >= 0.78:
                        # Wide machined steel tire tread & inner flange
                        if is_rear:
                            col = st[5] if (dx + dy < 0) else st[2]
                        else:
                            col = cw[5] if (dx + dy < -2) else (st[6] if dx + dy < 2 else st[3])
                    elif d >= 0.62:
                        col = ku[0]  # rim lip step
                    elif d <= 0.16:
                        col = st[4] if not is_rear else st[2]
                    else:
                        # Recessed forged dark web dish
                        col = ib[2] if (dx + dy < 0 and not is_rear) else ku[1]
                    cv.set(px, py, col)
        # Inspection holes on wheel web
        if not is_rear:
            cv.set(cx - 2, cy - 2, ku[0])
            cv.set(cx + 2, cy - 2, ku[0])

    # 1. Rear Wheelset Pair + Machined Rear Axle & Traction Gearbox (y=3..18)
    draw_loco_wheel(14, 11, is_rear=True)
    draw_loco_wheel(33, 11, is_rear=True)
    # Rear steel axle & cast gearbox visible between rear wheels
    cv.rect(17, 9, 30, 12, st[3])
    cv.hline(17, 30, 9, st[5])
    cv.rect(20, 7, 25, 13, ib[3])       # traction motor gear case

    # 2. Class A Heavy Cast-Steel Bogie Truck Frame & Bolster Top Deck (x=7..40, y=7..16)
    # STRICTLY ORTHOGONAL horizontal/vertical side-frame beams with 7px deep 3/4 top!
    cv.rect(7, 8, 40, 16, ku[0])
    # 3/4 Flat Cast-Steel Top Deck (y=8..13, 6px deep + 1px front bevel y=14 + 1px shadow y=15)
    cv.rect(8, 8, 39, 13, ib[3])
    cv.hline(8, 39, 8, st[4])           # back top edge highlight
    cv.rect(10, 9, 18, 12, ku[2])       # left recessed frame pocket
    cv.rect(29, 9, 37, 12, ku[2])       # right recessed frame pocket
    # Central circular machined steel pivot bowl (x=20..27, y=8..13)
    cv.rect(20, 8, 27, 13, st[5])
    cv.rect(21, 9, 26, 12, ku[1])       # dark greased pivot socket
    cv.rect(23, 10, 24, 11, st[4])      # kingpin boss
    for bx, by in ((19, 9), (28, 9), (19, 12), (28, 12)):
        cv.set(bx, by, st[6])           # bolster bolts
    # 1px Front Top Bevel (y=14) + 1px Eave Shadow (y=15)
    cv.hline(7, 40, 14, st[5])
    cv.hline(7, 40, 15, ku[0])

    # Central Bogie Bolster Front Face, Helical Coil Springs & Brake Rigging (x=19..28, y=16..24)
    cv.rect(19, 16, 28, 23, ku[1])
    # Twin heavy coil suspension springs (x=20..22 and x=25..27, y=17..22)
    for sx in (20, 25):
        for sy in range(17, 23):
            if sy % 2 == 1:
                cv.hline(sx, sx + 2, sy, st[5])
                cv.set(sx, sy, cw[5])
            else:
                cv.hline(sx, sx + 2, sy, ku[0])
    # Center brake cylinder & rusted brake shoe levers
    cv.rect(23, 17, 24, 22, ch[3])
    cv.set(23, 17, ch[5])

    # 3. Front Storage Rail (y=27..28)
    cv.hline(2, 45, 27, st[6])
    cv.hline(2, 45, 28, st[2])

    # 4. Front Heavy Machined Steel Wheelset Pair (left cx=14, right cx=33, cy=20)
    draw_loco_wheel(14, 20, is_rear=False)
    draw_loco_wheel(33, 20, is_rear=False)

    # Protruding Front Roller-Bearing Journal Axle Boxes (painted industrial blue-slate)
    for jx in (14, 33):
        cv.rect(jx - 3, 17, jx + 3, 23, ku[0])
        cv.rect(jx - 2, 17, jx + 2, 18, tl[4])  # 3/4 top of axle box
        cv.rect(jx - 2, 19, jx + 2, 22, tl[3])  # front bolted plate
        cv.set(jx - 2, 19, st[6])
        cv.set(jx + 2, 19, st[5])
        cv.set(jx - 2, 22, st[5])
        cv.set(jx + 2, 22, st[4])
        cv.rect(jx - 1, 20, jx + 1, 21, tl[5])  # central bearing cap
        # Cast-iron brake shoe hugging outer wheel tread
        side = -6 if jx == 14 else 6
        cv.vline(jx + side, 18, 22, ch[4])

    # 5. Four Bright Safety-Yellow Steel Wheel Chocks Wedged on Front Rail!
    chock_xs = [(6, 9, True), (18, 20, False), (27, 29, True), (38, 41, False)]
    for x0, x1, slope_right in chock_xs:
        cv.rect(x0, 25, x1, 27, yl[3])
        cv.hline(x0, x1, 25, yl[5])
        cv.set(x0 if slope_right else x1, 24, yl[4])
        cv.set((x0 + x1) // 2, 26, ku[1])       # black hazard stripe
        cv.hline(x0, x1, 28, ku[0])

    return cv.img


# ==============================================================================
# 8. mo2k-c18-tunnel-fan-jet (2x2 = 32x32, Form-Class A)
# Cylindrical safety-yellow industrial tunnel axial ventilation jet-fan turbine
# with protective front mesh grille and exhaust duct
# ==============================================================================
def gen_tunnel_fan_jet() -> Image.Image:
    cv = Canvas(32, 32)
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    asph = R["asphalt"]

    # Ground contact shadow
    cv.rect(4, 28, 30, 30, asph[0])

    # Orthographic Heavy Steel Forklift Skid Base (x=3..28, y=23..28)
    cv.rect(3, 23, 28, 28, ku[0])
    cv.rect(4, 23, 27, 24, st[4])       # 3/4 skid top deck
    cv.hline(4, 27, 23, st[5])
    cv.rect(4, 25, 27, 27, ku[2])       # front vertical skid channel
    # Twin forklift tine pockets
    cv.rect(7, 26, 10, 27, ku[0])
    cv.rect(19, 26, 22, 27, ku[0])
    # Saddle cradle brackets holding cylinder
    cv.rect(10, 21, 13, 24, ku[2])
    cv.rect(19, 21, 22, 24, ku[2])

    # Right Corrugated Flexible Exhaust Duct Collar (x=23..29, y=8..21)
    for x in range(23, 30):
        ridge = ((x - 23) % 2 == 0)
        for y in range(8, 22):
            if y == 8 or y == 21:
                col = ku[0]
            elif ridge:
                col = yl[3] if y < 12 else (yl[2] if y < 17 else ku[2])
            else:
                col = asph[3] if y < 12 else (ku[2] if y < 17 else ku[1])
            cv.set(x, y, col)
    # Dark open duct rim tip on far right (x=29)
    cv.vline(29, 9, 20, ku[0])
    cv.vline(28, 10, 19, ku[1])
    # Stainless steel worm-gear band clamp at x=23
    cv.vline(23, 7, 22, st[5])
    cv.set(23, 8, st[6])
    cv.set(23, 21, st[2])

    # Main Cylindrical Safety-Yellow Axial Jet-Fan Drum (x=7..22, y=6..23)
    for x in range(7, 23):
        is_flange = x in (11, 12, 21, 22)
        for y in range(6, 24):
            if y == 6 or y == 23:
                col = ku[0]
            elif y <= 8:
                col = yl[5] if is_flange else yl[4]   # bright top barrel exposure
            elif y <= 11:
                col = yl[5]                            # cylindrical specular crown
            elif y <= 16:
                col = yl[4] if is_flange else yl[3]   # mid safety-yellow body
            elif y <= 20:
                col = yl[2] if not is_flange else yl[3]
            else:
                col = og[0] if y == 22 else yl[1]     # deep cylindrical belly shade
            cv.set(x, y, col)
        if is_flange:
            cv.set(x, 5, ku[0])
            cv.set(x, 6, yl[5])
            for by in (8, 13, 18, 21):
                if x in (11, 21):
                    cv.set(x, by, ku[1])              # flange bolts

    # Top-mounted steel electrical starter box & lifting eye-lugs (y=3..6)
    cv.rect(14, 3, 19, 6, ku[1])
    cv.rect(15, 3, 18, 4, st[5])        # 3/4 box top
    cv.rect(15, 5, 18, 6, st[3])        # box front
    cv.set(16, 5, rd[4])                # power indicator
    # Lifting eye rings
    for lx in (11, 21):
        cv.rect(lx, 3, lx + 1, 5, st[4])
        cv.set(lx, 3, st[6])

    # Dark Steel Industrial Spec Nameplate & Double Airflow Chevron '>>' (x=13..20, y=12..16)
    cv.rect(13, 12, 20, 16, ku[1])
    cv.hline(14, 19, 12, st[3])
    # Crisp double chevron '>>' pointing right toward exhaust duct
    for cx_a in (14, 17):
        cv.set(cx_a, 13, wh[5])
        cv.set(cx_a + 1, 14, wh[6])
        cv.set(cx_a, 15, wh[5])
    # Black/yellow hazard stripe band along lower drum side (x=13..20, y=18..19)
    for hx in range(13, 21):
        if (hx % 2) == 0:
            cv.set(hx, 18, ku[1])
            cv.set(hx, 19, ku[0])

    # Front-Left Flared Elliptical Intake Bell-Mouth & Protective Wire Mesh Grille (x=2..11, y=6..23)
    for dy in range(-9, 10):
        for dx in range(-5, 6):
            nx = dx / 4.6
            ny = dy / 8.6
            d = nx * nx + ny * ny
            px, py = 7 + dx, 14 + dy
            if d <= 1.05:
                if d >= 0.72:
                    # Flared safety-yellow bell-mouth shroud
                    if d >= 0.92:
                        col = ku[0]
                    elif dx + dy < -2:
                        col = yl[5]
                    elif dx + dy <= 3:
                        col = yl[4]
                    else:
                        col = yl[2]
                    cv.set(px, py, col)
                else:
                    # Deep dark turbine intake throat
                    cv.set(px, py, ku[0] if dx < 0 else ku[1])

    # Radial Steel Axial Impeller Blades inside Intake Throat
    blade_pts = [
        (7, 9, st[5]), (7, 10, st[4]), (7, 11, st[3]),
        (7, 17, st[3]), (7, 18, st[2]), (7, 19, st[2]),
        (5, 12, st[4]), (6, 13, st[5]), (8, 15, st[4]), (9, 16, st[3]),
        (5, 16, st[3]), (6, 15, st[4]), (8, 13, st[5]), (9, 12, st[4]),
    ]
    for bx, by, bc in blade_pts:
        cv.set(bx, by, bc)

    #Protective Criss-Cross Steel Wire Safety Mesh Grille over Intake
    for gy in (10, 14, 18):
        for gx in range(5, 10):
            if (gx + gy) % 2 == 0:
                cv.set(gx, gy, st[4])
    for gx in (5, 7, 9):
        for gy in range(9, 20):
            if gy % 3 == 0:
                cv.set(gx, gy, st[5] if gx < 8 else st[3])

    # Central yellow turbine nose-cone spinner (x=6..8, y=13..15)
    cv.rect(6, 13, 8, 15, yl[4])
    cv.set(6, 13, yl[5])
    cv.set(8, 15, yl[2])

    return cv.img


# ==============================================================================
# 9. mo2k-c18-weighbridge-cab (3x2 = 48x32, Form-Class A)
# Quarry/freight-yard compact steel weighbridge scale-house booth with glowing
# red LED tonnage sign reading '24.8t'
# ==============================================================================
def gen_weighbridge_cab() -> Image.Image:
    cv = Canvas(48, 32)
    st = R["steel"]
    ku = R["kuro"]
    tl = R["tile"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    co = R["concrete"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    gr = R["green"]
    asph = R["asphalt"]

    # Ground contact shadow
    cv.rect(3, 29, 46, 30, asph[0])

    # Right Weighbridge Diamond-Plate Steel Scale Ramp Edge (x=28..46, y=24..29)
    cv.rect(28, 24, 46, 29, ku[1])
    cv.rect(29, 24, 45, 26, st[3])      # 3/4 diamond-plate steel deck top
    for dx in range(30, 45, 2):
        cv.set(dx, 25, st[5])
    # Yellow/black safety curb along scale deck front (y=27..28)
    for x in range(29, 46):
        stripe = ((x // 2) % 2 == 0)
        cv.set(x, 27, yl[4] if stripe else ku[1])
        cv.set(x, 28, yl[2] if stripe else ku[0])

    # ==========================================================================
    # Class A Left/Center Steel Scale-House Booth (x=2..26, y=2..29)
    # STRICTLY VERTICAL walls x=3..25 + 8px deep 3/4 Roof Deck (y=2..9)!
    # ==========================================================================
    # Concrete base pad (x=2..26, y=28..29)
    cv.rect(2, 28, 26, 29, co[3])
    cv.hline(2, 26, 29, co[1])

    # Booth vertical body outline (x=3..25, y=10..27)
    cv.rect(3, 10, 25, 27, ku[0])

    # 3/4 Overhanging Galvanized Standing-Seam Steel Roof Slab (x=2..26, y=2..9 — 8px deep!)
    cv.rect(2, 2, 26, 9, ku[1])
    cv.rect(3, 3, 25, 8, st[4])
    cv.hline(3, 25, 2, st[5])           # rear roof parapet highlight
    # Standing-seam galvanized steel ribs
    for rx in range(5, 25, 4):
        cv.vline(rx, 3, 8, cw[4])
        cv.vline(rx + 1, 3, 8, st[3])
    # Rooftop compact white mini-split AC condenser unit (x=5..12, y=1..6 — closed 3/4 box!)
    cv.rect(5, 1, 12, 6, ku[1])
    cv.rect(6, 2, 11, 3, wh[6])         # AC 3/4 top face
    cv.rect(6, 4, 11, 5, cw[4])         # AC front body
    cv.rect(7, 4, 8, 5, ku[1])          # dark circular fan grille
    cv.set(10, 4, st[2])                # side louver vents
    cv.set(10, 5, st[2])
    # Small glowing amber roof beacon dome (x=21..23, y=2..5)
    cv.rect(21, 4, 23, 5, ku[1])
    cv.rect(21, 2, 23, 3, og[4])
    cv.set(22, 2, yl[5])

    # 1px Crisp Front Roof Fascia Lip (y=9) + 1px Eave Shadow (y=10)
    cv.hline(2, 26, 9, cw[5])
    cv.hline(3, 25, 10, ku[0])

    # Vertical Corrugated Blue-Slate Steel Cabin Facade (x=3..25, y=11..27)
    for y in range(11, 26):
        for x in range(4, 25):
            rib = (x % 2 == 0)
            cv.set(x, y, tl[4] if rib else tl[3])
    # Yellow/black hazard kickplate along bottom of booth (y=26..27)
    for x in range(4, 25):
        stripe = ((x // 2) % 2 == 0)
        cv.set(x, 26, yl[4] if stripe else ku[1])
        cv.set(x, 27, yl[3] if stripe else ku[0])

    # Wide Sliding Operator Inspection Window (x=5..18, y=12..21)
    cv.rect(5, 12, 18, 21, st[1])       # aluminum frame
    cv.rect(6, 13, 17, 20, gl[1])       # deep tinted glass
    # Interior operator PC monitor glow & ticket clipboard inside booth
    cv.rect(7, 15, 10, 18, R["teal"][4])
    cv.set(8, 16, R["teal"][5])
    cv.rect(13, 18, 15, 19, R["cream"][4])
    # Center sliding window mullion & crisp diagonal sky reflection
    cv.vline(12, 13, 20, st[4])
    cv.line(7, 19, 11, 14, gl[5])
    cv.set(8, 19, gl[4])
    cv.line(14, 18, 16, 15, gl[5])
    # Protruding stainless driver ticket counter sill (x=4..19, y=21..22)
    cv.hline(4, 19, 21, cw[5])
    cv.hline(4, 19, 22, st[2])

    # Right Cabin Steel Door (x=20..24, y=12..26)
    cv.rect(20, 12, 24, 26, ku[1])
    cv.rect(21, 13, 23, 25, cw[3])
    cv.rect(21, 14, 23, 17, gl[2])      # door window pane
    cv.set(22, 15, gl[5])
    cv.set(21, 20, st[5])               # door lever handle

    # ==========================================================================
    # Right Weighbridge Gantry Post, Yellow Ticket Pedestal & Red LED '24.8t'
    # ==========================================================================
    # Heavy galvanized steel signboard support post (x=35..38, y=16..26)
    for y in range(16, 27):
        cv.set(35, y, st[1])
        cv.set(36, y, st[5])
        cv.set(37, y, st[3])
        cv.set(38, y, ku[1])
    # Driver ticket-printer pedestal & yellow safety bollard (x=28..33, y=18..27)
    cv.rect(28, 18, 33, 26, ku[1])
    cv.rect(29, 18, 32, 19, yl[5])      # 3/4 yellow top
    cv.rect(29, 20, 32, 25, yl[3])      # yellow pedestal body
    cv.rect(30, 21, 31, 22, ku[0])      # ticket slot
    cv.set(30, 22, wh[6])               # white printed weight slip peeking out!

    # Large Hooded Outdoor LED Tonnage Scoreboard (x=25..46, y=4..16 — 22x13 px)
    cv.rect(25, 4, 46, 16, ku[0])
    # 3/4 dark-steel top sun-hood (y=4..6, 3px deep)
    cv.rect(26, 4, 45, 6, st[3])
    cv.hline(26, 45, 4, st[5])
    cv.hline(25, 46, 6, st[4])          # sun-visor front rim
    # Metallic bezel & pitch-dark LED matrix (x=26..45, y=7..15)
    cv.rect(26, 7, 45, 15, ku[2])
    cv.rect(27, 8, 44, 14, ku[0])       # 18x7 pitch-dark LED screen

    # Crisp 1x-readable glowing red LED digits: '24.8t' (y=9..13, 5px tall)
    glyphs = {
        "2": ["111", "001", "111", "100", "111"],
        "4": ["101", "101", "111", "001", "001"],
        "8": ["111", "101", "111", "101", "111"],
        "t": ["010", "111", "010", "010", "011"],
    }

    def draw_led_char(ch_key: str, ox: int, oy: int) -> None:
        pat = glyphs[ch_key]
        # Subtle red LED glow halo first
        for ry in range(5):
            for rx in range(3):
                if pat[ry][rx] == "1":
                    for dy_g, dx_g in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        gx, gy = ox + rx + dx_g, oy + ry + dy_g
                        if 27 <= gx <= 44 and 8 <= gy <= 14 and cv.get(gx, gy) == ku[0]:
                            cv.set(gx, gy, rd[0])
        # Bright active red LED segments
        for ry in range(5):
            for rx in range(3):
                if pat[ry][rx] == "1":
                    cv.set(ox + rx, oy + ry, rd[5] if ry < 3 else rd[4])

    draw_led_char("2", 28, 9)
    draw_led_char("4", 32, 9)
    # Decimal point '.' at x=36, y=13
    cv.set(36, 13, rd[5])
    cv.set(36, 12, rd[1])
    draw_led_char("8", 38, 9)
    draw_led_char("t", 42, 9)

    # Green 'READY/OK' status indicator LED in top-right corner of bezel
    cv.set(45, 8, gr[5])

    return cv.img


# ==============================================================================
# 10. mo2k-c18-sand-gravel-pile (3x2 = 48x32, Form-Class C)
# Mounded golden construction sand & grey crushed-stone stockpile edged with
# concrete retention blocks and a leaning steel shovel
# ==============================================================================
def gen_sand_gravel_pile() -> Image.Image:
    cv = Canvas(48, 32)
    co = R["concrete"]
    sn = R["stone"]
    pv = R["pavement"]
    ib = R["ibushi"]
    cr = R["cream"]
    yl = R["yellow"]
    sw = R["straw"]
    cd = R["cedar"]
    wd = R["wood"]
    st = R["steel"]
    ku = R["kuro"]
    rd = R["red"]
    asph = R["asphalt"]

    # Ground contact shadow along bottom-right
    cv.rect(3, 28, 46, 30, asph[0])

    # Helper: Precast interlocking concrete bunker block with 3/4 top face & studs
    def draw_concrete_block(x0: int, y0: int, x1: int, y1: int, top_h: int = 3) -> None:
        cv.rect(x0, y0, x1, y1, co[0])
        # 3/4 Top plane
        cv.rect(x0 + 1, y0, x1 - 1, y0 + top_h - 1, co[4])
        cv.hline(x0 + 1, x1 - 1, y0, co[5])
        cv.hline(x0 + 1, x1 - 1, y0 + top_h - 1, co[6])  # front top bevel
        # Precast interlocking concrete studs on top
        for sx in range(x0 + 3, x1 - 2, 4):
            cv.rect(sx, y0 + 1, sx + 1, y0 + 1, co[6])
            cv.set(sx + 1, y0 + 2, co[2])
        # Vertical weathered concrete front face
        cv.rect(x0 + 1, y0 + top_h, x1 - 1, y1 - 1, co[2])
        cv.vline(x0 + 1, y0 + top_h, y1 - 1, co[3])
        # Form-tie holes & vertical joint groove
        mid_x = (x0 + x1) // 2
        if x1 - x0 >= 8:
            cv.vline(mid_x, y0, y1 - 1, co[1])
        cv.set(x0 + 2, y0 + top_h + 1, co[1])
        cv.set(x1 - 2, y0 + top_h + 1, co[1])

    # 1. Precast Concrete Quarry Bunker Back-Wall, Center Divider & Side Wing Walls
    draw_concrete_block(3, 4, 44, 11, top_h=3)   # Continuous 3/4 precast back retention wall
    draw_concrete_block(22, 6, 25, 18, top_h=3)  # Center bay divider wall
    draw_concrete_block(2, 9, 7, 23, top_h=3)    # Left wing wall
    draw_concrete_block(40, 9, 45, 23, top_h=3)   # Right wing wall

    # 2. Left Bay — Mounded Golden Construction Sand Stockpile (x=5..24, y=7..29)
    for y in range(7, 30):
        # Smooth organic rounded dome curve (power 0.65 avoids linear staircase cone!)
        t = (y - 7) / 22.0
        span = (t ** 0.68) * 10.2
        lx = max(5, int(round(14.0 - span)))
        rx = min(24, int(round(15.2 + span)))
        for x in range(lx, rx + 1):
            ridge_x = 14.2 + (y - 7) * 0.16
            rel = x - ridge_x
            grain = (x * 13 + y * 7 + (x * y) % 3) % 7
            if rel < -3.2:
                col = cr[5] if grain < 4 else yl[4]
            elif rel < -0.6:
                col = cr[4] if grain != 0 else yl[4]
            elif rel <= 1.4:
                col = yl[3] if grain < 4 else cr[3]       # sunlit golden crest
            elif rel <= 4.2:
                col = sw[3] if grain < 4 else cd[4]       # warm ochre slip-face
            else:
                col = sw[2] if grain < 5 else sw[1]       # shaded SE sand slope
            cv.set(x, y, col)
    # Soft diagonal sand slump highlights (organic, non-horizontal)
    for dx_s, dy_s in ((11, 13), (12, 14), (10, 17), (11, 18), (12, 19), (14, 22), (15, 23)):
        cv.set(dx_s, dy_s, cr[5])
        cv.set(dx_s + 2, dy_s + 1, sw[3])

    # 3. Right Bay — Faceted Angular Grey Crushed-Stone Stockpile (x=24..42, y=7..29)
    for y in range(7, 30):
        t = (y - 7) / 22.0
        span = (t ** 0.68) * 9.8
        lx = max(23, int(round(32.0 - span)))
        rx = min(42, int(round(33.2 + span)))
        for x in range(lx, rx + 1):
            ridge_x = 32.2 + (y - 7) * 0.15
            rel = x - ridge_x
            v = (x * 7 + y * 13) % 5
            if rel < -1.5:
                col = sn[5] if v < 2 else (co[5] if v == 2 else pv[4])
            elif rel <= 2.0:
                col = pv[3] if v < 3 else ib[4]
            else:
                col = sn[2] if v < 3 else pv[1]
            cv.set(x, y, col)

    # Multi-pixel faceted crushed granite rock clusters across right mound
    gravel_clusters = [
        (32, 9, 2, 2, sn, 6, 4, 2),
        (29, 12, 3, 2, co, 6, 4, 2),
        (35, 13, 3, 2, ib, 5, 3, 1),
        (27, 16, 3, 2, sn, 6, 4, 2),
        (33, 17, 3, 2, pv, 5, 3, 1),
        (38, 18, 2, 2, ib, 4, 3, 1),
        (28, 21, 3, 2, co, 5, 4, 2),
        (34, 22, 3, 2, sn, 5, 3, 1),
        (29, 25, 3, 2, sn, 5, 3, 1),
    ]
    for gx, gy, gw, gh, ramp, hi, mid, lo in gravel_clusters:
        draw_rock_cluster(cv, gx, gy, gw, gh, ramp, hi, mid, lo)

    # 4. Front Precast Concrete Retention Curb Blocks on Left & Right Corners
    # (Leaving center bay mouth x=14..33 open where sand & gravel spill forward!)
    draw_concrete_block(2, 22, 13, 28, top_h=3)
    draw_concrete_block(34, 22, 45, 28, top_h=3)
    # Subtle golden sand dust spilled over inner edge of left curb block
    cv.set(12, 23, cr[4])
    cv.set(13, 24, sw[3])
    cv.set(34, 24, sn[4])

    # Scattered stray pebbles & sand toe along open front mouth (y=28..29)
    for sx, sc in ((15, cr[4]), (17, yl[3]), (19, sw[2]), (27, sn[4]), (30, pv[3]), (32, sn[2])):
        cv.set(sx, 29, sc)

    # 5. Leaning Heavy Steel Quarry Shovel Jammed into Center Stockpile Toe (x=19..27, y=8..28)
    # Cast shadow of shovel falling down-right onto gravel/sand seam
    cv.line(22, 26, 28, 21, ku[1])
    cv.line(23, 27, 29, 22, asph[1])

    # Curved pointed steel shovel blade plunged into sand/gravel at (x=19..24, y=22..28)
    for by in range(22, 28):
        for bx in range(19, 25):
            if by == 27 and (bx == 19 or bx == 24):
                continue
            if bx == 19 or by == 22:
                col = st[6]             # gleaming tempered steel edge
            elif bx <= 21:
                col = st[4]
            elif bx <= 23:
                col = st[3]
            else:
                col = ku[1]
            cv.set(bx, by, col)
    # Golden sand heaped slightly on lower shovel scoop
    cv.hline(20, 22, 26, cr[4])
    cv.hline(20, 23, 27, yl[3])

    # Angled sturdy ash-wood handle shaft rising from blade socket (22, 22) up-right to (25, 11)
    for step in range(0, 12):
        sy = 22 - step
        sx = 22 + (step // 4)
        cv.set(sx, sy, cd[5])           # sunlit left shaft edge
        cv.set(sx + 1, sy, wd[3])       # shaded right shaft edge
    # Steel collar socket where wood meets blade
    cv.rect(21, 21, 22, 22, st[4])

    # Crimson & dark-steel D-grip handle at top (x=23..27, y=8..11)
    cv.rect(24, 8, 27, 11, rd[2])
    cv.hline(24, 27, 8, rd[4])
    cv.set(24, 8, rd[5])
    cv.set(25, 10, cr[3])               # open hole inside D-grip showing sand/gravel behind
    cv.set(26, 10, sn[3])

    return cv.img


GENERATORS = {
    "mo2k-c18-rail-buffer-stp": gen_rail_buffer_stp,
    "mo2k-c18-rail-signal-mast": gen_rail_signal_mast,
    "mo2k-c18-rail-switch-lev": gen_rail_switch_lev,
    "mo2k-c18-mine-ore-cart": gen_mine_ore_cart,
    "mo2k-c18-hopper-chute-gr": gen_hopper_chute_gr,
    "mo2k-c18-conveyor-bulk": gen_conveyor_bulk,
    "mo2k-c18-train-wheelset": gen_train_wheelset,
    "mo2k-c18-tunnel-fan-jet": gen_tunnel_fan_jet,
    "mo2k-c18-weighbridge-cab": gen_weighbridge_cab,
    "mo2k-c18-sand-gravel-pile": gen_sand_gravel_pile,
}


def sanitize_and_assert(img: Image.Image, item_id: str, expected_size: tuple[int, int]) -> None:
    assert img.size == expected_size, f"{item_id}: size {img.size} != {expected_size}"
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            assert a in (0, 255), f"{item_id} ({x},{y}) non-binary alpha {a}"
            if a == 255:
                assert (r, g, b) != (0, 0, 0), f"{item_id} ({x},{y}) pure black #000000 forbidden"
                assert (r, g, b) in ALLOWED_RGB, f"{item_id} ({x},{y}) RGB {(r,g,b)} not in fable-city.json"


def build_preview_4x(items: list[dict], sprites: dict[str, Image.Image]) -> None:
    cols = 5
    rows = 2
    card_w = 288
    card_h = 304
    pad = 16
    header_h = 48
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + pad + rows * (card_h + pad)

    bg = (28, 26, 44, 255)
    card_bg = (42, 40, 56, 255)
    checker_a = (54, 52, 68, 255)
    checker_b = (64, 62, 78, 255)
    grid_c = (84, 82, 102, 255)
    border_c = (110, 106, 132, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 16),
        "Modern Objects 2000 - c18_b07 (Rail Depot / Freight Yard / Mine / Quarry - 10 items, 4x + 1x QA)",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, item in enumerate(items):
        col_i = idx % cols
        row_i = idx // cols
        cx = pad + col_i * (card_w + pad)
        cy = header_h + pad + row_i * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=card_bg, outline=border_c, width=1)

        item_id = item["id"]
        sp = sprites[item_id]
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.Resampling.NEAREST)

        # Checkerboard viewport for 4x sprite
        vp_x = cx + (card_w - sw * 4) // 2
        vp_y = cy + 36 + (224 - sh * 4) // 2
        for ty in range(0, sh * 4, 8):
            for tx in range(0, sw * 4, 8):
                cc = checker_a if ((tx // 8 + ty // 8) % 2 == 0) else checker_b
                draw.rectangle([vp_x + tx, vp_y + ty, vp_x + tx + 7, vp_y + ty + 7], fill=cc)
        # 16px tile grid lines (64px at 4x)
        for gx in range(0, sw * 4 + 1, 64):
            draw.line([(vp_x + gx, vp_y), (vp_x + gx, vp_y + sh * 4)], fill=grid_c, width=1)
        for gy in range(0, sh * 4 + 1, 64):
            draw.line([(vp_x, vp_y + gy), (vp_x + sw * 4, vp_y + gy)], fill=grid_c, width=1)

        sheet.alpha_composite(sp4, (vp_x, vp_y))

        # 1x actual-size inset in top-right corner of card
        inset_x = cx + card_w - sw - 10
        inset_y = cy + 34
        draw.rectangle([inset_x - 2, inset_y - 2, inset_x + sw + 1, inset_y + sh + 1], fill=(24, 22, 36, 255), outline=grid_c)
        sheet.alpha_composite(sp, (inset_x, inset_y))

        # Labels
        short_id = item_id.replace("mo2k-c18-", "")
        label1 = f"#{idx+1:02d} {short_id}"
        label2 = f"{item['w']}x{item['h']} ({sw}x{sh}px) | Class {item['formClass']}"
        draw.text((cx + 8, cy + 8), label1, fill=(252, 250, 244, 255), font=font)
        draw.text((cx + 8, cy + 21), label2, fill=(236, 208, 96, 255), font=font)
        draw.text((cx + 8, cy + card_h - 20), item["brief"][:42], fill=(180, 176, 190, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch = catalog["batches"]["c18_b07"]
    items = batch["items"]

    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    sprites: dict[str, Image.Image] = {}

    for item in items:
        item_id = item["id"]
        expected = (item["w"] * 16, item["h"] * 16)
        gen_fn = GENERATORS[item_id]
        img = gen_fn()
        sanitize_and_assert(img, item_id, expected)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path)
        sprites[item_id] = img
        print(f"[GENERATED] {out_path.name:32s} {expected[0]:3d}x{expected[1]:<3d} Class={item['formClass']}")

    build_preview_4x(items, sprites)
    print(f"[PREVIEW]   {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
