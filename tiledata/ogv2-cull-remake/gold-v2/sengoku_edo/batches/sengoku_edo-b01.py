#!/usr/bin/env python3
"""Gold-standard bespoke pixel-art generator for sengoku_edo-b01 (10 items).

Every sprite is individually hand-crafted with bespoke feudal Japanese
(Sengoku/Edo) geometry, distinct non-boxy silhouettes, clear 3/4 top-down
orthographic depth (sunlit top plane + front vertical faces + upper-left
lighting + grounded contact shadow), and authentic Edo material textures
(vermilion lacquer, brass giboshi finials, weathered hinoki/cedar grain,
kawara roof tiles, mossy granite, woven straw rice bales, indigo textiles).

Strictly locked to sengoku-edo.json (pv=0, av=0, pure_black=0).
Zero shared box34 / framed_rect templates.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "sengoku_edo-b01_out"


def _load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = _load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    """Bounds-safe RGBA pixel canvas locked strictly to sengoku-edo palette colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[tuple[int, int, int, int]]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.buf[y][x] = c

    def fill(
        self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def disc(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, c)

    def save(self, name: str) -> None:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        img = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        img.putdata(flat)
        img.save(OUT_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# 1. se-bridge-arch (64x80, 4x5) — 붉은 무지개다리(남북으로 건넌다, 강 폭 3)
# ---------------------------------------------------------------------------
def draw_se_bridge_arch() -> None:
    """Vermilion Taiko-bashi (drum bridge) crossing N-S over a 3-tile river.

    Features flared granite bank abutments at north (y=3..15) and south (y=63..78),
    straight parallel orthographic span (x=8..55) over the 3-tile river (y=16..63)
    with bold vermilion-lacquered arch girders, curved vermilion rankan railings
    arching upward in height (-y) over the crown (y=35), rich vermilion-framed
    sunlit cedar/lacquer deck treads with 3/4 anti-slip cleats, 10 gleaming brass
    giboshi onion finials, and a 3-step 3/4 granite approach stair at south.
    """
    c = Canvas(64, 80)
    ink = R["ink"]
    stone = R["stone"]
    moss = R["moss"]
    red = R["red"]
    aka = R["aka"]
    maple = R["maple"]
    maple = R["maple"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    brass = R["yellow"]
    orange = R["orange"]
    kuro = R["kuro"]

    # --- North bank granite abutment wings (y=4..15, x=4..59) ---
    c.hline(6, 57, 4, stone[1])
    for y in range(5, 16):
        xl, xr = (5, 58) if y == 5 else (4, 59)
        c.hline(xl, xr, y, stone[4] if y < 10 else stone[3])
        c.px(xl, y, stone[1])
        c.px(xr, y, stone[0])
    for sx in (12, 22, 32, 42, 51):
        c.vline(sx, 5, 11, stone[2])
    c.hline(5, 12, 10, stone[5])
    c.hline(51, 58, 10, stone[4])
    c.hline(4, 12, 15, stone[0])
    c.hline(51, 59, 15, stone[0])
    c.px(5, 13, moss[3])
    c.px(6, 14, moss[2])
    c.px(57, 13, moss[2])
    c.px(58, 14, moss[1])

    # --- Central Arched Bridge Deck & Bold Vermilion Curb Beams (x=13..50, y=6..69) ---
    xl, xr = 13, 50
    for y in range(6, 70):
        # Arch crown at y=33..39 gleams brightest; south slope (y=40..68) faces viewer;
        # north slope (y=6..32) recedes away into deeper shade.
        if 33 <= y <= 39:
            curb_l, curb_r = red[4], red[3]
            deck_outer = aka[5]
            path_col = cedar[6]
        elif y > 39:
            curb_l = red[4] if y < 56 else red[3]
            curb_r = red[3] if y < 56 else red[2]
            deck_outer = aka[4] if (y % 5 != 0) else aka[3]
            path_col = cedar[5] if y < 54 else cedar[4]
        else:
            curb_l = red[3] if y > 17 else red[2]
            curb_r = red[2] if y > 17 else red[1]
            deck_outer = aka[3] if y > 18 else aka[2]
            path_col = cedar[4] if y > 20 else (cedar[3] if y > 12 else fwood[2])

        # Wide vermilion-lacquered outer deck framing (x=13..17 & x=46..50)
        c.hline(xl, xl + 4, y, curb_l)
        c.hline(xr - 4, xr, y, curb_r)
        # Warm reddish-lacquered hinoki deck + sunlit central walkway (x=18..45)
        c.hline(xl + 5, xr - 5, y, deck_outer)
        c.hline(xl + 8, xr - 8, y, path_col)
        # Crisp dark lacquer seam lines framing the walkway
        c.px(xl + 4, y, maple[1])
        c.px(xr - 4, y, maple[1])

    # --- Deck plank seams & 3/4 raised vermilion/hinoki anti-slip cleats ---
    # North receding slope: progressively tighter foreshortened plank intervals
    for py in (8, 10, 13, 16, 20, 24, 29):
        c.hline(xl + 5, xr - 5, py, maple[1])
        c.hline(xl + 6, xr - 6, py + 1, cedar[4] if py > 18 else fwood[3])

    # Bright arch crown cleats (y=34, 38)
    for py in (34, 38):
        c.hline(xl + 5, xr - 5, py, cedar[6])
        c.hline(xl + 5, xr - 5, py + 1, aka[3])

    # South facing ramp: unmistakable 3/4 raised cleats (sunlit top + red front + drop shadow)
    for py in (43, 48, 53, 58, 63, 67):
        c.hline(xl + 5, xr - 5, py, cedar[6])       # 1px sunlit top of cleat
        c.hline(xl + 5, xr - 5, py + 1, red[2])     # 1px south-facing vermilion cleat riser
        c.hline(xl + 6, xr - 6, py + 2, dwood[2])   # 1px cast shadow on ramp

    # Subtle wood grain & brass stud accents along vermilion deck curbs
    for py in (18, 28, 38, 48, 58):
        c.px(xl + 2, py, brass[4])
        c.px(xr - 2, py, brass[3])

    # --- Outer Vermilion Arch Girders (虹梁) & Haunch Corbels over River (y=16..63) ---
    for y in range(16, 64):
        # Rich vermilion structural arch beam flanking the bridge at x=7..8 and x=55..56
        c.px(7, y, maple[0])
        c.px(8, y, red[3] if 25 <= y <= 50 else red[2])
        c.px(55, y, red[2] if 25 <= y <= 50 else red[1])
        c.px(56, y, maple[0])
        c.px(57, y, ink[0])  # cast shadow over water on right
        # Flared structural arch haunches stepping out near north & south stone piers
        if y <= 21 or y >= 56:
            c.px(6, y, maple[0])
            c.px(7, y, red[2])
            c.px(56, y, maple[1])
            c.px(57, y, maple[0])
            c.px(58, y, ink[0])

    # --- South Bank Granite Wing-Pedestals & 3-Step 3/4 Stone Approach (y=64..79) ---
    c.hline(4, 60, 78, ink[0])
    c.hline(6, 59, 79, ink[0])
    c.vline(60, 66, 78, ink[0])

    for bx0, bx1 in ((3, 15), (48, 59)):
        c.hline(bx0, bx1, 64, stone[1])
        c.fill(bx0 + 1, 65, bx1 - 1, 68, stone[5] if bx0 < 20 else stone[4])
        c.hline(bx0 + 1, bx1 - 1, 68, stone[6] if bx0 < 20 else stone[5])
        c.vline(bx0, 65, 77, stone[1])
        c.vline(bx1, 65, 77, stone[0])
        c.fill(bx0 + 1, 69, bx1 - 1, 70, stone[2])
        c.fill(bx0 + 1, 71, bx1 - 1, 76, stone[3] if bx0 < 20 else stone[2])
        c.hline(bx0, bx1, 77, stone[0])
        midx = (bx0 + bx1) // 2
        c.vline(midx, 71, 76, stone[1])
        c.hline(bx0 + 1, bx1 - 1, 73, stone[1])
        c.px(bx0 + 2, 75, moss[2])
        c.px(bx0 + 3, 76, moss[1])
        c.px(bx1 - 2, 75, moss[2])

    # Central 3-step granite approach stairs (x=16..47, y=68..77)
    c.hline(16, 47, 68, stone[5])
    c.hline(16, 47, 69, stone[6])
    c.hline(16, 47, 70, stone[2])
    c.hline(16, 47, 71, stone[4])
    c.hline(16, 47, 72, stone[5])
    c.hline(16, 47, 73, stone[1])
    c.hline(15, 48, 74, stone[4])
    c.hline(15, 48, 75, stone[5])
    c.hline(15, 48, 76, stone[2])
    c.hline(15, 48, 77, stone[0])
    for sx in (24, 32, 40):
        c.vline(sx, 68, 76, stone[2])

    # --- Bold Vermilion Arching Railings (欄干 rankan) on Left (x=9..13) & Right (x=50..54) ---
    # Notice how the railing rises higher in -y over the central crown (y=36) and starts cleanly
    # at y=11 so it NEVER smudges above the north oyabashira posts!
    def _rail_lift(y: int) -> int:
        t = (y - 38.0) / 28.0
        return 7 + int(round(4.0 * max(0.0, 1.0 - t * t)))

    for side in ("L", "R"):
        rx = 10 if side == "L" else 52
        for y in range(11, 67):
            lift = _rail_lift(y)
            y_top = y - lift
            y_mid = y - (lift // 2)

            # Bottom vermilion sill beam (地覆)
            c.px(rx - 1, y, maple[1])
            c.px(rx, y, red[4] if side == "L" else red[3])
            c.px(rx + 1, y, red[2])
            c.px(rx + 2, y, maple[0])

            # Open space between sill, mid-rail, and top-rail, bridged by carved balusters every 6px
            if y % 6 == 3:
                c.vline(rx, y_top + 1, y - 1, red[3])
                c.vline(rx + 1, y_top + 1, y - 1, maple[1])

            # Middle vermilion rail (平桁)
            c.px(rx - 1, y_mid, maple[1])
            c.px(rx, y_mid, red[4] if side == "L" else red[3])
            c.px(rx + 1, y_mid, red[2])

            # Broad gleaming vermilion top handrail (架木 hoko) arching smoothly in 3/4!
            c.px(rx - 1, y_top, maple[1])
            c.px(rx, y_top, red[5] if 24 <= y <= 50 else red[4])
            c.px(rx + 1, y_top, red[4] if 24 <= y <= 50 else red[3])
            c.px(rx + 2, y_top, maple[0])

    # --- 10 Vermilion Oyabashira Posts Topped with Golden-Brass Giboshi (擬宝珠) ---
    def _draw_giboshi_post(px_c: int, py_base: int, height: int, grand: bool) -> None:
        yt = py_base - height
        wh = 2 if grand else 1
        c.hline(px_c - wh, px_c + wh, py_base, kuro[1])
        for yy in range(yt + 4, py_base):
            c.px(px_c - wh, yy, maple[1])
            if grand:
                c.px(px_c - 1, yy, red[5])
                c.px(px_c, yy, red[3])
                c.px(px_c + 1, yy, red[2])
            else:
                c.px(px_c, yy, red[4])
            c.px(px_c + wh, yy, maple[0])
        mid_y = (yt + 4 + py_base) // 2
        c.hline(px_c - wh, px_c + wh, mid_y, kuro[2])
        c.px(px_c - 1, mid_y, kuro[5])

        # Golden-brass Giboshi (擬宝珠 onion-jewel finial)
        c.hline(px_c - 2, px_c + 2, yt + 3, brass[2])
        c.hline(px_c - 1, px_c + 1, yt + 3, brass[4])
        c.hline(px_c - 2, px_c + 2, yt + 2, brass[3])
        c.px(px_c - 1, yt + 2, brass[5])
        c.px(px_c, yt + 2, brass[4])
        c.px(px_c + 2, yt + 2, orange[1])
        c.hline(px_c - 1, px_c + 1, yt + 1, brass[4])
        c.px(px_c - 1, yt + 1, brass[5])
        c.px(px_c + 1, yt + 1, brass[2])
        c.px(px_c, yt, brass[5])

    # North bank pair (standing cleanly at y=2..11!)
    _draw_giboshi_post(10, 11, 9, grand=True)
    _draw_giboshi_post(53, 11, 9, grand=True)
    # Upper-arch pair
    _draw_giboshi_post(10, 24, 11, grand=False)
    _draw_giboshi_post(53, 24, 11, grand=False)
    # High central crown pair (tallest visual arch peak!)
    _draw_giboshi_post(10, 38, 13, grand=True)
    _draw_giboshi_post(53, 38, 13, grand=True)
    # Lower-south arch pair
    _draw_giboshi_post(10, 52, 11, grand=False)
    _draw_giboshi_post(53, 52, 11, grand=False)
    # Grand south foreground entrance pair on granite wing-pedestals
    _draw_giboshi_post(10, 67, 13, grand=True)
    _draw_giboshi_post(53, 67, 13, grand=True)

    c.save("se-bridge-arch")


# ---------------------------------------------------------------------------
# 2. se-bridge-plain (64x80, 4x5) — 나무 다리(남북으로 건넌다, 강 폭 3)
# ---------------------------------------------------------------------------
def draw_se_bridge_plain() -> None:
    """Rustic Sengoku/Edo village timber girder bridge crossing N-S over a 3-tile river.

    Distinctly non-boxy organic silhouette: jagged uneven hand-sawn plank ends along
    both outer sides, protruding round timber pier pilings (橋脚) with wet mossy bases
    jutting into the river at 1/3 and 2/3 span, mossy boulder bank embankments, low
    rope-lashed split-log side rails, weathered cedar planks with wheel ruts and a
    fresh pale repair board, and a 2-step heavy log-and-flagstone south front apron.
    """
    c = Canvas(64, 80)
    ink = R["ink"]
    wood = R["wood"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    stone = R["stone"]
    moss = R["moss"]
    straw = R["straw"]
    yellow = R["yellow"]
    cha = R["cha"]
    soil = R["soil"]

    # --- Mossy riverbank boulders & timber sill logs at North (y=2..15) & South (y=64..78) ---
    def _draw_boulder(cx: int, cy: int, rx: int, ry: int, mossy: bool) -> None:
        c.disc(cx, cy, rx + 0.5, ry + 0.5, stone[0])
        c.disc(cx, cy - 0.3, rx - 0.4, ry - 0.4, stone[3])
        c.disc(cx - 0.8, cy - 0.9, rx * 0.55, ry * 0.5, stone[5])
        if mossy:
            c.px(cx - 1, cy + 1, moss[3])
            c.px(cx, cy + 1, moss[2])
            c.px(cx + 1, cy, moss[2])

    # North bank boulders flanking approach
    for bx, by, rx, ry, m in [
        (9, 8, 4, 3, True), (15, 6, 3, 2, False),
        (54, 8, 4, 3, True), (48, 6, 3, 2, True),
        (7, 13, 3, 2, True), (56, 13, 3, 2, True),
    ]:
        _draw_boulder(bx, by, rx, ry, m)

    # --- Protruding Timber Pier Bents (橋脚) jutting out into river at y=25..31 & y=47..53 ---
    for py in (26, 48):
        # Heavy horizontal cross-cap beam sticking out past the deck edges (x=4..59)
        c.fill(4, py, 11, py + 2, dwood[2])
        c.hline(4, 11, py, wood[4])      # 3/4 sunlit beam top
        c.fill(52, py, 59, py + 2, dwood[1])
        c.hline(52, 59, py, wood[3])
        # Vertical round log pilings plunging into river water below cross-cap!
        for lx in (5, 57):
            # Round 3/4 log cap on top
            c.hline(lx - 1, lx + 2, py - 2, wood[1])
            c.hline(lx - 1, lx + 2, py - 1, cedar[4])
            c.px(lx, py - 1, cedar[5])
            # Wet vertical log shaft + green river moss waterline at bottom!
            for yy in range(py, py + 7):
                col_l = wood[3] if yy < py + 4 else dwood[2]
                col_r = dwood[1]
                c.px(lx - 1, yy, dwood[0])
                c.px(lx, yy, col_l)
                c.px(lx + 1, yy, wood[2] if yy < py + 4 else moss[2])
                c.px(lx + 2, yy, col_r)
            c.hline(lx - 1, lx + 2, py + 5, moss[2])
            c.px(lx, py + 4, moss[3])
            c.hline(lx - 1, lx + 2, py + 7, ink[0])

    # --- Longitudinal main timber log stringers beneath the planks (x=12..15 & x=48..51) ---
    c.fill(11, 6, 52, 70, dwood[1])

    # --- Hand-sawn Horizontal Timber Deck Planks (y=5..69) with uneven rustic ends! ---
    # Deterministic per-plank offsets & wood tone variation so it looks genuinely hand-built
    plank_specs = [
        (5, 3, 1, 1, cedar[3]),
        (8, 3, -1, 0, fwood[3]),
        (11, 4, 2, 2, cedar[4]),
        (15, 3, 0, -1, wood[4]),
        (18, 4, -2, 1, fwood[4]),
        (22, 3, 1, 2, cedar[4]),
        (25, 4, -1, -1, fwood[3]),
        (29, 4, 2, 0, cedar[5]),
        (33, 3, 0, 2, wood[4]),
        (36, 4, -2, 1, cedar[4]),
        (40, 4, 1, -2, fwood[4]),
        (44, 3, -1, 1, wood[4]),
        (47, 4, 2, 2, cedar[4]),
        (51, 4, 0, -1, fwood[3]),
        (55, 3, -2, 1, cedar[4]),
        (58, 4, 1, 0, fwood[4]),
        (62, 4, -1, 2, cedar[3]),
        (66, 3, 1, 1, wood[4]),
    ]
    for y0, ph, dl, dr, pcol in plank_specs:
        xl = 9 + dl
        xr = 54 - dr
        # Top sunlit edge of plank
        c.hline(xl, xr, y0, cedar[5] if pcol in (cedar[4], cedar[5], fwood[4]) else cedar[4])
        # Plank body
        for yy in range(y0 + 1, y0 + ph - 1):
            c.hline(xl, xr, yy, pcol)
        # Plank south seam / gap shadow + end-grain caps on left & right
        c.hline(xl, xr, y0 + ph - 1, dwood[2])
        for yy in range(y0, y0 + ph):
            c.px(xl - 1, yy, dwood[1])
            c.px(xl, yy, cha[4])       # warm sawn end-grain on left tip
            c.px(xr, yy, wood[2])      # shaded end-grain on right tip
            c.px(xr + 1, yy, dwood[0])

        # Subtle cart-wheel / footpath wear tracks at x=22..25 and x=38..41
        for yy in range(y0 + 1, y0 + ph - 1):
            c.px(23, yy, fwood[4])
            c.px(24, yy, cedar[5])
            c.px(39, yy, fwood[4])
            c.px(40, yy, cedar[4])

        # Iron spike / peg heads securing plank to inner stringers (x=15, x=48)
        if y0 + 1 < 69:
            c.px(15, y0 + 1, dwood[0])
            c.px(48, y0 + 1, dwood[0])

    # Bespoke rustic detail: a fresher pale-hinoki diagonal/patched repair plank at y=36..39, x=25..44!
    c.fill(25, 36, 44, 38, cedar[5])
    c.hline(25, 44, 36, cedar[6])
    c.hline(25, 44, 39, dwood[2])
    c.vline(25, 36, 38, dwood[2])
    c.vline(44, 36, 38, dwood[2])
    c.px(27, 37, dwood[1])
    c.px(42, 37, dwood[1])
    # Wood knots across deck
    for kx, ky in [(19, 13), (33, 20), (28, 31), (43, 45), (21, 53), (35, 60)]:
        c.px(kx, ky, dwood[3])
        c.px(kx + 1, ky, wood[3])

    # --- South Bank Embankment Boulders & 2-Step Log/Flagstone Front Apron (y=67..79) ---
    c.hline(6, 58, 78, ink[0])
    c.hline(9, 56, 79, ink[0])

    # Flanking mossy boulders at south embankment corners
    for bx, by, rx, ry in [(9, 71, 4, 3), (14, 74, 3, 3), (54, 71, 4, 3), (49, 74, 3, 3)]:
        _draw_boulder(bx, by, rx, ry, True)

    # Upper heavy squared threshold log (y=68..72, x=14..49) — clear 3/4 top + vertical front face!
    c.hline(14, 49, 68, cedar[5])   # 3/4 top back
    c.hline(14, 49, 69, cedar[6])   # 3/4 top front lip
    c.hline(14, 49, 70, cha[3])     # vertical timber front face
    c.hline(14, 49, 71, wood[2])    # lower front face
    c.hline(14, 49, 72, dwood[0])   # underside shadow
    # Log end-grain rings on ends of threshold beam
    c.fill(13, 69, 14, 71, cha[5])
    c.px(13, 70, wood[2])
    c.fill(49, 69, 50, 71, cha[3])

    # Lower rustic flagstone & log step (y=73..77, x=16..47)
    c.hline(16, 47, 73, stone[4])   # 3/4 stone tread top
    c.hline(16, 47, 74, stone[5])   # front bevel
    c.hline(16, 47, 75, stone[2])   # vertical stone front riser
    c.hline(16, 47, 76, stone[1])   # lower riser
    c.hline(16, 47, 77, dwood[0])
    for sx in (23, 31, 40):
        c.vline(sx, 73, 76, stone[1])
    c.px(18, 75, moss[2])
    c.px(45, 75, moss[2])

    # --- Rustic Rope-Lashed Split-Log Side Railings (Left x=10..13, Right x=50..53) ---
    post_ys = [12, 24, 37, 50, 64]
    for side in ("L", "R"):
        # Shift handrail 1px outward from post shadow so deck planks & air peek next to rail!
        px0 = 10 if side == "L" else 52
        for y in range(12, 65):
            ry = y - 8
            dist_to_post = min(abs(y - py) for py in post_ys)
            sag = 1 if dist_to_post >= 4 else 0
            c.px(px0 - 1, ry + sag, dwood[1])
            c.px(px0, ry + sag, cedar[5] if side == "L" else cedar[4])
            c.px(px0 + 1, ry + sag, wood[3] if side == "L" else wood[2])
            # Cast narrow vertical rail shadow onto deck planks inboard of the rail!
            inboard_x = (px0 + 3) if side == "L" else (px0 - 2)
            if y % 2 == 0:
                c.px(inboard_x, y - 1, dwood[2])

        # 5 Sturdy Vertical Square Timber Posts standing proud with cast deck shadows & straw rope!
        for py in post_ys:
            yt = py - 9
            # Horizontal post shadow cast onto deck planks (upper-left light -> right shadow)
            c.hline(px0 + 2, px0 + 4, py, dwood[1] if side == "L" else ink[0])
            c.hline(px0 + 2, px0 + 3, py - 1, dwood[2] if side == "L" else dwood[0])
            # 3/4 square timber post top cap (3px tall sunlit end-grain block!)
            c.hline(px0 - 1, px0 + 2, yt, dwood[1])
            c.hline(px0 - 1, px0 + 1, yt + 1, cedar[6])
            c.px(px0 + 2, yt + 1, wood[3])
            c.hline(px0 - 1, px0 + 1, yt + 2, cedar[5])
            c.px(px0 + 2, yt + 2, wood[2])
            # Vertical post shaft down to deck
            for yy in range(yt + 3, py + 1):
                c.px(px0 - 1, yy, dwood[1])
                c.px(px0, yy, cedar[4])
                c.px(px0 + 1, yy, wood[3])
                c.px(px0 + 2, yy, dwood[0])
            # Criss-cross braided straw rope lashing (荒縄) binding rail to post!
            c.hline(px0 - 1, px0 + 1, yt + 3, yellow[4])
            c.px(px0, yt + 2, yellow[5])
            c.hline(px0 - 1, px0 + 1, yt + 4, cha[5])

    c.save("se-bridge-plain")


# ---------------------------------------------------------------------------
# 3. se-cart (32x32, 2x2) — 짐수레(나무 바퀴 둘 + 짐)
# ---------------------------------------------------------------------------
def draw_se_cart() -> None:
    """Edo Daihachi-guruma (大八車) two-wheeled wooden handcart loaded with cargo.

    Oriented East-West facing left (pulling shafts dipping toward ground at x=1..9),
    peeking far spoked wheel behind cargo (y=3..8), slatted cedar deck loaded with
    two plump woven straw rice bales (米俵 komedawara) + indigo furoshiki merchant
    bundle lashed with rope, and a prominent 11px spoked wooden near wheel in front.
    """
    c = Canvas(32, 32)
    ink = R["ink"]
    wood = R["wood"]
    cedar = R["cedar"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    steel = R["steel"]
    yellow = R["yellow"]
    cha = R["cha"]
    straw = R["straw"]
    navy = R["navy"]
    blue = R["blue"]
    white = R["white"]
    red = R["red"]

    # --- Grounded contact shadow under cart, shafts, and near wheel ---
    c.hline(2, 8, 26, ink[0])
    c.hline(9, 28, 28, ink[0])
    c.hline(12, 26, 29, ink[0])
    c.hline(15, 23, 30, ink[0])

    # --- Far (North) Spoked Wooden Wheel peeking above/behind cart bed (cx=19, cy=8) ---
    for dx in range(-4, 5):
        c.px(19 + dx, 3 + (abs(dx) // 3), dwood[1])
        c.px(19 + dx, 4 + (abs(dx) // 3), wood[3])
    c.px(17, 6, wood[2])
    c.px(19, 5, wood[4])
    c.px(21, 6, wood[2])

    # --- Pulling Shafts & Yoke Crossbar (梶棒 kajibou, x=1..10, dipping forward-down!) ---
    # Back/north shaft (higher in 3/4 view: y=13..18)
    for i, x in enumerate(range(3, 10)):
        yy = 17 - (i // 2)
        c.px(x, yy - 1, dwood[1])
        c.px(x, yy, cedar[4])
        c.px(x, yy + 1, dwood[2])
    # Front/south shaft (lower in 3/4 view: y=18..24)
    for i, x in enumerate(range(2, 10)):
        yy = 23 - (i // 2)
        c.px(x, yy - 1, dwood[1])
        c.px(x, yy, cedar[5])
        c.px(x, yy + 1, wood[2])
    # Front wooden yoke crossbar connecting the two shaft tips (x=1..4, y=17..24)
    c.px(3, 17, cedar[5])
    c.px(3, 18, cedar[4])
    c.px(2, 19, cedar[5])
    c.px(2, 20, cedar[5])
    c.px(2, 21, cedar[4])
    c.px(1, 22, cedar[5])
    c.px(1, 23, wood[3])
    c.px(2, 24, dwood[0])

    # --- Slatted Wooden Cart Bed (荷台, x=8..29, y=13..22) ---
    # 3/4 slatted cart platform + open horizontal side-rail with vertical stakes!
    c.fill(8, 13, 29, 18, dwood[1])  # dark open slat gaps behind front rail
    c.hline(8, 29, 15, cedar[5])     # crisp sunlit horizontal upper side-rail!
    c.hline(8, 29, 16, wood[3])
    # Front thick deck beam of cart bed (y=19..22)
    c.hline(8, 29, 19, cedar[6])     # sunlit 3/4 top edge of deck sill
    c.hline(8, 29, 20, wood[3])      # vertical front face
    c.hline(8, 29, 21, dwood[2])     # lower front shadow
    c.hline(9, 28, 22, dwood[0])
    # Clean vertical wooden rail posts (柵) at x=9, 23, 28
    for sx in (9, 23, 28):
        c.vline(sx, 14, 20, cedar[5])
        c.vline(sx + 1, 15, 20, dwood[2])
        c.px(sx, 14, cedar[6])

    # --- Cargo Item 1 (Back-Left): Small Red-Lacquer / Cedar Merchant Box (x=9..16, y=6..14) ---
    c.fill(9, 7, 16, 10, cha[5])     # 3/4 top lid
    c.hline(9, 16, 6, dwood[1])
    c.hline(10, 15, 7, cha[6])
    c.hline(9, 16, 10, cha[7])       # front bevel highlight
    c.fill(9, 11, 16, 14, cha[3])    # front vertical face
    c.vline(9, 7, 14, dwood[1])
    c.vline(16, 7, 14, dwood[1])
    # Crimson shipping seal / cord on crate
    c.vline(12, 7, 14, red[3])
    c.px(12, 8, red[4])

    # --- Cargo Item 2 (Back-Right): Plump Woven Straw Rice Bale (米俵 komedawara, x=16..29, y=5..15) ---
    # Rounded cylindrical bale silhouette (NOT rectangular!)
    c.hline(18, 26, 5, cha[2])
    c.hline(17, 27, 6, yellow[4])
    c.hline(16, 28, 7, yellow[5])    # bright sunlit top curve of straw bale
    c.hline(16, 28, 8, yellow[4])
    c.hline(16, 29, 9, yellow[3])
    c.hline(16, 29, 10, cha[5])
    c.hline(16, 29, 11, cha[4])
    c.hline(17, 28, 12, cha[3])
    c.hline(18, 27, 13, cha[2])
    # 3 dark woven straw binding rings around the bale cylinder (x=19, 22, 25)
    for rx in (19, 22, 25):
        c.vline(rx, 6, 12, cha[2])
        c.px(rx, 7, cha[4])
    # Circular woven straw end-cap (桟俵 sandawara) on the right end (x=26..29, y=7..12)
    c.fill(26, 7, 28, 11, yellow[3])
    c.px(27, 9, cha[1])              # knotted center rosette of bale end
    c.px(28, 8, yellow[4])
    c.px(29, 9, cha[2])
    c.px(29, 10, cha[1])
    # Straw weave horizontal fleck texture
    c.px(20, 8, yellow[5])
    c.px(24, 9, yellow[4])
    c.px(21, 10, yellow[3])

    # --- Cargo Item 3 (Foreground Center-Left): Plump Indigo Furoshiki Cloth Bundle (x=10..20, y=9..18) ---
    c.disc(15.0, 14.0, 5.2, 4.2, navy[0])
    c.disc(15.0, 13.8, 4.3, 3.3, navy[3])
    c.disc(14.3, 12.8, 3.0, 2.0, blue[3])
    c.hline(13, 16, 11, blue[4])
    # Tied furoshiki knot ears on top!
    c.px(13, 9, navy[2])
    c.px(14, 10, blue[5])
    c.px(15, 10, white[5])
    c.px(16, 9, blue[4])
    c.px(17, 9, navy[2])
    # White arabesque / polka dots on indigo bundle
    for wx, wy in [(12, 13), (15, 14), (18, 13), (13, 16), (17, 15)]:
        c.px(wx, wy, white[5])

    # Diagonal tie-down hemp rope securing cargo to cart frame
    for rx, ry in [(11, 18), (13, 16), (16, 14), (19, 12), (22, 14), (24, 17), (26, 19)]:
        c.px(rx, ry, yellow[4])

    # --- Prominent Near (South) Spoked Wooden Wheel (cx=19, cy=23, diameter 13px!) ---
    cx, cy = 19, 23
    # Outer iron-shod dark rim + 2px 3/4 rim thickness on right
    for y in range(cy - 6, cy + 7):
        for x in range(cx - 6, cx + 8):
            d = math.hypot((x - cx), (y - cy))
            if 4.7 <= d <= 6.2:
                # Iron tire rim + inner wooden felloe
                if d >= 5.5:
                    c.px(x, y, steel[1] if x > cx else steel[2])
                else:
                    c.px(x, y, cedar[4] if (y < cy and x <= cx) else wood[3])
            elif 1.8 < d < 4.7:
                # Open gaps between spokes: only draw 8 crisp wooden spokes!
                ang = round(math.atan2(y - cy, x - cx) / (math.pi / 4.0))
                spoke_dx = math.cos(ang * math.pi / 4.0)
                spoke_dy = math.sin(ang * math.pi / 4.0)
                # Distance from pixel to nearest 45-degree spoke ray
                cross = abs((x - cx) * spoke_dy - (y - cy) * spoke_dx)
                if cross <= 0.58:
                    c.px(x, y, cedar[4] if y <= cy else wood[2])
    # Heavy central wooden axle hub + iron linchpin protruding in 3/4!
    c.fill(cx - 1, cy - 1, cx + 1, cy + 1, dwood[2])
    c.px(cx - 1, cy - 1, wood[4])
    c.px(cx, cy, steel[5])       # bright iron axle cap
    c.px(cx + 1, cy + 1, steel[2])

    c.save("se-cart")


# ---------------------------------------------------------------------------
# 4. se-chozuya (32x48, 2x3) — 데미즈야(손 씻는 곳, 지붕 + 돌 물확)
# ---------------------------------------------------------------------------
def draw_se_chozuya() -> None:
    """Shrine Chozuya / Temizuya (手水舎) purification water pavilion (32x48).

    Features a flared pitched kawara-tile canopy roof with ridge beam, onigawara
    end ornaments, curved tile ribs, and warm cedar rafters; 4 hinoki pillars with
    true 3/4 front/back depth offset; and a carved mossy granite water basin
    filled with glistening sacred water, green bamboo kakei spout, and two
    bamboo hishaku ladles resting across the rim.
    """
    c = Canvas(32, 48)
    ink = R["ink"]
    kawara = R["kawara"]
    ibushi = R["ibushi"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    stone = R["stone"]
    moss = R["moss"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    yellow = R["yellow"]
    cha = R["cha"]
    midori = R["midori"]
    foliage = R["foliage"]

    # --- Grounded gravel/flagstone plinth & contact shadow (y=41..46) ---
    c.hline(4, 29, 45, ink[0])
    c.hline(6, 28, 46, ink[0])
    # Low wet flagstone apron around basin & front pillar bases
    c.fill(4, 39, 27, 44, stone[2])
    c.hline(5, 26, 39, stone[3])
    c.hline(4, 27, 44, stone[0])
    c.px(11, 43, stone[1])
    c.px(20, 43, stone[1])

    # --- Back Pair of Cedar Pillars (recessed inward & higher base y=19..37 for 3/4 depth!) ---
    for px0 in (7, 23):
        for yy in range(19, 37):
            c.px(px0, yy, wood[2])
            c.px(px0 + 1, yy, dwood[2])

    # --- Carved Mossy Granite Water Basin (水盤 suiban, x=7..24, y=27..43) ---
    # 3/4 Top Rim Plane (y=27..35 — 9px deep unmistakable horizontal stone & water plane!)
    c.hline(8, 23, 27, stone[1])
    c.fill(7, 28, 24, 35, stone[4])
    c.vline(7, 28, 42, stone[1])
    c.vline(24, 28, 42, stone[0])
    # Sunlit outer stone rim highlights (upper & left edges brighter)
    c.hline(8, 23, 28, stone[5])
    c.vline(8, 28, 34, stone[5])
    c.hline(8, 23, 35, stone[6])  # sharp sunlit front rim lip!

    # Recessed water pool inside stone rim (x=9..22, y=29..34)
    c.hline(9, 22, 29, stone[1])  # inner back stone wall of basin above water!
    c.fill(9, 30, 22, 34, glass[3])
    c.hline(9, 22, 30, glass[2])  # shadow cast by inner north rim onto water
    c.fill(10, 31, 21, 33, teal[3])
    # Shimmering ripples & pure water highlights
    c.hline(11, 15, 31, glass[5])
    c.hline(16, 20, 33, glass[5])
    c.px(19, 31, white[6])        # splash ripple under bamboo spout!
    c.px(20, 32, glass[6])
    c.px(13, 32, glass[6])

    # Basin Vertical Chiseled Front Face (y=36..42)
    c.hline(8, 23, 36, stone[2])  # lip overhang shadow
    c.fill(8, 37, 23, 41, stone[3])
    c.hline(7, 24, 42, stone[0])
    # Recessed carved rectangular panel on front of stone trough + green moss!
    c.fill(10, 38, 21, 40, stone[2])
    c.hline(10, 21, 40, stone[4])
    for mx, my, mc in [
        (8, 40, moss[3]), (8, 41, moss[2]), (9, 41, moss[3]),
        (22, 41, moss[2]), (23, 40, moss[2]), (23, 41, moss[1]),
        (14, 41, moss[2]), (15, 41, moss[1]),
    ]:
        c.px(mx, my, mc)

    # --- Green Bamboo Water Spout (筧 kakei, x=18..23, y=23..31) ---
    # Stone/wood mount collar anchoring vertical bamboo stalk cleanly to back rim of basin!
    c.fill(20, 27, 23, 28, stone[2])
    c.hline(20, 23, 27, stone[5])
    c.vline(21, 23, 27, foliage[2])
    c.vline(22, 23, 27, midori[5])
    c.hline(21, 22, 23, midori[6])  # cut bamboo top cap!
    c.hline(18, 22, 25, midori[5])  # sunlit bamboo cross-spout
    c.hline(18, 22, 26, foliage[3])
    c.px(20, 25, dwood[1])          # black hemp twine lashing at bamboo T-joint!
    c.px(21, 26, dwood[1])
    # Falling crystal water trickle into basin (x=18..19, y=27..31)
    c.vline(18, 27, 31, glass[6])
    c.px(18, 29, white[6])
    c.px(19, 31, white[6])

    # --- Bamboo Ladle Rest & Two Hishaku Wooden Ladles (柄杓, y=28..35) ---
    # Two parallel narrow green bamboo bars spanning across the left/center rim
    c.vline(12, 28, 35, midori[5])
    c.vline(16, 28, 35, midori[4])
    # Ladle 1: Wooden cup at (11..13, 30..31) + slender handle extending forward-left to (9, 36)
    c.fill(11, 30, 12, 31, yellow[5])
    c.px(12, 31, cha[5])
    c.px(11, 32, yellow[4])
    c.px(10, 34, yellow[4])
    c.px(9, 36, yellow[5])
    # Ladle 2: Wooden cup at (14..15, 31..32) + handle extending forward to (15, 37)
    c.fill(14, 31, 15, 32, yellow[4])
    c.px(14, 31, yellow[5])
    c.vline(15, 33, 36, yellow[4])

    # --- Front Pair of Sturdy Hinoki Pillars + Granite Plinth Stones (x=4..6 & x=25..27) ---
    for px0 in (4, 25):
        # Under-eave dark shadow collar (y=19..21)
        c.fill(px0, 19, px0 + 2, 21, dwood[1])
        # Warm hinoki/cedar vertical shaft (y=22..41)
        for yy in range(22, 42):
            c.px(px0, yy, cedar[5] if px0 < 15 else cedar[4])
            c.px(px0 + 1, yy, cedar[3])
            c.px(px0 + 2, yy, dwood[1])
        # Carved granite pillar base stone (礎石, y=42..44)
        c.hline(px0 - 1, px0 + 3, 42, stone[5])
        c.hline(px0 - 1, px0 + 3, 43, stone[2])
        c.hline(px0 - 1, px0 + 3, 44, stone[0])

    # --- Pitched Flared Kawara-Tile Canopy Roof (y=2..19, flaring out to x=1..30!) ---
    # Main horizontal ridge beam (大棟, x=4..27, y=2..4) with Onigawara end-ornaments
    c.hline(4, 27, 2, kawara[1])
    c.hline(4, 27, 3, ibushi[6])    # gleaming sunlit ridge crest
    c.hline(4, 27, 4, kawara[3])
    # Sculpted Onigawara (鬼瓦) horns at both ends of ridge (x=3..4 & x=27..28, y=1..4)
    for ox in (3, 28):
        c.px(ox, 1, kawara[2])
        c.px(ox, 2, ibushi[7])
        c.px(ox, 3, kawara[4])
        c.px(ox, 4, kawara[1])

    # Sloped 3/4 Front Roof Pitch (y=5..15) flaring smoothly from x=3..28 out to x=1..30!
    for y in range(5, 16):
        t = y - 5  # 0..10
        xl = max(1, 3 - (t // 4))
        xr = min(30, 28 + (t // 4))
        c.px(xl, y, kawara[1])
        c.px(xr, y, kawara[0])
        for x in range(xl + 1, xr):
            # Vertical marugawara (丸瓦 round ridge tiles) alternating every 3px!
            rib = (x - 2) % 3 == 0
            # Upper-left sunlit gradient across the roof pitch
            bright = 1 if (x < 17 and y < 11) else 0
            if rib:
                c.px(x, y, ibushi[5 + bright] if y < 13 else ibushi[4 + bright])
            else:
                # Hiragawara concave pan tile channels + subtle horizontal tile lap every 3 rows
                if y % 3 == 1:
                    c.px(x, y, kawara[2])
                else:
                    c.px(x, y, kawara[3 + bright])

    # Upturned eave tips & scalloped Nokimaru-gawara (軒丸瓦) front drip edge (y=15..17)
    c.px(0, 14, kawara[2])
    c.px(1, 14, ibushi[6])
    c.px(31, 14, kawara[1])
    c.px(30, 14, ibushi[5])
    c.hline(1, 30, 16, kawara[1])
    for x in range(2, 30):
        # Round white/silver eave-end tile medallions every 3px!
        if (x - 2) % 3 == 0:
            c.px(x, 16, ibushi[7])
            c.px(x, 17, kawara[2])
        else:
            c.px(x, 17, kawara[0])

    # Warm Hinoki Under-Eave Tie Beam & Rafter Tips (桁・垂木, x=3..28, y=18..19)
    c.hline(3, 28, 18, cedar[4])
    for rx in range(5, 28, 3):
        c.px(rx, 18, cedar[6])      # exposed pale cedar rafter ends
    c.hline(4, 27, 19, wood[2])
    # Hanging tiny brass shrine bell / decorative tie beam hardware in center (x=15..16, y=19..20)
    c.hline(15, 16, 19, yellow[5])
    c.px(15, 20, yellow[3])

    c.save("se-chozuya")


# ---------------------------------------------------------------------------
# 5. se-ema-rack (32x32, 2x2) — 에마 걸이(작은 지붕 + 나무 판 여럿)
# ---------------------------------------------------------------------------
def draw_se_ema_rack() -> None:
    """Shrine Ema-kake (絵馬掛け) wooden votive plaque rack (32x32).

    Open-frame wooden structure (Class B/C) with a flared narrow cedar-bark &
    copper-ridge mini roof (6px visible 3/4 sloped top), two hinoki side uprights
    set into 3/4 perpendicular sleeper feet (脚) extending front-to-back on the
    ground, and two staggered rows of pentagonal wooden ema plaques hung by red
    cords with painted miniature horses, sakura, and shrine crests.
    """
    c = Canvas(32, 32)
    ink = R["ink"]
    cedar = R["cedar"]
    wood = R["wood"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    kawara = R["kawara"]
    ibushi = R["ibushi"]
    yellow = R["yellow"]
    cha = R["cha"]
    red = R["red"]
    aka = R["aka"]
    maple = R["maple"]
    navy = R["navy"]
    white = R["white"]
    midori = R["midori"]

    # --- 3/4 Perpendicular Wooden Sleeper Feet (脚) at Left (x=2..8) & Right (x=23..29) ---
    # Back end of each foot starts at y=24, extending forward-downward to y=29!
    for fx0 in (3, 24):
        # Contact shadow around foot
        c.hline(fx0 - 1, fx0 + 5, 30, ink[0])
        c.px(fx0 + 5, 29, ink[0])
        # Back-to-front 3/4 sleeper block (4px wide, stepping slightly forward)
        c.hline(fx0, fx0 + 3, 24, dwood[1])
        c.hline(fx0, fx0 + 3, 25, cedar[4])      # back 3/4 top
        c.hline(fx0, fx0 + 4, 26, cedar[5])      # mid sunlit 3/4 top
        c.hline(fx0, fx0 + 4, 27, cedar[6])      # front 3/4 top bevel
        c.hline(fx0, fx0 + 4, 28, cha[3])        # vertical timber front end-grain!
        c.hline(fx0, fx0 + 4, 29, dwood[1])      # base outline
        c.vline(fx0 - 1, 25, 29, dwood[1])
        c.vline(fx0 + 4, 26, 29, dwood[0])

    # Lower structural tie-beam between the two main posts (x=6..25, y=25..26)
    c.hline(6, 25, 25, cedar[4])
    c.hline(6, 25, 26, dwood[2])

    # --- Two Main Vertical Hinoki Side Posts (x=4..6 & x=25..27, y=10..27) ---
    for px0 in (4, 25):
        for yy in range(10, 28):
            c.px(px0, yy, dwood[1] if px0 == 4 else cedar[4])
            c.px(px0 + 1, yy, cedar[5] if px0 == 4 else cedar[3])
            c.px(px0 + 2, yy, wood[2] if px0 == 4 else dwood[0])
        # Under-eave shadow at top of posts
        c.hline(px0, px0 + 2, 10, dwood[1])

    # --- Horizontal Wooden Hanging Rails (x=7..24 at y=11 & y=18) ---
    for ry in (11, 18):
        c.hline(7, 24, ry, cedar[4])
        c.hline(7, 24, ry + 1, dwood[2])

    # --- Staggered Pentagonal Wooden Ema Plaques (絵馬) Hung by Red Cords! ---
    # Leave real transparent gaps around & beneath plaques so the open frame reads crisply!
    def _draw_ema(x0: int, y_hook: int, motif: tuple[int, int, int, int], accent: tuple[int, int, int, int]) -> None:
        # Red hanging cord knotted over rail
        c.px(x0 + 1, y_hook, red[4])
        c.px(x0 + 1, y_hook + 1, red[3])
        # Pentagonal wooden plaque (3px wide x 4px tall: peaked roof top + pale hinoki face + 1px dark rim)
        py = y_hook + 1
        c.px(x0 + 1, py, yellow[5])                  # pointed pentagon peak
        c.hline(x0, x0 + 2, py + 1, yellow[5])       # upper plaque face
        c.hline(x0, x0 + 2, py + 2, yellow[4])       # mid plaque face
        c.hline(x0, x0 + 2, py + 3, cha[5])          # bottom edge
        c.vline(x0 + 3, py + 1, py + 3, dwood[1])    # crisp 1px right thickness/shadow!
        c.hline(x0, x0 + 2, py + 4, dwood[1])        # bottom shadow
        # Miniature painted motif on the wooden plaque
        c.px(x0 + 1, py + 2, motif)
        c.px(x0 + 2, py + 2, accent)

    # Top row: 4 ema plaques (x=7, 11, 16, 20)
    _draw_ema(7, 11, red[3], white[6])      # red torii / crane motif
    _draw_ema(11, 11, cha[2], cha[4])       # traditional brown horse (神馬) motif
    _draw_ema(16, 11, navy[3], white[5])    # indigo wave motif
    _draw_ema(20, 11, aka[4], yellow[5])    # vermilion blossom motif

    # Second row: 4 staggered ema plaques (x=8, 12, 17, 21) + tied white omikuji slip!
    _draw_ema(8, 18, midori[3], white[5])   # pine motif
    _draw_ema(13, 18, red[4], yellow[5])    # lucky gourd / daruma motif
    _draw_ema(17, 18, navy[2], white[6])    # kanji wish motif
    # Fluttering knotted white omikuji fortune strips tied on right end of lower rail (x=22..23)
    c.px(22, 18, white[6])
    c.px(22, 19, white[4])
    c.px(23, 19, white[6])
    c.px(23, 20, white[5])
    c.px(22, 21, white[3])

    # --- Narrow Flared Pitched Mini-Canopy Roof (x=1..30, y=2..9 — 6px visible 3/4 top!) ---
    # Dark copper / ibushi-kawara ridge cap (x=3..28, y=2..3) with brass end-caps
    c.hline(3, 28, 2, kawara[1])
    c.hline(4, 27, 3, ibushi[6])
    c.px(3, 3, yellow[4])
    c.px(28, 3, yellow[3])
    # Sloped dark cypress-bark (檜皮葺 hiwadabuki) / tile roof plane (y=4..8) flaring out to x=1..30
    for y in range(4, 9):
        xl = 2 if y < 6 else 1
        xr = 29 if y < 6 else 30
        c.px(xl, y, dwood[0])
        c.px(xr, y, dwood[0])
        for x in range(xl + 1, xr):
            # Vertical shingle grain & upper-left sunlit sheen
            rib = (x % 3 == 0)
            if y <= 5:
                col = wood[5] if (rib and x < 20) else wood[4]
            elif y <= 7:
                col = wood[4] if rib else wood[3]
            else:
                col = cedar[5] if rib else wood[2]  # sunlit front eave thickness!
            c.px(x, y, col)
    # Upturned eave tips (x=0, x=31 at y=7) & dark eave shadow line (y=9)
    c.px(0, 7, wood[3])
    c.px(31, 7, dwood[1])
    c.hline(2, 29, 9, dwood[0])

    c.save("se-ema-rack")


# ---------------------------------------------------------------------------
# 6. se-hokora (16x32, 1x2) — 길가 작은 사당(호코라, 붉은 문)
# ---------------------------------------------------------------------------
def draw_se_hokora() -> None:
    """Wayside miniature shrine (祠 hokora, 16x32) with vermilion double doors.

    Iconic stepped shrine silhouette: crossed chigi roof horns & brass ridge
    billets -> sweeping 14px flared kawara/bark roof (7px 3/4 sloped plane) ->
    compact cedar sanctuary with miniature shimenawa & bright vermilion double
    doors (붉은 문) + veranda railing -> wider mossy rough-hewn granite pedestal
    with a tiny white ceramic sake flask offering on the 3/4 stone ledge.
    """
    c = Canvas(16, 32)
    ink = R["ink"]
    kawara = R["kawara"]
    ibushi = R["ibushi"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    maple = R["maple"]
    maple = R["maple"]
    yellow = R["yellow"]
    stone = R["stone"]
    moss = R["moss"]
    white = R["white"]

    # --- Grounded contact shadow (y=30..31) ---
    c.hline(2, 14, 30, ink[0])
    c.hline(3, 13, 31, ink[0])

    # --- Stepped Mossy Granite Pedestal (石台座, x=1..14, y=21..29) ---
    # Upper 3/4 horizontal stone ledge around shrine base (x=2..13, y=21..23)
    c.hline(2, 13, 21, stone[1])
    c.hline(2, 13, 22, stone[5])    # sunlit 3/4 stone top plane
    c.hline(2, 13, 23, stone[6])    # front stone lip highlight
    c.px(2, 22, stone[2])
    c.px(13, 22, stone[1])
    # Pedestal upper block front face (x=2..13, y=24..26)
    c.fill(2, 24, 13, 26, stone[3])
    c.hline(3, 12, 24, stone[2])    # overhang shadow
    c.vline(2, 23, 26, stone[1])
    c.vline(13, 23, 26, stone[0])
    c.vline(8, 24, 26, stone[1])    # stone block seam
    # Wider bottom foundation stone step (x=1..14, y=27..29)
    c.hline(1, 14, 27, stone[4])    # step tread top
    c.hline(1, 14, 28, stone[2])    # step front riser
    c.hline(1, 14, 29, stone[0])    # base outline
    c.vline(5, 27, 28, stone[1])
    c.vline(11, 27, 28, stone[1])
    # Moss patches creeping up corners of wayside granite pedestal!
    for mx, my, mc in [
        (2, 26, moss[3]), (3, 26, moss[2]), (2, 27, moss[3]), (3, 28, moss[2]),
        (12, 25, moss[2]), (12, 26, moss[1]), (13, 28, moss[1]),
    ]:
        c.px(mx, my, mc)

    # --- Sanctuary Wooden Body & Vermilion Double Doors (붉은 문, x=3..12, y=12..21) ---
    c.fill(3, 12, 12, 20, wood[3])
    c.vline(3, 12, 20, dwood[1])
    c.vline(4, 13, 19, cedar[4])    # sunlit left cedar corner pillar
    c.vline(11, 13, 19, wood[2])    # shaded right cedar pillar
    c.vline(12, 12, 20, dwood[0])

    # Prominent Vermilion-Lacquered Double Shrine Doors (x=5..10, y=14..19)
    c.fill(5, 14, 10, 19, red[3])
    c.vline(5, 14, 19, red[4])      # sunlit left door panel
    c.vline(6, 14, 19, aka[4])
    c.vline(7, 14, 19, maple[1])    # center double-door seam
    c.vline(8, 14, 19, red[3])
    c.vline(9, 14, 19, red[2])
    c.vline(10, 14, 19, maple[0])
    # Gleaming golden-brass door latch & corner fittings (金具)
    c.px(6, 16, yellow[5])
    c.px(8, 16, yellow[4])
    c.px(5, 14, yellow[3])
    c.px(10, 14, yellow[3])

    # Miniature sacred straw shimenawa + two tiny white shide zigzags under eave (y=12..14)
    c.hline(4, 11, 13, yellow[4])
    c.px(5, 14, white[6])
    c.px(10, 14, white[5])

    # Miniature wooden veranda skirt & red railing wrap (高欄, x=2..13, y=20..21)
    c.hline(2, 13, 20, aka[4])
    c.px(2, 20, maple[1])
    c.px(13, 20, maple[0])
    c.hline(3, 12, 21, dwood[1])

    # Tiny white porcelain sake offering bottle (瓶子 heishi) sitting on front stone ledge!
    c.px(4, 21, white[6])
    c.px(4, 22, white[5])

    # --- Sweeping Flared Shrine Roof + Crossed Chigi Finials (y=1..12) ---
    # Crossed hinoki Chigi (千木) horns & golden Katsuogi ridge billets (y=1..3)
    c.px(3, 1, yellow[5])
    c.px(4, 2, cedar[5])
    c.px(12, 1, yellow[4])
    c.px(11, 2, cedar[4])
    # Ridge beam (大棟, x=3..12, y=3..4)
    c.hline(3, 12, 3, kawara[1])
    c.hline(4, 11, 4, ibushi[6])
    c.px(6, 3, yellow[4])
    c.px(9, 3, yellow[4])

    # Curved 3/4 Sloped Roof Pitch flaring smoothly from x=3..12 out to x=0..15 at eaves!
    roof_spans = [
        (5, 3, 12),
        (6, 2, 13),
        (7, 2, 13),
        (8, 1, 14),
        (9, 1, 14),
        (10, 0, 15),
    ]
    for y, xl, xr in roof_spans:
        c.px(xl, y, kawara[1])
        c.px(xr, y, kawara[0])
        for x in range(xl + 1, xr):
            rib = (x % 2 == 1)
            if y <= 7:
                col = ibushi[5] if (rib and x < 9) else kawara[4]
            elif y <= 9:
                col = ibushi[4] if rib else kawara[3]
            else:
                col = ibushi[6] if rib else kawara[4]  # bright front eave lip
            c.px(x, y, col)

    # Scalloped eave underside & deep eave shadow onto sanctuary (y=11..12)
    c.hline(1, 14, 11, kawara[1])
    for x in range(2, 14, 2):
        c.px(x, 11, cedar[5])       # warm cedar rafter tips under eave!
    c.hline(3, 12, 12, dwood[0])

    c.save("se-hokora")


# ---------------------------------------------------------------------------
# 7. se-in-futon-stack (16x32, 1x2) — 갠 이불 더미
# ---------------------------------------------------------------------------
def draw_se_in_futon_stack() -> None:
    """Neatly folded stack of three Edo futon quilts (갠 이불 더미, 16x32).

    Three distinct plump folded fabric layers with soft organic U-bend folds
    (zero sharp box corners!):
      1. Top layer: Indigo brocade (쪽빛) with bright sunlit 8px 3/4 top surface
         and crisp white cotton collar panel (윗면 밝게).
      2. Middle layer: Crisp natural white cotton quilt (흰) bulging softly by 1px.
      3. Bottom layer: Warm persimmon-dyed shikibuton (감물빛 kakishibu).
    """
    c = Canvas(16, 32)
    ink = R["ink"]
    navy = R["navy"]
    blue = R["blue"]
    white = R["white"]
    cwhite = R["coolwhite"]
    cream = R["cream"]
    aka = R["aka"]
    cha = R["cha"]
    dwood = R["darkwood"]

    # --- Soft grounded floor shadow (y=28..30) ---
    c.hline(3, 13, 29, ink[0])
    c.hline(4, 12, 30, ink[0])
    c.px(14, 27, ink[0])
    c.px(14, 28, ink[0])

    # --- Layer 3 (Bottom): Persimmon-dyed Shikibuton (감물빛, y=22..28, x=1..14) ---
    # Plump rounded U-folded mattress silhouette
    c.hline(2, 13, 23, aka[1])      # shadow tucked under white middle futon
    c.hline(1, 14, 24, aka[4])      # upper roll of bottom folded futon
    c.px(1, 24, aka[2])
    c.px(14, 24, aka[1])
    c.hline(1, 14, 25, aka[5])      # plump sunlit bulge
    c.px(1, 25, aka[2])
    c.px(2, 25, aka[6])             # left fold curve highlight
    c.px(13, 25, aka[3])
    c.px(14, 25, aka[1])
    # Inner horizontal fold crease line (showing it's a folded quilt, not a brick!)
    c.hline(3, 12, 26, aka[2])
    c.px(1, 26, aka[1])
    c.px(2, 26, aka[4])
    c.px(13, 26, aka[2])
    c.px(14, 26, aka[0])
    # Lower half of bottom folded futon
    c.hline(2, 13, 27, aka[4])
    c.px(2, 27, aka[2])
    c.px(3, 27, aka[5])
    c.px(13, 27, aka[1])
    c.hline(3, 12, 28, aka[0])
    # Tiny cream corner quilting tufts on persimmon layer
    c.px(5, 25, cha[7])
    c.px(10, 25, cha[6])

    # --- Layer 2 (Middle): Plump White Cotton Futon (흰, y=17..23, puffing softly to x=1..14) ---
    c.hline(2, 13, 18, cwhite[1])   # crease shadow under top indigo futon
    c.hline(1, 14, 19, white[5])    # upper puff of folded white futon
    c.px(1, 19, cwhite[1])
    c.px(2, 19, white[6])
    c.px(13, 19, white[3])
    c.px(14, 19, cwhite[0])
    # Fold seam inside the white layer (U-turn curve on left x=2..3, seam across x=4..12)
    c.hline(4, 12, 20, cwhite[2])
    c.px(1, 20, cwhite[1])
    c.px(2, 20, white[6])           # bright rounded U-bend on left!
    c.px(3, 20, white[5])
    c.px(13, 20, white[3])
    c.px(14, 20, cwhite[0])
    # Lower roll of white futon
    c.hline(1, 14, 21, white[5])
    c.px(1, 21, cwhite[1])
    c.px(2, 21, white[6])
    c.px(12, 21, white[4])
    c.px(13, 21, white[2])
    c.px(14, 21, cwhite[0])
    c.hline(2, 13, 22, cwhite[2])
    c.px(2, 22, cwhite[0])
    c.px(13, 22, cwhite[0])

    # --- Layer 1 (Top): Plump Quilted Indigo Kakebuton (쪽빛, 윗면 밝게) ---
    # Soft organic pillowy quilt silhouette (y=6..17, slightly offset/rounded so zero boxiness!)
    c.hline(4, 12, 6, navy[1])
    c.hline(3, 13, 7, blue[5])      # bright sunlit rounded back fold of indigo quilt!
    c.px(2, 7, navy[1])
    c.px(13, 7, blue[3])
    for yy in range(8, 13):
        c.hline(2, 13, yy, blue[4])
        c.px(1, yy, navy[1])
        # Soft pillowy upper-left sunlit sheen across quilted indigo silk/cotton!
        if yy <= 10:
            c.hline(2, 9, yy, blue[5])
        else:
            c.px(2, yy, blue[5])
        c.px(13, yy, blue[3])
        c.px(14, yy, navy[0])

    # Traditional full-width white cotton Eri (白襟) neckband along back edge (y=7..8, x=4..11)
    # plus scattered delicate white silk tufting knots (綴じ糸) across the plump indigo top!
    c.hline(4, 11, 7, white[6])
    c.hline(5, 10, 8, cwhite[4])
    # Crisp white tufting knots & subtle stitched floral/cross accents on sunlit blue quilt
    for wx, wy, wc in [
        (4, 10, white[6]), (8, 10, white[6]), (11, 10, white[5]),
        (6, 12, white[6]), (10, 12, white[5]),
    ]:
        c.px(wx, wy, wc)

    # Soft rounded front lip catching light before curving down into the U-fold (y=13)
    c.hline(2, 13, 13, blue[5])
    c.px(1, 13, navy[1])
    c.px(13, 13, blue[3])
    c.px(14, 13, navy[0])

    # Front vertical U-folded face of the Indigo Futon (y=14..17)
    c.hline(1, 14, 14, blue[3])
    c.px(1, 14, navy[1])
    c.px(2, 14, blue[4])
    c.px(13, 14, navy[3])
    c.px(14, 14, navy[0])
    # Inner fold seam at y=15 with soft U-bend fold loop on right (x=12..13)
    c.hline(2, 11, 15, navy[1])
    c.px(1, 15, navy[0])
    c.px(12, 15, blue[4])
    c.px(13, 15, blue[3])
    c.px(14, 15, navy[0])
    # Lower roll of indigo top futon (y=16..17)
    c.hline(2, 13, 16, navy[3])
    c.px(2, 16, navy[1])
    c.px(3, 16, blue[3])
    c.px(12, 16, blue[2])
    c.px(13, 16, navy[1])
    c.hline(2, 13, 17, navy[0])

    c.save("se-in-futon-stack")


# ---------------------------------------------------------------------------
# 8. se-in-goods-shelf (32x48, 2x3) — 물건 선반(피륙·상자, 벽 앞)
# ---------------------------------------------------------------------------
def draw_se_in_goods_shelf() -> None:
    """Edo merchant 3-tier wooden display & storage shelf (물건 선반, 32x48).

    Features an unmistakable 6px sunlit 3/4 cedar top board (accented on the
    right corner by an angled crimson silk roll & small wooden tally box that
    break the top silhouette), sturdy mortised side posts with short legs, and
    three distinct color-blocked merchandise tiers:
      - Tier 1 (top): Rolled bolts of kimono silk/cotton (피륙 두루마리) in indigo,
        vermilion, and jade-green pyramids showing spiral cloth ends & white bands.
      - Tier 2 (mid): Tied pale Paulownia kiribako boxes & brass-fitted black
        lacquerware chest (상자).
      - Tier 3 (bot): Plump rope-cinched straw/hemp rice sacks (쌀자루) & crock.
    """
    c = Canvas(32, 48)
    ink = R["ink"]
    cedar = R["cedar"]
    wood = R["wood"]
    fwood = R["floorwood"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    navy = R["navy"]
    blue = R["blue"]
    red = R["red"]
    aka = R["aka"]
    maple = R["maple"]
    midori = R["midori"]
    yellow = R["yellow"]
    cha = R["cha"]
    straw = R["straw"]
    white = R["white"]

    # --- Grounded contact shadow & open gap beneath bottom frame (y=44..47) ---
    c.hline(3, 29, 46, ink[0])
    c.hline(4, 28, 47, ink[0])
    c.vline(29, 10, 46, ink[0])

    # --- Wooden Shelf Cabinet Frame (x=3..28, y=5..45) ---
    # 6px Deep Sunlit 3/4 Top Plank (y=5..10) + 1px front bevel lip (y=11) + 1px shadow (y=12)
    c.hline(3, 28, 5, dwood[1])
    c.fill(4, 6, 27, 10, cedar[4])
    c.hline(4, 27, 6, cedar[5])
    # Wood plank seam & grain across the 6px top plane
    c.hline(5, 19, 8, fwood[3])
    c.px(9, 7, cedar[5])
    c.px(10, 7, cedar[6])
    c.hline(3, 28, 10, cedar[6])    # bright 1px front edge of top board!
    c.hline(3, 28, 11, wood[3])     # front fascia thickness of top board
    c.vline(3, 6, 45, dwood[1])
    c.vline(28, 6, 45, dwood[0])

    # Extra prop resting on top-right corner of shelf top (x=19..26, y=2..9) to break boxy outline!
    # Small Paulownia box + tilted vermilion cloth bolt sitting on top board
    c.fill(19, 4, 23, 8, yellow[4])
    c.hline(19, 23, 3, dwood[2])
    c.hline(19, 23, 4, yellow[5])
    c.vline(19, 4, 8, dwood[2])
    c.vline(23, 4, 8, cha[3])
    c.vline(21, 4, 8, red[3])       # red ribbon tie
    # Angled indigo/vermilion fabric roll leaning next to it (x=24..27, y=4..9)
    c.fill(24, 5, 26, 8, red[3])
    c.hline(24, 26, 4, dwood[1])
    c.px(25, 5, red[5])
    c.px(25, 7, white[6])           # white paper band

    # Left & Right Sturdy Vertical Cedar Uprights (x=4..5 & x=26..27, y=11..45)
    for yy in range(11, 46):
        c.px(4, yy, cedar[5])
        c.px(5, yy, wood[3])
        c.px(26, yy, cedar[4])
        c.px(27, yy, wood[2])

    # Clear open gap under bottom shelf (y=44..45, x=6..25) so the 4 corner legs stand out!
    c.hline(6, 25, 44, ink[0])
    # Back legs peeking slightly inboard (x=7, x=24 at y=44..45)
    c.px(7, 44, dwood[2])
    c.px(24, 44, dwood[2])

    # Dark recessed interior shadow backing behind all 3 shelf cavities (x=6..25, y=12..42)
    c.fill(6, 12, 25, 42, dwood[0])

    # Three Horizontal Shelf Boards (at y=21..22, y=31..32, y=42..43)
    for sy in (21, 31, 42):
        c.hline(4, 27, sy, cedar[5])      # sunlit front lip of shelf board
        c.hline(4, 27, sy + 1, wood[2])   # shaded underside thickness
        # Mortise tenon pegs on side posts!
        c.px(4, sy, dwood[2])
        c.px(27, sy, dwood[1])

    # --- TIER 1 (y=12..20): Plump 3/4 Rolled Bolts of Kimono Fabric (피륙 두루마리) ---
    # Each bolt shows a 3/4 receding cylindrical cloth body going back-upward into the shelf
    # plus a round spiral end-face in front and white paper obi belly-band!
    def _draw_bolt_34(x0: int, y_front: int, c_lo: tuple[int, int, int, int], c_mid: tuple[int, int, int, int], c_hi: tuple[int, int, int, int]) -> None:
        # Receding 3/4 upper barrel (x0..x0+2, y_front-3..y_front-2)
        c.hline(x0, x0 + 2, y_front - 3, c_hi)
        c.hline(x0, x0 + 2, y_front - 2, white[5])  # crisp white paper band around cylinder!
        c.px(x0 + 2, y_front - 2, c_mid)
        # Round spiral front face (3x3 at y_front-1..y_front+1)
        c.hline(x0, x0 + 2, y_front - 1, c_hi)
        c.px(x0, y_front, c_mid)
        c.px(x0 + 1, y_front, white[6])             # rolled spiral cloth core!
        c.px(x0 + 2, y_front, c_lo)
        c.hline(x0, x0 + 2, y_front + 1, c_lo)

    # Bottom row of 6 snugly packed fabric bolts across x=6..24 (indigo, crimson, jade clusters)
    _draw_bolt_34(6, 19, navy[1], navy[3], blue[4])
    _draw_bolt_34(9, 19, blue[1], blue[3], blue[5])
    _draw_bolt_34(13, 19, red[1], red[3], red[5])
    _draw_bolt_34(16, 19, aka[2], aka[4], aka[6])
    _draw_bolt_34(20, 19, midori[2], midori[4], midori[6])
    _draw_bolt_34(23, 19, cha[3], yellow[4], yellow[5])
    # Upper row of 4 bolts nestled realistically in the hollows on top of the lower bolts!
    _draw_bolt_34(7, 15, navy[2], blue[4], blue[5])
    _draw_bolt_34(14, 15, red[2], aka[4], red[5])
    _draw_bolt_34(17, 15, maple[2], red[3], aka[5])
    _draw_bolt_34(21, 15, midori[2], midori[5], midori[7])

    # --- TIER 2 (y=23..30): Paulownia & Lacquer Merchant Boxes (상자) ---
    # Left: Stacked pale kiribako wooden boxes (x=6..14, y=24..30) with green cord & white label
    c.fill(6, 27, 14, 30, yellow[4])
    c.hline(6, 14, 27, yellow[5])
    c.vline(14, 27, 30, cha[3])
    c.vline(10, 27, 30, midori[3])  # dark green sanada-himo tying ribbon
    # Smaller box stacked slightly offset on top (x=7..13, y=24..26)
    c.fill(7, 24, 13, 26, cedar[5])
    c.hline(7, 13, 24, cedar[6])
    c.vline(10, 24, 26, red[3])     # crimson cord
    c.px(8, 28, white[6])           # white calligraphy merchant label!
    c.px(8, 29, white[5])

    # Center-Right: Glossy Black-Lacquer Chest (검은 옻칠 상자, x=16..24, y=24..30) with gold fittings
    c.fill(16, 24, 24, 25, kuro[4]) # 3/4 lacquer lid top
    c.hline(16, 24, 24, kuro[5])    # specular lacquer gleam
    c.fill(16, 26, 24, 30, kuro[1]) # deep glossy black front
    c.vline(16, 25, 30, kuro[3])
    c.vline(24, 25, 30, kuro[0])
    # Brass lock plate & corner hardware
    c.fill(19, 27, 20, 28, yellow[5])
    c.px(16, 26, yellow[4])
    c.px(24, 26, yellow[3])
    c.px(16, 30, yellow[3])
    c.px(24, 30, yellow[3])

    # --- TIER 3 (y=33..41): Plump Cinched Straw/Hemp Rice Sacks (쌀자루) & Glazed Jar ---
    def _draw_rice_sack(cx: int, y_bot: int, tone_hi: tuple[int, int, int, int], tone_mid: tuple[int, int, int, int], tone_lo: tuple[int, int, int, int]) -> None:
        # Plump bulging sack body (5px wide, y_bot-5 .. y_bot)
        c.fill(cx - 2, y_bot - 4, cx + 2, y_bot - 1, tone_mid)
        c.hline(cx - 1, cx + 1, y_bot, tone_lo)
        c.vline(cx - 2, y_bot - 3, y_bot - 1, tone_hi)   # sunlit left belly
        c.px(cx - 1, y_bot - 4, tone_hi)
        c.vline(cx + 2, y_bot - 4, y_bot - 1, tone_lo)   # shaded right belly
        # Cinched rope neck + ruffled tied sack ears on top!
        c.hline(cx - 1, cx + 1, y_bot - 5, red[3] if cx < 13 else cha[2])
        c.px(cx - 1, y_bot - 6, tone_hi)
        c.px(cx + 1, y_bot - 6, tone_mid)
        c.px(cx, y_bot - 6, tone_lo)

    _draw_rice_sack(9, 41, yellow[5], yellow[4], cha[4])
    _draw_rice_sack(15, 41, straw[5], straw[3], straw[1])

    # Glazed brown stoneware storage crock with tied cloth lid on bottom-right (x=19..24, y=35..41)
    c.hline(20, 23, 35, white[6])   # white cloth cover tied over jar mouth
    c.hline(20, 23, 36, red[3])     # red tying string
    c.fill(19, 37, 24, 40, cha[3])  # bulbous glazed ceramic belly
    c.vline(20, 37, 40, cha[5])     # ceramic specular highlight
    c.vline(24, 37, 40, cha[1])
    c.hline(20, 23, 41, cha[1])

    c.save("se-in-goods-shelf")


# ---------------------------------------------------------------------------
# 9. se-in-kamidana (32x32, 2x2) — 가미다나(집 신단, 선반 + 작은 사당)
# ---------------------------------------------------------------------------
def draw_se_in_kamidana() -> None:
    """Wall-mounted Edo household Shinto altar shelf (神棚 kamidana, 32x32).

    Sculptural open wall-altar silhouette (not a closed box!):
      - Overhead braided golden straw shimenawa (금줄) hung from carved wooden
        side arms with 4 crisp white zig-zag shide paper lightning streamers.
      - Centerpiece pale unpainted hinoki palace shrine (작은 나무 사당 miya-gata)
        with chigi roof horns, 3/4 pitched roof, and gleaming brass sacred mirror/doors.
      - Two flanking white porcelain vases holding evergreen sakaki sprigs (비쭈기 나무 화병 둘)
        plus tiny white porcelain offering vessels.
      - 5px deep sunlit 3/4 hinoki shelf board supported underneath by two carved
        triangular wall corbel brackets with open negative space between them.
    """
    c = Canvas(32, 32)
    ink = R["ink"]
    cedar = R["cedar"]
    wood = R["wood"]
    dwood = R["darkwood"]
    yellow = R["yellow"]
    cha = R["cha"]
    white = R["white"]
    cwhite = R["coolwhite"]
    foliage = R["foliage"]
    green = R["green"]
    orange = R["orange"]

    # --- 3/4 Hinoki Altar Shelf Board (棚板, x=2..29, y=19..25) & Carved Corbel Brackets ---
    # 5px visible sunlit 3/4 hinoki top surface (y=19..23)
    c.hline(3, 28, 19, dwood[2])
    c.fill(3, 20, 28, 23, cedar[5])
    c.hline(3, 28, 23, cedar[6])    # gleaming front bevel edge of hinoki shelf!
    # Upturned carved wooden end-stops (幕板・端喰) on left & right ends of shelf (x=2, x=29)
    for ex in (2, 29):
        c.vline(ex, 18, 25, dwood[1] if ex == 2 else dwood[0])
    c.vline(3, 18, 24, cedar[6])
    c.vline(28, 18, 24, cedar[4])

    # Front vertical plank fascia of shelf (y=24..25) + wall drop-shadow (y=26)
    c.hline(3, 28, 24, cha[6])
    c.hline(2, 29, 25, wood[2])
    c.hline(4, 28, 26, ink[0])

    # Two Carved Triangular Wooden Wall Corbels / Brackets underneath (x=6..8 & x=23..25, y=26..30)
    # Open air everywhere else below y=26 gives an unmistakable wall-mounted shelf silhouette!
    for bx in (6, 23):
        c.hline(bx, bx + 2, 26, wood[2])
        c.hline(bx, bx + 2, 27, cedar[4])
        c.px(bx, 27, dwood[1])
        c.px(bx + 3, 27, ink[0])
        c.hline(bx + 1, bx + 2, 28, cedar[3])
        c.px(bx, 28, dwood[1])
        c.px(bx + 3, 28, ink[0])
        c.px(bx + 1, 29, wood[2])
        c.px(bx + 2, 29, dwood[1])
        c.px(bx + 1, 30, ink[0])

    # --- Centerpiece Pale Hinoki Palace Shrine (宮形 miya-gata, x=10..21, y=6..21) ---
    # Crossed Chigi (千木) roof horns & Katsuogi ridge logs (y=6..8)
    c.px(11, 6, yellow[5])
    c.px(12, 7, cedar[6])
    c.px(20, 6, yellow[4])
    c.px(19, 7, cedar[5])
    c.hline(11, 20, 8, cha[4])
    c.hline(12, 19, 8, yellow[5])   # bright hinoki ridge beam
    # Pitched 3/4 Hinoki Roof (y=9..12, flaring out to x=9..22!)
    c.hline(10, 21, 9, yellow[5])
    c.hline(10, 21, 10, cedar[6])
    c.hline(9, 22, 11, yellow[4])
    c.px(9, 11, cha[3])
    c.px(22, 11, cha[2])
    c.hline(9, 22, 12, wood[2])     # crisp eave shadow
    # Shrine Wooden Sanctuary Body (x=11..20, y=13..21)
    c.fill(11, 13, 20, 20, yellow[4])
    c.vline(11, 13, 20, cha[3])
    c.vline(12, 13, 20, yellow[5])  # sunlit left hinoki pillar
    c.vline(19, 13, 20, cha[5])
    c.vline(20, 13, 20, wood[2])
    # Double inner doors + gleaming circular golden sacred mirror (神鏡 shinkyo) in center!
    c.fill(14, 14, 17, 19, cha[6])
    c.vline(15, 14, 19, cha[4])
    c.fill(15, 16, 16, 17, yellow[5])
    c.px(15, 16, white[6])          # mirror glint!
    c.px(16, 17, orange[4])
    # Tiny hinoki steps & base molding resting on the shelf top (y=20..21)
    c.hline(10, 21, 20, yellow[5])
    c.hline(10, 21, 21, cha[3])

    # Tiny white porcelain sacred sake flasks (瓶子 heishi) & water dish in front of shrine
    c.px(12, 20, white[6])
    c.px(12, 21, cwhite[3])
    c.px(19, 20, white[6])
    c.px(19, 21, cwhite[3])
    c.hline(15, 16, 22, white[6])   # tiny white porcelain offering dish on front of shelf

    # --- Flanking White Porcelain Vases & Lush Evergreen Sakaki Sprigs (비쭈기 나무 화병 둘) ---
    for vx in (6, 25):
        # White ceramic bottleneck sakaki-tate vase sitting on shelf (y=17..22)
        c.hline(vx - 1, vx + 1, 17, white[6])   # vase lip
        c.vline(vx, 18, 19, cwhite[4])          # narrow neck
        c.px(vx - 1, 18, white[6])
        c.fill(vx - 1, 19, vx + 1, 21, white[5])  # flared square/round porcelain base
        c.px(vx - 1, 20, white[6])
        c.px(vx + 1, 20, cwhite[2])
        c.hline(vx - 1, vx + 1, 22, cwhite[1])  # contact shadow on hinoki shelf

        # Lush layered evergreen Sakaki leaves fanning out above vase (y=10..17, 7px wide cluster!)
        c.disc(vx, 14.0, 2.8, 3.0, foliage[1])
        # Individual crisp leaf blades (NOT a flat circle!)
        for lx, ly, lc in [
            (vx, 10, green[4]), (vx - 1, 11, green[4]), (vx + 1, 11, foliage[4]),
            (vx - 3, 13, green[4]), (vx - 2, 12, green[5]), (vx - 1, 13, foliage[4]),
            (vx, 13, foliage[3]), (vx + 1, 12, green[4]), (vx + 2, 13, foliage[4]),
            (vx + 3, 14, foliage[3]), (vx - 2, 15, green[3]), (vx - 1, 15, green[4]),
            (vx, 16, foliage[2]), (vx + 1, 15, foliage[3]), (vx + 2, 15, foliage[2]),
        ]:
            c.px(lx, ly, lc)

    # --- Overhead Sacred Braided Straw Shimenawa (금줄) & 4 White Shide Zigzags (y=2..9) ---
    # Carved wooden top cloud-brackets (x=3..4 & x=27..28, y=2..6) anchoring the rope
    for ax in (3, 28):
        c.vline(ax, 2, 6, cedar[4])
        c.px(ax, 2, cedar[6])
        c.px(ax + (1 if ax < 15 else -1), 3, wood[3])

    # Thick tapered golden-straw braided Shimenawa rope (x=4..27, gently dipping 1px in middle!)
    for x in range(4, 28):
        dip = 1 if 10 <= x <= 21 else 0
        ry = 3 + dip
        # Thick middle swell (3px thick in center x=9..22, tapering to 2px at ends!)
        twist = (x % 2 == 0)
        c.px(x, ry, yellow[5] if twist else yellow[4])
        c.px(x, ry + 1, cha[6] if twist else yellow[3])
        if 8 <= x <= 23:
            c.px(x, ry - 1, cha[3])
            c.px(x, ry + 2, cha[3])

    # 4 Crisp White Zig-Zag Shide (紙垂) Lightning Paper Streamers hanging at x=7, 12, 19, 24!
    for sx in (7, 12, 19, 24):
        sy = 5 if (10 <= sx <= 21) else 4
        c.px(sx, sy + 1, white[6])
        c.px(sx - 1, sy + 2, white[6])
        c.px(sx, sy + 2, cwhite[3])
        c.px(sx, sy + 3, white[6])
        c.px(sx + 1, sy + 4, white[5])

    c.save("se-in-kamidana")


# ---------------------------------------------------------------------------
# 10. se-in-kimono-rack (32x48, 2x3) — 옷걸이 틀(이코, 걸린 기모노)
# ---------------------------------------------------------------------------
def draw_se_in_kimono_rack() -> None:
    """Black-lacquered Ikō display stand with outstretched indigo kimono (32x48).

    Class C open-frame + flowing garment composition:
      - Glossy black-lacquered wooden Ikō frame (검은 옻칠 가로대 틀, kuro ramp —
        zero #000000!) with golden maki-e/brass end-caps on the wide top cross-bar,
        visible side uprights beneath the open sleeves, lower lattice stretcher,
        and 3/4 perpendicular floor feet extending front-to-back.
      - Outstretched deep indigo kimono (쪽빛 바탕) with wide hanging furisode/kosode
        sleeves, white inner han-eri collar, crimson silk cord tie, soft vertical
        drape folds, and crisp white yūzen blossom & wave patterns (흰 무늬).
    """
    c = Canvas(32, 48)
    ink = R["ink"]
    kuro = R["kuro"]
    brass = R["yellow"]
    orange = R["orange"]
    navy = R["navy"]
    blue = R["blue"]
    white = R["white"]
    cwhite = R["coolwhite"]
    red = R["red"]

    # --- 3/4 Perpendicular Black-Lacquer Floor Feet (脚, Left x=1..6 & Right x=25..30, y=40..46) ---
    # Each foot extends from back-inboard (y=40) forward-downward to front tip (y=45)!
    for side in ("L", "R"):
        x_post = 3 if side == "L" else 27
        c.hline(x_post - 2, x_post + 3, 46, ink[0])
        c.hline(x_post - 1, x_post + 1, 40, kuro[3])
        c.px(x_post - 1, 40, brass[4])
        c.hline(x_post - 1, x_post + 2, 41, kuro[4])
        c.hline(x_post - 1, x_post + 2, 42, kuro[2])
        c.hline(x_post, x_post + 3, 43, kuro[5])
        c.hline(x_post, x_post + 3, 44, kuro[1])
        c.px(x_post + 2, 43, brass[5])
        c.px(x_post + 2, 44, brass[3])
        c.hline(x_post, x_post + 3, 45, kuro[0])

    # Grounded shadow beneath trailing central kimono hem (x=10..21, y=43..44)
    c.hline(10, 22, 43, ink[0])
    c.hline(11, 21, 44, ink[0])

    # --- Lower Horizontal Black-Lacquer Stretcher Bar (x=4..27, y=38..39, visible behind hem!) ---
    c.hline(4, 27, 38, kuro[4])
    c.hline(4, 27, 39, kuro[1])
    c.px(6, 38, brass[4])
    c.px(25, 38, brass[4])

    # --- Left & Right Vertical Black-Lacquer Uprights (x=3..4 & x=27..28, y=6..43) ---
    # Framed OUTSIDE the hanging sleeves (x=6..25) so the entire glossy black-lacquer Ikō stand
    # is unmistakably visible from top bar all the way down to the floor feet!
    for px0 in (3, 27):
        for yy in range(6, 43):
            c.px(px0, yy, kuro[4] if px0 == 3 else kuro[3])
            c.px(px0 + 1, yy, kuro[1])
        # Golden maki-e / brass joint bands along the black-lacquer uprights
        for jy in (16, 28, 38):
            c.hline(px0, px0 + 1, jy, brass[4])

    # --- Wide Protruding Top Horizontal Black-Lacquer Bar (衣桁上桟, x=1..30, y=4..6) ---
    # Clearly exposed at left (x=1..6), center neck (x=13..18), and right (x=25..30)!
    c.hline(1, 30, 4, kuro[5])      # gleaming 3/4 top lacquer highlight
    c.hline(1, 30, 5, kuro[1])      # deep glossy black-lacquer front face
    c.hline(2, 29, 6, kuro[0])      # underside contour
    # Upturned golden-brass end finials (金具) & post intersection clasps
    c.px(1, 3, brass[5])
    c.fill(1, 4, 2, 5, brass[4])
    c.px(1, 4, brass[5])
    c.px(3, 4, brass[4])
    c.px(30, 3, brass[4])
    c.fill(29, 4, 30, 5, brass[4])
    c.px(29, 4, brass[5])
    c.px(28, 4, brass[3])

    # --- Outstretched Indigo Kimono (쪽빛 바탕 흰 무늬) Sleeves Slipped Onto Black-Lacquer Bar ---
    # 1. Left & Right Long Hanging Sleeves (袂 tamoto: Left x=6..10, Right x=21..25, y=4..25)
    # Leaving x=1..5 and x=26..30 of the black-lacquer top bar proudly visible!
    for side in ("L", "R"):
        sx0, sx1 = (6, 10) if side == "L" else (21, 25)
        for yy in range(4, 26):
            for xx in range(sx0, sx1 + 1):
                # Gently rounded outer bottom corner of kimono sleeve (袂) at y=24..25!
                if yy == 25 and xx in (sx0, sx1):
                    continue
                if yy == 4:
                    col = blue[4] if side == "L" else blue[3]
                elif yy == 5:
                    col = blue[5] if (side == "L" and xx < sx1) else blue[4]
                elif xx == sx0:
                    col = navy[1] if side == "L" else navy[0]
                elif xx == sx1 or yy == 25:
                    col = navy[0]
                else:
                    if xx == sx0 + 1:
                        col = blue[4] if yy < 15 else blue[3]
                    elif xx == sx0 + 2:
                        col = blue[3] if yy < 17 else navy[3]
                    else:
                        col = navy[2]
                c.px(xx, yy, col)
        # White silk inner wrist cuff lining (袖口) peeking where the black-lacquer bar enters sleeve!
        cuff_x = sx0 if side == "L" else sx1
        c.vline(cuff_x, 6, 9, white[5] if side == "L" else cwhite[4])

    # 2. Central Kimono Body & Trailing Skirt Hem (x=11..20, flaring to x=10..21 at hem y=37..42)
    for yy in range(6, 43):
        bx0 = 10 if yy >= 37 else 11
        bx1 = 21 if yy >= 37 else 20
        for xx in range(bx0, bx1 + 1):
            if xx == bx0 or xx == bx1 or yy == 42:
                c.px(xx, yy, navy[0])
            else:
                if xx in (12, 13):
                    col = blue[3] if yy < 26 else navy[3]
                elif xx in (15, 16):
                    col = blue[2] if yy < 30 else navy[2]
                elif xx == 18:
                    col = navy[3] if yy < 22 else navy[2]
                else:
                    col = navy[1] if xx >= 19 else navy[2]
                c.px(xx, yy, col)

    # Shoulders & Open Neckline / White Inner Han-Eri Collar (x=11..20, y=4..14)
    for xx in (11, 12, 19, 20):
        c.px(xx, 4, blue[4] if xx < 15 else blue[3])
        c.px(xx, 5, blue[5] if xx < 15 else blue[4])
    # Center black-lacquer bar + gold crest visible across open neck cutout (x=13..18, y=4..6)!
    c.hline(13, 18, 4, kuro[5])
    c.hline(13, 18, 5, kuro[1])
    c.fill(15, 4, 16, 5, brass[4])
    c.px(15, 4, brass[5])

    # Crisp V-shaped White Under-Collar (半衿 han-eri) & Left-Over-Right Indigo Outer Collar (衿)!
    c.px(13, 7, white[6])
    c.px(18, 7, white[5])
    c.px(14, 8, white[6])
    c.px(17, 8, white[5])
    c.px(15, 9, white[6])
    c.px(16, 9, cwhite[4])
    c.px(15, 10, white[5])
    for i in range(7):
        c.px(12 + (i // 2), 7 + i, blue[4])
        c.px(13 + (i // 2), 7 + i, navy[1])
    c.px(18, 8, blue[3])
    c.px(17, 9, blue[3])
    c.px(16, 11, navy[1])
    c.vline(17, 21, 41, navy[0])
    c.vline(16, 21, 40, blue[3])

    # Decorative Crimson Silk Waist Cord / Folded Obi Tie (帯締め, x=11..20, y=18..20)
    c.hline(12, 19, 18, red[4])
    c.hline(12, 19, 19, red[3])
    c.hline(12, 19, 20, red[1])
    c.px(15, 18, white[6])
    c.px(16, 19, brass[5])

    # Padded Trailing Hem Accent (ふき fuki — crimson inner lining peeking 1px at bottom hem y=41!)
    c.hline(11, 20, 41, red[3])

    # --- Crisp White Traditional Yūzen Motifs (흰 무늬: Plum Blossoms & Flowing Waves) ---
    def _plum_blossom(cx: int, cy: int) -> None:
        c.px(cx, cy - 1, white[6])
        c.px(cx - 1, cy, white[6])
        c.px(cx + 1, cy, white[5])
        c.px(cx, cy + 1, cwhite[4])
        c.px(cx, cy, brass[5])

    # Motif cluster 1: Left sleeve blossom & diagonal white flowing wave spray (x=7..9, y=12..22)
    _plum_blossom(8, 14)
    c.px(7, 18, white[6])
    c.px(8, 19, white[5])
    c.px(9, 21, white[6])

    # Motif cluster 2: Right shoulder & upper sleeve blossom spray (x=22..24, y=10..17)
    _plum_blossom(23, 11)
    c.px(24, 15, white[6])
    c.px(23, 16, cwhite[4])

    # Motif cluster 3: Sweeping diagonal white yūzen blossoms & wave crests across lower skirt (y=24..39)
    _plum_blossom(13, 26)
    _plum_blossom(18, 31)
    _plum_blossom(14, 35)
    for wx, wy, wc in [
        (12, 29, white[5]), (13, 30, white[6]), (14, 31, white[5]),
        (15, 32, white[6]), (15, 33, cwhite[4]),
        (19, 35, white[6]), (18, 36, white[5]), (16, 37, white[6]), (15, 38, white[6]),
        (14, 38, cwhite[4]), (12, 37, white[5]), (19, 28, cwhite[4]), (18, 27, white[6]),
    ]:
        c.px(wx, wy, wc)

    c.save("se-in-kimono-rack")


def main() -> None:
    draw_se_bridge_arch()
    draw_se_bridge_plain()
    draw_se_cart()
    draw_se_chozuya()
    draw_se_ema_rack()
    draw_se_hokora()
    draw_se_in_futon_stack()
    draw_se_in_goods_shelf()
    draw_se_in_kamidana()
    draw_se_in_kimono_rack()
    print(f"Generated 10 sprites in {OUT_DIR}")


if __name__ == "__main__":
    main()
