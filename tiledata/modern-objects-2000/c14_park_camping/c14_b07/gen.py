#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c14_b07 (호수·강변·낚시·보트·한강 피크닉 10종)
Blank-slate 1-Pass pixel art generator locked 100% to fable-city.json.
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, cols in data["ramps"].items():
        ramps[name] = [hex_to_rgba(c) for c in cols]
        for c in ramps[name]:
            if (c[0], c[1], c[2]) != (0, 0, 0):
                allowed.add((c[0], c[1], c[2]))
    return ramps, allowed


P, ALLOWED_RGB = load_palette()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int):
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, col)

    def outline_auto(self, col: tuple[int, int, int, int], x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
        """Add 4-neighbor outer silhouette pixels where currently transparent."""
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = [[self.get(x, y)[3] > 0 for x in range(self.w)] for y in range(self.h)]
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                if snap[y][x]:
                    continue
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny][nx]:
                        self.set(x, y, col)
                        break


# ---------------------------------------------------------------------------
# 1. mo2k-c14-hangang-mat-set (3x2 = 48x32, Form-Class C)
#    Iconic Seoul Han-River park picnic blanket laid with fried chicken box,
#    cups, guitar, and a mini pastel shade tent
# ---------------------------------------------------------------------------
def gen_hangang_mat_set() -> Image.Image:
    c = Canvas(3, 2)
    ink = P["ink"]
    blue = P["blue"]
    white = P["white"]
    cw = P["coolwhite"]
    teal = P["teal"]
    cream = P["cream"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    navy = P["navy"]
    tarmac = P["tarmac"]

    # Ground contact shadow under mat & tent
    c.rect(5, 29, 45, 30, tarmac[0])
    c.hline(3, 22, 19, tarmac[0])

    # Han-River checkered waterproof picnic mat (x=4..44, y=13..28)
    c.rect(4, 13, 44, 28, cw[3])  # silver-grey waterproof trim border
    c.hline(4, 44, 13, cw[4])
    c.vline(4, 13, 28, cw[4])
    c.hline(4, 44, 28, navy[1])   # 1px front edge thickness of foam mat
    c.vline(44, 14, 28, cw[1])
    # Sky-blue & cream gingham checker interior (x=6..42, y=14..26)
    for y in range(14, 27):
        for x in range(6, 43):
            bx = ((x - 6) // 3) % 2
            by = ((y - 14) // 2) % 2
            if bx == 0 and by == 0:
                col = white[6] if (x + y) % 3 else white[5]
            elif bx == 1 and by == 1:
                col = blue[4] if y < 23 else blue[3]
            else:
                col = blue[5]
            c.set(x, y, col)
    # Corner stake grommets on mat
    for gx, gy in ((5, 14), (43, 14), (5, 27), (43, 27)):
        c.set(gx, gy, P["steel"][2])

    # Mini pastel pop-up shade tent on upper-left (x=2..21, y=2..18)
    # Tent dome roof & 3/4 top arch
    for y in range(2, 18):
        for x in range(3, 21):
            dx = (x - 11.5) / 9.2
            dy = (y - 14.2) / 11.8
            if y <= 14 and dx * dx + dy * dy <= 1.0:
                if y < 6:
                    col = teal[5] if x < 14 else teal[4]
                elif y < 11:
                    col = teal[4] if x < 15 else teal[3]
                else:
                    col = teal[3]
                # Crisp twin fiberglass rib seams on pastel dome
                if int(round(abs(x - 11.5))) == 4 and y >= 4:
                    col = cream[5]
                c.set(x, y, col)
    # Tent rear base skirt (y=15..17)
    c.rect(3, 14, 20, 17, teal[3])
    # Cream arch trim along front opening (3/4 open doorway x=5..18, y=7..17)
    for y in range(7, 18):
        for x in range(5, 19):
            dx = (x - 11.5) / 6.8
            dy = (y - 16.5) / 9.2
            dist = dx * dx + dy * dy
            if 0.74 <= dist <= 1.04 and y <= 17:
                c.set(x, y, cream[5] if y < 12 else cream[4])
            elif dist < 0.74 and y <= 17:
                if y < 14:
                    c.set(x, y, navy[1] if x < 12 else navy[0])
                else:
                    c.set(x, y, cream[3] if (x + y) % 2 == 0 else cream[4])
    # Cute yellow & pink throw pillows inside tent
    c.rect(7, 13, 11, 15, yellow[4])
    c.hline(7, 11, 13, yellow[5])
    c.hline(7, 11, 15, yellow[2])
    c.rect(12, 14, 15, 16, P["pink"][4])
    c.hline(12, 15, 14, P["pink"][5])
    # Clean material-matched tent contour
    for x in range(2, 22):
        for y in range(1, 18):
            if c.get(x, y)[3] == 0:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 3 <= nx <= 20 and 2 <= ny <= 17 and c.get(nx, ny) in (
                        teal[5], teal[4], teal[3], cream[5], cream[4]
                    ):
                        c.set(x, y, teal[1])
                        break
    c.hline(3, 20, 18, teal[1])

    # Small folding wooden picnic low-table (x=8..18, y=20..26)
    c.hline(9, 18, 26, tarmac[0])  # under-table shadow
    c.vline(9, 23, 26, wood[1])    # left folding leg
    c.vline(17, 23, 26, wood[1])   # right folding leg
    c.rect(8, 20, 18, 22, cedar[5])  # 3px 3/4 tabletop
    c.hline(8, 18, 20, cedar[6])
    c.hline(8, 18, 23, wood[2])    # 1px front tabletop edge
    # Two drinks on mini table: golden beer can + iced beverage cup with red straw
    # Beer/soda can (left, x=10..12, y=17..21)
    c.rect(10, 18, 12, 21, yellow[4])
    c.vline(10, 18, 21, yellow[5])
    c.vline(12, 18, 21, yellow[2])
    c.hline(10, 12, 17, cw[5])  # silver top lid
    # Iced cup with dome lid & straw (right, x=14..16, y=17..21)
    c.rect(14, 18, 16, 21, orange[4])
    c.vline(14, 18, 21, white[5])
    c.hline(14, 16, 17, white[6])
    c.set(15, 16, red[4])
    c.set(16, 15, red[4])

    # Iconic Korean Fried Chicken Box + Pickled Radish (치킨 & 치킨무) (x=21..32, y=15..24)
    # Cast shadow on mat
    c.rect(22, 23, 32, 24, blue[2])
    # Open white cardboard lid flipped behind (x=21..29, y=14..17)
    c.rect(21, 14, 29, 17, white[5])
    c.hline(21, 29, 14, red[4])  # red brand stripe on lid
    c.vline(21, 14, 17, cw[2])
    c.vline(29, 14, 17, cw[2])
    # Chicken box lower carton (3/4 box: crispy golden chicken piled on top y=16..20, front red/white box wall y=21..23)
    c.rect(21, 18, 29, 20, cream[4])  # parchment liner
    # Golden crispy fried chicken drumsticks & wings!
    chicken_pts = [
        (22, 17, orange[4]), (23, 16, orange[5]), (24, 17, yellow[4]), (23, 18, orange[3]),
        (25, 16, orange[4]), (26, 17, orange[5]), (27, 16, yellow[4]), (28, 17, orange[3]),
        (22, 19, orange[3]), (24, 18, orange[5]), (25, 19, orange[4]), (26, 18, orange[3]),
        (27, 19, orange[5]), (28, 18, orange[4]), (21, 18, white[6]),  # drumstick bone tip!
        (28, 16, white[6]),  # second bone tip!
    ]
    for cx, cy, col in chicken_pts:
        c.set(cx, cy, col)
    # Front wall of chicken carton
    c.rect(21, 20, 29, 22, red[3])
    c.hline(21, 29, 20, white[6])  # box lip
    c.set(24, 21, white[6])
    c.set(25, 21, yellow[4])
    c.set(26, 21, white[6])
    c.hline(21, 29, 23, red[1])
    # White cubed pickled radish container (치킨무) at x=30..32, y=19..22
    c.rect(30, 19, 32, 21, white[6])
    c.set(31, 20, cw[4])
    c.hline(30, 32, 22, cw[2])

    # Acoustic Guitar resting diagonally on right of mat (x=33..45, y=14..26)
    # Shadow on mat
    c.line(34, 25, 42, 26, blue[2])
    # Guitar body (lower bout around (36,22), upper bout around (39,19))
    c.ellipse(36.2, 22.2, 3.4, 2.7, wood[1])     # 3/4 body side thickness
    c.ellipse(39.0, 19.6, 2.5, 2.0, wood[1])
    c.ellipse(36.0, 21.2, 3.3, 2.5, cedar[5])    # spruce/cedar top
    c.ellipse(38.8, 18.8, 2.4, 1.9, cedar[5])
    # Warm highlight on guitar soundboard
    c.set(35, 20, cedar[6])
    c.set(36, 20, cedar[6])
    c.set(38, 18, cedar[6])
    # Bridge & dark sound hole
    c.line(34, 22, 36, 23, dwood[1])
    c.rect(37, 19, 38, 20, dwood[0])
    # Guitar neck & headstock extending up-right to (44, 14)
    c.line(39, 18, 43, 14, dwood[1])
    c.line(40, 18, 44, 14, wood[3])
    c.rect(43, 13, 45, 14, wood[2])  # headstock
    c.set(44, 12, cw[5])             # silver tuning pegs
    c.set(45, 14, cw[5])

    return c.img


# ---------------------------------------------------------------------------
# 2. mo2k-c14-duck-boat-pedal (3x2 = 48x32, Form-Class A)
#    Nostalgic white-and-orange sculpted swan/duck park lake pedal boat
#    with twin canopy seats
# ---------------------------------------------------------------------------
def gen_duck_boat_pedal() -> Image.Image:
    c = Canvas(3, 2)
    white = P["white"]
    cw = P["coolwhite"]
    orange = P["orange"]
    red = P["red"]
    blue = P["blue"]
    navy = P["navy"]
    steel = P["steel"]
    glass = P["glass"]
    ink = P["ink"]
    pink = P["pink"]
    yellow = P["yellow"]

    # Calm lake waterline shadow & wake ripples beneath pontoons (y=27..30)
    c.ellipse(26.0, 28.0, 19.5, 2.6, glass[1])
    c.hline(9, 43, 28, glass[0])
    for rx in (8, 13, 20, 29, 37, 43):
        c.set(rx, 29, glass[4])
    for rx in (11, 24, 34, 41):
        c.set(rx, 30, glass[5])

    # Lower twin pontoon hull base (x=9..43, y=24..27)
    c.rect(10, 24, 42, 27, cw[2])
    c.hline(11, 41, 26, cw[1])
    c.hline(12, 40, 27, glass[1])

    # Back canopy support poles (x=20, x=36, y=9..16)
    c.vline(20, 9, 16, steel[2])
    c.vline(36, 9, 16, steel[2])

    # Open 3/4 cockpit well & twin side-by-side bucket seats (x=16..38, y=13..20)
    c.rect(16, 14, 37, 20, navy[0])
    c.hline(16, 37, 13, cw[3])  # rear coaming rim
    # Back/far blue seat + front/near blue seat (3/4 twin seats facing left!)
    # Far seat
    c.rect(25, 12, 28, 16, blue[3])
    c.hline(25, 28, 12, blue[4])
    # Near seat
    c.rect(28, 14, 32, 19, blue[4])
    c.hline(28, 32, 14, blue[5])
    c.vline(32, 14, 19, blue[5])
    # Steering T-handle & pedal bar in cockpit
    c.line(19, 15, 22, 18, steel[4])
    c.hline(18, 20, 15, orange[4])

    # Sculpted fiberglass White Duck Body & Wing + Upturned Tail (x=8..45, y=11..24)
    # Main boat hull body
    for y in range(15, 24):
        x_left = 8 + max(0, (y - 20))
        x_right = 43 - max(0, (y - 21))
        for x in range(x_left, x_right + 1):
            if 17 <= x <= 36 and y <= 18:
                continue  # leave cockpit open
            if y <= 17:
                col = white[6]
            elif y <= 20:
                col = white[5]
            elif y <= 22:
                col = white[3]
            else:
                col = cw[2]
            c.set(x, y, col)

    # Broad 3/4 front & stern fiberglass deck surfaces (Class A top planes!)
    c.rect(10, 14, 17, 18, white[6])  # foredeck 5px deep 3/4 top
    c.hline(11, 17, 18, white[4])
    c.rect(36, 14, 43, 18, white[6])  # aft deck 5px deep 3/4 top

    # Upturned sculpted Duck Tail feathers at stern (x=39..46, y=10..17)
    tail_rows = [
        (43, 45, 10, white[6]),
        (42, 46, 11, white[6]),
        (40, 46, 12, white[5]),
        (39, 45, 13, white[5]),
        (38, 44, 14, white[4]),
    ]
    for x0, x1, ty, col in tail_rows:
        c.hline(x0, x1, ty, col)
    c.set(44, 12, cw[3])
    c.set(42, 13, cw[3])

    # Moulded sculpted Duck Wing relief on near hull side (x=19..36, y=18..22)
    c.hline(19, 36, 18, white[6])  # cockpit side coaming top lip
    c.rect(20, 19, 35, 21, white[5])
    c.hline(21, 34, 19, white[6])
    c.hline(21, 33, 22, cw[3])     # wing shadow groove
    c.set(34, 20, cw[3])
    c.set(32, 21, cw[3])

    # Orange wrap-around rubber bumper rub-rail (y=23..24)
    c.hline(9, 43, 23, orange[4])
    c.hline(10, 42, 24, orange[2])
    c.hline(14, 34, 23, orange[5])

    # Sculpted White Duck Neck & Plump Head on Left Bow (x=4..15, y=4..19)
    # Neck column
    for y in range(10, 19):
        x0 = 7 if y < 15 else 8
        x1 = 13 if y < 14 else 15
        for x in range(x0, x1 + 1):
            col = white[6] if x < x0 + 4 else (white[5] if x < x1 else cw[3])
            c.set(x, y, col)
    # Plump round duck head (center ~(9.5, 8.0))
    c.ellipse(9.5, 8.0, 4.6, 4.2, white[5])
    c.ellipse(9.0, 7.2, 3.6, 3.0, white[6])
    c.set(13, 9, cw[3])
    c.set(13, 10, cw[3])
    # Cute yellow/orange captain crown tuft or sailor cap stripe? Classic white duck head with cute rosy cheek & expressive eye!
    c.rect(7, 7, 8, 8, ink[0])     # dark glossy eye
    c.set(7, 7, white[6])          # bright eye catchlight!
    c.set(9, 9, pink[4])           # rosy cheek!
    # Cheerful sculpted bright-orange Duck Bill (x=2..6, y=8..11)
    c.rect(3, 8, 6, 11, orange[4])
    c.hline(3, 6, 8, orange[5])
    c.set(2, 9, orange[4])
    c.set(2, 10, orange[3])
    c.hline(3, 6, 10, orange[2])   # smiling bill line
    c.hline(4, 6, 11, orange[3])

    # Front chrome canopy support poles (x=18, x=34, y=9..18)
    c.vline(18, 9, 18, steel[5])
    c.vline(34, 9, 18, steel[5])

    # Class A Striped Sun Canopy Roof overhead (x=16..39, y=2..9)
    # 6px deep horizontal-parallel 3/4 rectangular top plane (y=2..7) + 1px front edge (y=8) + scalloped valence/shadow (y=9)
    for y in range(2, 8):
        for x in range(16, 40):
            stripe = ((x - 16) // 3) % 2
            if stripe == 0:
                col = orange[5] if y <= 3 else orange[4]
            else:
                col = white[6] if y <= 4 else white[5]
            c.set(x, y, col)
    # 1px crisp front canopy lip (y=8) + scalloped valence & eave shadow (y=9)
    for x in range(16, 40):
        stripe = ((x - 16) // 3) % 2
        c.set(x, 8, orange[3] if stripe == 0 else cw[3])
        if x % 2 == 0:
            c.set(x, 9, orange[2] if stripe == 0 else navy[2])
        else:
            c.set(x, 9, navy[1])
    # Canopy top frame border
    c.hline(16, 39, 1, orange[2])
    c.vline(15, 2, 8, orange[2])
    c.vline(40, 2, 8, cw[1])

    # Subtle material-matched silhouette outline on duck head & upper hull
    c.outline_auto(cw[0], 1, 3, 14, 13)
    # Re-sharpen bill outline in warm dark orange[0] instead of coolwhite
    for bx, by in ((2, 8), (1, 9), (1, 10), (2, 11), (3, 12), (4, 12), (5, 12), (3, 7), (4, 7)):
        if c.get(bx, by) == cw[0]:
            c.set(bx, by, orange[0])

    return c.img


# ---------------------------------------------------------------------------
# 3. mo2k-c14-kayak-rack-lake (3x2 = 48x32, Form-Class C)
#    Timber lakeside boathouse rack holding bright yellow & turquoise
#    recreational kayaks and crossed double-blade paddles
# ---------------------------------------------------------------------------
def gen_kayak_rack_lake() -> Image.Image:
    c = Canvas(3, 2)
    wood = P["wood"]
    cedar = P["cedar"]
    yellow = P["yellow"]
    orange = P["orange"]
    teal = P["teal"]
    white = P["white"]
    kuro = P["kuro"]
    tarmac = P["tarmac"]
    steel = P["steel"]

    # Ground cast shadow under timber base skids & paddles
    c.rect(7, 28, 45, 29, tarmac[0])

    # Back timber rack uprights (offset higher & darker for 3/4 Class C frame depth)
    for px in (11, 30):
        c.rect(px, 2, px + 2, 26, wood[1])
        c.vline(px + 1, 2, 26, wood[2])
        c.hline(px, px + 2, 2, wood[3])

    # Front-to-back timber base skids (y=26..28)
    for px in (9, 28):
        c.rect(px, 26, px + 4, 28, wood[2])
        c.hline(px, px + 4, 26, cedar[4])
    c.rect(10, 24, 31, 25, wood[2])
    c.hline(10, 31, 24, wood[3])

    # Support cradle arms behind kayaks
    for arm_y in (11, 22):
        c.rect(8, arm_y, 13, arm_y + 1, wood[3])
        c.rect(27, arm_y, 32, arm_y + 1, wood[3])

    def draw_kayak(yc: int, ramp_main: list, ramp_sub: list, stripe_col: tuple) -> None:
        # Sleek 37px-long kayak (x=2..38, leaving right x=39..46 clear for crossed paddles!)
        for x in range(2, 39):
            dist_end = min(x - 2, 38 - x)
            if dist_end <= 1:
                half_h = 1
            elif dist_end <= 4:
                half_h = 2
            elif dist_end <= 7:
                half_h = 3
            else:
                half_h = 4
            y_top = yc - half_h + 1
            y_bot = yc + half_h
            for y in range(y_top, y_bot + 1):
                if y == y_top:
                    col = ramp_main[1]
                elif y <= yc - 1:
                    col = ramp_main[5] if y == y_top + 1 else ramp_main[4]
                elif y == yc:
                    col = stripe_col
                elif y < y_bot:
                    col = ramp_main[3] if y == yc + 1 else ramp_sub[2]
                else:
                    col = ramp_main[0]
                c.set(x, y, col)
        # Black rubber bow & stern carry toggles
        c.rect(2, yc - 1, 3, yc, kuro[1])
        c.rect(37, yc - 1, 38, yc, kuro[1])
        # Black deck bungee rigging lines
        for bx in (11, 13, 27, 29):
            c.vline(bx, yc - 2, yc - 1, kuro[1])
        # Open 3/4 oval cockpit coaming & moulded padded seat (x=16..24)
        c.rect(16, yc - 3, 24, yc, kuro[1])
        c.rect(17, yc - 2, 23, yc - 1, kuro[0])
        c.hline(17, 23, yc - 3, kuro[3])
        c.rect(20, yc - 2, 23, yc - 1, kuro[2])

    # Upper kayak: Sunny Yellow + orange hull shade + white chine stripe (yc=9)
    draw_kayak(9, yellow, orange, white[6])
    # Lower kayak: Turquoise Teal + glass/teal shade + white chine stripe (yc=20)
    draw_kayak(20, teal, P["glass"], white[5])

    # Front timber upright pillars & cradle lips
    for px in (9, 28):
        c.rect(px, 4, px + 2, 5, cedar[4])
        c.hline(px, px + 2, 3, cedar[5])
        c.rect(px, 13, px + 2, 16, cedar[3])
        c.vline(px, 13, 16, cedar[4])
        c.vline(px + 2, 13, 16, wood[2])
        c.rect(px, 24, px + 2, 28, cedar[3])
        c.vline(px, 24, 28, cedar[4])
        c.rect(px - 1, 12, px + 2, 13, cedar[4])
        c.rect(px - 1, 23, px + 2, 24, cedar[4])

    # Crossed Double-Blade Kayak Paddles cleanly showcased on right (x=38..46, y=3..28)
    # Paddle 1: diagonal top-left (39,4) to bottom-right (45,28)
    c.line(40, 8, 44, 24, kuro[1])
    c.rect(39, 3, 41, 8, orange[4])
    c.vline(39, 3, 8, orange[5])
    c.vline(41, 4, 8, orange[2])
    c.rect(43, 23, 45, 28, orange[4])
    c.vline(43, 23, 28, orange[5])
    c.vline(45, 23, 28, orange[2])

    # Paddle 2: crossing diagonal top-right (44,4) to bottom-left (39,28)
    c.line(44, 8, 40, 24, steel[3])
    c.rect(43, 3, 45, 8, white[6])
    c.vline(45, 3, 8, teal[4])
    c.rect(39, 23, 41, 28, white[5])
    c.vline(41, 23, 28, teal[3])

    return c.img


# ---------------------------------------------------------------------------
# 4. mo2k-c14-fishing-spot-kit (2x2 = 32x32, Form-Class C)
#    Peaceful angler setup: folding fishing chair, propped carbon rod,
#    open tackle box, landing net, and white fish bucket
# ---------------------------------------------------------------------------
def gen_fishing_spot_kit() -> Image.Image:
    c = Canvas(2, 2)
    moss = P["moss"]
    foliage = P["foliage"]
    steel = P["steel"]
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    teal = P["teal"]
    glass = P["glass"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    wood = P["wood"]
    cedar = P["cedar"]
    tarmac = P["tarmac"]

    # Ground contact shadows
    c.rect(3, 22, 14, 24, tarmac[0])   # chair shadow
    c.rect(2, 28, 12, 29, tarmac[0])   # tacklebox shadow
    c.rect(19, 28, 29, 29, tarmac[0])  # bucket shadow

    # Landing Net placed cleanly behind chair/center (x=13..21, y=7..19) so rod tip & bobber stay crystal clear!
    c.line(15, 19, 17, 12, wood[4])    # wooden net handle
    c.ellipse(17.5, 9.5, 3.2, 2.2, steel[3])
    c.ellipse(17.5, 9.5, 2.3, 1.4, TRANSPARENT)
    for ny in range(10, 14):
        for nx in range(15, 20):
            if (nx + ny) % 2 == 0 and c.get(nx, ny)[3] == 0:
                c.set(nx, ny, cw[3])

    # Olive-Green Folding Angler Chair on upper-left (x=2..14, y=7..23)
    # Tubular X-legs (back darker/higher, front brighter/lower)
    c.line(4, 17, 7, 22, steel[2])
    c.line(12, 17, 9, 22, steel[2])
    c.line(3, 18, 4, 23, steel[4])
    c.line(13, 18, 12, 23, steel[4])
    # Canvas backrest (x=3..13, y=7..14)
    c.rect(3, 7, 13, 14, moss[3])
    c.hline(3, 13, 7, moss[4])
    c.vline(3, 7, 14, moss[2])
    c.vline(13, 7, 14, moss[1])
    c.rect(5, 9, 11, 12, moss[2])      # padded inner backrest panel
    # 3/4 seat canvas (4px deep: y=15..18)
    c.rect(3, 15, 13, 17, moss[4])
    c.hline(3, 13, 18, moss[1])        # 1px front seat edge
    # Folding armrests + right cupholder
    c.hline(2, 4, 13, kuro[2])
    c.hline(12, 14, 13, kuro[2])
    c.outline_auto(moss[0], 1, 6, 14, 19)

    # Steel Y-Fork Bankstick Rod Holder (x=17, y=17..25)
    c.vline(17, 18, 25, steel[3])
    c.set(16, 17, steel[5])
    c.set(18, 17, steel[5])

    # Propped Carbon Fishing Rod angling from chair/ground (11,20) through fork (17,16) to tip (29,2)
    c.line(11, 20, 15, 17, cedar[4])  # cork rod butt handle
    c.line(11, 21, 15, 18, wood[2])
    c.line(15, 17, 29, 2, kuro[1])    # carbon blank
    c.line(15, 16, 22, 9, kuro[3])    # upper blank sheen
    # Spinning Reel mounted under rod at (15..17, 18..19)
    c.rect(14, 18, 16, 19, steel[5])
    c.set(15, 18, yellow[4])          # gold anodized spool
    # Thin monofilament line dropping from rod tip (29, 3) + Red/White Bobber Float!
    for ly in range(3, 14):
        if ly % 2 == 1:
            c.set(29, ly, cw[4])
    c.rect(28, 13, 30, 14, red[4])    # bobber top half
    c.rect(28, 15, 30, 15, white[6])  # bobber bottom half
    c.set(29, 12, yellow[4])          # bobber antenna tip

    # Open Cantilever Tackle Box on front-left (x=2..12, y=21..28)
    # Open lid/tray tilted back (x=2..11, y=20..23)
    c.rect(2, 20, 11, 22, cw[4])
    c.hline(2, 11, 20, teal[3])
    # Colorful tiny fishing lures in compartments!
    c.set(4, 21, red[4])
    c.set(6, 21, yellow[4])
    c.set(8, 21, orange[4])
    c.set(10, 21, P["green"][4])
    # Lower green tackle box body (3/4 top rim y=23..24 + front wall y=25..28)
    c.rect(2, 23, 11, 24, teal[4])
    c.rect(2, 25, 11, 28, teal[2])
    c.hline(2, 11, 25, teal[3])
    c.rect(6, 25, 7, 26, steel[5])    # silver latch
    c.outline_auto(teal[0], 1, 19, 12, 29)

    # White Cylindrical Live-Bait / Fish Bucket on front-right (x=20..29, y=18..28)
    # Cylinder body
    for y in range(20, 28):
        for x in range(20, 29):
            if x <= 21:
                col = white[6]
            elif x <= 25:
                col = white[5]
            elif x <= 27:
                col = cw[3]
            else:
                col = cw[2]
            c.set(x, y, col)
    c.hline(21, 28, 28, cw[1])
    # 4px deep 3/4 elliptical top rim filled with fresh blue water!
    c.ellipse(24.5, 19.5, 4.5, 2.0, white[6])
    c.ellipse(24.5, 19.5, 3.5, 1.3, glass[4])
    c.set(23, 19, glass[5])
    # Tiny silver/orange fish splashing tail inside bucket!
    c.set(25, 19, orange[4])
    c.set(26, 18, orange[5])
    # Curved wire bail handle draping front
    c.line(20, 21, 23, 24, steel[3])
    c.line(23, 24, 26, 24, steel[4])
    c.line(26, 24, 28, 21, steel[3])
    c.outline_auto(cw[0], 19, 17, 30, 29)

    return c.img


# ---------------------------------------------------------------------------
# 5. mo2k-c14-wood-pier-post (3x2 = 48x32, Form-Class C)
#    Weathered timber lakeside boardwalk railing posts connected by heavy
#    draped marine hemp rope and lantern
# ---------------------------------------------------------------------------
def gen_wood_pier_post() -> Image.Image:
    c = Canvas(3, 2)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    stone = P["stone"]
    straw = P["straw"]
    cream = P["cream"]
    steel = P["steel"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    white = P["white"]
    cw = P["coolwhite"]
    kuro = P["kuro"]
    tarmac = P["tarmac"]

    # Ground contact shadow under pier curb & posts
    c.rect(3, 28, 45, 29, tarmac[0])

    # Weathered lakeside boardwalk edge curb beam (x=3..44, y=24..27)
    # 2px 3/4 top plank + 2px front beam face
    c.rect(3, 24, 44, 25, cedar[3])
    c.hline(3, 44, 24, cedar[4])
    c.rect(3, 26, 44, 27, wood[2])
    c.hline(3, 44, 28, wood[0])
    for sx in range(8, 43, 6):
        c.vline(sx, 24, 25, wood[2])
        c.set(sx + 1, 24, stone[3])  # sun-bleached boardwalk grain

    # Heavy Draped Marine Hemp Rope behind/between the 3 bollards!
    # Catenary span 1 (x=10..21) and span 2 (x=26..37)
    def draw_rope_span(x0: int, x1: int) -> None:
        mid = (x0 + x1) / 2.0
        half = (x1 - x0) / 2.0
        for x in range(x0, x1 + 1):
            t = (x - mid) / half
            sag = int(round(16.5 - 4.5 * (t * t)))
            # Drop shadow on/above curb
            # 3px thick braided hemp rope
            braid_hi = straw[5] if x % 2 == 0 else straw[4]
            braid_mid = straw[3] if x % 2 == 0 else straw[4]
            c.set(x, sag - 1, braid_hi)
            c.set(x, sag, braid_mid)
            c.set(x, sag + 1, straw[1])

    draw_rope_span(11, 21)
    draw_rope_span(27, 37)

    # Three Weathered Timber Mooring Bollards / Pier Posts: x=5..11, 21..27, 37..43
    for px in (5, 21, 37):
        # Bolted iron base flange on curb (y=24..26)
        c.rect(px - 1, 24, px + 7, 26, steel[1])
        c.hline(px - 1, px + 7, 24, steel[3])
        c.set(px, 25, steel[5])
        c.set(px + 6, 25, steel[5])

        # Vertical weathered timber post shaft (7px wide, y=9..24)
        for y in range(9, 25):
            for dx in range(7):
                x = px + dx
                if dx == 0 or dx == 6:
                    col = wood[0]
                elif dx == 1:
                    col = stone[3] if (y + px) % 5 == 0 else cedar[4]
                elif dx <= 3:
                    col = wood[4] if (y + dx) % 4 != 0 else stone[2]
                elif dx == 4:
                    col = wood[3]
                else:
                    col = wood[1]
                c.set(x, y, col)

        # Iron mooring band below cap (y=9..10)
        c.rect(px, 9, px + 6, 10, steel[2])
        c.hline(px + 1, px + 5, 9, steel[4])
        c.set(px + 2, 10, steel[5])

        # 4px deep 3/4 chamfered square timber post cap (y=5..8)
        c.hline(px + 1, px + 5, 4, wood[1])
        c.rect(px + 1, 5, px + 5, 7, cedar[5])
        c.hline(px + 1, px + 5, 5, straw[4])  # sun-bleached end-grain highlight
        c.set(px + 3, 6, wood[3])             # growth-ring center dot
        c.hline(px, px + 6, 8, cedar[6])      # 1px crisp front bevel edge
        c.vline(px, 5, 8, wood[1])
        c.vline(px + 6, 5, 8, wood[0])

        # Iron rope eye-rings on sides of post at y=12
        if px > 5:
            c.rect(px - 1, 11, px, 13, steel[3])
        if px < 37:
            c.rect(px + 6, 11, px + 7, 13, steel[3])

    # Coiled Marine Hemp Rope Bundle resting on deck at left (x=1..9, y=23..29)
    c.ellipse(5.5, 26.5, 4.2, 2.3, straw[1])
    c.ellipse(5.5, 26.0, 3.6, 1.9, straw[4])
    c.ellipse(5.5, 25.8, 2.2, 1.1, straw[2])
    c.ellipse(5.5, 25.6, 1.2, 0.7, straw[5])

    # Classic Red-and-White Lifebuoy Ring hung on front of center post (x=19..29, y=13..23)
    for y in range(13, 24):
        for x in range(19, 30):
            dx = (x - 24.0)
            dy = (y - 18.0)
            r = math.hypot(dx, dy)
            if 2.3 <= r <= 4.8:
                # Red bands at N/S/E/W, white quarters on diagonals
                if abs(dx) <= 1.3 or abs(dy) <= 1.3:
                    col = red[4] if dy < 0 else red[3]
                else:
                    col = white[6] if dy < 0 else white[4]
                if r >= 4.2:
                    col = red[1] if (abs(dx) <= 1.3 or abs(dy) <= 1.3) else cw[1]
                c.set(x, y, col)

    # Warm Glowing Brass & Glass Pier Lantern hung from iron bracket on right post (x=31..37, y=10..20)
    # Iron bracket arm extending left from right post (x=33..37, y=10)
    c.hline(33, 37, 10, kuro[1])
    c.set(34, 11, kuro[1])
    # Lantern hood & base
    c.hline(32, 35, 12, kuro[1])
    c.hline(31, 36, 13, yellow[3])  # brass roof rim
    # Glowing glass lantern core
    c.rect(32, 14, 35, 17, yellow[4])
    c.rect(33, 14, 34, 16, yellow[5])
    c.set(33, 17, orange[4])
    c.vline(31, 14, 17, kuro[1])
    c.vline(36, 14, 17, kuro[1])
    c.hline(32, 35, 18, yellow[2])  # brass bottom base
    c.hline(32, 35, 19, kuro[0])

    return c.img


# ---------------------------------------------------------------------------
# 6. mo2k-c14-observatory-deck (2x2 = 32x32, Form-Class C)
#    Scenic overlook brass panoramic mountain-range plaque beside a gleaming
#    twin-barrel observation telescope
# ---------------------------------------------------------------------------
def gen_observatory_deck() -> Image.Image:
    c = Canvas(2, 2)
    steel = P["steel"]
    kuro = P["kuro"]
    yellow = P["yellow"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    glass = P["glass"]
    teal = P["teal"]
    foliage = P["foliage"]
    blue = P["blue"]
    white = P["white"]
    red = P["red"]
    tarmac = P["tarmac"]

    # Ground contact shadows
    c.rect(3, 27, 16, 29, tarmac[0])
    c.ellipse(24.0, 28.0, 5.2, 2.0, tarmac[0])

    # LEFT: Scenic Overlook Brass Panoramic Mountain-Range Plaque Lectern (x=2..16, y=11..28)
    # Twin sturdy iron/darkwood legs (x=4..6, x=12..14, y=19..28)
    for lx in (4, 12):
        c.rect(lx, 19, lx + 1, 27, dwood[2])
        c.vline(lx, 19, 27, wood[3])
        c.rect(lx - 1, 27, lx + 2, 28, steel[2])  # bolted base flange
    # Cross brace bar under lectern
    c.hline(6, 12, 23, dwood[1])

    # Tilted 3/4 Brass & Timber Plaque Box (x=2..16, y=11..19)
    # 7px visible tilted 3/4 top plaque surface (y=11..17) + 1px brass front lip (y=18) + 1px dark eave (y=19)
    c.rect(2, 11, 16, 17, yellow[2])   # antique brass outer frame
    c.hline(2, 16, 11, yellow[4])
    c.vline(2, 11, 17, yellow[3])
    c.hline(2, 16, 18, yellow[5])      # bright front lip
    c.hline(2, 16, 19, wood[0])        # underside shadow

    # Inner panoramic mountain-range map illustration (x=3..15, y=12..16)
    c.rect(3, 12, 15, 14, glass[5])    # sky backdrop
    c.set(13, 12, yellow[5])           # brass sun icon
    # Twin mountain peaks in teal & emerald green
    mountain_px = [
        (5, 13, teal[3]), (6, 12, white[6]), (7, 13, teal[2]),
        (4, 14, foliage[3]), (5, 14, foliage[4]), (6, 13, teal[3]), (7, 14, foliage[2]), (8, 14, foliage[3]),
        (10, 13, teal[4]), (11, 12, teal[3]), (12, 13, teal[2]),
        (9, 14, foliage[4]), (10, 14, foliage[3]), (11, 14, foliage[4]), (12, 14, foliage[2]), (13, 14, foliage[3]),
    ]
    for mx, my, mcol in mountain_px:
        c.set(mx, my, mcol)
    # Winding Han-River blue band + brass legend strip at bottom of plaque (y=15..16)
    c.hline(3, 15, 15, blue[4])
    c.set(6, 15, blue[5])
    c.set(11, 15, blue[5])
    c.hline(3, 15, 16, yellow[3])
    for tx in (4, 5, 7, 9, 10, 13, 14):
        c.set(tx, 16, wood[1])         # engraved elevation text dots
    c.outline_auto(wood[0], 1, 10, 17, 28)

    # RIGHT: Gleaming Coin-Operated Twin-Barrel Observation Telescope (x=17..30, y=4..28)
    # Elliptical 3/4 cast-steel pedestal base (x=19..28, y=25..28)
    c.ellipse(23.5, 26.8, 4.6, 1.8, steel[1])
    c.ellipse(23.5, 26.2, 4.2, 1.5, steel[4])
    c.ellipse(23.5, 25.8, 2.8, 1.0, steel[5])

    # Central chrome pedestal column (x=22..25, y=17..25)
    for y in range(17, 26):
        c.set(22, y, steel[3])
        c.set(23, y, steel[6])
        c.set(24, y, steel[4])
        c.set(25, y, steel[1])

    # Coin-meter housing box (x=21..26, y=13..17)
    c.rect(21, 13, 26, 17, steel[3])
    c.hline(21, 26, 13, steel[5])      # 3/4 top cap of coin box
    c.vline(22, 14, 17, steel[5])
    c.vline(26, 13, 17, steel[1])
    c.set(24, 15, red[4])              # coin return / slot button
    c.set(24, 16, yellow[4])           # brass instruction plate

    # Swivel fork yoke (y=10..12)
    c.vline(21, 10, 12, steel[4])
    c.vline(26, 10, 12, steel[2])
    c.hline(21, 26, 12, steel[3])

    # Twin-Barrel Observation Binoculars Head (angled toward scenic view upper-left: x=17..30, y=4..10)
    # Far/right barrel (slightly higher: y=4..7, x=19..28)
    c.rect(19, 4, 28, 7, steel[4])
    c.hline(19, 28, 4, steel[6])
    c.hline(19, 28, 7, steel[2])
    c.vline(19, 4, 7, yellow[4])       # brass objective hood ring
    # Near/left barrel (3/4 foreground: y=6..10, x=18..29)
    c.rect(18, 6, 29, 10, steel[5])
    c.hline(18, 29, 6, steel[6])
    c.hline(18, 29, 9, steel[3])
    c.hline(18, 29, 10, steel[1])
    # Shimmering glass front objective lens & brass ring at left end (x=17..19)
    c.vline(19, 6, 9, yellow[4])
    c.vline(18, 6, 9, glass[4])
    c.set(18, 7, glass[6])             # lens glint!
    # Twin rubber eyepieces & side grab handles at right end (x=28..30)
    c.rect(28, 5, 29, 6, kuro[1])
    c.rect(29, 7, 30, 9, kuro[0])
    c.set(27, 10, yellow[3])           # focus knob
    c.outline_auto(steel[0], 17, 3, 31, 29)

    return c.img


# ---------------------------------------------------------------------------
# 7. mo2k-c14-park-stage-busk (2x2 = 32x32, Form-Class C)
#    Lively outdoor park busking corner: portable PA speaker amp, mic stand,
#    acoustic guitar, and open tip-filled guitar case
# ---------------------------------------------------------------------------
def gen_park_stage_busk() -> Image.Image:
    c = Canvas(2, 2)
    kuro = P["kuro"]
    steel = P["steel"]
    cedar = P["cedar"]
    fwood = P["floorwood"]
    wood = P["wood"]
    dwood = P["darkwood"]
    red = P["red"]
    green = P["green"]
    yellow = P["yellow"]
    cream = P["cream"]
    white = P["white"]
    tarmac = P["tarmac"]

    # Ground shadows
    c.rect(2, 22, 12, 23, tarmac[0])
    c.rect(20, 22, 30, 23, tarmac[0])
    c.rect(6, 28, 24, 30, tarmac[0])

    # Coiled dark audio cable connecting amp -> mic -> guitar
    for cx, cy in ((11, 21), (12, 22), (13, 22), (14, 21), (18, 21), (19, 22), (20, 21)):
        c.set(cx, cy, kuro[2])

    # 1. Portable Busking PA Speaker Amp on back-left (x=2..11, y=8..22)
    # 4px deep 3/4 top control panel (y=8..11)
    c.rect(2, 8, 11, 11, kuro[3])
    c.hline(2, 11, 8, kuro[4])
    c.rect(5, 8, 8, 9, kuro[1])        # recessed top carry handle
    c.set(4, 10, steel[6])             # silver EQ rotary knobs
    c.set(6, 10, steel[6])
    c.set(8, 10, steel[6])
    c.set(10, 10, red[4])              # master gain knob
    # Front speaker baffle & perforated grille (y=12..22)
    c.hline(2, 11, 12, steel[4])       # 1px top bezel edge
    c.rect(2, 13, 11, 22, kuro[1])
    c.rect(3, 14, 10, 21, kuro[2])     # mesh grille
    # Dual speaker woofer & tweeter cones visible through mesh
    c.ellipse(6.5, 18.5, 2.4, 2.2, kuro[1])
    c.set(6, 18, steel[4])             # silver dustcap
    c.set(6, 15, steel[5])             # tweeter badge
    c.set(9, 20, green[4])             # glowing green battery/power LED
    c.outline_auto(kuro[0], 1, 7, 12, 22)

    # 2. Tripod Boom Microphone Stand at center (x=13..19, y=2..22)
    # Splayed tripod legs at base (y=19..22)
    c.line(15, 19, 13, 22, kuro[1])
    c.line(15, 19, 18, 22, kuro[1])
    c.vline(15, 19, 22, kuro[2])
    # Vertical stand pole (x=15, y=7..19)
    c.vline(15, 7, 19, kuro[2])
    c.set(15, 12, steel[4])            # height clutch collar
    # Angled chrome boom arm (13, 9) -> (18, 4)
    c.line(13, 9, 18, 4, steel[4])
    c.set(15, 7, kuro[1])              # boom swivel clamp
    # Vocal microphone capsule at (18..19, 3..4)
    c.set(18, 4, red[3])               # mic clip
    c.set(19, 3, steel[6])             # silver mesh grille ball
    c.set(18, 3, steel[5])

    # 3. Upright Acoustic Guitar on A-frame stand on right (x=20..30, y=4..22)
    # Mini A-frame floor stand legs
    c.set(22, 22, kuro[1])
    c.set(28, 22, kuro[1])
    # 3/4 side wood depth on right edge of body
    c.ellipse(25.8, 17.8, 3.8, 3.5, wood[1])
    c.ellipse(25.6, 13.5, 2.8, 2.3, wood[1])
    # Warm golden-spruce soundboard (figure-8 body)
    c.ellipse(25.0, 17.8, 3.6, 3.4, fwood[4])
    c.ellipse(25.0, 13.5, 2.7, 2.2, fwood[4])
    c.ellipse(24.3, 17.2, 2.2, 2.2, cedar[6])  # warm sheen highlight
    c.set(24, 13, cedar[6])
    # Soundhole, pickguard & rosewood bridge
    c.rect(24, 14, 25, 15, dwood[0])
    c.rect(26, 15, 27, 16, P["brick"][2])      # tortoiseshell pickguard
    c.hline(23, 26, 18, dwood[1])              # bridge
    c.hline(24, 25, 18, white[6])              # bone saddle
    # Rosewood fretboard & headstock (x=24..25, y=4..13)
    c.rect(24, 7, 25, 13, dwood[1])
    c.vline(25, 8, 15, cw_str := P["coolwhite"][5])  # shimmering strings
    c.rect(24, 4, 25, 6, wood[2])              # headstock
    c.set(23, 4, steel[5])                     # tuning pegs
    c.set(23, 6, steel[5])
    c.set(26, 4, steel[5])
    c.set(26, 6, steel[5])
    c.outline_auto(wood[0], 20, 3, 30, 22)

    # 4. Open Tip-Filled Hard Guitar Case in foreground (x=6..24, y=21..29)
    # Open upper lid lying back (x=7..23, y=21..23)
    c.rect(7, 21, 22, 23, kuro[2])
    c.hline(7, 22, 21, kuro[0])
    c.hline(8, 21, 22, red[1])
    # Lower open case shell in 3/4 view (guitar-shaped contour: wider body x=6..16, neck x=16..24)
    c.rect(6, 23, 16, 28, kuro[0])
    c.rect(16, 24, 24, 27, kuro[0])
    # Plush crimson-velvet interior bed
    c.rect(7, 24, 15, 27, red[2])
    c.rect(16, 25, 23, 26, red[2])
    # Silver brass latches along front rim
    c.set(9, 28, steel[5])
    c.set(14, 28, steel[5])
    c.set(21, 27, steel[5])
    # Generous Busking Tips inside velvet case: Korean green/cream bills & shiny coins!
    c.rect(8, 25, 10, 26, green[4])
    c.set(9, 25, green[5])
    c.rect(12, 24, 13, 26, cream[5])
    c.set(11, 26, yellow[5])
    c.set(14, 26, yellow[4])
    c.set(17, 25, white[6])
    c.set(19, 25, yellow[5])

    return c.img


# ---------------------------------------------------------------------------
# 8. mo2k-c14-bike-rental-booth (3x3 = 48x48, Form-Class A)
#    Cheerful mint-and-wood riverside bicycle rental hut with bike icon
#    awning, helmets, and tandem price sign
# ---------------------------------------------------------------------------
def gen_bike_rental_booth() -> Image.Image:
    c = Canvas(3, 3)
    teal = P["teal"]
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    cream = P["cream"]
    white = P["white"]
    cw = P["coolwhite"]
    navy = P["navy"]
    blue = P["blue"]
    red = P["red"]
    orange = P["orange"]
    yellow = P["yellow"]
    concrete = P["concrete"]
    tarmac = P["tarmac"]
    steel = P["steel"]

    # Ground contact shadow (bottom-right offset for top-left sun)
    c.rect(6, 44, 38, 46, tarmac[0])
    c.rect(38, 43, 46, 45, tarmac[0])

    # Concrete foundation plinth of booth (x=4..36, y=43..44)
    c.rect(4, 43, 36, 44, concrete[3])
    c.hline(4, 36, 43, concrete[4])
    c.hline(4, 36, 45, concrete[0])

    # Main Booth Cabin Body (strict vertical left/right walls x=5..35, y=14..42 — Class A!)
    # Mint-painted exterior corner wall piers (x=5..8 and x=32..35)
    c.rect(5, 20, 8, 42, teal[4])
    c.vline(5, 20, 42, teal[5])
    c.vline(8, 20, 42, teal[2])
    c.rect(32, 20, 35, 42, teal[3])
    c.vline(35, 20, 42, teal[2])

    # Lower Facade: Warm vertical cedar tongue-and-groove wood wainscoting (x=8..32, y=35..42)
    for x in range(8, 33):
        if (x - 8) % 4 == 0:
            col = wood[2]
        elif (x - 8) % 4 == 1:
            col = cedar[5]
        elif (x - 8) % 4 == 2:
            col = cedar[4]
        else:
            col = cedar[3]
        c.vline(x, 35, 42, col)
    c.hline(8, 32, 35, wood[1])  # under-counter cast shadow!
    c.hline(8, 32, 42, wood[2])
    # Cute "RENTAL" poster plaque on lower front wood panel (x=14..25, y=37..41)
    c.rect(14, 37, 25, 41, cream[5])
    c.hline(14, 25, 37, teal[3])
    for px in (16, 18, 20, 22, 23):
        c.set(px, 39, navy[2])
    c.hline(16, 23, 40, orange[4])

    # Open Service Window & Helmet Display Bay (x=8..32, y=21..31)
    c.rect(8, 21, 32, 31, dwood[1])    # warm shaded interior
    c.rect(9, 22, 23, 31, dwood[2])    # back wall panelling
    # Interior route map & clock on back wall
    c.rect(10, 23, 16, 27, cream[4])
    c.line(11, 26, 15, 24, blue[4])    # Han-River map line
    c.set(13, 25, red[4])
    # Rental register / clipboard on counter inside
    c.rect(18, 28, 22, 31, steel[3])
    c.hline(18, 22, 28, cw[5])

    # 3-Shelf Rental Helmet Rack inside right bay (x=24..31, y=22..31)
    c.rect(24, 22, 31, 31, wood[1])
    c.hline(24, 31, 25, cedar[4])
    c.hline(24, 31, 29, cedar[4])
    # Colorful rounded bike helmets! (top row: red & yellow; bottom row: sky-blue & mint)
    def draw_helmet(hx: int, hy: int, hcol_hi: tuple, hcol_lo: tuple) -> None:
        c.hline(hx + 1, hx + 2, hy, hcol_hi)
        c.hline(hx, hx + 3, hy + 1, hcol_lo)
        c.set(hx + 1, hy + 1, hcol_hi)
        c.hline(hx, hx + 3, hy + 2, kuro_visor := P["kuro"][1])

    draw_helmet(24, 22, red[5], red[3])
    draw_helmet(28, 22, yellow[5], yellow[3])
    draw_helmet(24, 26, blue[5], blue[3])
    draw_helmet(28, 26, teal[5], teal[3])

    # Projecting 3/4 Cedar Service Counter Ledge (3px top + 1px front lip: x=7..33, y=31..34)
    c.rect(7, 31, 33, 33, cedar[5])
    c.hline(7, 33, 31, cedar[6])
    c.hline(7, 33, 34, wood[3])
    # Small brass service bell on counter
    c.set(12, 31, yellow[5])
    c.set(12, 32, steel[3])

    # Projecting Striped Mint & Cream Canvas Awning (x=3..37, y=15..21)
    for y in range(15, 20):
        for x in range(3, 38):
            stripe = ((x - 3) // 3) % 2
            if stripe == 0:
                col = teal[5] if y <= 16 else teal[4]
            else:
                col = white[6] if y <= 16 else cream[5]
            c.set(x, y, col)
    # Scalloped awning valence (y=20..21) + deep awning shadow on window top (y=21..22)
    for x in range(3, 38):
        stripe = ((x - 3) // 3) % 2
        c.set(x, 20, teal[3] if stripe == 0 else cream[3])
        if x % 2 == 0:
            c.set(x, 21, teal[2] if stripe == 0 else cream[2])
        elif 8 <= x <= 32:
            c.set(x, 21, dwood[0])

    # Class A Deep 3/4 Roof Deck above booth (x=3..37, y=5..14 -> 8px flat/standing-seam top + fascia + eave!)
    for y in range(5, 13):
        for x in range(4, 37):
            if x == 4 or x == 36 or y == 5:
                col = wood[3]          # timber roof coping border
            else:
                # Standing-seam mint metal roof ribs
                if (x - 5) % 4 == 0:
                    col = teal[5] if y < 9 else teal[4]
                elif (x - 5) % 4 == 1:
                    col = teal[2]
                else:
                    col = teal[4] if y < 9 else teal[3]
            c.set(x, y, col)
    # 1px crisp front timber fascia (y=13) + 1px dark eave shadow (y=14)
    c.hline(3, 37, 13, cedar[5])
    c.hline(3, 37, 14, wood[1])

    # Rooftop Fascia Signboard with Crisp White Bicycle Icon! (x=9..31, y=2..11)
    c.rect(9, 2, 31, 11, wood[2])      # warm timber sign frame
    c.hline(9, 31, 2, cedar[5])        # 1px top highlight of sign frame
    c.rect(10, 3, 30, 10, navy[2])     # deep navy-blue sign face for high contrast!
    # Clear pixel Bicycle Icon on left/center of sign (x=11..21, y=4..9)
    # Left 3x3 hollow wheel (center 13,8) + Right 3x3 hollow wheel (center 19,8)
    for wx, wy in ((12, 7), (13, 7), (14, 7), (12, 8), (14, 8), (12, 9), (13, 9), (14, 9)):
        c.set(wx, wy, white[6])
    for wx, wy in ((18, 7), (19, 7), (20, 7), (18, 8), (20, 8), (18, 9), (19, 9), (20, 9)):
        c.set(wx, wy, white[6])
    # Crisp bicycle frame, saddle & handlebars
    c.set(14, 6, teal[5])
    c.hline(15, 18, 6, teal[5])        # top tube
    c.set(16, 7, teal[5])              # bottom bracket
    c.hline(14, 15, 5, yellow[4])      # saddle
    c.vline(19, 4, 6, white[6])        # steering stem
    c.hline(18, 19, 4, yellow[4])      # handlebar
    # Bold yellow/white "BIKE" rental label bars on right of icon (x=23..29, y=5..9)
    c.hline(23, 28, 5, yellow[4])
    c.hline(23, 29, 6, yellow[5])
    c.hline(23, 27, 8, white[6])
    c.hline(23, 29, 9, teal[5])

    # Booth outer silhouette outline (material-matched dark wood/teal)
    c.outline_auto(wood[0], 2, 1, 38, 45)

    # Right Side Standing Tandem & Single Bike Price Menu A-Board (x=38..46, y=27..44)
    # Rear A-frame leg (offset up-right)
    c.vline(45, 29, 42, wood[1])
    # Signboard timber frame (x=38..45, y=27..43)
    c.rect(38, 27, 45, 41, wood[3])
    c.hline(38, 45, 27, cedar[5])      # 2px top cap
    c.hline(38, 45, 28, cedar[4])
    c.vline(39, 41, 44, wood[3])       # front left leg
    c.vline(44, 41, 44, wood[2])       # front right leg
    # Cream menu face with 1P & 2P Tandem price rows!
    c.rect(39, 29, 44, 40, cream[5])
    c.hline(39, 44, 29, teal[3])       # mint header bar
    c.hline(39, 44, 30, teal[4])
    # Row 1: 1P single bike icon + price
    c.set(40, 32, navy[2])
    c.set(42, 32, navy[2])
    c.set(41, 31, teal[3])
    c.hline(40, 43, 34, orange[3])
    # Row 2: 2P tandem bike icon (3 wheels/2 seats) + price
    c.set(39, 37, navy[2])
    c.set(41, 36, red[3])
    c.set(42, 36, red[3])
    c.set(43, 37, navy[2])
    c.hline(40, 43, 39, orange[4])
    c.outline_auto(wood[0], 38, 26, 46, 44)

    return c.img


# ---------------------------------------------------------------------------
# 9. mo2k-c14-stone-bridge-mini (4x2 = 64x32, Form-Class A)
#    Charming gently arched garden timber footbridge with slatted handrails
#    spanning a small park stream
# ---------------------------------------------------------------------------
def gen_stone_bridge_mini() -> Image.Image:
    c = Canvas(4, 2)
    wood = P["wood"]
    cedar = P["cedar"]
    fwood = P["floorwood"]
    dwood = P["darkwood"]
    stone = P["stone"]
    flag = P["flagstone"]
    moss = P["moss"]
    glass = P["glass"]
    teal = P["teal"]
    steel = P["steel"]
    tarmac = P["tarmac"]

    def arch_dy(x: int) -> int:
        # Smooth gentle 5px arch peaking at center x=31..32 across span x=7..56
        if x <= 7 or x >= 56:
            return 0
        t = (x - 31.5) / 24.5
        return int(round(5.0 * (1.0 - t * t)))

    # 1. Subtle park stream water & river pebbles directly beneath center arch (x=11..52, y=23..29)
    for y in range(23, 30):
        for x in range(11, 53):
            dy = arch_dy(x)
            y_soffit = 23 - dy
            if y >= y_soffit:
                dist_edge = min(x - 11, 52 - x)
                if y == 29 and dist_edge < 4:
                    continue
                if y <= y_soffit + 1:
                    col = glass[0]     # deep bridge shadow on water
                elif y <= 26:
                    col = glass[1] if (x + y) % 5 else teal[1]
                else:
                    col = glass[2] if (x % 7 != 0) else glass[4]
                c.set(x, y, col)
    # Crisp horizontal water-glint dots under the arch
    for gx, gy in ((22, 26), (23, 26), (31, 25), (32, 25), (33, 25), (40, 27), (41, 27)):
        c.set(gx, gy, glass[5])

    # Ground shadows under left & right stone abutments
    c.rect(2, 28, 12, 29, tarmac[0])
    c.rect(52, 28, 62, 29, tarmac[0])

    # 2. Back Slatted Timber Handrail (y_rail = 7 - dy, balusters down to deck y_deck_top = 13 - dy)
    for x in range(7, 57):
        dy = arch_dy(x)
        yr = 7 - dy
        yd_top = 13 - dy
        # Vertical slatted balusters every 3px (with clear air gaps between!)
        if (x - 7) % 3 == 0 and x not in (7, 22, 41, 56):
            c.vline(x, yr + 2, yd_top, wood[2])
            c.vline(x + 1, yr + 2, yd_top, wood[1])
        # Back curved top handrail (2px thick: bright top + dark underside)
        c.set(x, yr, cedar[5])
        c.set(x, yr + 1, wood[2])
        # Mid rail bar
        if (x - 7) % 3 != 0:
            c.set(x, yr + 4, wood[1])

    # Back 4 carved square newel posts (x=6..8, 21..23, 40..42, 55..57)
    for px in (6, 21, 40, 55):
        dy = arch_dy(px + 1)
        yp = 5 - dy
        c.rect(px, yp, px + 2, yp + 1, cedar[6])   # 3/4 post cap
        c.rect(px, yp + 2, px + 2, 13 - dy, wood[3])
        c.vline(px + 2, yp, 13 - dy, wood[1])

    # 3. Broad Walkable Class A 3/4 Timber Plank Deck (9px deep top surface! y = 13-dy .. 21-dy)
    for x in range(4, 60):
        dy = arch_dy(x)
        yt = 13 - dy
        yb = 21 - dy
        plank_idx = (x - 4) // 3
        is_seam = ((x - 4) % 3 == 0)
        for y in range(yt, yb + 1):
            if y == yt:
                col = wood[1]          # far deck edge
            elif is_seam:
                col = wood[2]          # transverse plank seam
            else:
                if plank_idx % 2 == 0:
                    col = cedar[5] if y <= yt + 3 else cedar[4]
                else:
                    col = fwood[5] if y <= yt + 3 else fwood[4]
                # Nail dots along top & bottom stringer lines
                if (x - 4) % 3 == 1 and y in (yt + 1, yb - 1):
                    col = wood[2]
            c.set(x, y, col)

        # Curved structural dark-timber arch stringer beam below deck (y = yb+1 .. yb+3)
        c.set(x, yb + 1, cedar[3])     # 1px deck fascia edge
        c.set(x, yb + 2, wood[2])      # arch beam face
        c.set(x, yb + 3, dwood[1])     # arch soffit shadow

    # 4. Left & Right Carved Garden Stone Abutments & Entry Steps (x=1..10 and x=53..62)
    def draw_abutment(x0: int, x1: int, is_left: bool) -> None:
        # Approach stone step at outer end (3px wide)
        sx0, sx1 = (x0, x0 + 2) if is_left else (x1 - 2, x1)
        c.rect(sx0, 15, sx1, 21, flag[4])
        c.hline(sx0, sx1, 15, stone[5])
        c.rect(sx0, 22, sx1, 27, flag[2])
        # Front & back stone wing-wall piers flanking the bridge ends
        px0, px1 = (x0 + 3, x1) if is_left else (x0, x1 - 3)
        # Back stone cap (y=11..13)
        c.rect(px0, 11, px1, 13, stone[4])
        c.hline(px0, px1, 11, stone[5])
        # Front heavy stone abutment pier (y=19..28: 4px 3/4 flat top cap y=19..22 + stone block wall y=23..28!)
        c.rect(px0, 19, px1, 22, stone[5])
        c.hline(px0, px1, 22, stone[3])
        c.rect(px0, 23, px1, 28, stone[2])
        c.hline(px0, px1, 25, stone[1])  # mortar course
        c.vline((px0 + px1) // 2, 23, 25, stone[1])
        # Subtle green moss accent on damp lower stones
        c.set(px0 + 1, 27, moss[3])
        c.set(px0 + 2, 28, moss[2])

    draw_abutment(1, 9, True)
    draw_abutment(54, 62, False)

    # 5. Front Slatted Timber Handrail (shifted +8px down in 3/4 view! y_rail = 15 - dy)
    for x in range(8, 56):
        dy = arch_dy(x)
        yr = 15 - dy
        yd_bot = 21 - dy
        # Front slatted balusters every 3px (letting the lighter walkable deck planks peek through!)
        if (x - 7) % 3 == 0 and x not in (21, 22, 23, 40, 41, 42):
            c.vline(x, yr + 2, yd_bot, cedar[3])
            c.vline(x + 1, yr + 2, yd_bot, wood[2])
        # Front curved top handrail (bright 2px 3/4 top rail + dark bottom edge)
        c.set(x, yr - 1, wood[1])
        c.set(x, yr, cedar[6])
        c.set(x, yr + 1, cedar[4])
        c.set(x, yr + 2, wood[1])

    # Front 4 carved square newel posts (x=6..8, 21..23, 40..42, 55..57)
    for px in (6, 21, 40, 55):
        dy = arch_dy(px + 1)
        yp = 13 - dy
        yb = 22 - dy
        c.hline(px, px + 2, yp - 1, wood[1])
        c.rect(px, yp, px + 2, yp + 1, cedar[6])   # 3/4 post cap
        c.hline(px, px + 2, yp + 2, fwood[5])      # cap front lip
        c.rect(px, yp + 3, px + 2, yb, cedar[4])
        c.vline(px + 2, yp, yb, wood[2])

    c.outline_auto(wood[0], 1, 1, 62, 29)

    return c.img


# ---------------------------------------------------------------------------
# 10. mo2k-c14-koi-pond-rock (3x2 = 48x32, Form-Class C)
#     Tranquil rock-rimmed park garden pond sparkling with emerald lily pads,
#     pink lotus blooms, and bright orange koi fish
# ---------------------------------------------------------------------------
def gen_koi_pond_rock() -> Image.Image:
    c = Canvas(3, 2)
    stone = P["stone"]
    flag = P["flagstone"]
    kawara = P["kawara"]
    moss = P["moss"]
    foliage = P["foliage"]
    green = P["green"]
    teal = P["teal"]
    glass = P["glass"]
    pink = P["pink"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    white = P["white"]
    tarmac = P["tarmac"]

    # Ground contact shadow around lower-right perimeter of rock rim
    c.ellipse(25.0, 20.0, 21.0, 10.2, tarmac[0])

    # Outer sculpted boulder base mass (organic kidney-oval pond footprint)
    def pond_field(x: float, y: float) -> float:
        # Warped organic kidney shape
        nx = (x - 24.0) / 20.5
        ny = (y - 17.5 + 1.4 * math.sin((x - 10.0) * 0.14)) / 11.2
        return nx * nx + ny * ny

    # Fill pond water interior + 3/4 inner northern vertical wet-stone wall!
    for y in range(6, 29):
        for x in range(4, 45):
            f = pond_field(x, y)
            if f <= 0.66:
                # Check how close we are to the northern (top) inner rim for 3/4 vertical stone basin wall!
                f_up3 = pond_field(x, y - 3.2)
                if f_up3 > 0.66:
                    # 3px vertical shaded wet-rock wall dropping into water!
                    c.set(x, y, kawara[1] if y % 2 == 0 else stone[1])
                else:
                    # Deep tranquil emerald-teal pond water
                    if f > 0.48:
                        col = teal[1]
                    elif f > 0.25:
                        col = teal[0] if (x + y) % 3 == 0 else glass[1]
                    else:
                        col = glass[1] if (x + y) % 4 != 0 else teal[1]
                    c.set(x, y, col)

    # Individual Overlapping Garden Boulders forming the natural rock rim!
    boulders = [
        # Back / North rim boulders (x, y, rx, ry, tone_bias)
        (9.0, 7.5, 5.5, 4.2, 1),    # Large upper-left feature garden boulder!
        (16.5, 6.8, 4.2, 2.8, 0),
        (23.5, 6.5, 4.4, 2.6, 1),
        (30.5, 7.0, 4.2, 2.8, 0),
        (37.5, 8.5, 4.6, 3.2, 1),
        # Left & Right end boulders
        (5.5, 13.5, 3.6, 3.2, 0),
        (5.0, 19.0, 3.8, 3.2, 1),
        (41.8, 13.5, 3.8, 3.2, 0),
        (42.2, 19.2, 3.8, 3.2, 1),
        # Front / South rim boulders (overlapping front water edge in 3/4!)
        (9.0, 24.0, 4.5, 3.0, 1),
        (16.5, 26.2, 4.8, 2.8, 0),
        (24.5, 27.0, 5.0, 2.7, 1),
        (32.5, 26.4, 4.6, 2.8, 0),
        (39.0, 24.0, 4.3, 3.0, 1),
    ]

    for bx, by, rx, ry, bias in boulders:
        ramp = stone if bias == 1 else flag
        x0, x1 = int(bx - rx - 1), int(bx + rx + 1)
        y0, y1 = int(by - ry - 1), int(by + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - bx) / rx
                dy = (y - by) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.76:
                        col = stone[0] if dy > 0.2 else ramp[1]
                    else:
                        # Top-left sun lighting -> flat 3/4 boulder top plane + darker front-bottom face
                        light = -0.55 * dx - 0.85 * dy
                        if light > 0.32:
                            col = ramp[5]
                        elif light > -0.05:
                            col = ramp[4]
                        elif light > -0.42:
                            col = ramp[3]
                        else:
                            col = ramp[2] if bias == 1 else ramp[1]
                    c.set(x, y, col)

    # Lush Moss patches & small waterside fern tuft on upper-left accent boulder (x=5..13, y=2..9)
    moss_pts = [
        (7, 5, moss[4]), (8, 5, moss[3]), (12, 6, moss[3]), (13, 7, moss[2]),
        (36, 7, moss[3]), (37, 8, moss[4]), (10, 23, moss[3]), (11, 24, moss[4]),
        (28, 26, moss[3]), (29, 26, moss[2]), (40, 22, moss[3]),
    ]
    for mx, my, mcol in moss_pts:
        c.set(mx, my, mcol)
    # Waterside green fern/iris blades rising from upper-left rock crevice (x=6..11, y=2..6)
    fern_lines = [
        ((8, 6), (6, 2), foliage[4]),
        ((8, 6), (8, 1), foliage[5]),
        ((9, 6), (11, 2), foliage[4]),
        ((9, 6), (12, 4), foliage[3]),
    ]
    for (fx0, fy0), (fx1, fy1), fcol in fern_lines:
        c.line(fx0, fy0, fx1, fy1, fcol)

    # Subtle water ripples & sparkles
    for wx, wy in ((19, 12), (20, 12), (28, 15), (29, 15), (15, 19), (26, 23), (27, 23)):
        c.set(wx, wy, glass[3])
    c.set(20, 12, glass[5])
    c.set(29, 15, glass[5])

    # Two Bright Swimming Koi Fish!
    # Koi 1: Bright Orange-and-White Kohaku Koi swimming left-upward (x=19..27, y=13..17)
    koi1 = [
        (19, 14, white[6]), (20, 14, orange[5]), (21, 14, orange[4]), (22, 15, white[6]),
        (20, 15, orange[4]), (21, 15, red[3]), (23, 15, orange[5]), (24, 16, orange[4]),
        (25, 16, white[5]), (26, 15, orange[4]), (26, 17, orange[4]),  # forked tail fin
        (21, 13, orange[3]), (21, 16, white[5]),                       # pectoral fins
    ]
    for kx, ky, kcol in koi1:
        c.set(kx, ky, kcol)

    # Koi 2: Golden-Amber Yamabuki Koi swimming right (x=21..28, y=20..23)
    koi2 = [
        (27, 21, yellow[5]), (26, 21, yellow[4]), (25, 21, orange[4]), (24, 22, yellow[5]),
        (26, 22, yellow[3]), (23, 22, yellow[4]), (22, 21, orange[4]), (22, 23, yellow[4]),
        (25, 20, yellow[4]),
    ]
    for kx, ky, kcol in koi2:
        c.set(kx, ky, kcol)

    # Emerald Floating Lily Pads (notched circular pads) + Blooming Pink Lotus Flowers!
    def draw_lilypad(lx: int, ly: int, big: bool = True) -> None:
        rx, ry = (2.6, 1.8) if big else (2.0, 1.4)
        for y in range(int(ly - 2), int(ly + 3)):
            for x in range(int(lx - 3), int(lx + 4)):
                nx, ny = (x - lx) / rx, (y - ly) / ry
                if nx * nx + ny * ny <= 1.0:
                    if x == lx + 2 and y == ly:
                        continue  # classic V-notch in lily pad!
                    col = foliage[5] if (x <= lx and y <= ly) else (foliage[4] if y <= ly else foliage[2])
                    c.set(x, y, col)

    draw_lilypad(13, 15, True)
    draw_lilypad(34, 14, False)
    draw_lilypad(35, 19, True)
    draw_lilypad(15, 21, False)

    # Blooming Pink Lotus 1 atop left lilypad (center 13, 13)
    lotus1 = [
        (12, 13, pink[4]), (14, 13, pink[4]), (13, 14, pink[3]),
        (12, 12, pink[5]), (14, 12, pink[5]), (13, 12, pink[5]),
        (13, 13, yellow[5]),  # golden stamen heart!
    ]
    for px, py, pcol in lotus1:
        c.set(px, py, pcol)

    # Blooming Pink Lotus 2 atop right lilypad (center 35, 18)
    lotus2 = [
        (34, 18, pink[4]), (36, 18, pink[4]), (35, 19, pink[3]),
        (34, 17, pink[5]), (36, 17, pink[5]), (35, 17, pink[5]),
        (35, 18, yellow[5]),
    ]
    for px, py, pcol in lotus2:
        c.set(px, py, pcol)

    return c.img


# ---------------------------------------------------------------------------
# Batch Registry & 4x QA Sheet Renderer
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c14-hangang-mat-set", "3x2 (48x32px) Class C", gen_hangang_mat_set),
    ("mo2k-c14-duck-boat-pedal", "3x2 (48x32px) Class A", gen_duck_boat_pedal),
    ("mo2k-c14-kayak-rack-lake", "3x2 (48x32px) Class C", gen_kayak_rack_lake),
    ("mo2k-c14-fishing-spot-kit", "2x2 (32x32px) Class C", gen_fishing_spot_kit),
    ("mo2k-c14-wood-pier-post", "3x2 (48x32px) Class C", gen_wood_pier_post),
    ("mo2k-c14-observatory-deck", "2x2 (32x32px) Class C", gen_observatory_deck),
    ("mo2k-c14-park-stage-busk", "2x2 (32x32px) Class C", gen_park_stage_busk),
    ("mo2k-c14-bike-rental-booth", "3x3 (48x48px) Class A", gen_bike_rental_booth),
    ("mo2k-c14-stone-bridge-mini", "4x2 (64x32px) Class A", gen_stone_bridge_mini),
    ("mo2k-c14-koi-pond-rock", "3x2 (48x32px) Class C", gen_koi_pond_rock),
]


def assert_strict_qa(item_id: str, img: Image.Image) -> None:
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{item_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{item_id}: pure #000000 pixel at ({x},{y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{item_id}: off-palette RGB {(r,g,b)} at ({x},{y})")


def build_preview_4x(generated: list[tuple[str, str, Image.Image]]) -> Image.Image:
    cols = 5
    rows = 2
    card_w = 290
    card_h = 264
    pad = 16
    header_h = 44
    sheet_w = pad + cols * (card_w + pad)
    sheet_h = header_h + rows * (card_h + pad) + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (23, 28, 36, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c14_b07 (Lake, Riverside, Fishing, Boat & Han-River Picnic) @ 4x QA",
        fill=(230, 236, 244, 255),
        font=font,
    )

    for idx, (item_id, meta, img) in enumerate(generated):
        col_i = idx % cols
        row_i = idx // cols
        cx = pad + col_i * (card_w + pad)
        cy = header_h + row_i * (card_h + pad)

        draw.rectangle([cx, cy, cx + card_w, cy + card_h], fill=(32, 39, 49, 255), outline=(65, 76, 92, 255))
        short_id = item_id.replace("mo2k-c14-", "")
        draw.text((cx + 10, cy + 8), f"{idx + 1}. {short_id}", fill=(240, 244, 248, 255), font=font)
        draw.text((cx + 10, cy + 22), meta, fill=(134, 212, 186, 255), font=font)

        up_w, up_h = img.width * 4, img.height * 4
        bx = cx + (card_w - up_w) // 2
        by = cy + 44 + (card_h - 54 - up_h) // 2

        # Subtle 16px*4 checkerboard tile grid behind sprite
        for ty in range(img.height // 16):
            for tx in range(img.width // 16):
                gx0 = bx + tx * 64
                gy0 = by + ty * 64
                gcol = (41, 49, 62, 255) if (tx + ty) % 2 == 0 else (36, 44, 56, 255)
                draw.rectangle([gx0, gy0, gx0 + 63, gy0 + 63], fill=gcol)
        draw.rectangle([bx - 1, by - 1, bx + up_w, by + up_h], outline=(88, 102, 122, 255))

        up = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (bx, by))

    return sheet


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    generated: list[tuple[str, str, Image.Image]] = []
    for item_id, meta, fn in ITEMS:
        img = fn()
        assert_strict_qa(item_id, img)
        out_path = PIECES_DIR / f"{item_id}.png"
        img.save(out_path, format="PNG")
        generated.append((item_id, meta, img))
        print(f"wrote {out_path.name} ({img.width}x{img.height})")

    sheet = build_preview_4x(generated)
    sheet.save(PREVIEW_PATH, format="PNG")
    print(f"wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
