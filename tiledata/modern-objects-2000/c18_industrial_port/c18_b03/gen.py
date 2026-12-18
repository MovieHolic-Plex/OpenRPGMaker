#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c18_b03 (공구함·철물·드럼통·산업안전·배관 10종)
Blank-slate 1-Pass pixel-art generator locked 100% to fable-city.json.
"""

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"

with open(PALETTE_PATH, "r", encoding="utf-8") as f:
    RAW_PAL = json.load(f)["ramps"]


def hex_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
TR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, gw: int, gh: int):
        self.w = gw * 16
        self.h = gh * 16
        self.img = Image.new("RGBA", (self.w, self.h), TR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]):
        if 0 <= x < self.w and 0 <= y < self.h and c[3] == 255:
            self.px[x, y] = c

    def clear(self, x: int, y: int):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = TR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ):
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def ground_shadow(self, x0: int, x1: int, y_base: int, depth: int = 2):
        # Opaque top-left lit ground shadow extending slightly right & down
        for dy in range(depth):
            tone = P["asphalt"][0] if dy == 0 else P["asphalt"][1]
            self.hline(x0 + 1 + dy, min(self.w - 1, x1 + 1 + dy), y_base + dy, tone)

    def save(self, piece_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{piece_id}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c18-tool-chest-red (2x2 = 32x32, Form-Class A)
# Gleaming crimson Snap-on style rolling steel mechanic's multi-drawer tool chest
# topped with wrenches and a socket case.
# ---------------------------------------------------------------------------
def gen_tool_chest_red() -> tuple[str, Image.Image]:
    c = Canvas(2, 2)
    rd = P["red"]
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    wh = P["white"]
    yl = P["yellow"]

    # Ground shadow & heavy swivel casters
    c.ground_shadow(4, 28, 29, 2)
    for wx in (5, 23):
        c.rect(wx, 27, wx + 2, 28, st[4])
        c.set(wx, 27, st[5])
        c.rect(wx, 28, wx + 2, 30, kr[1])
        c.set(wx + 1, 29, kr[3])

    # Side tubular chrome push-handle on left (strictly attached to vertical body)
    c.hline(1, 3, 12, st[4])
    c.hline(1, 3, 19, st[3])
    c.vline(1, 12, 19, st[5])
    c.set(1, 12, st[6])
    c.vline(2, 13, 18, kr[1])  # gap shadow

    # Main rectangular chest silhouette (x=3..28, y=3..27) - strictly vertical walls!
    c.box(3, 3, 28, 27, rd[0], rd[2])

    # Class A Top Work Tray (y=3..10: 7px deep horizontal top plane + front rim)
    c.hline(4, 27, 3, rd[1])
    c.vline(4, 4, 9, rd[4])
    c.vline(27, 4, 9, rd[2])
    # Recessed dark ribbed rubber workmat inside top tray (x=5..26, y=4..9)
    c.rect(5, 4, 26, 9, kr[2])
    for y in (5, 7, 9):
        c.hline(5, 26, y, kr[1])
    # Front raised top rim & chrome corner bumpers (y=10) + eave crease (y=11)
    c.hline(4, 27, 10, rd[4])
    c.hline(5, 16, 10, rd[5])
    c.set(4, 10, st[6])
    c.set(27, 10, st[5])
    c.hline(4, 27, 11, rd[0])

    # Open blue socket case on top-left of workmat (x=6..14, y=4..8)
    c.box(6, 4, 14, 8, bl[1], bl[3])
    c.hline(7, 13, 4, bl[4])
    # Gleaming chrome sockets neatly lined inside case
    for sx in (7, 9, 11, 13):
        c.set(sx, 5, st[6])
        c.set(sx, 6, st[4])
    c.hline(7, 12, 7, st[5])  # mini ratchet bar

    # Chrome spanner wrenches & yellow screwdriver resting on top-right (x=16..25)
    c.line(16, 5, 23, 5, st[6])
    c.set(16, 4, st[5])
    c.set(24, 5, st[4])
    c.line(17, 7, 25, 7, st[5])
    c.set(17, 8, st[6])
    c.set(25, 8, st[4])
    # Yellow/red screwdriver
    c.hline(18, 20, 9, yl[4])
    c.set(19, 9, yl[5])
    c.hline(21, 24, 9, st[5])

    # Vertical chrome corner trim strips on front elevation (y=12..26)
    for y in range(12, 27):
        c.set(4, y, st[5] if y % 2 == 0 else st[4])
        c.set(27, y, st[3])

    # Crimson cabinet interior frame & gloss highlight on left
    c.rect(5, 12, 26, 26, rd[2])
    c.vline(5, 12, 26, rd[3])

    # Helper for Snap-on style drawer with silver aluminum trim pull
    def drawer(x0: int, x1: int, y0: int, y1: int):
        c.rect(x0, y0, x1, y1, rd[3])
        c.hline(x0, x1, y0, st[5])  # bright aluminum pull bar
        c.hline(x0, x0 + (x1 - x0) // 2, y0, st[6])
        if y1 - y0 >= 2:
            c.hline(x0 + 1, x0 + (x1 - x0) // 2, y0 + 1, rd[4])  # crimson gloss
        c.hline(x0, x1, y1, rd[0])  # bottom shadow gap
        c.vline(x1, y0 + 1, y1, rd[1])

    # Split twin top drawers (y=12..14)
    drawer(6, 15, 12, 14)
    drawer(17, 25, 12, 14)
    c.vline(16, 12, 14, rd[0])
    # Tiny silver nameplate badge & lock cylinder on upper right
    c.hline(22, 24, 13, wh[6])
    c.set(25, 13, kr[0])

    # Three full-width graduated drawers below
    drawer(6, 25, 15, 17)
    drawer(6, 25, 18, 21)
    drawer(6, 25, 22, 25)

    # Bottom crimson skirt lip
    c.hline(5, 26, 26, rd[1])
    c.hline(3, 28, 27, rd[0])

    c.save("mo2k-c18-tool-chest-red")
    return "mo2k-c18-tool-chest-red", c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c18-tool-pegboard-wk (3x3 = 48x48, Form-Class A)
# Heavy steel-and-oak workshop bench with blue bench vise below a dense pegboard
# neatly hung with hammers, saws, and wrenches.
# ---------------------------------------------------------------------------
def gen_tool_pegboard_wk() -> tuple[str, Image.Image]:
    c = Canvas(3, 3)
    st = P["steel"]
    kr = P["kuro"]
    cd = P["cedar"]
    fw = P["floorwood"]
    wd = P["wood"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    gr = P["green"]
    wh = P["white"]

    c.ground_shadow(3, 44, 45, 2)

    # --- Upper Pegboard Frame & Class A Top Shelf Cap (x=4..43, y=2..24) ---
    # Top steel shelf (y=3..8: 6px deep 3/4 top surface + y=8 bright front lip + y=9 eave)
    c.box(4, 3, 43, 8, kr[0], st[3])
    c.rect(5, 4, 42, 7, st[4])
    c.hline(5, 34, 4, st[5])

    # Workshop supplies seated cleanly ON the top shelf (bottoms at y=6..7 behind front lip y=8!)
    # Red oil squirt can (x=7..11, y=2..6)
    c.box(7, 2, 11, 6, rd[0], rd[3])
    c.vline(8, 3, 5, rd[5])
    c.vline(9, 0, 1, st[5])
    # Blue aerosol lubricant spray can (x=13..16, y=1..6)
    c.box(13, 2, 16, 6, bl[0], bl[3])
    c.vline(14, 3, 5, bl[5])
    c.hline(14, 15, 1, rd[4])
    c.set(14, 4, yl[4])
    # Yellow fastener carton (x=20..27, y=2..6)
    c.box(20, 2, 27, 6, yl[0], yl[3])
    c.hline(21, 26, 3, yl[5])
    c.hline(22, 25, 4, wh[5])
    # Green parts jar & tape roll on right (x=32..41, y=2..6)
    c.box(32, 2, 36, 6, gr[0], gr[3])
    c.hline(33, 35, 2, rd[3])
    c.set(33, 4, gr[5])
    c.box(38, 3, 41, 6, kr[1], yl[4])

    # Continuous unbroken front steel shelf edge (y=8) & eave shadow (y=9)
    c.hline(5, 42, 7, st[3])
    c.hline(5, 42, 8, st[6])
    c.hline(4, 43, 9, kr[0])

    # Vertical dark-steel pegboard frame uprights (x=4..5 and x=42..43, y=9..24)
    c.rect(4, 9, 5, 24, kr[1])
    c.vline(5, 9, 24, kr[3])
    c.rect(42, 9, 43, 24, kr[1])
    c.vline(42, 9, 24, kr[2])

    # Perforated pegboard backing (x=6..41, y=10..23)
    c.rect(6, 10, 41, 23, kr[2])
    for py in range(11, 23, 2):
        for px in range(7, 41, 2):
            c.set(px, py, kr[1])

    # --- Hung Tools on Pegboard ---
    # 1. Claw hammer (x=7..11, y=11..21)
    c.hline(7, 11, 11, st[5])
    c.hline(7, 10, 12, st[4])
    c.set(11, 12, st[6])  # curved claw tip
    c.set(7, 11, st[6])
    c.vline(9, 13, 21, cd[5])
    c.vline(10, 13, 21, cd[3])
    c.hline(9, 10, 20, kr[0])  # rubber grip bottom

    # 2. Red-grip pliers (x=13..15, y=13..21)
    c.rect(13, 13, 15, 15, st[5])
    c.set(14, 13, kr[1])
    c.vline(13, 16, 20, rd[4])
    c.vline(15, 16, 20, rd[3])

    # 3. Hand saw across upper center (x=17..29, y=11..15)
    # Orange D-handle
    c.rect(17, 11, 19, 15, or_[3])
    c.set(18, 12, or_[5])
    c.set(18, 13, kr[1])  # finger hole
    # Tapered gleaming steel blade with toothed bottom edge
    c.rect(20, 11, 29, 13, st[5])
    c.hline(20, 28, 11, st[6])
    for tx in range(20, 29, 2):
        c.set(tx, 14, st[4])

    # 4. Three cushioned screwdrivers below saw (x=18..27, y=16..22)
    for idx, (sx, col) in enumerate([(19, rd), (22, yl), (25, bl)]):
        c.rect(sx, 16, sx + 1, 18, col[4])
        c.set(sx, 16, col[5])
        c.vline(sx, 19, 22 - (idx % 2), st[5])

    # 5. Graduated set of 4 chrome combination wrenches on right (x=31..40, y=11..22)
    for i, wx in enumerate((31, 34, 37, 40)):
        y_end = 22 - i
        c.vline(wx, 12, y_end, st[5])
        c.set(wx, 11, st[6])
        c.set(wx - 1, 11, st[4])  # open C-jaw
        c.set(wx, y_end, st[6])
        c.vline(wx + 1, 12, y_end, kr[0])  # crisp drop shadow

    # --- Lower Heavy Butcher-Block Oak & Steel Workbench (x=2..45, y=24..45) ---
    # Class A Oak Butcher-Block Tabletop: y=24..30 (7px horizontal top!) + y=31..32 front slab
    c.box(2, 24, 45, 32, wd[0], cd[4])
    for y in range(25, 30):
        tone = cd[5] if y % 2 == 1 else cd[4]
        c.hline(3, 44, y, tone)
    # Wood-grain plank joints & warm highlight along front bevel
    for gx in (11, 21, 31, 39):
        c.set(gx, 26, fw[3])
        c.set(gx + 3, 28, fw[3])
    c.hline(3, 44, 25, cd[6])
    c.hline(3, 44, 30, cd[6])  # crisp front arris highlight
    c.hline(3, 44, 31, fw[3])  # front slab thickness
    c.hline(3, 44, 32, fw[1])
    c.hline(3, 44, 33, kr[0])  # deep under-bench eave shadow

    # Items on right side of oak workbench top (open red tool tray, brass caliper, rag)
    c.box(28, 25, 36, 28, rd[0], rd[3])
    c.hline(29, 35, 26, st[5])
    c.hline(38, 42, 26, yl[4])  # brass caliper
    c.vline(38, 26, 28, yl[5])
    c.rect(22, 26, 25, 28, wh[5])  # shop rag
    c.set(23, 27, wh[3])

    # Chunky Royal-Blue Cast-Iron Bench Vise bolted on front-left (x=6..15, y=24..35)
    # Rear fixed body & anvil pad
    c.box(7, 24, 14, 29, bl[0], bl[3])
    c.hline(8, 13, 25, bl[4])
    # Machined silver jaws clamping a small golden-brass workpiece
    c.hline(8, 13, 27, st[6])
    c.rect(10, 26, 11, 27, yl[5])
    c.hline(8, 13, 29, st[5])
    # Projecting front movable jaw overhanging bench edge (y=29..33)
    c.box(7, 29, 14, 33, bl[0], bl[4])
    c.hline(8, 13, 30, bl[5])
    # Chrome screw spindle & vertical sliding tommy-bar handle
    c.rect(10, 31, 11, 34, st[5])
    c.vline(10, 31, 35, st[6])
    c.hline(8, 13, 34, st[4])
    c.set(8, 34, st[6])
    c.set(13, 34, st[6])

    # Heavy Dark-Steel Legs & Under-Bench Storage (y=34..45)
    for lx in (3, 24, 42):
        c.rect(lx, 34, lx + 2, 45, kr[2])
        c.vline(lx, 34, 45, kr[0])
        c.vline(lx + 1, 34, 44, kr[4])
        c.vline(lx + 2, 34, 45, kr[0])

    # Left open bay: 3/4 lower steel storage shelf (y=39..43) + green metal toolbox
    c.rect(6, 34, 23, 38, kr[1])  # shadowed knee space backdrop
    c.clear(6, 35)
    # Make knee-space open (transparent background between legs above lower shelf!)
    for y in range(34, 39):
        for x in range(6, 24):
            if not (7 <= x <= 14 and y <= 35):
                c.clear(x, y)
    # Re-ensure vise handle pixels stay intact
    c.hline(8, 13, 34, st[4])
    c.set(8, 34, st[6])
    c.set(13, 34, st[6])
    c.set(10, 35, st[6])

    # Lower 3/4 steel shelf (x=6..23, y=39..43: 4px top + 1px front lip)
    c.rect(6, 39, 23, 42, st[2])
    c.hline(6, 23, 39, kr[0])
    c.hline(6, 23, 42, st[4])
    c.hline(6, 23, 43, kr[0])
    # Green metal toolbox & cardboard box sitting on lower shelf
    c.box(8, 37, 15, 41, gr[0], gr[3])
    c.hline(9, 14, 38, gr[4])
    c.hline(10, 13, 37, st[5])
    c.box(17, 38, 22, 41, wd[1], cd[4])

    # Right bay: Built-in 3-drawer industrial steel cabinet pedestal (x=27..41, y=34..44)
    c.box(26, 33, 42, 44, kr[0], st[2])
    for dy0, dy1 in ((34, 36), (37, 39), (40, 43)):
        c.rect(27, dy0, 41, dy1, bl[2])
        c.hline(27, 41, dy0, bl[3])
        c.hline(31, 37, dy0 + 1, st[6])  # bright drawer handle
        c.hline(27, 41, dy1, kr[0])

    c.save("mo2k-c18-tool-pegboard-wk")
    return "mo2k-c18-tool-pegboard-wk", c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c18-oil-drums-trio (3x2 = 48x32, Form-Class A)
# Cluster of three ribbed 55-gallon industrial steel oil & chemical drums
# in crimson, royal blue, and hazard yellow on a spill pallet.
# ---------------------------------------------------------------------------
def gen_oil_drums_trio() -> tuple[str, Image.Image]:
    c = Canvas(3, 2)
    rd = P["red"]
    bl = P["blue"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]

    c.ground_shadow(3, 45, 29, 2)

    # --- Class A Bright Safety-Yellow Spill Containment Pallet (x=2..45, y=19..29) ---
    c.box(2, 19, 45, 29, yl[0], yl[3])
    # 3/4 Top Grated Deck (y=20..24: 5px deep visible black removable grate!)
    c.rect(3, 20, 44, 24, kr[1])
    for gy in range(20, 25, 2):
        for gx in range(4, 44, 2):
            c.set(gx, gy, kr[3])
    c.vline(3, 20, 24, yl[4])
    c.vline(44, 20, 24, yl[3])
    # Crisp bright front pallet rim (y=25) & front vertical skirt with forklift pockets (y=26..28)
    c.hline(3, 44, 25, yl[5])
    c.rect(3, 26, 44, 28, yl[3])
    c.hline(3, 44, 26, yl[2])
    # Forklift tine slots
    c.box(8, 26, 15, 28, yl[0], kr[0])
    c.box(32, 26, 39, 28, yl[0], kr[0])
    # Center tiny hazard diamond on spill pallet front
    c.set(23, 26, rd[3])
    c.hline(22, 24, 27, rd[4])
    c.set(23, 28, rd[3])

    # Helper to draw a realistic 3/4 cylindrical 55-gallon ribbed steel drum
    # with an unmistakable 6px-tall elliptical top head (per view34-guide.png!)
    def draw_drum(x0: int, y_top: int, w: int, h_body: int, ramp: list, label_kind: str):
        cx = x0 + (w - 1) / 2.0
        rx = (w - 1) / 2.0
        cy_top = y_top + 2.5
        ry_top = 2.6
        y_bot = y_top + h_body

        # 1) Cylindrical body with curved bottom ellipse
        for y in range(int(cy_top), y_bot + 1):
            for ix in range(w):
                x = x0 + ix
                # Check bottom elliptical curvature in last 3 rows
                if y > y_bot - 3:
                    ny = (y - (y_bot - 2.2)) / 2.4
                    nx = (x - cx) / max(rx, 0.1)
                    if ny > 0 and (nx * nx + ny * ny > 1.05):
                        continue
                # Vertical outline & cylindrical shading left->right
                if ix == 0 or ix == w - 1:
                    col = ramp[0]
                elif ix == 1:
                    col = ramp[2]
                elif ix in (2, 3):
                    col = ramp[4]
                elif ix == 4:
                    col = ramp[5]  # specular cylindrical highlight band
                elif ix in (5, 6, 7):
                    col = ramp[3]
                elif ix in (8, 9, 10):
                    col = ramp[2]
                else:
                    col = ramp[1]
                c.set(x, y, col)

        # Bottom rim dark outline following ellipse
        for ix in range(1, w - 1):
            x = x0 + ix
            nx = (x - cx) / rx
            yb = int(round((y_bot - 2.2) + 2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            c.set(x, yb, ramp[0])

        # 2) Two embossed rolling hoops/ribs curving slightly across cylinder
        for ry_off in (int(h_body * 0.42), int(h_body * 0.68)):
            for ix in range(1, w - 1):
                x = x0 + ix
                nx = (x - cx) / rx
                curve = int(round(1.1 * math.sqrt(max(0.0, 1.0 - nx * nx))))
                yr = y_top + ry_off + curve
                c.set(x, yr, ramp[5] if ix in (2, 3, 4, 5) else ramp[4])
                c.set(x, yr + 1, ramp[0] if ix > w // 2 else ramp[1])

        # 3) Hazard placard / stencil between the two rolling ribs
        ly = y_top + int(h_body * 0.42) + 3
        lx = x0 + 4
        c.rect(lx, ly, lx + 5, ly + 3, wh[5])
        if label_kind == "flam":
            c.rect(lx + 1, ly + 1, lx + 2, ly + 2, rd[3])
            c.set(lx + 4, ly + 1, kr[2])
        elif label_kind == "chem":
            c.rect(lx + 1, ly + 1, lx + 2, ly + 2, yl[4])
            c.set(lx + 4, ly + 2, bl[3])
        else:
            c.hline(lx + 1, lx + 4, ly + 1, kr[1])
            c.rect(lx + 2, ly + 2, lx + 3, ly + 3, rd[4])

        # 4) Pixel-crisp 6px-tall Elliptical Top Head with raised steel chime & recessed lid!
        insets = (3, 1, 0, 0, 1, 3)
        for dy, ins in enumerate(insets):
            y = y_top + dy
            xl = x0 + ins
            xr = x0 + w - 1 - ins
            for x in range(xl, xr + 1):
                if dy == 0:
                    c.set(x, y, ramp[0])
                elif dy == 5:
                    # Front raised chime lip + dark crease underneath
                    c.set(x, y, ramp[5] if x < cx + 2 else ramp[4])
                    c.set(x, y + 1, ramp[0])
                elif x == xl or x == xr:
                    c.set(x, y, ramp[0])
                elif dy == 1:
                    # Inner back chime shadow
                    if x in (xl + 1, xr - 1):
                        c.set(x, y, ramp[4])
                    else:
                        c.set(x, y, ramp[1])
                elif dy == 4 and (x in (xl + 1, xr - 1)):
                    c.set(x, y, ramp[5])
                else:
                    # Recessed flat drum lid interior
                    c.set(x, y, ramp[4] if x <= cx else ramp[3])

        # Dual steel bung plugs on the elliptical top head
        bx1 = x0 + 4
        bx2 = x0 + w - 5
        c.set(bx1, y_top + 2, st[6])
        c.set(bx1 + 1, y_top + 2, kr[1])
        c.set(bx2, y_top + 3, st[5])

    # Back-Left: Royal-Blue Chemical Drum (x=4..17, y=1..22)
    draw_drum(4, 1, 14, 21, bl, "chem")
    # Back-Right: Hazard-Yellow Solvent Drum (x=30..43, y=1..22)
    draw_drum(30, 1, 14, 21, yl, "haz")
    # Front-Center (overlapping slightly forward): Crimson-Red Oil Drum (x=16..31, y=3..24)
    draw_drum(16, 3, 15, 21, rd, "flam")

    c.save("mo2k-c18-oil-drums-trio")
    return "mo2k-c18-oil-drums-trio", c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c18-ibc-chemical-tk (2x2 = 32x32, Form-Class A)
# Translucent white plastic 1000L industrial IBC chemical tote tank encased in
# a galvanized tubular steel grid cage on a pallet.
# ---------------------------------------------------------------------------
def gen_ibc_chemical_tk() -> tuple[str, Image.Image]:
    c = Canvas(2, 2)
    st = P["steel"]
    kr = P["kuro"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    rd = P["red"]
    yl = P["yellow"]
    bl = P["blue"]

    c.ground_shadow(4, 28, 29, 2)

    # Heavy Galvanized Steel 4-Way Forklift Pallet Base (x=3..28, y=25..29)
    c.box(3, 25, 28, 29, kr[0], st[3])
    c.hline(4, 27, 25, st[5])
    # Three dark forklift entry tunnels (left/center recess, right recess)
    c.rect(6, 27, 11, 28, kr[0])
    c.rect(20, 27, 25, 28, kr[0])
    # Sturdy corner & center pallet blocks
    for bx in (4, 14, 26):
        c.rect(bx, 26, bx + 1, 28, st[4])

    # --- Class A Cubic 1000L HDPE Inner Tank + Galvanized Tubular Cage (x=3..28, y=3..25) ---
    # Strictly parallel vertical left/right walls at x=3 and x=28!
    c.box(3, 3, 28, 25, st[1], cw[4])

    # Top 3/4 Horizontal Plane (y=3..10: 8px deep rectangular top face!)
    c.rect(4, 4, 27, 9, cw[5])
    c.hline(4, 27, 4, cw[3])
    # Molded structural cross-channels on HDPE top
    c.hline(5, 26, 6, cw[3])
    c.hline(5, 26, 7, wh[6])
    # Central circular crimson screw-cap fill port (6x4 ellipse at x=13..18, y=5..8)
    c.rect(13, 5, 18, 8, rd[2])
    c.rect(14, 5, 17, 7, rd[4])
    c.hline(14, 16, 5, rd[5])
    c.set(22, 6, yl[4])  # breather vent plug
    # Galvanized tubular top tie-bars crossing front-to-back (x=9, x=22)
    for tx in (9, 22):
        c.vline(tx, 3, 10, st[5])
        c.vline(tx + 1, 4, 9, cw[2])
    # Bright front top horizontal cage tube (y=10) + eave shadow (y=11)
    c.hline(3, 28, 3, st[2])
    c.hline(4, 27, 10, st[6])
    c.hline(4, 27, 11, cw[1])

    # Front Vertical Face: Translucent HDPE bladder showing ~65% pale-cyan chemical fill!
    # Headspace (y=12..15): milky translucent white
    c.rect(4, 12, 27, 15, cw[4])
    c.vline(5, 12, 15, wh[6])
    # Liquid meniscus line (y=16) & pale blue-cyan translucent chemical body (y=17..24)
    c.hline(4, 27, 16, gl[5])
    c.rect(4, 17, 27, 24, cw[3])
    for y in range(17, 25):
        for x in range(5, 27):
            if (x + y) % 2 == 0:
                c.set(x, y, gl[6])
    c.vline(5, 17, 24, wh[5])  # soft plastic left highlight
    c.vline(26, 12, 24, cw[2])  # right volume shade

    # Overlaid Galvanized Tubular Steel Grid Cage Bars on Front Face
    for hy in (15, 20):
        c.hline(4, 27, hy, st[5])
        c.hline(4, 27, hy + 1, cw[1])  # subtle bar shadow on bladder
    for vx in (9, 15, 22):
        c.vline(vx, 10, 25, st[5])
        c.set(vx, 10, st[6])
        c.vline(vx + 1, 11, 24, cw[1])
    # Outer vertical tubular corner posts (x=3..4 and x=27..28)
    c.vline(3, 3, 25, st[1])
    c.vline(4, 4, 24, st[5])
    c.vline(27, 4, 24, st[4])
    c.vline(28, 3, 25, st[1])

    # Front Galvanized Sheet-Metal GHS Label Placard (x=11..20, y=12..18)
    c.box(11, 12, 20, 18, st[2], wh[6])
    # Two tiny red-bordered GHS hazard diamonds + black graduation lines
    c.set(13, 14, rd[3])
    c.set(14, 15, yl[4])
    c.set(13, 15, rd[4])
    c.set(17, 14, rd[3])
    c.set(17, 15, bl[4])
    c.hline(12, 19, 17, kr[3])

    # Bottom Center Recessed Discharge Butterfly Valve Nozzle (x=13..18, y=21..26)
    c.box(13, 21, 18, 25, st[1], kr[1])
    c.rect(15, 22, 16, 25, wh[5])
    c.hline(14, 17, 23, bl[4])  # blue valve lever
    c.set(15, 25, rd[4])  # outlet cap

    c.save("mo2k-c18-ibc-chemical-tk")
    return "mo2k-c18-ibc-chemical-tk", c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c18-gas-cylinder-rk (2x3 = 32x48, Form-Class C)
# Chained steel industrial safety cage upright-holding green oxygen,
# maroon acetylene, and grey argon high-pressure gas cylinders.
# ---------------------------------------------------------------------------
def gen_gas_cylinder_rk() -> tuple[str, Image.Image]:
    c = Canvas(2, 3)
    st = P["steel"]
    kr = P["kuro"]
    gr = P["green"]
    mp = P["maple"]
    tl = P["teal"]
    yl = P["yellow"]
    rd = P["red"]
    wh = P["white"]

    c.ground_shadow(4, 28, 44, 2)

    # --- Class C Steel Safety Rack Back Frame & 3/4 Diamond-Plate Floor Tray ---
    # Rear upper crossbar (depth-darkened)
    c.hline(4, 27, 13, st[1])
    c.hline(4, 27, 14, st[2])
    # Floor tray (x=3..28, y=40..45: 4px deep 3/4 steel base plate + front lip)
    c.box(3, 40, 28, 45, kr[0], st[2])
    c.rect(4, 41, 27, 43, st[3])
    c.hline(4, 27, 44, st[5])  # bright front lip of floor skid

    # Helper to draw a tall high-pressure gas cylinder standing inside tray
    def cylinder(x0: int, y_shoulder: int, y_bot: int, w: int, body_ramp: list, collar_ramp: list):
        # Domed ogive shoulder (4px tall)
        for dy in range(4):
            inset = 1 if dy == 0 else 0
            for ix in range(inset, w - inset):
                x = x0 + ix
                if ix == inset or ix == w - 1 - inset:
                    col = collar_ramp[0]
                elif ix <= 2:
                    col = collar_ramp[4] if dy <= 1 else collar_ramp[3]
                else:
                    col = collar_ramp[2] if ix < w - 2 else collar_ramp[1]
                c.set(x, y_shoulder + dy, col)
        c.set(x0 + 2, y_shoulder + 1, collar_ramp[5])  # dome specular glint

        # Main cylindrical tank body
        for y in range(y_shoulder + 4, y_bot + 1):
            for ix in range(w):
                x = x0 + ix
                if ix == 0 or ix == w - 1:
                    col = body_ramp[0]
                elif ix == 1:
                    col = body_ramp[3]
                elif ix == 2:
                    col = body_ramp[4]  # cylindrical highlight stripe
                elif ix == 3:
                    col = body_ramp[3]
                elif ix == 4:
                    col = body_ramp[2]
                else:
                    col = body_ramp[1]
                c.set(x, y, col)
        c.hline(x0 + 1, x0 + w - 2, y_bot, body_ramp[0])

    # 1) Left: Tall Emerald-Green Oxygen Cylinder (x=5..11, width 7, y=9..42)
    cylinder(5, 9, 42, 7, gr, gr)
    # White O2 neck stencil & brass dual-gauge regulator on top (y=3..8)
    c.hline(6, 9, 14, wh[5])
    c.rect(7, 6, 9, 8, yl[3])  # brass valve stem
    c.hline(6, 10, 6, yl[4])
    c.set(8, 5, yl[5])
    # Outlined twin circular regulator pressure dials
    c.box(4, 3, 7, 6, kr[1], wh[6])
    c.set(5, 4, wh[6])
    c.set(6, 4, rd[3])
    c.box(9, 3, 12, 6, kr[1], wh[6])
    c.set(10, 4, wh[6])
    c.set(11, 4, yl[4])

    # 2) Center: Shorter Stout Maroon Acetylene Cylinder (x=12..19, width 8, y=13..42)
    cylinder(12, 13, 42, 8, mp, mp)
    # Hazard diamond sticker on maroon tank
    c.rect(14, 21, 16, 23, yl[4])
    c.set(15, 21, rd[4])
    c.set(15, 22, wh[6])
    # Brass T-valve & outlined regulator gauge (y=7..12)
    c.rect(15, 10, 16, 12, yl[4])
    c.hline(14, 17, 9, yl[5])
    c.box(16, 7, 19, 10, kr[1], wh[6])
    c.set(17, 8, rd[4])
    c.set(18, 9, wh[6])

    # 3) Right: Tall Brushed-Steel Argon Cylinder with Teal Shoulder (x=20..26, width 7, y=9..42)
    cylinder(20, 9, 42, 7, st, tl)
    c.rect(22, 16, 24, 18, wh[5])
    c.set(23, 17, P["blue"][3])
    # Brass flowmeter & outlined gauge dial (y=3..8)
    c.rect(22, 7, 24, 8, st[4])
    c.rect(22, 5, 23, 6, yl[4])
    c.box(23, 3, 26, 6, kr[1], wh[6])
    c.set(24, 4, wh[6])
    c.set(25, 4, rd[3])
    c.set(22, 4, st[6])

    # --- Safety-Yellow Upright Posts, Front Retaining Chain & Twin Welding Hose ---
    for px in (3, 27):
        c.vline(px, 12, 44, kr[0])
        c.vline(px + 1, 12, 44, yl[4] if px == 3 else yl[3])
        c.set(px + 1, 12, yl[5])

    # Mid-level steel divider brackets + taut galvanized steel link safety chain (y=26..28)
    c.set(4, 26, st[5])
    c.set(27, 26, st[5])
    for x in range(5, 27):
        cy = 27 if (8 <= x <= 23) else 26
        tone = st[6] if x % 2 == 0 else st[3]
        c.set(x, cy, tone)
        c.set(x, cy + 1, kr[0])  # crisp chain shadow on cylinders

    # Small yellow/red "DANGER GAS" placard mounted on left upright (x=4..9, y=30..34)
    c.box(4, 30, 9, 34, kr[0], yl[4])
    c.hline(5, 8, 31, rd[3])
    c.hline(5, 7, 33, kr[1])

    # Coiled red/green oxy-acetylene twin hose hung on right side bracket (x=28..30, y=18..28)
    c.hline(28, 30, 18, st[4])
    for hy in range(19, 28):
        c.set(29, hy, rd[4] if hy % 2 == 0 else gr[3])
        c.set(30, hy, rd[2] if hy % 2 == 0 else gr[1])
    c.set(29, 28, kr[0])

    c.save("mo2k-c18-gas-cylinder-rk")
    return "mo2k-c18-gas-cylinder-rk", c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c18-hazard-cabinet (2x3 = 32x48, Form-Class A)
# Bright safety-yellow double-door OSHA flammable liquid steel storage cabinet
# labeled with red flame hazard diamond placards.
# ---------------------------------------------------------------------------
def gen_hazard_cabinet() -> tuple[str, Image.Image]:
    c = Canvas(2, 3)
    yl = P["yellow"]
    rd = P["red"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    wd = P["wood"]

    c.ground_shadow(4, 28, 44, 2)

    # --- Class A Tall Double-Door Steel Cabinet (x=3..28, y=3..44) ---
    # Strictly parallel vertical outer walls at x=3 and x=28!
    c.box(3, 3, 28, 44, yl[0], yl[3])

    # Top 3/4 Horizontal Roof Plane (y=3..9: 7px deep rectangular top face!)
    c.hline(3, 28, 3, yl[0])
    c.rect(4, 4, 27, 8, yl[4])
    c.hline(5, 26, 4, yl[5])
    # Subtle top recessed stiffener seam
    c.box(6, 5, 25, 7, yl[3], yl[4])
    # Bright 1px front roof arris (y=9) + 1px dark eave crease (y=10)
    c.hline(4, 27, 9, yl[5])
    c.hline(4, 27, 10, yl[1])

    # Small crimson safety plunger-can perched on back-left of cabinet roof (x=7..11, y=1..6)
    c.box(7, 2, 11, 6, rd[0], rd[3])
    c.vline(8, 3, 5, rd[5])
    c.hline(8, 10, 2, rd[4])
    c.set(9, 1, yl[5])  # brass flame-arrestor spout
    # Keep front roof surface y=7..9 continuous in front of safety can
    c.hline(5, 26, 7, yl[4])
    c.hline(5, 26, 8, yl[4])
    c.hline(4, 27, 9, yl[5])

    # Front Cabinet Frame & Twin Doors (y=11..42)
    c.vline(4, 11, 42, yl[4])
    c.vline(27, 11, 42, yl[2])
    # Left door (x=5..15) & Right door (x=17..26) with center seam at x=16
    c.rect(5, 11, 15, 41, yl[3])
    c.vline(5, 11, 41, yl[4])
    c.rect(17, 11, 26, 41, yl[3])
    c.vline(26, 11, 41, yl[2])
    c.vline(16, 11, 41, yl[0])  # crisp center door gap

    # External piano/barrel hinges on left & right frames
    for hy in (14, 26, 38):
        c.vline(4, hy, hy + 2, st[5])
        c.vline(27, hy, hy + 2, st[4])

    # Circular louvered flame-arrestor bung vents (upper-left & lower-right)
    for vx, vy in ((7, 13), (22, 37)):
        c.rect(vx, vy, vx + 2, vy + 2, st[3])
        c.set(vx, vy, st[5])
        c.set(vx + 1, vy + 1, kr[1])

    # --- Prominent Red Tilted Flame Hazard Diamond Placard (center chest, y=15..23) ---
    cx, cy = 16, 19
    for dy in range(-4, 5):
        span = 4 - abs(dy)
        for dx in range(-span, span + 1):
            px, py = cx + dx, cy + dy
            if abs(dx) == span:
                c.set(px, py, wh[6] if dy <= 0 else rd[1])
            else:
                c.set(px, py, rd[3] if dx > 0 else rd[4])
    # Bright yellow/white flame icon inside red diamond
    c.vline(16, 17, 20, yl[5])
    c.set(15, 19, yl[4])
    c.set(17, 19, yl[4])
    c.set(16, 20, wh[6])

    # --- Bold "FLAMMABLE" Red-on-White Warning Banner across doors (x=6..25, y=25..29) ---
    c.box(6, 25, 25, 29, rd[2], wh[6])
    # Varied 3px-tall red pixel-typography strokes reading FLAMMABLE across x=7..24
    # F (7..8), L (10), A (12..13), M (15..17), B (19..20), L (22), E (24)
    c.vline(7, 26, 28, rd[3])
    c.set(8, 26, rd[3])
    c.set(8, 27, rd[2])
    c.vline(10, 26, 28, rd[3])
    c.set(11, 28, rd[2])
    c.vline(12, 27, 28, rd[3])
    c.set(13, 26, rd[3])
    c.vline(13, 27, 28, rd[2])
    c.vline(15, 26, 28, rd[3])
    c.set(16, 27, rd[3])
    c.vline(17, 26, 28, rd[3])
    c.vline(19, 26, 28, rd[3])
    c.set(20, 26, rd[2])
    c.set(20, 28, rd[2])
    c.vline(22, 26, 28, rd[3])
    c.vline(24, 26, 28, rd[3])
    c.hline(9, 22, 31, rd[2])  # secondary "KEEP FIRE AWAY" red sub-line

    # Recessed Silver 3-Point Paddle Handle & Keylock on right door (x=18..20, y=33..37)
    c.box(18, 33, 20, 37, kr[1], st[5])
    c.set(19, 34, st[6])
    c.set(19, 36, kr[0])

    # Liquid-tight lower containment sill & dark toe-kick base with leveling feet (y=42..44)
    c.hline(4, 27, 42, yl[4])
    c.rect(4, 43, 27, 44, kr[1])
    c.set(5, 44, st[5])
    c.set(26, 44, st[5])

    c.save("mo2k-c18-hazard-cabinet")
    return "mo2k-c18-hazard-cabinet", c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c18-eye-wash-safety (2x3 = 32x48, Form-Class C)
# High-visibility safety-green and yellow industrial emergency eyewash bowl
# and overhead drench shower pole with green cross sign.
# ---------------------------------------------------------------------------
def gen_eye_wash_safety() -> tuple[str, Image.Image]:
    c = Canvas(2, 3)
    gr = P["green"]
    yl = P["yellow"]
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    rd = P["red"]

    c.ground_shadow(8, 24, 44, 2)

    # --- Class C 3/4 Bolted Floor Mounting Flange (x=9..20, y=41..45) ---
    c.ellipse_fill(14.5, 43.0, 5.5, 2.2, gr[1])
    c.ellipse_fill(14.5, 42.5, 5.0, 1.8, gr[3])
    for bx in (10, 19):
        c.set(bx, 42, st[6])
        c.set(bx, 43, st[4])

    # --- Main Vertical Safety-Yellow & Galvanized Standpipe (x=13..15, y=3..42) ---
    for y in range(4, 43):
        c.set(13, y, yl[5] if y % 6 != 0 else st[6])
        c.set(14, y, yl[3] if y % 6 != 0 else st[4])
        c.set(15, y, yl[1] if y % 6 != 0 else st[2])
        c.set(12, y, yl[0] if y > 20 else kr[0])

    # --- Overhead Drench Shower Pipe Arch & Flared Yellow Conical Hood (y=2..11) ---
    c.hline(13, 21, 2, kr[0])
    c.hline(13, 21, 3, st[6])
    c.hline(14, 21, 4, st[3])
    c.hline(16, 20, 5, kr[0])
    c.vline(22, 3, 5, kr[0])
    c.vline(21, 3, 5, st[4])
    # Outlined flared safety-yellow conical shower head (x=17..25, y=6..11) with 3/4 elliptical mouth!
    c.hline(19, 23, 5, yl[0])
    c.hline(19, 23, 6, yl[5])
    c.set(18, 6, yl[0])
    c.set(24, 6, yl[0])
    c.hline(18, 24, 7, yl[4])
    c.set(18, 7, yl[5])
    c.set(17, 7, yl[0])
    c.set(25, 7, yl[0])
    c.hline(17, 25, 8, yl[3])
    c.set(17, 8, yl[5])
    c.set(16, 8, yl[0])
    c.set(26, 8, yl[0])
    # 3/4 Elliptical underside spray plate (y=9..11)
    c.hline(16, 26, 9, yl[0])
    c.hline(17, 25, 9, gr[3])
    c.set(19, 9, wh[6])
    c.set(21, 9, wh[6])
    c.set(23, 9, wh[6])
    c.hline(17, 25, 10, yl[0])

    # Stainless Pull-Rod & Triangular Grab Handle hanging on left (x=8..11, y=4..20)
    c.hline(9, 12, 4, st[5])
    c.vline(9, 4, 16, st[5])
    # Open triangular pull handle (y=16..20)
    c.line(9, 16, 7, 20, st[6])
    c.line(9, 16, 11, 20, st[4])
    c.hline(7, 11, 20, st[5])

    # --- High-Visibility Emerald-Green First-Aid Cross Safety Sign (x=11..19, y=13..20) ---
    c.box(11, 13, 19, 20, gr[0], wh[6])
    c.rect(12, 14, 18, 19, gr[3])
    c.vline(12, 14, 19, gr[4])
    # Crisp white first-aid cross centered at (15, 16..17)
    c.hline(13, 17, 16, wh[6])
    c.hline(13, 17, 17, wh[6])
    c.vline(15, 15, 18, wh[6])

    # --- Projecting Mid-Height Round Eyewash Basin Bowl (x=14..26, y=24..33) ---
    # Bracket arm & chrome drain trap underneath
    c.hline(15, 19, 28, st[4])
    c.hline(15, 20, 35, st[4])
    c.vline(20, 32, 35, st[5])
    c.vline(21, 32, 35, st[2])

    #Pixel-crisp round safety-yellow eyewash bowl (x=15..26, y=24..32) with 3/4 elliptical top!
    bowl_rows = [
        (24, 18, 23, "top_edge"),
        (25, 16, 25, "rim_back"),
        (26, 15, 26, "basin"),
        (27, 15, 26, "basin"),
        (28, 16, 25, "rim_front"),
        (29, 15, 26, "belly_hi"),
        (30, 16, 25, "belly_mid"),
        (31, 17, 24, "belly_lo"),
        (32, 19, 22, "bot_edge"),
    ]
    for by, xl, xr, kind in bowl_rows:
        for bx in range(xl, xr + 1):
            if kind in ("top_edge", "bot_edge") or bx in (xl, xr):
                c.set(bx, by, yl[0])
            elif kind == "rim_back":
                c.set(bx, by, yl[4] if bx in (xl + 1, xr - 1) else yl[2])
            elif kind == "basin":
                c.set(bx, by, yl[5] if bx == xl + 1 else (yl[3] if bx == xr - 1 else yl[1]))
            elif kind == "rim_front":
                c.set(bx, by, yl[5] if bx <= 22 else yl[4])
            elif kind == "belly_hi":
                c.set(bx, by, yl[4] if bx <= 21 else yl[3])
            elif kind == "belly_mid":
                c.set(bx, by, yl[3] if bx <= 21 else yl[2])
            else:
                c.set(bx, by, yl[2])
    # Twin green/white flip-top eyewash spray nozzles inside shadowed basin
    for nx in (18, 22):
        c.set(nx, 27, st[5])
        c.set(nx, 26, gr[4])
        c.set(nx + 1, 26, wh[6])

    # Right-side yellow/red "PUSH" activation flag paddle (x=26..29, y=27..30)
    c.box(26, 27, 29, 30, yl[0], yl[4])
    c.set(27, 28, rd[3])
    c.set(28, 29, kr[1])

    c.save("mo2k-c18-eye-wash-safety")
    return "mo2k-c18-eye-wash-safety", c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c18-hardhat-vest-rk (3x2 = 48x32, Form-Class C)
# Jobsite safety rack neatly hanging white & yellow construction hardhats,
# neon reflective safety vests, and work gloves.
# ---------------------------------------------------------------------------
def gen_hardhat_vest_rk() -> tuple[str, Image.Image]:
    c = Canvas(3, 2)
    st = P["steel"]
    kr = P["kuro"]
    wh = P["white"]
    cw = P["coolwhite"]
    yl = P["yellow"]
    fo = P["foliage"]
    or_ = P["orange"]
    gr = P["green"]
    bl = P["blue"]
    cd = P["cedar"]
    wd = P["wood"]

    c.ground_shadow(4, 44, 29, 2)

    # --- Class C Tubular Steel Freestanding Rack Frame (x=3..44, y=2..29) ---
    # Depth-offset 3/4 sled feet (back end y=25 darker, front end y=29 brighter)
    for fx in (3, 41):
        c.line(fx + 2, 25, fx, 29, kr[1])
        c.line(fx + 3, 25, fx + 1, 29, st[4])
        c.set(fx + 1, 29, st[6])
        c.set(fx, 29, kr[0])

    # Lower 3/4 Slatted Boot/Gear Shelf (x=5..42, y=24..28: 4px deep plane!)
    c.rect(5, 25, 42, 27, st[2])
    c.hline(5, 42, 25, kr[1])
    for sx in range(7, 42, 3):
        c.vline(sx, 25, 27, st[4])
    c.hline(5, 42, 28, st[5])  # bright front rail

    # Vertical tubular steel side posts (x=5..6 and x=41..42, y=3..28)
    for px in (5, 41):
        c.vline(px, 3, 28, kr[0])
        c.vline(px + 1, 3, 28, st[5] if px == 5 else st[4])

    # Top Safety-Green & White Header Signboard (x=5..42, y=2..5)
    c.box(5, 2, 42, 5, gr[0], gr[3])
    c.hline(6, 41, 2, wh[6])
    # Tiny green/white safety cross badge on left + crisp white pixel motif
    c.rect(7, 3, 9, 4, wh[6])
    c.set(8, 3, gr[4])
    for tx in range(12, 39, 2):
        c.set(tx, 3, wh[6])
        if tx % 4 == 0:
            c.set(tx, 4, gr[5])

    # --- Upper Helmet Peg Shelf & 4 Domed 3D Construction Hardhats (y=6..12) ---
    c.hline(7, 40, 11, st[4])
    c.hline(7, 40, 12, kr[0])

    def hardhat(x0: int, kind: str):
        # 7px wide x 5px tall domed 3D safety helmet with front peak visor
        if kind == "white":
            c_hi, c_mid, c_sh, c_out, badge = wh[6], cw[4], cw[2], cw[0], gr[3]
        else:
            c_hi, c_mid, c_sh, c_out, badge = yl[5], yl[4], yl[2], yl[0], kr[1]
        c.hline(x0 + 2, x0 + 4, 6, c_out)
        c.hline(x0 + 1, x0 + 5, 7, c_mid)
        c.set(x0 + 2, 7, c_hi)
        c.rect(x0 + 1, 8, x0 + 5, 9, c_mid)
        c.vline(x0 + 2, 7, 9, c_hi)  # crown ridge highlight
        c.vline(x0 + 5, 8, 9, c_sh)
        c.vline(x0, 8, 10, c_out)
        c.vline(x0 + 6, 8, 10, c_out)
        c.set(x0 + 3, 8, badge)  # tiny safety emblem on front
        # Projecting front brim visor (y=10)
        c.hline(x0 + 1, x0 + 5, 10, c_hi)
        c.set(x0 + 5, 10, c_mid)

    hardhat(8, "white")
    hardhat(16, "white")
    hardhat(25, "yellow")
    hardhat(33, "yellow")

    # --- Hanging Rod & 3 Neon High-Visibility Reflective Vests + Gloves (y=13..24) ---
    c.hline(7, 40, 13, st[5])

    def safety_vest(x0: int, mode: str):
        # 8px wide x 10px tall hanging sleeveless high-vis vest (y=14..23)
        if mode == "lime":
            v_hi, v_mid, v_sh, v_out = fo[6], fo[5], fo[4], fo[1]
        elif mode == "orange":
            v_hi, v_mid, v_sh, v_out = or_[5], or_[4], or_[3], or_[0]
        else:
            v_hi, v_mid, v_sh, v_out = yl[5], yl[4], yl[3], yl[0]

        c.set(x0 + 3, 13, st[6])  # coat hook
        # Sleeveless vest torso & shoulder straps
        c.rect(x0 + 1, 14, x0 + 6, 22, v_mid)
        c.vline(x0, 16, 22, v_out)
        c.vline(x0 + 7, 16, 22, v_out)
        c.clear(x0, 15)
        c.clear(x0 + 7, 15)
        c.hline(x0 + 1, x0 + 6, 23, v_out)
        # V-neck dark collar cutout & vertical front zipper line
        c.rect(x0 + 3, 14, x0 + 4, 15, kr[1])
        c.set(x0 + 3, 16, kr[1])
        c.vline(x0 + 3, 17, 22, kr[2])
        # Vivid neon left highlight & right shade
        c.vline(x0 + 1, 14, 22, v_hi)
        c.vline(x0 + 6, 15, 22, v_sh)
        # Crisp high-vis silver-white retroreflective bands (1 waist band + shoulder ticks)
        c.set(x0 + 2, 16, wh[6])
        c.set(x0 + 5, 16, cw[4])
        c.hline(x0 + 1, x0 + 6, 20, wh[6])
        c.set(x0 + 3, 20, kr[2])  # zipper split through reflective stripe

    safety_vest(8, "lime")
    safety_vest(17, "orange")
    safety_vest(26, "yellow")

    # Right hook (x=35..40): Hanging leather/blue-cuff work gloves & ear defenders
    c.set(37, 13, st[6])
    # Pair of work gloves
    c.rect(35, 14, 37, 16, bl[3])  # blue safety cuff
    c.rect(35, 17, 37, 20, cd[5])  # tan cowhide palm/fingers
    c.set(38, 15, bl[4])
    c.rect(38, 17, 39, 20, cd[4])
    # Yellow earmuff hearing protector on lower peg
    c.hline(36, 39, 21, kr[1])
    c.rect(35, 22, 36, 23, yl[4])
    c.rect(39, 22, 40, 23, yl[4])

    # Bottom Grate Shelf Gear: Pair of brown steel-toe work boots + blue glove carton
    c.rect(9, 24, 11, 27, wd[3])
    c.hline(9, 12, 27, kr[1])
    c.rect(13, 24, 15, 27, wd[4])
    c.hline(13, 16, 27, kr[1])
    c.box(28, 24, 34, 27, bl[1], bl[4])
    c.hline(29, 33, 25, wh[6])

    c.save("mo2k-c18-hardhat-vest-rk")
    return "mo2k-c18-hardhat-vest-rk", c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c18-industrial-pipe (3x2 = 48x32, Form-Class C)
# Heavy industrial steel steam-and-water pipe manifold fitted with crimson
# wheel shutoff valves, brass pressure gauges, and flange bolts.
# ---------------------------------------------------------------------------
def gen_industrial_pipe() -> tuple[str, Image.Image]:
    c = Canvas(3, 2)
    st = P["steel"]
    kr = P["kuro"]
    rd = P["red"]
    yl = P["yellow"]
    or_ = P["orange"]
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]

    c.ground_shadow(3, 45, 29, 2)

    # --- Class C 3/4 Steel Saddle Skid Supports Bolted to Floor (y=23..29) ---
    for sx in (8, 34):
        # 3/4 base plate & saddle web
        c.rect(sx, 24, sx + 5, 28, st[2])
        c.hline(sx - 1, sx + 6, 28, st[4])
        c.hline(sx - 1, sx + 6, 29, kr[0])
        c.set(sx, 28, st[6])
        c.set(sx + 5, 28, st[6])
        c.vline(sx + 2, 24, 27, st[4])

    # Helper for horizontal 3D cylindrical steel pipe
    def hpipe(x0: int, x1: int, y0: int, diam: int, tint: str = "steel"):
        ramp = bl if tint == "blue" else st
        for dy in range(diam):
            y = y0 + dy
            if dy == 0 or dy == diam - 1:
                col = ramp[0] if tint == "blue" else kr[1]
            elif dy == 1:
                col = ramp[4] if tint == "blue" else st[5]
            elif dy == 2:
                col = ramp[5] if tint == "blue" else st[6]
            elif dy == 3:
                col = ramp[3] if tint == "blue" else st[4]
            else:
                col = ramp[2] if tint == "blue" else st[2]
            c.hline(x0, x1, y, col)

    # Helper for vertical 3D cylindrical riser pipe
    def vpipe(x0: int, y0: int, y1: int, diam: int):
        for dx in range(diam):
            x = x0 + dx
            if dx == 0 or dx == diam - 1:
                col = kr[1]
            elif dx == 1:
                col = st[6]
            elif dx == 2:
                col = st[4]
            else:
                col = st[2]
            c.vline(x, y0, y1, col)

    # Helper for heavy bolted vertical pipe flange ring
    def vflange(x: int, y_mid: int, r: int):
        c.vline(x, y_mid - r, y_mid + r, kr[1])
        c.vline(x + 1, y_mid - r, y_mid + r, st[5])
        c.vline(x + 2, y_mid - r, y_mid + r, st[2])
        for by in (y_mid - r + 1, y_mid, y_mid + r - 1):
            c.set(x + 1, by, st[6])

    # --- Upper Secondary Bypass Manifold & Three Vertical Risers ---
    vpipe(9, 8, 20, 5)
    vpipe(22, 8, 20, 5)
    vpipe(35, 8, 20, 5)
    hpipe(9, 39, 9, 5, "steel")
    # Horizontal bolted collar flanges on risers
    for rx in (9, 22, 35):
        c.hline(rx - 1, rx + 5, 14, st[5])
        c.hline(rx - 1, rx + 5, 15, kr[1])

    # Copper/brass pressure-relief bypass loop between left & center risers (x=14..21, y=13..17)
    c.hline(14, 21, 15, or_[4])
    c.hline(14, 21, 16, or_[2])
    c.vline(17, 13, 15, or_[4])

    # --- Main Heavy Horizontal Header Pipe (x=2..45, y=18..24, 7px thick!) ---
    hpipe(2, 45, 18, 7, "steel")
    # Industrial color-coded flow identification bands (blue water + yellow steam stripe)
    c.rect(5, 19, 7, 23, bl[3])
    c.hline(5, 7, 20, bl[5])
    c.rect(40, 19, 42, 23, yl[3])
    c.hline(40, 42, 20, yl[5])

    # Bolted heavy end & joint flanges along main header
    vflange(2, 21, 4)
    vflange(15, 21, 4)
    vflange(30, 21, 4)
    vflange(43, 21, 4)

    # --- Two Round White-Dial Brass Pressure Gauges on Top (Left & Center) ---
    for gx in (8, 21):
        c.rect(gx + 2, 7, gx + 3, 8, yl[3])  # brass siphon stem
        # 7x6 circular brass bezel + white dial face + red needle
        c.box(gx, 1, gx + 6, 6, yl[0], wh[6])
        c.clear(gx, 1)
        c.clear(gx + 6, 1)
        c.clear(gx, 6)
        c.clear(gx + 6, 6)
        c.hline(gx + 1, gx + 5, 1, yl[4])
        c.hline(gx + 1, gx + 5, 6, yl[2])
        c.vline(gx, 2, 5, yl[4])
        c.vline(gx + 6, 2, 5, yl[2])
        # Crisp white dial & diagonal red pressure needle
        c.rect(gx + 1, 2, gx + 5, 5, wh[6])
        c.set(gx + 5, 2, cw[3])
        c.set(gx + 3, 4, kr[1])
        if gx == 21:
            c.set(gx + 2, 3, rd[4])
            c.set(gx + 2, 2, rd[3])
        else:
            c.set(gx + 4, 3, rd[3])
            c.set(gx + 5, 2, rd[3])

    # --- Valve 1: Top-Mounted 3/4 Elliptical Crimson Handwheel on Right Riser (x=33..41, y=4..8) ---
    c.rect(36, 7, 38, 9, yl[3])  # brass stem
    c.ellipse_fill(37.0, 5.5, 4.2, 2.0, rd[0])
    c.ellipse_fill(37.0, 5.5, 3.3, 1.3, rd[4])
    c.set(35, 5, rd[5])
    c.set(37, 5, yl[5])  # center brass wheel nut

    # --- Valve 2: Iconic Front-Facing Spoked Crimson Shutoff Wheel (x=20..28, y=14..22) ---
    wcx, wcy = 24, 18
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r2 = dx * dx + dy * dy
            if 10 <= r2 <= 20:
                if r2 >= 16:
                    c.set(wcx + dx, wcy + dy, rd[0])
                else:
                    c.set(wcx + dx, wcy + dy, rd[5] if (dx + dy < 0) else rd[3])
    # Four internal spokes & brass center nut
    for sdx, sdy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, 0), (1, 0), (0, -1), (0, 1)):
        c.set(wcx + sdx, wcy + sdy, rd[3])
    c.set(wcx, wcy, yl[5])

    c.save("mo2k-c18-industrial-pipe")
    return "mo2k-c18-industrial-pipe", c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c18-parts-bin-rack (3x3 = 48x48, Form-Class A)
# Workshop steel louvered shelving rack packed with rows of neatly sorted
# blue, red, and yellow stackable plastic hardware parts bins.
# ---------------------------------------------------------------------------
def gen_parts_bin_rack() -> tuple[str, Image.Image]:
    c = Canvas(3, 3)
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    rd = P["red"]
    yl = P["yellow"]
    tl = P["teal"]
    or_ = P["orange"]
    cd = P["cedar"]
    gr = P["green"]
    wh = P["white"]

    c.ground_shadow(3, 45, 45, 2)

    # --- Class A Workshop Steel Louvered Rack (x=2..45, y=3..45) ---
    # Strictly parallel vertical outer steel angle-iron posts at x=2..3 and x=44..45!
    c.box(2, 3, 45, 45, kr[0], kr[1])

    # Top 3/4 Horizontal Steel Shelf Cap (y=3..9: 7px deep rectangular top face!)
    c.rect(3, 4, 44, 8, st[4])
    c.hline(4, 38, 4, st[5])
    c.hline(4, 43, 6, st[3])  # welded panel seam
    c.hline(3, 44, 9, st[6])  # crisp 1px bright front top arris
    c.hline(3, 44, 10, kr[0])  # 1px deep under-cap eave shadow

    # Spare kraft bolt cartons & green metal tray perched on top shelf (y=1..7)
    c.box(6, 2, 14, 7, cd[1], cd[4])
    c.hline(7, 13, 3, cd[5])
    c.rect(9, 4, 12, 5, wh[5])
    c.box(15, 3, 21, 7, cd[1], cd[3])
    c.hline(16, 20, 4, cd[5])
    c.box(32, 3, 40, 7, gr[0], gr[3])
    c.hline(33, 39, 4, gr[4])
    c.set(35, 5, st[6])
    c.set(37, 5, yl[5])

    # Left & Right Vertical Slotted Angle-Iron Upright Posts (x=2..3 and x=44..45, y=10..45)
    for y in range(10, 45):
        c.set(2, y, kr[0])
        c.set(3, y, st[5] if y % 3 != 0 else st[2])
        c.set(44, y, st[4] if y % 3 != 0 else st[1])
        c.set(45, y, kr[0])

    # Helper to draw one 3D open-front stackable plastic hopper bin
    # Shows open dark top scoop mouth with glinting bolts/nuts + angled front lip + white index card!
    def hopper_bin(x0: int, y0: int, w: int, h: int, ramp: list, metal_kind: str):
        # Side rims flanking open scoop mouth (rows y0..y0+1)
        c.rect(x0, y0, x0 + w - 1, y0 + h - 1, ramp[3])
        c.vline(x0, y0, y0 + h - 1, ramp[4])
        c.vline(x0 + w - 1, y0, y0 + h - 1, ramp[1])
        c.hline(x0, x0 + w - 1, y0 + h - 1, ramp[0])

        # Open scooped mouth interior at top 2 rows (y0..y0+1)
        c.rect(x0 + 1, y0, x0 + w - 2, y0 + 1, kr[1])
        # Glinting hardware parts peeking inside the open bin mouth!
        m_hi = st[6] if metal_kind == "steel" else yl[5]
        m_lo = st[4] if metal_kind == "steel" else yl[3]
        for mx in range(x0 + 1, x0 + w - 1):
            if (mx + y0) % 2 == 0:
                c.set(mx, y0 + 1, m_hi)
            else:
                c.set(mx, y0 + 1, m_lo)

        # Bright angled front hopper lip (y0 + 2)
        c.hline(x0, x0 + w - 2, y0 + 2, ramp[5])
        c.set(x0 + w - 1, y0 + 2, ramp[3])

        # Crisp white index label card centered on front lip (y0 + 4)
        lw = max(3, w - 4)
        lx = x0 + (w - lw) // 2
        ly = y0 + 4 if h >= 7 else y0 + 3
        c.hline(lx, lx + lw - 1, ly, wh[6])
        if h >= 8:
            c.hline(lx, lx + lw - 1, ly + 1, P["coolwhite"][3])

    # --- 4 Horizontal Shelves Packed with Color-Coded Plastic Hardware Bins ---
    # 5 columns across x=4..42 (each 7px wide + 1px dark louvered gap: 4, 12, 20, 28, 36)
    cols5 = (4, 12, 20, 28, 36)

    # Tier 1 (y=11..17): 5 Royal-Blue Parts Bins (M6/M8 Steel Bolts)
    for i, bx in enumerate(cols5):
        hopper_bin(bx, 11, 7, 7, bl, "steel" if i % 2 == 0 else "brass")
    c.hline(4, 43, 18, st[5])

    # Tier 2 (y=19..25): 5 Crimson-Red Parts Bins (Brass Fittings & Washers)
    for i, bx in enumerate(cols5):
        hopper_bin(bx, 19, 7, 7, rd, "brass" if i % 2 == 0 else "steel")
    c.hline(4, 43, 26, st[5])

    # Tier 3 (y=27..33): 5 Safety-Yellow Parts Bins (Hex Nuts & Anchors)
    for i, bx in enumerate(cols5):
        hopper_bin(bx, 27, 7, 7, yl, "steel")
    c.hline(4, 43, 34, st[5])

    # Tier 4 (y=35..42): 4 Extra-Wide Bulk Bottom Bins (9px wide each: x=4, 14, 24, 34)
    bulk_specs = [
        (4, tl, "steel"),
        (14, tl, "brass"),
        (24, bl, "steel"),
        (34, or_, "brass"),
    ]
    for bx, bramp, mk in bulk_specs:
        hopper_bin(bx, 35, 9, 8, bramp, mk)

    # Heavy Bottom Steel Plinth & Floor Feet (y=43..45)
    c.hline(3, 44, 43, st[5])
    c.hline(3, 44, 44, st[2])
    c.hline(2, 45, 45, kr[0])

    c.save("mo2k-c18-parts-bin-rack")
    return "mo2k-c18-parts-bin-rack", c.img


# ---------------------------------------------------------------------------
# Build 4x Labeled QA Preview Sheet -> preview_4x.png
# ---------------------------------------------------------------------------
ITEMS_META = [
    ("mo2k-c18-tool-chest-red", "2x2 [A] Tool Chest Red", gen_tool_chest_red),
    ("mo2k-c18-tool-pegboard-wk", "3x3 [A] Pegboard Bench", gen_tool_pegboard_wk),
    ("mo2k-c18-oil-drums-trio", "3x2 [A] Oil Drums Trio", gen_oil_drums_trio),
    ("mo2k-c18-ibc-chemical-tk", "2x2 [A] IBC Chem Tote", gen_ibc_chemical_tk),
    ("mo2k-c18-gas-cylinder-rk", "2x3 [C] Gas Cylinder Rack", gen_gas_cylinder_rk),
    ("mo2k-c18-hazard-cabinet", "2x3 [A] Hazard Cabinet", gen_hazard_cabinet),
    ("mo2k-c18-eye-wash-safety", "2x3 [C] Eyewash Shower", gen_eye_wash_safety),
    ("mo2k-c18-hardhat-vest-rk", "3x2 [C] Hardhat Vest Rack", gen_hardhat_vest_rk),
    ("mo2k-c18-industrial-pipe", "3x2 [C] Pipe Manifold", gen_industrial_pipe),
    ("mo2k-c18-parts-bin-rack", "3x3 [A] Parts Bin Rack", gen_parts_bin_rack),
]


def build_preview(rendered: list[tuple[str, str, Image.Image]]):
    cols = 5
    rows = 2
    cell_w = 264
    cell_h = 296
    pad = 16
    header_h = 36
    sw = pad * 2 + cols * cell_w
    sh = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sw, sh), (34, 36, 46, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 11),
        "Modern Objects 2000 - c18_b03 (4x QA Sheet | Fable-City Locked | Form-Class A/C 3/4)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (pid, label, img) in enumerate(rendered):
        r = idx // cols
        col = idx % cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + r * cell_h

        dr.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 5, cy0 + cell_h - 5],
            fill=(48, 50, 64, 255),
            outline=(84, 88, 106, 255),
        )

        # 1x native thumbnail in dedicated top-right header strip (no overlap with 4x!)
        tx = cx0 + cell_w - img.width - 12
        ty = cy0 + 8
        dr.rectangle(
            [tx - 3, ty - 2, tx + img.width + 2, ty + img.height + 2],
            fill=(38, 40, 52, 255),
            outline=(70, 74, 90, 255),
        )
        sheet.alpha_composite(img, (tx, ty))
        dr.text((cx0 + 12, cy0 + 12), "1x ->", fill=(148, 154, 162, 255), font=font)

        # Subtle checkerboard behind 4x sprite to reveal clean binary alpha silhouette
        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx0 + (cell_w - up.width) // 2
        sy = cy0 + 58 + (192 - up.height) // 2
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (58, 60, 76, 255) if ((bx // 8 + by // 8) % 2 == 0) else (50, 52, 66, 255)
                dr.rectangle(
                    [sx + bx, sy + by, min(sx + up.width - 1, sx + bx + 7), min(sy + up.height - 1, sy + by + 7)],
                    fill=chk,
                )
        sheet.alpha_composite(up, (sx, sy))

        dr.text((cx0 + 12, cy0 + cell_h - 38), label, fill=(242, 232, 196, 255), font=font)
        dr.text(
            (cx0 + 12, cy0 + cell_h - 22),
            f"{pid} ({img.width}x{img.height}px)",
            fill=(168, 174, 176, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main():
    rendered: list[tuple[str, str, Image.Image]] = []
    for pid, label, fn in ITEMS_META:
        out_id, img = fn()
        assert out_id == pid
        rendered.append((pid, label, img))
    build_preview(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
