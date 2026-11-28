#!/usr/bin/env python3
"""Worker OGv2 P5-06: Sengoku Battlefield Encampment Props (6 sprites, pure 1-pass).

Generates 6 authentic 16px-grid 3/4 top-down Sengoku warlord camp props (`陣幕・幟旗・篝火・竹束・馬繋ぎ・陣鐘`)
for `sengoku_edo` into `tiledata/historical-ogv2-phase5/pieces/`, strictly locked to `fable-city.json`
(pv=0, av=0, pure_black=0, zero English letters):
  1. se-ogv2-jinmaku-curtain.png    (64x32) - Warlord camp striped cloth screen with 3 geometric mon crests
  2. se-ogv2-nobori-banner-row.png  (48x48) - Trio of tall vertical samurai battle banners on timber rack
  3. se-ogv2-kagaribi-brazier.png   (32x32) - Iron tripod night-watch fire basket with logs & blazing sparks
  4. se-ogv2-bamboo-taba-shield.png (48x32) - Matchlock defense bamboo bundles (`竹束`) & pavise shields (`置盾`)
  5. se-ogv2-horse-tether-trough.png(48x32) - Timber warhorse hitching rail, clear water trough & straw bales
  6. se-ogv2-camp-war-gong.png      (32x48) - Cross-braced timber rack with bronze war gong, camp drum & mallet
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "historical-ogv2-phase5" / "pieces"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


class PaletteBank:
    """Strict accessor for `fable-city.json` ramps (guarantees pv=0 and pure_black=0)."""

    def __init__(self, path: Path) -> None:
        raw = json.loads(path.read_text(encoding="utf-8"))
        self.ramps: dict[str, list[RGBA]] = {}
        for name, hex_list in raw["ramps"].items():
            ramp: list[RGBA] = []
            for h in hex_list:
                s = h.strip()
                rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black forbidden in ramp {name}")
                ramp.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = ramp

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    """Integer-grid RGBA pixel canvas with strictly binary alpha (0 or 255)."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y][x][3] == 0:
            self.buf[y][x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, *, empty_only: bool = False) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    if empty_only:
                        self.px_if_empty(x, y, col)
                    else:
                        self.px(x, y, col)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat: list[RGBA] = []
        for row in self.buf:
            flat.extend(row)
        im.putdata(flat)
        path.parent.mkdir(parents=True, exist_ok=True)
        im.save(path, format="PNG")


# ---------------------------------------------------------------------------
# 1. se-ogv2-jinmaku-curtain.png (64x32)
# ---------------------------------------------------------------------------
def build_jinmaku_curtain(pal: PaletteBank) -> Canvas:
    cv = Canvas(64, 32)
    sh_deep = pal.c("ink", 0)
    sh_soft = pal.c("pavement", 0)

    # 3/4 ground contact shadow beneath curtain hem, posts, and guy-pegs
    cv.hline(8, 56, 26, sh_deep)
    cv.hline(7, 57, 27, sh_deep)
    cv.hline(9, 55, 28, sh_soft)
    # Guy-peg shadow pads (front-left, front-right, and mid-front anchors)
    cv.rect(2, 26, 6, 28, sh_soft)
    cv.rect(58, 26, 62, 28, sh_soft)
    cv.rect(21, 28, 25, 29, sh_soft)
    cv.rect(39, 28, 43, 29, sh_soft)

    # Left and right diagonal guy-ropes (`張り綱`) & angled wooden pegs (`杭`)
    cv.line(8, 7, 3, 24, pal.c("straw", 3))
    cv.line(8, 8, 4, 24, pal.c("straw", 1))
    cv.px(6, 13, pal.c("straw", 4))
    cv.px(5, 17, pal.c("straw", 4))
    # Left wooden ground stake
    cv.line(2, 23, 4, 27, pal.c("wood", 2))
    cv.line(3, 22, 4, 26, pal.c("cedar", 4))
    cv.px(2, 22, pal.c("cedar", 5))
    cv.px(4, 27, pal.c("wood", 0))

    # Right guy-rope & wooden ground stake
    cv.line(55, 7, 60, 24, pal.c("straw", 3))
    cv.line(55, 8, 59, 24, pal.c("straw", 1))
    cv.px(57, 13, pal.c("straw", 4))
    cv.px(58, 17, pal.c("straw", 4))
    cv.line(61, 23, 59, 27, pal.c("wood", 1))
    cv.line(60, 22, 59, 26, pal.c("cedar", 4))
    cv.px(61, 22, pal.c("cedar", 5))
    cv.px(59, 27, pal.c("wood", 0))

    # Three curtain bays between 4 black-lacquered posts:
    # Posts at x=8..9, 23..24, 39..40, 54..55
    bays = [(10, 22), (25, 38), (41, 53)]
    for bx0, bx1 in bays:
        mid_x = (bx0 + bx1) / 2.0
        half_w = (bx1 - bx0) / 2.0
        for x in range(bx0, bx1 + 1):
            # Subtle catenary sag in the middle of each bay (1px drop) for taut cloth realism
            dist_norm = abs(x - mid_x) / max(1.0, half_w)
            sag = 1 if dist_norm < 0.45 else 0

            # Vertical cloth wave/fold shading (lit left-center, shaded near posts & subtle pleat)
            pleat = ((x - bx0) % 4)
            near_left = (x == bx0)
            near_right = (x == bx1)

            # Top braided rope (`綱`) & white cloth loops (`乳`) in 3/4 view (2px top rim)
            y_rope = 5 + sag
            cv.px(x, y_rope, pal.c("straw", 4) if (x % 2 == 0) else pal.c("straw", 2))
            cv.px(x, y_rope + 1, pal.c("straw", 1))
            if (x - bx0) % 3 == 1:
                # Cloth loop (`乳`) wrapping over top rope showing 3/4 top edge
                cv.px(x, y_rope - 1, pal.c("white", 6))
                cv.px(x, y_rope, pal.c("white", 4))
                cv.px(x, y_rope + 1, pal.c("white", 2))

            # Horizontal white & indigo stripes (`白藍段幕`)
            y_start = y_rope + 2
            y_end = 25 + (1 if sag and pleat in (1, 2) else 0)
            for y in range(y_start, y_end + 1):
                rel_y = y - y_start
                # 5 horizontal bands: white(0..3), indigo(4..7), white(8..11), indigo(12..15), white(16..19)
                band = rel_y // 4
                is_indigo = (band in (1, 3))

                if y == y_end:
                    # Bottom hem contour
                    col = pal.c("navy", 0) if is_indigo else pal.c("white", 1)
                elif near_left:
                    col = pal.c("navy", 1) if is_indigo else pal.c("white", 3)
                elif near_right:
                    col = pal.c("navy", 0) if is_indigo else pal.c("white", 1)
                else:
                    if is_indigo:
                        idx = 3 if pleat == 1 else (2 if pleat in (0, 2) else 1)
                        if rel_y % 4 == 0:
                            idx = min(4, idx + 1)
                        col = pal.c("navy", idx)
                    else:
                        idx = 6 if pleat == 1 else (5 if pleat in (0, 2) else 3)
                        if rel_y == 0:
                            idx = 6
                        col = pal.c("white", idx)
                cv.px(x, y, col)

    # Helper to stamp a circular samurai `家紋` medallion (`11x11`, radius 5)
    def draw_mon_medallion(cx: int, cy: int, crest_kind: str) -> None:
        for dy in range(-5, 6):
            for dx in range(-5, 6):
                d2 = dx * dx + dy * dy
                if d2 <= 26:
                    if d2 >= 18:
                        # Outer dark navy crisp border + warm gold inner bezel
                        if d2 >= 22:
                            cv.px(cx + dx, cy + dy, pal.c("navy", 0))
                        else:
                            gold_i = 5 if (dx + dy < 0) else (4 if (dx + dy <= 2) else 2)
                            cv.px(cx + dx, cy + dy, pal.c("yellow", gold_i))
                    else:
                        # Deep indigo medallion interior
                        cv.px(cx + dx, cy + dy, pal.c("navy", 0 if (dx > 1 or dy > 1) else 1))

        if crest_kind == "takeda":
            # Takeda-bishi (`武田菱` — 4 crisp golden diamonds)
            offsets = [(0, -2), (-2, 0), (2, 0), (0, 2)]
            for ox, oy in offsets:
                cv.px(cx + ox, cy + oy, pal.c("yellow", 5))
                cv.px(cx + ox - 1, cy + oy, pal.c("yellow", 4))
                cv.px(cx + ox + 1, cy + oy, pal.c("yellow", 3))
                cv.px(cx + ox, cy + oy - 1, pal.c("yellow", 5))
                cv.px(cx + ox, cy + oy + 1, pal.c("yellow", 3))
            # Crisp dark cross gap separating the 4 diamonds
            for t in range(-3, 4):
                cv.px(cx + t, cy + t, pal.c("navy", 0))
                cv.px(cx + t, cy - t, pal.c("navy", 0))
            # Restore outer ring where diagonals touched
            for ox, oy in [(0, -3), (-3, 0), (3, 0), (0, 3), (-1, -2), (1, -2), (-2, -1), (2, -1),
                           (-2, 1), (2, 1), (-1, 2), (1, 2)]:
                cv.px(cx + ox, cy + oy, pal.c("yellow", 5 if (ox + oy <= 0) else 4))

        elif crest_kind == "mitsudomoe":
            # Mitsudomoe (`三つ巴` — 3 swirling golden commas around central dark vortex)
            comma_heads = [(0, -2), (-2, 1), (2, 1)]
            for hx, hy in comma_heads:
                cv.px(cx + hx, cy + hy, pal.c("yellow", 5))
                cv.px(cx + hx + (1 if hx <= 0 else 0), cy + hy + (1 if hy < 0 else 0), pal.c("yellow", 4))
            # Swirling tails
            cv.px(cx + 1, cy - 3, pal.c("yellow", 4))
            cv.px(cx + 2, cy - 2, pal.c("yellow", 3))
            cv.px(cx - 3, cy + 0, pal.c("yellow", 5))
            cv.px(cx - 2, cy - 1, pal.c("yellow", 4))
            cv.px(cx + 1, cy + 3, pal.c("yellow", 3))
            cv.px(cx + 0, cy + 2, pal.c("yellow", 4))

        elif crest_kind == "rokumonsen":
            # Sanada Six-Coins / Cross-in-Circle (`丸に十文字` bold warlord crest)
            for t in range(-3, 4):
                cv.px(cx + t, cy, pal.c("yellow", 5 if t <= 0 else 4))
                cv.px(cx, cy + t, pal.c("yellow", 5 if t <= 0 else 4))
            cv.px(cx - 1, cy - 1, pal.c("yellow", 4))
            cv.px(cx + 1, cy - 1, pal.c("yellow", 4))
            cv.px(cx - 1, cy + 1, pal.c("yellow", 3))
            cv.px(cx + 1, cy + 1, pal.c("yellow", 3))
            cv.px(cx, cy, pal.c("yellow", 5))

    draw_mon_medallion(16, 16, "takeda")
    draw_mon_medallion(31, 16, "mitsudomoe")
    draw_mon_medallion(47, 16, "rokumonsen")

    # 4 Black-lacquered support posts (`黒漆塗り陣幕串`) with golden giboshi finials
    post_xs = [8, 23, 39, 54]
    for px0 in post_xs:
        # Golden giboshi finial (`擬宝珠`) at y=2..5 showing 3/4 top cap
        cv.px(px0, 2, pal.c("yellow", 5))
        cv.px(px0 + 1, 2, pal.c("yellow", 3))
        cv.px(px0, 3, pal.c("yellow", 5))
        cv.px(px0 + 1, 3, pal.c("yellow", 2))
        cv.px(px0, 4, pal.c("yellow", 4))
        cv.px(px0 + 1, 4, pal.c("yellow", 1))
        # Black-lacquered post shaft (`y=5..26`) with glossy left highlight
        for y in range(5, 27):
            if y in (6, 7):
                # Hemp tie-cord collar around post
                cv.px(px0, y, pal.c("straw", 4))
                cv.px(px0 + 1, y, pal.c("straw", 2))
            elif y >= 25:
                # Iron base ferrule
                cv.px(px0, y, pal.c("steel", 3))
                cv.px(px0 + 1, y, pal.c("kuro", 0))
            else:
                cv.px(px0, y, pal.c("kuro", 3 if (y % 5 != 0) else 5))
                cv.px(px0 + 1, y, pal.c("kuro", 0))

    # Forward guy-ties on middle two posts for extra 3/4 ground footprint
    for mx in (23, 39):
        cv.px(mx, 27, pal.c("straw", 3))
        cv.px(mx - 1, 28, pal.c("wood", 4))
        cv.px(mx, 28, pal.c("wood", 1))

    return cv


# ---------------------------------------------------------------------------
# 2. se-ogv2-nobori-banner-row.png (48x48)
# ---------------------------------------------------------------------------
def build_nobori_banner_row(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 48)
    sh_deep = pal.c("ink", 0)
    sh_soft = pal.c("pavement", 0)

    # Ground contact shadow for 3/4 timber banner rack
    cv.rect(4, 43, 44, 45, sh_deep)
    cv.hline(5, 43, 46, sh_soft)
    cv.hline(3, 44, 44, sh_soft)
    cv.rect(5, 43, 43, 45, sh_deep)

    # --- Rear/Upper horizontal socket rail (`上貫` at y=34..37) in 3/4 view ---
    # Top plane (2px thick, lit cedar)
    cv.hline(6, 41, 34, pal.c("cedar", 5))
    cv.hline(6, 41, 35, pal.c("cedar", 4))
    # Front face (2px thick, shaded wood)
    cv.hline(6, 41, 36, pal.c("wood", 3))
    cv.hline(6, 41, 37, pal.c("wood", 1))

    # Side sled runners (`台木` left x=4..8, right x=39..43, y=35..45) extending forward in 3/4
    for sx in (4, 39):
        # Top slanted plane of sled runner
        for dy in range(0, 9):
            y = 35 + dy
            cv.px(sx, y, pal.c("wood", 1))
            cv.px(sx + 1, y, pal.c("cedar", 5 if dy < 5 else 4))
            cv.px(sx + 2, y, pal.c("cedar", 4 if dy < 5 else 3))
            cv.px(sx + 3, y, pal.c("wood", 2))
            cv.px(sx + 4, y, pal.c("wood", 0))
        # Front end-grain & iron bracket at y=43..45
        cv.rect(sx + 1, 43, sx + 3, 44, pal.c("wood", 2))
        cv.hline(sx + 1, sx + 3, 42, pal.c("kuro", 3))
        cv.hline(sx, sx + 4, 45, pal.c("wood", 0))

    # Stone/sandbag ballast weights (`重石`) sitting on the rack cross-ties (`x=11..16`, `x=26..31`)
    for bx in (11, 26):
        cv.rect(bx, 37, bx + 5, 40, pal.c("straw", 3))
        cv.hline(bx + 1, bx + 4, 37, pal.c("straw", 5))
        cv.hline(bx, bx + 5, 40, pal.c("straw", 1))
        # Rope cinch on ballast bag
        cv.vline(bx + 2, 37, 40, pal.c("wood", 2))
        cv.vline(bx + 3, 37, 40, pal.c("straw", 4))

    # --- 3 Tall Bamboo Banner Poles & Vertical Nobori Banners ---
    # Specs: (pole_x, top_y, theme_name)
    banners = [
        (7, 4, "crimson"),
        (20, 2, "indigo"),
        (33, 4, "gold"),
    ]

    for px0, top_y, theme in banners:
        bx0 = px0 + 2
        bx1 = px0 + 10  # 9px wide vertical banner cloth
        bot_y = top_y + 28

        # Horizontal top bamboo arm (`横桟`, y = top_y + 2)
        arm_y = top_y + 2
        cv.hline(px0, bx1 + 1, arm_y, pal.c("moss", 4))
        cv.hline(px0, bx1 + 1, arm_y + 1, pal.c("foliage", 2))
        cv.px(bx1 + 1, arm_y, pal.c("straw", 5))  # cut bamboo cap

        # Cloth banner body (`bx0..bx1`, `y = arm_y + 2 .. bot_y`)
        for y in range(arm_y + 2, bot_y + 1):
            ry = y - (arm_y + 2)
            # Gentle wind flutter on right edge
            flutter = 1 if (ry in (5, 6, 7, 14, 15, 16, 23, 24)) else 0
            for dx in range(0, 9):
                x = bx0 + dx + (1 if (flutter and dx >= 6) else 0)
                if dx == 0 and flutter and dx >= 6:
                    continue
                # Vertical wave shading across cloth width
                shade = 2
                if dx in (1, 2, 6):
                    shade = 3
                elif dx == 3:
                    shade = 4
                elif dx in (4, 5):
                    shade = 1
                elif dx == 8:
                    shade = 0

                # Bottom hem darkening
                if y == bot_y:
                    shade = max(0, shade - 2)
                elif ry == 0:
                    shade = min(4, shade + 1)

                if theme == "crimson":
                    # Lower white battle stripes (`二引両`) at ry=20..21 and ry=23..24
                    if ry in (19, 20, 22, 23):
                        w_idx = min(6, shade + 2)
                        col = pal.c("white", w_idx)
                    else:
                        col = pal.c("red", min(5, shade + 1) if shade > 0 else 0)
                elif theme == "indigo":
                    if ry in (20, 21):
                        col = pal.c("white", min(6, shade + 2))
                    elif ry == 23:
                        col = pal.c("yellow", min(5, shade + 1))
                    else:
                        col = pal.c("navy", min(5, shade + 1) if shade > 0 else 0)
                else:  # gold
                    if ry in (20, 21, 23):
                        col = pal.c("navy", min(4, max(0, shade)))
                    else:
                        col = pal.c("yellow", min(5, shade + 1) if shade > 0 else 1)

                cv.px(x, y, col)

        # Cloth attachment loops (`乳`) along top crossbar and vertical bamboo pole
        for lx in range(bx0, bx1 + 1, 3):
            cv.px(lx, arm_y, pal.c("white", 6))
            cv.px(lx, arm_y + 1, pal.c("white", 3))
        for ly in range(arm_y + 3, bot_y, 4):
            cv.px(px0 + 1, ly, pal.c("white", 5))
            cv.px(bx0, ly, pal.c("white", 3))

        # Geometric Samurai Clan Crests (`家紋`, zero letters!) on each banner
        cx = bx0 + 4
        cy = arm_y + 9
        if theme == "crimson":
            # Crisp Golden Takeda Four-Diamond (`武田菱`)
            for ox, oy in [(0, -3), (-2, 0), (2, 0), (0, 3)]:
                cv.px(cx + ox, cy + oy, pal.c("yellow", 5))
                cv.px(cx + ox - 1, cy + oy, pal.c("yellow", 4))
                cv.px(cx + ox + 1, cy + oy, pal.c("yellow", 3))
                cv.px(cx + ox, cy + oy - 1, pal.c("yellow", 5))
                cv.px(cx + ox, cy + oy + 1, pal.c("yellow", 3))
            # Dark crimson separation cross
            for t in range(-2, 3):
                cv.px(cx + t, cy + t, pal.c("red", 1))
                cv.px(cx + t, cy - t, pal.c("red", 1))
        elif theme == "indigo":
            # Golden Nine-Luminaries / Sun-Ring (`九曜 / 日輪紋`) + Three Scales (`三つ鱗`) below
            for dy in range(-3, 4):
                for dx in range(-3, 4):
                    d2 = dx * dx + dy * dy
                    if 5 <= d2 <= 10:
                        cv.px(cx + dx, cy + dy, pal.c("yellow", 5 if (dx + dy <= 0) else 3))
                    elif d2 <= 2:
                        cv.px(cx + dx, cy + dy, pal.c("yellow", 5))
            # Three golden triangles (`三つ鱗`) at cy + 6..9
            for tx, ty in [(cx, cy + 6), (cx - 2, cy + 8), (cx + 2, cy + 8)]:
                cv.px(tx, ty, pal.c("yellow", 5))
                cv.hline(tx - 1, tx + 1, ty + 1, pal.c("yellow", 4))
        else:
            # Sanada Six-Coins (`六文銭` — 2 columns x 3 rows of crimson/lacquer coins)
            for row_i in range(3):
                for col_i in (-2, 2):
                     mx = cx + col_i
                     my = cy - 3 + row_i * 4
                     cv.rect(mx - 1, my - 1, mx + 1, my + 1, pal.c("red", 1))
                     cv.px(mx - 1, my - 1, pal.c("red", 3))
                     cv.px(mx, my, pal.c("yellow", 4))  # square coin hole!

        # Tall vertical bamboo pole (`青竹竿`, x=px0..px0+1, y=top_y+2..42)
        for y in range(top_y + 2, 43):
            if (y - top_y) % 6 == 0:
                # Bamboo node ring (`節`)
                cv.px(px0, y, pal.c("straw", 5))
                cv.px(px0 + 1, y, pal.c("moss", 3))
            else:
                cv.px(px0, y, pal.c("moss", 4) if y < 34 else pal.c("moss", 3))
                cv.px(px0 + 1, y, pal.c("foliage", 2))

        # Lacquered golden pole finial (`竿頭`) at top_y..top_y+1
        cv.px(px0, top_y, pal.c("yellow", 5))
        cv.px(px0 + 1, top_y, pal.c("yellow", 3))
        cv.px(px0, top_y + 1, pal.c("kuro", 4))
        cv.px(px0 + 1, top_y + 1, pal.c("kuro", 1))
        # Hemp lashing at pole-crossbar junction
        cv.px(px0, arm_y, pal.c("straw", 5))
        cv.px(px0 + 1, arm_y, pal.c("straw", 3))
        cv.px(px0, arm_y + 1, pal.c("straw", 3))

        # Wooden socket collar gripping pole on the rack (`y=34..37`)
        cv.rect(px0 - 1, 34, px0 + 2, 35, pal.c("cedar", 5))
        cv.rect(px0 - 1, 36, px0 + 2, 37, pal.c("wood", 2))
        cv.px(px0 - 1, 37, pal.c("kuro", 1))
        cv.px(px0 + 2, 37, pal.c("kuro", 1))

    # --- Front/Lower horizontal cross-rail (`下貫`, y=40..43) in front of poles ---
    cv.hline(5, 42, 40, pal.c("cedar", 5))
    cv.hline(5, 42, 41, pal.c("cedar", 4))
    cv.hline(5, 42, 42, pal.c("wood", 3))
    cv.hline(5, 42, 43, pal.c("wood", 1))
    # Iron rivets & hemp lashings where poles meet front rail
    for px0, _, _ in banners:
        cv.rect(px0, 40, px0 + 1, 41, pal.c("straw", 4))
        cv.rect(px0, 42, px0 + 1, 43, pal.c("straw", 2))
        cv.px(px0 - 2, 42, pal.c("kuro", 2))
        cv.px(px0 + 3, 42, pal.c("kuro", 2))

    return cv


# ---------------------------------------------------------------------------
# 3. se-ogv2-kagaribi-brazier.png (32x32)
# ---------------------------------------------------------------------------
def build_kagaribi_brazier(pal: PaletteBank) -> Canvas:
    cv = Canvas(32, 32)

    # Ground contact shadow + warm firelight ash/ember ring (`y=25..30`)
    cv.ellipse_fill(15.5, 27.5, 10.5, 2.6, pal.c("ink", 0))
    cv.ellipse_fill(15.5, 27.2, 7.5, 1.8, pal.c("darkwood", 1))
    # Scattered warm embers & ash flecks on ground
    for ex, ey, col in [
        (9, 27, pal.c("orange", 3)),
        (13, 28, pal.c("red", 3)),
        (17, 27, pal.c("yellow", 3)),
        (21, 28, pal.c("orange", 2)),
        (15, 29, pal.c("red", 2)),
    ]:
        cv.px(ex, ey, col)

    # --- Wrought-Iron Tripod Legs (`鉄三脚`) ---
    # Rear center leg (higher in 3/4 depth: y=19..26)
    for y in range(19, 27):
        cv.px(15, y, pal.c("kuro", 2))
        cv.px(16, y, pal.c("kuro", 0))
    cv.hline(14, 17, 26, pal.c("kuro", 1))

    # Horizontal forged-iron stiffening ring (`鉄輪`) connecting all 3 legs at y=22..23
    for x in range(9, 23):
        dy = 1 if (12 <= x <= 19) else 0
        cv.px(x, 22 + dy, pal.c("orange", 2) if (13 <= x <= 18) else pal.c("steel", 3))
        cv.px(x, 23 + dy, pal.c("kuro", 0))

    # Front-left splayed forged-iron leg (`(11,18) -> (6,28)`)
    for i in range(11):
        lx = 11 - (i // 2)
        ly = 18 + i
        cv.px(lx, ly, pal.c("steel", 4) if i < 6 else pal.c("steel", 3))
        cv.px(lx + 1, ly, pal.c("kuro", 1))
        cv.px(lx + 2, ly, pal.c("kuro", 0))
    # Curled iron foot pad left
    cv.hline(4, 7, 28, pal.c("steel", 3))
    cv.hline(4, 8, 29, pal.c("kuro", 0))

    # Front-right splayed forged-iron leg (`(20,18) -> (25,28)`)
    for i in range(11):
        rx = 20 + (i // 2)
        ry = 18 + i
        cv.px(rx - 1, ry, pal.c("orange", 1) if i < 4 else pal.c("kuro", 2))
        cv.px(rx, ry, pal.c("steel", 2))
        cv.px(rx + 1, ry, pal.c("kuro", 0))
    # Curled iron foot pad right
    cv.hline(24, 27, 28, pal.c("steel", 2))
    cv.hline(23, 27, 29, pal.c("kuro", 0))

    # --- Iron Fire Basket Back Rim & Glowing Bed of Coals (`y=10..19`) ---
    # Rear upper rim of iron basket (3/4 ellipse top half `y=10..13`)
    for x in range(7, 25):
        ry = 10 if (11 <= x <= 20) else (11 if (9 <= x <= 22) else 12)
        cv.px(x, ry, pal.c("kuro", 3))
        cv.px(x, ry + 1, pal.c("kuro", 1))

    # Interior glowing coals & split pine logs inside basket (`x=8..23, y=11..18`)
    for y in range(12, 19):
        half = 8 - ((y - 12) * 3) // 6
        for x in range(16 - half, 16 + half):
            if (x + y) % 3 == 0:
                cv.px(x, y, pal.c("orange", 4))
            elif (x * 3 + y) % 4 == 0:
                cv.px(x, y, pal.c("yellow", 4))
            elif y >= 16:
                cv.px(x, y, pal.c("red", 2))
            else:
                cv.px(x, y, pal.c("red", 4))

    # Criss-crossed split pine logs (`松割木`) visible in 3/4 top opening (`y=10..15`)
    # Log 1: angled back-left to front-right
    for t in range(9):
        lx = 9 + t
        ly = 11 + (t // 3)
        cv.px(lx, ly, pal.c("cedar", 5) if t < 5 else pal.c("orange", 4))
        cv.px(lx, ly + 1, pal.c("wood", 2) if t < 4 else pal.c("darkwood", 1))
    # Cut pine end-grain left (`(8..9, 11..12)`)
    cv.rect(8, 11, 9, 12, pal.c("cedar", 6))
    cv.px(8, 12, pal.c("cedar", 4))

    # Log 2: angled back-right to front-left
    for t in range(9):
        lx = 22 - t
        ly = 11 + (t // 3)
        cv.px(lx, ly, pal.c("cedar", 4) if t < 4 else pal.c("yellow", 4))
        cv.px(lx, ly + 1, pal.c("darkwood", 2))
    cv.rect(22, 11, 23, 12, pal.c("cedar", 5))

    # --- Blazing Multi-Tongued Sengoku Watchfire (`炎と火の粉`, y=1..13) ---
    # Outer crimson/deep-orange flame silhouette
    flame_rows: list[tuple[int, list[tuple[int, int, RGBA]]]] = [
        (13, [(9, 22, pal.c("orange", 3)), (11, 20, pal.c("yellow", 4)), (13, 18, pal.c("yellow", 5))]),
        (12, [(8, 23, pal.c("red", 4)), (10, 21, pal.c("orange", 4)), (12, 19, pal.c("yellow", 5)), (14, 17, pal.c("cream", 6))]),
        (11, [(8, 22, pal.c("red", 4)), (10, 20, pal.c("orange", 5)), (12, 18, pal.c("yellow", 5)), (14, 17, pal.c("white", 6))]),
        (10, [(9, 22, pal.c("orange", 3)), (10, 20, pal.c("orange", 5)), (12, 18, pal.c("yellow", 5)), (14, 16, pal.c("white", 6))]),
        (9, [(9, 21, pal.c("red", 4)), (11, 20, pal.c("orange", 4)), (12, 18, pal.c("yellow", 5))]),
        (8, [(10, 14, pal.c("orange", 3)), (16, 21, pal.c("red", 4)), (11, 19, pal.c("orange", 5)), (13, 17, pal.c("yellow", 5))]),
        (7, [(10, 13, pal.c("red", 4)), (12, 19, pal.c("orange", 4)), (13, 17, pal.c("yellow", 4)), (14, 16, pal.c("yellow", 5))]),
        (6, [(10, 11, pal.c("red", 3)), (12, 18, pal.c("orange", 4)), (14, 16, pal.c("yellow", 5)), (19, 20, pal.c("orange", 3))]),
        (5, [(12, 17, pal.c("orange", 3)), (14, 16, pal.c("orange", 5)), (15, 15, pal.c("yellow", 5)), (19, 19, pal.c("red", 4))]),
        (4, [(13, 16, pal.c("red", 4)), (14, 15, pal.c("orange", 4)), (15, 15, pal.c("yellow", 4))]),
        (3, [(14, 15, pal.c("red", 4)), (15, 15, pal.c("orange", 4))]),
        (2, [(15, 15, pal.c("red", 3))]),
    ]
    for fy, spans in flame_rows:
        for x0, x1, col in spans:
            cv.hline(x0, x1, fy, col)

    # Dancing bright sparks (`火の粉`)
    sparks = [
        (11, 3, pal.c("yellow", 5)),
        (18, 2, pal.c("orange", 5)),
        (13, 1, pal.c("orange", 4)),
        (20, 4, pal.c("yellow", 4)),
        (8, 6, pal.c("orange", 4)),
        (22, 7, pal.c("red", 4)),
    ]
    for sx, sy, col in sparks:
        cv.px(sx, sy, col)

    # --- Front Wrought-Iron Basket Bars & Rim (`鉄籠前枠`, drawn over coals/base of fire) ---
    # Lower iron collar (`y=18..19, x=10..21`)
    cv.hline(10, 21, 18, pal.c("steel", 3))
    cv.hline(10, 21, 19, pal.c("kuro", 0))
    # Front iron basket vertical/tapered ribs (`5 sturdy bars`)
    rib_specs = [(7, 10), (11, 12), (15, 15), (20, 19), (24, 21)]
    for top_x, bot_x in rib_specs:
        cv.line(top_x, 13, bot_x, 18, pal.c("kuro", 0))
        if top_x <= 15:
            cv.line(top_x - 1 if top_x == 7 else top_x, 14, bot_x, 17, pal.c("steel", 3))
        else:
            cv.px(top_x, 14, pal.c("orange", 2))
    # Front-facing iron top hoop (`y=13..14, x=6..25`) completing 3/4 open basket mouth!
    for x in range(6, 26):
        ry = 14 if (9 <= x <= 22) else 13
        cv.px(x, ry, pal.c("orange", 3) if (12 <= x <= 19) else pal.c("steel", 4))
        cv.px(x, ry + 1, pal.c("kuro", 0))

    return cv


# ---------------------------------------------------------------------------
# 4. se-ogv2-bamboo-taba-shield.png (48x32)
# ---------------------------------------------------------------------------
def build_bamboo_taba_shield(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)
    sh_deep = pal.c("ink", 0)
    sh_soft = pal.c("soil", 0)

    # Ground contact shadow across both bamboo bundles and braced pavise shields
    cv.rect(3, 26, 45, 28, sh_deep)
    cv.hline(2, 46, 27, sh_soft)
    cv.hline(4, 44, 29, sh_soft)
    cv.rect(4, 26, 43, 28, sh_deep)

    # Rear angled wooden support struts (`支え杭`) behind both bamboo bundles and shields
    for sx0, sy0, sx1, sy1 in [(13, 14, 16, 26), (25, 14, 28, 26), (41, 11, 45, 25)]:
        cv.line(sx0, sy0, sx1, sy1, pal.c("cedar", 4))
        cv.line(sx0, sy0 + 1, sx1, sy1 + 1, pal.c("wood", 1))
        cv.px(sx1, sy1 + 1, pal.c("wood", 0))

    # --- Left & Center-Left: Two Thick Angled Green Bamboo Bundles (`竹束`, x=3..27) ---
    bundle_defs = [(3, 14, 4), (15, 26, 5)]
    for bx0, bx1, y_top in bundle_defs:
        # Slanted front face of tightly packed bamboo stalks (`y = y_top+5 .. 27`)
        for col_i, x in enumerate(range(bx0, bx1 + 1)):
            # Slight backward lean from bottom to top (1px shift) and rounded bundle contour
            edge_drop = 1 if col_i in (0, bx1 - bx0) else 0
            stalk_id = col_i // 2
            is_stalk_left = (col_i % 2 == 0)

            for y in range(y_top + 4 + edge_drop, 27 + (0 if edge_drop else 1)):
                if col_i == 0:
                    col = pal.c("foliage", 1)
                elif col_i == (bx1 - bx0):
                    col = pal.c("foliage", 0)
                else:
                    # Alternating fresh green (`foliage`) and seasoned bamboo (`moss`) stalks
                    use_moss = (stalk_id % 2 == 1)
                    if (y + stalk_id * 2) % 6 == 0:
                        # Crisp horizontal bamboo culm node (`節`)
                        col = pal.c("straw", 4) if is_stalk_left else pal.c("moss", 3)
                    else:
                        if use_moss:
                            idx = 4 if (is_stalk_left and col_i < 7) else (3 if is_stalk_left else 1)
                            col = pal.c("moss", idx)
                        else:
                            idx = 5 if (is_stalk_left and col_i < 6) else (4 if is_stalk_left else 2)
                            col = pal.c("foliage", idx)
                cv.px(x, y, col)
            # Dark butt shadow at bottom of stalk
            cv.px(x, 27 if not edge_drop else 26, pal.c("foliage", 0))

        # 3/4 Top Plane (`y = y_top .. y_top+5`): Cluster of cut hollow bamboo culm rings (`竹の切り口`)!
        culm_centers = [
            (bx0 + 3, y_top + 1), (bx0 + 6, y_top + 1), (bx0 + 9, y_top + 1),
            (bx0 + 2, y_top + 3), (bx0 + 5, y_top + 3), (bx0 + 8, y_top + 3), (bx0 + 10, y_top + 3),
        ]
        # Fill top cluster base first
        cv.rect(bx0 + 1, y_top + 1, bx1 - 1, y_top + 4, pal.c("foliage", 2))
        for cx, cy in culm_centers:
            # Outer bamboo wall ring (pale straw/cream) + dark hollow pith center!
            cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, pal.c("straw", 4))
            cv.px(cx - 1, cy - 1, pal.c("cream", 6))
            cv.px(cx, cy - 1, pal.c("cream", 5))
            cv.px(cx + 1, cy + 1, pal.c("moss", 2))
            cv.px(cx, cy, pal.c("foliage", 0))  # unmistakable hollow bamboo center

        # 3 Heavy Braided Hemp Binding Ropes (`荒縄結束`) cinching each bamboo bundle
        for ry in (y_top + 7, y_top + 13, y_top + 19):
            for x in range(bx0, bx1 + 1):
                dip = 1 if (bx0 + 3 <= x <= bx1 - 3) else 0
                cv.px(x, ry + dip, pal.c("straw", 5 if (x % 2 == 0) else 3))
                cv.px(x, ry + 1 + dip, pal.c("straw", 1))
            # Square binding knot (`結び目`) at bundle center
            kx = (bx0 + bx1) // 2
            cv.rect(kx - 1, ry, kx + 1, ry + 2, pal.c("straw", 4))
            cv.px(kx, ry, pal.c("cream", 6))
            cv.px(kx + 1, ry + 2, pal.c("straw", 0))

    # --- Right: Two Overlapping Braced Wooden Pavise Shields (`置盾 / 掻楯`, x=27..44) ---
    shields = [
        (27, 36, 6),  # Left-rear pavise shield
        (34, 43, 5),  # Right-front overlapping pavise shield
    ]
    for sx0, sx1, sy0 in shields:
        # 3/4 Top Plank Thickness Bevel (`sy0 .. sy0+2`) + iron corner caps
        cv.hline(sx0 + 1, sx1 - 1, sy0, pal.c("cedar", 6))
        cv.hline(sx0, sx1, sy0 + 1, pal.c("cedar", 4))
        cv.hline(sx0, sx1, sy0 + 2, pal.c("wood", 1))
        # Iron corner cap plates on top rim
        cv.rect(sx0, sy0, sx0 + 1, sy0 + 1, pal.c("steel", 4))
        cv.rect(sx1 - 1, sy0, sx1, sy0 + 1, pal.c("steel", 3))

        # Vertical Heavy Keyaki Plank Face (`sy0+3 .. 26`)
        for x in range(sx0, sx1 + 1):
            rel_x = x - sx0
            for y in range(sy0 + 3, 27):
                if rel_x == 0:
                    col = pal.c("wood", 1)
                elif rel_x == (sx1 - sx0):
                    col = pal.c("darkwood", 0)
                elif rel_x in (3, 6):
                    # Vertical plank seam
                    col = pal.c("wood", 2)
                else:
                    # Lit cedar/wood grain with slight top-to-bottom falloff
                    grain = 5 if (rel_x in (1, 4, 7) and y < 18) else (4 if y < 22 else 3)
                    col = pal.c("cedar", grain) if rel_x < 5 else pal.c("wood", grain)
                cv.px(x, y, col)
            cv.px(x, 27, pal.c("darkwood", 0))

        # Painted Crimson & Gold Clan Diamond Crest (`赤漆菱紋`) in center of shield face
        mcx = (sx0 + sx1) // 2
        mcy = sy0 + 11
        for dy in range(-3, 4):
            w_span = 3 - abs(dy)
            for dx in range(-w_span, w_span + 1):
                if abs(dx) + abs(dy) == 3:
                    cv.px(mcx + dx, mcy + dy, pal.c("red", 1))
                elif abs(dx) + abs(dy) <= 1:
                    cv.px(mcx + dx, mcy + dy, pal.c("yellow", 5 if (dx + dy <= 0) else 3))
                else:
                    cv.px(mcx + dx, mcy + dy, pal.c("red", 3))

        # Two Horizontal Dark Forged-Iron Cross-Straps (`鉄帯`) with gleaming iron studs (`鉄鋲`)
        for by in (sy0 + 5, sy0 + 17):
            cv.hline(sx0, sx1, by, pal.c("kuro", 2))
            cv.hline(sx0, sx1, by + 1, pal.c("kuro", 0))
            for rx in (sx0 + 1, sx0 + 4, sx0 + 8):
                if rx <= sx1 - 1:
                    cv.px(rx, by, pal.c("steel", 5))

    return cv


# ---------------------------------------------------------------------------
# 5. se-ogv2-horse-tether-trough.png (48x32)
# ---------------------------------------------------------------------------
def build_horse_tether_trough(pal: PaletteBank) -> Canvas:
    cv = Canvas(48, 32)
    sh_deep = pal.c("ink", 0)
    sh_soft = pal.c("soil", 0)

    # Ground shadows under hitching posts, water trough, and stacked straw bales
    cv.rect(4, 21, 10, 23, sh_soft)
    cv.rect(26, 21, 32, 23, sh_soft)
    cv.rect(8, 27, 30, 29, sh_deep)
    cv.hline(7, 31, 28, sh_soft)
    cv.rect(31, 27, 46, 29, sh_deep)
    cv.hline(32, 45, 30, sh_soft)

    # --- Rear/Upper Sturdy Timber Hitching Rail (`馬繋ぎ木`, x=2..32, y=3..22) ---
    # Two thick square-hewn upright posts (`x=5..8`, `x=26..29`, `y=3..22`)
    for px0 in (5, 26):
        # 3/4 Pyramid/beveled post cap (`y=3..5`)
        cv.hline(px0 + 1, px0 + 2, 3, pal.c("cedar", 6))
        cv.hline(px0, px0 + 3, 4, pal.c("cedar", 5))
        cv.hline(px0, px0 + 3, 5, pal.c("wood", 3))
        # Vertical timber shaft (`y=6..21`)
        for y in range(6, 22):
            cv.px(px0, y, pal.c("wood", 2))
            cv.px(px0 + 1, y, pal.c("cedar", 4))
            cv.px(px0 + 2, y, pal.c("wood", 4))
            cv.px(px0 + 3, y, pal.c("wood", 1))
        # Iron base shoe (`y=20..22`)
        cv.hline(px0, px0 + 3, 20, pal.c("kuro", 3))
        cv.hline(px0, px0 + 3, 21, pal.c("kuro", 1))
        cv.hline(px0, px0 + 3, 22, pal.c("kuro", 0))

    # Horizontal hitching beam (`横木`, x=2..32, y=7..11) mortised through uprights
    # 3/4 Top sunlit plane (2px thick)
    cv.hline(2, 32, 7, pal.c("cedar", 6))
    cv.hline(2, 32, 8, pal.c("cedar", 5))
    # Front vertical face (3px thick)
    cv.hline(2, 32, 9, pal.c("wood", 4))
    cv.hline(2, 32, 10, pal.c("wood", 3))
    cv.hline(2, 32, 11, pal.c("wood", 1))
    # End-grain dark caps & iron straps around post intersections
    cv.vline(2, 7, 11, pal.c("wood", 2))
    cv.vline(32, 8, 11, pal.c("wood", 0))
    for px0 in (5, 26):
        cv.vline(px0, 7, 11, pal.c("kuro", 2))
        cv.vline(px0 + 3, 7, 11, pal.c("kuro", 0))
        cv.px(px0 + 1, 9, pal.c("steel", 4))  # iron bolt stud

    # Forged iron tether rings (`鉄環`) & coiled hemp lead ropes (`手綱`) hanging from beam
    for rx in (13, 21):
        # Iron ring
        cv.rect(rx, 10, rx + 2, 12, pal.c("kuro", 1))
        cv.px(rx + 1, 10, pal.c("steel", 5))
        cv.px(rx, 11, pal.c("steel", 4))
        cv.px(rx + 1, 11, pal.c("wood", 2))
        # Draped/looped hemp tether rope
        cv.px(rx + 1, 13, pal.c("straw", 4))
        cv.px(rx, 14, pal.c("straw", 5))
        cv.px(rx + 2, 14, pal.c("straw", 2))
        cv.px(rx + 1, 15, pal.c("straw", 3))

    # --- Front-Left/Center: Wooden Water Trough (`水桶 / 馬水槽`, x=7..29, y=15..28) ---
    # 3/4 Open-Top Cedar Rim (`x=7..29, y=15..22`)
    # Outer dark wood contour
    cv.hline(8, 28, 15, pal.c("wood", 2))
    cv.hline(7, 29, 22, pal.c("wood", 1))
    cv.vline(7, 16, 22, pal.c("wood", 2))
    cv.vline(29, 16, 22, pal.c("wood", 0))
    # Top thickness of cedar plank walls (`2px` rim all around)
    cv.hline(8, 28, 16, pal.c("cedar", 6))
    cv.hline(8, 28, 21, pal.c("cedar", 5))
    cv.vline(8, 16, 21, pal.c("cedar", 5))
    cv.vline(9, 16, 21, pal.c("cedar", 4))
    cv.vline(27, 16, 21, pal.c("cedar", 4))
    cv.vline(28, 16, 21, pal.c("cedar", 3))

    # Clear cool water surface inside trough (`x=10..26, y=17..20`)
    # North inner plank shadow just above water (`y=17`)
    cv.hline(10, 26, 17, pal.c("glass", 1))
    cv.hline(10, 26, 18, pal.c("glass", 3))
    cv.hline(10, 26, 19, pal.c("glass", 4))
    cv.hline(10, 26, 20, pal.c("glass", 5))
    # Crisp specular water ripples (`水面ハイライト`)
    cv.hline(12, 15, 18, pal.c("glass", 6))
    cv.px(13, 18, pal.c("white", 6))
    cv.hline(19, 23, 19, pal.c("glass", 6))
    cv.px(21, 19, pal.c("white", 6))
    cv.px(15, 20, pal.c("glass", 6))

    # Front vertical stave wall of trough (`x=7..29, y=23..27`)
    for y in range(23, 28):
        for x in range(7, 30):
            if y == 27:
                col = pal.c("wood", 0)
            elif x in (7, 8) or x in (28, 29):
                # Forged-iron corner binding straps with rivets!
                col = pal.c("steel", 4) if (y in (24, 26) and x in (8, 28)) else pal.c("kuro", 1 if x < 15 else 0)
            elif y == 25:
                # Horizontal plank joint seam
                col = pal.c("wood", 2)
            else:
                col = pal.c("cedar", 4 if (y == 23 and x < 22) else 3) if y < 25 else pal.c("wood", 4 if x < 20 else 3)
            cv.px(x, y, col)
    # Trough cross-skid feet (`x=10..12`, `x=24..26` at `y=28`)
    cv.hline(10, 12, 28, pal.c("wood", 1))
    cv.hline(24, 26, 28, pal.c("wood", 1))

    # Small cedar water ladle (`柄杓`) resting diagonally across right corner of trough (`x=23..30, y=14..18`)
    cv.rect(23, 16, 25, 18, pal.c("cedar", 5))
    cv.px(24, 17, pal.c("glass", 5))  # scoop of water inside ladle!
    cv.line(25, 16, 30, 14, pal.c("cedar", 6))
    cv.line(25, 17, 30, 15, pal.c("wood", 3))

    # --- Right Side: Stacked Woven Straw Rice/Fodder Bales (`米俵`, x=31..45, y=12..28) ---
    def draw_komedawara(bx0: int, by0: int) -> None:
        # 8x8 plump 3/4 woven straw cylinder (`bx0..bx0+7`, `by0..by0+7`)
        for dy in range(8):
            y = by0 + dy
            inset = 1 if dy in (0, 7) else 0
            for dx in range(inset, 8 - inset):
                x = bx0 + dx
                if dy == 0:
                    col = pal.c("straw", 5 if dx < 5 else 4)
                elif dy == 7:
                    col = pal.c("straw", 0)
                elif dx >= 5:
                    # Right circular `桟俵` (sandawara) woven end-cap in 3/4 perspective!
                    if (dx == 6 and dy in (3, 4)):
                        col = pal.c("wood", 2)  # radial knot center
                    elif dy in (1, 6) or dx == 7:
                        col = pal.c("straw", 1)
                    else:
                        col = pal.c("straw", 3 if dy < 4 else 2)
                elif dx in (1, 3):
                    # Tight vertical straw binding ropes (`縄`)
                    col = pal.c("straw", 2 if dy < 3 else 0)
                else:
                    # Woven straw mat texture
                    weave = 5 if (dy in (1, 2)) else (4 if dy in (3, 4) else (3 if dy == 5 else 2))
                    if (dx + dy) % 2 == 1 and weave > 2:
                        weave -= 1
                    col = pal.c("straw", weave)
                cv.px(x, y, col)

    # Two bottom bales + one top bale nestled cleanly in pyramid stack
    draw_komedawara(31, 20)
    draw_komedawara(38, 20)
    draw_komedawara(34, 13)

    return cv


# ---------------------------------------------------------------------------
# 6. se-ogv2-camp-war-gong.png (32x48)
# ---------------------------------------------------------------------------
def build_camp_war_gong(pal: PaletteBank) -> Canvas:
    cv = Canvas(32, 48)
    sh_deep = pal.c("ink", 0)
    sh_soft = pal.c("pavement", 0)

    # Ground contact shadow under cross-braced timber sled frame
    cv.rect(3, 43, 28, 45, sh_deep)
    cv.hline(4, 27, 46, sh_soft)
    cv.hline(2, 29, 44, sh_soft)
    cv.rect(4, 43, 27, 45, sh_deep)

    # --- Base Sled Runners & Lower Cross-Tie (`y=37..45`) in 3/4 view ---
    for sx in (3, 24):
        for dy in range(8):
            y = 37 + dy
            cv.px(sx, y, pal.c("wood", 1))
            cv.px(sx + 1, y, pal.c("cedar", 5 if dy < 4 else 4))
            cv.px(sx + 2, y, pal.c("cedar", 4 if dy < 4 else 3))
            cv.px(sx + 3, y, pal.c("wood", 2))
            cv.px(sx + 4, y, pal.c("darkwood", 0))
        # Iron end-cap bracket on front of runner (`y=43..45`)
        cv.hline(sx + 1, sx + 3, 43, pal.c("kuro", 3))
        cv.hline(sx, sx + 4, 45, pal.c("darkwood", 0))

    # Lower horizontal stabilizing beam (`下貫`, x=7..24, y=39..42)
    cv.hline(7, 24, 39, pal.c("cedar", 5))
    cv.hline(7, 24, 40, pal.c("wood", 4))
    cv.hline(7, 24, 41, pal.c("wood", 2))
    cv.hline(7, 24, 42, pal.c("darkwood", 0))

    # Diagonal timber knee braces (`方杖`) at bottom corners
    cv.line(8, 35, 11, 39, pal.c("cedar", 4))
    cv.line(8, 36, 10, 39, pal.c("wood", 2))
    cv.line(23, 35, 20, 39, pal.c("cedar", 3))
    cv.line(23, 36, 21, 39, pal.c("wood", 1))

    # --- Main Vertical Timber Uprights (`柱`, x=5..7 and x=24..26, y=6..42) ---
    for px0 in (5, 24):
        for y in range(6, 43):
            cv.px(px0, y, pal.c("cedar", 4) if y < 30 else pal.c("wood", 4))
            cv.px(px0 + 1, y, pal.c("wood", 3))
            cv.px(px0 + 2, y, pal.c("darkwood", 1))

    # Mid-tier horizontal crossbeam (`中貫`, x=5..26, y=21..23) separating Gong & Camp Drum
    cv.hline(5, 26, 21, pal.c("cedar", 5))
    cv.hline(5, 26, 22, pal.c("wood", 3))
    cv.hline(5, 26, 23, pal.c("darkwood", 1))
    # Iron corner plates on mid-beam
    cv.rect(5, 21, 7, 22, pal.c("kuro", 2))
    cv.px(6, 21, pal.c("yellow", 4))
    cv.rect(24, 21, 26, 22, pal.c("kuro", 2))
    cv.px(25, 21, pal.c("yellow", 4))

    # --- Projecting Top Lintel Beam (`笠木`, x=2..29, y=3..7) in 3/4 view ---
    # Curved upturned Sengoku end-tips at x=2..3 and x=28..29
    cv.hline(2, 29, 3, pal.c("cedar", 6))
    cv.hline(2, 29, 4, pal.c("cedar", 5))
    cv.hline(3, 28, 5, pal.c("wood", 4))
    cv.hline(3, 28, 6, pal.c("wood", 2))
    cv.hline(4, 27, 7, pal.c("darkwood", 0))
    cv.px(2, 5, pal.c("darkwood", 1))
    cv.px(29, 5, pal.c("darkwood", 0))
    # Ornamental black-iron & brass fittings (`錺金具`) on top lintel
    for fx in (5, 15, 24):
        cv.rect(fx, 4, fx + 2, 6, pal.c("kuro", 1))
        cv.px(fx + 1, 5, pal.c("yellow", 5))

    # --- Upper Bay (`y=7..20`): Gleaming Bronze War Gong (`陣鐘 / 銅鑼`) ---
    # Crimson braided suspension cords (`紅組紐`) from top lintel
    cv.vline(13, 7, 9, pal.c("red", 4))
    cv.vline(18, 7, 9, pal.c("red", 3))

    # Circular hammered bronze gong (`cx=15.5, cy=14.0`, radius ~5.6) with 3/4 right/bottom rim depth
    gcx, gcy = 15.5, 14.0
    # 3/4 Bronze side rim shadow shifted (+1, +1)
    for y in range(8, 21):
        for x in range(10, 23):
            d = math.hypot(x - (gcx + 1.0), y - (gcy + 0.6))
            if d <= 5.6:
                cv.px(x, y, pal.c("yellow", 0) if y > 15 else pal.c("orange", 2))

    # Front hammered bronze face
    for y in range(8, 21):
        for x in range(9, 22):
            dx = x - gcx
            dy = y - gcy
            d = math.hypot(dx, dy)
            if d <= 5.6:
                if d >= 4.7:
                    # Outer raised bronze lip
                    col = pal.c("yellow", 5) if (dx + dy < -1) else (pal.c("yellow", 3) if (dx + dy < 3) else pal.c("orange", 1))
                elif 3.2 <= d < 3.9:
                    # Concentric hammered groove
                    col = pal.c("orange", 3) if (dx + dy < 0) else pal.c("yellow", 1)
                elif d <= 1.8:
                    # Raised central striking boss (`撞座`)
                    col = pal.c("white", 6) if (dx < 0 and dy < 0) else (pal.c("yellow", 5) if (dx + dy <= 0.5) else pal.c("orange", 3))
                else:
                    # Gleaming diagonal metallic sheen across bronze disc
                    sheen = dx * 0.8 + dy
                    if -2.4 <= sheen <= -0.6:
                        col = pal.c("yellow", 5)
                    elif -0.6 < sheen <= 1.5:
                        col = pal.c("yellow", 4)
                    elif sheen < -2.4:
                        col = pal.c("cream", 6)
                    else:
                        col = pal.c("orange", 3) if dy < 2 else pal.c("yellow", 2)
                cv.px(x, y, col)

    # --- Lower Bay (`y=24..38`): Rope-Tensioned Sengoku Camp Drum (`陣太鼓`) ---
    # Diagonal crimson sling cords suspending drum from mid-beam
    cv.line(10, 23, 12, 26, pal.c("red", 3))
    cv.line(21, 23, 19, 26, pal.c("red", 2))

    # 3/4 Curved Crimson-Lacquered Drum Barrel (`胴`, visible on right `x=15..23, y=25..37`)
    for y in range(25, 38):
        dy = y - 31.0
        bulge = int(round(math.sqrt(max(0.0, 38.0 - dy * dy)) * 0.7))
        x_right = 18 + bulge
        for x in range(14, x_right + 1):
            if x == x_right or y in (25, 37):
                col = pal.c("red", 0)
            else:
                # Glossy crimson lacquer barrel + criss-cross hemp tension ropes (`調べ緒`)
                rope_pat = ((x + y) % 3 == 0) or ((x - y) % 4 == 0)
                if rope_pat and 16 <= x <= x_right - 1:
                    col = pal.c("straw", 5 if y < 31 else 3)
                else:
                    col = pal.c("red", 4 if y < 29 else (3 if y < 34 else 1))
            cv.px(x, y, col)

    # Round Taut Front Hide Drumhead (`革面`, angled 3/4 left-front at `cx=13.5, cy=31.0, rx=5.2, ry=6.0`)
    dcx, dcy = 13.5, 31.0
    for y in range(25, 38):
        for x in range(8, 20):
            nx = (x - dcx) / 5.0
            ny = (y - dcy) / 5.8
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.74:
                    # Black-iron tack ring & leather collar
                    is_tack = ((x + y) % 2 == 0)
                    col = pal.c("kuro", 1) if is_tack else pal.c("cream", 2)
                else:
                    # Taut cream/white drumhead skin
                    col = pal.c("cream", 6) if (nx + ny < -0.2) else (pal.c("cream", 5) if (nx + ny < 0.4) else pal.c("cream", 4))
                cv.px(x, y, col)

    # Painted Navy/Gold Mitsudomoe War Crest (`三つ巴`) on center of drumhead (`(13..14, 31)`)
    cv.px(13, 29, pal.c("navy", 0))
    cv.px(14, 29, pal.c("navy", 1))
    cv.px(11, 31, pal.c("navy", 0))
    cv.px(12, 32, pal.c("navy", 1))
    cv.px(15, 31, pal.c("navy", 0))
    cv.px(14, 32, pal.c("navy", 1))
    cv.px(13, 31, pal.c("yellow", 4))

    # --- Wooden Striker Mallet (`桴 / バチ`) hung on right upright (`x=26..30, y=14..26`) ---
    # Small peg on right post + hemp wrist loop
    cv.px(27, 15, pal.c("wood", 3))
    cv.px(28, 15, pal.c("straw", 4))
    # Turned cedar mallet shaft (`y=16..23`)
    for y in range(16, 24):
        cv.px(28, y, pal.c("cedar", 6 if y < 20 else 5))
        cv.px(29, y, pal.c("wood", 2))
    # Padded white deerskin striking ball at bottom (`x=27..30, y=23..26`) with crimson collar tie
    cv.hline(27, 29, 23, pal.c("red", 3))
    cv.rect(27, 24, 29, 26, pal.c("white", 6))
    cv.px(29, 25, pal.c("white", 4))
    cv.hline(27, 29, 26, pal.c("white", 3))

    return cv


def main() -> int:
    allowed_rgb = load_palette(PALETTE_PATH)
    pal = PaletteBank(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("se-ogv2-jinmaku-curtain.png", (64, 32), build_jinmaku_curtain),
        ("se-ogv2-nobori-banner-row.png", (48, 48), build_nobori_banner_row),
        ("se-ogv2-kagaribi-brazier.png", (32, 32), build_kagaribi_brazier),
        ("se-ogv2-bamboo-taba-shield.png", (48, 32), build_bamboo_taba_shield),
        ("se-ogv2-horse-tether-trough.png", (48, 32), build_horse_tether_trough),
        ("se-ogv2-camp-war-gong.png", (32, 48), build_camp_war_gong),
    ]

    all_ok = True
    print(f"Generating {len(builders)} Sengoku battlefield camp sprites into {OUT_DIR} ...")
    for filename, expected_dim, fn in builders:
        cv = fn(pal)
        if (cv.w, cv.h) != expected_dim:
            raise AssertionError(f"{filename}: expected {expected_dim}, got {(cv.w, cv.h)}")
        out_path = OUT_DIR / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"  [{status}] {filename:32s} {rep.width}x{rep.height} "
            f"opaque={rep.opaque_pixels:4d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} sha256={rep.pixel_sha256}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
