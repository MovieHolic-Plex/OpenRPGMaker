#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 pixel art generator for:
Japanese Summer Festival Objects — J04 (j04_matsuri_yatai), Batch j04_b05
(불꽃놀이 花火·강변 관람석·피크닉 10종)

Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
Perspective: Form-Class Physical-Depth 3/4 top-down orthographic (Class A boxes/tarps/benches/cabins
             with deep 3/4 top planes & front faces; Class C open steel frames, mortar tubes & buckets
             with elliptical rims, front/rear leg depth offsets, and crisp contact shadows).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

ITEMS: list[tuple[str, int, int, str]] = [
    ("jp-j04-hanabi-mat-blue", 3, 2, "A"),
    ("jp-j04-hanabi-mat-straw", 3, 2, "A"),
    ("jp-j04-hanabi-bucket-set", 2, 2, "C"),
    ("jp-j04-hanabi-launcher", 3, 2, "C"),
    ("jp-j04-hanabi-box-pile", 2, 2, "A"),
    ("jp-j04-viewer-bench-fest", 3, 1, "A"),
    ("jp-j04-cooler-box-fest", 2, 2, "A"),
    ("jp-j04-trash-station-fest", 3, 2, "A"),
    ("jp-j04-portapotty-fest", 3, 3, "A"),
    ("jp-j04-crowd-fence-fest", 3, 1, "C"),
]


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_palette()
CLEAR = (0, 0, 0, 0)
ALLOWED_RGB = {c[:3] for ramp in P.values() for c in ramp}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = CLEAR
            else:
                assert c[:3] in ALLOWED_RGB, f"Illegal color {c}"
                assert c[:3] != (0, 0, 0), "Pure black forbidden"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                if ((x - cx) / max(rx, 0.5)) ** 2 + ((y - cy) / max(ry, 0.5)) ** 2 <= 1.0:
                    self.set(x, y, c)

    def bitmap(
        self, x0: int, y0: int, rows: list[str], cmap: dict[str, tuple[int, int, int, int]]
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != "." and ch in cmap:
                    self.set(x0 + dx, y0 + dy, cmap[ch])

    def save(self, name: str) -> None:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        self.img.save(PIECES_DIR / f"{name}.png")


# ---------------------------------------------------------------------------
# Shared Micro-Helpers
# ---------------------------------------------------------------------------
def draw_uchiwa(
    cv: Canvas,
    x: int,
    y: int,
    face_c: tuple[int, int, int, int],
    motif_a: tuple[int, int, int, int],
    motif_b: tuple[int, int, int, int],
    rim_c: tuple[int, int, int, int],
    handle_dir: str = "down",
) -> None:
    """Draw a miniature 6x5 round Japanese summer uchiwa fan in 3/4 view."""
    cv.rect(x + 1, y, x + 4, y + 4, face_c)
    cv.rect(x, y + 1, x + 5, y + 3, face_c)
    cv.hline(x + 1, x + 4, y, rim_c)
    cv.hline(x + 1, x + 4, y + 4, rim_c)
    cv.set(x, y + 2, rim_c)
    cv.set(x + 5, y + 2, rim_c)
    # Decorative summer motif dots (firework / goldfish / morning glory)
    cv.set(x + 2, y + 1, motif_a)
    cv.set(x + 3, y + 2, motif_b)
    cv.set(x + 2, y + 3, motif_b)
    cv.set(x + 4, y + 1, motif_a)
    if handle_dir == "down":
        cv.vline(x + 2, y + 5, y + 6, P["cedar"][4])
        cv.set(x + 3, y + 6, P["asphalt"][1])
    elif handle_dir == "right":
        cv.hline(x + 6, x + 7, y + 2, P["cedar"][4])
        cv.set(x + 7, y + 3, P["asphalt"][1])
    elif handle_dir == "left":
        cv.hline(x - 2, x - 1, y + 2, P["cedar"][4])


def draw_can_34(
    cv: Canvas,
    x: int,
    y: int,
    body_dark: tuple[int, int, int, int],
    body_light: tuple[int, int, int, int],
    stripe_c: tuple[int, int, int, int],
) -> None:
    """Draw a crisp 3x5 chilled beverage can in 3/4 perspective."""
    cv.set(x + 3, y + 4, P["asphalt"][1])
    cv.hline(x + 1, x + 3, y + 5, P["asphalt"][1])
    # Body
    cv.rect(x, y + 1, x + 2, y + 4, body_dark)
    cv.vline(x + 1, y + 1, y + 4, body_light)
    cv.hline(x, x + 2, y + 2, stripe_c)
    # Silver pull-tab top ellipse
    cv.hline(x, x + 2, y, P["steel"][5])
    cv.set(x + 1, y, P["white"][6])


# ---------------------------------------------------------------------------
# 1. jp-j04-hanabi-mat-blue (48x32, 3x2, Class A)
#    Blue vinyl picnic tarp with beer cans, yakisoba trays, uchiwa fans & sandals
# ---------------------------------------------------------------------------
def gen_hanabi_mat_blue() -> None:
    cv = Canvas(48, 32)
    SH = P["asphalt"][1]

    # Bottom-right cast contact shadow of tarp & sandals
    cv.hline(4, 44, 28, SH)
    cv.vline(44, 5, 28, SH)
    cv.rect(34, 28, 45, 30, SH)

    # Vivid blue vinyl picnic tarp (x=2..43, y=3..27) with folded 3/4 front hem & corner creases
    cv.rect(2, 3, 43, 25, P["blue"][3])
    # Top & left lit vinyl hem, right & bottom dark vinyl edge
    cv.hline(3, 42, 3, P["blue"][1])
    cv.hline(3, 42, 4, P["blue"][5])
    cv.vline(2, 4, 26, P["blue"][1])
    cv.vline(3, 4, 25, P["blue"][4])
    cv.vline(43, 4, 26, P["blue"][1])
    # Front folded vinyl thickness (Class A sheet rim + front edge thickness y=25..27)
    cv.hline(3, 42, 25, P["blue"][4])
    cv.hline(3, 42, 26, P["blue"][2])
    cv.hline(2, 43, 27, P["blue"][0])

    # Subtle woven polyethylene vinyl grid & crinkled sheen creases across tarp
    for ty in range(6, 25, 4):
        cv.hline(4, 41, ty, P["blue"][2] if (ty % 8 == 0) else P["blue"][4])
    for cx, cy in ((12, 14), (13, 15), (14, 15), (25, 11), (26, 12), (31, 21), (32, 21)):
        cv.set(cx, cy, P["blue"][5])
        cv.set(cx + 1, cy + 1, P["blue"][2])

    # Metallic silver grommet eyelets + ground pegs at the 4 corners
    for gx, gy in ((4, 5), (41, 5), (4, 24), (41, 24)):
        cv.set(gx, gy, P["steel"][6])
        cv.set(gx + 1, gy, P["steel"][2])

    # --- Prop Cluster 1 (Top-Left): Two yakisoba plastic packs & disposable chopsticks ---
    for px, py in ((6, 6), (16, 7)):
        cv.rect(px + 1, py + 5, px + 8, py + 6, P["blue"][1])  # shadow on tarp
        cv.rect(px, py, px + 7, py + 5, P["kuro"][1])  # dark plastic tray
        cv.rect(px + 1, py + 1, px + 6, py + 4, P["cedar"][3])  # savory yakisoba noodles
        cv.hline(px + 1, px + 5, py + 2, P["cedar"][4])
        cv.set(px + 2, py + 3, P["orange"][3])
        cv.set(px + 4, py + 1, P["cream"][5])    # mayo drizzle
        cv.set(px + 3, py + 2, P["cream"][5])    # mayo drizzle
        cv.set(px + 2, py + 1, P["foliage"][4])  # green aonori seaweed
        cv.set(px + 5, py + 3, P["red"][4])      # crimson beni-shoga pickled ginger!
        # Clear plastic lid top-left reflection highlight
        cv.hline(px + 1, px + 3, py, P["coolwhite"][5])
        cv.set(px + 6, py, P["coolwhite"][4])
    # Waribashi wooden chopsticks in white paper sleeves below trays
    cv.hline(7, 14, 13, P["white"][6])
    cv.set(7, 13, P["red"][3])
    cv.set(8, 13, P["red"][4])
    cv.hline(7, 14, 14, P["blue"][1])

    # --- Prop Cluster 2 (Top-Right): Chilled beer & chuhai cans + edamame snack tray ---
    draw_can_34(cv, 29, 6, P["yellow"][3], P["yellow"][5], P["white"][6])   # golden lager beer
    draw_can_34(cv, 34, 5, P["yellow"][3], P["yellow"][4], P["red"][3])     # festival draft can
    draw_can_34(cv, 38, 8, P["glass"][4], P["glass"][6], P["yellow"][4])    # lemon chuhai can
    # Tipped empty silver/blue can lying horizontally
    cv.rect(25, 8, 27, 10, P["coolwhite"][4])
    cv.vline(25, 8, 10, P["blue"][3])
    cv.set(27, 9, P["steel"][2])

    # White paper bowl of green summer edamame pods (x=25..32, y=15..20)
    cv.rect(26, 20, 32, 21, P["blue"][1])
    cv.rect(25, 15, 31, 19, P["white"][5])
    cv.hline(25, 31, 15, P["white"][6])
    cv.hline(25, 31, 19, P["coolwhite"][2])
    for ex, ey in ((26, 16), (28, 16), (29, 17), (27, 17), (26, 18), (28, 18), (30, 16)):
        cv.set(ex, ey, P["foliage"][5] if (ex + ey) % 2 == 0 else P["foliage"][3])

    # --- Prop Cluster 3 (Bottom-Left): Two colorful summer uchiwa fans ---
    draw_uchiwa(cv, 7, 17, P["white"][6], P["red"][4], P["yellow"][4], P["red"][3], "right")
    draw_uchiwa(cv, 16, 18, P["navy"][2], P["yellow"][5], P["pink"][4], P["navy"][4], "left")

    # --- Prop Cluster 4 (Bottom-Right Edge): Two pairs of slipped-off sandals/geta ---
    # Pair 1: Wooden geta clogs with crimson hanao thongs parked neatly off the front-right tarp edge
    for sx in (34, 38):
        cv.rect(sx, 24, sx + 2, 28, P["cedar"][4])
        cv.hline(sx, sx + 2, 24, P["cedar"][5])
        cv.hline(sx, sx + 2, 28, P["wood"][2])
        cv.set(sx + 1, 25, P["red"][3])
        cv.set(sx, 26, P["red"][4])
        cv.set(sx + 2, 26, P["red"][4])
    # Pair 2: Pale-cream & aqua summer sandals slightly angled beside them
    for sx in (42, 44):
        cv.rect(sx, 23, sx + 1, 27, P["cream"][5])
        cv.set(sx, 24, P["teal"][3])
        cv.set(sx + 1, 25, P["teal"][4])
        cv.hline(sx, sx + 1, 27, P["wood"][3])

    cv.save("jp-j04-hanabi-mat-blue")


# ---------------------------------------------------------------------------
# 2. jp-j04-hanabi-mat-straw (48x32, 3x2, Class A)
#    Woven rush-straw goza mat with crimson watermelon, tea thermos, lantern & mosquito coil
# ---------------------------------------------------------------------------
def gen_hanabi_mat_straw() -> None:
    cv = Canvas(48, 32)
    SH = P["asphalt"][1]

    # Ground contact shadow
    cv.hline(4, 44, 28, SH)
    cv.vline(44, 5, 28, SH)
    cv.rect(35, 27, 45, 30, SH)

    # Woven rush-straw goza mat (x=2..43, y=3..27)
    cv.rect(2, 3, 43, 26, P["straw"][4])
    # Decorative indigo-and-gold brocade cloth borders (heri 縁) along top & bottom edges!
    for hy in (3, 4, 25, 26):
        for hx in range(2, 44):
            c = P["navy"][2] if (hx + hy) % 2 == 0 else P["navy"][1]
            if hy in (4, 25) and hx % 4 == 1:
                c = P["yellow"][4]
            cv.set(hx, hy, c)
    cv.hline(2, 43, 27, P["straw"][0])  # crisp dark mat thickness bottom edge
    cv.vline(2, 3, 27, P["straw"][1])
    cv.vline(43, 3, 27, P["straw"][1])

    # Woven igusa rush-straw horizontal reed texture + subtle vertical seam down center (x=22)
    for gy in range(5, 25):
        base = P["straw"][4] if (gy % 2 == 0) else P["straw"][3]
        for gx in range(3, 43):
            c = base
            if (gx + gy * 3) % 7 == 0:
                c = P["moss"][4]  # natural green igusa reed highlight
            elif (gx * 5 + gy) % 11 == 0:
                c = P["straw"][5]
            cv.set(gx, gy, c)
    cv.vline(22, 5, 24, P["straw"][2])

    # --- Prop 1 (Center-Left): Round half-watermelon + porcelain platter of crimson wedges ---
    # Striped green half watermelon dome (x=8..14, y=7..13)
    cv.rect(9, 13, 15, 14, P["straw"][1])
    cv.ellipse_fill(11, 10, 3.4, 3.0, P["foliage"][4])
    for wx in (9, 11, 13):
        cv.vline(wx, 8, 12, P["foliage"][1])  # dark jagged watermelon stripes!
    cv.set(10, 8, P["foliage"][6])  # glossy rind highlight

    # White & blue rimmed porcelain summer platter with 2 crisp separated crimson watermelon wedges (x=15..27, y=12..21)
    cv.ellipse_fill(21.5, 17.5, 6.5, 4.2, P["straw"][1])
    cv.ellipse_fill(21, 16.5, 6.3, 4.0, P["coolwhite"][5])
    cv.ellipse_fill(21, 16.5, 5.1, 3.0, P["coolwhite"][3])
    # Slice 1 (upper-left wedge)
    cv.bitmap(
        16,
        12,
        [
            "..R..",
            ".RRR.",
            "RKRKR",
            "WWWWW",
            ".GGG.",
        ],
        {"R": P["red"][3], "K": P["kuro"][0], "W": P["white"][6], "G": P["foliage"][4]},
    )
    # Slice 2 (lower-right separated wedge)
    cv.bitmap(
        22,
        14,
        [
            "..r..",
            ".rRr.",
            "RKRKR",
            "WWWWW",
            ".GGG.",
        ],
        {
            "R": P["red"][3],
            "r": P["red"][4],
            "K": P["kuro"][0],
            "W": P["white"][6],
            "G": P["foliage"][3],
        },
    )

    # --- Prop 2 (Top-Right): Retro red-and-cream mugicha thermos jug + 2 ceramic teacups ---
    # Thermos cylinder (x=31..36, y=5..15) with 4px 3/4 elliptical white lid cap
    cv.rect(32, 14, 38, 16, P["straw"][1])
    cv.rect(31, 7, 36, 14, P["red"][3])
    cv.vline(32, 7, 14, P["red"][4])
    cv.vline(36, 7, 14, P["red"][1])
    cv.hline(31, 36, 11, P["white"][6])  # retro white stripe around thermos
    # Side handle on right
    cv.vline(37, 8, 12, P["coolwhite"][3])
    cv.set(36, 8, P["coolwhite"][4])
    cv.set(36, 12, P["coolwhite"][2])
    # 3/4 elliptical white stopper cap (y=4..7)
    cv.rect(32, 4, 35, 7, P["coolwhite"][4])
    cv.rect(31, 5, 36, 6, P["white"][6])
    cv.hline(32, 35, 7, P["coolwhite"][2])
    cv.set(33, 5, P["red"][3])  # red push-button in center of lid

    # Two small ceramic Yunomi cups filled with dark amber barley tea
    for cx, cy in ((28, 8), (38, 14)):
        cv.rect(cx, cy, cx + 2, cy + 2, P["cream"][5])
        cv.set(cx + 1, cy, P["wood"][3])  # cold mugicha inside cup!
        cv.hline(cx, cx + 2, cy + 2, P["cream"][2])

    # --- Prop 3 (Bottom-Left): Glowing warm portable paper chochin lantern on stand ---
    # Soft warm golden glow cast onto surrounding straw
    for lx, ly in ((5, 19), (12, 19), (6, 23), (11, 23)):
        cv.set(lx, ly, P["straw"][5])
    # Wooden base & wire frame (x=6..11, y=15..23)
    cv.rect(6, 22, 11, 23, P["darkwood"][2])
    # Glowing ribbed paper lantern globe (x=6..11, y=16..21)
    cv.rect(7, 15, 10, 15, P["kuro"][1])  # top cap
    cv.rect(6, 16, 11, 21, P["orange"][4])
    cv.rect(7, 17, 10, 20, P["yellow"][4])
    cv.rect(8, 18, 9, 19, P["yellow"][5])  # bright warm core
    cv.hline(6, 11, 18, P["orange"][3])    # paper rib line
    cv.set(9, 17, P["red"][3])             # tiny crimson festival crest
    cv.rect(7, 21, 10, 21, P["kuro"][1])   # bottom rim

    # --- Prop 4 (Bottom-Right Corner): Classic green spiral mosquito incense coil (蚊取り線香) ---
    # Round metal incense dish at front-right corner (x=35..43, y=20..28)
    cv.ellipse_fill(39, 24.5, 4.3, 3.3, P["steel"][2])
    cv.ellipse_fill(39, 24.0, 3.8, 2.8, P["steel"][5])
    cv.ellipse_fill(39, 24.2, 3.0, 2.1, P["steel"][1])
    # Green spiral mosquito coil inside dish + glowing orange burning tip!
    spiral_pts = [
        (37, 24), (38, 23), (39, 23), (40, 23), (41, 24),
        (40, 25), (39, 25), (38, 25), (39, 24),
    ]
    for sx, sy in spiral_pts:
        cv.set(sx, sy, P["foliage"][4])
    cv.set(37, 24, P["orange"][4])  # glowing burning incense tip!
    cv.set(36, 24, P["yellow"][5])
    # Delicate curling pale smoke wisps rising from the ember tip
    for smx, smy, smc in (
        (36, 22, P["coolwhite"][4]),
        (37, 20, P["coolwhite"][5]),
        (36, 18, P["coolwhite"][4]),
        (37, 16, P["coolwhite"][3]),
    ):
        cv.set(smx, smy, smc)

    cv.save("jp-j04-hanabi-mat-straw")


# ---------------------------------------------------------------------------
# 3. jp-j04-hanabi-bucket-set (32x32, 2x2, Class C)
#    Blue plastic safety water bucket, colorful sparkler pack, lit candle & senko-hanabi sparks
# ---------------------------------------------------------------------------
def gen_hanabi_bucket_set() -> None:
    cv = Canvas(32, 32)
    SH = P["asphalt"][1]

    # Ground contact shadows for bucket, candle, sparkler pack, and sparkler dish
    cv.ellipse_fill(9.5, 22.0, 6.2, 2.5, SH)
    cv.rect(16, 11, 30, 21, SH)
    cv.ellipse_fill(7.5, 28.5, 3.8, 1.8, SH)
    cv.ellipse_fill(21.5, 27.5, 4.0, 1.8, SH)

    # --- 1. Vivid Blue Plastic Water Safety Bucket (x=3..15, y=4..22) ---
    # Bucket cylindrical body (tapers subtly by 1px at very bottom like real bucket, crisp vertical cylinder)
    for by in range(8, 22):
        x_l = 4 if by >= 18 else 3
        x_r = 14 if by >= 18 else 15
        for bx in range(x_l, x_r + 1):
            if bx == x_l or bx == x_r:
                c = P["blue"][0]
            elif bx <= x_l + 2:
                c = P["blue"][4]  # top-left light highlight on plastic cylinder
            elif bx <= x_l + 5:
                c = P["blue"][3]
            elif bx >= x_r - 2:
                c = P["blue"][1]
            else:
                c = P["blue"][2]
            cv.set(bx, by, c)
    # Molded bottom rim & upper reinforce collar
    cv.hline(4, 14, 22, P["blue"][0])
    cv.hline(5, 13, 21, P["blue"][1])

    # Deep 6px 3/4 elliptical bucket mouth & shimmering water surface (y=4..10)
    cv.ellipse_fill(9.0, 7.0, 6.3, 3.2, P["blue"][0])
    cv.ellipse_fill(9.0, 7.0, 5.6, 2.6, P["blue"][5])   # bright molded plastic lip
    cv.ellipse_fill(9.0, 7.3, 4.7, 2.0, P["glass"][2])  # dark evening water inside
    cv.ellipse_fill(9.0, 7.4, 3.6, 1.3, P["glass"][4])  # water sheen
    # Concentric water ripple highlight + 2 spent charred firework sticks soaking safely in bucket!
    cv.hline(7, 10, 7, P["glass"][6])
    cv.set(11, 8, P["glass"][5])
    # Spent firework stems leaning out of water against bucket rim
    for dx, dy in ((6, 7), (5, 5), (4, 3), (11, 7), (12, 5), (13, 3)):
        cv.set(dx, dy, P["kuro"][2] if dy >= 5 else P["red"][3])
    # White plastic bail handle resting over front-right of bucket rim
    for hx, hy in ((3, 8), (3, 10), (4, 11), (6, 12), (9, 12), (12, 12), (14, 11), (15, 9)):
        cv.set(hx, hy, P["coolwhite"][5])

    # --- 2. Colorful Japanese Handheld Sparkler Pack '手持ち花火' (x=15..29, y=9..20) ---
    # Angled/flat festive cellophane firework bag resting on ground beside bucket
    cv.rect(15, 9, 29, 20, P["navy"][1])
    cv.frame(15, 9, 29, 20, P["navy"][0])
    # Crimson & gold festival header strip at top of pack (y=10..12)
    cv.rect(16, 10, 28, 12, P["red"][3])
    cv.hline(17, 27, 10, P["yellow"][4])
    cv.set(18, 11, P["white"][6])
    cv.set(20, 11, P["yellow"][5])
    cv.set(23, 11, P["white"][6])
    cv.set(25, 11, P["yellow"][5])
    # Row of colorful paper-wrapped handheld firework tubes visible inside clear pack (y=13..19)
    tube_cols = [
        P["red"][4], P["yellow"][4], P["teal"][4], P["pink"][4],
        P["orange"][4], P["blue"][4], P["green"][4],
    ]
    for idx, tx in enumerate(range(16, 29, 2)):
        tc = tube_cols[idx % len(tube_cols)]
        cv.vline(tx, 13, 17, tc)
        cv.set(tx, 18, P["cream"][5])  # bamboo/paper stick handle at bottom
        cv.set(tx, 19, P["cream"][4])
    # Diagonal glossy cellophane highlight
    cv.set(17, 14, P["white"][6])
    cv.set(18, 13, P["white"][6])
    cv.set(26, 15, P["white"][6])

    # --- 3. Glowing Evening Ignition Candle in Glass Dish (x=4..10, y=20..28) ---
    # Warm golden candle halo on dish rim
    cv.ellipse_fill(7.0, 27.5, 3.3, 1.6, P["glass"][4])
    cv.ellipse_fill(7.0, 27.2, 2.6, 1.2, P["coolwhite"][5])
    # White wax pillar candle (x=6..8, y=23..27)
    cv.rect(6, 23, 8, 27, P["cream"][5])
    cv.vline(6, 23, 27, P["white"][6])
    cv.vline(8, 23, 27, P["cream"][3])
    # Flickering bright teardrop flame (y=19..22)
    cv.set(7, 19, P["orange"][4])
    cv.rect(6, 20, 8, 21, P["orange"][4])
    cv.vline(7, 20, 22, P["yellow"][5])
    cv.set(7, 21, P["white"][6])

    # --- 4. Lit Sparkling Senko-Hanabi / Handheld Sparkler Starburst (x=15..30, y=19..30) ---
    # Small ceramic rest block holding a lit handheld sparkler stick
    cv.rect(15, 25, 18, 27, P["stone"][3])
    cv.hline(15, 18, 25, P["stone"][5])
    # Sparkler stem extending right to glowing molten fireball at (23, 25)
    cv.hline(17, 22, 25, P["red"][3])
    cv.set(21, 25, P["orange"][4])
    # Brilliant white-gold molten senko-hanabi core + delicate pine-needle spark rays (松葉火花)!
    cx, cy = 23, 25
    cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, P["yellow"][5])
    cv.set(cx, cy, P["white"][6])
    # Radiating crisp 1px pixel starburst & branching senko-hanabi sparks
    spark_pixels = [
        (cx - 3, cy - 2, P["orange"][4]), (cx - 4, cy - 3, P["yellow"][5]),
        (cx, cy - 3, P["yellow"][5]),     (cx + 1, cy - 4, P["orange"][4]),
        (cx + 3, cy - 2, P["yellow"][5]), (cx + 5, cy - 3, P["white"][6]),
        (cx + 4, cy - 4, P["orange"][4]), (cx + 6, cy - 2, P["red"][4]),
        (cx + 4, cy, P["white"][6]),      (cx + 6, cy, P["yellow"][5]),
        (cx + 7, cy + 1, P["orange"][4]), (cx + 3, cy + 2, P["yellow"][5]),
        (cx + 5, cy + 3, P["orange"][4]), (cx + 6, cy + 4, P["red"][4]),
        (cx + 1, cy + 3, P["yellow"][5]), (cx, cy + 4, P["orange"][4]),
        (cx - 2, cy + 3, P["orange"][4]), (cx - 3, cy + 4, P["red"][4]),
    ]
    for sx, sy, sc in spark_pixels:
        cv.set(sx, sy, sc)

    cv.save("jp-j04-hanabi-bucket-set")


# ---------------------------------------------------------------------------
# 4. jp-j04-hanabi-launcher (48x32, 3x2, Class C)
#    Steel fireworks mortar launch tubes braced in timber rack beside warning tape
# ---------------------------------------------------------------------------
def gen_hanabi_launcher() -> None:
    cv = Canvas(48, 32)
    SH = P["asphalt"][1]

    # Ground contact shadow beneath timber rack, sandbags, ignition box & warning stake
    cv.rect(3, 27, 39, 29, SH)
    cv.rect(39, 27, 46, 29, SH)

    # Rear timber support posts & rear horizontal clamping beam (depth-offset higher & darker)
    for px in (7, 34):
        cv.rect(px, 10, px + 2, 26, P["wood"][1])
        cv.vline(px, 10, 26, P["wood"][3])
    cv.rect(6, 12, 35, 14, P["wood"][2])
    cv.hline(6, 35, 12, P["cedar"][4])

    # --- Rear Row: 3 Heavy Large-Caliber Steel Mortar Tubes (打上筒, 6px wide each) ---
    # Centers at x=10..15, 18..23, 26..31, y=2..26 with 4px 3/4 hollow elliptical muzzles!
    for tx in (10, 18, 26):
        # Vertical steel cylinder shaft
        for y in range(4, 27):
            cv.set(tx, y, P["steel"][0])
            cv.set(tx + 1, y, P["steel"][4])  # left metallic highlight
            cv.set(tx + 2, y, P["steel"][3])
            cv.set(tx + 3, y, P["steel"][2])
            cv.set(tx + 4, y, P["steel"][1])
            cv.set(tx + 5, y, P["steel"][0])
        # Reinforcing welded steel bands around cylinder
        for ry in (9, 19):
            cv.hline(tx + 1, tx + 4, ry, P["steel"][5])
            cv.set(tx + 4, ry, P["steel"][2])
        # 4px deep 3/4 elliptical mortar muzzle cap (y=2..5) showing dark hollow bore!
        cv.hline(tx + 1, tx + 4, 2, P["steel"][5])
        cv.rect(tx, 3, tx + 5, 4, P["steel"][4])
        cv.hline(tx + 1, tx + 4, 5, P["steel"][6])  # bright front muzzle lip
        # Dark hollow bore interior
        cv.rect(tx + 1, 3, tx + 4, 4, P["kuro"][0])
        cv.set(tx + 1, 3, P["kuro"][1])

    # --- Middle Timber Spacer & Front Row of 4 Medium Steel Mortar Tubes (4px wide) ---
    for tx in (8, 14, 22, 28):
        for y in range(9, 28):
            cv.set(tx, y, P["kuro"][0])
            cv.set(tx + 1, y, P["kawara"][5])  # bluish gunmetal highlight
            cv.set(tx + 2, y, P["kawara"][3])
            cv.set(tx + 3, y, P["kuro"][1])
        # 3px 3/4 elliptical muzzle rim (y=7..9) with dark bore center
        cv.hline(tx + 1, tx + 2, 7, P["kawara"][6])
        cv.rect(tx, 8, tx + 3, 9, P["kawara"][4])
        cv.hline(tx + 1, tx + 2, 8, P["kuro"][0])  # hollow bore
        cv.hline(tx + 1, tx + 2, 9, P["white"][5])  # crisp front rim catchlight

    # --- Front Heavy Cedar Clamping Beams & A-Frame Legs (Class C front frame) ---
    # Upper front clamping cross-beam (y=15..17) & lower cross-beam (y=22..24)
    for by in (15, 22):
        cv.hline(5, 36, by, P["cedar"][5])      # 3/4 top edge of timber rail
        cv.hline(5, 36, by + 1, P["cedar"][3])  # front face of timber rail
        cv.hline(5, 36, by + 2, P["wood"][1])   # bottom shadow edge
        # Iron bolts fastening each mortar clamp
        for bx in (7, 13, 17, 21, 25, 31, 35):
            cv.set(bx, by + 1, P["steel"][6])

    # Front timber vertical legs (shifted forward to y=28)
    for lx in (5, 35):
        cv.rect(lx, 14, lx + 1, 28, P["cedar"][3])
        cv.vline(lx, 14, 28, P["cedar"][5])
        cv.vline(lx + 2, 14, 28, P["wood"][0])

    # Heavy canvas sandbags weighting left & right base feet (x=3..9, x=32..38, y=25..28)
    for sx in (3, 32):
        cv.rect(sx, 25, sx + 5, 28, P["straw"][3])
        cv.hline(sx + 1, sx + 4, 25, P["straw"][5])
        cv.hline(sx, sx + 5, 28, P["straw"][1])
        cv.vline(sx + 3, 25, 27, P["straw"][2])  # tied sack seam

    # --- Orange Electric Ignition Fuse Wires & Yellow Firing Box (left base x=1..5, y=21..26) ---
    cv.rect(1, 21, 4, 26, P["yellow"][3])
    cv.hline(1, 4, 21, P["yellow"][5])
    cv.frame(1, 21, 4, 26, P["yellow"][1])
    cv.set(2, 23, P["red"][4])  # armed LED indicator
    # Orange fuse leads draping into mortar muzzles!
    for fx, fy in (
        (12, 3), (11, 2), (9, 4), (7, 8), (5, 13), (3, 18), (3, 20),
        (20, 3), (19, 2), (16, 6), (15, 7),
        (28, 3), (27, 2), (25, 6), (29, 7),
    ):
        cv.set(fx, fy, P["orange"][4] if (fx + fy) % 2 == 0 else P["red"][4])

    # --- Right Side: Yellow/Black Tiger-Stripe Caution Post & Continuous 2px Warning Tape (x=37..46, y=8..28) ---
    for py in range(8, 27):
        c = P["yellow"][4] if ((py // 2) % 2 == 0) else P["kuro"][1]
        cv.set(43, py, c)
        cv.set(44, py, P["yellow"][3] if c == P["yellow"][4] else P["kuro"][0])
    cv.rect(41, 26, 46, 28, P["steel"][3])
    cv.hline(41, 46, 26, P["steel"][5])
    # Continuous 2px taut caution ribbon stretched from timber rack (x=37) to warning post (x=43)
    for tx in range(37, 44):
        ty = 13 + ((tx - 37) // 4)
        stripe = ((tx + ty) % 3 == 0)
        cv.set(tx, ty, P["kuro"][1] if stripe else P["yellow"][5])
        cv.set(tx, ty + 1, P["kuro"][0] if stripe else P["yellow"][3])
    # Compact red-and-white safety cone beside the post base (x=38..41, y=22..28)
    cv.rect(38, 27, 41, 28, P["red"][2])
    cv.rect(39, 23, 40, 27, P["red"][4])
    cv.hline(39, 40, 25, P["white"][6])

    cv.save("jp-j04-hanabi-launcher")


# ---------------------------------------------------------------------------
# 5. jp-j04-hanabi-box-pile (32x32, 2x2, Class A)
#    Stacked wooden '花火' fireworks transport crates beside '火気厳禁' safety stand
# ---------------------------------------------------------------------------
def gen_hanabi_box_pile() -> None:
    cv = Canvas(32, 32)
    SH = P["asphalt"][1]

    # Ground contact shadow
    cv.rect(3, 28, 22, 30, SH)
    cv.rect(21, 28, 30, 30, SH)

    # --- 1. Bottom Large Wooden Fireworks Transport Crate (x=2..19, y=14..28, Class A) ---
    # 5px 3/4 top lid plane (y=14..18)
    cv.rect(2, 14, 19, 18, P["cedar"][4])
    cv.frame(2, 14, 19, 18, P["wood"][1])
    cv.hline(3, 18, 16, P["cedar"][3])  # lid plank seam
    cv.hline(3, 18, 18, P["cedar"][6])  # crisp 1px bright front bevel
    # Front vertical crate face (y=19..28)
    cv.rect(2, 19, 19, 28, P["cedar"][3])
    cv.frame(2, 19, 19, 28, P["wood"][0])
    cv.hline(3, 18, 19, P["wood"][2])   # 1px lid overhang shadow
    # Vertical nailed corner battens & dark iron corner brackets
    cv.vline(3, 20, 27, P["cedar"][4])
    cv.vline(18, 20, 27, P["cedar"][2])
    for bx, by in ((2, 19), (19, 19), (2, 28), (19, 28)):
        cv.set(bx, by, P["steel"][2])
    # Crisp white shipping label on front with bold crimson '花火' + firework burst motif (x=6..15, y=21..26)
    cv.rect(6, 21, 15, 26, P["white"][6])
    cv.hline(6, 15, 26, P["coolwhite"][3])
    cv.bitmap(
        7,
        22,
        [
            "R.R..Y..",
            "RRR.YRY.",
            ".R...Y..",
        ],
        {"R": P["red"][3], "Y": P["orange"][4]},
    )

    # --- 2. Upper Offset Wooden Crate Stacked on Top (x=3..17, y=3..15, Class A) ---
    # Shadow cast onto top of lower crate
    cv.hline(4, 18, 16, P["wood"][1])
    # 5px 3/4 top plane (y=3..7)
    cv.rect(3, 3, 17, 7, P["wood"][5])
    cv.frame(3, 3, 17, 7, P["wood"][1])
    cv.hline(4, 16, 5, P["wood"][4])    # top plank joint
    cv.hline(4, 16, 7, P["cedar"][6])   # 1px bright front edge bevel
    # Front face (y=8..15)
    cv.rect(3, 8, 17, 15, P["wood"][4])
    cv.frame(3, 8, 17, 15, P["wood"][0])
    cv.hline(4, 16, 8, P["wood"][2])    # under-lid shadow
    # Diagonal wooden brace / hazard diamond label + rope side handles
    cv.bitmap(
        8,
        10,
        [
            "..R..",
            ".RYR.",
            "RYYYR",
            ".RYR.",
        ],
        {"R": P["red"][3], "Y": P["yellow"][5]},
    )
    cv.vline(2, 10, 12, P["straw"][4])  # rope handle left
    cv.vline(18, 10, 12, P["straw"][3]) # rope handle right

    # --- 3. Kraft-Paper Spherical Firework Shell (尺玉 Shakudama) Nestled in Middle (x=17..21, y=22..28) ---
    cv.ellipse_fill(19.0, 25.5, 2.4, 2.4, P["straw"][2])
    cv.ellipse_fill(18.8, 25.2, 1.8, 1.8, P["straw"][4])
    cv.set(18, 24, P["straw"][5])
    cv.rect(18, 22, 20, 23, P["red"][3])  # red fuse collar cap on top of shell!
    cv.set(19, 21, P["cream"][5])

    # --- 4. Crisp Red-and-White '火気厳禁' (No Open Flame) Safety Sign Stand (x=21..30, y=9..28) ---
    # Weighted steel A-frame stand legs (rear leg higher/darker, front foot lower/brighter)
    cv.hline(21, 29, 26, P["steel"][2])  # rear crossbar foot
    cv.vline(23, 23, 28, P["steel"][4])  # front left leg
    cv.vline(28, 23, 28, P["steel"][3])  # front right leg
    cv.hline(22, 29, 28, P["steel"][5])  # front stabilizer foot
    # Signboard frame with 2px 3/4 top edge thickness (x=22..29, y=9..24)
    cv.rect(22, 9, 29, 10, P["red"][4])   # top thickness bevel
    cv.hline(22, 29, 9, P["red"][5])
    cv.rect(22, 11, 29, 24, P["red"][3])  # crimson outer sign border
    cv.rect(23, 12, 28, 23, P["white"][6])  # bright white inner placard
    # Vertical bold crimson pixel kanji strokes for '火気厳禁' (4 compact 4x2 glyph rows)
    cv.bitmap(
        24,
        13,
        [
            "R.RR",
            ".RR.",
            "....",
            "RRRR",
            "R..R",
            "....",
            "RRRR",
            ".RR.",
            "....",
            "R.RR",
        ],
        {"R": P["red"][3]},
    )

    cv.save("jp-j04-hanabi-box-pile")


# ---------------------------------------------------------------------------
# 6. jp-j04-viewer-bench-fest (48x16, 3x1, Class A)
#    Portable wooden festival seating bench with paper fan & shaved-ice cup
# ---------------------------------------------------------------------------
def gen_viewer_bench_fest() -> None:
    cv = Canvas(48, 16)
    SH = P["asphalt"][1]

    # Ground contact shadow underneath bench legs & stretcher
    cv.hline(4, 45, 14, SH)
    cv.hline(6, 44, 15, SH)

    # Rear legs (shifted 2px higher & darker for unmistakable 3/4 leg depth!)
    for rx in (7, 24, 41):
        cv.rect(rx, 9, rx + 1, 12, P["wood"][1])
    # Rear under-seat stretcher rail
    cv.hline(6, 42, 11, P["wood"][1])

    # --- Class A Bench Seat Top Plane: 5px deep 3/4 twin-plank cedar seat (y=3..7) ---
    cv.rect(2, 3, 45, 7, P["cedar"][4])
    cv.hline(2, 45, 2, P["wood"][1])     # rear outline of seat
    cv.hline(3, 44, 3, P["cedar"][5])    # rear plank sunlit top
    cv.hline(3, 44, 5, P["wood"][2])     # 1px gap between the 2 long seat planks!
    cv.hline(3, 44, 6, P["cedar"][4])    # front plank top
    cv.hline(3, 44, 7, P["cedar"][6])    # 1px crisp sunlit front edge bevel!
    cv.vline(2, 3, 9, P["wood"][1])
    cv.vline(45, 3, 9, P["wood"][1])
    # Subtle wood grain & silver carriage bolt heads near left/center/right supports
    for bx in (5, 23, 42):
        cv.set(bx, 4, P["steel"][5])
        cv.set(bx, 6, P["steel"][5])
    for gx in (10, 19, 28, 38):
        cv.hline(gx, gx + 2, 4, P["cedar"][3])

    # Front vertical seat apron / fascia (2px thick: y=8..9)
    cv.hline(3, 44, 8, P["wood"][3])
    cv.hline(3, 44, 9, P["wood"][1])

    # Front sturdy wooden legs extending down to y=14
    for fx in (4, 22, 42):
        cv.rect(fx, 10, fx + 1, 14, P["cedar"][3])
        cv.vline(fx, 10, 14, P["cedar"][4])
        cv.vline(fx + 2, 10, 14, P["wood"][0])
    # Front crossbar braces on end legs
    cv.hline(5, 7, 12, P["wood"][2])
    cv.hline(41, 42, 12, P["wood"][2])

    # --- Prop 1 on Bench (Left-Center x=12..18, y=3..8): Forgotten festival paper uchiwa fan ---
    cv.rect(13, 3, 16, 6, P["white"][6])
    cv.rect(12, 4, 17, 5, P["white"][6])
    cv.set(14, 4, P["red"][3])     # red sun / goldfish motif on fan
    cv.set(15, 5, P["red"][4])
    cv.set(13, 5, P["yellow"][4])
    cv.hline(13, 16, 7, P["red"][2])  # fan lower rim casting tiny shadow
    # Slender bamboo handle sticking slightly forward over the bench's front bevel
    cv.vline(18, 5, 6, P["cedar"][6])
    cv.hline(17, 19, 5, P["darkwood"][3])

    # --- Prop 2 on Bench (Right-Center x=31..36, y=0..7): Strawberry Shaved-Ice Cup (かき氷) ---
    # Contact shadow on bench plank
    cv.hline(32, 36, 7, P["wood"][2])
    # Flared white/wave-blue paper kakigori cup (x=31..35, y=3..6)
    cv.rect(31, 3, 35, 6, P["white"][6])
    cv.hline(32, 34, 5, P["blue"][4])   # classic blue wave band on cup!
    cv.hline(32, 34, 6, P["coolwhite"][3])
    # Fluffy mound of crimson-pink strawberry shaved ice rising at y=1..3 + spoon straw!
    cv.rect(31, 2, 35, 3, P["pink"][4])
    cv.rect(32, 1, 34, 2, P["red"][4])
    cv.set(32, 1, P["pink"][5])         # snowy ice highlight
    cv.set(33, 2, P["white"][6])        # condensed milk drizzle!
    cv.set(35, 0, P["teal"][4])         # cyan spoon-straw tip sticking out at angle
    cv.set(35, 1, P["teal"][5])

    cv.save("jp-j04-viewer-bench-fest")


# ---------------------------------------------------------------------------
# 7. jp-j04-cooler-box-fest (32x32, 2x2, Class A)
#    Blue-and-white insulated cooler box beside yellow bottle crates & bags of ice
# ---------------------------------------------------------------------------
def gen_cooler_box_fest() -> None:
    cv = Canvas(32, 32)
    SH = P["asphalt"][1]

    # Ground contact shadow
    cv.rect(3, 28, 30, 30, SH)

    # --- 1. Stack of Two Iconic Yellow Plastic Bottle Crates (ビールケース, Rear-Right x=15..29, y=3..24) ---
    # Lower yellow crate front/side (y=15..24)
    cv.rect(15, 15, 29, 24, P["yellow"][3])
    cv.frame(15, 15, 29, 24, P["yellow"][0])
    for slot_x in (18, 21, 24, 27):
        cv.vline(slot_x, 17, 22, P["yellow"][1])  # vertical bottle-crate rib slots

    # Upper yellow crate (x=15..29, y=3..15, Class A 5px 3/4 open bottle-grid top + 8px ribbed front)
    cv.rect(15, 3, 29, 7, P["yellow"][4])
    cv.frame(15, 3, 29, 7, P["yellow"][1])
    cv.hline(16, 28, 3, P["yellow"][5])     # intact sunlit rear yellow rim
    cv.rect(16, 4, 28, 6, P["yellow"][0])   # dark crate interior dividers
    # Packed gleaming beer & ramune bottle caps inside crate top (strictly within y=4..6)!
    bottle_tops = [
        (17, 4, P["yellow"][5]), (20, 4, P["white"][6]),  (23, 4, P["glass"][6]), (26, 4, P["yellow"][5]),
        (18, 6, P["glass"][6]),  (21, 6, P["orange"][4]), (24, 6, P["white"][6]), (27, 6, P["orange"][4]),
    ]
    for bx, by, bc in bottle_tops:
        cv.set(bx, by, bc)
    # Upper crate front face (y=8..15)
    cv.hline(16, 28, 7, P["yellow"][5])   # bright 1px front top bevel
    cv.rect(15, 8, 29, 15, P["yellow"][4])
    cv.frame(15, 8, 29, 15, P["yellow"][1])
    cv.rect(20, 10, 24, 11, P["yellow"][1])  # hand-grip cutout hole
    for slot_x in (17, 19, 25, 27):
        cv.vline(slot_x, 10, 13, P["yellow"][2])

    # --- 2. Blue-and-White Insulated Picnic Cooler Box (Front-Left x=2..19, y=11..28, Class A) ---
    # 6px 3/4 molded white hinged lid top plane (y=11..16)
    cv.rect(2, 11, 19, 16, P["coolwhite"][5])
    cv.frame(2, 11, 19, 16, P["coolwhite"][1])
    cv.hline(3, 18, 12, P["white"][6])
    cv.hline(3, 18, 16, P["white"][6])  # crisp 1px front lid bevel!
    # Molded cup-holder rings on right half of lid + blue carry handle folded flat across center
    cv.rect(14, 13, 15, 14, P["coolwhite"][3])
    cv.rect(16, 13, 17, 14, P["coolwhite"][3])
    cv.hline(6, 12, 14, P["blue"][3])
    cv.set(6, 15, P["blue"][2])
    cv.set(12, 15, P["blue"][2])

    # Cobalt-blue insulated body front face (y=17..28)
    cv.rect(2, 17, 19, 28, P["blue"][3])
    cv.frame(2, 17, 19, 28, P["blue"][0])
    cv.hline(3, 18, 17, P["blue"][1])   # 1px lid overhang eave shadow
    cv.vline(3, 18, 27, P["blue"][4])   # left corner highlight
    cv.hline(3, 18, 26, P["blue"][2])   # lower molded rib shade
    # Front white latch clasp & side white handles
    cv.rect(9, 18, 12, 20, P["white"][6])
    cv.hline(9, 12, 20, P["coolwhite"][3])
    cv.vline(1, 19, 22, P["coolwhite"][4])
    cv.vline(20, 19, 22, P["coolwhite"][3])

    # --- 3. Two Plump Translucent Bags of Cubed Festival Ice (Front-Right x=19..30, y=19..28) ---
    for ix, iy in ((24, 18), (20, 20)):
        # Tied plastic top knot
        cv.hline(ix + 2, ix + 3, iy, P["white"][6])
        cv.set(ix + 2, iy + 1, P["red"][3])  # red bag tie tape!
        cv.set(ix + 3, iy + 1, P["red"][4])
        # Plump ice bag sack (6x7) shimmering with icy aqua & white cube facets
        cv.rect(ix, iy + 2, ix + 5, iy + 7, P["coolwhite"][4])
        cv.frame(ix, iy + 2, ix + 5, iy + 7, P["glass"][3])
        cv.set(ix + 1, iy + 3, P["white"][6])
        cv.set(ix + 2, iy + 4, P["glass"][6])
        cv.set(ix + 4, iy + 3, P["glass"][5])
        cv.set(ix + 3, iy + 6, P["white"][6])
        cv.set(ix + 1, iy + 5, P["blue"][4])  # tiny blue '氷' print accent on bag!

    cv.save("jp-j04-cooler-box-fest")


# ---------------------------------------------------------------------------
# 8. jp-j04-trash-station-fest (48x32, 3x2, Class A)
#    Cardboard-and-frame 3-bin festival recycling station overflowing neatly with cups, skewers & cans
# ---------------------------------------------------------------------------
def gen_trash_station_fest() -> None:
    cv = Canvas(48, 32)
    SH = P["asphalt"][1]

    # Ground contact shadow under all 3 bins
    cv.rect(4, 28, 45, 30, SH)

    # Individual color-coded sorting header signboards above each of the 3 bins (y=2..5)
    for hx0, hx1, hcol in ((4, 14, P["red"]), (18, 28, P["green"]), (32, 42, P["blue"])):
        cv.rect(hx0, 2, hx1, 4, P["white"][6])
        cv.hline(hx0, hx1, 2, hcol[3])
        cv.hline(hx0 + 2, hx1 - 2, 3, hcol[4])
        cv.vline(hx0 + 1, 5, 6, P["steel"][3])
        cv.vline(hx1 - 1, 5, 6, P["steel"][3])

    bins = [
        # (x0, x1, rim_ramp, kind)
        (3, 15, P["red"], "burnable"),
        (17, 29, P["green"], "pet"),
        (31, 43, P["blue"], "cans"),
    ]

    for x0, x1, rim, kind in bins:
        # --- Class A 6px deep 3/4 Open Top Rim + Folded Poly Liner Bag (y=6..11) ---
        cv.rect(x0, 6, x1, 11, rim[3])
        cv.frame(x0, 6, x1, 11, rim[1])
        cv.hline(x0 + 1, x1 - 1, 6, rim[4])
        # Dark interior mouth (y=7..10)
        cv.rect(x0 + 2, 7, x1 - 2, 10, P["kuro"][1])

        # --- Distinct Festival Trash Contents Inside Each Bin Opening! ---
        if kind == "burnable":
            # Shaved-ice cups (white/pink/cyan), yakisoba tray corner & bamboo yakitori skewers!
            cv.rect(x0 + 3, 7, x0 + 5, 9, P["white"][6])
            cv.set(x0 + 4, 7, P["pink"][4])      # strawberry syrup stain
            cv.rect(x0 + 7, 8, x0 + 9, 10, P["white"][5])
            cv.set(x0 + 8, 8, P["blue"][4])      # blue-hawaii cup
            # Skewers poking up neatly at an angle
            cv.set(x0 + 6, 6, P["cream"][5])
            cv.set(x0 + 5, 5, P["cream"][6])
            cv.set(x0 + 9, 6, P["cream"][5])
            cv.set(x0 + 10, 5, P["cedar"][5])
        elif kind == "pet":
            # Clear & aqua PET bottles + ramune bottles with white/blue caps
            for bx, by, bc in ((x0 + 3, 7, P["glass"][6]), (x0 + 6, 8, P["glass"][5]), (x0 + 9, 7, P["coolwhite"][5])):
                cv.rect(bx, by, bx + 1, by + 2, bc)
                cv.set(bx, by, P["blue"][4] if bx % 2 == 0 else P["white"][6])
        else:
            # Crushed golden beer cans, red cola cans & silver chuhai cans
            cv.rect(x0 + 3, 8, x0 + 4, 9, P["yellow"][4])
            cv.set(x0 + 3, 7, P["steel"][6])
            cv.rect(x0 + 6, 7, x0 + 7, 9, P["red"][4])
            cv.set(x0 + 7, 7, P["steel"][5])
            cv.rect(x0 + 9, 8, x0 + 10, 10, P["steel"][5])
            cv.set(x0 + 9, 8, P["white"][6])

        # Translucent white plastic trash-bag liner cuff folded over front/side rim (y=11..14)
        cv.hline(x0 + 1, x1 - 1, 11, P["white"][6])  # 1px crisp front bevel
        for lx in range(x0, x1 + 1):
            drape = 14 if (lx + x0) % 3 == 1 else 13
            for ly in range(12, drape + 1):
                cv.set(lx, ly, P["coolwhite"][5] if ly == 12 else P["coolwhite"][3])
        cv.vline(x0, 11, 13, P["coolwhite"][2])
        cv.vline(x1, 11, 13, P["coolwhite"][2])

        # --- Sturdy Corrugated Kraft Cardboard Front Box Body (y=14..28) ---
        cv.rect(x0, 14, x1, 28, P["straw"][4])
        cv.vline(x0, 14, 28, P["wood"][1])
        cv.vline(x0 + 1, 14, 27, P["straw"][5])  # sunlit left cardboard edge
        cv.vline(x1 - 1, 14, 27, P["straw"][3])
        cv.vline(x1, 14, 28, P["wood"][1])
        cv.hline(x0, x1, 28, P["wood"][1])
        cv.hline(x0 + 1, x1 - 1, 14, P["straw"][2])  # bag cuff shadow on cardboard

        # Crisp white sorting poster pasted on front of each cardboard bin (y=17..25)
        cv.rect(x0 + 3, 17, x1 - 3, 25, P["white"][6])
        cv.hline(x0 + 3, x1 - 3, 17, rim[3])
        cv.hline(x0 + 3, x1 - 3, 18, rim[4])
        # Simple readable pixel pictogram on each bin's front placard
        cx = (x0 + x1) // 2
        if kind == "burnable":
            # Cup/flame red icon
            cv.rect(cx - 1, 20, cx + 1, 23, P["red"][3])
            cv.set(cx, 19, P["orange"][4])
        elif kind == "pet":
            # Bottle green icon
            cv.rect(cx - 1, 21, cx + 1, 23, P["green"][3])
            cv.set(cx, 20, P["green"][4])
        else:
            # Twin cans blue/yellow icon
            cv.rect(cx - 2, 20, cx - 1, 23, P["blue"][3])
            cv.rect(cx + 1, 20, cx + 2, 23, P["yellow"][3])

    cv.save("jp-j04-trash-station-fest")


# ---------------------------------------------------------------------------
# 9. jp-j04-portapotty-fest (48x48, 3x3, Class A)
#    Pair of clean grey-and-blue Japanese outdoor festival portable restroom cabins
# ---------------------------------------------------------------------------
def gen_portapotty_fest() -> None:
    cv = Canvas(48, 48)
    SH = P["asphalt"][1]

    # Ground contact shadow behind & below the twin cabins
    cv.rect(4, 44, 46, 46, SH)
    cv.vline(45, 10, 45, SH)

    cabins = [
        # (x0, x1, is_female)
        (3, 22, False),  # Left unit: Men / Blue sign badge
        (25, 44, True),  # Right unit: Women / Red sign badge
    ]

    for x0, x1, is_female in cabins:
        # --- 1. Class A Deep 8px 3/4 Molded Fiberglass Skylight Roof (y=3..10) ---
        cv.rect(x0, 3, x1, 10, P["coolwhite"][4])
        cv.frame(x0, 3, x1, 10, P["steel"][2])
        cv.hline(x0 + 1, x1 - 1, 4, P["white"][6])
        # Subtle molded skylight dome channels on roof top plane
        cv.rect(x0 + 3, 5, x1 - 3, 8, P["coolwhite"][5])
        for rx in range(x0 + 5, x1 - 3, 4):
            cv.vline(rx, 5, 8, P["coolwhite"][3])
        # Small circular roof exhaust vent pipe cap on top-right of each cabin roof
        cv.rect(x1 - 5, 2, x1 - 3, 4, P["steel"][4])
        cv.hline(x1 - 5, x1 - 3, 2, P["steel"][6])
        # Crisp 1px bright front roof lip (y=10) + 1px dark eave shadow (y=11)
        cv.hline(x0 + 1, x1 - 1, 10, P["white"][6])
        cv.hline(x0, x1, 11, P["blue"][0])

        # --- 2. Clean Cobalt-Blue Upper Header Fascia Band (y=12..14) ---
        cv.rect(x0, 12, x1, 14, P["blue"][3])
        cv.hline(x0 + 1, x1 - 1, 12, P["blue"][4])
        cv.vline(x0, 12, 14, P["blue"][1])
        cv.vline(x1, 12, 14, P["blue"][1])

        # --- 3. Orthographic Vertical Cabin Front Body & Inset Door (y=15..41) ---
        cv.rect(x0, 15, x1, 41, P["coolwhite"][3])
        cv.vline(x0, 15, 41, P["steel"][1])
        cv.vline(x0 + 1, 15, 40, P["coolwhite"][4])  # left molded pilaster highlight
        cv.vline(x1 - 1, 15, 40, P["coolwhite"][2])  # right molded pilaster shade
        cv.vline(x1, 15, 41, P["steel"][1])

        # Inset door frame (x0+3 .. x1-3, y=16..40)
        dx0, dx1 = x0 + 3, x1 - 3
        cv.frame(dx0, 16, dx1, 40, P["steel"][2])
        cv.rect(dx0 + 1, 17, dx1 - 1, 39, P["coolwhite"][4])

        # Upper ventilation louver slots on door (y=18..20)
        for ly in (18, 20):
            cv.hline(dx0 + 3, dx1 - 3, ly, P["steel"][3])

        # Crisp Blue / Red Restroom Sign Badge (center of door y=22..27)
        bx0 = (dx0 + dx1) // 2 - 2
        badge_c = P["red"][3] if is_female else P["blue"][3]
        badge_hi = P["red"][4] if is_female else P["blue"][4]
        cv.rect(bx0, 22, bx0 + 4, 27, badge_c)
        cv.hline(bx0, bx0 + 4, 22, badge_hi)
        # Tiny unmistakable 3x4 white person glyph inside badge
        cv.set(bx0 + 2, 23, P["white"][6])  # head
        if is_female:
            cv.hline(bx0 + 1, bx0 + 3, 25, P["white"][6])  # skirt silhouette
            cv.set(bx0 + 2, 24, P["white"][6])
            cv.set(bx0 + 2, 26, P["white"][6])
        else:
            cv.hline(bx0 + 1, bx0 + 3, 24, P["white"][6])  # shoulders
            cv.set(bx0 + 2, 25, P["white"][6])
            cv.set(bx0 + 2, 26, P["white"][6])

        # Door handle + Vacant/Occupied indicator latch on right side of door (y=29..31)
        cv.vline(dx1 - 2, 29, 31, P["steel"][1])
        cv.vline(dx1 - 3, 29, 31, P["steel"][5])
        # Tiny occupancy dot (left unit vacant blue, right unit occupied red for lived-in detail!)
        cv.set(dx1 - 3, 28, P["red"][4] if is_female else P["teal"][4])
        # Door hinges on left seam
        cv.set(dx0, 20, P["steel"][4])
        cv.set(dx0, 35, P["steel"][4])

        # Lower molded door recessed kick panel (y=33..38)
        cv.rect(dx0 + 2, 33, dx1 - 2, 38, P["coolwhite"][3])
        cv.hline(dx0 + 2, dx1 - 2, 33, P["coolwhite"][2])
        cv.hline(dx0 + 2, dx1 - 2, 38, P["coolwhite"][5])

        # --- 4. Dark Molded Skid Base & Anti-Slip Entry Step Sill (y=41..44) ---
        cv.rect(x0, 41, x1, 44, P["asphalt"][2])
        cv.hline(x0 + 1, x1 - 1, 41, P["steel"][4])  # 3/4 step tread top highlight
        cv.hline(x0 + 2, x1 - 2, 42, P["asphalt"][3])
        cv.hline(x0, x1, 44, P["asphalt"][0])

    # Small dark service pipe / deodorizer tank tucked neatly in the 2px gap at bottom (x=23..24, y=36..43)
    cv.rect(23, 36, 24, 43, P["steel"][2])
    cv.hline(23, 24, 36, P["steel"][4])

    cv.save("jp-j04-portapotty-fest")


# ---------------------------------------------------------------------------
# 10. jp-j04-crowd-fence-fest (48x16, 3x1, Class C)
#     Steel pipe festival crowd-control barricade with yellow '観覧席' directional cloth
# ---------------------------------------------------------------------------
def gen_crowd_fence_fest() -> None:
    cv = Canvas(48, 16)
    SH = P["asphalt"][1]

    # --- 1. Ground Contact Shadow + 3/4 Depth-Offset Pipe Saddle Feet (Left & Right) ---
    # Notice: open transparent ground between pickets & under bottom rail, with crisp shadow line!
    cv.hline(5, 44, 14, SH)
    for fx in (3, 39):
        # Rear foot (shifted up-left y=12, darker steel)
        cv.hline(fx, fx + 2, 12, P["steel"][2])
        cv.set(fx, 13, SH)
        # Diagonal pipe foot base connecting rear to front foot
        cv.set(fx + 2, 13, P["steel"][4])
        cv.set(fx + 3, 13, P["steel"][5])
        # Front foot (shifted down-right y=14..15, brighter steel + shadow)
        cv.hline(fx + 3, fx + 5, 14, P["coolwhite"][4])
        cv.hline(fx + 3, fx + 6, 15, SH)

    # --- 2. Outer Galvanized-White Steel Pipe Frame (x=4..43, y=1..12, Class C) ---
    # Top horizontal rounded pipe bar (y=1..2)
    cv.hline(5, 42, 1, P["white"][6])       # top cylinder specular highlight
    cv.hline(5, 42, 2, P["coolwhite"][3])   # lower pipe cylinder shade
    # Bottom horizontal pipe bar (y=11..12)
    cv.hline(5, 42, 11, P["coolwhite"][5])
    cv.hline(5, 42, 12, P["steel"][3])

    # Left & right vertical end posts (2px thick rounded steel pipe, rounded top corners)
    for px in (4, 42):
        cv.vline(px, 2, 13, P["coolwhite"][5])
        cv.vline(px + 1, 2, 13, P["steel"][3])
    # Crisp dark outer silhouette pixels at rounded corners (non-black steel[1])
    for cx, cy in ((4, 1), (43, 1), (4, 13), (43, 13)):
        cv.set(cx, cy, P["steel"][1])

    # Vertical inner steel picket bars on left & right open wings (transparent gaps preserved!)
    for vx in (8, 11, 36, 39):
        cv.vline(vx, 3, 10, P["coolwhite"][4])
        cv.vline(vx + 1, 3, 10, P["steel"][3])

    # --- 3. Hung Yellow Vinyl '観覧席 →' (Viewing Area) Directional Cloth Banner (x=14..33, y=2..11) ---
    # Tie loops wrapping over top steel pipe at x=15, 23, 32
    for tx in (15, 23, 32):
        cv.set(tx, 1, P["yellow"][2])
        cv.set(tx, 2, P["white"][6])

    # Vivid yellow vinyl banner sheet
    cv.rect(14, 3, 33, 10, P["yellow"][4])
    cv.hline(14, 33, 3, P["yellow"][5])    # lit top edge
    cv.hline(14, 33, 10, P["yellow"][2])   # bottom hem shade
    cv.vline(14, 3, 10, P["yellow"][2])
    cv.vline(33, 3, 10, P["yellow"][2])

    # Crisp 1x-readable pixel typography: '観 覧 席' (dark navy) + bold crimson directional arrow '→'
    cv.bitmap(
        16,
        5,
        [
            "NN.N.NN.NN....R.",
            "N.NN.NN.N.N.RRRR",
            "NN.N.NN.NNN...R.",
        ],
        {"N": P["navy"][0], "R": P["red"][3]},
    )

    cv.save("jp-j04-crowd-fence-fest")


# ---------------------------------------------------------------------------
# 4x Nearest-Neighbor QA Contact Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 312
    cell_h = 280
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
        "J04 (j04_matsuri_yatai) / Batch j04_b05 - Hanabi Fireworks, Viewing & Picnic 10x 4x QA Sheet (fable-city locked)",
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
        sy = y0 + 16 + (196 - up.height) // 2

        stage = Image.new("RGBA", up.size, (0, 0, 0, 0))
        sdraw = ImageDraw.Draw(stage)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                c_bg = (64, 70, 84, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (56, 62, 76, 255)
                sdraw.rectangle([gx, gy, gx + 15, gy + 15], fill=c_bg)
        for gx in range(0, up.width + 1, 64):
            sdraw.line([(gx, 0), (gx, up.height)], fill=(86, 96, 114, 255))
        for gy in range(0, up.height + 1, 64):
            sdraw.line([(0, gy), (up.width, gy)], fill=(86, 96, 114, 255))

        sheet.paste(stage, (sx, sy))
        sheet.alpha_composite(up, (sx, sy))
        draw.rectangle([sx - 1, sy - 1, sx + up.width, sy + up.height], outline=(130, 146, 164, 255))

        # 1x corner thumbnail in bottom-right of card
        tx = x0 + cell_w - sprite.width - 12
        ty = y0 + cell_h - sprite.height - 10
        thumb_bg = stage.resize(sprite.size, Image.Resampling.NEAREST)
        sheet.paste(thumb_bg, (tx, ty))
        sheet.alpha_composite(sprite, (tx, ty))
        draw.rectangle([tx - 1, ty - 1, tx + sprite.width, ty + sprite.height], outline=(100, 114, 128, 255))

        short_label = name.replace("jp-j04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_label}", fill=(240, 244, 248, 255), font=font)
        draw.text(
            (x0 + 12, y0 + cell_h - 26),
            f"{tw}x{th} ({tw * 16}x{th * 16}px) | Class {fcls}",
            fill=(168, 184, 196, 255),
            font=font,
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    gen_hanabi_mat_blue()
    gen_hanabi_mat_straw()
    gen_hanabi_bucket_set()
    gen_hanabi_launcher()
    gen_hanabi_box_pile()
    gen_viewer_bench_fest()
    gen_cooler_box_fest()
    gen_trash_station_fest()
    gen_portapotty_fest()
    gen_crowd_fence_fest()
    build_preview_4x()
    print(f"Generated {len(ITEMS)} sprites in {PIECES_DIR} and 4x QA sheet at {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
