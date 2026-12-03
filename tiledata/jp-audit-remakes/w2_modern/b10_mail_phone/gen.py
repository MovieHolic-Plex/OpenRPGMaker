#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for Wave 2 Batch 10 (b10_mail_phone).

Generates 6 Gold-standard 3/4 top-down 16x32 (1x2) modern Japanese street postboxes
and residential/parcel mailboxes in `pieces/`:
  1. mc-ogv2-prop-mailbox-red-a.png - Japan Post rectangular red street postbox (#13)
  2. mc-ogv2-prop-mailbox-red-b.png - Retro round cylindrical cast-iron marugata postbox (#1)
  3. mc-ogv2-prop-mailbox-red-c.png - Modern wide twin-slot urban red postbox w/ blue/white express accent
  4. mc-ogv2-prop-postbox-a.png     - Urban dark-navy enameled residential mailbox on cedar/steel post
  5. mc-ogv2-prop-postbox-b.png     - Warm vintage ochre/terracotta & wood mailbox on brick/concrete pillar
  6. mc-ogv2-prop-postbox-c.png     - Contemporary brushed-aluminum & pearl-white takuhai parcel postbox

Strictly locked to `harness/object-gen-v2/palettes/fable-city.json`, binary alpha (0/255),
and material-tinted dark outlines (zero #000000 pure black pixels).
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
        """Paint opaque ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. mc-ogv2-prop-mailbox-red-a.png (16x32, 1x2)
#    Iconic Japan-Post Red Rectangular Street Postbox (Variant A: 郵便差出箱13号)
# =============================================================================
def gen_mailbox_red_a() -> Path:
    c = Canvas(16, 32)
    red, maple, pnk = R["red"], R["maple"], R["pink"]
    steel, kuro, pav = R["steel"], R["kuro"], R["pavement"]
    white, cw, blue = R["white"], R["coolwhite"], R["blue"]
    ink = R["ink"]

    # --- Ground contact shadow (bottom-right grounded pad) ---
    for x in range(5, 14):
        c.shadow(x, 30, inner=(x <= 12))
    for x in range(6, 15):
        c.shadow(x, 31, inner=(7 <= x <= 11))
    c.shadow(12, 28, inner=True)
    c.shadow(12, 29, inner=True)
    c.shadow(13, 29, inner=False)

    # --- Base Mounting Pad & Single Cylindrical Silver/Gray Pedestal Leg (y=22..30) ---
    # Concrete/steel sidewalk anchor plate (x=4..11, y=28..30)
    c.hline(5, 10, 28, steel[4])
    c.set(5, 28, steel[5])
    c.set(10, 28, steel[2])
    for x in range(4, 12):
        if x == 4:
            c.set(x, 29, pav[2])
            c.set(x, 30, kuro[1])
        elif x == 11:
            c.set(x, 29, kuro[1])
            c.set(x, 30, kuro[0])
        else:
            c.set(x, 29, pav[5] if x < 8 else pav[3])
            c.set(x, 30, kuro[1] if x < 8 else kuro[0])
    # Anchor bolts on base flange
    c.set(5, 29, steel[6])
    c.set(10, 29, steel[3])

    # Cylindrical silver-gray steel support column (x=6..9, y=22..28)
    for y in range(22, 29):
        if y == 22:
            # Cast shadow directly beneath red box overhang
            c.set(6, y, steel[1])
            c.set(7, y, steel[2])
            c.set(8, y, steel[1])
            c.set(9, y, steel[0])
        else:
            c.set(6, y, steel[2] if y < 27 else steel[1])
            c.set(7, y, steel[6] if y < 26 else steel[5])  # crisp cylindrical highlight
            c.set(8, y, steel[4] if y < 27 else steel[3])
            c.set(9, y, steel[1] if y < 27 else steel[0])

    # --- 3/4 Top Enameled Crimson Hood (y=5..11, x=2..13 — 7px receding top plane) ---
    # Rounded back crown outline y=5
    c.hline(4, 11, 5, red[1])
    c.set(3, 5, red[2])
    c.set(10, 5, maple[1])
    c.set(11, 5, maple[0])

    # Receding glossy crimson enameled top plane y=6..10
    for y in range(6, 11):
        for x in range(2, 14):
            if y == 6 and x in (2, 13):
                continue
            if x == 2 or (y == 6 and x == 3):
                c.set(x, y, red[2])
            elif x == 13 or (y == 6 and x == 12):
                c.set(x, y, maple[0])
            else:
                # Glossy top-left enamel sheen tapering to rich crimson right
                d = (x - 3) + (y - 6)
                if d <= 2:
                    col = red[5]
                elif d <= 5:
                    col = red[4]
                elif x <= 9:
                    col = red[3]
                else:
                    col = maple[3] if y < 9 else maple[2]
                c.set(x, y, col)

    # Specular white-pink enamel gleam on top-left curve
    c.set(4, 7, pnk[5])
    c.set(5, 7, white[5])
    c.set(4, 8, red[5])
    # Subtle rain-crown center seam hint on top
    c.set(7, 6, red[3])

    # Crisp overhanging front visor lip (y=11, x=2..13)
    c.set(2, 11, red[2])
    c.hline(3, 7, 11, red[5])
    c.hline(8, 10, 11, red[4])
    c.hline(11, 12, 11, maple[3])
    c.set(13, 11, maple[0])

    # --- Dual Mail Slots Band (y=12..14, x=2..13) ---
    # Deep shadow under visor overhang y=12 + metallic slot hoods
    c.rect(2, 12, 13, 14, red[2])
    c.vline(2, 12, 14, red[1])
    c.vline(13, 12, 14, maple[0])
    c.vline(12, 12, 14, maple[1])
    # Center crimson mullion x=7
    c.vline(7, 12, 14, red[3])

    # Left slot (Standard mail: x=3..6)
    c.hline(3, 6, 12, white[5])       # bright silver/white flap trim
    c.set(6, 12, cw[3])
    c.hline(3, 6, 13, ink[0])         # deep recessed mail slot
    c.hline(3, 6, 14, red[4])         # lower slot lip catching light

    # Right slot (Express / Other mail: x=8..11)
    c.hline(8, 11, 12, blue[4])       # express blue top accent bar
    c.set(8, 12, blue[5])
    c.hline(8, 11, 13, ink[0])        # deep recessed mail slot
    c.hline(8, 11, 14, maple[3])

    # --- Front Enameled Crimson Body (y=15..22, x=2..13) ---
    for y in range(15, 22):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, red[1] if y > 18 else red[2])
            elif x == 3:
                c.set(x, y, red[4] if y < 20 else red[3])
            elif x <= 8:
                c.set(x, y, red[3] if y < 20 else red[2])
            elif x <= 11:
                c.set(x, y, maple[3] if y < 19 else red[2])
            elif x == 12:
                c.set(x, y, maple[1])
            else:
                c.set(x, y, maple[0])

    # Iconic crisp white 〒 Japan-Post emblem on front left-center (x=3..7, y=15..19)
    # Top bar y=15, 1px crimson gap y=16, lower bar y=17, stem x=5, y=18..19
    c.hline(3, 7, 15, white[6])
    c.set(7, 15, white[4])
    c.hline(3, 7, 17, white[6])
    c.set(7, 17, white[4])
    c.set(5, 18, white[6])
    c.set(5, 19, white[5])

    # White Collection Schedule Plate (集荷時刻表, x=9..11, y=16..19)
    c.rect(9, 16, 11, 19, cw[4])
    c.hline(9, 11, 16, blue[3])       # tiny blue header band
    c.set(9, 17, white[6])
    c.set(10, 17, cw[3])
    c.set(9, 18, cw[5])
    c.set(11, 18, cw[2])
    c.set(11, 19, cw[1])

    # Bottom molded skirt & underside shadow (y=21..22, x=2..13)
    c.set(2, 21, maple[1])
    c.hline(3, 11, 21, maple[2])
    c.set(3, 21, red[2])
    c.set(12, 21, maple[1])
    c.set(13, 21, maple[0])
    c.hline(3, 12, 22, maple[0])
    c.set(3, 22, maple[1])

    return c.save("mc-ogv2-prop-mailbox-red-a.png")


# =============================================================================
# 2. mc-ogv2-prop-mailbox-red-b.png (16x32, 1x2)
#    Retro Round Cylindrical Cast-Iron Pillar Postbox (Marugata Posuto / 丸型ポスト)
# =============================================================================
def gen_mailbox_red_b() -> Path:
    c = Canvas(16, 32)
    red, maple, pnk = R["red"], R["maple"], R["pink"]
    kuro, steel, ibu = R["kuro"], R["steel"], R["ibushi"]
    white, yel, ink = R["white"], R["yellow"], R["ink"]

    # --- Rounded Ground Contact Shadow (bottom-right) ---
    for x in range(4, 14):
        c.shadow(x, 30, inner=(x <= 12))
    for x in range(5, 15):
        c.shadow(x, 31, inner=(6 <= x <= 11))
    c.shadow(13, 28, inner=True)
    c.shadow(13, 29, inner=True)
    c.shadow(14, 29, inner=False)

    # --- Black/Slate Cast-Iron Fluted Pedestal (根巻, y=23..30, x=2..13) ---
    # Stepped round cast-iron foot (y=29..30, x=2..13)
    c.set(2, 29, kuro[2])
    c.hline(3, 6, 29, kuro[5])        # 3/4 top-left bevel highlight on iron foot
    c.hline(7, 9, 29, kuro[3])
    c.hline(10, 12, 29, kuro[2])
    c.set(13, 29, kuro[0])

    c.set(3, 30, kuro[1])
    c.hline(4, 11, 30, kuro[0])
    c.set(4, 30, kuro[1])
    c.set(12, 30, kuro[0])

    # Cast-iron upper collar (y=24..25, x=3..12) & fluted vertical ribs (y=26..28, x=3..12)
    for x in range(3, 13):
        if x == 3:
            c.set(x, 24, kuro[2])
            c.set(x, 25, kuro[3])
        elif x <= 6:
            c.set(x, 24, steel[4] if x == 5 else kuro[4])
            c.set(x, 25, kuro[3])
        elif x <= 9:
            c.set(x, 24, kuro[3])
            c.set(x, 25, kuro[2])
        elif x <= 11:
            c.set(x, 24, kuro[1])
            c.set(x, 25, kuro[1])
        else:
            c.set(x, 24, kuro[0])
            c.set(x, 25, kuro[0])

    # Fluted pedestal body y=26..28 (alternating lit cast-iron ribs & recessed flutes)
    for y in range(26, 29):
        c.set(3, y, kuro[2])
        c.set(4, y, kuro[4])          # lit rib 1
        c.set(5, y, kuro[1])          # flute 1
        c.set(6, y, steel[4] if y < 28 else kuro[4])  # bright rib 2
        c.set(7, y, kuro[1])          # flute 2
        c.set(8, y, kuro[3])          # mid rib 3
        c.set(9, y, kuro[0])          # flute 3
        c.set(10, y, kuro[2])         # shaded rib 4
        c.set(11, y, kuro[0])         # flute 4
        c.set(12, y, kuro[0])

    # --- 3/4 Domed Crimson Cast-Iron Cap & Projecting Torus Brim (y=5..11) ---
    # Rounded top crown & central finial boss y=5, x=5..10
    c.set(5, 5, red[2])
    c.set(6, 5, red[4])
    c.set(7, 5, red[5])
    c.set(8, 5, red[3])
    c.set(9, 5, maple[2])
    c.set(10, 5, maple[1])

    # Spherical 3/4 dome y=6..8, x=3..12
    dome_rows = [
        # y=6 (x=4..11)
        (6, 4, [red[2], red[5], pnk[5], red[5], red[4], red[3], maple[2], maple[0]]),
        # y=7 (x=3..12)
        (7, 3, [red[2], red[4], pnk[5], red[5], red[4], red[3], red[2], maple[2], maple[1], maple[0]]),
        # y=8 (x=3..12)
        (8, 3, [red[2], red[4], red[5], red[4], red[3], red[3], red[2], maple[2], maple[1], maple[0]]),
    ]
    for dy, x_start, cols in dome_rows:
        for i, col in enumerate(cols):
            c.set(x_start + i, dy, col)

    # Projecting round torus brim / collar (y=9..10, x=2..13 — signature marugata silhouette!)
    brim_top = [red[2], red[4], red[5], red[5], red[4], red[4], red[3], red[2], maple[2], maple[1], maple[1], maple[0]]
    brim_bot = [maple[1], red[2], red[3], red[3], red[2], red[2], maple[2], maple[1], maple[1], maple[0], maple[0], maple[0]]
    for i in range(12):
        c.set(2 + i, 9, brim_top[i])
        c.set(2 + i, 10, brim_bot[i])

    # --- Cylindrical Cast-Iron Red Body (y=11..23, x=3..12) ---
    cyl_shade = [
        red[1],     # x=3 left dark-red contour
        red[3],     # x=4 left lit curve
        red[4],     # x=5 cylindrical highlight
        red[4],     # x=6 lit front-left
        red[3],     # x=7 front center
        red[2],     # x=8 front-right
        maple[3],   # x=9 right curve
        maple[2],   # x=10 shaded right
        maple[1],   # x=11 core shadow
        maple[0],   # x=12 right dark-crimson contour
    ]
    for y in range(11, 24):
        for i, col in enumerate(cyl_shade):
            # Shadow ring directly beneath torus brim at y=11
            if y == 11:
                c.set(3 + i, y, maple[1] if 1 <= i <= 5 else maple[0])
            else:
                c.set(3 + i, y, col)

    # Extra vertical specular sheen along x=5
    for y in (15, 16, 17, 19, 20):
        c.set(5, y, red[5])

    # Curved protruding rain hood visor over single mail slot (x=4..11, y=12..14)
    c.set(4, 12, red[4])
    c.hline(5, 8, 12, red[5])         # bright curved arch of rain visor
    c.hline(9, 10, 12, red[3])
    c.set(11, 12, maple[2])
    # Protruding side cheeks of slot hood at y=13
    c.set(4, 13, red[4])
    c.hline(5, 9, 13, ink[0])         # deep single mail slot opening
    c.set(10, 13, maple[0])
    c.set(11, 13, maple[1])
    # Rounded bottom lip of mail slot frame y=14
    c.hline(5, 8, 14, red[4])
    c.set(5, 14, red[5])
    c.hline(9, 10, 14, red[2])

    # Embossed cast-iron 〒 mark & collection door relief (y=16..22)
    c.hline(6, 9, 16, white[5])
    c.set(9, 16, pnk[4])
    c.hline(6, 9, 18, white[5])
    c.set(9, 18, pnk[4])
    c.set(7, 19, white[5])
    c.set(8, 19, maple[1])            # subtle cast relief shadow

    # Curved collection door seam & tiny brass keyhole (y=20..22)
    c.hline(5, 9, 20, maple[1])
    c.vline(5, 20, 22, red[2])
    c.vline(10, 20, 22, maple[0])
    c.set(9, 21, yel[4])              # brass lock keyhole

    # Lower molded crimson waist torus ring at y=23 (x=3..12)
    c.set(3, 23, maple[1])
    c.set(4, 23, red[3])
    c.hline(5, 6, 23, red[4])
    c.hline(7, 8, 23, red[2])
    c.hline(9, 11, 23, maple[1])
    c.set(12, 23, maple[0])

    return c.save("mc-ogv2-prop-mailbox-red-b.png")


# =============================================================================
# 3. mc-ogv2-prop-mailbox-red-c.png (16x32, 1x2)
#    Modern Wide Twin-Slot Urban Red Postbox w/ Express Blue/White Accent & Slate Base
# =============================================================================
def gen_mailbox_red_c() -> Path:
    c = Canvas(16, 32)
    red, maple, aka, pnk = R["red"], R["maple"], R["aka"], R["pink"]
    kuro, steel, asp, con = R["kuro"], R["steel"], R["asphalt"], R["concrete"]
    white, cw, blue, navy = R["white"], R["coolwhite"], R["blue"], R["navy"]
    ink = R["ink"]

    # --- Wide Ground Contact Shadow (bottom-right) ---
    for x in range(3, 15):
        c.shadow(x, 30, inner=(x <= 13))
    for x in range(4, 16):
        c.shadow(x, 31, inner=(5 <= x <= 13))
    c.shadow(14, 28, inner=True)
    c.shadow(14, 29, inner=True)
    c.shadow(15, 29, inner=False)

    # --- Sturdy Wide Dark-Slate Architectural Base Plinth (y=24..30, x=2..13) ---
    c.hline(2, 13, 24, kuro[0])       # recessed shadow reveal under twin cabinet
    for y in range(25, 30):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, kuro[2])
            elif x == 13:
                c.set(x, y, kuro[0])
            elif y == 25:
                c.set(x, y, kuro[4] if x < 8 else kuro[3])
            elif y == 29:
                c.set(x, y, asp[4] if x < 8 else asp[2])
            else:
                # Subtle twin pedestal panel recess
                if x in (4, 5, 6):
                    c.set(x, y, kuro[2] if y == 26 else kuro[3])
                elif x in (9, 10, 11):
                    c.set(x, y, kuro[1] if y == 26 else kuro[2])
                else:
                    c.set(x, y, kuro[3] if x < 8 else kuro[2])
    # Grounded slate base rim & stainless anchor bolts
    c.hline(2, 13, 30, kuro[0])
    c.set(2, 30, kuro[1])
    c.set(3, 29, steel[5])
    c.set(12, 29, steel[3])

    # --- Clean Chamfered 3/4 Metal Hood (y=6..11, x=1..14 — 6px receding top) ---
    # Back chamfered edge y=6, x=2..13
    c.hline(2, 13, 6, red[1])
    c.set(2, 6, red[2])
    c.set(12, 6, maple[1])
    c.set(13, 6, maple[0])

    # Receding chamfered metallic crimson top surface y=7..10, x=1..14
    for y in range(7, 11):
        for x in range(1, 15):
            if x == 1:
                c.set(x, y, red[2])
            elif x == 14:
                c.set(x, y, maple[0])
            elif x == 7:
                # Crisp twin-unit center seam along the hood
                c.set(x, y, red[2] if y < 10 else red[3])
            else:
                d = (x - 2) + (y - 7)
                if d <= 2:
                    col = aka[6] if d == 0 else red[5]
                elif d <= 5:
                    col = red[4]
                elif x < 11:
                    col = red[3]
                else:
                    col = maple[3] if y < 9 else maple[2]
                c.set(x, y, col)

    # Crisp chamfered front hood bezel y=11, x=1..14
    c.set(1, 11, red[2])
    c.hline(2, 6, 11, red[5])
    c.set(3, 11, pnk[5])              # crisp metallic corner highlight
    c.set(7, 11, red[3])
    c.hline(8, 12, 11, red[4])
    c.set(13, 11, maple[2])
    c.set(14, 11, maple[0])

    # --- Twin Wide Mail Slots w/ Standard White & Express Blue/White Trim (y=12..14) ---
    c.rect(1, 12, 14, 14, red[2])
    c.vline(1, 12, 14, red[1])
    c.vline(7, 12, 14, maple[2])      # center divider mullion
    c.vline(13, 12, 14, maple[1])     # 3/4 side cheek
    c.vline(14, 12, 14, maple[0])

    # Left wide chute (Standard letters & postcards: x=2..6)
    c.hline(2, 6, 12, white[6])
    c.set(6, 12, cw[4])
    c.hline(2, 6, 13, ink[0])
    c.hline(2, 6, 14, red[4])

    # Right wide chute (Express / Large mail: x=8..12 — signature blue & white trim)
    c.hline(8, 12, 12, blue[4])
    c.set(8, 12, blue[5])
    c.set(9, 12, white[6])
    c.hline(8, 12, 13, ink[0])
    c.hline(8, 12, 14, maple[3])

    # --- Wide Twin-Door Front Body & Side Express-Mail Blue/White Label (y=15..23, x=1..14) ---
    for y in range(15, 24):
        for x in range(1, 15):
            if x == 1:
                c.set(x, y, red[1])
            elif x == 2:
                c.set(x, y, red[4] if y < 22 else red[3])
            elif x <= 6:
                c.set(x, y, red[3] if y < 22 else red[2])
            elif x == 7:
                c.set(x, y, maple[1])  # twin door seam
            elif x <= 11:
                c.set(x, y, red[2] if y < 21 else maple[2])
            elif x == 12:
                c.set(x, y, maple[2] if y < 21 else maple[1])
            elif x == 13:
                c.set(x, y, maple[1])
            else:
                c.set(x, y, maple[0])

    # Left bay: crisp white 〒 mark (x=3..5, y=16..19) + white collection bar (y=21)
    c.hline(3, 5, 16, white[6])
    c.hline(3, 5, 18, white[6])
    c.set(4, 19, white[5])
    c.hline(3, 5, 21, cw[4])
    c.set(3, 21, white[6])

    # Right bay & side wrap: prominent Express-Mail (速達/大型) Blue & White accent plaque!
    # Plaque at x=9..12, y=16..20 + side wrap accent on x=13, y=16..19
    c.rect(9, 16, 12, 20, white[5])
    c.hline(9, 12, 16, blue[4])       # royal-blue express header
    c.set(9, 16, blue[5])
    c.hline(9, 12, 17, blue[3])
    c.set(10, 17, white[6])           # crisp white express glyph pixel
    c.set(11, 18, blue[4])            # blue text line inside white card
    c.set(9, 19, cw[3])
    c.set(12, 19, cw[2])
    c.hline(9, 12, 20, cw[2])
    # Side wrap blue/white express stripe on 3/4 side bevel x=13
    c.set(13, 16, navy[2])
    c.set(13, 17, blue[2])
    c.set(13, 18, cw[2])
    c.set(13, 19, cw[1])

    # Stainless steel door latch on center-right (x=8, y=19..20)
    c.set(8, 19, steel[6])
    c.set(8, 20, steel[3])

    # Bottom crimson cabinet skirt y=23
    c.set(1, 23, maple[1])
    c.hline(2, 12, 23, maple[1])
    c.set(2, 23, red[2])
    c.set(13, 23, maple[0])
    c.set(14, 23, maple[0])

    return c.save("mc-ogv2-prop-mailbox-red-c.png")


# =============================================================================
# 4. mc-ogv2-prop-postbox-a.png (16x32, 1x2)
#    Urban Residential Freestanding Postbox (Dark Navy/Slate Steel on Timber/Metal Post,
#    Angled Rain-Roof Top, Brass Nameplate & Newspaper Cubby)
# =============================================================================
def gen_postbox_a() -> Path:
    c = Canvas(16, 32)
    navy, kaw, kuro = R["navy"], R["kawara"], R["kuro"]
    steel, con, pav = R["steel"], R["concrete"], R["pavement"]
    wood, cedar = R["wood"], R["cedar"]
    yel, org, cream, white, blue, ink = (
        R["yellow"], R["orange"], R["cream"], R["white"], R["blue"], R["ink"]
    )

    # --- Ground Contact Shadow (bottom-right) ---
    for x in range(5, 13):
        c.shadow(x, 30, inner=(x <= 11))
    for x in range(6, 14):
        c.shadow(x, 31, inner=(7 <= x <= 11))
    c.shadow(12, 29, inner=True)
    c.shadow(13, 29, inner=False)

    # --- Garden Concrete Footing & Slim Cedar-Timber + Dark-Steel Post (y=20..30) ---
    # Neat chamfered concrete base block (x=4..11, y=28..30)
    c.hline(5, 10, 28, con[5])
    c.set(5, 28, con[6])
    c.set(10, 28, con[3])
    for x in range(4, 12):
        if x == 4:
            c.set(x, 29, con[3])
            c.set(x, 30, pav[1])
        elif x == 11:
            c.set(x, 29, pav[1])
            c.set(x, 30, pav[0])
        else:
            c.set(x, 29, con[4] if x < 8 else con[2])
            c.set(x, 30, pav[1] if x < 8 else pav[0])

    # Slim modern gatepost (機能門柱): matte dark-steel rails framing warm cedar timber slat (x=5..9, y=20..28)
    for y in range(20, 29):
        if y == 20:
            # Cast shadow beneath mailbox body
            c.set(5, y, kuro[1])
            c.set(6, y, wood[2])
            c.set(7, y, wood[1])
            c.set(8, y, kuro[0])
            c.set(9, y, kuro[0])
        else:
            c.set(5, y, kuro[3] if y < 27 else kuro[2])   # left matte steel upright
            c.set(6, y, cedar[5] if (y % 3 != 0) else cedar[4])  # sunlit warm cedar slat
            c.set(7, y, cedar[3] if y < 26 else wood[3])  # shaded cedar grain
            c.set(8, y, kuro[2] if y < 26 else kuro[1])   # right steel upright
            c.set(9, y, kuro[0])                          # dark steel right edge

    # --- 3/4 Angled Overhanging Rain-Roof Top (y=6..11, x=2..13 — 6px sloped top) ---
    # Back ridge y=6, x=3..12
    c.hline(3, 12, 6, navy[1])
    c.set(3, 6, kaw[3])
    c.set(12, 6, navy[0])

    # Sloped dark-navy / slate enameled roof plane y=7..10, x=2..13
    for y in range(7, 11):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, kaw[2] if y > 8 else kaw[3])
            elif x == 13:
                c.set(x, y, navy[0])
            else:
                d = (x - 3) + (y - 7)
                if d <= 2:
                    col = kaw[6] if d == 0 else navy[5]
                elif d <= 5:
                    col = navy[4]
                elif x <= 9:
                    col = navy[3]
                else:
                    col = navy[2] if y < 9 else navy[1]
                c.set(x, y, col)

    # Overhanging front rain-eave lip y=11, x=2..13
    c.set(2, 11, navy[2])
    c.hline(3, 7, 11, kaw[6])
    c.hline(8, 10, 11, navy[4])
    c.hline(11, 12, 11, navy[2])
    c.set(13, 11, navy[0])

    # --- Dark-Navy Enameled Steel Mailbox Body (y=12..19, x=3..12) ---
    for y in range(12, 20):
        for x in range(3, 13):
            if y == 12:
                c.set(x, y, navy[0])  # crisp eave shadow
            elif x == 3:
                c.set(x, y, navy[3] if y < 18 else navy[2])
            elif x == 12:
                c.set(x, y, navy[0])
            elif x == 11:
                c.set(x, y, navy[1])
            else:
                c.set(x, y, navy[2] if x < 8 else navy[1])

    # Brushed stainless mail flap (x=4..10, y=13) + slot shadow
    c.hline(4, 10, 13, steel[5])
    c.set(4, 13, white[6])
    c.set(5, 13, steel[6])
    c.set(10, 13, steel[3])

    # Gleaming Brass Nameplate (表札, x=5..9, y=15)
    c.set(5, 15, yel[5])
    c.set(6, 15, yel[4])
    c.set(7, 15, yel[4])
    c.set(8, 15, yel[3])
    c.set(9, 15, org[2])

    # Open Newspaper Cubby (新聞受け, y=17..19, x=4..10) with rolled morning paper!
    c.rect(4, 17, 10, 18, ink[0])     # deep open cubby cavity
    # Rolled newspaper sticking out on left-center of cubby (x=4..8, y=17..18)
    c.set(4, 17, white[6])
    c.set(5, 17, cream[6])
    c.set(6, 17, blue[4])             # newspaper headline band hint!
    c.set(7, 17, cream[5])
    c.set(4, 18, cream[5])
    c.set(5, 18, cream[4])
    c.set(6, 18, cream[4])
    c.set(7, 18, cream[2])

    # Bottom navy steel tray lip y=19, x=3..12
    c.set(3, 19, navy[2])
    c.hline(4, 9, 19, kaw[4])
    c.hline(10, 11, 19, navy[1])
    c.set(12, 19, navy[0])

    return c.save("mc-ogv2-prop-postbox-a.png")


# =============================================================================
# 5. mc-ogv2-prop-postbox-b.png (16x32, 1x2)
#    Warm Vintage Brick-and-Wood Residential Postbox (Warm Ochre/Terracotta Box,
#    Slanted Dark Roof Cap, Silver Mail Flap & Brick/Concrete Base)
# =============================================================================
def gen_postbox_b() -> Path:
    c = Canvas(16, 32)
    rt, org, brk, cha = R["rooftile"], R["orange"], R["brick"], R["cha"]
    wood, cedar, dw = R["wood"], R["cedar"], R["darkwood"]
    kuro, steel, con, stone, pav = R["kuro"], R["steel"], R["concrete"], R["stone"], R["pavement"]
    cream, white, yel = R["cream"], R["white"], R["yellow"]

    # --- Ground Contact Shadow (bottom-right) ---
    for x in range(4, 14):
        c.shadow(x, 30, inner=(x <= 12))
    for x in range(5, 15):
        c.shadow(x, 31, inner=(6 <= x <= 12))
    c.shadow(13, 28, inner=True)
    c.shadow(13, 29, inner=True)
    c.shadow(14, 29, inner=False)

    # --- Concrete Base Plinth (y=28..30, x=3..12) ---
    c.set(3, 28, con[4])
    c.hline(4, 8, 28, con[6])         # 3/4 sunlit concrete ledge
    c.hline(9, 11, 28, con[4])
    c.set(12, 28, con[2])
    for x in range(3, 13):
        if x == 3:
            c.set(x, 29, con[3])
            c.set(x, 30, pav[1])
        elif x == 12:
            c.set(x, 29, pav[1])
            c.set(x, 30, pav[0])
        else:
            c.set(x, 29, con[4] if x < 8 else con[2])
            c.set(x, 30, pav[1] if x < 8 else pav[0])

    # --- Warm Vintage Kiln-Brick Masonry Pillar (y=21..27, x=4..11) ---
    for y in range(21, 28):
        for x in range(4, 12):
            if x == 4:
                c.set(x, y, brk[2])
            elif x == 11:
                c.set(x, y, brk[0])
            elif y == 21:
                # Shadow directly under timber sill
                c.set(x, y, brk[1] if x < 9 else brk[0])
            elif y in (23, 25):
                # Warm pale mortar course lines with staggered vertical joints
                c.set(x, y, cream[3] if x < 9 else stone[3])
            else:
                # Brick courses (row 22, 24, 26, 27) with staggered mortar joints
                course = 0 if y == 22 else (1 if y == 24 else 2)
                joint_x = 7 if (course % 2 == 0) else 9
                if x == joint_x and y != 27:
                    c.set(x, y, stone[4] if x < 8 else stone[2])
                elif x <= 6:
                    c.set(x, y, brk[6] if (x == 5 and course == 1) else brk[5])
                elif x <= 8:
                    c.set(x, y, brk[4] if course != 2 else rt[4])
                else:
                    c.set(x, y, brk[3] if x == 9 else brk[2])

    # --- Slanted Dark Bronze-Slate Roof Cap (y=5..11, x=2..13 — 7px pitched roof) ---
    # Ridge cap y=5, x=3..12
    c.hline(3, 12, 5, dw[1])
    c.set(3, 5, cha[2])
    c.hline(4, 8, 6, cha[4])          # warm bronze ridge glint
    c.hline(9, 11, 6, cha[2])
    c.set(2, 6, dw[2])
    c.set(3, 6, cha[5])
    c.set(12, 6, dw[1])
    c.set(13, 6, dw[0])

    # Slanted dark slate-bronze roof courses y=7..10, x=2..13
    for y in range(7, 11):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, dw[2])
            elif x == 13:
                c.set(x, y, dw[0])
            else:
                seam = (x in (5, 9))
                if seam:
                    c.set(x, y, kuro[1] if x == 9 else kuro[2])
                elif x + y <= 12:
                    c.set(x, y, kuro[5] if y == 7 else kuro[4])
                elif x <= 9:
                    c.set(x, y, kuro[3] if y < 10 else kuro[2])
                else:
                    c.set(x, y, kuro[2] if y < 9 else kuro[1])

    # Crisp overhanging dark roof eave y=11, x=2..13
    c.set(2, 11, dw[2])
    c.hline(3, 7, 11, cha[5])         # warm copper-bronze front eave trim!
    c.hline(8, 11, 11, cha[3])
    c.set(12, 11, dw[2])
    c.set(13, 11, dw[0])

    # --- Warm Ochre / Terracotta & Timber Mailbox Box (y=12..20, x=3..12) ---
    for y in range(12, 20):
        for x in range(3, 13):
            if y == 12:
                c.set(x, y, dw[1] if x < 12 else dw[0])
            elif x == 3:
                # Left warm seasoned timber stile
                c.set(x, y, cedar[4] if y < 18 else wood[4])
            elif x == 12:
                c.set(x, y, wood[0])
            elif x == 11:
                # Right shaded timber/terracotta corner stile
                c.set(x, y, wood[2])
            else:
                # Rich warm ochre-terracotta front panel (x=4..10)
                if x <= 6 and y <= 16:
                    c.set(x, y, org[4])
                elif x <= 8:
                    c.set(x, y, rt[5] if y < 16 else org[3])
                else:
                    c.set(x, y, rt[4] if y < 17 else rt[3])

    # Crisp Brushed Silver Mail Flap (x=4..10, y=13..14)
    c.hline(4, 10, 13, steel[5])
    c.set(4, 13, white[6])
    c.set(5, 13, steel[6])
    c.set(10, 13, steel[3])
    c.hline(4, 10, 14, dw[1])         # dark shadow line directly below silver flap
    c.set(4, 14, org[4])

    # Cream/brass vintage envelope plaque on front (x=5..9, y=16..18) + brass latch
    c.rect(5, 16, 8, 18, cream[5])
    c.set(5, 16, white[6])
    c.set(6, 17, org[3])              # envelope V-flap pixel detail!
    c.set(7, 17, org[3])
    c.set(8, 18, cream[3])
    c.set(10, 17, yel[5])             # warm brass turn-knob

    # Protruding warm timber molding sill at y=20, x=2..13
    c.set(2, 20, wood[3])
    c.hline(3, 7, 20, cedar[6])
    c.hline(8, 10, 20, cedar[4])
    c.hline(11, 12, 20, wood[2])
    c.set(13, 20, wood[0])

    return c.save("mc-ogv2-prop-postbox-b.png")


# =============================================================================
# 6. mc-ogv2-prop-postbox-c.png (16x32, 1x2)
#    Sleek Contemporary Brushed-Aluminum & White Delivery/Parcel Postbox
#    (Modern Japanese Takuhai-Box w/ Digital Keypad & Top-Left Metallic Highlight)
# =============================================================================
def gen_postbox_c() -> Path:
    c = Canvas(16, 32)
    white, cw, steel, kuro = R["white"], R["coolwhite"], R["steel"], R["kuro"]
    teal, grn, blue, ink = R["teal"], R["green"], R["blue"], R["ink"]

    # --- Ground Contact Shadow (bottom-right) ---
    for x in range(3, 15):
        c.shadow(x, 30, inner=(x <= 13))
    for x in range(4, 16):
        c.shadow(x, 31, inner=(5 <= x <= 12))
    c.shadow(13, 28, inner=True)
    c.shadow(13, 29, inner=True)
    c.shadow(14, 29, inner=False)

    # --- Anchored Dark-Steel Recessed Plinth Base (y=28..30, x=2..13) ---
    c.hline(2, 13, 28, kuro[1])
    for x in range(2, 14):
        if x == 2:
            c.set(x, 29, kuro[3])
            c.set(x, 30, kuro[1])
        elif x == 13:
            c.set(x, 29, kuro[0])
            c.set(x, 30, kuro[0])
        else:
            c.set(x, 29, kuro[2] if x < 8 else kuro[1])
            c.set(x, 30, kuro[0])
    # Brushed steel leveling feet highlights
    c.set(3, 29, steel[5])
    c.set(11, 29, steel[3])

    # --- 3/4 Brushed-Aluminum Top Cap (y=5..10, x=2..13 — 6px sleek metallic top) ---
    c.hline(3, 12, 5, steel[2])
    c.set(2, 5, steel[3])
    c.set(12, 5, steel[1])
    c.set(13, 5, steel[0])

    # Anodized brushed aluminum top plane w/ crisp diagonal top-left specular gleam (y=6..9)
    for y in range(6, 10):
        for x in range(2, 14):
            if x == 2:
                c.set(x, y, steel[4] if y > 6 else steel[3])
            elif x == 13:
                c.set(x, y, steel[0])
            elif x == 12:
                c.set(x, y, steel[3])
            else:
                diag = (x - 3) + (y - 6)
                if diag in (1, 2):
                    col = white[6]    # crisp machined metallic diagonal highlight!
                elif diag in (0, 3):
                    col = cw[5]
                elif diag <= 5:
                    col = steel[6]
                elif x <= 9:
                    col = steel[5]
                else:
                    col = steel[4]
                c.set(x, y, col)

    # Crisp front-top anodized aluminum bezel lip (y=10, x=2..13)
    c.set(2, 10, steel[4])
    c.hline(3, 7, 10, white[6])
    c.hline(8, 10, 10, cw[5])
    c.hline(11, 12, 10, steel[5])
    c.set(13, 10, steel[0])

    # --- Monolithic Brushed-Aluminum Side Rails & Pearl-White Cabinet (y=11..27, x=2..13) ---
    for y in range(11, 28):
        # Left anodized aluminum vertical rail (x=2..3)
        c.set(2, y, steel[3] if y < 23 else steel[2])
        c.set(3, y, white[6] if y < 18 else (cw[5] if y < 24 else steel[5]))
        # Right 3/4 shaded aluminum side bevel & contour (x=12..13)
        c.set(12, y, steel[3] if y < 20 else steel[2])
        c.set(13, y, steel[0])

        # Pearl-white powder-coated front face (x=4..11)
        for x in range(4, 12):
            if x + (y - 11) // 2 <= 9:
                col = white[6] if x <= 6 and y < 23 else white[5]
            elif x <= 9:
                col = cw[4] if y < 24 else cw[3]
            else:
                col = cw[3] if y < 22 else cw[2]
            c.set(x, y, col)

    # Upper Mail Chute Module (y=11..14, x=4..11)
    c.hline(4, 11, 12, steel[5])      # sleek stainless mail damper flap
    c.set(4, 12, white[6])
    c.set(5, 12, steel[6])
    c.set(11, 12, steel[3])
    c.hline(4, 11, 13, kuro[1])       # recessed mail slot shadow line
    c.hline(3, 11, 15, cw[2])         # crisp module seam line

    # Middle Smoked-Glass Digital Keypad & LED Control Panel (y=16..19, x=4..11)
    c.rect(4, 16, 8, 19, kuro[1])     # dark smoked-glass keypad bezel
    c.set(5, 16, grn[5])              # glowing green "vacant / ready" status LED!
    c.set(7, 16, teal[4])             # NFC / card reader status dot
    # Crisp numeric keypad matrix dots
    c.set(5, 17, white[6])
    c.set(7, 17, cw[5])
    c.set(5, 18, cw[5])
    c.set(7, 18, cw[4])
    # Brushed aluminum latch / release button beside keypad (x=9..11, y=16..19)
    c.rect(9, 16, 11, 19, steel[4])
    c.vline(9, 16, 18, steel[6])
    c.set(10, 17, kuro[2])            # cylinder keyhole

    # Horizontal seam above tall Takuhai Parcel Locker Door (y=20)
    c.hline(3, 11, 20, cw[1])
    c.set(3, 20, steel[4])

    # Tall Lower Parcel Locker Door Details (y=21..27, x=4..11)
    # Minimalist blue parcel-box badge (宅配BOX icon, x=5..6, y=22..23)
    c.set(5, 22, blue[4])
    c.set(6, 22, blue[3])
    c.set(5, 23, blue[3])
    c.set(6, 23, cw[4])
    # Recessed vertical brushed-steel door pull bar on right (x=10, y=22..25)
    c.set(10, 22, steel[2])
    c.set(10, 23, steel[1])
    c.set(10, 24, steel[1])
    c.set(10, 25, steel[2])
    c.vline(9, 22, 25, white[6])      # crisp highlight along handle recess lip
    # Bottom cabinet trim y=27
    c.hline(3, 11, 27, cw[2])
    c.set(11, 27, steel[3])

    return c.save("mc-ogv2-prop-postbox-c.png")


def main() -> None:
    generators = [
        gen_mailbox_red_a,
        gen_mailbox_red_b,
        gen_mailbox_red_c,
        gen_postbox_a,
        gen_postbox_b,
        gen_postbox_c,
    ]
    for fn in generators:
        out = fn()
        print(f"Generated {out.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
