#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c12_transit_airport — Batch c12_b01 (지하철 개찰구·발매기·안내·승강장 10종)

Strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px).
Obeys Form-Class A/B/C physical-depth 3/4 orthographic perspective rules.
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            hs = h.lstrip("#")
            r, g, b = int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, col)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def glyph(self, x: int, y: int, ch: str, col: tuple[int, int, int, int]) -> int:
        """Draw crisp 3x5 / 4x5 / 5x5 pixel glyph and return its pixel width."""
        patterns = {
            "1": [".#.", "##.", ".#.", ".#.", "###"],
            "2": ["###", "..#", "###", "#..", "###"],
            "3": ["###", "..#", ".##", "..#", "###"],
            "4": ["#.#", "#.#", "###", "..#", "..#"],
            "0": ["###", "#.#", "#.#", "#.#", "###"],
            "M": ["#...#", "##.##", "#.#.#", "#...#", "#...#"],
            "I": ["###", ".#.", ".#.", ".#.", "###"],
            "N": ["#..#", "##.#", "#.##", "#..#", "#..#"],
            "F": ["####", "#...", "###.", "#...", "#..."],
            "O": [".##.", "#..#", "#..#", "#..#", ".##."],
            "K": ["#..#", "#.#.", "##..", "#.#.", "#..#"],
            "S": [".###", "#...", ".##.", "...#", "###."],
            "?": ["###", "..#", ".##", "...", ".#."],
        }
        pat = patterns.get(ch)
        if not pat:
            return 0
        for dy, row in enumerate(pat):
            for dx, c in enumerate(row):
                if c == "#":
                    self.set(x + dx, y + dy, col)
        return len(pat[0])

    def save(self, name: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{name}.png"
        self.img.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c12-subway-gate-3 (64x32, Class C)
# Modern brushed-stainless Korean/Japanese subway automatic IC-card ticket
# turnstile gates with glowing green arrows and red flaps (4 pedestals = 3 lanes)
# ---------------------------------------------------------------------------
def gen_subway_gate_3() -> Path:
    c = Canvas(64, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    nv = R["navy"]
    gr = R["green"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    yl = R["yellow"]
    asp = R["asphalt"]

    ped_xs = [(2, 10), (19, 27), (36, 44), (53, 61)]
    lane_xs = [(11, 18), (28, 35), (45, 52)]

    # Ground shadow & subtle floor threshold guide bars across lanes
    for lx0, lx1 in lane_xs:
        c.rect(lx0, 26, lx1, 28, asp[1])
        c.hline(lx0, lx1, 27, asp[2])
        # Yellow tactile safety ticks at lane entry
        c.set(lx0 + 1, 29, yl[2])
        c.set(lx1 - 1, 29, yl[2])

    # Ground contact shadow under & right of pedestals
    for x0, x1 in ped_xs:
        c.rect(x0 + 1, 29, min(63, x1 + 2), 30, asp[0])
        c.vline(min(63, x1 + 1), 12, 29, asp[0])

    # Retractable red acrylic butterfly flaps in the 3 lanes (y=13..24)
    for idx, (lx0, lx1) in enumerate(lane_xs):
        # Hinge brackets on inner sides of pedestals
        c.vline(lx0, 14, 23, ku[2])
        c.vline(lx1, 14, 23, ku[2])
        if idx < 2:
            # Open/ready lane: chamfered red butterfly flaps pivoted open, leaving walk path
            c.vline(lx0 + 1, 14, 23, rd[3])
            c.vline(lx0 + 2, 16, 21, rd[4])
            c.set(lx0 + 1, 14, rd[5])
            c.set(lx0 + 2, 16, pk[5])
            c.set(lx0 + 1, 23, rd[1])

            c.vline(lx1 - 1, 14, 23, rd[2])
            c.vline(lx1 - 2, 16, 21, rd[3])
            c.set(lx1 - 1, 14, rd[4])
            c.set(lx1 - 2, 16, rd[4])
            c.set(lx1 - 1, 23, rd[0])
        else:
            # Lane 3 (closed/opposing lane): iconic V-notched twin red butterfly wings
            c.rect(lx0 + 1, 14, lx0 + 3, 23, rd[3])
            c.rect(lx0 + 4, 14, lx1 - 1, 23, rd[2])
            # Raised outer shoulder corners (y=13) creating classic butterfly V-notch in center
            c.hline(lx0 + 1, lx0 + 2, 13, rd[5])
            c.set(lx0 + 3, 14, rd[5])
            c.set(lx0 + 4, 14, rd[4])
            c.hline(lx0 + 5, lx1 - 1, 13, rd[4])
            # Translucent acrylic specular highlight & white Do-Not-Enter horizontal bar
            c.set(lx0 + 1, 15, pk[5])
            c.set(lx0 + 2, 16, pk[4])
            c.vline(lx0 + 3, 15, 22, rd[1])
            c.hline(lx0 + 2, lx0 + 5, 18, R["white"][6])
            c.hline(lx0 + 1, lx1 - 1, 23, rd[0])

    # Draw 4 brushed-stainless pedestals (strictly vertical outer walls, rounded front/back ends)
    for idx, (x0, x1) in enumerate(ped_xs):
        # Rounded rear cap of top deck (y=3)
        c.hline(x0 + 1, x1 - 1, 3, st[1])
        # Outline vertical left/right walls (y=4..28)
        c.vline(x0, 4, 28, st[0])
        c.vline(x1, 4, 28, st[0])
        c.hline(x0 + 1, x1 - 1, 29, ku[0])

        # Top deck (y=4..11, 8px deep elongated stainless top + slanted IC reader pad)
        for y in range(4, 11):
            tone = cw[4] if y <= 5 else (st[6] if y <= 7 else st[5])
            c.hline(x0 + 1, x1 - 1, y, tone)
        # Left brushed highlight & right subtle shade on top deck
        c.vline(x0 + 1, 4, 10, R["white"][5])
        c.vline(x1 - 1, 4, 10, st[4])

        # Rear sensor dome / status indicator bar at y=4..5
        if idx < 3:
            c.hline(x0 + 3, x1 - 3, 4, gr[3] if idx < 2 else rd[3])
        else:
            c.hline(x0 + 3, x1 - 3, 4, st[3])

        # Slanted IC card tap reader pad on front-top bevel (y=7..10)
        # On Korean/Japanese gates, right-hand pedestals (1, 2, 3) have the IC reader;
        # pedestal 0 has an auxiliary metal cap / staff card housing so all 4 look rich.
        c.rect(x0 + 2, 7, x1 - 2, 10, nv[1])
        c.hline(x0 + 2, x1 - 2, 7, nv[2])
        if idx >= 1:
            # Glowing cyan/teal T-money contactless ring
            c.hline(x0 + 3, x1 - 3, 8, tl[4])
            c.hline(x0 + 3, x1 - 3, 9, tl[3])
            c.set(x0 + 4, 8, R["white"][6])
        else:
            # Barcode / QR sensor window
            c.rect(x0 + 3, 8, x1 - 3, 9, ku[2])
            c.set(x0 + 4, 8, yl[4])

        # Front bullnose edge (y=11) & shadow groove (y=12)
        c.hline(x0 + 1, x1 - 1, 11, R["white"][5])
        c.hline(x0 + 1, x1 - 1, 12, st[2])

        # Front vertical brushed stainless body (y=13..26)
        for x in range(x0 + 1, x1):
            dx = x - (x0 + 1)
            if dx == 0:
                col = st[6]
            elif dx <= 2:
                col = st[5]
            elif dx <= 4:
                col = st[4]
            else:
                col = st[3]
            c.vline(x, 13, 26, col)

        # Dark OLED lane indicator display panel on front face (y=14..22)
        c.rect(x0 + 2, 14, x1 - 2, 22, ku[0])
        c.hline(x0 + 2, x1 - 2, 14, ku[2])

        # Lane status icons: pedestals 0 & 1 show green enter arrows, pedestal 2 shows red X,
        # pedestal 3 shows green wheelchair/IC icon or arrow
        cx = (x0 + x1) // 2
        if idx in (0, 1):
            # Glowing green forward/up arrow
            c.set(cx, 16, gr[5])
            c.hline(cx - 1, cx + 1, 17, gr[5])
            c.set(cx - 2, 18, gr[4])
            c.set(cx, 18, gr[5])
            c.set(cx + 2, 18, gr[4])
            c.vline(cx, 19, 21, gr[4])
        elif idx == 2:
            # Glowing red Do-Not-Enter X / circle
            c.set(cx - 1, 16, rd[4])
            c.set(cx + 1, 16, rd[4])
            c.set(cx, 17, rd[5])
            c.set(cx, 18, R["white"][6])
            c.set(cx - 1, 19, rd[4])
            c.set(cx + 1, 19, rd[4])
            c.hline(cx - 1, cx + 1, 21, rd[2])
        else:
            # QR / card tap status green bar
            c.rect(cx - 1, 16, cx + 1, 18, tl[4])
            c.set(cx, 17, R["white"][6])
            c.hline(cx - 1, cx + 1, 20, gr[4])

        # Dark recessed rubber kick plinth (y=27..28)
        c.rect(x0 + 1, 27, x1 - 1, 28, ku[1])
        c.set(x0 + 1, 27, ku[2])

    return c.save("mo2k-c12-subway-gate-3")


# ---------------------------------------------------------------------------
# 2. mo2k-c12-subway-ticket-vm (32x48, Class A)
# Navy-and-silver subway station automated transit-card vending & T-money
# reload kiosk with glowing route map screen
# ---------------------------------------------------------------------------
def gen_subway_ticket_vm() -> Path:
    c = Canvas(32, 48)
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    gr = R["green"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    asp = R["asphalt"]

    x0, x1 = 3, 27  # 25px wide cabinet, strictly vertical walls

    # Ground contact shadow (right & bottom)
    c.rect(x0 + 2, 45, x1 + 2, 46, asp[0])
    c.rect(x1 + 1, 10, x1 + 2, 45, asp[0])

    # Outer cabinet silhouette (colored dark navy outline)
    c.box_outline(x0, 2, x1, 45, nv[0])

    # Class A Top Deck (y=3..8, 6px deep horizontal plane)
    for y in range(3, 9):
        col = nv[4] if y <= 4 else (nv[3] if y <= 6 else nv[2])
        c.hline(x0 + 1, x1 - 1, y, col)
    # Top deck silver front bezel & vent hatch
    c.rect(x0 + 4, 4, x1 - 4, 6, nv[2])
    c.hline(x0 + 4, x1 - 4, 4, nv[1])
    c.vline(x0 + 1, 3, 8, nv[5])
    # 1px crisp front roof edge (y=9) + 2px overhanging eave shadow (y=10..11)
    c.hline(x0 + 1, x1 - 1, 9, cw[4])
    c.hline(x0 + 1, x1 - 1, 10, nv[0])
    c.hline(x0 + 1, x1 - 1, 11, nv[1])

    # Illuminated transit header fascia (y=12..15)
    c.rect(x0 + 1, 12, x1 - 1, 15, bl[2])
    c.hline(x0 + 1, x1 - 1, 12, bl[3])
    # Line-2 green dot + glowing white/yellow header title blocks ("T-MONEY / TICKET")
    c.rect(x0 + 3, 13, x0 + 4, 14, gr[4])
    for tx in (9, 11, 13, 16, 18, 20, 22):
        c.set(tx, 13, wh[6])
        c.set(tx, 14, cw[4])
    c.hline(x0 + 20, x0 + 22, 13, yl[4])

    # Side navy frame pillars (y=16..43)
    c.rect(x0 + 1, 16, x0 + 2, 43, nv[3])
    c.vline(x0 + 1, 16, 43, nv[4])
    c.rect(x1 - 2, 16, x1 - 1, 43, nv[1])

    # Recessed brushed-silver terminal bay (x=6..24, y=16..33)
    c.rect(6, 16, 24, 33, cw[3])
    c.hline(6, 24, 16, st[2])  # recessed overhang shadow inside bay
    c.vline(6, 17, 33, st[2])
    c.hline(6, 24, 33, wh[5])  # sunlit bottom sill of recessed bay

    # Glowing interactive Route Map & Fare Touchscreen (x=7..18, y=18..28)
    c.box_outline(7, 18, 18, 28, ku[1])
    c.rect(8, 19, 17, 27, wh[5])
    # Top blue UI banner inside screen
    c.hline(8, 17, 19, bl[3])
    c.set(9, 19, wh[6])
    c.set(11, 19, yl[4])
    # Mini colorful subway lines on touch screen
    c.box_outline(10, 21, 15, 25, gr[4])  # Line 2 green loop!
    c.hline(8, 17, 23, bl[3])              # Line 1 blue
    c.line(9, 26, 16, 20, or_[3])          # Line 3 orange
    c.set(10, 23, wh[6])
    c.set(15, 23, wh[6])
    c.set(13, 21, rd[4])
    # Bottom language / quick-reload UI buttons on screen
    c.hline(8, 10, 27, bl[4])
    c.hline(12, 14, 27, gr[4])
    c.hline(16, 17, 27, or_[4])

    # Below-screen quick fare physical buttons & speaker grille (x=7..18, y=30..32)
    for bx, bcol in ((8, yl[4]), (11, bl[4]), (14, gr[4]), (17, rd[3])):
        c.rect(bx, 30, bx + 1, 31, bcol)

    # Right payment & reload column (x=20..24, y=18..32)
    c.rect(20, 18, 23, 32, st[4])
    # Banknote acceptor with glowing green LED entry
    c.rect(20, 19, 23, 21, ku[1])
    c.hline(21, 22, 19, gr[5])
    c.hline(21, 22, 20, ku[0])
    # Coin slot (silver & yellow tag)
    c.set(20, 23, yl[4])
    c.rect(21, 23, 22, 24, ku[1])
    # T-money card reload cradle at bottom-right of console (y=26..31)
    c.rect(20, 26, 23, 31, nv[0])
    c.hline(20, 23, 26, tl[4])  # glowing cyan ready bar
    # White/blue transit card resting in cradle
    c.rect(21, 28, 22, 30, wh[5])
    c.hline(21, 22, 28, bl[4])

    # Lower cabinet service panel (x=6..24, y=34..43)
    c.hline(6, 24, 34, nv[1])
    c.rect(6, 35, 24, 43, st[4])
    c.vline(6, 35, 43, st[5])
    c.vline(24, 35, 43, st[2])
    # Recessed card & change retrieval scoop tray (x=9..18, y=36..40)
    c.rect(9, 36, 18, 40, ku[0])
    c.hline(9, 18, 36, ku[2])
    c.hline(10, 17, 40, st[5])
    c.set(12, 38, tl[4])  # dispensed card glint
    c.set(13, 38, wh[5])
    # Maintenance keyhole & ventilation louvers
    c.set(21, 37, ku[1])
    c.hline(20, 22, 40, st[2])
    c.hline(20, 22, 42, st[2])

    # Dark steel plinth base (y=44)
    c.hline(x0 + 1, x1 - 1, 44, ku[1])

    return c.save("mo2k-c12-subway-ticket-vm")


# ---------------------------------------------------------------------------
# 3. mo2k-c12-subway-route-map (64x32, Class B)
# Backlit subway concourse wall map displaying vibrant multi-color metro lines
# (green/blue/orange/red) and interchange dots
# ---------------------------------------------------------------------------
def gen_subway_route_map() -> Path:
    c = Canvas(64, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    nv = R["navy"]
    wh = R["white"]
    gl = R["glass"]
    gr = R["green"]
    bl = R["blue"]
    or_ = R["orange"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    asp = R["asphalt"]

    x0, x1 = 2, 61
    y0, y1 = 2, 28

    # Wall drop shadow (right & bottom)
    c.hline(x0 + 2, x1 + 1, y1 + 1, asp[0])
    c.vline(x1 + 1, y0 + 2, y1 + 1, asp[0])

    # Class B slim wall lightbox top bezel (2px slim aluminum depth: y=2..3)
    c.box_outline(x0, y0, x1, y1, ku[0])
    c.hline(x0 + 1, x1 - 1, y0, st[5])
    c.hline(x0 + 1, x1 - 1, y0 + 1, cw[4])
    # Outer metallic silver-charcoal frame bevel
    c.vline(x0 + 1, y0 + 2, y1 - 1, st[4])
    c.vline(x1 - 1, y0 + 2, y1 - 1, st[2])
    c.hline(x0 + 1, x1 - 1, y1 - 1, st[3])

    # Top transit header strip (x=4..59, y=4..7)
    c.rect(4, 4, 59, 7, nv[1])
    c.hline(4, 59, 4, nv[2])
    # Green Line-2 circle emblem + header title text pixels
    c.rect(6, 5, 8, 6, gr[4])
    c.set(7, 5, wh[6])
    for tx in (11, 12, 14, 16, 17, 19, 21, 22, 25, 27, 28, 30, 32):
        c.set(tx, 5, wh[6])
        c.set(tx, 6, cw[3])
    # Right header Fare Guide yellow pill
    c.rect(47, 5, 57, 6, yl[4])
    for tx in (49, 51, 53, 55):
        c.set(tx, 5, ku[0])

    # Main backlit map field (x=4..44, y=8..26)
    c.rect(4, 8, 44, 26, wh[6])
    # Subtle lightbox edge glow gradient
    c.hline(4, 44, 8, cw[4])
    c.vline(4, 8, 26, cw[4])
    c.hline(4, 44, 26, wh[4])
    # Subtle zone grid lines
    for gx in (12, 20, 28, 36):
        for gy in range(9, 26, 2):
            c.set(gx, gy, wh[4])

    # Winding sky-blue river band (Han River motif across y=18..20)
    for rx in range(5, 44):
        ry = 19 if rx < 18 else (18 if rx < 31 else 20)
        c.set(rx, ry, gl[6])
        c.set(rx, ry + 1, gl[5])

    # --- Multi-color Metro Network ---
    # 1) Line 3 Orange (diagonal NW -> SE)
    c.line(8, 10, 21, 23, or_[3])
    c.line(21, 23, 37, 23, or_[3])
    c.line(37, 23, 41, 19, or_[4])

    # 2) Line 1 Royal Blue (horizontal-west -> central trunk -> north-east)
    c.hline(6, 25, 16, bl[3])
    c.line(25, 16, 33, 10, bl[3])
    c.hline(33, 42, 10, bl[3])
    c.vline(19, 10, 25, bl[2])

    # 3) Line 4 Sky/Teal line (NE -> SW crossing)
    c.line(10, 24, 16, 18, tl[3])
    c.hline(16, 31, 14, tl[3])
    c.line(31, 14, 39, 11, tl[4])

    # 4) Line 2 Iconic Green Circular Loop (x=13..34, y=11..22)
    c.hline(15, 32, 11, gr[4])
    c.hline(15, 32, 22, gr[3])
    c.vline(13, 13, 20, gr[4])
    c.vline(34, 13, 20, gr[3])
    c.set(14, 12, gr[4])
    c.set(33, 12, gr[4])
    c.set(14, 21, gr[3])
    c.set(33, 21, gr[3])

    # 5) Express Red / Shinbundang Line (vertical-right & diagonal)
    c.vline(28, 9, 25, rd[3])
    c.line(28, 17, 42, 17, rd[4])

    # Crisp Interchange Transfer Dots (dark ring + bright white core)
    interchanges = [
        (13, 16), (19, 11), (19, 16), (19, 22),
        (28, 11), (28, 14), (28, 17), (28, 22),
        (34, 17), (15, 22),
    ]
    for ix, iy in interchanges:
        c.rect(ix - 1, iy - 1, ix + 1, iy + 1, ku[1])
        c.set(ix, iy, wh[6])

    # "YOU ARE HERE" glowing red/yellow target marker at central hub (24, 16)
    c.rect(23, 15, 25, 17, rd[4])
    c.set(24, 16, yl[5])

    # Divider bar (x=45)
    c.vline(45, 8, 26, st[3])

    # Right-side Fare Table & Legend Column (x=46..59, y=8..26)
    c.rect(46, 8, 59, 26, cw[5])
    c.hline(46, 59, 8, cw[3])
    # Fare matrix table (y=10..17)
    c.rect(47, 9, 58, 10, bl[3])
    for fy in (12, 14, 16):
        c.hline(47, 51, fy, cw[3])
        c.hline(53, 58, fy, yl[3] if fy == 12 else cw[2])
    # Line color legend key rows (y=19..25)
    legend = [(19, gr[4]), (21, bl[3]), (23, or_[3]), (25, rd[3])]
    for ly, lcol in legend:
        c.hline(47, 49, ly, lcol)
        c.hline(51, 57, ly, st[3])

    return c.save("mo2k-c12-subway-route-map")


# ---------------------------------------------------------------------------
# 4. mo2k-c12-platform-psd-door (64x48, Class B)
# Glass-and-steel metro platform safety screen door unit with green Line-2
# stripe, station name band, and safety markings
# ---------------------------------------------------------------------------
def gen_platform_psd_door() -> Path:
    c = Canvas(64, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    gr = R["green"]
    yl = R["yellow"]
    rd = R["red"]
    or_ = R["orange"]
    nv = R["navy"]
    bl = R["blue"]
    asp = R["asphalt"]

    x0, x1 = 1, 62

    # Subtle ground shadow & platform yellow tactile safety blocks at base (y=44..46)
    c.rect(x0, 44, x1, 46, yl[3])
    c.hline(x0, x1, 44, yl[4])
    for jx in (16, 31, 47):
        c.vline(jx, 44, 46, or_[2])
    for tx in range(x0 + 2, x1 - 1, 3):
        if tx not in (16, 31, 47):
            c.set(tx, 45, yl[1])
    c.hline(x0 + 1, x1, 47, asp[0])

    # Outer architectural steel frame (x=1..62, y=1..43)
    c.box_outline(x0, 1, x1, 43, st[0])

    # Class B Slim Top Structural Header Beam (3px: y=2..4)
    c.hline(x0 + 1, x1 - 1, 2, cw[4])
    c.hline(x0 + 1, x1 - 1, 3, st[5])
    c.hline(x0 + 1, x1 - 1, 4, st[2])

    # Illuminated Station Name & Line-2 Header Fascia (y=5..13)
    c.rect(x0 + 1, 5, x1 - 1, 13, wh[6])
    c.hline(x0 + 1, x1 - 1, 5, cw[3])
    # Continuous Line-2 Green Band across bottom of header (y=11..12)
    c.rect(x0 + 1, 11, x1 - 1, 12, gr[3])
    c.hline(x0 + 1, x1 - 1, 11, gr[4])
    c.hline(x0 + 1, x1 - 1, 13, ku[1])

    # Central Line-2 Green Station Roundel Badge (x=28..35, y=6..12)
    c.rect(29, 6, 34, 12, gr[3])
    c.rect(28, 7, 35, 11, gr[4])
    c.rect(30, 8, 33, 10, wh[6])
    c.set(30, 9, gr[2])
    c.set(32, 9, gr[2])

    # Left previous-station arrow & glyphs, Right next-station name & arrow
    c.hline(5, 9, 8, gr[3])
    c.set(6, 7, gr[3])
    c.set(6, 9, gr[3])
    for gx in (12, 14, 15, 18, 20, 21, 23):
        c.vline(gx, 7, 9, ku[1])
    for gx in (39, 41, 42, 45, 47, 48, 50):
        c.vline(gx, 7, 9, ku[1])
    # Next station bold green arrow on right
    c.hline(54, 58, 8, gr[3])
    c.set(57, 7, gr[3])
    c.set(57, 9, gr[3])

    # Central overhead red/amber door-closing warning beacon lamp (x=30..33, y=3..4)
    c.rect(30, 3, 33, 4, rd[4])
    c.hline(31, 32, 3, or_[5])

    # Structural brushed-steel vertical pillars & door frames (y=14..43)
    # Left fixed bay: x=2..16 | Left sliding door: x=17..31 | Right sliding door: x=32..46 | Right fixed bay: x=47..61
    # Outer vertical mullions
    c.rect(2, 14, 3, 43, st[5])
    c.rect(15, 14, 16, 43, st[4])
    c.rect(47, 14, 48, 43, st[4])
    c.rect(60, 14, 61, 43, st[3])

    # Sliding door frames
    c.vline(17, 14, 43, cw[4])
    c.vline(18, 14, 43, st[4])
    c.vline(30, 14, 43, st[3])
    c.vline(31, 14, 43, ku[0])  # Dark rubber center meeting gasket
    c.vline(32, 14, 43, ku[1])
    c.vline(33, 14, 43, st[4])
    c.vline(45, 14, 43, st[4])
    c.vline(46, 14, 43, st[2])

    # Top door track rail (y=14..15) & bottom brushed kickplate (y=40..43)
    c.rect(4, 14, 59, 15, st[3])
    for px0, px1 in ((4, 14), (19, 29), (34, 44), (49, 59)):
        # Bottom stainless kickplate & silver threshold sill
        c.rect(px0, 40, px1, 42, st[4])
        c.hline(px0, px1, 40, cw[4])
        c.hline(px0, px1, 43, st[5])

        # Safety glass pane (y=16..39) — deep dark tunnel silhouette + smooth tinted glass sheen
        c.rect(px0, 16, px1, 39, gl[0])
        c.rect(px0, 17, px1, 26, gl[1])
        # Subtle tunnel cable / distant track rail behind glass
        c.hline(px0, px1, 21, nv[1])
        c.hline(px0, px1, 36, ku[1])
        # Clean smooth diagonal glass reflection band (top-left sheen, no noisy dots)
        for d in range(0, 5):
            c.set(px0 + 1 + d, 17 + d, gl[4])
            c.set(px0 + 2 + d, 17 + d, gl[5])
        for d in range(0, 3):
            c.set(px0 + 1 + d, 32 + d, gl[3])

    # Safety waist band & Line-2 green / yellow warning decals across all 4 glass panes (y=27..30)
    for px0, px1 in ((4, 14), (19, 29), (34, 44), (49, 59)):
        c.hline(px0, px1, 28, gr[4])
        c.hline(px0, px1, 29, gr[3])
        c.hline(px0, px1, 30, wh[5])

    # Sliding door "Do Not Lean / Arrows" safety stickers on center doors
    # Left door arrow pointing left + warning badge
    c.rect(22, 24, 25, 26, yl[4])
    c.set(23, 25, ku[0])
    c.hline(21, 25, 32, wh[5])
    c.set(22, 31, wh[5])
    c.set(22, 33, wh[5])
    # Right door arrow pointing right + red prohibitory circle
    c.rect(38, 24, 41, 26, rd[4])
    c.hline(39, 40, 25, wh[6])
    c.hline(38, 42, 32, wh[5])
    c.set(41, 31, wh[5])
    c.set(41, 33, wh[5])

    # Fixed side panel details: Left has illuminated ad/info poster, Right has green emergency exit push-bar
    c.rect(5, 18, 13, 26, cw[5])
    c.hline(5, 13, 18, bl[4])
    c.rect(6, 20, 9, 24, gl[5])
    c.hline(11, 12, 21, or_[4])
    c.hline(11, 12, 23, gr[4])

    # Right fixed panel emergency exit sign & push bar
    c.rect(51, 18, 57, 21, gr[4])
    c.set(53, 19, wh[6])
    c.set(54, 20, wh[6])
    c.hline(50, 58, 33, st[6])

    return c.save("mo2k-c12-platform-psd-door")


# ---------------------------------------------------------------------------
# 5. mo2k-c12-train-arrival-led (48x32, Class B)
# Ceiling-hung double-sided dark LED metro arrival indicator glowing
# amber/green '2 MIN' train approach icons
# ---------------------------------------------------------------------------
def gen_train_arrival_led() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    nv = R["navy"]
    gr = R["green"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    wh = R["white"]

    # Twin ceiling suspension rods & flange mounts (y=0..6)
    for rx in (10, 35):
        c.hline(rx - 2, rx + 4, 0, st[2])
        c.hline(rx - 1, rx + 3, 1, st[4])
        c.vline(rx, 2, 6, st[1])
        c.vline(rx + 1, 2, 6, cw[4])
        c.vline(rx + 2, 2, 6, st[3])

    x0, x1 = 2, 45
    y0, y1 = 7, 28

    # Outer dark anodized housing outline
    c.box_outline(x0, y0, x1, y1, ku[0])

    # Class B slim top housing bevel (3px: y=7..9 showing double-sided unit depth)
    c.hline(x0 + 1, x1 - 1, 7, ku[4])
    c.hline(x0 + 1, x1 - 1, 8, ku[5])
    c.hline(x0 + 1, x1 - 1, 9, st[5])  # 1px crisp front top rim

    # Brushed dark-charcoal aluminum frame (y=10..27)
    c.rect(x0 + 1, 10, x1 - 1, y1 - 1, ku[2])
    c.vline(x0 + 1, 10, y1 - 1, ku[4])
    c.vline(x1 - 1, 10, y1 - 1, ku[1])
    c.hline(x0 + 1, x1 - 1, y1 - 1, st[3])

    # Recessed pitch-dark LED matrix screen (x=5..42, y=11..25)
    c.rect(5, 11, 42, 25, ku[0])
    # Subtle unlit LED matrix dot texture
    for my in range(12, 25, 2):
        for mx in range(6, 42, 2):
            c.set(mx, my, nv[0])

    # Left panel: Line-2 green mini subway front icon (x=7..13, y=12..18)
    c.rect(7, 12, 13, 17, gr[3])
    c.hline(8, 12, 12, gr[4])
    c.rect(8, 13, 12, 14, nv[0])       # windshield
    c.set(9, 13, gr[5])                # destination LED on train
    c.set(11, 13, yl[4])
    c.set(8, 16, yl[5])                # twin glowing headlights
    c.set(12, 16, yl[5])
    c.hline(8, 12, 18, st[3])          # rail tie

    # Upper-right glowing amber/green '2 MIN' crisp pixel readout (y=12..16)
    c.glyph(16, 12, "2", yl[5])
    c.hline(16, 18, 16, or_[4])
    c.glyph(21, 12, "M", gr[5])
    c.glyph(27, 12, "I", gr[5])
    c.glyph(31, 12, "N", gr[5])

    # Right status indicator dots (bound direction / express badge)
    c.rect(37, 12, 40, 14, or_[4])
    c.hline(38, 39, 13, yl[5])
    c.hline(37, 40, 16, gr[4])

    # Divider dotted line (y=19)
    for mx in range(6, 42, 2):
        c.set(mx, 19, ku[2])

    # Lower row (y=20..24): Live Train Approach Track Diagram!
    # Track bar across x=7..40 at y=23
    c.hline(7, 40, 23, gr[2])
    # 3 station nodes: prev (x=10), next (x=24), THIS STATION (x=38)
    for sx in (10, 24):
        c.rect(sx, 22, sx + 1, 24, gr[4])
    # Current station pulsing target node at right (x=37..39)
    c.rect(37, 21, 39, 24, wh[6])
    c.set(38, 22, rd[4])

    # Glowing amber/yellow approaching mini-train icon between node 1 and node 2 (x=15..21, y=20..22)
    c.rect(15, 20, 20, 22, or_[4])
    c.hline(16, 20, 20, yl[5])
    c.set(21, 21, yl[5])  # nose headlight pointing right ->
    c.set(16, 21, ku[0])
    c.set(18, 21, ku[0])
    # Blinking approach chevron arrows '>>' ahead of train (x=28..33)
    c.set(28, 21, yl[4])
    c.set(29, 22, yl[5])
    c.set(28, 23, yl[4])
    c.set(32, 21, yl[4])
    c.set(33, 22, yl[5])
    c.set(32, 23, yl[4])

    return c.save("mo2k-c12-train-arrival-led")


# ---------------------------------------------------------------------------
# 6. mo2k-c12-subway-bench-stl (48x32, Class A)
# Clean perforated stainless-steel metro platform waiting bench with
# sculpted armrests and floor bolts
# ---------------------------------------------------------------------------
def gen_subway_bench_stl() -> Path:
    c = Canvas(48, 32)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    gr = R["green"]
    asp = R["asphalt"]

    # Ground contact shadow underneath beam and around 3 bolted legs
    c.rect(5, 28, 44, 29, asp[0])
    c.rect(7, 27, 13, 30, asp[0])
    c.rect(21, 27, 27, 30, asp[0])
    c.rect(35, 27, 42, 30, asp[0])

    # 3 Heavy cast-steel pedestal legs & bolted floor flange plates (y=22..29)
    for lx in (8, 22, 36):
        # Vertical leg post
        c.vline(lx, 22, 27, st[1])
        c.vline(lx + 1, 22, 27, cw[4])
        c.vline(lx + 2, 22, 27, st[4])
        c.vline(lx + 3, 22, 27, st[0])
        # Floor flange plate (6px wide) with visible silver floor bolts
        c.rect(lx - 1, 27, lx + 4, 28, st[3])
        c.hline(lx - 1, lx + 4, 27, st[5])
        c.hline(lx - 1, lx + 4, 29, st[0])
        c.set(lx - 1, 28, wh[6])  # left bolt head
        c.set(lx + 4, 28, wh[5])  # right bolt head

    # Under-seat heavy horizontal steel support beam (x=4..43, y=22..23)
    c.rect(4, 22, 43, 23, ku[2])
    c.hline(4, 43, 22, ku[1])

    # Bench outer bounds: x=2..45 (strictly vertical outer silhouette)
    # 4 individual ergonomic seat bays:
    bays = [(4, 12), (14, 22), (25, 33), (35, 43)]
    arm_xs = [2, 13, 23, 34, 44]  # 2px outer arms (2..3, 44..45), 1-2px inner arms

    # Backrest frame & 4 contoured perforated stainless seat backs (y=5..14)
    for bx0, bx1 in bays:
        # Top curved chrome rim of each seat back (y=5..6)
        c.hline(bx0 + 1, bx1 - 1, 5, st[0])
        c.hline(bx0 + 1, bx1 - 1, 6, wh[6])
        c.set(bx0, 6, st[0])
        c.set(bx1, 6, st[0])
        # Perforated vertical backrest face (y=7..13) shaded slightly cooler than horizontal seat pan
        c.rect(bx0, 7, bx1, 13, st[4])
        c.hline(bx0, bx1, 7, st[5])
        c.hline(bx0, bx1, 14, ku[1])  # crisp deep lumbar crease separating vertical back from horizontal seat!
        # Perforation dot matrix on backrest
        for py in (9, 11, 13):
            for px in range(bx0 + 1, bx1, 2):
                c.set(px, py, st[2])
    # Subtle green transit accent badge on seat 1 & seat 4 top rail
    c.hline(7, 9, 7, gr[4])
    c.hline(38, 40, 7, gr[4])

    # Class A Deep 3/4 Seat Deck (y=15..20, 6px sunlit horizontal seat plane!)
    c.rect(3, 15, 44, 20, cw[5])
    for bx0, bx1 in bays:
        c.hline(bx0, bx1, 15, cw[3])
        c.rect(bx0, 16, bx1, 19, wh[5])
        # Subtle perforation grid on sunlit horizontal seat pan
        for py in (16, 18):
            for px in range(bx0 + 1, bx1, 2):
                c.set(px, py, cw[3])
        # 1px bright front bullnose lip (y=20)
        c.hline(bx0, bx1, 20, wh[6])
        # 1px front skirt shadow apron (y=21)
        c.hline(bx0, bx1, 21, ku[1])

    # 5 Sculpted cast-aluminum armrests (strictly vertical profile from top-down 3/4)
    outer_arms = [(2, 3), (44, 45)]
    for ax0, ax1 in outer_arms:
        c.vline(ax0, 8, 21, st[0] if ax0 == 2 else st[4])
        c.vline(ax1, 8, 21, wh[5] if ax0 == 2 else st[0])
        c.hline(ax0, ax1, 8, st[0])
        c.hline(ax0, ax1, 9, wh[6])
        c.hline(ax0, ax1, 14, cw[5])
        c.hline(ax0, ax1, 21, st[0])

    inner_arms = [(13, 13), (23, 24), (34, 34)]
    for ax0, ax1 in inner_arms:
        c.rect(ax0, 9, ax1, 21, st[3])
        c.hline(ax0, ax1, 9, st[1])
        c.hline(ax0, ax1, 10, wh[6])
        c.vline(ax0, 11, 20, cw[5])
        c.hline(ax0, ax1, 21, st[1])

    return c.save("mo2k-c12-subway-bench-stl")


# ---------------------------------------------------------------------------
# 7. mo2k-c12-subway-coin-lock (48x48, Class A)
# Yellow-and-charcoal station digital touch-screen coin-locker wall with
# small, medium, and suitcase-sized doors
# ---------------------------------------------------------------------------
def gen_subway_coin_lock() -> Path:
    c = Canvas(48, 48)
    yl = R["yellow"]
    or_ = R["orange"]
    ku = R["kuro"]
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    gl = R["glass"]
    gr = R["green"]
    rd = R["red"]
    tl = R["teal"]
    bl = R["blue"]
    nv = R["navy"]
    asp = R["asphalt"]

    x0, x1 = 2, 45

    # Ground contact shadow (right & bottom)
    c.hline(x0 + 2, x1 + 1, 46, asp[0])
    c.vline(x1 + 1, 8, 46, asp[0])

    # Outer charcoal-steel cabinet outline (strictly vertical walls x=2 and x=45)
    c.box_outline(x0, 2, x1, 45, ku[0])

    # Class A Top Deck (y=3..8, 6px horizontal top plane + 1px front edge y=8)
    for y in range(3, 8):
        col = ku[4] if y <= 4 else ku[3]
        c.hline(x0 + 1, x1 - 1, y, col)
    # Subtle modular cabinet seam lines on top roof slab
    for sx in (13, 23, 34):
        c.vline(sx, 3, 7, ku[2])
    c.vline(x0 + 1, 3, 7, ku[5])
    # 1px crisp front roof edge (y=8) + 1px overhanging eave shadow (y=9)
    c.hline(x0 + 1, x1 - 1, 8, st[5])
    c.hline(x0 + 1, x1 - 1, 9, ku[0])

    # Illuminated yellow/charcoal header fascia (y=10..12)
    c.rect(x0 + 1, 10, x1 - 1, 12, ku[1])
    c.rect(4, 10, 14, 11, yl[4])
    # Tiny suitcase + key icon & text bars on header
    c.set(6, 10, ku[0])
    c.set(8, 10, ku[0])
    c.set(10, 10, ku[0])
    for tx in (17, 19, 20, 22, 25, 27, 29, 31):
        c.set(tx, 11, wh[5])
    c.hline(36, 43, 11, yl[4])

    # Interior charcoal frame grid background (y=13..43)
    c.rect(x0 + 1, 13, x1 - 1, 43, ku[1])

    def draw_yellow_door(dx0: int, dy0: int, dx1: int, dy1: int, occupied: bool) -> None:
        # Door fill in vibrant transit yellow with warm top-left bevel
        c.rect(dx0, dy0, dx1, dy1, yl[4])
        c.hline(dx0, dx1, dy0, yl[5])
        c.vline(dx0, dy0, dy1, yl[5])
        c.hline(dx0, dx1, dy1, or_[3])
        c.vline(dx1, dy0, dy1, yl[3])
        # Number plaque top-left
        c.hline(dx0 + 1, dx0 + 2, dy0 + 1, wh[6])
        # Electronic status LED (red = occupied, green = available) + recessed dark handle pocket
        hx = dx1 - 2
        hy = (dy0 + dy1) // 2
        c.set(hx, dy0 + 1, rd[4] if occupied else gr[4])
        c.rect(hx, hy, hx + 1, min(dy1 - 1, hy + 2), ku[1])
        # Louver vents near bottom on medium/large doors
        if dy1 - dy0 >= 9:
            c.hline(dx0 + 2, dx1 - 3, dy1 - 2, yl[2])
        if dy1 - dy0 >= 13:
            c.hline(dx0 + 2, dx1 - 3, dy1 - 4, yl[2])

    # Col 1 (x=4..12, 9px wide): 4 small doors (7px tall + 1px gap)
    small_ys = [(13, 19), (21, 27), (29, 35), (37, 43)]
    for i, (dy0, dy1) in enumerate(small_ys):
        draw_yellow_door(4, dy0, 12, dy1, occupied=(i in (1, 2)))

    # Col 2 (x=14..23, 10px wide): 1 top small yellow door + Charcoal Smart Touch Kiosk + 1 bottom small door
    draw_yellow_door(14, 13, 23, 19, occupied=False)

    # Smart Digital Touchscreen Control Unit (x=14..23, y=21..35)
    c.rect(14, 21, 23, 35, ku[2])
    c.hline(14, 23, 21, st[4])
    # Glowing blue/cyan LCD touchscreen (x=15..22, y=22..28)
    c.rect(15, 22, 22, 28, bl[2])
    c.hline(15, 22, 22, gl[5])
    c.rect(16, 24, 18, 26, yl[4])   # locker grid UI on screen
    c.rect(20, 24, 21, 26, wh[6])
    # QR scanner + T-money card reader + receipt slot (y=30..34)
    c.rect(15, 30, 17, 32, ku[0])
    c.set(16, 31, rd[4])            # red barcode laser glint
    c.rect(19, 30, 22, 32, nv[0])
    c.hline(19, 22, 30, tl[4])      # glowing cyan IC tap pad
    c.hline(16, 21, 34, ku[0])      # receipt slot

    draw_yellow_door(14, 37, 23, 43, occupied=True)

    # Col 3 (x=25..33, 9px wide): 3 medium backpack-sized doors
    med_ys = [(13, 22), (24, 33), (35, 43)]
    for i, (dy0, dy1) in enumerate(med_ys):
        draw_yellow_door(25, dy0, 33, dy1, occupied=(i == 0))

    # Col 4 (x=35..43, 9px wide): 2 tall rolling-suitcase doors
    tall_ys = [(13, 27), (29, 43)]
    for i, (dy0, dy1) in enumerate(tall_ys):
        draw_yellow_door(35, dy0, 43, dy1, occupied=(i == 1))

    # Recessed dark charcoal kick plinth (y=44)
    c.hline(x0 + 1, x1 - 1, 44, ku[0])
    c.hline(4, 43, 44, ku[1])

    return c.save("mo2k-c12-subway-coin-lock")


# ---------------------------------------------------------------------------
# 8. mo2k-c12-subway-info-booth (48x48, Class A)
# Glass-walled subway concourse station-master assistance booth with
# 'INFO' canopy, slim monitor, and megaphone
# ---------------------------------------------------------------------------
def gen_subway_info_booth() -> Path:
    c = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    gr = R["green"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    gl = R["glass"]
    wd = R["cedar"]
    asp = R["asphalt"]

    x0, x1 = 2, 45

    # Ground contact shadow
    c.hline(x0 + 2, x1 + 1, 46, asp[0])
    c.vline(x1 + 1, 9, 46, asp[0])

    # Outer vertical kiosk outline
    c.box_outline(x0, 2, x1, 45, nv[0])

    # Class A Deep 3/4 Roof Deck (y=3..8, 6px deep horizontal roof + 1px front lip y=8)
    for y in range(3, 8):
        c.hline(x0 + 1, x1 - 1, y, cw[3] if y <= 4 else st[4])
    # Rooftop recessed slab & compact AC/ventilation unit (x=14..33, y=4..6)
    c.rect(7, 4, 40, 6, st[3])
    c.rect(16, 3, 31, 6, cw[4])
    c.hline(16, 31, 3, wh[5])
    c.hline(18, 29, 5, st[2])
    # 1px crisp front canopy lip (y=8)
    c.hline(x0 + 1, x1 - 1, 8, wh[6])

    # Illuminated 'INFO' Canopy Fascia (y=9..15)
    c.rect(x0 + 1, 9, x1 - 1, 15, nv[1])
    c.hline(x0 + 1, x1 - 1, 9, nv[2])
    c.hline(x0 + 1, x1 - 1, 15, gr[3])  # Line-2 green transit trim band!
    # Left glowing blue '?' information badge (x=5..10, y=10..14)
    c.rect(5, 10, 10, 14, bl[3])
    c.glyph(6, 10, "?", wh[6])
    # Crisp glowing 'INFO' pixel letters (x=14..32, y=10..14)
    c.glyph(14, 10, "I", yl[5])
    c.glyph(18, 10, "N", wh[6])
    c.glyph(23, 10, "F", wh[6])
    c.glyph(28, 10, "O", wh[6])
    # Right green Line-2 metro emblem & speaker beacon
    c.rect(36, 10, 42, 13, gr[4])
    c.rect(38, 11, 40, 12, wh[6])

    # Glass-walled upper cabin (y=16..30)
    # Interior warm-lit station office backdrop visible through glass
    c.rect(4, 16, 43, 30, gl[2])
    c.rect(5, 17, 42, 23, gl[3])
    # Back interior wall cabinet & transit map chart inside booth
    c.rect(7, 18, 14, 24, cw[3])
    c.hline(8, 13, 19, bl[3])
    c.hline(8, 13, 21, gr[3])
    c.rect(34, 18, 41, 25, cw[4])
    # Green first-aid cross on right back wall
    c.hline(36, 38, 21, gr[4])
    c.vline(37, 20, 22, gr[4])

    # Interior Desk Counter surface inside glass (y=26..30)
    c.rect(5, 27, 42, 30, wd[4])
    c.hline(5, 42, 27, wd[5])

    # Left bay prop: Slim flat LCD desktop monitor (Class B sub-part: 1px slim bezel!)
    c.rect(7, 21, 14, 26, ku[1])
    c.rect(8, 22, 13, 25, gl[5])
    c.hline(9, 12, 23, wh[6])
    c.vline(10, 26, 27, st[3])
    c.hline(9, 12, 27, st[4])

    # Center service window opening: circular speak-grille + gooseneck mic
    c.box_outline(19, 18, 23, 22, st[4])
    c.set(21, 20, st[5])
    # Gooseneck counter microphone on left of center bay
    c.vline(19, 25, 28, ku[1])
    c.set(19, 24, ku[2])
    c.rect(18, 28, 20, 29, ku[1])

    # Unobstructed Hero Prop inside center bay: Bright Orange-and-White Megaphone! (x=23..30, y=23..28)
    c.vline(23, 23, 28, or_[4])     # flared orange mouth rim
    c.rect(24, 24, 26, 27, wh[6])   # white acoustic cone
    c.rect(27, 24, 29, 27, or_[4])  # bright orange megaphone body
    c.hline(27, 29, 24, or_[5])
    c.rect(30, 25, 30, 26, rd[3])   # rear cap
    c.vline(28, 27, 29, ku[1])      # pistol grip handle

    # Glass diagonal reflections & aluminum window mullions
    for gx, gy in ((6, 18), (7, 19), (19, 17), (20, 18), (35, 17), (36, 18)):
        c.set(gx, gy, gl[6])
    # Outer & intermediate brushed aluminum mullions
    c.rect(3, 16, 4, 30, cw[4])
    c.vline(16, 16, 30, st[4])
    c.vline(31, 16, 30, st[4])
    c.rect(43, 16, 44, 30, st[3])
    # Center pass-through slot under glass (x=19..28, y=29..30)
    c.rect(21, 29, 26, 30, ku[0])

    # Projecting customer counter ledge (y=31..32)
    c.hline(x0, x1, 31, wh[6])
    c.hline(x0, x1, 32, st[3])

    # Lower insulated booth body (y=33..44) — clean silver panels with navy & Line-2 green stripe
    c.rect(x0 + 1, 33, x1 - 1, 43, cw[4])
    c.hline(x0 + 1, x1 - 1, 33, st[2])  # shadow under counter ledge
    c.vline(x0 + 1, 34, 43, wh[5])
    c.vline(16, 34, 43, st[3])
    c.vline(31, 34, 43, st[3])
    c.vline(x1 - 1, 34, 43, st[3])
    # Transit livery band (y=37..39)
    c.rect(x0 + 1, 37, x1 - 1, 38, nv[2])
    c.hline(x0 + 1, x1 - 1, 39, gr[4])

    # Dark steel kickplate plinth (y=43..44)
    c.rect(x0 + 1, 43, x1 - 1, 44, ku[1])

    return c.save("mo2k-c12-subway-info-booth")


# ---------------------------------------------------------------------------
# 9. mo2k-c12-subway-exit-sign (48x16, Class B)
# Illuminated yellow-and-charcoal subway concourse directional exit sign
# board with bold exit numbers and arrow
# ---------------------------------------------------------------------------
def gen_subway_exit_sign() -> Path:
    c = Canvas(48, 16)
    st = R["steel"]
    cw = R["coolwhite"]
    ku = R["kuro"]
    yl = R["yellow"]
    or_ = R["orange"]
    gr = R["green"]
    wh = R["white"]
    asp = R["asphalt"]

    # Twin ceiling suspension brackets (y=0..2)
    for rx in (10, 36):
        c.hline(rx - 1, rx + 2, 0, st[3])
        c.vline(rx, 1, 2, st[1])
        c.vline(rx + 1, 1, 2, cw[4])

    x0, x1 = 2, 45
    y0, y1 = 3, 14

    # Subtle bottom drop shadow (y=15)
    c.hline(x0 + 2, x1, 15, asp[0])

    # Class B slim ceiling signboard housing (2px top edge depth: y=3..4)
    c.box_outline(x0, y0, x1, y1, ku[0])
    c.hline(x0 + 1, x1 - 1, 3, ku[4])
    c.hline(x0 + 1, x1 - 1, 4, st[4])

    # Charcoal backlit sign body (x=3..44, y=5..13)
    c.rect(3, 5, 44, 13, ku[1])
    c.hline(3, 44, 13, ku[2])

    # Left bright yellow directional arrow block (x=4..11, y=5..12)
    c.rect(4, 5, 11, 12, yl[4])
    c.hline(4, 11, 5, yl[5])
    c.hline(4, 11, 12, or_[3])
    # Bold dark charcoal left-pointing directional arrow '<-' inside yellow block
    c.hline(5, 10, 8, ku[0])
    c.hline(5, 10, 9, ku[0])
    c.set(6, 7, ku[0])
    c.set(7, 6, ku[0])
    c.set(6, 10, ku[0])
    c.set(7, 11, ku[0])

    # 4 Illuminated Yellow Exit Number Badges '1', '2', '3', '4' on charcoal field!
    # Each badge is 6px wide x 7px tall (y=5..11), spaced across x=13..42, plus green running-exit badge
    # Wait: let's place badges 1, 2, 3, 4 cleanly with 1px charcoal gaps:
    # x=13..18 (1), 20..25 (2), 27..32 (3), 34..39 (4), and green exit-man icon at x=41..43!
    digits = [("1", 13), ("2", 20), ("3", 27), ("4", 34)]
    for ch, bx in digits:
        c.rect(bx, 6, bx + 5, 12, yl[4])
        c.hline(bx, bx + 5, 6, yl[5])
        # 3x5 digit inside 6x7 tile (bx+1..bx+3, y=7..11)
        c.glyph(bx + 1, 7, ch, ku[0])

    # Green emergency/exit pictogram accent on far right (x=41..43, y=6..12)
    c.rect(41, 6, 43, 12, gr[3])
    c.hline(41, 43, 6, gr[4])
    c.set(42, 8, wh[6])
    c.vline(42, 9, 11, wh[5])

    return c.save("mo2k-c12-subway-exit-sign")


# ---------------------------------------------------------------------------
# 10. mo2k-c12-subway-kiosk-st (48x48, Class A)
# Compact nostalgic subway concourse kiosk window stacked with gum, drinks,
# umbrellas, newspapers, and snacks
# ---------------------------------------------------------------------------
def gen_subway_kiosk_st() -> Path:
    c = Canvas(48, 48)
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    ku = R["kuro"]
    nv = R["navy"]
    bl = R["blue"]
    gr = R["green"]
    yl = R["yellow"]
    or_ = R["orange"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    cr = R["cream"]
    wd = R["wood"]
    cd = R["cedar"]
    asp = R["asphalt"]

    x0, x1 = 2, 45

    # Ground contact shadow
    c.hline(x0 + 2, x1 + 1, 46, asp[0])
    c.vline(x1 + 1, 9, 46, asp[0])

    # Outer vertical booth outline
    c.box_outline(x0, 2, x1, 45, wd[0])

    # Class A Deep 3/4 Roof Deck (y=3..7, 5px horizontal metal roof + 1px front lip y=7)
    for y in range(3, 7):
        c.hline(x0 + 1, x1 - 1, y, st[5] if y <= 4 else st[4])
    # Roof ribbing & small exhaust box on roof slab
    for rx in range(7, 42, 6):
        c.vline(rx, 3, 6, st[3])
    c.rect(31, 4, 39, 6, cw[4])
    c.hline(31, 39, 4, wh[5])
    c.hline(x0 + 1, x1 - 1, 7, cw[5])  # 1px crisp front roof edge

    # Illuminated Nostalgic Signboard ('KIOSK', y=8..14 -> 1px top/bottom navy margin around 5px glyphs!)
    c.rect(x0 + 1, 8, x1 - 1, 14, nv[1])
    c.hline(x0 + 1, x1 - 1, 8, bl[3])
    # Glowing yellow/white 'KIOSK' crisp 4x5/3x5 letters centered (x=13..34, y=9..13)
    c.glyph(13, 9, "K", yl[5])
    c.glyph(18, 9, "I", wh[6])
    c.glyph(22, 9, "O", wh[6])
    c.glyph(27, 9, "S", wh[6])
    c.glyph(32, 9, "K", yl[5])
    # Left & right red drink/news emblems on signboard
    c.rect(5, 10, 9, 12, rd[4])
    c.hline(6, 8, 11, wh[6])
    c.rect(38, 10, 42, 12, gr[4])
    c.hline(39, 41, 11, yl[5])

    # Red-and-cream striped awning valance (y=15..17) + 1px awning shadow (y=18)
    for ax in range(x0 + 1, x1):
        stripe_red = ((ax - 3) // 3) % 2 == 0
        c.set(ax, 15, rd[4] if stripe_red else cr[6])
        c.set(ax, 16, rd[3] if stripe_red else cr[5])
        c.set(ax, 17, rd[2] if stripe_red else cr[3])
    c.hline(x0 + 1, x1 - 1, 18, ku[0])

    # Side kiosk pillars (y=18..32)
    c.rect(3, 18, 4, 32, cd[4])
    c.rect(43, 18, 44, 32, cd[2])

    # Open Kiosk Interior Merchandise Bay (x=5..42, y=18..31)
    c.rect(5, 18, 42, 31, wd[1])

    # 1) Left rack (x=5..12, y=18..30): Tiered folded Newspapers & Magazines!
    c.rect(5, 18, 12, 30, cd[2])
    for ny, hdr_col in ((19, bl[3]), (23, rd[3]), (27, gr[3])):
        c.rect(6, ny, 11, ny + 2, wh[5])
        c.hline(6, 11, ny, hdr_col)
        c.hline(7, 10, ny + 1, cw[3])
        c.hline(5, 12, ny + 3, cd[4])  # wooden lip bar

    # 2) Center-left illuminated Chilled Beverage Fridge (x=14..24, y=18..28)
    c.rect(14, 18, 24, 28, cw[4])
    c.rect(15, 19, 23, 27, R["glass"][5])
    # Rows of colorful canned/bottled drinks inside cooler:
    # Row 1 (y=20..21): green cider, blue pocari, yellow banana milk, brown coffee
    drink_cols_1 = [gr[4], bl[4], yl[4], or_[3]]
    for i, dcol in enumerate(drink_cols_1):
        dx = 15 + i * 2
        c.vline(dx, 20, 21, dcol)
        c.set(dx, 20, wh[6])
    c.hline(15, 23, 22, st[4])  # fridge shelf
    # Row 2 (y=23..25): red cola, pink peach tea, teal sports drink, yellow lemon
    drink_cols_2 = [rd[4], pk[4], tl[4], yl[5]]
    for i, dcol in enumerate(drink_cols_2):
        dx = 15 + i * 2
        c.vline(dx, 23, 25, dcol)
        c.set(dx, 24, wh[5])
    c.hline(15, 23, 26, st[4])

    # 3) Center-right Snack Shelves & Hanging Chip Bags (x=26..35, y=18..27)
    c.rect(26, 18, 35, 27, wd[2])
    snack_rows = [
        (19, [rd[4], yl[4], gr[4]]),
        (23, [or_[4], bl[4], pk[4]]),
    ]
    for sy, scols in snack_rows:
        for i, scol in enumerate(scols):
            sx = 27 + i * 3
            c.rect(sx, sy, sx + 1, sy + 2, scol)
            c.set(sx, sy, wh[6])
        c.hline(26, 35, sy + 3, cd[4])

    # 4) Right rack (x=37..42, y=19..31): Rolled Umbrellas Stand!
    c.rect(37, 25, 42, 31, st[3])
    c.hline(37, 42, 25, cw[5])
    # 3 colorful umbrellas sticking up with curved J-handles at y=19..24
    umb = [(38, yl[4], cd[5]), (40, bl[4], wh[6]), (41, rd[4], cd[4])]
    for ux, ucol, hcol in umb:
        c.set(ux, 19, hcol)
        c.set(ux - 1 if ux == 38 else ux, 20, hcol)
        c.vline(ux, 21, 24, ucol)

    # 5) Front Counter Display Trays: Chewing Gum, Mints & Candy Boxes (x=13..36, y=28..31)
    gum_cols = [gr[4], yl[5], pk[4], wh[6], or_[4], tl[4]]
    for i, gcol in enumerate(gum_cols):
        gx = 13 + i * 4
        c.rect(gx, 29, gx + 2, 31, gcol)
        c.hline(gx, gx + 2, 29, wh[6] if gcol != wh[6] else bl[4])

    # Wood & aluminum counter sill (y=32..33)
    c.hline(x0 + 1, x1 - 1, 32, cd[6])
    c.hline(x0 + 1, x1 - 1, 33, wd[2])

    # Lower nostalgic paneled kiosk front (y=34..44)
    c.rect(x0 + 1, 34, x1 - 1, 43, cr[4])
    c.hline(x0 + 1, x1 - 1, 34, cr[2])
    c.rect(4, 35, 13, 42, rd[3])
    c.box_outline(4, 35, 13, 42, wd[2])
    c.hline(6, 11, 38, cr[6])
    # Center framed T-money / beverage ad placard (x=16..31, y=35..42)
    c.rect(16, 35, 31, 42, bl[3])
    c.box_outline(16, 35, 31, 42, wd[2])
    c.rect(18, 37, 22, 40, yl[5])
    c.hline(24, 29, 37, wh[6])
    c.hline(24, 28, 39, gr[4])
    # Right lower panel
    c.rect(34, 35, 43, 42, rd[3])
    c.box_outline(34, 35, 43, 42, wd[2])
    c.hline(36, 41, 38, cr[6])

    # Dark plinth base (y=44)
    c.hline(x0 + 1, x1 - 1, 44, ku[1])

    return c.save("mo2k-c12-subway-kiosk-st")


# ---------------------------------------------------------------------------
# Labeled 4x QA Contact Sheet Generator -> preview_4x.png
# ---------------------------------------------------------------------------
ITEMS = [
    ("mo2k-c12-subway-gate-3", "4x2 Class C | Gate 3-Lane", gen_subway_gate_3),
    ("mo2k-c12-subway-ticket-vm", "2x3 Class A | Ticket VM", gen_subway_ticket_vm),
    ("mo2k-c12-subway-route-map", "4x2 Class B | Route Map", gen_subway_route_map),
    ("mo2k-c12-platform-psd-door", "4x3 Class B | PSD Door", gen_platform_psd_door),
    ("mo2k-c12-train-arrival-led", "3x2 Class B | Arrival LED", gen_train_arrival_led),
    ("mo2k-c12-subway-bench-stl", "3x2 Class A | Steel Bench", gen_subway_bench_stl),
    ("mo2k-c12-subway-coin-lock", "3x3 Class A | Coin Locker", gen_subway_coin_lock),
    ("mo2k-c12-subway-info-booth", "3x3 Class A | Info Booth", gen_subway_info_booth),
    ("mo2k-c12-subway-exit-sign", "3x1 Class B | Exit Sign", gen_subway_exit_sign),
    ("mo2k-c12-subway-kiosk-st", "3x3 Class A | Mini Kiosk", gen_subway_kiosk_st),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> Path:
    cols = 5
    rows = 2
    cell_w = 300
    cell_h = 260
    pad = 20
    header_h = 44
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 28, 42, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c12_b01 (Subway Gates, Ticket Kiosk, PSD, Signs & Concourse) @ 4x | Palette: fable-city.json",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (item_id, subtitle, path) in enumerate(saved):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + pad + row * cell_h
        cx1 = cx0 + cell_w - 12
        cy1 = cy0 + cell_h - 12

        draw.rectangle([cx0, cy0, cx1, cy1], fill=(44, 42, 58, 255), outline=(87, 90, 108, 255), width=1)

        spr = Image.open(path).convert("RGBA")
        up = spr.resize((spr.width * 4, spr.height * 4), Image.Resampling.NEAREST)

        # Checkerboard behind sprite area to verify crisp binary alpha silhouette
        sx = cx0 + (cell_w - 12 - up.width) // 2
        sy = cy0 + 18 + (188 - up.height) // 2
        for by in range(0, up.height, 8):
            for bx in range(0, up.width, 8):
                chk = (58, 56, 72, 255) if ((bx // 8 + by // 8) % 2 == 0) else (50, 48, 64, 255)
                draw.rectangle(
                    [sx + bx, sy + by, min(sx + up.width - 1, sx + bx + 7), min(sy + up.height - 1, sy + by + 7)],
                    fill=chk,
                )

        sheet.alpha_composite(up, (sx, sy))
        draw.text((cx0 + 8, cy1 - 36), item_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 8, cy1 - 20), f"{subtitle} ({spr.width}x{spr.height}px)", fill=(168, 174, 176, 255), font=font)

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    saved: list[tuple[str, str, Path]] = []
    for item_id, subtitle, fn in ITEMS:
        out = fn()
        saved.append((item_id, subtitle, out))
        print(f"Generated {out.relative_to(REPO_ROOT)}")
    prev = build_preview_4x(saved)
    print(f"Generated {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
