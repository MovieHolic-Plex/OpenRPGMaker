#!/usr/bin/env python3
"""Wave 10 generator: Gallery Horror (gap #5) & Sci-Fi Research Lab (gap #9).

Pure 1-pass Carbon Medium generator producing 6 locked-palette 3/4 sprites:
  1. sp-ogv2-gallery-triptych.png     (48x32, hang)
  2. sp-ogv2-gallery-vitrine.png      (32x48, floor)
  3. sp-ogv2-gallery-statue-ropes.png (48x48, floor)
  4. sp-ogv2-sf-stasis-pod.png        (32x48, floor)
  5. sp-ogv2-sf-holo-console.png      (48x32, floor)
  6. sp-ogv2-sf-reactor-core.png      (48x48, floor)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/special-ogv2/pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class Palette:
    def __init__(self, path: Path) -> None:
        data = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in data["ramps"].items():
            self.ramps[name] = [
                (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
                for h in hex_list
            ]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        if idx < 0:
            idx = 0
        elif idx >= len(arr):
            idx = len(arr) - 1
        return arr[idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x1: int, x2: int, y: int, col: RGBA) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: RGBA) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: RGBA) -> None:
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def draw_baroque_frame(
    cv: Canvas, pal: Palette, x1: int, y1: int, x2: int, y2: int, *, center_crest: bool = False
) -> None:
    """Draw a sculpted baroque gold picture frame with scalloped organic silhouette."""
    # Drop shadow on wall (bottom + right 1px)
    cv.hline(x1 + 2, x2, y2 + 1, pal.c("concrete", 0))
    cv.vline(x2 + 1, y1 + 2, y2, pal.c("concrete", 0))
    cv.set(x2 + 1, y2 + 1, pal.c("concrete", 1))

    # Main frame body (excluding extreme corners for scalloped baroque silhouette, re-adding ears)
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            # Scalloped waist indent on outer vertical edges for non-boxy silhouette
            mid_y = (y1 + y2) // 2
            if (x == x1 or x == x2) and abs(y - mid_y) in (2, 3):
                continue
            cv.set(x, y, pal.c("yellow", 2))

    # Outer contour (material-colored warm bronze/darkwood/gold)
    for x in range(x1 + 1, x2):
        cv.set(x, y1, pal.c("yellow", 1))  # 3/4 top edge back contour
        cv.set(x, y2, pal.c("wood", 1))
    for y in range(y1 + 1, y2):
        mid_y = (y1 + y2) // 2
        if abs(y - mid_y) in (2, 3):
            cv.set(x1 + 1, y, pal.c("yellow", 1))
            cv.set(x2 - 1, y, pal.c("wood", 1))
        else:
            cv.set(x1, y, pal.c("yellow", 1))
            cv.set(x2, y, pal.c("wood", 1))

    # 3/4 visible top gold ledge & top-left sunlit bevel
    cv.hline(x1 + 1, x2 - 1, y1 + 1, pal.c("yellow", 5))
    cv.vline(x1 + 1, y1 + 1, y2 - 1, pal.c("yellow", 4))
    cv.hline(x1 + 2, x2 - 2, y2 - 1, pal.c("orange", 2))
    cv.vline(x2 - 1, y1 + 2, y2 - 1, pal.c("yellow", 2))

    # Baroque corner acanthus rosettes / flourishes
    for cx, cy, hi in [
        (x1, y1, True),
        (x2, y1, False),
        (x1, y2, False),
        (x2, y2, False),
    ]:
        cv.set(cx, cy, pal.c("yellow", 4 if hi else 2))
    cv.set(x1 + 1, y1 + 1, pal.c("cream", 6))
    cv.set(x2 - 1, y1 + 1, pal.c("yellow", 4))
    cv.set(x1 + 1, y2 - 1, pal.c("yellow", 3))
    cv.set(x2 - 1, y2 - 1, pal.c("orange", 3))

    # Mid-rail baroque cabochons
    mx = (x1 + x2) // 2
    my = (y1 + y2) // 2
    cv.set(mx, y1, pal.c("yellow", 4))
    cv.set(mx, y1 + 1, pal.c("cream", 6))
    cv.set(mx, y2 - 1, pal.c("yellow", 4))
    cv.set(x1, my, pal.c("yellow", 4))
    cv.set(x2, my, pal.c("orange", 3))

    if center_crest:
        # Ornate arched baroque crown crest on top of the central master frame
        cv.hline(mx - 3, mx + 4, y1 - 1, pal.c("yellow", 3))
        cv.hline(mx - 2, mx + 3, y1 - 1, pal.c("yellow", 5))
        cv.set(mx - 4, y1, pal.c("orange", 3))
        cv.set(mx + 5, y1, pal.c("orange", 2))
        cv.hline(mx - 1, mx + 2, y1 - 2, pal.c("yellow", 4))
        cv.set(mx, y1 - 2, pal.c("cream", 6))
        cv.set(mx + 1, y1 - 2, pal.c("red", 3))  # crimson jewel cabochon in crest

    # Deep recessed inner rabbet
    cv.hline(x1 + 2, x2 - 2, y1 + 2, pal.c("darkwood", 0))
    cv.vline(x1 + 2, y1 + 2, y2 - 2, pal.c("darkwood", 1))
    cv.hline(x1 + 2, x2 - 2, y2 - 2, pal.c("yellow", 3))
    cv.vline(x2 - 2, y1 + 3, y2 - 2, pal.c("orange", 2))


def draw_picture_light(cv: Canvas, pal: Palette, cx: int, top_y: int, half_w: int) -> None:
    """Overhead brass museum picture lamp casting warm gallery glow."""
    # Wall bracket & neck
    cv.set(cx, top_y, pal.c("darkwood", 1))
    cv.set(cx + 1, top_y, pal.c("darkwood", 0))
    # Brass cylindrical hood (3/4 top visible)
    cv.hline(cx - half_w + 1, cx + half_w, top_y + 1, pal.c("yellow", 4))
    cv.set(cx - half_w + 1, top_y + 1, pal.c("cream", 6))
    cv.set(cx + half_w, top_y + 1, pal.c("orange", 2))
    cv.hline(cx - half_w, cx + half_w + 1, top_y + 2, pal.c("yellow", 2))
    cv.set(cx - half_w, top_y + 2, pal.c("yellow", 1))
    cv.set(cx + half_w + 1, top_y + 2, pal.c("wood", 1))
    # Warm halogen bulb slit underneath
    cv.hline(cx - half_w + 1, cx + half_w, top_y + 2, pal.c("yellow", 5))
    cv.set(cx, top_y + 2, pal.c("cream", 6))


# ---------------------------------------------------------------------------
# 1. sp-ogv2-gallery-triptych.png (48x32, hang)
# ---------------------------------------------------------------------------
def build_gallery_triptych(pal: Palette) -> Image.Image:
    cv = Canvas(48, 32)

    # Side paintings: Left (x=1..13, y=6..26), Right (x=34..46, y=6..26)
    draw_baroque_frame(cv, pal, 1, 6, 13, 26, center_crest=False)
    draw_baroque_frame(cv, pal, 34, 6, 46, 26, center_crest=False)
    # Center taller painting (x=15..32, y=4..28) with baroque crest at y=2..3
    draw_baroque_frame(cv, pal, 15, 4, 32, 28, center_crest=True)

    # Overhead brass museum picture lights
    draw_picture_light(cv, pal, 7, 3, 2)
    draw_picture_light(cv, pal, 23, 0, 3)
    draw_picture_light(cv, pal, 40, 3, 2)

    # --- LEFT CANVAS (x=3..11, y=8..24, 9x17): Nocturnal Crimson Moonscape ---
    for y in range(8, 25):
        for x in range(3, 12):
            if y < 11:
                col = pal.c("maple", 1 if 5 <= x <= 9 else 0)
            elif y < 15:
                col = pal.c("maple", 2 if 5 <= x <= 9 else 1)
            elif y < 18:
                col = pal.c("red", 1)
            else:
                # Dark blood-wine nocturnal lake
                col = pal.c("maple", 0 if (x + y) % 2 == 0 else 1)
            cv.set(x, y, col)

    # Glowing crimson blood moon (x=6..9, y=9..12)
    for dy in range(4):
        for dx in range(4):
            if (dx in (0, 3)) and (dy in (0, 3)):
                continue
            mc = pal.c("red", 4)
            if dx <= 1 and dy <= 1:
                mc = pal.c("cream", 5) if (dx == 1 and dy == 0) else pal.c("red", 5)
            elif dx == 3 or dy == 3:
                mc = pal.c("red", 3)
            cv.set(6 + dx, 9 + dy, mc)
    # Crimson haze around moon
    cv.set(5, 10, pal.c("red", 2))
    cv.set(10, 11, pal.c("maple", 3))

    # Jagged gothic mountains & spire at horizon (y=15..18)
    heights = [16, 15, 17, 16, 14, 16, 17, 15, 16]
    for i, hy in enumerate(heights):
        px = 3 + i
        for y in range(hy, 19):
            cv.set(px, y, pal.c("ink", 0) if y > hy else pal.c("maple", 3))
    cv.set(7, 13, pal.c("ink", 0))  # gothic tower needle silhouette

    # Shimmering crimson moon reflection on dark lake (y=19..23)
    cv.hline(6, 9, 19, pal.c("red", 4))
    cv.set(7, 19, pal.c("orange", 4))
    cv.hline(7, 8, 21, pal.c("red", 3))
    cv.set(7, 23, pal.c("maple", 4))

    # Gnarled dead tree silhouette in foreground left (x=3..5, y=12..24)
    cv.vline(4, 13, 24, pal.c("ink", 0))
    cv.set(3, 14, pal.c("ink", 0))
    cv.set(5, 12, pal.c("maple", 0))
    cv.set(6, 11, pal.c("maple", 1))
    cv.set(5, 15, pal.c("ink", 0))

    # --- CENTER CANVAS (x=17..30, y=6..26, 14x21): Eerie Pale-Gowned Portrait ---
    for y in range(6, 27):
        for x in range(17, 31):
            dist = math.hypot(x - 23.5, (y - 12.0) * 0.75)
            if dist < 4.5:
                col = pal.c("navy", 2)
            elif dist < 7.2:
                col = pal.c("navy", 1)
            else:
                col = pal.c("navy", 0)
            # Subtle gothic crimson velvet curtain on right edge
            if x >= 28 and y < 22:
                col = pal.c("maple", 1 if x == 28 else 0)
            cv.set(x, y, col)
    # Warm spotlight glow from picture light at very top of canvas
    cv.hline(21, 26, 6, pal.c("navy", 3))
    cv.hline(22, 25, 7, pal.c("navy", 2))

    # Cascading dark hair & veil silhouette (x=21..26, y=8..15)
    for y in range(8, 16):
        cv.hline(21, 26, y, pal.c("ink", 0))
    cv.set(21, 8, pal.c("navy", 1))
    cv.set(26, 8, pal.c("navy", 1))
    cv.vline(20, 11, 16, pal.c("ink", 0))
    cv.vline(27, 11, 16, pal.c("kuro", 1))

    # Porcelain pale face & neck (x=22..25, y=9..14)
    cv.rect(22, 9, 25, 12, pal.c("cream", 5))
    cv.set(22, 9, pal.c("cream", 6))
    cv.set(23, 9, pal.c("cream", 6))
    cv.set(25, 11, pal.c("kinari", 3))
    cv.set(25, 12, pal.c("kinari", 2))
    # Haunting hollow dark eyes & faint rose blush
    cv.set(22, 10, pal.c("ink", 0))
    cv.set(24, 10, pal.c("ink", 0))
    cv.set(22, 11, pal.c("pink", 4))
    cv.set(24, 11, pal.c("pink", 3))
    cv.set(23, 12, pal.c("red", 3))  # eerie crimson lips
    # Slender pale neck
    cv.hline(23, 24, 13, pal.c("cream", 4))
    cv.set(23, 14, pal.c("cream", 5))
    cv.set(24, 14, pal.c("kinari", 3))

    # High Victorian lace collar & pale pink/ivory gown (y=14..26)
    cv.hline(21, 26, 14, pal.c("white", 5))
    cv.set(21, 14, pal.c("cream", 6))
    cv.set(26, 14, pal.c("pink", 3))
    # Bodice & puffed sleeves (y=15..19)
    for y in range(15, 20):
        cv.hline(20, 27, y, pal.c("pink", 4 if y < 17 else 3))
        cv.set(20, y, pal.c("cream", 5))
        cv.set(21, y, pal.c("cream", 6 if y == 15 else 4))
        cv.set(26, y, pal.c("pink", 2))
        cv.set(27, y, pal.c("pink", 1))
    # Crimson brooch & single blood-rose held at chest
    cv.set(23, 16, pal.c("red", 4))
    cv.set(24, 16, pal.c("red", 2))
    cv.set(24, 17, pal.c("foliage", 2))
    cv.set(23, 18, pal.c("cream", 6))  # pale clasped hands
    cv.set(24, 18, pal.c("cream", 5))

    # Flowing pale Victorian skirt with dramatic shadow folds (y=20..26, x=18..29)
    for y in range(20, 27):
        spread = (y - 19) // 2
        lx = max(18, 20 - spread)
        rx = min(29, 27 + spread)
        for x in range(lx, rx + 1):
            if x <= lx + 1:
                sc = pal.c("cream", 6 if x == lx + 1 else 5)
            elif (x + y) % 3 == 0:
                sc = pal.c("pink", 4 if x < 24 else 2)
            elif x >= rx - 1:
                sc = pal.c("cream", 2 if x == rx - 1 else 1)
            else:
                sc = pal.c("cream", 5 if x < 24 else 3)
            cv.set(x, y, sc)

    # --- RIGHT CANVAS (x=36..44, y=8..24, 9x17): Stormy Sea Cliff ---
    for y in range(8, 25):
        for x in range(36, 45):
            if y < 13:
                col = pal.c("navy", 0 if x > 40 else 1)
            elif y < 16:
                col = pal.c("glass", 1 if (x + y) % 2 == 0 else 2)
            else:
                # Churning stormy teal-blue ocean
                col = pal.c("teal", 1 if y < 20 else 0)
            cv.set(x, y, col)

    # Diagonal storm-cloud break & forked lightning/moonbeam (x=37..40, y=8..14)
    cv.line(37, 8, 40, 12, pal.c("glass", 4))
    cv.set(38, 9, pal.c("glass", 6))
    cv.set(39, 10, pal.c("white", 5))
    cv.set(38, 11, pal.c("glass", 5))

    # Craggy dark sea cliff on right (x=41..44, y=12..24) + tiny lighthouse
    cv.vline(42, 10, 12, pal.c("white", 4))
    cv.set(42, 9, pal.c("yellow", 5))  # lighthouse beacon!
    cv.set(41, 9, pal.c("yellow", 3))
    for y in range(12, 25):
        start_x = 41 if y < 17 else 40
        for x in range(start_x, 45):
            if x == start_x:
                cc = pal.c("glass", 3) if y < 17 else pal.c("teal", 3)
            elif x == start_x + 1:
                cc = pal.c("stone", 1)
            else:
                cc = pal.c("kuro", 0)
            cv.set(x, y, cc)

    # Crashing sea foam & tempest waves (x=36..40, y=16..24)
    cv.hline(37, 40, 17, pal.c("teal", 3))
    cv.set(39, 16, pal.c("glass", 6))
    cv.set(40, 17, pal.c("white", 5))
    cv.hline(36, 39, 20, pal.c("glass", 4))
    cv.set(38, 19, pal.c("teal", 4))
    cv.set(39, 20, pal.c("glass", 6))
    cv.set(40, 19, pal.c("white", 6))  # wave spray hitting cliff
    cv.hline(36, 39, 23, pal.c("teal", 2))
    cv.set(37, 22, pal.c("glass", 5))

    # --- Tiny White Curator Placard below right side of center frame (x=34..39, y=28..30) ---
    cv.rect(34, 28, 39, 30, pal.c("white", 5))
    cv.hline(34, 38, 28, pal.c("white", 6))
    cv.hline(34, 39, 30, pal.c("concrete", 2))
    cv.vline(39, 28, 30, pal.c("concrete", 2))
    cv.set(35, 29, pal.c("kuro", 2))
    cv.set(36, 29, pal.c("concrete", 1))
    cv.set(38, 29, pal.c("kuro", 3))

    return cv.im


# ---------------------------------------------------------------------------
# 2. sp-ogv2-gallery-vitrine.png (32x48, floor)
# ---------------------------------------------------------------------------
def build_gallery_vitrine(pal: Palette) -> Image.Image:
    cv = Canvas(32, 48)

    # Ground contact shadow (bottom-right weighted)
    cv.hline(5, 28, 46, pal.c("ink", 0))
    cv.hline(6, 27, 45, pal.c("pavement", 0))
    cv.set(28, 45, pal.c("pavement", 0))

    # --- 1. Top 3/4 Ebony/Gunmetal Museum Crown Cap (y=2..9, x=5..26) ---
    # 3/4 top beveled plane (y=2..6)
    cv.hline(7, 24, 2, pal.c("kuro", 1))
    cv.hline(6, 25, 3, pal.c("steel", 4))
    cv.set(6, 3, pal.c("kuro", 1))
    cv.set(25, 3, pal.c("kuro", 1))
    for y in range(4, 7):
        cv.hline(5, 26, y, pal.c("kuro", 3 if y == 4 else 2))
        cv.set(5, y, pal.c("kuro", 1))
        cv.set(6, y, pal.c("steel", 4 if y == 4 else 3))
        cv.set(25, y, pal.c("kuro", 1))
        cv.set(26, y, pal.c("kuro", 0))
    # Front crown fascia & warm museum recessed downlight (y=7..9)
    cv.hline(5, 26, 7, pal.c("kuro", 1))
    cv.hline(6, 20, 7, pal.c("steel", 2))
    cv.hline(5, 26, 8, pal.c("kuro", 0))
    # Warm halogen downlight strip glowing under the hood
    cv.hline(9, 22, 8, pal.c("orange", 3))
    cv.hline(11, 20, 8, pal.c("yellow", 4))
    cv.hline(13, 18, 8, pal.c("cream", 6))

    # --- 2. Tall 4-Sided Bevel-Edged Glass Display Case (y=9..28, x=6..25) ---
    # Dark interior glass chamber with subtle top spotlight cone
    for y in range(9, 28):
        for x in range(6, 26):
            cone = abs(x - 15.5) - (y - 7) * 0.35
            if cone < 1.5 and y < 19:
                col = pal.c("glass", 2)
            elif cone < 4.0:
                col = pal.c("glass", 1)
            else:
                col = pal.c("glass", 0)
            cv.set(x, y, col)

    # Back-top 3/4 interior glass horizon line & back corner mullions for true 4-sided 3D depth
    cv.hline(9, 22, 11, pal.c("glass", 2))
    cv.vline(9, 9, 23, pal.c("glass", 2))
    cv.vline(22, 9, 23, pal.c("navy", 1))

    # Crimson velvet display cushion (3/4 plump tiered pillow at x=8..23, y=22..27)
    cv.hline(10, 21, 22, pal.c("red", 3))
    cv.hline(11, 18, 22, pal.c("red", 4))
    cv.hline(9, 22, 23, pal.c("red", 4))
    cv.hline(10, 17, 23, pal.c("red", 5))
    cv.set(12, 23, pal.c("pink", 4))
    for y in range(24, 27):
        cv.hline(8, 23, y, pal.c("red", 2 if y == 24 else 1))
        cv.hline(9, 17, y, pal.c("red", 3 if y == 24 else 2))
        cv.set(8, y, pal.c("maple", 0))
        cv.set(23, y, pal.c("maple", 0))
    # Gold braided trim & corner tassels on cushion
    cv.hline(9, 22, 25, pal.c("yellow", 3))
    cv.set(8, 26, pal.c("yellow", 4))
    cv.set(23, 26, pal.c("yellow", 2))

    # --- Artifact A: Ancient Ceremonial Golden Mask (x=9..16, y=12..23) ---
    # Stand rod
    cv.vline(12, 21, 23, pal.c("darkwood", 1))
    cv.set(13, 22, pal.c("yellow", 2))
    # Sculpted gold mask with sun-headdress flanges
    mask_rows = [
        (12, 11, 14, [3, 5, 4, 2]),
        (13, 10, 15, [2, 4, 5, 5, 3, 1]),
        (14, 9, 16, [2, 4, 5, 6, 4, 3, 2, 1]),  # 6 -> cream[6] glint
        (15, 9, 16, [3, 4, -1, 5, 4, -1, 3, 1]),  # -1 -> hollow eye slits
        (16, 9, 16, [2, 4, 5, 5, 4, 3, 2, 1]),
        (17, 10, 15, [2, 4, 5, 4, 3, 1]),
        (18, 10, 15, [1, 3, 2, 2, 3, 1]),  # archaic mouth
        (19, 11, 14, [2, 4, 3, 1]),
        (20, 12, 13, [3, 2]),  # pharaoh beard / chin piece
    ]
    for y, lx, rx, shades in mask_rows:
        for i, s in enumerate(shades):
            px = lx + i
            if s == -1:
                cv.set(px, y, pal.c("kuro", 0))
            elif s == 6:
                cv.set(px, y, pal.c("cream", 6))
            else:
                cv.set(px, y, pal.c("yellow", s))
    # Tiny turquoise/lapis inlays on headdress
    cv.set(12, 13, pal.c("teal", 4))
    cv.set(13, 13, pal.c("blue", 4))
    cv.set(9, 16, pal.c("orange", 3))

    # --- Artifact B: Carved Ancient Jade Bi-Disc Relic (x=17..23, y=16..23) ---
    # Darkwood cradle stand
    cv.hline(18, 22, 22, pal.c("darkwood", 2))
    cv.set(19, 23, pal.c("darkwood", 1))
    cv.set(21, 23, pal.c("darkwood", 0))
    # Circular carved jade disc (center 20, 19, outer r~2.8)
    for y in range(16, 22):
        for x in range(17, 24):
            d = math.hypot(x - 20.0, y - 19.0)
            if 1.1 <= d <= 2.9:
                if x <= 19 and y <= 18:
                    jc = pal.c("teal", 5) if (x == 19 and y == 17) else pal.c("teal", 4)
                elif x >= 22 or y >= 21:
                    jc = pal.c("teal", 1)
                else:
                    jc = pal.c("teal", 3)
                cv.set(x, y, jc)
    cv.set(18, 17, pal.c("white", 5))  # polished jade highlight
    cv.set(20, 19, pal.c("glass", 1))  # central ritual hole

    # --- Bevel-Edged Glass Mullions & Specular Reflections ---
    # Outer dark bronze slim vertical mullions (x=6, x=25) & front bevel edges (x=8, x=23)
    cv.vline(6, 9, 27, pal.c("kuro", 1))
    cv.vline(25, 9, 27, pal.c("kuro", 0))
    # Visible 3/4 left & right side glass bevels!
    cv.vline(7, 9, 27, pal.c("glass", 4))
    cv.vline(8, 10, 27, pal.c("glass", 6))  # crisp front-left bevel highlight
    cv.vline(23, 10, 27, pal.c("glass", 4))  # front-right bevel edge
    cv.vline(24, 9, 27, pal.c("glass", 2))
    # Top front glass edge & diagonal specular streaks
    cv.hline(8, 23, 10, pal.c("glass", 5))
    cv.line(9, 13, 12, 10, pal.c("glass", 6))
    cv.set(10, 12, pal.c("white", 6))
    cv.line(9, 18, 11, 16, pal.c("glass", 5))
    cv.line(20, 13, 22, 11, pal.c("glass", 5))
    cv.line(21, 25, 22, 24, pal.c("glass", 6))

    # --- 3. Stepped Dark Mahogany & Marble Pedestal (y=27..45, x=4..27) ---
    # Upper stepped collar molding (x=4..27, y=27..30)
    cv.hline(5, 26, 27, pal.c("stone", 4))
    cv.hline(7, 22, 27, pal.c("stone", 5))
    cv.hline(4, 27, 28, pal.c("darkwood", 4))
    cv.set(4, 28, pal.c("darkwood", 1))
    cv.set(27, 28, pal.c("darkwood", 0))
    cv.hline(4, 27, 29, pal.c("darkwood", 2))
    cv.hline(23, 27, 29, pal.c("darkwood", 0))
    cv.hline(5, 26, 30, pal.c("darkwood", 0))

    # Pedestal shaft: front mahogany face (x=6..21) + 3/4 right shaded plane (x=22..25)
    for y in range(31, 42):
        for x in range(6, 26):
            if x == 6:
                col = pal.c("darkwood", 1)
            elif x == 7:
                col = pal.c("darkwood", 4)
            elif x < 22:
                col = pal.c("darkwood", 3 if (x + y) % 5 != 0 else 2)
            elif x == 22:
                col = pal.c("darkwood", 2)
            elif x < 25:
                col = pal.c("darkwood", 1)
            else:
                col = pal.c("darkwood", 0)
            cv.set(x, y, col)

    # Recessed front architectural panel (x=9..19, y=32..40)
    cv.hline(9, 19, 32, pal.c("darkwood", 1))
    cv.vline(9, 32, 40, pal.c("darkwood", 1))
    cv.hline(9, 19, 40, pal.c("darkwood", 4))
    cv.vline(19, 33, 40, pal.c("darkwood", 4))
    cv.rect(10, 33, 18, 39, pal.c("darkwood", 2))
    # Gleaming brass museum plaque (x=11..17, y=34..36)
    cv.rect(11, 34, 17, 36, pal.c("yellow", 3))
    cv.hline(11, 16, 34, pal.c("yellow", 5))
    cv.set(11, 34, pal.c("cream", 6))
    cv.hline(12, 16, 35, pal.c("orange", 2))
    cv.hline(11, 17, 36, pal.c("wood", 2))

    # Stepped dark marble base plinth (x=4..27, y=42..45)
    cv.hline(5, 26, 42, pal.c("stone", 4))
    cv.hline(22, 26, 42, pal.c("stone", 2))
    cv.hline(4, 27, 43, pal.c("stone", 3))
    cv.hline(6, 20, 43, pal.c("stone", 4))
    cv.hline(22, 27, 43, pal.c("stone", 1))
    cv.hline(4, 27, 44, pal.c("stone", 1))
    cv.hline(22, 27, 44, pal.c("stone", 0))
    cv.set(4, 43, pal.c("stone", 0))
    cv.set(4, 44, pal.c("stone", 0))
    cv.hline(5, 26, 45, pal.c("stone", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 3. sp-ogv2-gallery-statue-ropes.png (48x48, floor)
# ---------------------------------------------------------------------------
def draw_stanchion(cv: Canvas, pal: Palette, cx: int, top_y: int, bot_y: int) -> None:
    """Draw a 3/4 weighted brass museum stanchion post with ball finial."""
    # Floor contact shadow
    cv.hline(cx - 2, cx + 3, bot_y + 1, pal.c("pavement", 0))
    # Weighted circular brass base (3px tall, 6px wide)
    cv.hline(cx - 2, cx + 2, bot_y - 2, pal.c("yellow", 4))
    cv.set(cx - 1, bot_y - 2, pal.c("cream", 6))
    cv.hline(cx - 3, cx + 3, bot_y - 1, pal.c("yellow", 3))
    cv.set(cx - 2, bot_y - 1, pal.c("yellow", 5))
    cv.set(cx + 2, bot_y - 1, pal.c("orange", 2))
    cv.set(cx - 3, bot_y - 1, pal.c("wood", 1))
    cv.set(cx + 3, bot_y - 1, pal.c("wood", 1))
    cv.hline(cx - 2, cx + 2, bot_y, pal.c("wood", 1))
    # Vertical brass pole (2px wide)
    for y in range(top_y + 2, bot_y - 2):
        cv.set(cx, y, pal.c("yellow", 5 if y % 4 != 0 else 4))
        cv.set(cx + 1, y, pal.c("orange", 2))
    # Crown ring & ball finial
    cv.hline(cx - 1, cx + 2, top_y + 2, pal.c("yellow", 3))
    cv.set(cx, top_y, pal.c("cream", 6))
    cv.set(cx + 1, top_y, pal.c("yellow", 4))
    cv.set(cx, top_y + 1, pal.c("yellow", 5))
    cv.set(cx + 1, top_y + 1, pal.c("orange", 3))


def draw_velvet_rope(
    cv: Canvas, pal: Palette, x1: int, y1: int, x2: int, y2: int, sag: float, *, thick: bool = True
) -> None:
    """Draw a plush draped crimson velvet catenary rope between two stanchions."""
    steps = max(abs(x2 - x1), abs(y2 - y1), 1) * 2
    for i in range(steps + 1):
        t = i / steps
        fx = x1 + (x2 - x1) * t
        fy = y1 + (y2 - y1) * t + 4.0 * sag * t * (1.0 - t)
        rx, ry = int(round(fx)), int(round(fy))
        if t < 0.08 or t > 0.92:
            # Brass clasp hooks at ends
            cv.set(rx, ry, pal.c("yellow", 4))
            if thick:
                cv.set(rx, ry + 1, pal.c("orange", 2))
        else:
            cv.set(rx, ry, pal.c("pink", 4) if 0.25 < t < 0.55 else pal.c("red", 4))
            cv.set(rx, ry + 1, pal.c("red", 2))
            if thick:
                cv.set(rx, ry + 2, pal.c("maple", 0))


def build_gallery_statue_ropes(pal: Palette) -> Image.Image:
    cv = Canvas(48, 48)

    # --- 1. Back Stanchions & Rear Velvet Rope Segments (behind plinth/statue) ---
    draw_stanchion(cv, pal, 6, 18, 33)
    draw_stanchion(cv, pal, 40, 18, 33)
    # Rear rope passing behind the marble sculpture
    draw_velvet_rope(cv, pal, 8, 20, 39, 20, 3.2, thick=False)

    # --- 2. Stepped Classical White Marble Pedestal (x=13..34, y=25..41) ---
    # Plinth contact shadow
    cv.hline(13, 35, 42, pal.c("pavement", 0))
    cv.hline(14, 34, 41, pal.c("concrete", 0))

    # 3/4 Top slab of pedestal (x=15..32, y=25..28)
    cv.hline(17, 30, 25, pal.c("coolwhite", 2))
    cv.hline(16, 31, 26, pal.c("white", 6))
    cv.hline(15, 32, 27, pal.c("white", 5))
    cv.hline(15, 32, 28, pal.c("coolwhite", 4))
    # Statue cast shadow on top slab
    cv.hline(19, 30, 26, pal.c("coolwhite", 2))
    cv.hline(20, 29, 27, pal.c("coolwhite", 2))

    # Molded cornice overhang (x=14..33, y=29..30)
    cv.hline(14, 33, 29, pal.c("white", 5))
    cv.hline(15, 28, 29, pal.c("white", 6))
    cv.hline(29, 33, 29, pal.c("coolwhite", 3))
    cv.set(14, 29, pal.c("coolwhite", 1))
    cv.set(33, 29, pal.c("coolwhite", 0))
    cv.hline(15, 32, 30, pal.c("coolwhite", 1))

    # Marble column shaft (x=16..31, y=31..37): sunlit front (16..27) + shaded 3/4 right side (28..31)
    for y in range(31, 38):
        for x in range(16, 32):
            if x == 16:
                mc = pal.c("coolwhite", 1)
            elif x == 17:
                mc = pal.c("white", 5)
            elif x < 28:
                # Subtle diagonal Carrara marble vein
                vein = (x + y * 2) % 9 == 0
                mc = pal.c("coolwhite", 3) if vein else pal.c("white", 4)
            elif x == 28:
                mc = pal.c("coolwhite", 3)
            elif x < 31:
                mc = pal.c("coolwhite", 1 if (x + y) % 4 != 0 else 2)
            else:
                mc = pal.c("coolwhite", 0)
            cv.set(x, y, mc)

    # Recessed front architectural panel + tiny gold plaque on marble shaft
    cv.hline(18, 26, 32, pal.c("coolwhite", 2))
    cv.vline(18, 32, 36, pal.c("coolwhite", 2))
    cv.hline(18, 26, 36, pal.c("white", 6))
    cv.vline(26, 33, 36, pal.c("white", 5))
    cv.hline(21, 23, 34, pal.c("yellow", 4))
    cv.set(21, 34, pal.c("cream", 6))

    # Two-stepped wider marble base (y=38..41)
    cv.hline(15, 32, 38, pal.c("white", 5))
    cv.hline(28, 32, 38, pal.c("coolwhite", 2))
    cv.hline(14, 33, 39, pal.c("coolwhite", 3))
    cv.hline(28, 33, 39, pal.c("coolwhite", 1))
    cv.hline(13, 34, 40, pal.c("white", 4))
    cv.hline(15, 27, 40, pal.c("white", 5))
    cv.hline(28, 34, 40, pal.c("coolwhite", 1))
    cv.set(13, 40, pal.c("coolwhite", 0))
    cv.set(34, 40, pal.c("coolwhite", 0))
    cv.hline(13, 34, 41, pal.c("coolwhite", 1))
    cv.hline(28, 34, 41, pal.c("coolwhite", 0))

    # --- 3. Winged Classical Marble Torso Sculpture (y=1..26, x=10..37) ---
    # Sweeping Left Wing (x=10..21, y=2..17) with tiered primary feathers
    left_wing_spans = [
        (2, 12, 15),
        (3, 11, 17),
        (4, 10, 18),
        (5, 10, 19),
        (6, 11, 20),
        (7, 11, 21),
        (8, 12, 21),
        (9, 12, 21),
        (10, 13, 21),
        (11, 14, 21),
        (12, 14, 20),
        (13, 15, 20),
        (14, 16, 20),
        (15, 17, 19),
    ]
    for y, lx, rx in left_wing_spans:
        for x in range(lx, rx + 1):
            if x == lx or y == 2:
                wc = pal.c("coolwhite", 1) if y > 7 else pal.c("white", 6)
            elif y <= 5 and x < lx + 4:
                wc = pal.c("white", 6)
            elif (x + y) % 3 == 0 and y > 6:
                wc = pal.c("coolwhite", 2)  # feather groove
            elif y > 11:
                wc = pal.c("coolwhite", 3)
            else:
                wc = pal.c("white", 5)
            cv.set(x, y, wc)
    # Individual scalloped primary feather tips on left wing outer edge
    for fx, fy in [(10, 6), (11, 9), (12, 11), (14, 13), (15, 15)]:
        cv.set(fx, fy, pal.c("coolwhite", 1))

    # Sweeping Right Wing (x=26..37, y=1..16) — slightly higher dramatic Nike sweep!
    right_wing_spans = [
        (1, 32, 35),
        (2, 30, 36),
        (3, 29, 37),
        (4, 28, 37),
        (5, 27, 36),
        (6, 26, 36),
        (7, 26, 35),
        (8, 26, 35),
        (9, 26, 34),
        (10, 26, 33),
        (11, 27, 33),
        (12, 27, 32),
        (13, 27, 31),
        (14, 28, 30),
    ]
    for y, lx, rx in right_wing_spans:
        for x in range(lx, rx + 1):
            if x == rx:
                wc = pal.c("coolwhite", 0)
            elif y <= 3 and x < rx - 1:
                wc = pal.c("white", 6 if x < 34 else 5)
            elif (x - y) % 3 == 0 and y > 5:
                wc = pal.c("coolwhite", 1)  # shaded feather tier
            elif x >= rx - 2 or y > 10:
                wc = pal.c("coolwhite", 2)
            else:
                wc = pal.c("white", 4)
            cv.set(x, y, wc)

    # Headless Classical Draped Torso & Striding Legs (x=19..28, y=8..25)
    torso_rows = [
        (8, 22, 25),   # sculpted collarbone / classical neck break
        (9, 20, 27),   # shoulders
        (10, 20, 27),  # chest
        (11, 20, 26),
        (12, 21, 26),  # waist
        (13, 21, 26),
        (14, 20, 27),  # hips & wind-blown chiton knot
        (15, 20, 27),
        (16, 19, 28),  # striding thigh & billowing drapery
        (17, 19, 28),
        (18, 19, 27),
        (19, 20, 27),
        (20, 20, 27),
        (21, 20, 26),
        (22, 20, 26),
        (23, 20, 27),
        (24, 19, 28),  # sculpted circular marble socle base
        (25, 19, 28),
    ]
    for y, lx, rx in torso_rows:
        for x in range(lx, rx + 1):
            if x == lx:
                tc = pal.c("coolwhite", 2) if y > 12 else pal.c("white", 5)
            elif x == rx:
                tc = pal.c("coolwhite", 0)
            elif y == 8:
                tc = pal.c("white", 6 if x < 24 else 4)
            elif y >= 24:
                tc = pal.c("white", 5 if x < 23 else 3) if y == 24 else pal.c("coolwhite", 2 if x < 24 else 1)
            else:
                # Diagonal classical drapery ridges & valleys
                fold = (x + y) % 3
                if x <= 22:
                    tc = pal.c("white", 6 if fold == 0 else 5)
                elif x <= 25:
                    tc = pal.c("white", 4) if fold == 0 else pal.c("coolwhite", 3)
                else:
                    tc = pal.c("coolwhite", 2 if fold == 0 else 1)
            cv.set(x, y, tc)

    # --- 4. Side Velvet Ropes + Foreground Brass Stanchions + Foreground Draped Rope ---
    # Left & Right side ropes connecting back stanchions to front stanchions
    draw_velvet_rope(cv, pal, 6, 20, 5, 31, 3.0, thick=True)
    draw_velvet_rope(cv, pal, 41, 20, 42, 31, 3.0, thick=True)

    # Front-left (x=5..6, y=29..45) & front-right (x=41..42, y=29..45) brass stanchions
    draw_stanchion(cv, pal, 5, 29, 45)
    draw_stanchion(cv, pal, 41, 29, 45)

    # Lush foreground crimson velvet rope sweeping in front of the marble base!
    draw_velvet_rope(cv, pal, 7, 31, 40, 31, 8.2, thick=True)

    return cv.im


# ---------------------------------------------------------------------------
# 4. sp-ogv2-sf-stasis-pod.png (32x48, floor)
# ---------------------------------------------------------------------------
def build_sf_stasis_pod(pal: Palette) -> Image.Image:
    cv = Canvas(32, 48)

    # Ground contact shadow
    cv.hline(4, 28, 46, pal.c("ink", 0))
    cv.hline(5, 27, 45, pal.c("kuro", 0))

    # --- 1. Overhead Ribbed Coolant Umbilical Hoses (y=1..7) ---
    for hx, dir_x in [(9, 1), (22, -1)]:
        cv.vline(hx, 1, 4, pal.c("kuro", 1))
        cv.vline(hx + dir_x, 1, 4, pal.c("kawara", 3))
        cv.set(hx, 2, pal.c("teal", 4))  # glowing cryo-flow collar
    # Curved side manifold pipes entering upper dome
    cv.line(5, 8, 8, 4, pal.c("kawara", 2))
    cv.line(5, 9, 8, 5, pal.c("kuro", 1))
    cv.line(26, 8, 23, 4, pal.c("kuro", 1))
    cv.line(26, 9, 23, 5, pal.c("kuro", 0))

    # --- 2. Domed Octagonal Titanium Cap (x=6..25, y=3..13) ---
    cap_spans = [
        (3, 11, 20),
        (4, 9, 22),
        (5, 7, 24),
        (6, 6, 25),
        (7, 6, 25),
        (8, 6, 25),
        (9, 6, 25),
        (10, 6, 25),
        (11, 6, 25),
        (12, 7, 24),
        (13, 10, 21),  # 3/4 elliptical front lip dipping down!
    ]
    for y, lx, rx in cap_spans:
        for x in range(lx, rx + 1):
            if x == lx or y == 3:
                sc = pal.c("steel", 1) if x == lx and y > 6 else pal.c("steel", 5)
            elif x == rx:
                sc = pal.c("kuro", 0)
            elif y <= 6:
                # 3/4 top octagonal bevel plane
                if x < 14:
                    sc = pal.c("steel", 6 if y <= 5 else 5)
                elif x < 20:
                    sc = pal.c("steel", 4)
                else:
                    sc = pal.c("kawara", 3)
            elif y >= 11:
                # Heavy metallic collar band
                sc = pal.c("kawara", 4 if x < 14 else (2 if x < 21 else 1))
            else:
                if x < 12:
                    sc = pal.c("steel", 5)
                elif x < 18:
                    sc = pal.c("steel", 3)
                elif x < 22:
                    sc = pal.c("kawara", 2)
                else:
                    sc = pal.c("kawara", 1)
            cv.set(x, y, sc)

    # Panel seam lines & status beacons on titanium cap
    cv.vline(12, 5, 11, pal.c("kawara", 2))
    cv.vline(19, 5, 11, pal.c("kuro", 1))
    cv.hline(9, 10, 9, pal.c("orange", 4))
    cv.set(9, 9, pal.c("yellow", 5))
    cv.hline(21, 22, 9, pal.c("teal", 4))

    # --- 3. Glowing Cyan-Green Cylindrical Bio-Fluid Chamber (x=6..25, y=12..34) ---
    for y in range(12, 35):
        # Skip pixels already occupied by front cap lip at y=12..13
        for x in range(7, 25):
            if y == 12 and 7 <= x <= 24 and cv.get(x, y) != TRANSPARENT:
                continue
            if y == 13 and 10 <= x <= 21:
                continue
            # Cylindrical horizontal shading + vertical ceiling glow
            dx = abs(x - 15.0)
            if x == 7 or x == 24:
                fc = pal.c("teal", 0) if x == 24 else pal.c("teal", 1)
            elif dx > 6.5:
                fc = pal.c("teal", 1) if x > 15 else pal.c("teal", 2)
            elif dx > 4.0:
                fc = pal.c("teal", 3 if y < 26 else 2)
            elif dx > 1.8:
                fc = pal.c("teal", 4 if y < 28 else 3)
            else:
                fc = pal.c("teal", 5 if y < 22 else 4)
            # Top internal cryo-lamp bloom
            if y <= 15 and 11 <= x <= 20:
                fc = pal.c("glass", 6) if 13 <= x <= 18 else pal.c("teal", 5)
            cv.set(x, y, fc)

    # Side armored reinforcement struts (x=6 and x=25) with clamps
    for y in range(12, 34):
        cv.set(6, y, pal.c("steel", 3 if y % 7 != 0 else 5))
        cv.set(25, y, pal.c("kuro", 1 if y % 7 != 0 else 3))
    for cy in (19, 27):
        cv.set(5, cy, pal.c("steel", 2))
        cv.set(7, cy, pal.c("kawara", 3))
        cv.set(24, cy, pal.c("kuro", 1))
        cv.set(26, cy, pal.c("kuro", 0))

    # Mysterious Suspended Bio-Core / Curled Specimen Silhouette (x=12..19, y=16..28)
    # Top & bottom neural suspension tendrils
    cv.vline(15, 14, 16, pal.c("teal", 2))
    cv.set(16, 15, pal.c("teal", 2))
    cv.vline(16, 27, 31, pal.c("teal", 1))
    cv.set(15, 29, pal.c("teal", 2))
    specimen_pixels = [
        (17, 13, 17, [2, 1, 1, 1, 2]),         # cranial dome
        (18, 12, 18, [2, 1, 0, 0, 1, 1, 2]),
        (19, 12, 18, [1, 0, 0, 1, 0, 1, 2]),
        (20, 13, 18, [1, 0, 9, 9, 1, 2]),      # 9 = glowing bioluminescent heart!
        (21, 13, 17, [1, 9, 8, 1, 2]),
        (22, 13, 16, [1, 0, 1, 2]),
        (23, 14, 17, [1, 0, 1, 2]),            # curled tail / spine
        (24, 15, 18, [1, 0, 1, 2]),
        (25, 15, 17, [2, 1, 2]),
        (26, 14, 16, [2, 2, 3]),
    ]
    for y, lx, rx, vals in specimen_pixels:
        for i, v in enumerate(vals):
            px = lx + i
            if v == 9:
                cv.set(px, y, pal.c("yellow", 5))
            elif v == 8:
                cv.set(px, y, pal.c("pink", 4))
            else:
                cv.set(px, y, pal.c("teal", v))

    # Rising cryo-bubble pixels & crisp curved glass specular reflection
    cv.vline(9, 14, 31, pal.c("glass", 6))
    cv.vline(9, 15, 21, pal.c("white", 6))
    cv.vline(22, 16, 29, pal.c("teal", 4))
    for bx, by, bc in [
        (11, 30, pal.c("teal", 5)),
        (10, 25, pal.c("white", 6)),
        (11, 19, pal.c("glass", 6)),
        (20, 28, pal.c("teal", 5)),
        (19, 23, pal.c("white", 6)),
        (18, 16, pal.c("white", 6)),
    ]:
        cv.set(bx, by, bc)

    # --- 4. Flared Octagonal Tech Base & Glowing Status Console (x=3..28, y=32..45) ---
    # Curved 3/4 lower containment ring (y=32..35)
    cv.hline(7, 24, 32, pal.c("teal", 4))
    cv.hline(10, 21, 32, pal.c("teal", 2))
    cv.hline(6, 25, 33, pal.c("steel", 4))
    cv.hline(10, 21, 33, pal.c("steel", 5))
    cv.hline(5, 26, 34, pal.c("kawara", 2))
    cv.hline(5, 26, 35, pal.c("kuro", 1))

    # Flared armored stabilizer apron & side fins (x=3..28, y=36..45)
    for y in range(36, 46):
        spread = min(2, (y - 35) // 2)
        lx, rx = 5 - spread, 26 + spread
        for x in range(lx, rx + 1):
            if x == lx:
                bc = pal.c("steel", 1)
            elif x == lx + 1:
                bc = pal.c("steel", 4)
            elif x == rx:
                bc = pal.c("kuro", 0)
            elif x >= rx - 2:
                bc = pal.c("kuro", 1)
            elif x < 9:
                bc = pal.c("steel", 3 if y % 2 == 0 else 1)  # left cooling vents
            elif x > 22:
                bc = pal.c("kawara", 1 if y % 2 == 0 else 0)  # right cooling vents
            else:
                bc = pal.c("kuro", 2)
            cv.set(x, y, bc)

    # Protruding front 3/4 status console (x=9..22, y=35..44)
    cv.rect(9, 35, 22, 44, pal.c("kuro", 1))
    cv.hline(10, 21, 35, pal.c("steel", 4))
    cv.vline(9, 36, 43, pal.c("steel", 3))
    cv.vline(22, 36, 43, pal.c("kuro", 0))
    cv.hline(9, 22, 44, pal.c("kuro", 0))
    # Recessed bio-monitor screen (x=11..20, y=37..41)
    cv.rect(11, 37, 20, 41, pal.c("ink", 0))
    # Glowing green ECG bio-wave + amber status readout
    cv.set(12, 39, pal.c("foliage", 4))
    cv.set(13, 39, pal.c("foliage", 5))
    cv.set(14, 38, pal.c("foliage", 6))
    cv.set(15, 40, pal.c("foliage", 5))
    cv.set(16, 39, pal.c("foliage", 5))
    cv.hline(18, 19, 38, pal.c("orange", 4))
    cv.hline(18, 19, 40, pal.c("teal", 4))
    # Glowing micro-button bank at y=42..43
    cv.set(11, 42, pal.c("foliage", 5))
    cv.set(13, 42, pal.c("teal", 4))
    cv.set(15, 42, pal.c("teal", 5))
    cv.set(18, 42, pal.c("orange", 4))
    cv.set(20, 42, pal.c("orange", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 5. sp-ogv2-sf-holo-console.png (48x32, floor)
# ---------------------------------------------------------------------------
def build_sf_holo_console(pal: Palette) -> Image.Image:
    cv = Canvas(48, 32)

    # --- 1. Ground Shadow & Sculpted Octagonal Undercarriage (y=21..30) ---
    cv.hline(8, 40, 30, pal.c("ink", 0))
    cv.hline(6, 41, 29, pal.c("pavement", 0))

    # Splayed heavy octagonal pedestal & stabilizer legs (y=24..29, x=7..40)
    for y in range(24, 30):
        for x in range(8, 40):
            # Cut open bays between left foot (8..15), center core (18..29), right foot (32..39)
            if y >= 27 and (15 < x < 19 or 28 < x < 32):
                continue
            if x < 15:
                pc = pal.c("steel", 3 if x < 11 else 2) if y < 28 else pal.c("kuro", 2)
            elif x <= 29:
                pc = pal.c("kuro", 1 if 20 <= x <= 27 else 2)
            else:
                pc = pal.c("kuro", 1 if x < 36 else 0)
            cv.set(x, y, pc)
    # Power conduit ribs & status LED on center pedestal
    cv.hline(20, 27, 26, pal.c("kawara", 3))
    cv.set(21, 26, pal.c("teal", 4))
    cv.set(26, 26, pal.c("orange", 4))
    cv.hline(8, 14, 29, pal.c("kuro", 0))
    cv.hline(19, 28, 29, pal.c("kuro", 0))
    cv.hline(33, 39, 29, pal.c("kuro", 0))

    # --- 2. Angled Dark-Gunmetal 3/4 Octagonal Console Deck & Rim (y=12..24, x=3..44) ---
    def oct_bounds(y: int) -> tuple[int, int]:
        if y <= 16:
            d = (16 - y) * 2
            return 3 + d, 44 - d
        if y <= 18:
            return 3, 44
        d = (y - 18) * 2
        return 3 + d, 44 - d

    # Vertical front-3-facets skirt below tabletop (y=19..24)
    for y in range(19, 25):
        shift = max(0, y - 22)
        lx, rx = 3 + shift, 44 - shift
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 24:
                sc = pal.c("kuro", 0)
            elif x < 11:
                # Front-left angled facet (lit)
                sc = pal.c("kawara", 3 if y < 22 else 2)
            elif x <= 36:
                # Front-center facet with glowing cyan seam at y=23
                sc = pal.c("teal", 4 if 15 <= x <= 32 else 3) if y == 23 else pal.c("kuro", 2)
            else:
                # Front-right angled facet (deep shadow)
                sc = pal.c("kuro", 1 if y < 22 else 0)
            cv.set(x, y, sc)

    # 3/4 Octagonal Tabletop Surface (y=12..22)
    for y in range(12, 23):
        lx, rx = oct_bounds(y)
        for x in range(lx, rx + 1):
            is_outer = x == lx or x == rx or y == 12 or y == 22
            is_bevel = x == lx + 1 or x == rx - 1 or y == 13 or y == 21
            if is_outer:
                if y <= 16 and x < 34:
                    tc = pal.c("steel", 4 if x < 24 else 3)
                else:
                    tc = pal.c("kuro", 0)
            elif is_bevel:
                if y <= 16 and x < 28:
                    tc = pal.c("steel", 5)
                elif y == 21:
                    tc = pal.c("kawara", 3 if x < 26 else 2)
                else:
                    tc = pal.c("kawara", 2)
            else:
                tc = pal.c("kuro", 2 if (x + y) % 7 != 0 else 3)
            cv.set(x, y, tc)

    # Console radial panel seams
    cv.line(12, 13, 17, 15, pal.c("kuro", 1))
    cv.line(35, 13, 30, 15, pal.c("kuro", 1))
    cv.line(12, 21, 17, 19, pal.c("kuro", 1))
    cv.line(35, 21, 30, 19, pal.c("kuro", 1))

    # Glowing button banks on 4 octagonal operator stations
    # Left station (x=6..13, y=15..18)
    cv.hline(7, 11, 16, pal.c("teal", 4))
    cv.set(8, 16, pal.c("white", 6))
    cv.hline(7, 10, 17, pal.c("blue", 4))
    cv.set(12, 17, pal.c("orange", 4))
    # Right station (x=34..41, y=15..18)
    cv.hline(36, 40, 16, pal.c("orange", 4))
    cv.set(38, 16, pal.c("yellow", 5))
    cv.hline(36, 39, 17, pal.c("foliage", 5))
    cv.set(40, 17, pal.c("teal", 4))
    # Front-left (x=12..18, y=19..20) & Front-right (x=29..35, y=19..20)
    for bx, col in [
        (13, pal.c("teal", 5)),
        (15, pal.c("glass", 6)),
        (17, pal.c("yellow", 4)),
        (30, pal.c("teal", 4)),
        (32, pal.c("orange", 5)),
        (34, pal.c("red", 4)),
    ]:
        cv.set(bx, 20, col)

    # Central Recessed Holo-Emitter Ring (center 23.5, 17.0, rx=7.5, ry=3.2)
    for y in range(14, 21):
        for x in range(16, 32):
            d = math.hypot((x - 23.5) / 7.5, (y - 17.0) / 3.2)
            if d <= 1.05:
                if d > 0.82:
                    ec = pal.c("steel", 4 if y < 17 else 2)
                elif d > 0.55:
                    ec = pal.c("teal", 4)
                elif d > 0.30:
                    ec = pal.c("glass", 6)
                else:
                    ec = pal.c("white", 6)
                cv.set(x, y, ec)

    # --- 3. Floating 3D Cyan/Blue Ringed Planet & Orbital Trajectory Hologram (y=1..17) ---
    # Vertical scanline projection rays rising out of emitter ring
    for rx, y_top, col in [
        (18, 11, pal.c("blue", 3)),
        (20, 10, pal.c("glass", 4)),
        (22, 12, pal.c("glass", 5)),
        (25, 12, pal.c("teal", 4)),
        (27, 10, pal.c("glass", 4)),
        (29, 11, pal.c("blue", 3)),
    ]:
        for y in range(y_top, 17, 2):
            cv.set(rx, y, col)

    def draw_orbit_ellipse(
        rx: float, ry: float, tilt_deg: float, front: bool, col_main: RGBA, col_hi: RGBA
    ) -> None:
        ang_rad = math.radians(tilt_deg)
        ca, sa = math.cos(ang_rad), math.sin(ang_rad)
        for step in range(120):
            th = (step / 120.0) * 2.0 * math.pi
            # sin(th) >= 0 is foreground (lower y on screen), < 0 is background
            is_fg = math.sin(th) >= 0.0
            if is_fg != front:
                continue
            ex = rx * math.cos(th)
            ey = ry * math.sin(th)
            px = int(round(23.5 + ex * ca - ey * sa))
            py = int(round(7.8 + ex * sa + ey * ca))
            cv.set(px, py, col_hi if (front and abs(math.cos(th)) < 0.65) else col_main)

    # Back halves of wide orbital trajectory & inner planetary ring
    draw_orbit_ellipse(14.5, 4.0, -9.0, False, pal.c("blue", 3), pal.c("glass", 4))
    draw_orbit_ellipse(9.5, 2.7, -12.0, False, pal.c("glass", 4), pal.c("teal", 4))

    # 3D Holographic Planet Sphere (center 23.5, 7.5, radius 4.5)
    for y in range(3, 13):
        for x in range(19, 29):
            d = math.hypot(x - 23.5, y - 7.5)
            if d <= 4.55:
                # Top-left lit holographic wireframe + scanline bands
                lit = (23.5 - x) * 0.45 + (7.5 - y) * 0.55
                if d > 3.7:
                    pc = pal.c("glass", 5) if lit > 0 else pal.c("blue", 3)
                elif lit > 1.8:
                    pc = pal.c("white", 6) if lit > 2.6 else pal.c("glass", 6)
                elif y % 2 == 0:
                    pc = pal.c("teal", 4 if lit > -0.5 else 3)
                else:
                    pc = pal.c("blue", 5 if lit > -0.5 else 4)
                cv.set(x, y, pc)

    # Front halves of inner planetary ring & wide orbital trajectory (sweeping across planet!)
    draw_orbit_ellipse(9.5, 2.7, -12.0, True, pal.c("teal", 4), pal.c("white", 6))
    draw_orbit_ellipse(14.5, 4.0, -9.0, True, pal.c("blue", 4), pal.c("glass", 6))

    # Orbiting target reticle & moon blip + floating holographic data cards
    cv.set(9, 10, pal.c("orange", 5))
    cv.set(10, 10, pal.c("yellow", 5))
    cv.set(37, 5, pal.c("white", 6))
    cv.set(38, 5, pal.c("teal", 5))
    # Mini floating holo-HUD bars on left (x=7..11, y=3..6) and right (x=36..40, y=8..11)
    cv.hline(7, 10, 3, pal.c("glass", 5))
    cv.hline(7, 9, 5, pal.c("teal", 4))
    cv.hline(37, 40, 9, pal.c("glass", 5))
    cv.hline(38, 40, 11, pal.c("teal", 4))

    return cv.im


# ---------------------------------------------------------------------------
# 6. sp-ogv2-sf-reactor-core.png (48x48, floor)
# ---------------------------------------------------------------------------
def build_sf_reactor_core(pal: Palette) -> Image.Image:
    cv = Canvas(48, 48)

    # --- 1. Ground Shadow & Heavy Industrial Octagonal Hazard Base (x=5..42, y=28..45) ---
    cv.hline(5, 43, 46, pal.c("ink", 0))
    cv.hline(4, 43, 45, pal.c("pavement", 0))

    # 3/4 Octagonal Base Platform Deck (y=28..37)
    for y in range(28, 38):
        chamfer = max(0, 33 - y) * 2
        lx, rx = 5 + chamfer, 42 - chamfer
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 28:
                bc = pal.c("kuro", 1) if x < 24 else pal.c("kuro", 0)
            elif y <= 30:
                bc = pal.c("steel", 4 if x < 24 else 3)
            else:
                bc = pal.c("kawara", 2 if (x + y) % 5 != 0 else 3)
            cv.set(x, y, bc)

    # Recessed Glowing Reactor Containment Pit in base center (x=13..34, y=29..35)
    for y in range(29, 36):
        for x in range(13, 35):
            d = math.hypot((x - 23.5) / 10.5, (y - 32.0) / 3.2)
            if d <= 1.0:
                if d > 0.78:
                    pc = pal.c("kuro", 0)
                elif d > 0.52:
                    pc = pal.c("blue", 3)
                else:
                    pc = pal.c("glass", 5 if d < 0.3 else 4)
                cv.set(x, y, pc)

    # Vertical Octagonal Base Apron with Yellow-and-Dark Hazard Stripes (y=37..44, x=5..42)
    for y in range(37, 45):
        shift = 1 if y == 44 else 0
        lx, rx = 5 + shift, 42 - shift
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 44:
                ac = pal.c("kuro", 0)
            elif y == 37:
                ac = pal.c("steel", 4 if x < 14 else (3 if x <= 33 else 1))
            elif 38 <= y <= 41:
                # Diagonal hazard stripes across all 3 visible octagonal facets!
                is_yellow = ((x + y) % 4) < 2
                if x < 13:
                    ac = pal.c("yellow", 5) if is_yellow else pal.c("kuro", 1)
                elif x <= 34:
                    ac = pal.c("yellow", 4) if is_yellow else pal.c("kuro", 1)
                else:
                    ac = pal.c("yellow", 2) if is_yellow else pal.c("kuro", 0)
            else:
                ac = pal.c("kuro", 2 if x < 13 else (1 if x <= 34 else 0))
            cv.set(x, y, ac)

    # --- 2. Armored Magnetic Containment Coils & Upper Yoke (x=6..41, y=2..34) ---
    # Upper 3/4 Toroidal Magnetic Crown (x=13..34, y=2..10)
    crown_spans = [
        (2, 18, 29),
        (3, 15, 32),
        (4, 13, 34),
        (5, 13, 34),
        (6, 13, 34),
        (7, 14, 33),
        (8, 15, 32),
        (9, 17, 30),
        (10, 20, 27),
    ]
    for y, lx, rx in crown_spans:
        for x in range(lx, rx + 1):
            if x == lx:
                cc = pal.c("steel", 2)
            elif x == rx:
                cc = pal.c("kuro", 0)
            elif y <= 4:
                cc = pal.c("steel", 6 if x < 22 else (4 if x < 29 else 2))
            elif y >= 8:
                # Bottom emitter ring glowing blue from plasma reflection
                cc = pal.c("glass", 5) if (y == 10 and 21 <= x <= 26) else pal.c("blue", 4 if y >= 9 else 2)
            else:
                if (x in (17, 18, 29, 30)) and 5 <= y <= 7:
                    # Copper induction coil lugs on crown
                    cc = pal.c("orange", 4 if x < 24 else 3)
                elif x < 21:
                    cc = pal.c("steel", 5)
                elif x < 28:
                    cc = pal.c("steel", 3)
                else:
                    cc = pal.c("kawara", 1)
            cv.set(x, y, cc)

    # Left (x=6..15) & Right (x=32..41) Curved C-Shaped Magnetic Containment Coils (y=7..33)
    for y in range(7, 34):
        # Bow outward smoothly around y=19.5 for powerful curved silhouette
        curve = int(round(3.2 * math.sin(((y - 7) / 26.0) * math.pi)))
        # Left coil arm
        llx = 9 - curve
        lrx = 15 - (curve // 2)
        for x in range(llx, lrx + 1):
            is_coil_band = y in (12, 13, 18, 19, 20, 25, 26)
            if x == llx:
                col = pal.c("steel", 1)
            elif x == llx + 1:
                col = pal.c("orange", 5) if is_coil_band else pal.c("steel", 6)
            elif x == lrx:
                # Inner edge lit by blazing plasma core!
                col = pal.c("glass", 5) if 13 <= y <= 25 else pal.c("steel", 3)
            elif is_coil_band:
                col = pal.c("orange", 3 if x > llx + 2 else 4)
            elif y in (14, 21, 27):
                col = pal.c("kuro", 1)
            else:
                col = pal.c("steel", 4 if x <= llx + 2 else 2)
            cv.set(x, y, col)

        # Right coil arm
        rlx = 32 + (curve // 2)
        rrx = 38 + curve
        for x in range(rlx, rrx + 1):
            is_coil_band = y in (12, 13, 18, 19, 20, 25, 26)
            if x == rrx:
                col = pal.c("kuro", 0)
            elif x == rlx:
                # Inner edge facing plasma core!
                col = pal.c("glass", 6 if 15 <= y <= 23 else 4)
            elif x == rlx + 1 and 13 <= y <= 25:
                col = pal.c("blue", 4) if not is_coil_band else pal.c("yellow", 4)
            elif is_coil_band:
                col = pal.c("orange", 3 if x < rrx - 2 else 2)
            elif y in (14, 21, 27):
                col = pal.c("kuro", 0)
            else:
                col = pal.c("kawara", 3 if x < rrx - 2 else 1)
            cv.set(x, y, col)

    # Inner Magnetic Emitter Prongs gripping the field (left & right)
    for py in (13, 19, 25):
        cv.hline(13, 15, py, pal.c("steel", 5))
        cv.set(15, py, pal.c("glass", 6))
        cv.hline(32, 34, py, pal.c("steel", 4))
        cv.set(32, py, pal.c("glass", 6))

    # --- 3. Blazing Blue-White Plasma Core Sphere & Energy Arcs (center 23.5, 19.5) ---
    for y in range(10, 30):
        for x in range(14, 34):
            dx = x - 23.5
            dy = y - 19.5
            ang = math.atan2(dy, dx)
            # Subtle 6-lobe magnetic plasma ripple for organic blazing silhouette
            ripple = 0.55 * math.cos(6.0 * ang)
            r = math.hypot(dx, dy) - ripple
            if r <= 2.8:
                pc = pal.c("white", 6)
            elif r <= 4.3:
                pc = pal.c("coolwhite", 5)
            elif r <= 5.8:
                pc = pal.c("glass", 6)
            elif r <= 7.2:
                pc = pal.c("glass", 5) if (x + y) % 2 == 0 else pal.c("blue", 5)
            elif r <= 8.5:
                pc = pal.c("blue", 4 if r < 7.9 else 3)
            else:
                continue
            cv.set(x, y, pc)

    # Crackling high-energy plasma filaments snapping to crown, pit, and side prongs
    arcs = [
        [(23, 11), (22, 10), (23, 9)],
        [(24, 28), (25, 30), (24, 32)],
        [(15, 19), (16, 18), (17, 19)],
        [(32, 19), (31, 20), (30, 19)],
        [(15, 13), (17, 14)],
        [(32, 13), (30, 14)],
        [(15, 25), (17, 24)],
        [(32, 25), (30, 24)],
    ]
    for pts in arcs:
        for i, (ax, ay) in enumerate(pts):
            cv.set(ax, ay, pal.c("white", 6) if i == 0 else pal.c("glass", 6))

    # --- 4. Foreground 3/4 Industrial Safety Handrail (x=4..43, y=31..46) ---
    # Side angled rails: Left (5,32)->(13,36), Right (42,32)->(34,36)
    cv.line(5, 32, 13, 36, pal.c("steel", 5))
    cv.line(5, 33, 13, 37, pal.c("steel", 2))
    cv.line(5, 36, 13, 40, pal.c("steel", 3))
    cv.line(42, 32, 34, 36, pal.c("steel", 4))
    cv.line(42, 33, 34, 37, pal.c("kuro", 1))
    cv.line(42, 36, 34, 40, pal.c("kawara", 2))

    # Front horizontal top-rail (y=36..37) & mid knee-rail (y=40) — hazard stripes stay visible!
    cv.hline(13, 34, 36, pal.c("steel", 6))
    cv.hline(25, 34, 36, pal.c("steel", 5))
    cv.hline(13, 34, 37, pal.c("steel", 2))
    cv.hline(13, 34, 40, pal.c("steel", 4))

    # 5 Vertical safety stanchion posts around the octagonal perimeter
    for px, py_top, py_bot, lit in [
        (5, 31, 42, True),
        (13, 35, 46, True),
        (24, 36, 46, True),
        (34, 35, 46, False),
        (42, 31, 42, False),
    ]:
        cv.vline(px, py_top, py_bot, pal.c("steel", 5 if lit else 3))
        cv.vline(px + 1, py_top + 1, py_bot, pal.c("kuro", 1 if lit else 0))
        # Yellow safety collar cap on each post
        cv.set(px, py_top, pal.c("yellow", 5 if lit else 3))
        cv.set(px + 1, py_top, pal.c("orange", 3 if lit else 2))
        # Bolted floor flange
        cv.hline(px - 1, px + 2, py_bot, pal.c("kuro", 1))

    return cv.im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    pal = Palette(PALETTE_PATH)

    targets = [
        ("sp-ogv2-gallery-triptych.png", build_gallery_triptych(pal)),
        ("sp-ogv2-gallery-vitrine.png", build_gallery_vitrine(pal)),
        ("sp-ogv2-gallery-statue-ropes.png", build_gallery_statue_ropes(pal)),
        ("sp-ogv2-sf-stasis-pod.png", build_sf_stasis_pod(pal)),
        ("sp-ogv2-sf-holo-console.png", build_sf_holo_console(pal)),
        ("sp-ogv2-sf-reactor-core.png", build_sf_reactor_core(pal)),
    ]

    for filename, img in targets:
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        print(f"Saved {out_path} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
