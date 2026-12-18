#!/usr/bin/env python3
"""Carbon Medium (object-gen-v2) 1-pass generator for w4_jp_interior / b46_window.

Generates 2 Gold-standard 3/4 top-down RPG interior objects for `jp-city`:
  1. jp-ogv2-in-window-sash.png (32x32, 2x2) - Aluminum sliding sash window + lace curtains
  2. jp-ogv2-in-zataku.png      (32x16, 2x1) - Dark urushi-lacquered zataku low table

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
        """Paint depth/ground contact shadow only where currently transparent."""
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = R["ink"][0] if inner else R["ink"][1]

    def save(self, filename: str) -> Path:
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out = OUT_DIR / filename
        self.im.save(out, format="PNG")
        return out


# =============================================================================
# 1. jp-ogv2-in-window-sash.png (32x32, 2x2) - Aluminum Sash Window + Lace Curtains
# =============================================================================
def gen_window_sash() -> Path:
    c = Canvas(32, 32)
    wood, cedar, dw, cha = R["wood"], R["cedar"], R["darkwood"], R["cha"]
    steel, kuro = R["steel"], R["kuro"]
    glass, tile, midori = R["glass"], R["tile"], R["midori"]
    white, cw, cream = R["white"], R["coolwhite"], R["cream"]
    conc, pave = R["concrete"], R["pavement"]
    yel = R["yellow"]

    # --- 1) Wooden Curtain Pelmet / Valance Box (x=2..29, y=3..6) ---
    c.hline(3, 28, 3, wood[1])
    c.set(2, 4, wood[1])
    c.set(29, 4, dw[0])
    # 3/4 Top Ledge y=4 (sunlit left-to-right keyaki wood grain)
    for x in range(3, 29):
        if x < 11:
            col = cedar[6] if (x % 4 != 0) else cedar[5]
        elif x < 21:
            col = cedar[5] if (x % 5 != 0) else wood[6]
        else:
            col = cedar[4] if (x % 4 != 0) else wood[5]
        c.set(x, 4, col)

    # Front vertical face of wooden pelmet y=5
    c.set(2, 5, wood[1])
    c.set(29, 5, dw[0])
    for x in range(3, 29):
        if x in (3, 28):
            c.set(x, 5, yel[4] if x == 3 else yel[3])  # brass pelmet end-caps
        elif x < 14:
            c.set(x, 5, cha[5] if (x % 3 != 0) else wood[4])
        elif x < 23:
            c.set(x, 5, wood[4] if (x % 4 != 0) else wood[3])
        else:
            c.set(x, 5, wood[3])

    # Recessed metallic aluminum curtain rail & runner hooks at y=6 (x=3..28)
    c.set(3, 6, wood[0])
    c.set(28, 6, dw[0])
    c.hline(4, 27, 6, steel[2])
    for x in range(11, 21):
        c.set(x, 6, steel[4] if x < 17 else steel[3])
    for hx in (5, 7, 9, 11, 20, 22, 24, 26):
        c.set(hx, 6, white[6] if hx < 16 else cw[5])

    # --- 2) Outer Wooden Jamb & Anodized Aluminum Sliding Sash (x=4..27, y=7..23) ---
    for y in range(7, 24):
        c.set(4, y, wood[2] if y < 16 else wood[1])
        c.set(27, y, dw[1] if y < 15 else dw[0])

    # Aluminum sash top head rail (y=7..8) & bottom sliding track rail (y=22..23)
    c.hline(5, 26, 7, steel[5])
    for x in range(17, 27):
        c.set(x, 7, steel[4])
    c.hline(5, 26, 8, steel[2])

    c.hline(5, 26, 22, steel[5])
    for x in range(17, 27):
        c.set(x, 22, steel[4])
    c.hline(5, 26, 23, steel[2])
    c.set(12, 23, steel[0])  # sash drainage/stopper slot
    c.set(19, 23, steel[0])

    # Inner sliding pane aluminum stiles bordering the center view
    c.vline(10, 8, 22, steel[3])
    c.vline(21, 8, 22, steel[2])

    # --- 3) Luminous Outdoor Sky & Glass Panes (Left x=11..14, Right x=17..20, y=9..21) ---
    for y in range(9, 22):
        for x in list(range(11, 15)) + list(range(17, 21)):
            if y == 9:
                col = glass[2] if x < 16 else glass[1]
            elif y <= 13:
                col = glass[4] if ((x + y) % 5 != 0) else tile[4]
            elif y <= 17:
                col = glass[5] if (x < 18 or y < 16) else glass[4]
            elif y <= 19:
                # Soft outdoor garden foliage silhouette seen dimly through glass
                if (x in (11, 12) and y == 19) or (x in (18, 19, 20) and y >= 18):
                    col = midori[4] if y == 18 else midori[3]
                else:
                    col = glass[4]
            else:
                col = glass[3] if ((x + y) % 2 == 0) else midori[2]
            c.set(x, y, col)

    # Subtle sash frame shadow along left edge of each pane
    c.vline(11, 9, 21, glass[3])
    c.vline(17, 9, 21, glass[2])

    # Clean diagonal daylight specular reflection streaks across both glass panes
    glass_glints = [
        # Left pane primary diagonal reflection + faint parallel companion
        (11, 13, cw[5]), (12, 12, white[6]), (13, 11, white[6]), (14, 10, cw[5]),
        (12, 15, glass[6]), (13, 14, glass[6]), (14, 13, cw[5]),
        # Right pane primary diagonal reflection + faint parallel companion
        (17, 14, glass[6]), (18, 13, white[6]), (19, 12, white[6]), (20, 11, cw[5]),
        (18, 16, glass[6]), (19, 15, glass[6]),
    ]
    for gx, gy, gcol in glass_glints:
        c.set(gx, gy, gcol)

    # --- 4) Center Overlapping Aluminum Meeting Stiles (召し合わせ / 가운데 문틀, x=15..16, y=7..22) ---
    for y in range(7, 23):
        if y == 7:
            c.set(15, y, steel[6])
            c.set(16, y, steel[3])
        elif y == 22:
            c.set(15, y, steel[5])
            c.set(16, y, steel[2])
        else:
            c.set(15, y, steel[6] if (9 <= y <= 13) else steel[5])
            c.set(16, y, steel[2] if (y % 3 != 0) else steel[1])

    # Metallic Crescent Sash Lock (クレセント錠) at center meeting rail (x=14..16, y=14..16)
    c.set(15, 14, white[6])
    c.set(16, 14, steel[3])
    c.set(14, 15, steel[4])
    c.set(15, 15, steel[6])
    c.set(16, 15, kuro[1])
    c.set(15, 16, steel[3])

    # --- 5) Delicate Pleated Sheer Lace Curtains (Left x=5..11, Right x=20..26, y=7..24) ---
    # 3 crisp vertical drapery folds per curtain + sky-tinted translucent inner lace edge
    left_pleat_base = [cw[3], white[6], cw[2], white[6], cw[2], white[5], cw[4]]
    right_pleat_base = [cw[4], white[6], cw[2], white[5], cw[2], white[5], cw[2]]

    for side, x0, profile in [("L", 5, left_pleat_base), ("R", 20, right_pleat_base)]:
        for y in range(7, 24):
            for dx in range(7):
                x = x0 + dx
                base = profile[dx]

                # Pinch-pleat gathered header below runner track (y=7..8)
                if y == 7:
                    col = (white[6] if side == "L" else cw[5]) if dx in (1, 3, 5) else cw[1]
                    c.set(x, y, col)
                    continue
                if y == 8:
                    col = white[5] if dx in (1, 3, 5) else cw[2]
                    c.set(x, y, col)
                    continue

                # Sheer inner lace hem (dx==6 on left, dx==0 on right) tinted softly by sky glass
                is_sheer_edge = (side == "L" and dx == 6) or (side == "R" and dx == 0)
                if is_sheer_edge:
                    if y in (11, 14, 17, 20):
                        col = glass[6] if y < 18 else cw[3]
                    else:
                        col = cw[5] if y < 15 else cw[4]
                    c.set(x, y, col)
                    continue

                col = base
                if side == "R" and col == white[6] and y > 15:
                    col = white[5]
                if y >= 21 and col == cw[2]:
                    col = cw[1]

                # Woven floral/diamond eyelet lace bands across lower half (y=16..21)
                if y == 16 and dx in (1, 3, 5):
                    col = cw[4]
                elif y == 17 and dx in (2, 4):
                    col = white[5]
                elif y == 19 and dx in (1, 5):
                    col = cream[6] if side == "L" else white[6]
                elif y == 20 and dx in (1, 3, 5):
                    col = glass[6] if dx == 3 else cw[3]
                elif y == 21 and dx in (2, 4):
                    col = cw[4]

                c.set(x, y, col)

        # Scalloped bottom lace hem (crests kiss y=24, valleys tuck at y=23)
        for dx in range(7):
            x = x0 + dx
            if dx in (1, 3, 5):
                c.set(x, 23, white[6] if (side == "L" or dx == 1) else white[5])
                c.set(x, 24, cw[4] if side == "L" else cw[3])
            else:
                c.set(x, 23, cw[2])

    # --- 6) Protruding 3/4 Interior Windowsill (窓台, x=2..29, y=24..27) ---
    c.vline(2, 24, 27, pave[1])
    c.vline(29, 24, 27, pave[0])

    for x in range(3, 29):
        if c.get(x, 24) == CLEAR:
            if 11 <= x <= 20:
                c.set(x, 24, white[6] if x < 18 else cream[6])  # sunlit daylight patch
            elif x < 11:
                c.set(x, 24, conc[6])
            else:
                c.set(x, 24, conc[5])

        if 11 <= x <= 19:
            c.set(x, 25, white[6])
        elif x < 11:
            c.set(x, 25, conc[6] if x > 4 else conc[5])
        else:
            c.set(x, 25, conc[5] if x < 26 else conc[4])

    for x in range(3, 29):
        if 11 <= x <= 19:
            c.set(x, 26, conc[4])
        elif x < 11:
            c.set(x, 26, conc[3])
        else:
            c.set(x, 26, conc[2])
        c.set(x, 27, pave[1] if x < 20 else pave[0])

    # --- 7) Flush Contiguous Wall Depth Shadows (zero gaps!) ---
    # Pelmet right shadow hugging x=30 at y=5 and x=29 at y=6
    c.shadow(30, 5, inner=False)
    c.shadow(29, 6, inner=True)
    # Main window casing right-side shadow hugging x=28..29 (y=7..23)
    for y in range(7, 24):
        c.shadow(28, y, inner=True)
        if y >= 8:
            c.shadow(29, y, inner=False)
    # Protruding windowsill bottom-right shadow hugging y=28..29 & x=30
    c.shadow(30, 25, inner=False)
    c.shadow(30, 26, inner=True)
    c.shadow(30, 27, inner=False)
    c.shadow(30, 28, inner=False)
    for x in range(4, 30):
        c.shadow(x, 28, inner=(5 <= x <= 28))
    for x in range(6, 29):
        c.shadow(x, 29, inner=False)

    return c.save("jp-ogv2-in-window-sash.png")


# =============================================================================
# 2. jp-ogv2-in-zataku.png (32x16, 2x1) - Dark Lacquered Wooden Zataku Low Table
# =============================================================================
def gen_zataku() -> Path:
    c = Canvas(32, 16)
    dw, wood, cedar, cha, aka = R["darkwood"], R["wood"], R["cedar"], R["cha"], R["aka"]

    # --- 1) Tabletop 3/4 Top Plane (x=1..29, y=1..7) ---
    # Chamfered outer darkwood/urushi outline
    c.hline(2, 28, 1, dw[1])
    for x in range(20, 29):
        c.set(x, 1, dw[0])
    c.vline(1, 2, 8, dw[1])
    c.vline(29, 2, 8, dw[0])

    # Bright Mitered Wooden Outer Frame ("밝은 가장자리" — warm keyaki/hinoki kamachi border)
    # Back mitered frame rail (y=2, x=2..28)
    for x in range(2, 29):
        if x == 2:
            c.set(x, 2, wood[4])  # 45-deg miter seam top-left
        elif x == 28:
            c.set(x, 2, wood[3])  # 45-deg miter seam top-right
        elif x < 13:
            c.set(x, 2, cedar[6] if (x % 5 != 0) else cedar[5])
        elif x < 22:
            c.set(x, 2, cedar[5] if (x % 4 != 0) else cha[6])
        else:
            c.set(x, 2, cedar[4])

    # Left & Right mitered side frame rails (x=2 and x=28, y=3..6)
    for y in range(3, 7):
        c.set(2, y, cedar[6] if y <= 4 else cedar[5])
        c.set(28, y, cedar[4] if y <= 4 else cedar[3])

    # Front mitered frame rail (y=7, x=2..28) — bright sunlit tabletop lip!
    for x in range(2, 29):
        if x == 2:
            c.set(x, 7, wood[4])
        elif x == 28:
            c.set(x, 7, wood[3])
        elif x < 16:
            c.set(x, 7, cedar[6] if x != 9 else cha[7])
        elif x < 24:
            c.set(x, 7, cedar[5] if (x % 6 != 0) else cedar[6])
        else:
            c.set(x, 7, cha[6] if x < 27 else cedar[4])

    # --- 2) Glossy Dark Urushi-Lacquered Center Panel ("옻칠한 짙은 상판", x=3..27, y=3..6) ---
    for y in range(3, 7):
        for x in range(3, 28):
            if y == 3 and x > 14:
                col = dw[1]
            elif x == 27:
                col = dw[1]
            else:
                grain = (x + y * 3) % 7
                if grain in (0, 1):
                    col = aka[1] if x < 18 else dw[2]
                elif grain in (2, 3):
                    col = dw[2]
                elif grain == 4:
                    col = cha[1] if y >= 4 else dw[1]
                else:
                    col = dw[3] if x < 15 else dw[2]
            c.set(x, y, col)

    # Diagonal glossy urushi lacquer reflection bands & shitan grain cathedrals
    lacquer_sheen = [
        (5, 3, cha[2]), (6, 3, cha[3]), (7, 3, cha[4]), (8, 3, cha[3]),
        (7, 4, cha[2]), (8, 4, cha[4]), (9, 4, cha[5]), (10, 4, cha[3]),
        (9, 5, cha[2]), (10, 5, cha[3]), (11, 5, cha[4]), (12, 5, cha[2]),
        (11, 6, aka[2]), (12, 6, cha[3]), (13, 6, cha[2]),
        (14, 3, cha[2]), (15, 3, aka[2]),
        (16, 4, cha[3]), (17, 4, cha[2]),
        (18, 5, cha[2]), (19, 5, aka[2]),
        (21, 4, aka[1]), (22, 4, dw[3]), (23, 5, aka[1]), (24, 5, dw[3]),
    ]
    for lx, ly, lcol in lacquer_sheen:
        c.set(lx, ly, lcol)

    # --- 3) Overhanging Tabletop Front Thickness Bevel (y=8, x=1..29) ---
    c.set(1, 8, dw[1])
    c.set(29, 8, dw[0])
    for x in range(2, 29):
        if x < 14:
            c.set(x, 8, wood[4] if x != 2 else wood[3])
        elif x < 23:
            c.set(x, 8, wood[3])
        else:
            c.set(x, 8, wood[2])

    # --- 4) Sculpted Front Apron ("앞띠" / makuita, x=2..28, y=9..11) ---
    c.hline(2, 28, 9, dw[0])
    c.set(2, 9, dw[1])

    c.vline(2, 10, 11, dw[1])
    c.vline(28, 10, 11, dw[0])
    for x in range(3, 28):
        c.set(x, 10, cha[2] if x < 18 else dw[3])
        c.set(x, 11, dw[2] if x < 20 else dw[1])

    # 3 recessed carved kumiko/scrollwork bays along the front apron
    for bx0, bx1 in [(6, 10), (12, 18), (20, 24)]:
        for bx in range(bx0, bx1 + 1):
            c.set(bx, 10, dw[0] if (bx % 2 == 0) else aka[1])
            c.set(bx, 11, cha[3] if bx < 19 else cha[2])
    # Carved wooden center scroll bar on middle apron bay
    c.set(14, 10, cha[3])
    c.set(15, 10, cha[4])
    c.set(16, 10, cha[3])

    # --- 5) Four Short Distinct Washitsu Legs ("짧은 네 다리") ---
    # Front-left sturdy sculpted leg (x=2..4, y=10..14)
    for y in range(10, 15):
        c.set(2, y, dw[1])
        c.set(3, y, cha[4] if y <= 12 else cha[3])
        c.set(4, y, dw[3] if y <= 12 else cha[2])
    c.vline(5, 10, 11, dw[0])
    # Subtle curved warabi-ashi foot tip at y=14 (x=2..5)
    c.set(2, 14, CLEAR)
    c.set(3, 14, dw[1])
    c.set(4, 14, cha[3])
    c.set(5, 14, dw[0])

    # Rear-left short leg clearly separated inward in 3/4 depth (x=7..9, y=12..13)
    c.set(7, 12, dw[1]); c.set(8, 12, cha[1]); c.set(9, 12, dw[0])
    c.set(7, 13, dw[0]); c.set(8, 13, dw[1]);  c.set(9, 13, dw[0])

    # Rear-right short leg clearly separated inward in 3/4 depth (x=21..23, y=12..13)
    c.set(21, 12, dw[0]); c.set(22, 12, cha[1]); c.set(23, 12, dw[0])
    c.set(21, 13, dw[0]); c.set(22, 13, dw[1]);  c.set(23, 13, dw[0])

    # Front-right sturdy sculpted leg (x=26..28, y=10..14)
    c.vline(25, 10, 11, dw[1])
    for y in range(10, 15):
        c.set(26, y, cha[3] if y <= 12 else cha[2])
        c.set(27, y, dw[2] if y <= 12 else dw[1])
        c.set(28, y, dw[0])
    # Matching inward-curved warabi-ashi foot tip at y=14 (x=25..27)
    c.set(25, 14, dw[1])
    c.set(26, 14, cha[2])
    c.set(27, 14, dw[0])
    c.set(28, 14, CLEAR)

    # --- 6) Contiguous Grounded Floor Shadows (zero floating gaps!) ---
    # Right-side shadow hugging overhanging tabletop (x=30 at y=3..8) & recessed right leg (x=29 at y=9..14)
    for y in range(3, 9):
        c.shadow(30, y, inner=(4 <= y <= 7))
    for y in range(9, 15):
        c.shadow(29, y, inner=(y <= 13))
    c.shadow(28, 14, inner=True)

    # Contact shadows directly under each of the 4 short legs + apron underside
    for x in range(3, 7):
        c.shadow(x, 15, inner=(3 <= x <= 5))
    for x in range(7, 11):
        c.shadow(x, 14, inner=(7 <= x <= 9))
    for x in range(21, 25):
        c.shadow(x, 14, inner=(21 <= x <= 23))
    for x in range(25, 30):
        c.shadow(x, 15, inner=(25 <= x <= 28))
    # 1px under-apron shadow between legs
    for x in range(5, 26):
        c.shadow(x, 12, inner=True)

    return c.save("jp-ogv2-in-zataku.png")


def main() -> None:
    generated = [
        gen_window_sash(),
        gen_zataku(),
    ]
    for p in generated:
        im = Image.open(p)
        print(f"Generated {p.name}: {im.size[0]}x{im.size[1]} ({im.mode})")


if __name__ == "__main__":
    main()
