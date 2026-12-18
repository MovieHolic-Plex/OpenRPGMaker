#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior/b30_sc.

Generates 6 Gold-standard 3/4 top-down RPG interior objects for `jp-city` school rooms:
  1. jp-ogv2-in-sc-staff-chair-n.png (16x16, 1x1) - Navy fabric staff swivel chair (north-facing)
  2. jp-ogv2-in-sc-staff-chair-s.png (16x16, 1x1) - Navy fabric staff swivel chair (south-facing)
  3. jp-ogv2-in-sc-sunoko.png        (16x16, 1x1) - Genkan 4-slat wooden sunoko duckboard
  4. jp-ogv2-in-sc-copy-machine.png  (16x32, 1x2) - Staff room multifunction copy machine (~1.1m)
  5. jp-ogv2-in-sc-lab-bench.png     (32x16, 2x1) - 2-bay black-top science lab bench w/ sink & crane faucet
  6. jp-ogv2-in-sc-music-stand.png   (16x32, 1x2) - Black iron tripod music stand w/ lined white sheet

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted outlines (zero #000000 pixels).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = HERE / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hexes:
            s = hx.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
CLEAR = (0, 0, 0, 0)


class Canvas:
    """Bounds-checked RGBA pixel canvas strictly restricted to fable-city colors."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def shadow(self, x: int, y: int, inner: bool = True) -> None:
        """Paint ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


def _draw_swivel_base_5leg(c: Canvas) -> None:
    """Shared 5-star office swivel caster base & grounded contact shadow (y=11..15)."""
    kuro, steel = R["kuro"], R["steel"]

    # Ground contact shadow (bottom-right biased under 5-star footprint)
    for x in range(4, 14):
        c.shadow(x, 14, inner=(5 <= x <= 12))
    for x in range(4, 14):
        if x in (4, 13):
            c.shadow(x, 15, inner=False)
        else:
            c.shadow(x, 15, inner=(x <= 11))
    c.shadow(13, 13, inner=False)

    # Central chrome pneumatic gas-lift post (x=7..8, y=11..12)
    c.set(6, 11, kuro[1]); c.set(7, 11, steel[4]); c.set(8, 11, kuro[1]); c.set(9, 11, kuro[0])
    c.set(7, 12, steel[5]); c.set(8, 12, steel[2])

    # 5-star molded spider legs + twin-wheel casters:
    # 1) Rear-left leg & caster
    c.set(5, 12, kuro[3]); c.set(4, 12, kuro[2]); c.set(3, 13, kuro[1])
    # 2) Rear-right leg & caster
    c.set(10, 12, kuro[2]); c.set(11, 12, kuro[1]); c.set(12, 13, kuro[0])
    # Central spider hub (x=7..8, y=13)
    c.set(7, 13, kuro[4]); c.set(8, 13, kuro[2])
    # 3) Front-left splay leg & twin caster
    c.set(6, 13, kuro[4]); c.set(5, 13, kuro[3]); c.set(4, 13, kuro[2])
    c.set(3, 14, kuro[2]); c.set(4, 14, kuro[0])
    # 4) Front-center leg & twin caster
    c.set(7, 14, kuro[3]); c.set(8, 14, kuro[0]); c.set(7, 15, kuro[1])
    # 5) Front-right splay leg & twin caster
    c.set(9, 13, kuro[3]); c.set(10, 13, kuro[2]); c.set(11, 13, kuro[1])
    c.set(11, 14, kuro[1]); c.set(12, 14, kuro[0])


# =============================================================================
# 1. jp-ogv2-in-sc-staff-chair-n.png (16x16, 1x1) - Staff Swivel Chair (North)
# =============================================================================
def gen_staff_chair_n() -> Path:
    c = Canvas(16, 16)
    navy, kuro, steel = R["navy"], R["kuro"], R["steel"]

    # Base, casters & contact shadow first
    _draw_swivel_base_5leg(c)

    # --- Plush Navy Seat Cushion Extending North Behind Backrest (y=1..6, x=3..12) ---
    # y=1: North waterfall seat edge
    for x, col in [
        (4, navy[2]), (5, navy[3]), (6, navy[3]), (7, navy[3]),
        (8, navy[2]), (9, navy[2]), (10, navy[1]), (11, navy[1]),
    ]:
        c.set(x, 1, col)

    # y=2: Sunlit 3/4 seat cushion front-north top
    row2 = [navy[1], navy[5], navy[5], navy[4], navy[4], navy[4], navy[3], navy[3], navy[2], navy[0]]
    for dx, col in enumerate(row2):
        c.set(3 + dx, 2, col)

    # y=3: Contoured thigh cushion + molded armrest tips (x=2, 13)
    row3 = [
        kuro[3], navy[2], navy[4], navy[5], navy[4], navy[3],
        navy[3], navy[4], navy[3], navy[2], navy[0], kuro[2],
    ]
    for dx, col in enumerate(row3):
        c.set(2 + dx, 3, col)

    # y=4: Seat flanks + armrests (x=2, 13) + sunlit navy crest of backrest (x=5..10)
    row4 = [
        kuro[4], navy[3], navy[2], navy[5], navy[5], navy[4],
        navy[4], navy[3], navy[2], navy[1], navy[1], kuro[2],
    ]
    for dx, col in enumerate(row4):
        c.set(2 + dx, 4, col)

    # y=5: Armrests + seat rear corners + upper navy fabric wrap of backrest (x=4..11)
    row5 = [
        kuro[3], navy[2], navy[2], navy[4], navy[3], navy[3],
        navy[2], navy[2], navy[1], navy[0], navy[0], kuro[1],
    ]
    for dx, col in enumerate(row5):
        c.set(2 + dx, 5, col)

    # y=6..10: Backrest Rear Molded Shell ("등받이 뒤판이 남쪽") + J-bar Spine (x=7..8)
    # Navy fabric piping visible at outer edges (x=4, 11), dark ergonomic shell inside (x=5..10)
    c.set(2, 6, kuro[2]); c.set(3, 6, kuro[1]); c.set(12, 6, kuro[0]); c.set(13, 6, kuro[0])
    c.set(3, 7, kuro[1]); c.set(12, 7, kuro[0])

    shell_rows = [
        (6, [navy[1], kuro[3], kuro[2], kuro[4], kuro[2], kuro[1], kuro[1], navy[0]]),
        (7, [navy[1], kuro[3], kuro[2], kuro[4], kuro[2], kuro[1], kuro[1], navy[0]]),
        (8, [navy[1], kuro[2], kuro[2], steel[4], kuro[1], kuro[1], kuro[0], kuro[0]]),
        (9, [kuro[1], kuro[2], kuro[1], kuro[3], kuro[2], kuro[1], kuro[0], kuro[0]]),
    ]
    for y, cols in shell_rows:
        for dx, col in enumerate(cols):
            c.set(4 + dx, y, col)

    # y=10: Lower rounded rim of backrest shell + central J-bar spine connecting down
    for dx, col in enumerate([kuro[1], kuro[0], kuro[3], kuro[1], kuro[0], kuro[0]]):
        c.set(5 + dx, 10, col)

    return c.save("jp-ogv2-in-sc-staff-chair-n.png")


# =============================================================================
# 2. jp-ogv2-in-sc-staff-chair-s.png (16x16, 1x1) - Staff Swivel Chair (South)
# =============================================================================
def gen_staff_chair_s() -> Path:
    c = Canvas(16, 16)
    navy, kuro = R["navy"], R["kuro"]

    # Base, casters & contact shadow first
    _draw_swivel_base_5leg(c)

    # --- North Ergonomic Navy Fabric Backrest Facing Viewer (y=1..6, x=4..11) ---
    # y=1: Molded dark top rim of backrest
    for dx, col in enumerate([kuro[2], kuro[3], kuro[2], kuro[2], kuro[1], kuro[1]]):
        c.set(5 + dx, 1, col)

    # y=2: Sunlit top navy fabric welt
    for dx, col in enumerate([navy[1], navy[5], navy[5], navy[4], navy[4], navy[3], navy[2], kuro[0]]):
        c.set(4 + dx, 2, col)

    # y=3..5: Plush padded front navy cloth cushion with bolster seam & lumbar contour
    back_rows = [
        (3, [navy[1], navy[5], navy[4], navy[4], navy[3], navy[3], navy[2], kuro[1]]),
        (4, [navy[1], navy[4], navy[3], navy[2], navy[3], navy[2], navy[1], kuro[0]]),
        (5, [navy[0], navy[3], navy[3], navy[2], navy[2], navy[1], navy[1], kuro[0]]),
    ]
    for y, cols in back_rows:
        for dx, col in enumerate(cols):
            c.set(4 + dx, y, col)

    # y=6: Backrest lower tuck + spine upright + top pads of loop armrests (x=2..3, 12..13)
    c.set(2, 6, kuro[4]); c.set(3, 6, kuro[3])
    for dx, col in enumerate([navy[0], kuro[1], navy[1], kuro[2], kuro[1], navy[0], kuro[0], kuro[0]]):
        c.set(4 + dx, 6, col)
    c.set(12, 6, kuro[2]); c.set(13, 6, kuro[3])

    # --- Molded Loop Armrest Uprights (x=2, 13, y=7..9) ---
    c.set(2, 7, kuro[3]); c.set(13, 7, kuro[2])
    c.set(2, 8, kuro[2]); c.set(13, 8, kuro[1])
    c.set(2, 9, kuro[1]); c.set(13, 9, kuro[0])

    # --- Wide Plush Navy Seat Cushion Facing South (y=7..10, x=3..12) ---
    seat_rows = [
        # y=7: Rear seat tucked beneath backrest with contact shadow
        (7, [navy[2], navy[3], navy[2], navy[1], navy[1], navy[1], navy[2], navy[2], navy[1], navy[0]]),
        # y=8: Contoured 3/4 seat cushion top (dual thigh bolsters + center saddle)
        (8, [navy[2], navy[4], navy[5], navy[4], navy[3], navy[3], navy[4], navy[3], navy[2], navy[0]]),
        # y=9: Sunlit rounded waterfall front cushion lip
        (9, [navy[1], navy[4], navy[5], navy[5], navy[4], navy[4], navy[3], navy[3], navy[2], navy[0]]),
        # y=10: Front vertical fabric welt & molded under-seat pan
        (10, [kuro[1], navy[2], navy[2], navy[2], navy[1], navy[1], navy[1], navy[0], navy[0], kuro[0]]),
    ]
    for y, cols in seat_rows:
        for dx, col in enumerate(cols):
            c.set(3 + dx, y, col)

    return c.save("jp-ogv2-in-sc-staff-chair-s.png")


# =============================================================================
# 3. jp-ogv2-in-sc-sunoko.png (16x16, 1x1) - Genkan Wooden Sunoko Duckboard
# =============================================================================
def gen_sunoko() -> Path:
    c = Canvas(16, 16)
    cedar, wood, dw, cream, ink = R["cedar"], R["wood"], R["darkwood"], R["cream"], R["ink"]

    # Seamless horizontal 16x16 genkan duckboard ("가로 널 네 장 사이로 어두운 틈... 가로로 이어 깐다")
    # 4 horizontal hinoki/cedar slats: y=0..2, y=4..6, y=8..10, y=12..14
    # 3 dark recessed gaps: y=3, y=7, y=11 (showing twin vertical under-battens at x=3..4 & x=11..12)
    # Row y=15: grounded flush contact shadow & under-batten front tips

    slat_specs = [
        # (y0, grain_shift, is_center_tread)
        (0, 0, False),
        (4, 3, True),
        (8, 6, True),
        (12, 2, False),
    ]

    for s_idx, (y0, shift, tread_wear) in enumerate(slat_specs):
        for x in range(16):
            # Periodic grain index with period 16 so x=0 and x=15 tile seamlessly horizontally!
            g = (x + shift) % 8

            # 1) Top bevel of plank (y0)
            if s_idx == 0:
                # Crisp material-tinted north edge of first slat
                if x in (3, 11):
                    top_col = wood[2]
                elif x in (4, 12):
                    top_col = wood[1]
                else:
                    top_col = cedar[3] if g in (0, 1, 2, 5) else cedar[2]
            else:
                # Sunlit top bevel lip catching top-left light above dark slot
                if tread_wear and 6 <= x <= 9 and g in (2, 5):
                    top_col = cedar[4]
                elif g in (1, 2, 5):
                    top_col = cedar[6]
                elif g == 7:
                    top_col = cedar[4]
                else:
                    top_col = cedar[5]
            c.set(x, y0, top_col)

            # 2) Main 3/4 plank face (y0 + 1): rich wood grain + recessed dowel pegs + center shoe-step scuff
            y_mid = y0 + 1
            if x in (3, 11):
                # Recessed wooden dowel peg over cross-batten
                mid_col = wood[3]
            elif x in (4, 12):
                # Crisp bright rim right beside peg
                mid_col = cedar[5] if not tread_wear else cedar[4]
            elif tread_wear and 5 <= x <= 10:
                # Subtle stepped tread pattern ("밟는 무늬") in middle stepping zone
                if (x + s_idx) % 3 == 0:
                    mid_col = wood[5]
                elif g in (1, 4):
                    mid_col = cedar[5]
                else:
                    mid_col = cedar[4]
            else:
                if g == 2:
                    mid_col = cream[4] if s_idx in (0, 3) else cedar[6]
                elif g in (0, 5):
                    mid_col = cedar[5]
                elif g == 6:
                    mid_col = wood[5]
                else:
                    mid_col = cedar[4]
            c.set(x, y_mid, mid_col)

            # 3) Shaded front vertical plank thickness (y0 + 2)
            y_bot = y0 + 2
            if s_idx == 3:
                # Front-most plank skirt has deeper grounded contrast
                bot_col = wood[2] if g not in (3, 7) else wood[1]
            else:
                if tread_wear and 6 <= x <= 9 and g in (1, 4):
                    bot_col = wood[2]
                else:
                    bot_col = wood[3] if g not in (3, 7) else wood[2]
            c.set(x, y_bot, bot_col)

    # 3 Dark Recessed Inter-Slat Gaps (y=3, 7, 11) with Twin Vertical Cross-Battens (x=3..4, 11..12)
    for gy in (3, 7, 11):
        for x in range(16):
            if x in (3, 11):
                c.set(x, gy, wood[2])
            elif x in (4, 12):
                c.set(x, gy, wood[1])
            elif x in (5, 13):
                # Cast shadow of cross-batten inside the gap
                c.set(x, gy, dw[0])
            else:
                c.set(x, gy, dw[0] if (x % 4 == 0) else dw[1])

    # Row y=15: Flush ground contact shadow + protruding front ends of twin cross-battens
    for x in range(16):
        if x in (3, 11):
            c.set(x, 15, wood[1])
        elif x in (4, 12):
            c.set(x, 15, dw[1])
        else:
            c.set(x, 15, ink[0])

    return c.save("jp-ogv2-in-sc-sunoko.png")


# =============================================================================
# 4. jp-ogv2-in-sc-copy-machine.png (16x32, 1x2) - Staff Room Multifunction Copier
# =============================================================================
def gen_copy_machine() -> Path:
    c = Canvas(16, 32)
    cw, white, steel, kuro = R["coolwhite"], R["white"], R["steel"], R["kuro"]
    glass, teal, grn, red, yel, org, blue = (
        R["glass"], R["teal"], R["green"], R["red"], R["yellow"], R["orange"], R["blue"]
    )

    # --- Ground Contact Shadow (bottom-right grounded footprint, y=23..31) ---
    for y in range(29, 32):
        for x in range(2, 16):
            if y == 31 and (x < 3 or x > 14):
                continue
            c.shadow(x, y, inner=(y <= 30 and x <= 14))
    for y in range(22, 30):
        c.shadow(14, y, inner=True)
        c.shadow(15, y, inner=False)

    # --- Top ADF Document Feeder & Platen Cover ("위 원고 덮개", y=6..13, x=1..13) ---
    # Height ~1.1m -> top sits cleanly at y=6 (25px tall body y=6..30)
    c.hline(2, 8, 6, steel[2])
    c.hline(9, 12, 6, steel[1])

    # Raised left ADF scanner hood (x=1..8, y=7..10) + sloped right document tray (x=9..13, y=7..10)
    for y in range(7, 11):
        c.set(1, y, steel[2] if y < 9 else steel[1])
        c.set(13, y, steel[1])
        # Left raised ADF housing
        for x in range(2, 8):
            if y == 7:
                col = white[6] if x < 6 else cw[5]
            elif x == 2:
                col = white[5]
            elif y == 10:
                col = cw[3]
            else:
                col = cw[5] if x < 5 else cw[4]
            c.set(x, y, col)
        # ADF step seam at x=8
        c.set(8, y, steel[3] if y < 9 else steel[2])
        # Sloped ADF input tray (x=9..12)
        for x in range(9, 13):
            if y in (8, 9) and x in (9, 10, 11):
                # Crisp white original sheet queued in ADF feeder
                c.set(x, y, white[6] if y == 8 else white[5])
            elif y == 7:
                c.set(x, y, cw[3])
            else:
                c.set(x, y, cw[2] if x == 12 else cw[3])

    # Full-width Platen Cover Front Lip (y=11..12, x=1..13)
    c.set(1, 11, steel[2]); c.set(13, 11, steel[1])
    for x in range(2, 13):
        c.set(x, 11, white[5] if x < 8 else cw[4])
    c.set(1, 12, steel[2]); c.set(13, 12, steel[0])
    for x in range(2, 13):
        if 5 <= x <= 8:
            c.set(x, 12, steel[3])  # recessed lid lift grip
        else:
            c.set(x, 12, cw[4] if x < 5 else cw[3])

    # Dark scanner glass gasket seam (y=13, x=1..13) + subtle cyan optical carriage glint
    c.hline(1, 13, 13, kuro[1])
    c.set(1, 13, steel[1]); c.set(13, 13, kuro[0])
    c.set(3, 13, teal[4]); c.set(4, 13, grn[4])

    # --- Front Angled Control Panel ("앞 조작판(색 점 단추)", y=14..15, x=1..13) ---
    for y in (14, 15):
        c.set(1, y, steel[2])
        c.set(13, y, kuro[0])
    # Left upper light-gray fascia + blue maker badge
    c.set(2, 14, cw[5]); c.set(3, 14, blue[4]); c.set(4, 14, blue[3]); c.set(5, 14, cw[4])
    c.set(2, 15, cw[4]); c.set(3, 15, cw[4]); c.set(4, 15, cw[3]); c.set(5, 15, cw[3])
    # Dark angled console bezel (x=6..12, y=14..15) with LCD + color dot buttons
    c.rect(6, 14, 12, 15, kuro[1])
    c.set(6, 14, steel[2])
    # Backlit LCD touch screen (x=7..8)
    c.set(7, 14, glass[6]); c.set(8, 14, glass[5])
    c.set(7, 15, glass[4]); c.set(8, 15, teal[3])
    # Color dot buttons: green Start, yellow status, red Stop, orange Clear
    c.set(10, 14, grn[4])   # bright green Start button
    c.set(12, 14, red[4])   # crisp red Stop button
    c.set(9, 15, cw[4])     # keypad dot
    c.set(10, 15, yel[4])   # yellow mode dot
    c.set(11, 15, org[4])   # orange reset dot

    # --- Recessed Center Paper Output Cavity (y=16..18, x=1..13) ---
    for y in range(16, 19):
        c.set(1, y, steel[2])
        c.set(2, y, cw[4] if y < 18 else cw[3])      # left structural column
        c.set(11, y, cw[3] if y == 16 else cw[2])    # right structural column
        c.set(12, y, cw[2])
        c.set(13, y, steel[1])
        for x in range(3, 11):
            c.set(x, y, kuro[0] if y == 16 else kuro[1])
    # Freshly printed white copy resting in output tray (x=4..9, y=17..18)
    c.hline(4, 8, 17, white[6])
    c.set(9, 17, cw[4])
    c.hline(4, 9, 18, white[4])
    c.set(3, 18, kuro[2]); c.set(10, 18, kuro[2])

    # --- Two Lower Paper Cassette Drawers ("아래 용지 서랍 두 단", y=19..28, x=1..13) ---
    drawers = [
        # (y_top, badge_col, top_bevel_l, body_l, body_m, body_r)
        (19, teal[4], white[5], cw[4], cw[3], cw[2]),
        (24, org[4], cw[5], cw[4], cw[3], cw[2]),
    ]
    for y0, badge_col, bev_col, col_l, col_m, col_r in drawers:
        # Top sunlit bevel of drawer
        c.set(1, y0, steel[2]); c.set(13, y0, steel[1])
        for x in range(2, 13):
            c.set(x, y0, bev_col if x < 8 else col_l)
        # 3 rows of molded light-gray drawer face (y0+1 .. y0+3)
        for dy in (1, 2, 3):
            y = y0 + dy
            c.set(1, y, steel[2])
            c.set(13, y, steel[1] if dy < 3 else steel[0])
            for x in range(2, 13):
                if x < 5:
                    col = col_l
                elif x < 10:
                    col = col_m
                else:
                    col = col_r
                c.set(x, y, col)
        # Paper size indicator label tag on left (A4 / B4)
        c.set(3, y0 + 2, badge_col)
        c.set(4, y0 + 2, white[6])
        # Recessed center drawer pull handle (x=6..9)
        c.hline(6, 9, y0 + 1, steel[2])
        c.hline(6, 9, y0 + 2, kuro[1])
        c.hline(6, 9, y0 + 3, white[5] if y0 == 19 else cw[5])
        # Bottom drawer shadow seam (y0 + 4)
        c.set(1, y0 + 4, steel[1]); c.set(13, y0 + 4, kuro[0])
        c.hline(2, 12, y0 + 4, steel[2] if y0 == 19 else steel[1])

    # --- Dark Recessed Steel Plinth & Heavy Twin Corner Casters (y=29..30, x=1..13) ---
    c.hline(2, 12, 29, kuro[2])
    c.set(2, 29, kuro[3]); c.set(12, 29, kuro[1])
    # Left & right caster wheels
    c.set(2, 30, kuro[1]); c.set(3, 30, kuro[0])
    c.set(11, 30, kuro[1]); c.set(12, 30, kuro[0])

    return c.save("jp-ogv2-in-sc-copy-machine.png")


# =============================================================================
# 5. jp-ogv2-in-sc-lab-bench.png (32x16, 2x1) - 2-Bay Science Lab Bench
# =============================================================================
def gen_lab_bench() -> Path:
    c = Canvas(32, 16)
    kuro, steel, asphalt = R["kuro"], R["steel"], R["asphalt"]
    cedar, wood, dw = R["cedar"], R["wood"], R["darkwood"]
    white, glass, blue, yel = R["white"], R["glass"], R["blue"], R["yellow"]

    # --- Ground Contact Shadow (bottom & right edge, y=4..15, x=2..31) ---
    for x in range(2, 31):
        c.shadow(x, 15, inner=(3 <= x <= 29))
    for y in range(4, 16):
        c.shadow(30, y, inner=(y < 15))
        if y >= 6:
            c.shadow(31, y, inner=False)

    # --- Black Chemical-Resistant Tabletop w/ Bright Raised Rim ("검은 내약품 상판(밝은 테)", y=2..9, x=1..29) ---
    # Bright metallic/light-gray perimeter curbing (y=2, y=8, x=1, x=29)
    c.set(1, 2, kuro[4]); c.set(29, 2, kuro[3])
    for x in range(2, 29):
        c.set(x, 2, steel[4] if x < 16 else kuro[5])

    for y in range(3, 8):
        c.set(1, y, steel[4] if y < 6 else kuro[5])   # sunlit left raised rim
        c.set(29, y, kuro[4] if y < 6 else kuro[3])   # right raised rim

    # Gleaming front tabletop bright rim (y=8, x=1..29) + slab front thickness (y=9, x=1..29)
    c.set(1, 8, steel[5]); c.set(29, 8, kuro[4])
    for x in range(2, 29):
        if x == 15:
            c.set(x, 8, kuro[4])  # subtle 2-bay slab joint
        elif x < 15:
            c.set(x, 8, steel[5] if x < 10 else kuro[6])
        else:
            c.set(x, 8, kuro[6] if x < 23 else kuro[5])
    c.hline(1, 29, 9, kuro[0])
    c.set(1, 9, kuro[1]); c.set(15, 9, kuro[1])

    # Interior Matte-Black Phenolic Resin Surface (x=2..28, y=3..7)
    # Left bay (x=2..14) kept clean & flat for tabletop flask placement ("왼쪽 칸에 플라스크를 올린다")
    for y in range(3, 8):
        for x in range(2, 29):
            if x == 15:
                # 2-bay expansion joint line
                c.set(x, y, kuro[0])
                continue
            d = x + y * 2
            if d < 12:
                col = kuro[3] if (x + y) % 2 == 0 else kuro[2]
            elif d < 20:
                col = kuro[2]
            elif d < 30:
                col = kuro[1]
            else:
                col = asphalt[0]
            c.set(x, y, col)

    # Compact rear-center lab gas cock valve tucked beside divider (x=13..14, y=3)
    c.set(13, 3, steel[4]); c.set(14, 3, yel[4])

    # --- Recessed Gray Stoneware Sink on Right Bay ("오른쪽에 회색 개수대", x=19..27, y=3..7) ---
    # Sink inset top/side bevels
    c.hline(19, 27, 3, steel[2])
    c.set(19, 3, kuro[2]); c.set(27, 3, kuro[1])
    for y in range(4, 7):
        c.set(19, y, steel[3])  # inner west rim
        c.set(27, y, steel[1])  # inner east rim
    c.hline(19, 27, 7, steel[5])  # sunlit south inner lip of recessed sink
    c.set(19, 7, steel[4]); c.set(27, 7, steel[3])

    # 3/4 Inner north vertical wall of sink (y=4, x=20..26) & gray basin floor (y=5..6, x=20..26)
    for x in range(20, 27):
        c.set(x, 4, steel[1] if x > 21 else steel[2])
        c.set(x, 5, steel[3] if x < 25 else steel[2])
        c.set(x, 6, steel[3] if x < 23 else steel[2])
    # Recessed drain strainer + tiny water glint beneath faucet spout
    c.set(23, 6, steel[4]); c.set(24, 6, kuro[0]); c.set(25, 6, steel[1])
    c.set(22, 5, glass[5])

    # --- Crane / Gooseneck Lab Faucet ("학 모양 수도꼭지", x=16..22, y=0..5) ---
    # Deck base & cold-water cross knob on left rim of sink (x=16..18, y=5)
    c.set(16, 5, blue[4])    # blue cold-water index cap
    c.set(17, 5, steel[5])   # chrome valve body
    c.set(18, 5, steel[3])   # base collar
    c.set(18, 6, kuro[0])    # deck contact shadow
    # Tall graceful crane-neck arch rising to y=0..1 and curving down over sink at x=22
    crane_pixels = [
        (18, 4, white[6]),
        (18, 3, steel[6]),
        (18, 2, steel[6]),
        (19, 1, white[6]),
        (20, 0, white[6]), (21, 0, steel[6]),
        (22, 1, steel[5]),
        (22, 2, steel[5]),
        (22, 3, steel[4]),  # downward nozzle tip over sink!
    ]
    for fx, fy, fcol in crane_pixels:
        c.set(fx, fy, fcol)

    # --- Front Wooden Storage Cabinetry ("앞면 나무 수납", y=10..14, x=2..29) ---
    # Deep overhang shadow under black benchtop slab (y=10)
    c.hline(2, 29, 10, dw[0])

    # 2 Cabinet Bays: Left double-door (x=2..14), Center stile (x=15), Right double-door (x=16..28)
    for y in range(11, 14):
        for x in range(2, 29):
            if x == 2:
                col = cedar[5] if y < 13 else cedar[4]
            elif x == 28:
                col = wood[1]
            elif x == 15:
                # Central structural cabinet post
                col = cedar[4] if y == 11 else wood[3]
            elif x in (8, 22):
                # Vertical door-pair center seam
                col = dw[1]
            elif y == 11:
                # Sunlit top rail of wood doors
                col = cedar[5] if x < 15 else cedar[4]
            elif y == 12:
                # Warm horizontal wood grain across door panels
                col = cedar[4] if ((x + y) % 3 != 0 and x < 22) else wood[5]
            else:
                # Shaded lower door rail (y=13)
                col = wood[3] if x < 18 else wood[2]
            c.set(x, y, col)

    # Right side cabinet edge at x=29
    c.vline(29, 10, 14, dw[0])

    # 4 Brushed-steel cabinet door pulls (paired near center seam of each bay)
    c.set(6, 12, steel[5]); c.set(10, 12, steel[5])
    c.set(20, 12, steel[5]); c.set(24, 12, steel[4])

    # Recessed dark-wood toe-kick plinth (y=14, x=2..28)
    for x in range(2, 29):
        c.set(x, 14, dw[1] if x % 4 != 0 else wood[0])

    return c.save("jp-ogv2-in-sc-lab-bench.png")


# =============================================================================
# 6. jp-ogv2-in-sc-music-stand.png (16x32, 1x2) - Black Iron Music Stand
# =============================================================================
def gen_music_stand() -> Path:
    c = Canvas(16, 32)
    kuro, steel, white, cw = R["kuro"], R["steel"], R["white"], R["coolwhite"]

    # --- Ground Contact Shadow Under 3-Prong Tripod Base (y=27..30, x=4..13) ---
    c.shadow(7, 28, inner=True); c.shadow(8, 28, inner=True); c.shadow(9, 28, inner=True)
    for x in range(4, 13):
        c.shadow(x, 29, inner=(5 <= x <= 11))
    for x in (4, 5, 7, 8, 9, 11, 12, 13):
        c.shadow(x, 30, inner=(7 <= x <= 9))

    # --- Tilted Black Iron Music Desk ("기울어진 악보 받침판", y=4..13, x=3..12) ---
    # Top sunlit metallic edge (y=4, x=3..12)
    top_edge = [kuro[3], kuro[5], kuro[4], kuro[4], kuro[4], kuro[3], kuro[3], kuro[3], kuro[2], kuro[1]]
    for dx, col in enumerate(top_edge):
        c.set(3 + dx, 4, col)

    # Matte-black enameled iron desk plate (y=5..11, x=3..12)
    for y in range(5, 12):
        c.set(3, y, kuro[3] if y < 9 else kuro[2])   # sunlit left iron rim
        c.set(4, y, kuro[2] if y < 8 else kuro[1])   # inner left black margin
        c.set(11, y, kuro[0])                        # paper drop-shadow & right margin
        c.set(12, y, kuro[0])                        # dark right iron rim

    # --- Single White Sheet Music w/ Gray Lines Only ("위에 흰 악보 한 장, 음표 없이 회색 줄", x=5..10, y=5..11) ---
    for y in range(5, 12):
        for x in range(5, 11):
            is_gray_line = (y in (6, 8, 10)) and (6 <= x <= 9)
            if is_gray_line:
                # Clean horizontal gray staff lines ONLY — strictly zero note dots!
                c.set(x, y, cw[2] if x < 9 else cw[1])
            else:
                if x + y < 14:
                    c.set(x, y, white[6])
                elif y == 11 and x >= 8:
                    c.set(x, y, white[4])
                else:
                    c.set(x, y, white[5])

    # Protruding 3/4 Lower Page-Rest Ledge (y=12..13, x=2..13)
    ledge_top = [kuro[3], kuro[5], kuro[4], kuro[4], kuro[4], kuro[4], kuro[3], kuro[3], kuro[3], kuro[2], kuro[2], kuro[1]]
    for dx, col in enumerate(ledge_top):
        c.set(2 + dx, 12, col)
    # Tiny metal page-retainer fingers rising 1px at corners of sheet
    c.set(4, 11, steel[4]); c.set(11, 11, steel[2])
    # Front vertical thickness of page ledge (y=13, x=2..13)
    for dx, col in enumerate([kuro[1], kuro[2], kuro[1], kuro[1], kuro[1], kuro[1], kuro[1], kuro[0], kuro[0], kuro[0], kuro[0], kuro[0]]):
        c.set(2 + dx, 13, col)

    # --- Slender Telescoping Black Iron Column ("가는 기둥", x=7..8, y=14..25) ---
    # Neck tilt bracket (y=14)
    c.set(7, 14, kuro[2]); c.set(8, 14, kuro[0])
    # Upper telescoping inner chrome/steel rod (y=15..18)
    for y in range(15, 19):
        c.set(7, y, steel[5] if y < 17 else steel[4])
        c.set(8, y, kuro[1])
    # Knurled height-adjustment clutch collar + thumbscrew (y=19)
    c.set(6, 19, kuro[3]); c.set(7, 19, kuro[4]); c.set(8, 19, kuro[1]); c.set(9, 19, steel[4])
    # Lower black-enameled iron tube (y=20..24)
    for y in range(20, 25):
        c.set(7, y, kuro[3])
        c.set(8, y, kuro[0])

    # --- Three-Prong Tripod Base ("세 갈래 다리", y=25..30, x=3..12) ---
    # Sliding tripod hub collar (y=25..26)
    c.set(7, 25, kuro[4]); c.set(8, 25, kuro[1])
    c.set(7, 26, kuro[3]); c.set(8, 26, kuro[1])

    # Prong 1: Front-left splay leg (x=6->3, y=26..29)
    c.set(6, 26, kuro[3])
    c.set(5, 27, kuro[4]); c.set(6, 27, kuro[1])
    c.set(4, 28, kuro[3]); c.set(5, 28, kuro[1])
    c.set(3, 29, kuro[2]); c.set(4, 29, kuro[0])  # rubber foot cap

    # Prong 2: Front-right splay leg (x=9->12, y=26..29)
    c.set(9, 26, kuro[2])
    c.set(9, 27, kuro[1]); c.set(10, 27, kuro[3])
    c.set(10, 28, kuro[1]); c.set(11, 28, kuro[2])
    c.set(11, 29, kuro[0]); c.set(12, 29, kuro[1])  # rubber foot cap

    # Prong 3: Center-forward tripod leg (x=7..8, y=27..30)
    c.set(7, 27, kuro[3]); c.set(8, 27, kuro[1])
    c.set(7, 28, kuro[4]); c.set(8, 28, kuro[1])
    c.set(7, 29, kuro[2]); c.set(8, 29, kuro[0])
    c.set(7, 30, kuro[1]); c.set(8, 30, kuro[0])  # rubber foot cap

    return c.save("jp-ogv2-in-sc-music-stand.png")


def main() -> None:
    funcs = [
        gen_staff_chair_n,
        gen_staff_chair_s,
        gen_sunoko,
        gen_copy_machine,
        gen_lab_bench,
        gen_music_stand,
    ]
    for fn in funcs:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
