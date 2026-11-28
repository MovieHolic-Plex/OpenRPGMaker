#!/usr/bin/env python3
"""OGv2 Phase-5 P5-02: Sengoku Castle Audience Hall & Samurai Shoin Interiors (Pure 1-Pass).

Generates 6 locked-palette 3/4 pixel-art sprites into:
  tiledata/historical-ogv2-phase5/pieces/

Targets:
  1. se-ogv2-gold-byobu-tiger.png     (64x48) - 6-panel zigzag gold-leaf folding screen (金屏風 松虎図)
  2. se-ogv2-war-camp-map-table.png   (48x32) - Daimyo campaign strategy low table (軍議卓・軍配・采配)
  3. se-ogv2-tanegashima-gun-rack.png (48x48) - Sengoku armory 5-matchlock rifle rack & ammo chest (火縄銃掛け)
  4. se-ogv2-yumi-ya-stand.png        (32x48) - Samurai ceremonial asymmetrical longbow & quiver stand (弓矢立て)
  5. se-ogv2-chigaidana-shelf.png     (48x48) - Shoin-zukuri staggered alcove shelves & tenbukuro (違い棚・天袋)
  6. se-ogv2-shokudai-pair.png        (32x32) - Pair of castle forged-iron & brass floor candlestands (燭台一対)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"

Color = tuple[int, int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
        for name, hexes in raw.items()
    }


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: Color) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.px(x, y, c)

    def line(self, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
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

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, format="PNG")


# ==============================================================================
# 1. se-ogv2-gold-byobu-tiger.png (64x48, 4x3 tiles)
#    6-panel zigzagging Sengoku castle gold-leaf folding screen (金屏風 松虎図)
# ==============================================================================
def make_gold_byobu_tiger(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(64, 48)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    fol = R["foliage"]
    grn = R["green"]
    moss = R["moss"]
    stn = R["stone"]
    navy = R["navy"]
    red = R["red"]
    ink = R["ink"]
    pave = R["pavement"]

    # Panel spans (6 panels, x=3..60) with sawtooth 3/4 accordion fold
    panels = [
        (3, 11, True),    # Panel 0: slopes down-right (lit)
        (12, 21, False),  # Panel 1: slopes up-right (shaded)
        (22, 31, True),   # Panel 2: slopes down-right (lit)
        (32, 41, False),  # Panel 3: slopes up-right (shaded)
        (42, 51, True),   # Panel 4: slopes down-right (lit)
        (52, 60, False),  # Panel 5: slopes up-right (shaded)
    ]
    hinge_xs = {11, 21, 31, 41, 51}

    bounds: dict[int, tuple[int, int, bool]] = {}
    for x0, x1, slope_down in panels:
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = x - x0
            if slope_down:
                yt = 5 + (t * 3) // span
                yb = 39 + (t * 3) // span
            else:
                yt = 8 - (t * 3) // span
                yb = 42 - (t * 3) // span
            bounds[x] = (yt, yb, slope_down)

    # 1) Accordion floor contact shadow + 3/4 right-side thickness cheek
    for x in range(3, 61):
        yt, yb, _ = bounds[x]
        c.px(x + 1, yb + 1, kuro[0])
        c.px(x + 1, yb + 2, pave[0])
        c.px(x + 2, yb + 2, pave[0])
    yt_end, yb_end, _ = bounds[60]
    c.vline(61, yt_end - 1, yb_end, kuro[1])
    c.vline(62, yt_end, yb_end + 1, kuro[0])

    # 2) 3/4 top lacquer frame bevel, outer frame, brocade silk trim & gold-leaf foil squares
    for x in range(3, 61):
        yt, yb, lit = bounds[x]
        # 2px 3/4 top frame thickness
        c.px(x, yt - 2, kuro[0])
        c.px(x, yt - 1, kuro[3] if lit else kuro[2])
        # Front top & bottom lacquer rails
        c.px(x, yt, kuro[1])
        c.px(x, yb, dw[0])

        # Brocade silk border (紺地金襴)
        broc_top = yel[3] if (x % 3 == 0) else navy[1]
        broc_bot = yel[3] if ((x + 1) % 3 == 0) else navy[1]
        c.px(x, yt + 1, broc_top)
        c.px(x, yb - 1, broc_bot)

        # Luminous gold-leaf ground (金箔) with subtle foil square grid
        for y in range(yt + 2, yb - 1):
            rel_y = y - yt
            foil_seam = (rel_y % 7 == 0) or ((x % 5 == 0) and (rel_y % 2 == 0))
            if lit:
                if rel_y < 8:
                    col = crm[5] if ((x + y) % 5 == 0) else yel[5]
                elif rel_y < 22:
                    col = yel[5] if ((x + y) % 3 != 0) else yel[4]
                else:
                    col = yel[4]
                if foil_seam:
                    col = yel[4] if rel_y < 18 else yel[3]
            else:
                if rel_y < 9:
                    col = yel[4]
                elif rel_y < 24:
                    col = yel[3] if ((x + y) % 4 != 0) else org[4]
                else:
                    col = yel[3] if ((x + y) % 2 == 0) else org[3]
                if foil_seam:
                    col = yel[2] if rel_y >= 18 else yel[3]
            c.px(x, y, col)

    # Outer left & right black-lacquer stiles + inner brocade vertical strips
    yt_l, yb_l, _ = bounds[3]
    c.vline(3, yt_l - 1, yb_l, kuro[1])
    for y in range(yt_l + 1, yb_l):
        c.px(4, y, yel[3] if (y % 3 == 0) else navy[1])
    for y in range(yt_end + 1, yb_end):
        c.px(59, y, yel[3] if (y % 3 == 0) else navy[1])
    c.vline(60, yt_end - 1, yb_end, kuro[1])

    # Helper to paint inside the gold canvas while respecting silk borders & outer frame
    def art_px(x: int, y: int, col: Color) -> None:
        if x < 5 or x > 58 or x in hinge_xs:
            return
        yt, yb, _ = bounds[x]
        if yt + 2 <= y <= yb - 2:
            c.px(x, y, col)

    def art_disc(cx: int, cy: int, rx: int, ry: int, col: Color) -> None:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx * dx) * (ry * ry) + (dy * dy) * (rx * rx) <= (rx * rx) * (ry * ry):
                    art_px(cx + dx, cy + dy, col)

    # 3) Golden Suyarigasumi cloud bands (金雲) across upper screen
    for x in range(6, 26):
        yt, _, _ = bounds[x]
        art_px(x, yt + 3, crm[5])
        art_px(x, yt + 4, yel[5])
    for x in range(38, 57):
        yt, _, _ = bounds[x]
        art_px(x, yt + 3, yel[5])
        art_px(x, yt + 4, crm[4])

    # 4) Mossy rocks & bamboo along base of panels
    for x in range(5, 22):
        _, yb, _ = bounds[x]
        h_rock = 3 if x < 14 else 2
        for dy in range(h_rock):
            art_px(x, yb - 2 - dy, moss[3] if dy == h_rock - 1 else stn[2 + (x % 2)])
    for x in range(43, 58):
        _, yb, _ = bounds[x]
        h_rock = 3 if 46 <= x <= 54 else 2
        for dy in range(h_rock):
            art_px(x, yb - 2 - dy, moss[2] if dy == h_rock - 1 else stn[3])

    # Green bamboo stalks on far right (Panel 5)
    for bx, top_y in ((54, 15), (56, 18)):
        _, yb, _ = bounds[bx]
        for y in range(top_y, yb - 3):
            art_px(bx, y, grn[4] if (y % 5 == 0) else grn[2])
        for ly in (top_y + 1, top_y + 5, top_y + 9):
            art_px(bx - 1, ly, grn[3])
            art_px(bx - 2, ly + 1, fol[4])
            art_px(bx + 1, ly + 1, grn[3])

    # 5) Kano-School Ancient Gnarled Pine Tree (老松) across Panels 0..3
    # Thick scaly pine trunk rising on Panel 0..1
    trunk_pts = [
        (7, 36), (8, 34), (8, 31), (8, 28), (9, 25), (9, 22), (10, 19), (12, 17)
    ]
    for tx, ty in trunk_pts:
        for dx in (-1, 0, 1, 2):
            for dy in (-1, 0, 1):
                shade = wood[1] if dx == 2 else (cha[4] if dx == -1 else cha[2 + ((tx + dy) % 2)])
                art_px(tx + dx, ty + dy, shade)
    # Root flare
    for dx in range(-2, 4):
        art_px(7 + dx, 37, wood[2] if dx < 1 else wood[1])

    # Sweeping main horizontal bough reaching across Panels 1..3
    branch_backbone = [
        (12, 17), (15, 16), (18, 16), (22, 17), (26, 16), (30, 14), (34, 13), (38, 14)
    ]
    for i in range(len(branch_backbone) - 1):
        x1, y1 = branch_backbone[i]
        x2, y2 = branch_backbone[i + 1]
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for s in range(steps + 1):
            bx = x1 + (x2 - x1) * s // steps
            by = y1 + (y2 - y1) * s // steps
            art_px(bx, by - 1, cha[4])
            art_px(bx, by, wood[2])
            if i < 4:
                art_px(bx, by + 1, wood[1])

    # Lower secondary pine branch
    for bx in range(10, 20):
        by = 23 + ((bx - 10) // 4)
        art_px(bx, by, cha[3])
        art_px(bx, by + 1, wood[1])

    # Layered Kano fan-shaped pine needle clusters (松葉)
    pine_pads = [
        (8, 13, 4, 2),
        (15, 11, 5, 2),
        (23, 13, 5, 2),
        (30, 10, 5, 2),
        (37, 12, 4, 2),
        (18, 21, 4, 2),
    ]
    for px0, py0, rx, ry in pine_pads:
        art_disc(px0, py0 + 1, rx, ry, fol[1])
        art_disc(px0, py0, rx, ry, fol[3])
        art_disc(px0 - 1, py0 - 1, max(2, rx - 1), max(1, ry - 1), fol[5])
        for nx in range(px0 - rx + 1, px0 + rx, 2):
            art_px(nx, py0 - ry, grn[4])

    # 6) Prowling Striped Sengoku Tiger (猛虎) across Panels 2..5 (x=25..55, y=20..38)
    # Sinuous arched torso (x=33..47, y=24..32)
    for x in range(33, 48):
        arch = 0 if 36 <= x <= 43 else 1
        y_back = 24 + arch
        y_belly = 31 + (1 if 37 <= x <= 44 else 0)
        for y in range(y_back, y_belly + 1):
            if y == y_back:
                col = org[5] if x < 42 else org[4]
            elif y >= y_belly - 1:
                col = wht[6] if y == y_belly else crm[6]
            else:
                col = org[4] if ((x + y) % 3 != 0) else yel[4]
            # Bold vertical curved tiger stripes!
            if (x in (34, 36, 39, 42, 45) and y < y_belly) or (x in (35, 40, 43, 46) and y_back + 1 <= y <= y_belly - 2):
                if (x + y) % 2 == 0:
                    col = ink[0]
            art_px(x, y, col)

    # Muscular legs: extended left forepaw (x=26..30), planted foreleg (x=33..35), hindlegs (x=44..48)
    for lx, ly1, ly2 in ((28, 31, 35), (29, 30, 35), (33, 31, 37), (34, 31, 37), (44, 31, 37), (45, 31, 37), (47, 30, 36)):
        for y in range(ly1, ly2 + 1):
            col = crm[6] if y >= ly2 - 1 else (ink[0] if y % 2 == 0 else org[4])
            art_px(lx, y, col)
    # Extended front left paw reaching forward
    art_px(26, 35, wht[6])
    art_px(27, 35, crm[6])
    art_px(32, 37, wht[6])
    art_px(43, 37, wht[6])

    # Fierce Tiger Head turned alertly forward-left (x=25..33, y=22..30)
    art_disc(29, 26, 4, 3, org[4])
    # Rounded ears with white inner spot
    art_px(27, 22, ink[0])
    art_px(28, 22, yel[5])
    art_px(31, 22, ink[0])
    art_px(32, 22, yel[5])
    # White cheek ruff & muzzle
    for x in range(25, 32):
        art_px(x, 28, wht[6])
        art_px(x + 1, 29, crm[6])
    art_px(25, 27, wht[6])
    art_px(32, 27, wht[6])
    # Forehead stripes (王-like brow markings without text), glowing eyes & nose
    art_px(29, 23, ink[0])
    art_px(28, 24, ink[0])
    art_px(30, 24, ink[0])
    art_px(27, 25, wht[6])  # left eye gleam
    art_px(26, 25, ink[0])
    art_px(30, 25, wht[6])  # right eye gleam
    art_px(31, 25, ink[0])
    art_px(27, 27, red[3])  # nose
    art_px(28, 29, red[2])  # open growling jaw accent

    # Long striped tail whipping upward onto Panel 5 (x=48..55, y=18..28)
    tail_pts = [(48, 26), (49, 27), (50, 27), (52, 26), (53, 24), (54, 22), (54, 20), (53, 18)]
    for idx, (tx, ty) in enumerate(tail_pts):
        col = wht[6] if idx == len(tail_pts) - 1 else (ink[0] if idx % 2 == 1 else org[4])
        art_px(tx, ty, col)
        art_px(tx, ty + 1, ink[0] if idx % 2 == 0 else org[3])

    # 7) Crisp vertical hinge seams & gleaming brass fittings (金具) across all folds & corners
    for hx in hinge_xs:
        yt, yb, _ = bounds[hx]
        c.vline(hx, yt, yb, kuro[1])
        for hy in (yt, yt + 9, yb - 9, yb):
            c.px(hx, hy, yel[5])
            c.px(hx - 1, hy, yel[3])
            c.px(hx + 1, hy, yel[4])

    # Outer corner brass kanagu fittings
    for cx_corner in (3, 60):
        yt, yb, _ = bounds[cx_corner]
        for cy_corner in (yt - 1, yt, yt + 9, yb - 9, yb - 1, yb):
            c.px(cx_corner, cy_corner, yel[5] if cx_corner == 3 else yel[4])
        dx_in = 1 if cx_corner == 3 else -1
        c.px(cx_corner + dx_in, yt, yel[4])
        c.px(cx_corner + dx_in, yb, yel[4])

    return c


# ==============================================================================
# 2. se-ogv2-war-camp-map-table.png (48x32, 3x2 tiles)
#    Daimyo campaign strategy low table (軍議卓・絵図・軍配・采配)
# ==============================================================================
def make_war_camp_map_table(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 32)
    kuro = R["kuro"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    crm = R["cream"]
    wht = R["white"]
    blue = R["blue"]
    moss = R["moss"]
    fol = R["foliage"]
    stn = R["stone"]
    steel = R["steel"]
    pave = R["pavement"]

    # 1) Grounded 3/4 floor shadow under table & four curved legs
    c.rect(5, 26, 44, 29, pave[0])
    c.hline(6, 43, 27, kuro[0])
    c.hline(4, 9, 29, kuro[0])
    c.hline(39, 45, 29, kuro[0])
    c.hline(5, 8, 30, pave[0])
    c.hline(40, 44, 30, pave[0])

    # Rear legs glimpsed under apron
    c.rect(9, 24, 11, 26, kuro[0])
    c.rect(36, 24, 38, 26, kuro[0])

    # 2) Heavy Black- & Vermilion-Lacquered Low Table Top (x=3..44, y=4..19)
    c.hline(5, 42, 4, kuro[0])
    c.rect(4, 5, 43, 19, kuro[2])
    c.vline(3, 6, 19, kuro[2])
    c.vline(44, 6, 19, kuro[1])
    # Specular lacquer sheen along top-left rail
    c.hline(5, 28, 5, kuro[3])
    c.vline(4, 6, 15, kuro[3])
    # Vermilion-lacquered recessed molding ring
    c.hline(6, 41, 6, red[2])
    c.hline(6, 41, 18, red[3])
    c.vline(5, 6, 18, red[3])
    c.vline(42, 6, 18, red[2])
    # Dark polished urushi inner well around map
    c.rect(6, 7, 41, 17, dw[1])

    # Brass corner fittings (隅金具) on all 4 tabletop corners
    for bx0, by0 in ((3, 5), (42, 5), (3, 17), (42, 17)):
        c.rect(bx0, by0, bx0 + 2, by0 + 2, yel[4])
        c.px(bx0 + 1, by0, yel[5])
        c.px(bx0 + 2, by0 + 2, yel[3])

    # 3) Front Table Edge, Carved Kozama Apron & Curved Bracket Legs (y=20..29)
    c.hline(3, 44, 20, dw[0])
    c.hline(4, 43, 21, kuro[1])
    c.px(23, 20, yel[4])
    c.px(24, 20, yel[5])

    # Carved scalloped waist apron (x=6..41, y=22..24)
    c.rect(6, 22, 41, 24, dw[1])
    c.hline(7, 40, 24, dw[0])
    # Vermilion recessed panels + central golden triple-dot crest
    c.rect(10, 22, 19, 23, red[1])
    c.hline(11, 18, 22, red[2])
    c.rect(28, 22, 37, 23, red[1])
    c.hline(29, 36, 22, red[2])
    c.px(23, 22, yel[5])
    c.px(24, 22, yel[4])
    c.px(22, 23, yel[4])
    c.px(25, 23, yel[4])

    # Sturdy curved samurai low-table legs (left x=4..7, right x=40..43)
    for lx in (4, 40):
        c.rect(lx, 21, lx + 3, 28, kuro[1])
        c.vline(lx, 21, 27, kuro[3] if lx == 4 else kuro[2])
        c.vline(lx + 3, 21, 28, kuro[0])
        # Brass foot ferrule
        c.hline(lx, lx + 2, 28, yel[4])
        c.px(lx + 3, 28, yel[3])
        c.hline(lx, lx + 3, 29, kuro[0])

    # 4) Unrolled Campaign Terrain Map (絵図, x=8..37, y=6..17)
    # Left & right cedar scroll rollers with brass/lacquer end-knobs
    for rx in (8, 36):
        c.vline(rx, 6, 17, cedar[4])
        c.vline(rx + 1, 6, 17, cedar[2])
        c.px(rx, 5, yel[4])
        c.px(rx + 1, 5, kuro[1])
        c.px(rx, 18, yel[4])
        c.px(rx + 1, 18, kuro[1])

    # Washi parchment surface (x=10..35, y=6..17)
    for y in range(6, 18):
        for x in range(10, 36):
            if y == 6 or y == 17:
                col = crm[3]
            elif (x + y) % 7 == 0:
                col = crm[4]
            elif x < 22 and y < 12:
                col = crm[6]
            else:
                col = crm[5]
            c.px(x, y, col)

    # Heavy iron paperweight bar (文鎮) at top center
    c.hline(19, 26, 6, steel[4])
    c.px(19, 6, steel[5])
    c.hline(19, 26, 7, kuro[2])

    # Painted Mountain Ridges (upper-left & upper-right)
    for mx, my in ((11, 9), (13, 8), (15, 9), (29, 8), (31, 7), (33, 9)):
        c.px(mx, my, fol[3])
        c.hline(mx - 1, mx + 1, my + 1, moss[3])
        c.px(mx + 1, my + 1, moss[2])

    # Winding River cutting diagonally across the battlefield + wooden bridge
    river_pts = [
        (14, 7), (15, 8), (17, 9), (18, 10), (20, 11),
        (22, 12), (24, 13), (26, 14), (28, 15), (30, 16)
    ]
    for rx, ry in river_pts:
        c.px(rx, ry, blue[4])
        c.px(rx + 1, ry, blue[3])
        c.px(rx - 1, ry, blue[5])
    # Tiny wooden bridge crossing at (20..22, 11)
    c.hline(19, 22, 11, cedar[4])
    c.hline(19, 22, 12, cedar[2])

    # Target Castle Keep symbol northeast of river (x=24..27, y=9..11)
    c.rect(24, 10, 27, 11, stn[3])
    c.rect(25, 9, 26, 10, wht[6])
    c.hline(24, 27, 8, kuro[2])

    # Wooden Troop Formation Blocks (赤備え Red vs 青備え Blue)
    for tx, ty in ((12, 12), (15, 13), (18, 14)):
        c.rect(tx, ty, tx + 2, ty + 1, red[4])
        c.hline(tx, tx + 2, ty + 1, red[2])
    for tx, ty in ((22, 9), (29, 11), (26, 12)):
        c.rect(tx, ty, tx + 2, ty + 1, blue[4])
        c.hline(tx, ty + 2, ty + 1, blue[2])

    # 5) Daimyo Command Regalia on Tabletop:
    # (A) Vermilion Gunbai War Fan (軍配, x=36..42, y=11..17)
    c.rect(38, 11, 42, 14, red[3])
    c.hline(39, 41, 10, red[4])
    c.hline(39, 41, 15, red[2])
    c.vline(37, 12, 14, red[4])
    # Golden sun emblem on Gunbai + lacquered shaft & tassel
    c.rect(39, 12, 40, 13, yel[5])
    c.px(38, 15, yel[4])
    c.px(37, 16, kuro[1])
    c.px(36, 17, red[4])

    # (B) Golden Saihai Commander's Tassel Baton (采配, x=5..13, y=15..18)
    c.hline(5, 8, 16, kuro[1])
    c.px(8, 16, yel[5])
    c.rect(9, 15, 13, 17, yel[4])
    c.hline(9, 12, 15, yel[5])
    c.px(11, 16, crm[6])
    c.hline(10, 13, 17, org[4])

    return c


# ==============================================================================
# 3. se-ogv2-tanegashima-gun-rack.png (48x48, 3x3 tiles)
#    Sengoku castle armory matchlock arquebus rack (火縄銃掛け・種子島五挺・玉薬箱)
# ==============================================================================
def make_tanegashima_gun_rack(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    fw = R["floorwood"]
    cedar = R["cedar"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    straw = R["straw"]
    crm = R["cream"]
    pave = R["pavement"]

    # 1) Grounded floor shadows under timber rack & iron-bound ammo box
    c.rect(3, 42, 35, 45, pave[0])
    c.hline(4, 34, 43, kuro[0])
    c.rect(34, 42, 46, 46, pave[0])
    c.hline(35, 45, 44, kuro[0])

    # 2) Keyaki Timber Standing Rack (x=2..34, y=8..44)
    # Sled base shoes (left x=2..8, right x=29..35) with 3/4 top bevels
    for sx in (2, 29):
        c.rect(sx, 39, sx + 5, 43, wood[3])
        c.hline(sx + 1, sx + 5, 39, cedar[4])
        c.vline(sx + 5, 40, 43, wood[1])
        c.hline(sx, sx + 5, 43, dw[0])
        # Forged iron corner bracket
        c.rect(sx + 1, 41, sx + 2, 42, kuro[2])
        c.px(sx + 1, 41, steel[4])

    # Recessed 3/4 Buttstock Trough (x=5..32, y=34..42)
    c.hline(5, 32, 34, cedar[4])       # back trough rail top
    c.hline(5, 32, 35, wood[2])        # back trough inner wall
    c.rect(5, 36, 32, 39, dw[2])       # 3/4 recessed trough bed
    c.hline(5, 32, 39, dw[1])
    c.hline(4, 33, 40, cedar[4])       # front trough lip 3/4 top edge
    c.rect(4, 41, 33, 42, wood[2])     # front trough face
    c.hline(4, 33, 42, dw[0])

    # Left & Right Upright Keyaki Posts (x=4..6 and x=31..33, y=8..40)
    for px0 in (4, 31):
        c.hline(px0, px0 + 2, 8, cedar[5])     # 3/4 post finial cap
        c.vline(px0, 9, 40, cedar[4])          # lit front-left face
        c.vline(px0 + 1, 9, 40, wood[4])       # warm keyaki face
        c.vline(px0 + 2, 9, 40, wood[1])       # 3/4 right cheek

    # Mid stabilizer rail (y=26..27) & Upper Notched Barrel Crossbar (y=13..16)
    c.hline(6, 31, 26, wood[3])
    c.hline(6, 31, 27, dw[2])

    rifle_xs = (9, 14, 19, 24, 29)
    # 3/4 top plane of upper notched crossbar
    c.hline(4, 33, 13, cedar[5])
    c.hline(4, 33, 14, cedar[4])
    c.hline(4, 33, 15, wood[3])
    c.hline(4, 33, 16, dw[1])
    for rx in rifle_xs:
        c.px(rx, 13, dw[2])
        c.px(rx, 14, dw[1])

    # 3) Coiled Hemp Match Cords (火縄) hanging on right post peg (x=33..37, y=13..24)
    c.hline(33, 35, 13, cedar[4])
    c.px(35, 14, wood[2])
    for y in range(14, 23):
        c.px(34, y, straw[4] if y % 2 == 0 else straw[3])
        c.px(36, y, straw[5] if y % 2 == 1 else crm[3])
    c.hline(34, 36, 23, straw[3])
    c.px(35, 24, dw[1])  # charred slow-match tip

    # 4) 5 Upright Tanegashima Matchlock Rifles (種子島火縄銃, y=3..39)
    for idx, rx in enumerate(rifle_xs):
        y_muz = 3 + (idx % 2)  # subtle 1px natural stagger in muzzle height
        # Blued octagonal steel barrel (y=y_muz..26)
        c.vline(rx, y_muz, 26, steel[2])
        for y in range(y_muz + 2, 24, 3):
            c.px(rx, y, steel[4])  # specular barrel highlight
        # Flared brass muzzle ring & foresight
        c.px(rx, y_muz, yel[5])
        c.px(rx - 1, y_muz + 1, kuro[2])
        c.px(rx, y_muz + 1, steel[5])

        # Long polished oak/keyaki fore-stock alongside barrel + ramrod (y=10..27)
        c.vline(rx - 1, 10, 28, fw[4])
        c.vline(rx + 1, 16, 24, wood[2])
        # 3 gleaming brass barrel bands (胴金)
        for by in (12, 18, 23):
            c.px(rx - 1, by, yel[5])
            c.px(rx, by, yel[4])

        # Brass Matchlock Serpentine & Lockplate (カラクリ, y=24..28)
        c.px(rx + 1, 24, yel[5])               # S-curved serpentine hammer
        c.rect(rx - 1, 25, rx + 1, 27, yel[4]) # brass lockplate
        c.px(rx, 26, yel[5])
        c.px(rx + 1, 27, org[4])
        c.px(rx - 1, 28, steel[3])             # trigger guard

        # Distinctive Japanese Curved Pistol-Style Buttstock (頬当, y=28..39)
        c.rect(rx - 1, 29, rx, 33, fw[3])
        c.px(rx - 1, 30, fw[4])
        c.rect(rx - 1, 34, rx + 1, 38, fw[2])
        c.vline(rx, 34, 38, fw[3])
        c.vline(rx + 1, 35, 38, wood[1])
        # Brass butt-heel cap seated inside trough
        c.hline(rx - 1, rx + 1, 38, yel[3])

    # Re-kiss front trough lip at y=40 so rifle butts sit cleanly inside the trough!
    c.hline(4, 33, 40, cedar[4])

    # 5) 3/4 Iron-Bound Ammunition & Powder Chest (玉薬箱, x=34..45, y=29..44)
    # 3/4 Top Lid (x=34..45, y=29..34)
    c.hline(35, 44, 29, dw[0])
    c.rect(34, 30, 44, 34, dw[3])
    c.hline(35, 43, 30, wood[3])
    # Forged iron lid straps
    c.vline(36, 29, 34, kuro[2])
    c.vline(42, 29, 34, kuro[2])
    c.px(36, 31, steel[4])
    c.px(42, 31, steel[4])
    # Golden clan mon geometric emblem on lid (circle/diamond, zero text)
    c.rect(39, 31, 40, 32, yel[5])
    c.px(38, 32, yel[4])
    c.px(41, 31, yel[4])

    # Front Face (x=34..43, y=35..43) + 3/4 Right Cheek (x=44..45, y=31..43)
    c.hline(34, 43, 35, kuro[1])
    c.rect(34, 36, 43, 42, dw[2])
    c.vline(34, 35, 43, kuro[1])
    c.vline(36, 35, 43, kuro[2])
    c.vline(42, 35, 43, kuro[2])
    c.hline(34, 43, 43, dw[0])
    # Brass & steel front lockplate (錠前)
    c.rect(38, 36, 40, 38, yel[4])
    c.px(39, 36, yel[5])
    c.px(39, 38, kuro[0])
    # 3/4 right cheek + braided carry rope loop
    c.rect(44, 31, 45, 42, dw[1])
    c.vline(45, 31, 42, dw[0])
    c.hline(44, 45, 37, straw[4])
    c.px(45, 38, straw[3])

    return c


# ==============================================================================
# 4. se-ogv2-yumi-ya-stand.png (32x48, 2x3 tiles)
#    Samurai ceremonial longbow & arrow stand (弓矢立て・重藤弓・箙)
# ==============================================================================
def make_yumi_ya_stand(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 48)
    kuro = R["kuro"]
    dw = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    crm = R["cream"]
    wht = R["white"]
    teal = R["teal"]
    straw = R["straw"]
    cedar = R["cedar"]
    cha = R["cha"]
    soil = R["soil"]
    pave = R["pavement"]

    # 1) Grounded 3/4 floor shadow
    c.rect(4, 42, 29, 45, pave[0])
    c.hline(5, 28, 44, kuro[0])
    c.hline(6, 27, 46, pave[0])

    # 2) Black-Urushi Tiered Ceremonial Stand Base (x=4..27, y=32..44)
    # 3/4 Top Deck (x=5..26, y=32..36) with twin vermilion recessed wells
    c.hline(6, 26, 32, kuro[0])
    c.rect(5, 33, 25, 36, kuro[2])
    c.hline(6, 24, 33, kuro[3])
    c.rect(7, 34, 15, 35, red[2])   # left well for bow tips
    c.rect(18, 34, 24, 35, red[2])  # right well for quiver

    # Front Box Apron (x=5..25, y=37..42) & 3/4 Right Side Cheek (x=26..27)
    c.hline(4, 25, 37, kuro[3])
    c.rect(5, 38, 25, 42, kuro[1])
    c.vline(4, 37, 44, kuro[2])
    c.rect(26, 33, 27, 43, kuro[0])
    c.vline(26, 34, 42, kuro[1])
    # Flared sled feet & bottom molding
    c.hline(4, 26, 43, kuro[2])
    c.hline(4, 27, 44, dw[0])

    # Brass corner fittings & central golden family crest medallion on stand front
    for bx in (5, 24):
        c.px(bx, 38, yel[5])
        c.px(bx, 42, yel[4])
    c.rect(14, 39, 16, 41, yel[4])
    c.px(15, 39, yel[5])
    c.px(15, 40, kuro[1])

    # Upright black-lacquered bow support post & crossbars (x=6..16, y=15..34)
    c.rect(10, 15, 12, 34, kuro[1])
    c.vline(10, 15, 33, kuro[3])
    for cy in (16, 27):
        c.hline(6, 16, cy, kuro[2])
        c.hline(6, 16, cy + 1, dw[0])
        c.px(6, cy, yel[4])
        c.px(16, cy, yel[4])

    # 3) Two Tall Asymmetrical Japanese Wakyu Longbows (和弓, y=2..40, grip 1/3 from bottom!)
    # Helper curve for authentic Wakyu limb profile
    bow_offsets = {
        2: 3, 3: 2, 4: 2, 5: 1, 6: 1, 7: 0, 8: 0, 9: 0,
        10: -1, 11: -1, 12: -1, 13: -1, 14: -1, 15: -1, 16: -1,
        17: -1, 18: 0, 19: 0, 20: 0, 21: 0, 22: 1, 23: 1, 24: 1,
        25: 1, 26: 1, 27: 1, 28: 1, 29: 1, 30: 1,  # Nigiri grip at y=27..30!
        31: 0, 32: 0, 33: 0, 34: 0, 35: 0, 36: 1, 37: 1, 38: 2, 39: 2, 40: 3,
    }

    # Taut vertical bowstrings drawn first so limbs overlap tips cleanly
    c.vline(9, 3, 39, crm[4])   # Left bowstring
    c.vline(15, 4, 39, straw[4])  # Right bowstring

    # Bow 1 (Left, base_x=6): Vermilion Shigeto-yumi (重藤弓) with white rattan rings
    for y, dx in bow_offsets.items():
        bx = 6 + dx
        if 27 <= y <= 30:
            col = teal[4] if y % 2 == 0 else wht[5]  # leather & rattan grip (握り)
        elif y in (2, 40):
            col = yel[5]  # brass/horn hazu nock tip
        elif y % 3 == 0:
            col = crm[6]  # crisp white rattan binding (藤巻)
        else:
            col = red[4] if y < 26 else red[3]
        c.px(bx, y, col)
        if 5 <= y <= 37 and y not in (27, 28, 29, 30):
            c.px(bx + 1, y, dw[1] if y % 3 != 0 else crm[4])

    # Bow 2 (Center, base_x=12): Glossy Black & Gold-Banded Bow (黒塗弓)
    for y, dx in bow_offsets.items():
        if y == 2:
            continue
        bx = 12 + dx
        if 27 <= y <= 30:
            col = aka[4] if y % 2 == 0 else yel[4]
        elif y in (3, 40):
            col = yel[4]
        elif y % 4 == 0:
            col = red[3]
        else:
            col = kuro[3] if y < 22 else kuro[2]
        c.px(bx, y, col)
        if 6 <= y <= 36:
            c.px(bx + 1, y, kuro[0])

    # 4) Ceremonial Fur & Lacquer Quiver (箙 Ebira, x=18..26, y=24..39) + Arrows (y=8..25)
    # 7 Bristling White-Feathered Arrows (征矢) fanning out above quiver
    arrow_specs = [
        (17, 19, 10),
        (19, 20, 8),
        (21, 21, 9),
        (23, 22, 8),
        (25, 23, 9),
        (27, 24, 11),
    ]
    for x_top, x_bot, y_top in arrow_specs:
        # Bamboo shaft
        c.line(x_top, y_top + 4, x_bot, 25, straw[4] if (x_top % 2 == 0) else cedar[4])
        # Crisp white hawk-banded fletching (羽根, y_top+1 .. y_top+5)
        for fy in range(y_top + 1, y_top + 6):
            fcol = cha[2] if fy == y_top + 3 else wht[6]
            c.px(x_top, fy, fcol)
            if x_top > 17:
                c.px(x_top - 1, fy, wht[4] if fy != y_top + 3 else kuro[2])
        # Vermilion/gold arrow nock (筈)
        c.px(x_top, y_top, red[4])
        c.px(x_top, y_top + 1, yel[4])

    # 3/4 Quiver Box (箙, x=18..26, y=24..39)
    c.hline(18, 25, 24, red[3])      # vermilion top rim
    c.rect(19, 25, 24, 26, straw[3]) # woven bamboo arrow grid inside mouth
    c.rect(18, 27, 24, 39, kuro[1])  # black lacquer frame
    c.rect(25, 25, 26, 38, kuro[0])  # 3/4 right side cheek
    c.vline(25, 26, 37, kuro[1])
    # Boar-fur front panel (猪毛, x=19..23, y=28..38)
    for y in range(28, 39):
        for x in range(19, 24):
            fur = cha[5] if (x + y) % 3 == 0 else (cha[3] if (x + y) % 2 == 0 else soil[2])
            c.px(x, y, fur)
    # Brass quiver corners & vermilion silk cord tie
    c.px(18, 27, yel[4])
    c.px(24, 27, yel[4])
    c.px(18, 39, yel[4])
    c.px(24, 39, yel[4])
    c.hline(18, 24, 33, red[3])
    c.rect(20, 32, 22, 34, red[4])
    c.px(21, 33, yel[4])

    return c


# ==============================================================================
# 5. se-ogv2-chigaidana-shelf.png (48x48, 3x3 tiles)
#    Aristocratic Shoin-zukuri staggered alcove cabinet (違い棚・天袋・地袋)
# ==============================================================================
def make_chigaidana_shelf(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(48, 48)
    kuro = R["kuro"]
    dw = R["darkwood"]
    wood = R["wood"]
    cedar = R["cedar"]
    crm = R["cream"]
    straw = R["straw"]
    yel = R["yellow"]
    red = R["red"]
    navy = R["navy"]
    blue = R["blue"]
    teal = R["teal"]
    midori = R["midori"]
    fol = R["foliage"]
    grn = R["green"]
    moss = R["moss"]
    steel = R["steel"]
    wht = R["white"]
    pave = R["pavement"]

    # 1) Floor contact shadow
    c.rect(4, 42, 46, 46, pave[0])
    c.hline(5, 45, 44, kuro[0])

    # 2) 3/4 Cedar Alcove Cabinet Frame (x=3..44, y=3..44)
    # 3/4 Top Roof Plane (y=3..7)
    c.hline(5, 44, 3, dw[0])
    c.rect(4, 4, 43, 6, cedar[4])
    c.hline(4, 32, 4, cedar[5])
    c.hline(6, 41, 5, cedar[3])
    c.hline(3, 42, 7, wood[3])
    c.hline(3, 42, 8, dw[1])

    # 3/4 Right Side Cheek Wall (x=42..44, y=4..43)
    c.vline(42, 7, 43, wood[2])
    c.vline(43, 4, 43, wood[1])
    c.vline(44, 3, 42, dw[0])

    # Left Upright Pillar (x=3..5, y=7..44)
    c.vline(3, 7, 44, dw[0])
    c.vline(4, 7, 43, cedar[4])
    c.vline(5, 8, 43, wood[2])

    # Warm Juraku Sand-Plaster Alcove Back Wall (聚楽壁, x=6..41, y=9..36)
    for y in range(9, 37):
        for x in range(6, 42):
            if y < 12 or (x > 27 and y < 18):
                col = straw[3]
            elif (x + y) % 6 == 0:
                col = crm[3]
            else:
                col = crm[4]
            c.px(x, y, col)

    # 3) Upper-Left Tenbukuro Painted Sliding Doors (天袋, x=6..26, y=9..18)
    c.rect(6, 9, 25, 16, crm[5])
    c.rect(26, 9, 27, 17, wood[1])  # 3/4 right cheek of tenbukuro box
    # Kano-style gold mist & distant green hills on tiny fusuma doors
    c.hline(7, 24, 9, yel[4])
    c.hline(7, 14, 10, yel[5])
    c.hline(17, 24, 10, crm[6])
    for mx, mh in ((8, 2), (10, 3), (12, 2), (19, 2), (21, 3), (23, 2)):
        for dy in range(mh):
            c.px(mx, 15 - dy, midori[4] if dy == mh - 1 else midori[3])
            c.px(mx + 1, 15 - dy, midori[3])
    # Black lacquer center stile & round brass hikite pulls
    c.vline(15, 9, 16, kuro[1])
    c.px(13, 13, kuro[1])
    c.px(13, 12, yel[4])
    c.px(17, 13, kuro[1])
    c.px(17, 12, yel[4])
    # Tenbukuro bottom cedar shelf rail (y=17..18) + shadow on plaster
    c.hline(6, 26, 17, cedar[4])
    c.hline(6, 27, 18, dw[1])
    c.hline(6, 26, 19, straw[2])

    # 4) Signature Asymmetrical Staggered Shelves (違い棚 Chigaidana)
    # Upper-Right Shelf (上棚, x=20..41, y=20..22) + upturned fudegaeshi lip at x=20..21
    c.rect(20, 19, 21, 21, cedar[4])
    c.hline(20, 41, 20, cedar[5])
    c.hline(20, 41, 21, cedar[4])
    c.hline(20, 41, 22, dw[1])
    c.hline(21, 41, 23, straw[2])  # cast shadow on plaster

    # Lower-Left Shelf (下棚, x=6..26, y=26..28) + upturned lip at x=25..26
    c.rect(25, 25, 26, 27, cedar[4])
    c.hline(6, 26, 26, cedar[5])
    c.hline(6, 26, 27, cedar[4])
    c.hline(6, 26, 28, dw[1])
    c.hline(6, 25, 29, straw[2])

    # Carved vertical Ebizuka peg post (海老束, x=23..24, y=22..26) joining the shelves
    c.vline(23, 22, 26, cedar[3])
    c.vline(24, 22, 26, dw[2])

    # 5) Aristocratic Display Treasures:
    # (A) Miniature Pine Bonsai (松盆栽, x=29..39, y=10..20) on Upper-Right Shelf
    c.rect(31, 18, 37, 19, blue[3])
    c.hline(30, 38, 18, blue[4])
    c.hline(31, 37, 20, blue[1])
    c.hline(32, 36, 17, moss[3])
    # Twisted miniature trunk
    c.px(34, 17, wood[3])
    c.px(33, 16, wood[4])
    c.px(34, 15, wood[2])
    c.px(35, 14, wood[3])
    # Sculpted pine needle pads
    for bx, by, br in ((31, 14, 2), (35, 12, 3), (37, 15, 2)):
        c.rect(bx - br, by, bx + br, by + 1, fol[2])
        c.hline(bx - br, bx + br, by - 1, fol[4])
        c.hline(bx - br + 1, bx + br - 1, by - 2, grn[4])

    # (B) Celadon Three-Legged Incense Burner (青磁香炉, x=15..20, y=18..26) on Lower-Left Shelf
    c.rect(15, 22, 20, 24, teal[4])
    c.hline(16, 19, 22, midori[6])  # lustrous celadon glaze highlight
    c.hline(15, 20, 24, teal[2])
    c.px(16, 25, teal[3])
    c.px(19, 25, teal[2])
    # Pierced silver/gold domed lid + delicate incense smoke wisp
    c.hline(16, 19, 21, steel[5])
    c.hline(17, 18, 20, yel[5])
    c.px(17, 19, wht[5])
    c.px(18, 18, crm[6])

    # (C) Stacked Brocade Handscrolls (巻物, x=7..13, y=23..25) on Lower-Left Shelf
    c.rect(7, 24, 10, 25, red[3])
    c.px(7, 24, crm[6])
    c.rect(11, 24, 13, 25, navy[3])
    c.px(11, 24, crm[6])
    c.rect(9, 23, 12, 23, yel[4])
    c.px(9, 23, crm[6])

    # 6) Lower Base Deck, Left Jibukuro Sliding Cupboard (地袋) & Makie Document Box (y=34..44)
    # 3/4 Base Plinth & Jibukuro top rail
    c.hline(5, 41, 36, cedar[5])
    c.hline(5, 41, 37, cedar[4])

    # Left Jibukuro low sliding doors (x=6..23, y=38..42)
    c.rect(6, 38, 23, 42, crm[5])
    c.hline(7, 22, 39, yel[4])
    c.vline(14, 38, 42, kuro[1])
    c.px(12, 40, kuro[1])
    c.px(16, 40, kuro[1])
    c.vline(24, 37, 43, wood[2])

    # Right open alcove floor (x=25..41, y=37..42) holding Black-Gold Makie Box (文箱)
    c.rect(25, 38, 41, 42, cedar[3])
    c.hline(25, 41, 42, wood[2])
    # Makie Lacquer Document Box (x=27..35, y=34..39)
    c.rect(27, 34, 34, 36, kuro[2])
    c.hline(28, 33, 34, kuro[3])
    c.px(29, 35, yel[5])            # gold makie crest
    c.px(30, 35, yel[4])
    c.px(32, 35, yel[4])
    c.vline(31, 34, 38, red[4])     # vermilion silk tie cord
    c.rect(27, 37, 34, 39, kuro[1])
    c.vline(35, 35, 38, kuro[0])    # 3/4 right edge of box
    # Rolled scroll beside box (x=37..40, y=37..39)
    c.rect(37, 37, 40, 38, teal[3])
    c.px(37, 37, crm[6])

    # Front cabinet sill molding
    c.hline(3, 42, 43, wood[2])
    c.hline(3, 42, 44, dw[0])

    return c


# ==============================================================================
# 6. se-ogv2-shokudai-pair.png (32x32, 2x2 tiles)
#    Pair of tall castle forged-iron & brass floor candlestands (燭台一対・和蝋燭)
# ==============================================================================
def draw_single_shokudai(
    c: Canvas, R: dict[str, list[Color]], cx: int, y_top: int, y_base: int
) -> None:
    kuro = R["kuro"]
    steel = R["steel"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    pave = R["pavement"]

    # 1) Grounded opaque floor contact shadow under tripod ring
    c.rect(cx - 5, y_base - 1, cx + 6, y_base + 1, pave[0])
    c.hline(cx - 4, cx + 5, y_base, kuro[0])

    # 2) Forged-Iron Tripod Arched Feet & Stabilizer Ring (三脚)
    # 3/4 iron ring connecting feet
    c.hline(cx - 4, cx + 4, y_base - 2, steel[2])
    c.hline(cx - 4, cx + 4, y_base, kuro[1])
    c.px(cx - 5, y_base - 1, steel[3])
    c.px(cx + 5, y_base - 1, kuro[1])

    # Three splayed arched legs rising to lower brass collar (y_base - 5)
    c.line(cx - 1, y_base - 5, cx - 5, y_base - 1, steel[3])
    c.line(cx - 1, y_base - 4, cx - 4, y_base, kuro[1])
    c.line(cx + 1, y_base - 5, cx + 5, y_base - 1, kuro[2])
    c.line(cx + 1, y_base - 4, cx + 4, y_base, kuro[0])
    c.vline(cx, y_base - 5, y_base + 1, steel[3])  # front center leg
    c.px(cx + 1, y_base + 1, kuro[0])

    # Lower brass collar node
    c.hline(cx - 1, cx + 1, y_base - 5, yel[4])
    c.px(cx - 1, y_base - 5, yel[5])

    # 3) Slender Forged-Iron Shaft with Brass Node & Wick-Trimmer Hook
    y_pan = y_top + 9
    c.vline(cx - 1, y_pan + 2, y_base - 6, steel[3])
    c.vline(cx, y_pan + 2, y_base - 6, kuro[1])

    mid_y = (y_pan + 2 + y_base - 6) // 2
    # Brass mid-shaft decorative ring (節)
    c.hline(cx - 1, cx + 1, mid_y, yel[5])
    c.px(cx + 1, mid_y, yel[3])
    # Hanging iron wick-scissors / oil ring on right side (しん切り掛け)
    c.px(cx + 1, mid_y - 2, steel[3])
    c.px(cx + 2, mid_y - 1, steel[2])
    c.vline(cx + 2, mid_y, mid_y + 2, kuro[2])

    # 4) Wide 3/4 Brass & Iron Drip Saucer (受け皿, y_pan - 1 .. y_pan + 2)
    c.hline(cx - 4, cx + 4, y_pan - 1, yel[4])
    c.hline(cx - 5, cx + 5, y_pan, yel[5])
    # Warm golden candle glow inside concave pan
    c.hline(cx - 2, cx + 2, y_pan, wht[5])
    c.px(cx + 5, y_pan, yel[3])
    # Underside bowl & brass socket
    c.hline(cx - 4, cx + 4, y_pan + 1, org[3])
    c.px(cx - 4, y_pan + 1, kuro[2])
    c.px(cx + 4, y_pan + 1, kuro[1])
    c.hline(cx - 2, cx + 2, y_pan + 2, kuro[1])

    # 5) Thick Flared-Top White Japanese Sumac-Wax Candle (和蝋燭, y_top+4 .. y_pan-1)
    # Narrower base (2px) flaring to wider flat top (4px)
    c.rect(cx - 1, y_top + 7, cx, y_top + 8, wht[5])
    c.px(cx, y_top + 8, crm[4])
    c.rect(cx - 2, y_top + 4, cx + 1, y_top + 6, wht[5])
    c.vline(cx - 2, y_top + 4, y_top + 6, wht[6])  # bright lit left wax edge
    c.vline(cx + 1, y_top + 5, y_top + 6, crm[4])  # warm right wax shade
    c.hline(cx - 2, cx + 1, y_top + 4, crm[6])     # glowing top wax rim

    # 6) Luminous Multi-Tone Flame & Rush-Pith Wick (炎, y_top .. y_top + 3)
    c.px(cx, y_top + 3, kuro[1])         # charred rush wick (燈芯)
    c.px(cx - 1, y_top + 3, wht[6])      # incandescent flame core
    c.rect(cx - 1, y_top + 2, cx, y_top + 2, wht[6])
    c.px(cx + 1, y_top + 2, yel[4])
    c.hline(cx - 1, cx + 1, y_top + 1, yel[5])
    c.px(cx + 1, y_top + 1, org[4])
    c.px(cx, y_top, org[4])              # flickering flame tip
    c.px(cx - 1, y_top, red[3])


def make_shokudai_pair(R: dict[str, list[Color]]) -> Canvas:
    c = Canvas(32, 32)
    # Slight 3/4 stagger: rear-left candlestand (higher) & front-right candlestand (lower)
    draw_single_shokudai(c, R, cx=9, y_top=2, y_base=27)
    draw_single_shokudai(c, R, cx=22, y_top=4, y_base=29)
    return c


# ==============================================================================
# Batch Entrypoint & Strict Verification
# ==============================================================================
def main() -> int:
    ramps = load_ramps(PALETTE_PATH)
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("se-ogv2-gold-byobu-tiger.png", make_gold_byobu_tiger),
        ("se-ogv2-war-camp-map-table.png", make_war_camp_map_table),
        ("se-ogv2-tanegashima-gun-rack.png", make_tanegashima_gun_rack),
        ("se-ogv2-yumi-ya-stand.png", make_yumi_ya_stand),
        ("se-ogv2-chigaidana-shelf.png", make_chigaidana_shelf),
        ("se-ogv2-shokudai-pair.png", make_shokudai_pair),
    ]

    all_ok = True
    for filename, builder in jobs:
        out_path = OUT_DIR / filename
        canvas = builder(ramps)
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:34s} | {rep.width:2d}x{rep.height:<2d} | "
            f"opaque={rep.opaque_pixels:4d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} | sha256={rep.pixel_sha256} | {status}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
