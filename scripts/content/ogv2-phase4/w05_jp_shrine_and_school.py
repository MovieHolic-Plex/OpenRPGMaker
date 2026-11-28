#!/usr/bin/env python3
"""OGv2 Phase 4 Worker P4-05 — Japanese Shrine, Wayside Jizo, School & Machi-Kouba (Pure 1-Pass).

Generates 6 authentic 3/4 top-down Japanese neighborhood anchor sprites strictly locked to
`harness/object-gen-v2/palettes/fable-city.json`:
  1. jp-ogv2-shrine-torii.png    (48x64,  3x4) — Neighborhood vermilion Myojin 鳥居 (tile (1,3) 100% transparent!)
  2. jp-ogv2-shrine-haiden.png   (96x96,  6x6) — Neighborhood Shinto 拝殿 worship hall (dx=2..3 steps & saisen)
  3. jp-ogv2-shrine-chozuya.png  (48x48,  3x3) — Shinto 手水舎 purification pavilion
  4. jp-ogv2-jizo-hokora.png     (32x32,  2x2) — Wayside お地蔵さん stone shrine (地蔵祠)
  5. jp-ogv2-bld-shogakko.png    (144x128, 9x8) — 3-story public 小学校 (dx=4 昇降口 portico, clock, sakura)
  6. jp-ogv2-bld-machi-kouba.png (80x96,  5x6) — Shitamachi family 町工場 (1F lathe shutter + 2F laundry + dx=3 door)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "jp-city" / "ogv2-phase4-jp" / "pieces"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    return {
        name: [(int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes]
        for name, hexes in raw.items()
    }


R = _load_ramps(PALETTE_PATH)


class Canvas:
    """Integer-coordinate RGBA pixel canvas guaranteeing binary alpha and palette lock."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf: list[list[Color]] = [[TRANSPARENT] * w for _ in range(h)]

    def px(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        for y in range(ya, yb + 1):
            row = self.buf[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        self.rect(x0, y0, x1, y1, TRANSPARENT)

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx: int, cy: int, r: int, c: Color) -> None:
        r2 = r * r
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r2:
                    self.px(x, y, c)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [c for row in self.buf for c in row]
        im.putdata(flat)
        return im


def _draw_shimenawa(c: Canvas, x0: int, x1: int, y: int, shide_xs: list[int], shide_len: int = 5) -> None:
    """Draw twisted straw shimenawa rope with crisp white zigzag shide streamers."""
    st = R["straw"]
    wh = R["white"]
    for x in range(x0, x1 + 1):
        # Slight catenary sag of 1px in center and tapered ends
        t = (x - x0) / max(1, x1 - x0)
        sag = 1 if 0.25 <= t <= 0.75 else 0
        thick = 2 if 0.12 <= t <= 0.88 else 1
        ry = y + sag
        braid = (x % 3)
        c.px(x, ry - 1, st[4] if braid == 0 else st[3])
        c.px(x, ry, st[5] if braid == 1 else st[2])
        if thick == 2:
            c.px(x, ry + 1, st[1] if braid != 2 else st[3])
    # End tassels
    c.px(x0, y + 1, st[2])
    c.px(x1, y + 1, st[2])
    # Crisp white zigzag shide paper streamers
    for sx in shide_xs:
        for dy in range(shide_len):
            zx = sx + (1 if dy % 2 == 1 else 0)
            c.px(zx, y + 2 + dy, wh[6])
            c.px(zx + 1, y + 2 + dy, wh[5] if dy < shide_len - 1 else wh[3])
            if dy in (1, 3):
                c.px(zx - 1, y + 2 + dy, wh[2])


# ==============================================================================
# 1. jp-ogv2-shrine-torii.png (48x64, 3x4 tiles)
# ==============================================================================
def build_shrine_torii() -> Canvas:
    c = Canvas(48, 64)
    kuro = R["kuro"]
    kaw = R["kawara"]
    red = R["red"]
    ib = R["ibushi"]
    st = R["stone"]
    yel = R["yellow"]
    dw = R["darkwood"]
    pav = R["pavement"]
    moss = R["moss"]

    # Ground contact shadows strictly on tile (0,3) [x=0..15] and tile (2,3) [x=32..47]
    c.rect(4, 59, 15, 62, pav[1])
    c.rect(5, 60, 14, 61, pav[0])
    c.rect(32, 59, 44, 62, pav[1])
    c.rect(33, 60, 43, 61, pav[0])

    # Cylindrical vermilion pillars (left: x=8..13, right: x=34..39)
    for px0 in (8, 34):
        for y in range(13, 55):
            c.px(px0, y, red[0])
            c.px(px0 + 1, y, red[4] if y > 16 else red[1])
            c.px(px0 + 2, y, red[5] if (17 <= y <= 46 and y % 5 != 0) else red[4])
            c.px(px0 + 3, y, red[3])
            c.px(px0 + 4, y, red[2])
            c.px(px0 + 5, y, red[0])
        # Under-beam cast shadow bands on pillars
        for sy in (14, 15, 25, 26):
            c.hline(px0 + 1, px0 + 4, sy, red[1])
        # Nemaki (dark iron/lacquer protective collar around base y=48..54)
        for y in range(48, 55):
            c.px(px0, y, kuro[0])
            c.px(px0 + 1, y, kuro[3] if y > 48 else kuro[4])
            c.px(px0 + 2, y, kuro[2])
            c.px(px0 + 3, y, kuro[1])
            c.px(px0 + 4, y, kuro[0])
            c.px(px0 + 5, y, kuro[0])
        c.hline(px0, px0 + 5, 48, kuro[4])

    # Carved dark granite kamebara bases at (0,3) [x=5..15] and (2,3) [x=32..42]
    for bx0 in (5, 32):
        # 3/4 top octagonal bevel of stone base
        c.hline(bx0 + 2, bx0 + 8, 54, kuro[1])
        c.hline(bx0 + 1, bx0 + 9, 55, ib[5])
        c.hline(bx0 + 1, bx0 + 9, 56, ib[4])
        c.px(bx0 + 2, 55, ib[6])
        c.px(bx0 + 3, 55, ib[6])
        # Front vertical stone facets
        for y in range(57, 61):
            c.px(bx0, y, kuro[0])
            c.px(bx0 + 1, y, ib[4] if y < 60 else ib[2])
            c.px(bx0 + 2, y, ib[3])
            c.px(bx0 + 3, y, st[3])
            c.px(bx0 + 4, y, ib[3])
            c.px(bx0 + 5, y, ib[2])
            c.px(bx0 + 6, y, ib[2])
            c.px(bx0 + 7, y, ib[1])
            c.px(bx0 + 8, y, ib[1])
            c.px(bx0 + 9, y, kuro[0])
        c.hline(bx0 + 1, bx0 + 9, 61, kuro[0])
        # Tiny moss touch on stone plinth
        c.px(bx0 + 7, 59, moss[2])
        c.px(bx0 + 8, 60, moss[1])

    # Nuki (lower horizontal penetrating tie beam, y=20..24, x=3..44)
    c.hline(4, 43, 20, red[0])
    c.hline(4, 43, 21, red[4])  # 3/4 lit top edge
    c.hline(5, 22, 21, red[5])
    c.hline(3, 44, 22, red[3])  # front face
    c.hline(3, 44, 23, red[2])
    c.hline(4, 43, 24, red[0])
    c.vline(3, 21, 23, red[0])
    c.vline(44, 21, 23, red[0])
    # Dark wood kusabi wedges flanking both pillars
    for wx in (6, 14, 33, 40):
        c.px(wx, 20, dw[2])
        c.px(wx, 21, dw[4])
        c.px(wx, 22, dw[1])

    # Central Gakuzuka strut & Shingaku framed tablet (x=20..27, y=12..22)
    c.rect(20, 12, 27, 22, kuro[0])
    c.box_outline(21, 13, 26, 21, yel[3])
    c.px(21, 13, yel[5])
    c.rect(22, 14, 25, 20, R["navy"][0])
    # Vertical Japanese calligraphy strokes (non-English micro-kanji feel)
    c.px(23, 15, yel[5])
    c.px(24, 15, yel[4])
    c.px(23, 16, yel[4])
    c.px(24, 17, yel[5])
    c.px(23, 18, yel[4])
    c.px(23, 19, yel[5])
    c.px(24, 19, yel[3])

    # Top Kasagi (3/4 dark copper-slate cap) + Shimaki (vermilion lower lintel)
    # Subtle Japanese Myojin 1px end bevel at x=1..6 and x=41..46 (NOT curled Chinese horns)
    for x in range(1, 47):
        lift = 1 if (x <= 5 or x >= 42) else 0
        yt = 5 - lift
        c.px(x, yt, kuro[0])          # back outline
        c.px(x, yt + 1, kaw[5] if x < 28 else kaw[4])  # 3/4 top cap north highlight
        c.px(x, yt + 2, kaw[3] if (x % 4 != 0) else kaw[4])  # 3/4 top plane
        c.px(x, yt + 3, kuro[3])       # front bevel ridge
        c.px(x, yt + 4, kuro[1])       # front vertical face of dark cap
        c.px(x, yt + 5, kuro[0])       # bottom lip of cap
    c.vline(1, 5, 9, kuro[0])
    c.vline(46, 5, 9, kuro[0])
    # Vermilion Shimaki beam under kasagi (x=4..43, y=10..13)
    c.hline(4, 43, 10, red[4])
    c.hline(4, 43, 11, red[3])
    c.hline(5, 42, 12, red[2])
    c.hline(5, 42, 13, red[0])
    c.vline(4, 10, 12, red[0])
    c.vline(43, 10, 12, red[0])
    # Brass end-caps on kasagi/shimaki tips
    c.px(2, 7, yel[3])
    c.px(45, 7, yel[2])

    # Shimenawa braided straw rope + white shide zigzags below nuki (y=26..34, well above y=48!)
    _draw_shimenawa(c, 13, 34, 26, [16, 20, 26, 30], shide_len=5)

    # CRITICAL GUARANTEE: middle bottom tile (1,3) [x=16..31, y=48..63] is 100% transparent!
    c.clear_rect(16, 48, 31, 63)
    return c


# ==============================================================================
# 2. jp-ogv2-shrine-haiden.png (96x96, 6x6 tiles)
# ==============================================================================
def build_shrine_haiden() -> Canvas:
    c = Canvas(96, 96)
    kuro = R["kuro"]
    ib = R["ibushi"]
    mid = R["midori"]
    teal = R["teal"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    wh = R["white"]
    yel = R["yellow"]
    red = R["red"]
    pav = R["pavement"]
    moss = R["moss"]

    # Ground shadow around foundation & front stone steps (dx=2..3 -> x=32..63)
    c.rect(7, 81, 88, 86, pav[1])
    c.rect(9, 82, 86, 85, pav[0])
    c.rect(28, 88, 67, 94, pav[1])
    c.rect(30, 91, 65, 93, pav[0])

    # Stone foundation base (x=9..86, y=75..83)
    c.rect(9, 75, 86, 83, kuro[0])
    for y in range(76, 83):
        for x in range(10, 86):
            seam = (x + (y // 3) * 7) % 12 == 0 or y == 79
            shade = ib[2] if seam else (ib[4] if x < 48 and y < 79 else ib[3])
            c.px(x, y, shade)
    c.hline(10, 85, 75, ib[5])
    for mx in (14, 23, 72, 81):
        c.px(mx, 81, moss[2])
        c.px(mx + 1, 82, moss[1])

    # Front elevation wall & side lattice bays (x=12..83, y=46..75)
    c.rect(12, 46, 83, 75, dw[0])
    # White plaster transom frieze (y=47..52)
    c.rect(14, 47, 81, 52, wh[5])
    c.hline(14, 81, 47, wh[2])
    c.hline(14, 81, 52, ced[2])

    # Side wooden lattice bays (left: x=16..29, right: x=66..79, y=53..70)
    for bx0, bx1 in ((16, 29), (66, 79)):
        c.rect(bx0, 53, bx1, 70, dw[1])
        c.box_outline(bx0, 53, bx1, 70, ced[3])
        for x in range(bx0 + 2, bx1, 2):
            c.vline(x, 54, 69, ced[4] if x < 48 else ced[3])
        for y in (58, 64):
            c.hline(bx0 + 1, bx1 - 1, y, ced[3])
        # Hanging brass shrine lantern (tsuri-doro)
        lx = (bx0 + bx1) // 2
        c.vline(lx, 50, 53, kuro[1])
        c.hline(lx - 2, lx + 2, 54, yel[3])
        c.rect(lx - 1, 55, lx + 1, 57, R["orange"][5])
        c.px(lx, 56, wh[6])
        c.hline(lx - 1, lx + 1, 58, yel[2])

    # Deep central sanctuary interior (x=34..61, y=50..74)
    c.rect(34, 50, 61, 74, dw[0])
    # Bamboo misu blind across upper sanctuary (y=51..60)
    for y in range(51, 60):
        for x in range(35, 61):
            c.px(x, y, moss[4] if y % 2 == 0 else R["straw"][3])
    # Two vertical vermilion brocade ribbons on misu
    for rx in (40, 55):
        c.vline(rx, 51, 60, red[3])
        c.vline(rx + 1, 51, 60, red[2])
    c.hline(35, 60, 60, red[4])
    # Sacred round mirror (Shinkyo) gleaming inside sanctuary
    c.disc(47, 65, 3, R["coolwhite"][4])
    c.disc(47, 65, 2, wh[6])
    c.px(47, 68, yel[3])
    c.hline(44, 50, 69, ced[4])

    # Hinoki main columns & raised veranda (koran railing on sides)
    for cx in (12, 29, 64, 81):
        for y in range(46, 75):
            c.px(cx, y, wd[1])
            c.px(cx + 1, y, ced[5])
            c.px(cx + 2, y, ced[3])
    # Side wooden veranda floor & railings (left x=10..30, right x=65..85, y=68..75)
    for vx0, vx1 in ((10, 30), (65, 85)):
        c.hline(vx0, vx1, 68, ced[6])  # top handrail
        c.hline(vx0, vx1, 69, ced[3])
        for x in range(vx0 + 2, vx1, 4):
            c.vline(x, 70, 73, ced[4])
        c.hline(vx0, vx1, 73, ced[5])  # veranda deck
        c.hline(vx0, vx1, 74, wd[2])
        # Brass giboshi handrail caps
        c.px(vx0 + 1, 67, yel[4])
        c.px(vx1 - 1, 67, yel[4])

    #===========================================================================
    # 3/4 Patina-Copper / Dark-Slate Irimoya Roof (y=3..46, straight Japanese eaves!)
    #===========================================================================
    # Main sloped roof body from ridge (y=11) to straight horizontal eaves (y=43)
    for y in range(11, 44):
        t = (y - 11) / 32.0
        # Irimoya profile: upper gable (x=17..78) flaring smoothly into wide hipped skirt (x=3..92)
        half_w = int(30 + t * 15)
        x0 = 47 - half_w
        x1 = 48 + half_w
        c.px(x0, y, kuro[0])
        c.px(x1, y, kuro[0])
        for x in range(x0 + 1, x1):
            # Patina-copper standing seam ribs every 5px blended with dark slate shadow near ridge/right
            seam = (x % 5 == 0)
            course = (y % 6 == 0)
            lit_bias = 1 if x < 46 else 0
            if seam:
                col = mid[5] if (y > 18 and lit_bias) else mid[3]
            elif course:
                col = mid[1] if y < 24 else mid[2]
            else:
                if y < 16:
                    col = mid[1 + lit_bias]
                elif y < 30:
                    col = mid[2 + lit_bias] if (x + y) % 7 != 0 else teal[2]
                else:
                    col = mid[3 + lit_bias] if (x + y) % 5 != 0 else teal[3]
            c.px(x, y, col)

    # Side irimoya gable triangles (dark wood recess under ridge ends)
    for gx, dir_s in ((18, 1), (77, -1)):
        for dy in range(1, 9):
            for dx in range(dy):
                c.px(gx + dir_s * dx, 12 + dy, dw[1] if dx > 1 else ced[4])

    # Straight horizontal Japanese eave fascia & white rafter tail dots (y=43..46)
    c.hline(3, 92, 43, mid[5])
    c.hline(3, 92, 44, kuro[1])
    c.hline(4, 91, 45, wd[1])
    for x in range(6, 90, 3):
        c.px(x, 45, wh[5])  # traditional Japanese white-painted tarukibana rafter ends
    c.hline(5, 90, 46, kuro[0])

    # Straight horizontal main ridge (Omune, x=16..79, y=7..11)
    c.rect(16, 7, 79, 11, kuro[1])
    c.hline(16, 79, 7, kuro[0])
    c.hline(17, 78, 8, ib[6])
    for x in range(18, 78, 2):
        c.px(x, 9, ib[4])
    c.hline(16, 79, 10, kuro[2])
    c.hline(16, 79, 11, kuro[0])

    # Chigi (crossed straight finials at ends of ridge) + 3 Katsuogi billets
    for cx in (20, 75):
        c.line(cx - 3, 2, cx + 2, 8, ced[5])
        c.line(cx + 3, 2, cx - 2, 8, ced[4])
        c.px(cx - 3, 2, yel[4])
        c.px(cx + 3, 2, yel[4])
    for kx in (34, 47, 60):
        c.rect(kx - 2, 5, kx + 2, 7, ced[4])
        c.hline(kx - 2, kx + 2, 5, ced[6])
        c.px(kx - 2, 6, yel[4])
        c.px(kx + 2, 6, yel[3])

    # Central Kohai (front worship porch gable over dx=2..3, x=29..66, y=24..46)
    for dy in range(0, 15):
        kx0 = 47 - int(dy * 1.3)
        kx1 = 48 + int(dy * 1.3)
        y = 25 + dy
        # Patina copper slope above gable
        if dy >= 2:
            c.hline(kx0, kx1, y - 2, mid[4] if dy % 2 == 0 else mid[3])
        # Hinoki bargeboard (hafuita)
        c.px(kx0, y, kuro[0])
        c.px(kx0 + 1, y, ced[6])
        c.px(kx0 + 2, y, ced[4])
        c.px(kx1, y, kuro[0])
        c.px(kx1 - 1, y, ced[5])
        c.px(kx1 - 2, y, ced[3])
        if dy >= 4:
            c.hline(kx0 + 3, kx1 - 3, y, dw[1] if dy < 12 else ced[2])
    c.hline(29, 66, 40, ced[5])
    c.hline(29, 66, 41, wd[2])
    # Golden Gegyo pendant ornament at gable peak
    c.rect(46, 28, 49, 31, yel[4])
    c.px(47, 28, yel[5])
    c.px(47, 32, yel[3])

    # Front Kohai pillars descending to step plinths (x=31..33 and x=62..64, y=42..85)
    for px0 in (31, 62):
        for y in range(42, 84):
            c.px(px0, y, wd[1])
            c.px(px0 + 1, y, ced[5])
            c.px(px0 + 2, y, ced[3])
        # Brass nemaki base fittings + stone plinth
        c.rect(px0, 79, px0 + 2, 82, yel[3])
        c.hline(px0, px0 + 2, 79, yel[5])
        c.rect(px0 - 1, 83, px0 + 3, 86, ib[4])
        c.box_outline(px0 - 1, 83, px0 + 3, 86, kuro[0])

    # Shimenawa rope & white shide across kohai lintel (x=33..62, y=44..51)
    _draw_shimenawa(c, 33, 62, 44, [37, 43, 52, 58], shide_len=5)

    # Braided brass Suzu bell & thick Suzu-o rope (x=46..49, y=50..70)
    c.disc(47, 52, 2, yel[4])
    c.px(46, 51, yel[5])
    c.px(48, 53, yel[2])
    c.hline(46, 48, 54, yel[1])
    for y in range(55, 71):
        phase = y % 3
        c.px(46, y, wd[1])
        c.px(47, y, red[4] if phase == 0 else (wh[6] if phase == 1 else R["straw"][4]))
        c.px(48, y, wh[5] if phase == 0 else (R["straw"][3] if phase == 1 else red[3]))
        c.px(49, y, dw[1])

    # Slatted wooden Saisen-bako (offering box) at dx=2..3 (x=37..58, y=70..81)
    c.rect(37, 70, 58, 81, wd[0])
    # 3/4 slatted top plane (y=71..74)
    c.rect(38, 71, 57, 74, dw[0])
    for sy in (71, 73):
        c.hline(38, 57, sy, ced[5])
    c.vline(38, 71, 74, ced[6])
    c.vline(57, 71, 74, ced[4])
    # Front wooden body (y=75..80) with iron corner brackets & vertical offering label
    c.rect(38, 75, 57, 80, ced[3])
    c.hline(38, 57, 75, ced[5])
    for kx in (38, 39, 56, 57):
        c.px(kx, 75, kuro[1])
        c.px(kx, 80, kuro[1])
    # Central vertical Japanese plaque (賽銭 micro-strokes)
    c.rect(46, 76, 49, 79, wh[5])
    c.px(47, 76, dw[2])
    c.px(48, 78, dw[2])

    # Carved grey stone steps at dx=2..3 (x=32..63, y=82..92)
    for step_i, sy in enumerate((82, 85, 88)):
        sx0 = 33 - step_i
        sx1 = 62 + step_i
        c.hline(sx0, sx1, sy, ib[6])      # lit 3/4 tread front highlight
        c.hline(sx0, sx1, sy + 1, ib[4])  # tread body
        c.hline(sx0, sx1, sy + 2, ib[2])  # vertical riser shadow
        c.px(sx0 - 1, sy, kuro[0])
        c.px(sx0 - 1, sy + 1, kuro[0])
        c.px(sx1 + 1, sy, kuro[0])
        c.px(sx1 + 1, sy + 1, kuro[0])
    c.hline(31, 64, 91, kuro[0])

    return c


# ==============================================================================
# 3. jp-ogv2-shrine-chozuya.png (48x48, 3x3 tiles)
# ==============================================================================
def build_shrine_chozuya() -> Canvas:
    c = Canvas(48, 48)
    kuro = R["kuro"]
    ib = R["ibushi"]
    mid = R["midori"]
    ced = R["cedar"]
    wd = R["wood"]
    gl = R["glass"]
    teal = R["teal"]
    wh = R["white"]
    pav = R["pavement"]
    fl = R["flagstone"]
    moss = R["moss"]
    st = R["stone"]

    # Wet gravel/flagstone apron under pavilion (x=5..42, y=35..45)
    c.rect(6, 36, 41, 45, pav[1])
    c.rect(5, 37, 42, 44, pav[2])
    for y in range(37, 45):
        for x in range(6, 42):
            if (x + y * 3) % 7 == 0:
                c.px(x, y, fl[2])
            elif (x * 5 + y) % 11 == 0:
                c.px(x, y, pav[0])
    c.hline(6, 41, 45, pav[0])

    # Back 2 timber posts (darker for depth, x=10..12 and x=35..37, y=18..36)
    for bx in (10, 35):
        for y in range(18, 36):
            c.px(bx, y, wd[1])
            c.px(bx + 1, y, wd[4])
            c.px(bx + 2, y, wd[2])
        c.rect(bx - 1, 35, bx + 3, 37, ib[2])

    # Carved grey granite water basin (Suiban, x=13..34, y=26..41)
    c.rect(13, 26, 34, 41, kuro[0])
    # 3/4 Top Granite Rim (x=14..33, y=27..34)
    c.rect(14, 27, 33, 34, ib[5])
    c.hline(14, 33, 27, ib[6])
    c.vline(14, 27, 34, ib[6])
    c.hline(14, 33, 34, st[5])
    # Clear purification water inside basin (x=16..31, y=29..33)
    for y in range(29, 34):
        for x in range(16, 32):
            if y == 29:
                col = gl[2]  # inner north rim shadow in water
            elif (x + y) % 5 == 0:
                col = wh[6] if x < 23 else gl[6]
            else:
                col = teal[4] if y > 31 else gl[4]
            c.px(x, y, col)
    # Concentric water ripple around falling stream at x=19, y=31
    c.px(18, 31, wh[6])
    c.px(20, 31, wh[6])
    c.px(19, 32, gl[6])

    # Front carved granite face of basin (x=14..33, y=35..40)
    for y in range(35, 41):
        for x in range(14, 34):
            chisel = (x * 3 + y * 5) % 8 == 0
            col = ib[2] if y >= 39 else (ib[4] if x < 24 and not chisel else ib[3])
            c.px(x, y, col)
    # Damp moss along granite basin base
    for mx in (15, 16, 22, 29, 31, 32):
        c.px(mx, 40, moss[2])
    c.px(16, 39, moss[3])

    # Green bamboo spout (Kakei) at left-rear of basin + sparkling water stream
    c.vline(16, 22, 27, moss[3])
    c.vline(17, 22, 27, R["foliage"][4])
    c.hline(16, 20, 24, R["foliage"][5])
    c.hline(16, 20, 25, moss[3])
    # Falling water stream into basin
    c.vline(19, 26, 31, wh[6])
    c.vline(20, 26, 30, gl[5])

    # Bamboo rack + 2 resting wooden Hishaku ladles on right half of basin (x=24..33)
    c.hline(24, 33, 28, R["straw"][4])
    c.hline(24, 33, 32, R["straw"][4])
    for lx in (26, 30):
        # Cedar ladle cup
        c.rect(lx, 28, lx + 2, 30, ced[5])
        c.px(lx + 1, 29, ced[3])
        c.px(lx, 28, ced[6])
        # Thin wooden ladle handle extending forward over front rim
        c.vline(lx + 1, 31, 36, ced[6])
        c.px(lx + 2, 35, wd[2])

    # Front 2 hinoki timber posts on granite plinths (x=6..8 and x=39..41, y=19..43)
    for fx in (6, 39):
        for y in range(19, 41):
            c.px(fx, y, wd[1])
            c.px(fx + 1, y, ced[5])
            c.px(fx + 2, y, ced[3])
        c.hline(fx, fx + 2, 19, wd[1])
        # Carved stone plinth
        c.rect(fx - 1, 41, fx + 3, 44, ib[4])
        c.hline(fx - 1, fx + 3, 41, ib[6])
        c.box_outline(fx - 1, 41, fx + 3, 44, kuro[0])

    # Tie beam + miniature shimenawa under front eave (y=19..22)
    c.hline(8, 39, 19, ced[4])
    c.hline(8, 39, 20, wd[2])
    _draw_shimenawa(c, 14, 33, 20, [18, 24, 29], shide_len=3)

    # 3/4 Copper-Slate Straight-Eaved Canopy Roof (y=3..18, x=3..44)
    for y in range(5, 17):
        t = (y - 5) / 11.0
        half_w = int(14 + t * 6)
        x0 = 23 - half_w
        x1 = 24 + half_w
        c.px(x0, y, kuro[0])
        c.px(x1, y, kuro[0])
        for x in range(x0 + 1, x1):
            seam = (x % 4 == 0)
            lit = 1 if x < 24 else 0
            if seam:
                col = mid[4 + lit] if y > 8 else mid[3]
            else:
                col = R["kawara"][2 + lit] if (x + y) % 5 != 0 else mid[2 + lit]
            c.px(x, y, col)
    # Straight Japanese main ridge (x=10..37, y=3..5)
    c.hline(10, 37, 3, kuro[0])
    c.hline(10, 37, 4, ib[6])
    c.hline(10, 37, 5, kuro[2])
    c.px(10, 2, ib[5])
    c.px(37, 2, ib[4])
    # Straight horizontal Japanese eave fascia & white rafter dots (y=17..18)
    c.hline(3, 44, 17, ced[5])
    c.hline(3, 44, 18, wd[1])
    for rx in range(5, 43, 3):
        c.px(rx, 18, wh[5])
    c.px(3, 17, kuro[0])
    c.px(44, 17, kuro[0])

    return c


# ==============================================================================
# 4. jp-ogv2-jizo-hokora.png (32x32, 2x2 tiles)
# ==============================================================================
def build_jizo_hokora() -> Canvas:
    c = Canvas(32, 32)
    kuro = R["kuro"]
    ib = R["ibushi"]
    ced = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    red = R["red"]
    wh = R["white"]
    yel = R["yellow"]
    pink = R["pink"]
    fol = R["foliage"]
    moss = R["moss"]
    pav = R["pavement"]

    # Ground shadow & mossy stone pedestal base (x=3..28, y=24..30)
    c.rect(3, 27, 28, 30, pav[1])
    c.hline(4, 27, 30, pav[0])
    c.rect(4, 24, 27, 29, kuro[0])
    for y in range(25, 29):
        for x in range(5, 27):
            c.px(x, y, ib[5] if y == 25 else (ib[4] if x < 16 else ib[3]))
    c.px(6, 28, moss[2])
    c.px(7, 27, moss[3])
    c.px(24, 28, moss[2])
    c.px(25, 28, moss[1])

    # Wooden hokora shelter side walls & dark alcove interior (x=7..24, y=10..24)
    c.rect(7, 10, 24, 24, dw[0])
    # Warm cedar shelter pillars (left x=7..8, right x=23..24)
    for px in (7, 23):
        c.vline(px, 10, 24, wd[1] if px == 23 else ced[5])
        c.vline(px + 1, 10, 24, ced[3] if px == 23 else ced[4])
    c.hline(9, 22, 24, ced[4])  # wooden sill

    # Gentle carved grey-stone Jizo statue inside alcove (x=11..20, y=11..23)
    # Lotus stone base
    c.hline(11, 20, 23, ib[4])
    c.hline(12, 19, 22, ib[5])
    # Lower grey stone monk robe (y=19..21)
    c.rect(12, 19, 19, 21, ib[4])
    c.vline(12, 19, 21, ib[5])
    c.vline(19, 19, 21, ib[2])
    # Clasped stone hands (gassho) peeking at center of bib/robe
    c.rect(15, 19, 16, 20, ib[6])
    # Bright red cloth bib (Maedare, x=12..19, y=16..19)
    c.rect(12, 16, 19, 18, red[3])
    c.hline(13, 18, 16, red[4])
    c.px(13, 17, red[5])
    c.px(14, 17, red[4])
    c.px(13, 19, red[3])
    c.px(14, 19, red[4])
    c.px(17, 19, red[2])
    c.px(18, 19, red[2])
    # Round carved grey-stone Jizo head (x=13..18, y=11..15)
    c.hline(14, 17, 11, ib[6])
    c.rect(13, 12, 18, 15, ib[5])
    c.px(13, 12, ib[6])
    c.px(14, 12, ib[7])  # sunlit stone forehead
    c.vline(18, 12, 15, ib[3])
    # Serene gentle closed eyes & calm smile
    c.px(14, 14, ib[2])
    c.px(17, 14, ib[2])
    c.px(15, 15, ib[3])
    c.px(16, 15, ib[3])

    # Tiny white ceramic teacup offering on sill
    c.rect(10, 22, 11, 23, wh[6])
    c.px(11, 23, wh[3])

    # Flanking small floral offerings in bamboo/stone tubes (left x=4..7, right x=24..27)
    for fx, fcol1, fcol2 in ((5, yel[5], wh[6]), (25, pink[5], yel[4])):
        # Vase tube
        c.rect(fx, 22, fx + 1, 25, moss[3])
        c.px(fx, 22, moss[4])
        # Green foliage stems
        c.px(fx - 1, 20, fol[3])
        c.px(fx, 21, fol[4])
        c.px(fx + 1, 21, fol[3])
        c.px(fx + 2, 20, fol[2])
        # Colorful blossoms
        c.px(fx, 19, fcol1)
        c.px(fx - 1, 19, fcol2)
        c.px(fx + 1, 20, fcol2)
        c.px(fx + 1, 18, fcol1)

    # 3/4 Miniature Pitched Wooden Shingle Shelter Roof (x=3..28, y=2..12)
    # Sloped 3/4 roof plane behind front gable
    for y in range(3, 11):
        dy = y - 3
        rx0 = max(3, 8 - dy)
        rx1 = min(28, 23 + dy)
        c.px(rx0, y, wd[0])
        c.px(rx1, y, wd[0])
        for x in range(rx0 + 1, rx1):
            shingle = (x + y * 2) % 4 == 0
            col = wd[5] if (x < 16 and not shingle) else (wd[3] if shingle else wd[4])
            c.px(x, y, col)
    # Moss patch on weathered wood roof
    c.px(9, 5, moss[3])
    c.px(10, 5, moss[4])
    c.px(21, 7, moss[2])
    c.px(22, 8, moss[3])
    # Top straight wooden ridge beam (x=8..23, y=2..3)
    c.hline(8, 23, 2, wd[0])
    c.hline(8, 23, 3, ced[6])
    # Front inverted-V straight Japanese gable bargeboard (Hafu, peak at x=15..16, y=4..12)
    for dy in range(0, 8):
        lx = 14 - int(dy * 1.5)
        rx = 17 + int(dy * 1.5)
        y = 4 + dy
        if lx >= 3:
            c.px(lx, y, wd[0])
            c.px(lx + 1, y, ced[6])
            c.px(lx + 2, y, wd[2])
        if rx <= 28:
            c.px(rx, y, wd[0])
            c.px(rx - 1, y, ced[5])
            c.px(rx - 2, y, wd[2])
    # Tiny brass ridge finial / talisman under peak
    c.rect(15, 6, 16, 7, yel[4])

    return c


# ==============================================================================
# 5. jp-ogv2-bld-shogakko.png (144x128, 9x8 tiles)
# ==============================================================================
def build_bld_shogakko() -> Canvas:
    c = Canvas(144, 128)
    kuro = R["kuro"]
    con = R["concrete"]
    pav = R["pavement"]
    crm = R["cream"]
    wh = R["white"]
    stl = R["steel"]
    gl = R["glass"]
    yel = R["yellow"]
    fol = R["foliage"]
    pink = R["pink"]
    wd = R["wood"]
    ced = R["cedar"]
    mid = R["midori"]

    # Ground contact shadow & concrete walkway apron (dx=4 is x=64..79!)
    c.rect(4, 117, 139, 123, pav[1])
    c.rect(6, 119, 137, 122, pav[0])
    c.rect(55, 119, 88, 126, pav[1])

    #===========================================================================
    # 3/4 Flat Concrete Roof + Wire Mesh Safety Fence (y=3..38, x=5..138)
    #===========================================================================
    c.rect(5, 8, 138, 37, stl[1])
    # Waterproof grey-green concrete roof deck (x=7..136, y=10..35)
    for y in range(10, 36):
        for x in range(7, 137):
            joint = (x % 16 == 0) or (y % 8 == 0)
            if joint:
                col = con[3]
            else:
                col = mid[6] if (x + y) % 11 == 0 else (con[5] if x < 80 and y < 24 else con[4])
            c.px(x, y, col)

    # Back & side wire-mesh rooftop ball-stop safety fences
    # Back fence (y=4..9, x=6..137)
    c.hline(6, 137, 4, stl[5])  # top rail
    for y in range(5, 10):
        for x in range(6, 138):
            if x % 12 == 6:
                c.px(x, y, stl[3])  # steel post
            elif (x + y) % 2 == 0:
                c.px(x, y, stl[4])  # wire mesh diamond pixel
            elif y >= 8:
                c.px(x, y, con[3])
    # Side fences (x=5..7 and x=136..138, y=5..36)
    for sx in (5, 137):
        c.vline(sx, 5, 36, stl[2])
        for y in range(6, 36, 2):
            c.px(sx + (1 if sx == 5 else -1), y, stl[4])

    # Rooftop Staircase Penthouse (Toya, x=94..116, y=3..22) + Ventilation unit
    c.rect(94, 3, 116, 22, con[1])
    c.rect(95, 4, 115, 10, con[5])   # penthouse 3/4 flat roof
    c.hline(95, 115, 4, wh[5])
    c.rect(95, 11, 115, 21, crm[5])  # penthouse cream front wall
    c.hline(95, 115, 11, crm[6])
    c.rect(102, 13, 107, 21, stl[3]) # steel rooftop access door
    c.box_outline(102, 13, 107, 21, stl[1])
    c.px(106, 17, stl[6])
    # Penthouse cast shadow on roof deck
    c.rect(116, 9, 121, 22, con[2])
    # Small solar/ventilation equipment box at left roof (x=22..35, y=15..23)
    c.rect(22, 15, 35, 23, stl[1])
    c.rect(23, 16, 34, 19, gl[2])
    for sx in (26, 30):
        c.vline(sx, 16, 19, stl[5])
    c.rect(23, 20, 34, 22, stl[4])

    # Front Rooftop Safety Wire-Mesh Fence (y=29..36) + Concrete Roof Parapet (y=36..39)
    c.hline(6, 137, 29, stl[5])  # front fence top pipe
    c.hline(6, 137, 33, stl[4])  # mid rail
    for y in range(30, 36):
        for x in range(6, 138):
            if x % 12 == 6:
                c.px(x, y, stl[2])
                c.px(x + 1, y, stl[5])
            elif (x + y) % 2 == 0:
                c.px(x, y, stl[5] if x < 72 else stl[4])
    # Parapet coping
    c.hline(5, 138, 36, wh[6])
    c.hline(5, 138, 37, crm[5])
    c.hline(5, 138, 38, crm[3])
    c.hline(5, 138, 39, con[1])

    #===========================================================================
    # 3-Story Cream-White Concrete Facade + Wide Balcony Corridors (y=40..118)
    #===========================================================================
    c.rect(6, 40, 137, 118, con[1])
    c.rect(7, 40, 136, 117, crm[5])

    # Classroom bays: left 2 bays (x=11..32, x=35..56) and right 2 bays (x=87..108, x=111..132)
    bays = [(11, 32), (35, 56), (87, 108), (111, 132)]
    floors = [
        (42, 54, 55, 63),   # 3F: window y=42..54, balcony parapet y=55..63
        (66, 78, 79, 87),   # 2F: window y=66..78, balcony parapet y=79..87
        (91, 105, 106, 116) # 1F: window y=91..105, lower wall y=106..116
    ]

    for wy0, wy1, py0, py1 in floors:
        # Recessed corridor shadow under upper slab
        c.hline(8, 57, wy0 - 2, crm[2])
        c.hline(86, 135, wy0 - 2, crm[2])
        c.hline(8, 57, wy0 - 1, crm[3])
        c.hline(86, 135, wy0 - 1, crm[3])
        for bx0, bx1 in bays:
            # Aluminum sash ribbon windows (3 panes per classroom bay)
            c.rect(bx0, wy0, bx1, wy1, stl[2])
            pane_w = 6
            for i in range(3):
                px0 = bx0 + 1 + i * (pane_w + 1)
                px1 = px0 + pane_w - 1
                for y in range(wy0 + 1, wy1):
                    for x in range(px0, px1 + 1):
                        diag = (x - px0 + y - wy0)
                        if diag in (3, 4):
                            col = gl[6]
                        elif diag == 5:
                            col = gl[5]
                        elif y < wy0 + 4:
                            col = gl[2]
                        else:
                            col = gl[3] if x < px1 else mid[4]  # classroom curtain hint at edge
                        c.px(x, y, col)
                # Horizontal transom bar across upper window
                c.hline(px0, px1, wy0 + 4, stl[5])
            c.box_outline(bx0, wy0, bx1, wy1, stl[4])

        # Wide Cream-White Balcony Corridor Parapets (3F & 2F) + 1F wainscot
        for seg_x0, seg_x1 in ((8, 57), (86, 135)):
            if py0 < 100:
                c.hline(seg_x0, seg_x1, py0 - 1, stl[5])  # steel safety handrail atop parapet
                c.hline(seg_x0, seg_x1, py0, wh[6])       # sunlit top coping of balcony wall
                c.rect(seg_x0, py0 + 1, seg_x1, py1 - 2, crm[5])
                c.hline(seg_x0, seg_x1, py1 - 1, crm[3])
                c.hline(seg_x0, seg_x1, py1, con[2])
            else:
                c.rect(seg_x0, py0, seg_x1, py1 - 3, crm[4])
                c.rect(seg_x0, py1 - 2, seg_x1, py1, con[3])

    # Vertical structural RC columns (pilasters) framing bays
    for px in (7, 33, 57, 85, 109, 134):
        c.vline(px, 40, 117, wh[6])
        c.vline(px + 1, 40, 117, crm[5])
        c.vline(px + 2, 40, 117, crm[2])

    #===========================================================================
    # Central Entrance Core + Clock + 昇降口 Shoe-Locker Portico (dx=4 -> x=64..79)
    #===========================================================================
    c.rect(58, 40, 84, 118, crm[5])
    c.vline(58, 40, 118, wh[6])
    c.vline(84, 40, 118, crm[3])

    # 3F stairwell ribbon window + golden school sakura emblem (校章)
    c.rect(63, 42, 80, 51, stl[2])
    c.rect(64, 43, 71, 50, gl[3])
    c.rect(72, 43, 79, 50, gl[4])
    c.line(65, 49, 70, 44, gl[6])
    c.line(73, 49, 78, 44, gl[6])
    # Golden sakura school emblem at y=54..59
    c.disc(71, 56, 2, yel[4])
    c.px(71, 56, yel[5])
    c.px(69, 56, yel[3])
    c.px(73, 56, yel[3])

    # Iconic Round School Clock (x=66..77, y=62..73) above central portico!
    c.disc(71, 68, 6, stl[2])
    c.disc(71, 68, 5, wh[6])
    # 12, 3, 6, 9 ticks + clock hands (10:10)
    c.px(71, 64, kuro[2])
    c.px(75, 68, kuro[2])
    c.px(71, 72, kuro[2])
    c.px(67, 68, kuro[2])
    c.line(71, 68, 69, 66, kuro[0])  # hour hand
    c.line(71, 68, 74, 65, kuro[0])  # minute hand
    c.px(71, 68, R["red"][3])

    # Japanese horizontal wooden/cream school nameplate (小学校 in kana/kanji strokes, zero English)
    c.rect(63, 76, 80, 81, wh[6])
    c.box_outline(63, 76, 80, 81, con[2])
    for tx in (66, 67, 70, 71, 74, 75, 77):
        c.px(tx, 78, kuro[1])
    for tx in (66, 71, 74, 78):
        c.px(tx, 79, kuro[2])

    # Projecting 3/4 Portico Canopy over 昇降口 (x=54..89, y=83..92)
    c.rect(54, 83, 89, 92, con[1])
    c.rect(55, 84, 88, 88, con[5])   # 3/4 top concrete canopy plane
    c.hline(55, 88, 84, wh[6])
    c.rect(55, 89, 88, 91, crm[5])   # canopy front fascia
    c.hline(55, 88, 89, wh[6])
    # Portico support pillars
    for ppx in (55, 86):
        c.vline(ppx, 92, 119, wh[6])
        c.vline(ppx + 1, 92, 119, crm[5])
        c.vline(ppx + 2, 92, 119, con[2])

    # Open 昇降口 (Shoe-Locker Entrance) centered on dx=4 (x=58..85, y=93..118)
    c.rect(58, 93, 85, 118, R["darkwood"][1])
    # Warm ceiling light inside entrance
    c.hline(63, 68, 94, yel[5])
    c.hline(75, 80, 94, yel[5])
    # Rows of student wooden shoe-lockers (下駄箱 getabako) visible inside!
    for gx0, gx1 in ((60, 69), (74, 83)):
        c.rect(gx0, 98, gx1, 114, ced[4])
        for gy in range(99, 114, 3):
            c.hline(gx0 + 1, gx1 - 1, gy, R["darkwood"][1])
            for gx in range(gx0 + 1, gx1 - 1, 2):
                # Tiny white/blue uwabaki indoor shoes inside cubbies
                c.px(gx, gy + 1, wh[6] if (gx + gy) % 3 != 0 else R["blue"][4])
    # Central aisle floor & open sliding glass frame edges
    c.rect(70, 98, 73, 118, pav[3])
    c.vline(59, 93, 118, stl[4])
    c.vline(84, 93, 118, stl[4])

    # Wide concrete entrance steps at dx=4 (x=56..87, y=118..124)
    for si, sy in enumerate((118, 121)):
        c.hline(56 - si, 87 + si, sy, wh[5])
        c.hline(56 - si, 87 + si, sy + 1, con[4])
        c.hline(56 - si, 87 + si, sy + 2, con[1])

    # Manicured green school hedge along front base (left x=8..52, right x=91..116)
    for hx0, hx1 in ((8, 52), (91, 116)):
        for y in range(111, 119):
            for x in range(hx0, hx1 + 1):
                bump = (x * 7 + y * 3) % 5
                if y == 111 and bump > 2:
                    continue
                col = fol[5] if y <= 113 and bump < 2 else (fol[3] if y <= 116 else fol[1])
                c.px(x, y, col)
        c.hline(hx0, hx1, 119, con[4])  # low concrete planter curb

    #===========================================================================
    # Pink Sakura Blossom Tree Accent at Right Corner (x=114..142, y=78..124)
    #===========================================================================
    # Gnarled cherry wood trunk & branches
    c.rect(126, 102, 130, 122, wd[1])
    c.vline(127, 102, 121, wd[3])
    c.vline(128, 104, 121, wd[2])
    c.line(127, 104, 120, 95, wd[1])
    c.line(129, 103, 135, 94, wd[1])
    # Layered fluffy pink sakura blossom clusters
    clusters = [
        (122, 91, 7),
        (132, 90, 8),
        (127, 84, 7),
        (118, 97, 5),
        (136, 97, 6),
    ]
    for cx, cy, cr in clusters:
        c.disc(cx, cy + 1, cr, pink[1])  # deep blossom shadow
    for cx, cy, cr in clusters:
        for y in range(cy - cr, cy + cr + 1):
            for x in range(cx - cr, cx + cr + 1):
                d2 = (x - cx) ** 2 + (y - cy) ** 2
                if d2 <= cr * cr:
                    # Top-left sunlit blossom petal clusters
                    dx_l = (x - cx) + (y - cy)
                    if dx_l < -cr // 2:
                        col = wh[6] if (x + y) % 3 == 0 else pink[5]
                    elif dx_l < 2:
                        col = pink[4] if (x * 3 + y) % 4 != 0 else pink[5]
                    elif dx_l < cr // 2 + 2:
                        col = pink[3]
                    else:
                        col = pink[2]
                    c.px(x, y, col)
    # Scattered fallen pink sakura petals at tree base & walkway
    for px, py in ((119, 122), (123, 123), (132, 123), (135, 121), (114, 121)):
        c.px(px, py, pink[5])

    return c


# ==============================================================================
# 6. jp-ogv2-bld-machi-kouba.png (80x96, 5x6 tiles)
# ==============================================================================
def build_bld_machi_kouba() -> Canvas:
    c = Canvas(80, 96)
    kuro = R["kuro"]
    tile = R["tile"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    gl = R["glass"]
    mid = R["midori"]
    grn = R["green"]
    yel = R["yellow"]
    blu = R["blue"]
    red = R["red"]
    pink = R["pink"]
    wh = R["white"]
    pav = R["pavement"]
    con = R["concrete"]
    cha = R["cha"]

    # Ground contact shadow & oil-stained concrete workshop apron (dx=3 is x=48..63)
    c.rect(3, 88, 76, 94, pav[1])
    c.rect(5, 90, 74, 93, pav[0])
    # Concrete apron in front of 1F shutter (x=7..46) & side door step at dx=3 (x=49..62)
    c.rect(7, 90, 46, 93, pav[2])
    c.px(18, 91, pav[1])
    c.px(19, 92, pav[0])  # subtle oil stain spot in front of lathe bay
    c.rect(49, 90, 62, 93, con[4])
    c.hline(49, 62, 90, con[6])

    #===========================================================================
    # 3/4 Blue-Grey Corrugated Steel Roof (y=3..27, x=3..76)
    #===========================================================================
    c.rect(3, 4, 76, 27, tile[0])
    # Back ridge cap (y=4..6)
    c.hline(4, 75, 4, tile[5])
    c.hline(4, 75, 5, tile[3])
    # Sloped 3/4 corrugated blue-grey steel sheets (y=6..25)
    for y in range(6, 26):
        for x in range(4, 76):
            rib = x % 4
            seam_y = (y == 15)
            if seam_y:
                col = tile[1]
            elif rib == 0:
                col = tile[5] if y < 18 and x < 52 else tile[4]
            elif rib == 1:
                col = tile[4] if x < 56 else tile[3]
            elif rib == 2:
                col = tile[2]
            else:
                col = tile[3]
            # Authentic Shitamachi rust/weathering streak near vent & eave
            if (x in (16, 17, 57) and y > 16) or (y == 24 and x % 11 == 0):
                col = cha[4] if rib < 2 else cha[3]
            c.px(x, y, col)

    # Galvanized workshop exhaust vent hood on left roof (x=12..20, y=3..14)
    c.rect(12, 3, 20, 13, stl[1])
    c.rect(13, 4, 19, 7, stl[5])
    c.hline(13, 19, 4, stl[6])
    c.rect(13, 8, 19, 12, stl[3])
    c.hline(14, 18, 10, kuro[1])
    c.rect(20, 7, 23, 13, tile[1])  # roof shadow of vent

    # Straight horizontal Japanese eave & steel rain gutter (y=26..28)
    c.hline(3, 76, 26, stl[5])
    c.hline(3, 76, 27, stl[2])
    c.hline(4, 75, 28, kuro[1])

    #===========================================================================
    # 2F Beige Siding Residence Quarters + Balcony Drying Laundry (y=29..57)
    #===========================================================================
    c.rect(4, 29, 75, 57, kuro[1])
    for y in range(29, 57):
        siding = (y % 4 == 0)
        for x in range(5, 75):
            if siding:
                col = crm[3] if x < 55 else crm[2]
            else:
                col = kin[5] if (x < 48 and y < 44) else (crm[5] if x < 62 else crm[4])
            c.px(x, y, col)

    # Left 2F sliding residence window behind balcony (x=10..38, y=32..51)
    c.rect(10, 32, 38, 51, stl[2])
    for wx0, wx1 in ((11, 23), (25, 37)):
        for y in range(33, 50):
            for x in range(wx0, wx1 + 1):
                if (x + y) % 9 in (0, 1) and y < 43:
                    col = gl[6]
                elif x >= wx1 - 2:
                    col = crm[6]  # lace residence curtain
                else:
                    col = gl[3] if y > 36 else gl[2]
                c.px(x, y, col)
    c.box_outline(10, 32, 38, 51, stl[5])

    # Right 2F residence window (x=48..66, y=33..45) + warm curtains
    c.rect(48, 33, 66, 45, stl[2])
    c.rect(49, 34, 56, 44, gl[3])
    c.rect(58, 34, 65, 44, gl[4])
    c.line(50, 42, 55, 37, gl[6])
    c.vline(49, 34, 44, R["orange"][5])
    c.vline(50, 34, 44, R["orange"][4])
    c.vline(64, 34, 44, R["orange"][5])
    c.vline(65, 34, 44, R["orange"][4])
    c.box_outline(48, 33, 66, 45, stl[5])
    c.hline(47, 67, 46, crm[3])

    # Wall-mounted AC outdoor unit (室外機) at right 2F (x=61..71, y=47..55)
    c.rect(61, 47, 71, 55, stl[2])
    c.rect(62, 48, 70, 54, wh[5])
    c.disc(65, 51, 2, stl[2])
    c.px(65, 51, kuro[1])
    c.vline(69, 49, 53, stl[4])

    # 2F Balcony (x=8..42, y=41..55) + Laundry Pole (物干し竿) & Drying Laundry!
    # Laundry pole across y=38
    c.hline(9, 41, 38, stl[5])
    c.px(9, 37, stl[3])
    c.px(41, 37, stl[3])
    # Crisp white T-shirt hanging (x=13..19, y=39..46)
    c.rect(13, 39, 19, 41, wh[6])  # sleeves
    c.rect(14, 39, 18, 46, wh[6])
    c.vline(18, 40, 46, wh[4])
    c.px(16, 39, gl[3])            # collar notch
    # Blue work towel (x=22..26, y=39..46)
    c.rect(22, 39, 26, 46, blu[4])
    c.vline(22, 39, 46, blu[5])
    c.hline(22, 26, 45, wh[5])
    # Pink & yellow hand towels (x=29..32, x=35..38)
    c.rect(29, 39, 32, 45, pink[4])
    c.vline(29, 39, 45, pink[5])
    c.rect(35, 39, 38, 44, yel[4])
    c.vline(35, 39, 44, yel[5])

    # Balcony metal railing in front of lower half of laundry (y=43..54)
    c.hline(8, 42, 43, stl[6])  # top handrail
    c.hline(8, 42, 44, stl[3])
    for bx in range(8, 43, 3):
        c.vline(bx, 44, 53, stl[4] if bx < 30 else stl[3])
    c.rect(8, 53, 42, 55, stl[4])  # balcony slab edge
    c.hline(8, 42, 55, stl[1])

    #===========================================================================
    # 1F Metalworking Workshop + Half-Raised Shutter + dx=3 Side Door (y=58..90)
    #===========================================================================
    # Small corrugated mid-awning & Japanese workshop signboard (y=56..62)
    c.rect(4, 57, 75, 60, tile[2])
    c.hline(4, 75, 57, tile[5])
    c.hline(4, 75, 60, kuro[0])
    # Japanese metalworks nameplate above dx=3 door (x=47..69, y=55..61, zero English!)
    c.rect(47, 55, 69, 61, mid[1])
    c.box_outline(47, 55, 69, 61, stl[5])
    for sx in (50, 51, 54, 55, 58, 60, 63, 64, 66):
        c.px(sx, 57, wh[6])
    for sx in (50, 54, 58, 59, 63, 66):
        c.px(sx, 59, wh[5])

    # 1F Corrugated grey-steel industrial wall (x=4..75, y=61..90)
    c.rect(4, 61, 75, 90, stl[1])
    for y in range(61, 90):
        for x in range(5, 75):
            c.px(x, y, stl[4] if x % 3 == 0 else (stl[3] if x % 3 == 1 else stl[2]))

    # Half-Raised Grey Steel Workshop Shutter (dx=0..2 -> x=8..45, y=62..90)
    c.rect(8, 62, 45, 90, kuro[0])
    # Shutter hood & half-lowered horizontal steel slats (y=62..74)
    c.rect(9, 62, 44, 64, stl[4])
    c.hline(9, 44, 62, stl[6])
    for y in range(65, 74):
        slat_col = stl[5] if y % 2 == 1 else stl[2]
        c.hline(9, 44, y, slat_col)
    c.hline(9, 44, 74, stl[1])  # heavy bottom bar of half-raised shutter
    c.px(26, 73, yel[4])        # central shutter latch

    # Open Lower Workshop Interior (x=9..44, y=75..89)
    c.rect(9, 75, 44, 86, kuro[1])   # deep workshop background
    c.rect(9, 86, 44, 89, pav[2])    # concrete workshop floor
    # Warm fluorescent/worklight glow under shutter
    c.hline(14, 26, 75, yel[5])
    c.hline(15, 25, 76, yel[3])

    # Green Industrial Metal Lathe Machine (旋盤, x=11..30, y=77..88)
    # Left headstock gearbox
    c.rect(11, 77, 16, 87, grn[2])
    c.rect(12, 78, 15, 83, grn[4])
    c.px(13, 79, yel[4])        # speed dial
    c.px(13, 81, red[4])        # power switch
    # Spinning steel chuck & machined silver shaft
    c.rect(17, 79, 18, 82, stl[5])
    c.hline(19, 25, 80, stl[6])
    c.hline(19, 25, 81, stl[4])
    # Tool-post carriage with brass handwheel
    c.rect(20, 82, 23, 86, grn[4])
    c.px(21, 84, yel[5])
    c.px(22, 84, stl[6])
    # Lathe horizontal bed & right tailstock + base legs
    c.hline(16, 29, 83, stl[4])
    c.rect(26, 79, 29, 83, grn[3])
    c.px(27, 80, grn[5])
    c.rect(12, 84, 29, 87, grn[2])
    c.rect(26, 84, 29, 88, grn[1])
    c.rect(11, 85, 15, 88, grn[3])

    # Stacked Blue & Yellow Industrial Parts Bins (通い箱, x=33..43, y=77..89)
    # Stack 1 (x=33..37): 3 blue totes
    for by in (78, 82, 86):
        c.rect(33, by, 37, by + 2, blu[4])
        c.hline(33, 37, by, blu[5])
        c.hline(33, 37, by + 3, blu[2])
    # Stack 2 (x=39..43): 2 yellow totes + steel parts tray
    c.rect(39, 81, 43, 84, yel[4])
    c.hline(39, 43, 81, yel[5])
    c.rect(39, 85, 43, 89, blu[3])
    c.hline(39, 43, 85, blu[5])
    c.rect(39, 78, 42, 80, stl[5])

    # Side Door at dx=3 (x=48..63 -> door frame x=50..61, y=64..90)
    c.rect(50, 64, 61, 90, stl[1])
    c.rect(51, 65, 60, 89, stl[4])
    # Frosted glass upper pane in aluminum door
    for y in range(67, 78):
        for x in range(53, 59):
            c.px(x, y, gl[6] if (x + y) % 5 == 0 else gl[4])
    c.box_outline(52, 66, 59, 78, stl[2])
    # Lower aluminum kick panel & door handle
    c.rect(53, 80, 58, 87, stl[3])
    c.vline(59, 77, 80, kuro[1])
    # Outdoor wall light above dx=3 door + red Shitamachi wall mailbox (x=63..66)
    c.rect(54, 62, 57, 63, wh[6])
    c.rect(63, 72, 66, 77, red[3])
    c.hline(63, 66, 72, red[4])
    c.hline(64, 65, 74, wh[6])
    # Small blue plastic utility bucket & potted plant beside right corner (x=67..73, y=82..90)
    c.rect(68, 85, 72, 89, blu[3])
    c.hline(68, 72, 85, blu[5])
    c.disc(70, 82, 2, R["foliage"][4])
    c.px(69, 81, R["foliage"][5])

    # Vertical galvanized downspout pipe along right edge (x=73..74, y=28..89)
    c.vline(73, 28, 89, stl[5])
    c.vline(74, 28, 89, stl[2])
    for py in (36, 54, 72):
        c.hline(73, 74, py, stl[1])

    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("jp-ogv2-shrine-torii.png", (48, 64), build_shrine_torii),
        ("jp-ogv2-shrine-haiden.png", (96, 96), build_shrine_haiden),
        ("jp-ogv2-shrine-chozuya.png", (48, 48), build_shrine_chozuya),
        ("jp-ogv2-jizo-hokora.png", (32, 32), build_jizo_hokora),
        ("jp-ogv2-bld-shogakko.png", (144, 128), build_bld_shogakko),
        ("jp-ogv2-bld-machi-kouba.png", (80, 96), build_bld_machi_kouba),
    ]

    for filename, expected_size, builder in specs:
        canvas = builder()
        im = canvas.to_image()
        assert im.size == expected_size, f"{filename}: expected {expected_size}, got {im.size}"

        # Extra structural invariant check on torii walk-through tile (1,3)
        if filename == "jp-ogv2-shrine-torii.png":
            for ty in range(48, 64):
                for tx in range(16, 32):
                    assert im.getpixel((tx, ty))[3] == 0, f"Torii (1,3) non-transparent at ({tx},{ty})"

        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")

        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        file_sha = hashlib.sha256(out_path.read_bytes()).hexdigest()
        status = "PASS" if rep.ok else f"FAIL({rep.errors})"
        print(
            f"{filename:28s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} pb={rep.pure_black_pixels} "
            f"pixel_sha256={rep.pixel_sha256} file_sha256={file_sha} [{status}]"
        )
        if not rep.ok:
            raise SystemExit(f"Verification failed for {filename}: {rep.errors}")


if __name__ == "__main__":
    main()
