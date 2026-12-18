#!/usr/bin/env python3
"""
Modern Objects 2000 — Batch c16_b06
박물관 유물 유리진열관·자연사·역사전시 10종
1-Pass Blank-Slate Pixel Art Generator (Locked to fable-city.json, pv=0, av=0, #000000=0px)
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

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
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, item_id: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{item_id}.png"
        self.img.save(out)
        return out


def draw_ground_shadow(cv: Canvas, x0: int, y0: int, x1: int, y1: int, right_ext: int = 2) -> None:
    """Opaque bottom-right ground projection shadow (no semi-transparent alpha)."""
    sh_dark = P["kuro"][0]
    sh_mid = P["asphalt"][0]
    # Bottom shadow strip
    cv.hline(x0 + 2, x1 + right_ext, y1 + 1, sh_dark)
    if y1 + 2 < cv.h:
        cv.hline(x0 + 4, x1 + right_ext - 1, y1 + 2, sh_mid)
    # Right side ground cast shadow near base
    for y in range(max(y0 + (y1 - y0) // 2, y1 - 7), y1 + 1):
        for dx in range(1, right_ext + 1):
            cv.set(x1 + dx, y, sh_dark if dx == 1 else sh_mid)


# ---------------------------------------------------------------------------
# 1. mo2k-c16-museum-celadon (2x3 = 32x48, Class A)
# 박물관 유리 진열관(고려청자 매병 전시)
# ---------------------------------------------------------------------------
def gen_museum_celadon() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48
    x0, x1 = 3, 27  # width 25px, centered with room for 2px right ground shadow

    draw_ground_shadow(cv, x0, 2, x1, 45, right_ext=2)

    # Top climate/lighting canopy hood — Class A 6px parallel 3/4 top face (y=2..7)
    cv.rect(x0, 2, x1, 7, P["kuro"][2])
    cv.hline(x0 + 1, x1 - 1, 2, P["kuro"][1])  # back top edge
    cv.rect(x0 + 1, 3, x1 - 1, 6, P["kuro"][3])
    cv.rect(x0 + 2, 3, x1 - 5, 5, P["kuro"][4])  # top-left light catch
    # Recessed roof vent/sensor panel on top face
    cv.rect(x0 + 6, 4, x1 - 6, 5, P["kuro"][2])
    cv.set(x0 + 8, 4, P["teal"][4])  # tiny climate status indicator
    cv.vline(x0, 2, 9, P["kuro"][0])
    cv.vline(x1, 2, 9, P["kuro"][0])
    # 1px crisp front edge + 1px spotlight soffit eave
    cv.hline(x0 + 1, x1 - 1, 8, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, 9, P["kuro"][1])
    # Embedded twin warm spotlights under canopy
    cv.hline(9, 12, 9, P["yellow"][4])
    cv.hline(18, 21, 9, P["yellow"][4])
    cv.set(10, 9, P["cream"][6])
    cv.set(19, 9, P["cream"][6])

    # Glass vitrine chamber (y=10..33)
    cv.rect(x0 + 1, 10, x1 - 1, 33, P["glass"][0])
    # Back inner wall plane & spotlight cone glow
    cv.rect(x0 + 3, 11, x1 - 3, 29, P["glass"][1])
    cv.rect(x0 + 6, 10, x1 - 6, 24, P["tile"][1])
    cv.rect(x0 + 8, 10, x1 - 8, 18, P["tile"][2])
    # Inner rear glass corner lines (3/4 depth inside box)
    cv.vline(x0 + 3, 10, 29, P["glass"][2])
    cv.vline(x1 - 3, 10, 29, P["tile"][0])

    # Velvet interior riser plinth inside glass (y=28..33)
    # 3px 3/4 top deck of inner velvet block
    cv.rect(x0 + 3, 28, x1 - 3, 30, P["maple"][2])
    cv.hline(x0 + 3, x1 - 3, 28, P["maple"][3])
    cv.hline(x0 + 3, x1 - 3, 30, P["maple"][4])
    cv.rect(x0 + 3, 31, x1 - 3, 33, P["maple"][1])
    cv.hline(x0 + 3, x1 - 3, 33, P["maple"][0])
    # Contact shadow of vase on velvet top
    cv.hline(12, 19, 29, P["maple"][0])

    # === KOREAN GORYEO CELADON MAEBYEONG VASE (고려청자 상감운학문 매병) ===
    # Mouth (y=13..14), voluptuous broad shoulders (y=15..20), tapering waist to foot (y=21..28)
    profile = [
        (13, 14, 16),  # rolled narrow lip
        (14, 14, 16),  # short neck
        (15, 12, 18),  # upper shoulder curve
        (16, 11, 19),  # broad shoulder
        (17, 10, 20),  # widest shoulder
        (18, 10, 20),
        (19, 10, 20),
        (20, 11, 19),  # upper belly
        (21, 11, 19),
        (22, 12, 18),  # tapering body
        (23, 12, 18),
        (24, 12, 18),
        (25, 13, 17),  # slender lower waist
        (26, 13, 17),
        (27, 13, 17),
        (28, 12, 18),  # slightly flared celadon foot ring
    ]
    for y, lx, rx in profile:
        for x in range(lx, rx + 1):
            rel = (x - lx) / max(1, (rx - lx))
            if x == lx:
                c = P["midori"][2]
            elif x == rx:
                c = P["midori"][1]
            elif rel < 0.32:
                c = P["midori"][5]
            elif rel < 0.62:
                c = P["midori"][4]
            else:
                c = P["midori"][3]
            cv.set(x, y, c)

    # Jade glaze specular highlight on top-left shoulder & mouth rim
    cv.hline(14, 15, 13, P["midori"][7])
    cv.set(16, 13, P["midori"][5])
    cv.rect(12, 15, 14, 18, P["midori"][6])
    cv.set(12, 16, P["midori"][7])
    cv.set(13, 16, P["white"][6])  # glossy ceramic glint
    cv.set(12, 19, P["midori"][5])
    cv.set(13, 21, P["midori"][5])

    # Inlaid Sangam White Crane & Cloud motifs (백상감·흑상감 운학문)
    # tiny flying white crane on center belly
    cv.set(15, 18, P["white"][5])
    cv.set(16, 18, P["white"][6])
    cv.set(14, 19, P["white"][5])
    cv.set(17, 17, P["midori"][7])
    cv.set(15, 19, P["midori"][1])  # black sangam accent
    # second tiny cloud scroll lower right
    cv.set(17, 22, P["midori"][6])
    cv.set(16, 23, P["white"][5])
    # Celadon foot ring rim
    cv.hline(13, 17, 28, P["midori"][4])
    cv.set(12, 28, P["midori"][2])
    cv.set(18, 28, P["midori"][1])

    # Outer vertical glass frame & specular glass reflections
    cv.vline(x0, 10, 33, P["glass"][1])
    cv.vline(x0 + 1, 10, 33, P["glass"][3])
    cv.vline(x1, 10, 33, P["kuro"][0])
    cv.vline(x1 - 1, 10, 33, P["glass"][2])
    # Subtle diagonal glass sheen (top-left & bottom-right panes, avoiding vase face)
    cv.line(5, 12, 8, 15, P["glass"][5])
    cv.line(5, 16, 7, 18, P["glass"][4])
    cv.line(22, 22, 24, 24, P["glass"][4])

    # Front glass-to-plinth sill collar (y=34..35)
    cv.hline(x0, x1, 34, P["steel"][4])
    cv.set(x0, 34, P["kuro"][0])
    cv.set(x1, 34, P["kuro"][0])
    cv.hline(x0, x1, 35, P["kuro"][1])

    # Solid lower climate-controlled museum pedestal base (y=36..45)
    cv.rect(x0, 36, x1, 45, P["kuro"][2])
    cv.vline(x0, 35, 45, P["kuro"][0])
    cv.vline(x1, 35, 45, P["kuro"][0])
    cv.vline(x0 + 1, 36, 44, P["kuro"][3])
    cv.vline(x1 - 1, 36, 44, P["kuro"][1])
    # Recessed front panel + gold curatorial plaque
    cv.rect(x0 + 3, 37, x1 - 3, 42, P["kuro"][1])
    cv.rect(10, 38, 20, 41, P["yellow"][2])
    cv.hline(10, 20, 38, P["yellow"][4])
    cv.hline(11, 18, 39, P["cream"][5])  # title text line
    cv.hline(11, 16, 40, P["yellow"][3])  # subtitle line
    # Base kickplate
    cv.hline(x0 + 1, x1 - 1, 44, P["kuro"][1])
    cv.hline(x0, x1, 45, P["kuro"][0])

    cv.save("mo2k-c16-museum-celadon")
    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c16-museum-crown (2x3 = 32x48, Class A)
# 박물관 중앙 유리관(황금 왕관 국보 전시)
# ---------------------------------------------------------------------------
def gen_museum_crown() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48
    x0, x1 = 3, 27

    draw_ground_shadow(cv, x0, 3, x1, 45, right_ext=2)

    # Four-sided glass cube TOP PANE — Class A 6px parallel 3/4 top face (y=3..8)
    cv.rect(x0, 3, x1, 8, P["glass"][2])
    # Slim antique-brass perimeter bezel around glass cube top
    cv.hline(x0, x1, 3, P["cha"][1])
    cv.hline(x0 + 1, x1 - 1, 4, P["yellow"][2])
    cv.vline(x0, 3, 9, P["cha"][1])
    cv.vline(x1, 3, 9, P["cha"][0])
    # Clear 3/4 glass top interior + diagonal reflection + center micro-spotlight puck
    cv.rect(x0 + 2, 4, x1 - 2, 8, P["glass"][3])
    cv.line(x0 + 3, 7, x0 + 7, 4, P["glass"][5])
    cv.line(x0 + 6, 7, x0 + 9, 4, P["glass"][6])
    cv.rect(14, 5, 16, 6, P["yellow"][4])
    cv.set(15, 5, P["cream"][6])
    # 1px crisp front brass-glass edge (y=9) + 1px shadow eave (y=10)
    cv.hline(x0 + 1, x1 - 1, 9, P["yellow"][4])
    cv.set(x0 + 1, 9, P["cream"][5])
    cv.hline(x0 + 1, x1 - 1, 10, P["navy"][0])

    # Four-sided glass cube chamber (y=10..30)
    cv.rect(x0 + 1, 10, x1 - 1, 30, P["navy"][0])
    cv.rect(x0 + 3, 11, x1 - 3, 28, P["navy"][1])
    # Warm golden spotlight glow behind the royal crown
    cv.rect(8, 12, 22, 26, P["glass"][1])
    cv.vline(x0 + 3, 11, 27, P["glass"][2])  # rear-left glass corner line
    cv.vline(x1 - 3, 11, 27, P["navy"][0])  # rear-right glass corner line

    # Deep royal-indigo velvet display cushion inside glass cube (y=26..30)
    cv.rect(x0 + 2, 26, x1 - 2, 28, P["ink"][2])  # 3px 3/4 top deck of velvet mount
    cv.hline(x0 + 3, x1 - 3, 26, P["navy"][2])
    cv.rect(x0 + 2, 29, x1 - 2, 30, P["ink"][1])

    # === SILLA GOLDEN ROYAL CROWN (신라 금관 국보 — 出자형 입식 + 비취 곡옥) ===
    # Rear dark inner band hint (3/4 circular depth!)
    cv.hline(10, 20, 22, P["yellow"][1])
    cv.hline(9, 21, 23, P["orange"][2])

    # Center tall 出-shaped upright (x=14..16, y=12..24)
    cv.vline(15, 12, 24, P["yellow"][5])
    cv.vline(14, 13, 24, P["yellow"][4])
    cv.vline(16, 13, 24, P["yellow"][3])
    cv.set(15, 12, P["cream"][6])  # top finial sparkle
    # Upper horizontal branch of 出 (y=15..16)
    cv.hline(12, 18, 16, P["yellow"][4])
    cv.set(12, 15, P["yellow"][5])
    cv.set(18, 15, P["yellow"][4])
    # Lower horizontal branch of 出 (y=19..20)
    cv.hline(12, 18, 20, P["yellow"][4])
    cv.set(12, 19, P["yellow"][5])
    cv.set(18, 19, P["yellow"][3])

    # Left 出-shaped upright (x=9..10, y=14..24)
    cv.vline(9, 14, 24, P["yellow"][5])
    cv.vline(10, 15, 24, P["yellow"][3])
    cv.set(9, 14, P["cream"][6])
    cv.hline(8, 11, 17, P["yellow"][4])
    cv.set(8, 16, P["yellow"][5])
    cv.hline(8, 11, 21, P["yellow"][4])

    # Right 出-shaped upright (x=20..21, y=14..24)
    cv.vline(20, 15, 24, P["yellow"][4])
    cv.vline(21, 14, 24, P["yellow"][3])
    cv.set(20, 14, P["yellow"][5])
    cv.hline(19, 22, 17, P["yellow"][4])
    cv.set(22, 16, P["yellow"][3])
    cv.hline(19, 22, 21, P["yellow"][3])

    # Outer antler prongs at far left (x=7) and far right (x=23)
    cv.vline(7, 18, 24, P["yellow"][3])
    cv.set(7, 17, P["yellow"][4])
    cv.vline(23, 18, 24, P["yellow"][2])
    cv.set(23, 17, P["yellow"][3])

    # Front Golden Circlet Headband (y=24..26, curved 3/4 band)
    cv.rect(8, 24, 22, 26, P["yellow"][4])
    cv.hline(8, 22, 24, P["yellow"][5])
    cv.hline(10, 17, 24, P["cream"][6])  # dazzling gold highlight
    cv.hline(8, 22, 26, P["yellow"][2])
    cv.vline(7, 23, 25, P["yellow"][3])
    cv.vline(23, 23, 25, P["yellow"][2])
    # Embossed gold dots along circlet
    for gx in (9, 12, 15, 18, 21):
        cv.set(gx, 25, P["orange"][3])

    # Dangling Golden Pendilia (드리개, x=9 & x=21, y=27..29)
    for px_x in (9, 21):
        cv.vline(px_x, 27, 29, P["yellow"][4])
        cv.set(px_x, 29, P["cream"][5])
    cv.set(11, 27, P["yellow"][3])
    cv.set(19, 27, P["yellow"][3])

    # Tiny Jade Comma-Beads (비취 곡옥 — jade green/teal accents!)
    for jx, jy in [(13, 15), (17, 15), (14, 18), (16, 21), (10, 19), (20, 19), (11, 25), (19, 25)]:
        cv.set(jx, jy, P["green"][4])
    cv.set(15, 14, P["teal"][5])
    cv.set(9, 28, P["green"][5])
    cv.set(21, 28, P["green"][4])

    # Glass cube vertical edges & front reflection
    cv.vline(x0, 9, 30, P["cha"][1])
    cv.vline(x0 + 1, 10, 30, P["glass"][4])
    cv.vline(x1 - 1, 10, 30, P["glass"][2])
    cv.vline(x1, 9, 30, P["kuro"][0])
    cv.line(5, 12, 7, 14, P["glass"][6])

    # Stepped brass & stone pedestal collar (y=31..33)
    cv.hline(x0 - 1, x1 + 1, 31, P["yellow"][3])
    cv.set(x0 - 1, 31, P["cha"][1])
    cv.set(x1 + 1, 31, P["cha"][0])
    cv.hline(x0 - 1, x1 + 1, 32, P["ibushi"][4])
    cv.hline(x0, x1, 33, P["ibushi"][1])

    # Architectural charcoal-stone museum column plinth (y=34..45)
    cv.rect(x0, 34, x1, 45, P["ibushi"][2])
    cv.vline(x0, 33, 45, P["kuro"][0])
    cv.vline(x1, 33, 45, P["kuro"][0])
    cv.vline(x0 + 1, 34, 44, P["ibushi"][3])
    cv.vline(x1 - 1, 34, 44, P["ibushi"][0])
    # National Treasure plaque
    cv.rect(9, 36, 21, 40, P["kuro"][1])
    cv.box_outline(9, 36, 21, 40, P["yellow"][3])
    cv.hline(11, 19, 37, P["yellow"][5])
    cv.hline(11, 17, 39, P["white"][5])
    # Plinth base moulding
    cv.hline(x0 - 1, x1 + 1, 44, P["ibushi"][3])
    cv.hline(x0 - 1, x1 + 1, 45, P["kuro"][0])

    cv.save("mo2k-c16-museum-crown")
    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c16-museum-scroll-cs (4x2 = 64x32, Class A)
# 박물관 가로형 고문서·고지도 경사 유리케이스
# ---------------------------------------------------------------------------
def gen_museum_scroll_cs() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32
    x0, x1 = 2, 60  # width 59px, strictly vertical side walls!

    draw_ground_shadow(cv, x0, 18, x1, 29, right_ext=2)

    # Rear flat brass/charcoal lighting rail + angled 3/4 glass display deck (y=2..17)
    # Total top plane height = 15px (y=2..16) -> undeniable Class A 3/4 table vitrine!
    cv.rect(x0, 2, x1, 5, P["kuro"][3])
    cv.hline(x0, x1, 2, P["kuro"][0])
    cv.hline(x0 + 1, x1 - 1, 3, P["steel"][4])
    cv.hline(x0 + 2, x1 - 2, 5, P["yellow"][3])  # warm museum light strip lip

    # Walnut & steel slanted glass case frame (y=6..16)
    cv.rect(x0, 6, x1, 16, P["darkwood"][3])
    cv.vline(x0, 2, 23, P["darkwood"][0])
    cv.vline(x1, 2, 23, P["darkwood"][0])
    cv.vline(x0 + 1, 6, 16, P["wood"][5])
    cv.vline(x1 - 1, 6, 16, P["darkwood"][2])

    # Interior conservation linen mat inside glass (x=4..58, y=6..15)
    cv.rect(x0 + 2, 6, x1 - 2, 15, P["stone"][1])
    cv.hline(x0 + 2, x1 - 2, 6, P["stone"][0])  # inner back shadow under light rail
    # Center divider strip inside vitrine
    cv.vline(32, 6, 15, P["stone"][0])

    # === LEFT ARTIFACT: Unrolled Joseon Calligraphic Scroll (고문서 두루마리, x=6..30, y=7..14) ===
    # Left & right wooden scroll rollers with brass finials
    for rx in (6, 29):
        cv.vline(rx, 7, 14, P["darkwood"][2])
        cv.vline(rx + 1, 7, 14, P["wood"][4])
        cv.set(rx, 6, P["yellow"][4])
        cv.set(rx, 15, P["yellow"][3])
    # Silk brocade mounting borders
    cv.vline(8, 7, 14, P["straw"][3])
    cv.vline(28, 7, 14, P["straw"][2])
    # Aged Hanji scroll paper
    cv.rect(9, 7, 27, 14, P["cream"][5])
    cv.hline(9, 27, 7, P["cream"][6])
    cv.hline(9, 27, 14, P["cream"][3])
    cv.rect(14, 8, 22, 13, P["cream"][4])  # subtle aged paper patina
    # Vertical columns of brush ink calligraphy (한자/고어 붓글씨 행)
    for cx in (25, 23, 20, 18, 15, 13, 11):
        cv.vline(cx, 8, 13, P["ink"][1])
        cv.set(cx, 9, P["cream"][5])
        if cx % 2 == 0:
            cv.set(cx, 12, P["cream"][4])
        else:
            cv.set(cx, 8, P["ink"][0])
    # Two vermilion royal/scholar seal stamps (붉은 낙관 인장)
    cv.rect(10, 12, 11, 13, P["red"][3])
    cv.set(10, 12, P["red"][4])
    cv.set(25, 8, P["red"][3])

    # === RIGHT ARTIFACT: Antique Hand-Drawn Historical Map (대동여지도/고지도, x=34..56, y=7..14) ===
    cv.rect(34, 7, 56, 14, P["cream"][4])
    cv.box_outline(34, 7, 56, 14, P["straw"][2])
    cv.rect(35, 8, 55, 13, P["cream"][5])
    # Blue sea / coastline & winding river (해안선과 강줄기)
    cv.rect(35, 11, 39, 13, P["tile"][4])
    cv.rect(51, 8, 55, 13, P["tile"][4])
    cv.vline(51, 9, 12, P["cream"][4])  # jagged eastern peninsula coast
    cv.set(53, 12, P["cream"][4])  # island (Ulleung/Jeju hint)
    cv.set(42, 13, P["tile"][5])
    # Winding blue river across parchment
    cv.line(39, 11, 44, 10, P["blue"][3])
    cv.line(44, 10, 48, 11, P["blue"][4])
    # Mountain ridge strokes (백두대간 산맥 녹색/갈색 준법)
    for mx, my in [(45, 8), (46, 8), (47, 9), (48, 9), (49, 10), (49, 11), (48, 12), (43, 9), (41, 9)]:
        cv.set(mx, my, P["moss"][3])
    cv.set(46, 9, P["moss"][2])
    # Red capital fortress dot + compass cross
    cv.set(43, 10, P["red"][3])
    cv.set(44, 10, P["red"][4])
    cv.set(53, 9, P["ink"][1])
    cv.set(53, 10, P["red"][3])

    # Clear glass cover diagonal reflections across vitrine top without obscuring details
    cv.line(15, 7, 12, 10, P["glass"][6])
    cv.line(17, 7, 13, 11, P["white"][6])
    cv.line(49, 7, 46, 10, P["glass"][6])
    # Front 1px bright brushed-steel & walnut glass lip (y=17) + 1px shadow eave (y=18)
    cv.hline(x0 + 1, x1 - 1, 16, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, 17, P["wood"][6])
    cv.hline(x0 + 1, x1 - 1, 18, P["darkwood"][0])

    # Walnut front cabinet apron & drawers (y=19..23)
    cv.rect(x0 + 1, 19, x1 - 1, 23, P["darkwood"][3])
    cv.hline(x0 + 1, x1 - 1, 19, P["wood"][3])
    cv.hline(x0 + 1, x1 - 1, 23, P["darkwood"][0])
    # Recessed apron panels + two brass artifact caption plaques
    cv.rect(6, 20, 29, 22, P["darkwood"][2])
    cv.rect(34, 20, 57, 22, P["darkwood"][2])
    cv.rect(14, 20, 21, 21, P["yellow"][3])
    cv.hline(15, 20, 20, P["yellow"][5])
    cv.rect(42, 20, 49, 21, P["yellow"][3])
    cv.hline(43, 48, 20, P["yellow"][5])
    cv.set(31, 21, P["steel"][4])  # center security lock cylinder

    # Sturdy museum table legs with 3/4 depth (front legs y=24..29, inset rear legs y=24..27)
    # Rear legs (darker, higher foot)
    for rlx in (7, 53):
        cv.rect(rlx, 24, rlx + 2, 27, P["darkwood"][1])
        cv.vline(rlx + 2, 24, 27, P["darkwood"][0])
    # Front legs (left, center support, right) with brass foot ferrules
    for flx in (3, 30, 57):
        cv.rect(flx, 24, flx + 3, 29, P["darkwood"][3])
        cv.vline(flx, 24, 29, P["darkwood"][0])
        cv.vline(flx + 1, 24, 27, P["wood"][4])
        cv.vline(flx + 3, 24, 29, P["darkwood"][0])
        cv.hline(flx + 1, flx + 2, 28, P["yellow"][3])  # brass foot cuff
        cv.hline(flx, flx + 3, 29, P["darkwood"][0])

    # Horizontal stretcher bar linking legs for museum stability
    cv.hline(7, 29, 26, P["darkwood"][2])
    cv.hline(34, 56, 26, P["darkwood"][2])
    cv.hline(7, 29, 27, P["darkwood"][0])
    cv.hline(34, 56, 27, P["darkwood"][0])

    cv.save("mo2k-c16-museum-scroll-cs")
    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c16-dino-skull-ped (3x3 = 48x48, Class C)
# 자연사박물관 티라노 공룡 두개골 화석 전시
# ---------------------------------------------------------------------------
def gen_dino_skull_ped() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48
    px0, px1 = 4, 42

    draw_ground_shadow(cv, px0, 30, px1, 45, right_ext=2)

    # === CHARCOAL NATURAL-HISTORY MUSEUM PLINTH (y=30..45) ===
    # 6px parallel 3/4 top deck (y=30..35)
    cv.rect(px0, 30, px1, 35, P["ibushi"][3])
    cv.hline(px0, px1, 30, P["kuro"][1])
    cv.rect(px0 + 1, 31, px1 - 1, 34, P["ibushi"][4])
    cv.hline(px0 + 2, px1 - 8, 31, P["ibushi"][5])  # top-left highlight
    # Fossil shadow cast onto plinth top deck
    cv.rect(11, 32, 35, 34, P["ibushi"][2])
    cv.rect(14, 32, 32, 33, P["ibushi"][1])
    # 1px bright front bevel (y=36) + 1px shadow eave (y=37)
    cv.hline(px0 + 1, px1 - 1, 36, P["ibushi"][5])
    cv.hline(px0 + 1, px1 - 1, 37, P["kuro"][1])
    # Front vertical plinth face (y=38..45)
    cv.rect(px0, 38, px1, 45, P["kuro"][2])
    cv.vline(px0, 30, 45, P["kuro"][0])
    cv.vline(px1, 30, 45, P["kuro"][0])
    cv.vline(px0 + 1, 38, 44, P["kuro"][3])
    cv.vline(px1 - 1, 38, 44, P["kuro"][1])
    # Museum educational placard on front plinth
    cv.rect(16, 39, 31, 43, P["kuro"][1])
    cv.box_outline(16, 39, 31, 43, P["yellow"][3])
    cv.hline(18, 25, 40, P["yellow"][5])  # "T. REX" gold header
    cv.hline(18, 29, 41, P["white"][5])
    cv.hline(18, 27, 42, P["coolwhite"][3])
    cv.hline(px0, px1, 45, P["kuro"][0])

    # === DARK STEEL ARMATURE RODS (Class C open museum steel mounts, y=20..33) ===
    # Steel base plates bolted on plinth top
    cv.rect(15, 32, 19, 33, P["steel"][1])
    cv.set(16, 32, P["steel"][4])
    cv.rect(28, 32, 33, 33, P["steel"][1])
    cv.set(29, 32, P["steel"][4])
    # Front-left jaw support rod (x=16..17) & rear skull column (x=30..31)
    cv.vline(16, 22, 32, P["steel"][3])
    cv.vline(17, 22, 32, P["steel"][0])
    cv.vline(30, 17, 32, P["steel"][3])
    cv.vline(31, 17, 32, P["steel"][0])
    # Secondary angled brace rod behind (3/4 depth offset)
    cv.line(25, 25, 29, 31, P["steel"][1])

    # === FOSSILIZED TYRANNOSAURUS REX SKULL (x=5..42, y=3..29) ===
    # Facing 3/4 left-forward so both upper cranial table (3/4 top bone plane) and jaw fenestrae read dramatically!
    b_out = P["soil"][0]      # deep fossil outline (not #000000!)
    b_cav = P["ink"][0]       # deep eye/fenestra socket shadow
    b_shd = P["soil"][2]      # shaded bone underside
    b_mid = P["straw"][2]     # weathered ochre fossil bone
    b_lit = P["cream"][3]     # lit sandstone fossil bone
    b_top = P["cream"][4]     # 3/4 upper cranial ridge light
    b_hi = P["cream"][5]      # brow & nasal bone highlight
    tooth = P["cream"][6]     # gleaming fossil enamel teeth

    # 1) Upper Cranium & Snout Mass (y=3..18)
    upper_rows = [
        (3, 26, 36),   # high cranial parietal crest
        (4, 22, 39),   # broad 3/4 skull roof
        (5, 15, 41),   # nasal bridge + postorbital hornlets
        (6, 10, 42),   # snout top + squamosal rear
        (7, 8, 42),
        (8, 6, 42),
        (9, 5, 42),
        (10, 5, 42),
        (11, 5, 42),
        (12, 5, 41),
        (13, 5, 41),
        (14, 6, 41),
        (15, 6, 40),
        (16, 7, 40),   # upper alveolar tooth margin + jugal cheek
        (17, 23, 40),  # curved jugal cheek descending toward jaw joint
        (18, 32, 40),
        (19, 34, 40),
    ]
    for y, lx, rx in upper_rows:
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                c = b_out
            elif y <= 6:
                c = b_top if x < rx - 4 else b_lit
            elif y <= 12:
                c = b_lit if x < 33 else b_mid
            else:
                c = b_mid if x < 34 else b_shd
            cv.set(x, y, c)

    # Top outline & 3/4 cranial roof highlights (far right brow + near brow ridge)
    cv.hline(26, 36, 3, b_out)
    cv.hline(22, 25, 4, b_out)
    cv.hline(15, 21, 5, b_out)
    cv.hline(10, 14, 6, b_out)
    cv.hline(8, 9, 7, b_out)
    cv.hline(6, 7, 8, b_out)
    # 3/4 Cranial roof plane & rugose nasal ridge highlights
    cv.hline(24, 35, 4, b_hi)
    cv.hline(16, 37, 5, b_top)
    cv.hline(11, 26, 6, b_hi)  # lit nasal bridge
    cv.hline(8, 15, 7, b_hi)
    # Prominent T-Rex lacrimal/postorbital brow boss above eye!
    cv.rect(25, 6, 31, 7, b_hi)
    cv.set(27, 5, b_hi)
    # Far-side (back) orbital brow peeking at top-left for unmistakable 3/4 volume
    cv.hline(19, 23, 4, b_mid)

    # Organic Skull Fenestrae (rounded bone corners — no blocky square holes!)
    # Nostril (naris) near snout tip (x=7..10, y=10..12)
    cv.rect(7, 10, 10, 12, b_cav)
    cv.set(7, 10, b_mid)
    cv.set(10, 12, b_shd)
    # Large Antorbital Fenestra (organic D-arch, x=14..21, y=9..14)
    cv.rect(14, 9, 21, 14, b_cav)
    cv.set(14, 9, b_lit)
    cv.set(15, 9, b_shd)
    cv.set(21, 9, b_mid)
    cv.set(14, 14, b_mid)
    cv.set(21, 14, b_shd)
    # Inner recessed bone septum visible inside antorbital fenestra
    cv.vline(18, 10, 13, P["soil"][1])
    # Menacing Keyhole Orbital Eye Socket (x=25..30, y=9..15)
    cv.rect(25, 9, 30, 15, b_cav)
    cv.hline(25, 30, 8, b_shd)  # deep brow overhang shadow
    cv.set(25, 9, b_shd)
    cv.set(30, 9, b_shd)
    cv.set(25, 13, b_mid)       # T-Rex keyhole orbital constriction!
    cv.set(30, 13, b_shd)
    cv.set(25, 15, b_mid)
    cv.set(30, 15, b_shd)
    # Lateral Temporal Fenestra at rear of skull (x=34..38, y=9..15)
    cv.rect(34, 9, 38, 15, b_cav)
    cv.set(34, 9, b_mid)
    cv.set(38, 15, b_shd)
    cv.vline(34, 10, 14, P["soil"][1])

    # Sculpted curved upper gumline & cheekbone contour
    cv.hline(7, 22, 16, b_out)
    cv.hline(23, 31, 17, b_out)
    cv.hline(8, 22, 15, b_mid)
    cv.set(12, 13, b_shd)
    cv.set(23, 11, b_hi)  # lit lacrimal pillar between fenestra & eye
    cv.vline(23, 9, 15, b_lit)
    cv.vline(32, 9, 16, b_lit)  # postorbital bar

    # Gleaming Serrated Upper Teeth hanging into clear air gape (x=7..24, y=17..20)
    upper_teeth = [
        (7, 2), (9, 3), (11, 4), (13, 2), (15, 4), (17, 3), (19, 3), (21, 2), (23, 2)
    ]
    for tx, tlen in upper_teeth:
        for dy in range(tlen):
            cv.set(tx, 17 + dy, tooth if dy < tlen - 1 else b_hi)

    # 2) Articulated Open Lower Mandible (angled downward slightly for dramatic open roar gape!)
    jaw_rows = [
        (20, 34, 40),  # rear surangular hinge meeting upper skull
        (21, 32, 40),
        (22, 29, 39),
        (23, 25, 38),
        (24, 9, 37),   # lower tooth-bearing dentary bar
        (25, 8, 36),
        (26, 9, 35),
        (27, 11, 33),
        (28, 15, 29),  # chin & lower jaw curve
    ]
    for y, lx, rx in jaw_rows:
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 28:
                c = b_out
            elif y == 24 and x < 26:
                c = b_lit
            elif y <= 25:
                c = b_mid if x < 31 else b_shd
            else:
                c = b_shd
            cv.set(x, y, c)
    cv.hline(10, 25, 24, b_lit)
    cv.hline(11, 14, 28, b_out)
    cv.hline(30, 34, 27, b_out)
    # Mandibular fenestra (hole in rear lower jaw)
    cv.rect(28, 24, 32, 25, b_cav)
    # Lower teeth pointing upward into the open jaw gape (y=22..23 — clear gap below upper teeth!)
    for ltx in (10, 13, 16, 19, 22, 25):
        cv.set(ltx, 23, tooth)
        if ltx in (10, 16, 22):
            cv.set(ltx, 22, b_hi)

    # Small steel cradle clamp clips gripping jaw & skull underside
    cv.hline(15, 18, 27, P["steel"][4])
    cv.hline(29, 32, 26, P["steel"][4])

    cv.save("mo2k-c16-dino-skull-ped")
    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c16-mineral-vitrine (3x2 = 48x32, Class A)
# 자연사박물관 수정·운석 광물 표본 진열장
# ---------------------------------------------------------------------------
def gen_mineral_vitrine() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    x0, x1 = 2, 44  # width 43px, strictly vertical left/right edges

    draw_ground_shadow(cv, x0, 1, x1, 29, right_ext=2)

    # Top Hood — Class A 6px parallel 3/4 top face (y=1..6)
    cv.rect(x0, 1, x1, 6, P["kuro"][2])
    cv.hline(x0, x1, 1, P["kuro"][0])
    cv.rect(x0 + 1, 2, x1 - 1, 5, P["kuro"][3])
    cv.rect(x0 + 2, 2, x1 - 8, 4, P["kuro"][4])
    # Three recessed top LED driver hatches
    for hx in (7, 20, 33):
        cv.rect(hx, 3, hx + 6, 4, P["kuro"][2])
    cv.vline(x0, 1, 29, P["kuro"][0])
    cv.vline(x1, 1, 29, P["kuro"][0])
    # 1px bright front cornice lip (y=7) + 1px illuminated spotlight bar (y=8)
    cv.hline(x0 + 1, x1 - 1, 7, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, 8, P["kuro"][1])
    for lx in (8, 21, 34):
        cv.hline(lx, lx + 4, 8, P["coolwhite"][5])
        cv.set(lx + 2, 8, P["white"][6])

    # Glass mineral showcase chamber (y=9..21)
    cv.rect(x0 + 1, 9, x1 - 1, 21, P["ink"][0])
    cv.rect(x0 + 2, 9, x1 - 2, 19, P["glass"][0])
    # Subtle glass vertical divider mullions for 3 mineral bays
    cv.vline(16, 9, 20, P["glass"][2])
    cv.vline(30, 9, 20, P["glass"][2])
    # Three stepped dark-velvet specimen risers (y=18..21)
    for rx0, rx1 in [(4, 15), (18, 28), (32, 42)]:
        cv.rect(rx0, 18, rx1, 19, P["kuro"][3])  # 2px 3/4 riser top
        cv.rect(rx0, 20, rx1, 21, P["kuro"][1])

    # === SPECIMEN 1 (Left, x=5..14, y=10..18): Purple Amethyst Geode (자수정 정동석) ===
    # Dark basalt outer shell dome
    cv.rect(6, 11, 13, 18, P["stone"][1])
    cv.hline(7, 12, 10, P["stone"][2])
    cv.vline(5, 13, 17, P["stone"][2])
    cv.vline(14, 13, 17, P["stone"][0])
    # Split hollow crystal cavity packed with gleaming purple/magenta amethyst spikes!
    cv.rect(7, 11, 12, 17, P["pink"][1])
    cv.rect(8, 12, 11, 16, P["pink"][2])
    for ax, ay, ac in [
        (7, 12, P["pink"][4]), (8, 11, P["pink"][5]), (9, 13, P["pink"][4]),
        (10, 12, P["pink"][5]), (11, 14, P["pink"][3]), (8, 15, P["pink"][4]),
        (10, 16, P["pink"][4]), (12, 13, P["pink"][3]),
    ]:
        cv.set(ax, ay, ac)
    cv.set(9, 12, P["white"][6])  # bright crystal facet glint
    cv.set(11, 15, P["pink"][5])
    cv.hline(7, 12, 17, P["pink"][4])  # crystal rim band

    # === SPECIMEN 2 (Center, x=19..27, y=11..18): Golden Pyrite Cubes (황철석 정육면체 군집) ===
    # Main large 3/4 golden pyrite cube (x=21..26, y=11..17)
    cv.rect(21, 11, 26, 13, P["yellow"][4])  # 3/4 cube top face
    cv.hline(21, 25, 11, P["cream"][6])
    cv.rect(21, 14, 26, 17, P["yellow"][3])  # cube front face
    cv.vline(26, 12, 17, P["yellow"][1])     # shaded right edge
    cv.set(22, 14, P["yellow"][5])
    # Secondary interlocking smaller golden cube at front-left (x=19..22, y=14..18)
    cv.rect(19, 14, 22, 15, P["yellow"][5])
    cv.set(19, 14, P["cream"][6])
    cv.rect(19, 16, 22, 18, P["yellow"][2])
    cv.set(20, 16, P["yellow"][4])
    # Third tiny crystal cube at right (x=25..27, y=15..18)
    cv.rect(25, 15, 27, 16, P["straw"][4])
    cv.rect(25, 17, 27, 18, P["yellow"][1])

    # === SPECIMEN 3 (Right, x=33..41, y=11..18): Iron-Nickel Meteorite (철운석 표본) ===
    # Brass 3-prong specimen cradle pin
    cv.vline(37, 17, 18, P["yellow"][3])
    cv.set(35, 17, P["yellow"][4])
    cv.set(39, 17, P["yellow"][2])
    # Sculpted metallic meteorite mass with regmaglypt thumbprint dimples
    cv.rect(34, 12, 40, 16, P["steel"][2])
    cv.hline(35, 39, 11, P["steel"][3])
    cv.vline(33, 13, 15, P["steel"][3])
    cv.vline(41, 13, 16, P["kuro"][1])
    cv.hline(35, 40, 17, P["kuro"][1])
    # Metallic fusion crust sheen & regmaglypt pits
    cv.set(35, 12, P["steel"][5])
    cv.set(36, 12, P["steel"][4])
    cv.set(34, 13, P["steel"][4])
    cv.set(36, 14, P["kuro"][1])   # regmaglypt hollow 1
    cv.set(37, 13, P["cha"][3])    # bronze-iron oxidation glint
    cv.set(39, 14, P["steel"][3])
    cv.set(38, 15, P["kuro"][1])   # regmaglypt hollow 2
    cv.set(35, 15, P["cha"][2])

    # Outer glass mullions & diagonal glass sheen
    cv.vline(x0 + 1, 9, 21, P["glass"][3])
    cv.vline(x1 - 1, 9, 21, P["glass"][1])
    cv.line(4, 10, 6, 12, P["glass"][5])
    cv.line(18, 10, 20, 12, P["glass"][5])
    cv.line(32, 10, 34, 12, P["glass"][5])

    # Lower Museum Cabinet Plinth & Specimen Data Cards (y=22..29)
    cv.hline(x0 + 1, x1 - 1, 22, P["steel"][4])
    cv.rect(x0 + 1, 23, x1 - 1, 28, P["kuro"][2])
    cv.hline(x0 + 1, x1 - 1, 23, P["kuro"][1])
    # Three crisp museum mineral ID plaques aligned under each specimen
    for lx0, accent in [(6, P["pink"][4]), (19, P["yellow"][4]), (33, P["steel"][4])]:
        cv.rect(lx0, 24, lx0 + 7, 26, P["kuro"][1])
        cv.set(lx0 + 1, 25, accent)  # mineral color key dot
        cv.hline(lx0 + 3, lx0 + 6, 25, P["white"][5])
    cv.hline(x0 + 1, x1 - 1, 28, P["kuro"][1])
    cv.hline(x0, x1, 29, P["kuro"][0])

    cv.save("mo2k-c16-mineral-vitrine")
    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c16-ship-model-case (3x2 = 48x32, Class A)
# 해양박물관 유리관 속 목조 범선 모형
# ---------------------------------------------------------------------------
def gen_ship_model_case() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    gx0, gx1 = 3, 43   # glass vitrine width 41px (strictly vertical walls)
    bx0, bx1 = 2, 44   # stepped walnut base width 43px

    draw_ground_shadow(cv, bx0, 21, bx1, 29, right_ext=2)

    # Glass Showcase Box TOP PANE — Class A 5px parallel 3/4 top face (y=2..6) + 1px front brass-glass edge (y=7)
    cv.rect(gx0, 2, gx1, 6, P["glass"][2])
    cv.hline(gx0, gx1, 2, P["cha"][1])
    cv.vline(gx0, 2, 20, P["cha"][1])
    cv.vline(gx1, 2, 20, P["kuro"][0])
    cv.rect(gx0 + 1, 3, gx1 - 1, 6, P["glass"][3])
    # Diagonal top glass reflections
    cv.line(gx0 + 3, 6, gx0 + 7, 3, P["glass"][5])
    cv.line(gx0 + 6, 6, gx0 + 9, 3, P["glass"][6])
    cv.line(gx1 - 10, 6, gx1 - 7, 3, P["glass"][5])
    # Brass corner brackets on vitrine top
    for cx in (gx0, gx0 + 1, gx1 - 1, gx1):
        cv.set(cx, 2, P["yellow"][3])
        cv.set(cx, 7, P["yellow"][4])
    cv.hline(gx0 + 2, gx1 - 2, 7, P["glass"][5])  # crisp 1px front glass-top edge

    # Glass Showcase Interior (y=8..20)
    cv.rect(gx0 + 1, 8, gx1 - 1, 20, P["glass"][0])
    cv.rect(gx0 + 3, 8, gx1 - 3, 19, P["tile"][0])
    cv.vline(gx0 + 3, 8, 19, P["glass"][1])  # inner back-left glass corner
    cv.vline(gx1 - 3, 8, 19, P["navy"][0])   # inner back-right glass corner

    # === MINIATURE WOODEN HISTORICAL TALL SHIP (목조 3마스트 범선 모형) ===
    # Two brass cradle stands on the walnut deck (x=16, x=30, y=19..20)
    for sx in (16, 30):
        cv.vline(sx, 19, 20, P["yellow"][4])
        cv.set(sx + 1, 20, P["yellow"][2])

    # Three tall wooden masts (foremast x=16, mainmast x=23, mizzenmast x=31)
    cv.vline(16, 8, 16, P["cedar"][4])
    cv.vline(23, 6, 16, P["cedar"][5])  # tallest mainmast rises near top glass
    cv.vline(31, 8, 15, P["cedar"][4])
    # Tiny maritime pennants at mastheads
    cv.hline(24, 25, 6, P["red"][4])
    cv.set(17, 8, P["blue"][4])
    cv.set(32, 8, P["yellow"][4])

    # Standing rigging lines (stays & shrouds in subtle slate/rope tone)
    cv.line(8, 15, 16, 9, P["glass"][3])
    cv.line(16, 9, 23, 7, P["glass"][3])
    cv.line(23, 7, 31, 9, P["glass"][3])
    cv.line(31, 9, 37, 14, P["glass"][2])

    # Horizontal wooden yards + billowing/furled cream canvas sails!
    # Foremast sails (x=13..19, y=9..14)
    cv.hline(13, 19, 9, P["cedar"][3])
    cv.rect(14, 10, 18, 11, P["cream"][5])
    cv.set(14, 10, P["cream"][6])
    cv.hline(13, 19, 12, P["cedar"][3])
    cv.rect(13, 13, 18, 14, P["cream"][5])
    cv.vline(18, 10, 14, P["cream"][3])

    # Mainmast upper & lower square sails (x=20..27, y=8..14)
    cv.hline(20, 26, 8, P["cedar"][4])
    cv.rect(21, 9, 25, 10, P["cream"][6])
    cv.vline(25, 9, 10, P["cream"][4])
    cv.hline(20, 27, 11, P["cedar"][4])
    cv.rect(20, 12, 26, 14, P["cream"][5])
    cv.rect(21, 12, 24, 13, P["cream"][6])
    cv.vline(26, 12, 14, P["cream"][3])

    # Mizzenmast lateen/furled sail (x=29..35, y=10..14)
    cv.line(29, 12, 34, 9, P["cedar"][4])
    cv.rect(30, 11, 34, 13, P["cream"][5])
    cv.set(30, 12, P["cream"][6])
    cv.vline(34, 10, 13, P["cream"][3])

    # Jib foresail near bowsprit (x=9..12, y=12..14)
    cv.line(9, 14, 12, 11, P["cream"][5])
    cv.line(10, 14, 12, 12, P["cream"][4])

    # Wooden Bowsprit (x=6..10, y=15..16)
    cv.line(6, 14, 10, 16, P["cedar"][5])

    # Curved Mahogany/Cedar Ship Hull with raised forecastle & high stern poop deck (x=10..38, y=14..19)
    # High stern castle (x=33..38, y=14..16) & bow forecastle (x=10..14, y=15..16)
    cv.rect(33, 14, 37, 16, P["wood"][5])
    cv.set(38, 14, P["yellow"][5])  # golden stern lantern!
    cv.rect(10, 15, 14, 16, P["wood"][5])
    # Upper deck sheer & gunwale (x=10..37, y=16..17)
    cv.hline(10, 37, 16, P["cedar"][5])  # warm deck rail highlight
    cv.hline(11, 36, 17, P["wood"][3])   # hull strake
    # Tiny golden brass gunports along broadside!
    for gpx in (14, 17, 20, 23, 26, 29, 32):
        cv.set(gpx, 17, P["yellow"][4])
    # Lower hull & copper/dark-timber keel (y=18..19)
    cv.hline(12, 35, 18, P["wood"][4])
    cv.hline(14, 33, 19, P["wood"][2])

    # Outer front glass vertical highlights
    cv.vline(gx0 + 1, 8, 20, P["glass"][4])
    cv.vline(gx1 - 1, 8, 20, P["glass"][2])

    # === POLISHED WALNUT MUSEUM SHOWCASE BASE (y=21..29) ===
    # 2px stepped 3/4 walnut deck rim around the glass case
    cv.hline(bx0, bx1, 21, P["wood"][5])
    cv.set(bx0, 21, P["darkwood"][0])
    cv.set(bx1, 21, P["darkwood"][0])
    cv.hline(bx0 + 1, bx1 - 1, 22, P["wood"][6])  # bright front bevel
    # Rich dark-walnut front cabinet moulding (y=23..29)
    cv.rect(bx0, 23, bx1, 29, P["darkwood"][3])
    cv.vline(bx0, 21, 29, P["darkwood"][0])
    cv.vline(bx1, 21, 29, P["darkwood"][0])
    cv.hline(bx0 + 1, bx1 - 1, 23, P["darkwood"][1])
    cv.rect(bx0 + 2, 24, bx1 - 2, 27, P["darkwood"][2])
    # Engraved brass maritime nameplate in center
    cv.rect(18, 25, 28, 26, P["yellow"][3])
    cv.hline(19, 27, 25, P["yellow"][5])
    cv.hline(bx0 + 1, bx1 - 1, 28, P["wood"][3])
    cv.hline(bx0, bx1, 29, P["darkwood"][0])

    cv.save("mo2k-c16-ship-model-case")
    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c16-armor-display (2x3 = 32x48, Class A)
# 역사박물관 유리관 속 전통 갑옷·투구 전시
# ---------------------------------------------------------------------------
def gen_armor_display() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48
    x0, x1 = 3, 27

    draw_ground_shadow(cv, x0, 1, x1, 45, right_ext=2)

    # Top Security Canopy — Class A 6px parallel 3/4 top face (y=1..6)
    cv.rect(x0, 1, x1, 6, P["kuro"][2])
    cv.hline(x0, x1, 1, P["kuro"][0])
    cv.rect(x0 + 1, 2, x1 - 1, 5, P["kuro"][3])
    cv.rect(x0 + 2, 2, x1 - 5, 4, P["cha"][2])  # warm bronze-charcoal top sheen
    cv.vline(x0, 1, 45, P["kuro"][0])
    cv.vline(x1, 1, 45, P["kuro"][0])
    # 1px front metallic trim (y=7) + 1px warm spotlight soffit (y=8)
    cv.hline(x0 + 1, x1 - 1, 7, P["steel"][4])
    cv.hline(x0 + 1, x1 - 1, 8, P["kuro"][1])
    cv.hline(11, 19, 8, P["yellow"][4])
    cv.set(15, 8, P["cream"][6])

    # Tall Glass Security Vitrine Chamber (y=9..35)
    cv.rect(x0 + 1, 9, x1 - 1, 35, P["kuro"][0])
    cv.rect(x0 + 2, 9, x1 - 2, 34, P["glass"][0])
    cv.rect(x0 + 4, 10, x1 - 4, 33, P["ink"][0])
    cv.vline(x0 + 3, 10, 33, P["glass"][1])

    # Wooden museum armor T-stand post & inner base block (y=31..35)
    cv.vline(15, 17, 34, P["darkwood"][3])
    cv.vline(16, 17, 34, P["darkwood"][1])
    cv.rect(x0 + 3, 33, x1 - 3, 35, P["darkwood"][2])
    cv.hline(x0 + 3, x1 - 3, 33, P["wood"][4])

    # === HISTORICAL KOREAN LACQUERED WARRIOR ARMOR & HELMET (두정갑·찰갑과 투구) ===
    # 1) Red horsehair finial plume (전립모 붉은 상모, y=9..11)
    cv.vline(15, 9, 11, P["red"][4])
    cv.set(14, 10, P["red"][5])
    cv.set(16, 10, P["red"][3])

    # 2) Conical Iron & Gilt-Brass Helmet (투구, x=11..19, y=11..17)
    cv.hline(14, 16, 11, P["yellow"][4])
    cv.rect(12, 12, 18, 14, P["steel"][3])
    cv.vline(13, 12, 14, P["steel"][5])  # iron bowl highlight
    cv.vline(15, 12, 14, P["yellow"][4])  # central gilt rib
    cv.vline(18, 12, 14, P["steel"][1])
    # Golden brow band & visor (이마가리개, y=15)
    cv.hline(11, 19, 15, P["yellow"][4])
    cv.set(13, 15, P["cream"][6])
    # Studded crimson neck/ear flaps (드림, x=10..12 & x=18..20, y=15..18) + dark shadow hollow for face
    cv.rect(13, 16, 17, 17, P["kuro"][0])
    cv.rect(10, 15, 12, 18, P["maple"][3])
    cv.rect(18, 15, 20, 18, P["maple"][2])
    cv.set(11, 16, P["yellow"][4])
    cv.set(19, 16, P["yellow"][3])

    # 3) Pauldron Shoulder Guards (어깨 견철/비갑, x=8..22, y=19..22)
    cv.rect(8, 19, 22, 22, P["maple"][3])
    cv.hline(9, 21, 18, P["yellow"][3])  # gilt collar guard
    # Layered iron/lacquer shoulder scales on left (x=8..10) & right (x=20..22)
    cv.rect(8, 19, 10, 23, P["maple"][4])
    cv.rect(20, 19, 22, 23, P["maple"][2])
    cv.hline(8, 10, 21, P["yellow"][4])
    cv.hline(20, 22, 21, P["yellow"][3])

    # 4) Studded Crimson Brigandine Coat & Lamellar Chest Mirror (두정갑 + 호심경, x=10..20, y=19..25)
    cv.rect(10, 19, 20, 25, P["maple"][3])
    cv.vline(10, 19, 31, P["maple"][4])
    cv.vline(20, 19, 31, P["maple"][1])
    # Circular gilt-steel chest mirror disc (호심경) in center chest
    cv.rect(13, 20, 17, 23, P["steel"][3])
    cv.box_outline(13, 20, 17, 23, P["yellow"][4])
    cv.set(14, 21, P["steel"][5])
    cv.set(15, 21, P["cream"][5])
    # Gold rivets on chest
    for rx in (11, 19):
        cv.set(rx, 20, P["yellow"][4])
        cv.set(rx, 22, P["yellow"][4])

    # 5) Embroidered Indigo & Gold Warrior Waist Belt (전대/허리띠, x=10..20, y=25..26)
    cv.rect(10, 25, 20, 26, P["navy"][3])
    cv.hline(10, 20, 25, P["navy"][4])
    cv.rect(14, 25, 16, 26, P["yellow"][5])  # central gilt belt buckle

    # 6) Split Lower Armored Skirt Tassets studded with gold rivets (갑옷 하단 자락, y=27..32)
    cv.rect(9, 27, 14, 32, P["maple"][3])   # left skirt panel
    cv.rect(16, 27, 21, 32, P["maple"][2])  # right skirt panel
    cv.vline(15, 27, 32, P["maple"][0])     # center split opening
    # Neat grid of gleaming gold brass studs (두정 금못) + hem trim
    for sy in (28, 30):
        for sx in (10, 12, 14, 17, 19):
            cv.set(sx, sy, P["yellow"][4])
    cv.hline(9, 14, 32, P["yellow"][3])
    cv.hline(16, 21, 32, P["yellow"][2])

    # Outer vitrine vertical glass highlights & diagonal glint
    cv.vline(x0 + 1, 9, 35, P["glass"][3])
    cv.vline(x1 - 1, 9, 35, P["glass"][1])
    cv.line(5, 11, 8, 14, P["glass"][5])
    cv.line(22, 25, 24, 27, P["glass"][4])

    # Lower Museum Security Pedestal (y=36..45)
    cv.hline(x0 + 1, x1 - 1, 36, P["steel"][4])
    cv.rect(x0 + 1, 37, x1 - 1, 44, P["kuro"][2])
    cv.hline(x0 + 1, x1 - 1, 37, P["kuro"][1])
    cv.vline(x0 + 1, 37, 44, P["kuro"][3])
    # Historical Dynasty Brass Plaque
    cv.rect(9, 39, 21, 42, P["kuro"][1])
    cv.hline(9, 21, 39, P["yellow"][3])
    cv.hline(11, 19, 40, P["yellow"][5])
    cv.hline(11, 17, 41, P["cream"][4])
    cv.hline(x0, x1, 45, P["kuro"][0])

    cv.save("mo2k-c16-armor-display")
    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c16-globe-orrery (2x3 = 32x48, Class C)
# 과학박물관 대형 황동 천구의·행성 모형
# ---------------------------------------------------------------------------
def gen_globe_orrery() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48

    draw_ground_shadow(cv, 5, 28, 26, 45, right_ext=2)

    # === OCTAGONAL DARK-OAK DISPLAY PEDESTAL (x=5..26, y=28..45) ===
    # 6px deep octagonal 3/4 top cap (y=28..33) — chamfered corners read unmistakably octagonal!
    oct_top_spans = [
        (28, 9, 22),
        (29, 7, 24),
        (30, 5, 26),
        (31, 5, 26),
        (32, 7, 24),
        (33, 9, 22),
    ]
    for y, lx, rx in oct_top_spans:
        for x in range(lx, rx + 1):
            if y == 28 or x == lx or x == rx:
                c = P["darkwood"][0]
            elif y == 33:
                c = P["wood"][5]  # crisp 1px front bevel of octagonal top
            else:
                c = P["wood"][4] if x < 18 else P["wood"][3]
            cv.set(x, y, c)
    cv.hline(9, 17, 29, P["wood"][5])
    # Shadow of brass base ring on wooden top
    cv.hline(11, 20, 31, P["darkwood"][2])

    # Three visible vertical octagonal facets (y=34..43)
    # Left angled facet (x=6..9), Center front facet (x=10..21), Right angled facet (x=22..25)
    for y in range(34, 44):
        cv.set(5, y, P["darkwood"][0])
        for x in range(6, 10):
            cv.set(x, y, P["darkwood"][3] if x > 6 else P["wood"][3])
        cv.set(10, y, P["wood"][4])  # front-left facet ridge highlight
        for x in range(11, 21):
            cv.set(x, y, P["darkwood"][4])
        cv.set(21, y, P["darkwood"][1])  # front-right facet ridge
        for x in range(22, 26):
            cv.set(x, y, P["darkwood"][1] if x < 25 else P["darkwood"][0])
        cv.set(26, y, P["darkwood"][0])
    # Eave shadow right under octagonal top overhang
    cv.hline(6, 25, 34, P["darkwood"][1])
    # Inlaid brass science plaque on center facet (x=12..19, y=37..40)
    cv.rect(12, 37, 19, 40, P["darkwood"][1])
    cv.rect(13, 38, 18, 39, P["yellow"][3])
    cv.hline(13, 17, 38, P["yellow"][5])
    # Stepped octagonal base moulding (y=44..45)
    cv.hline(5, 26, 44, P["wood"][3])
    cv.set(5, 44, P["darkwood"][0])
    cv.set(26, 44, P["darkwood"][0])
    cv.hline(6, 25, 45, P["darkwood"][0])

    # === TURNED BRASS PEDESTAL STEM & CLOCKWORK GEAR BASE (y=24..30) ===
    cv.hline(12, 19, 30, P["yellow"][3])
    cv.hline(13, 18, 29, P["yellow"][4])
    # Visible brass gear wheel teeth at y=28
    for gx in range(12, 20):
        cv.set(gx, 28, P["yellow"][5] if gx % 2 == 0 else P["cha"][2])
    cv.rect(14, 25, 17, 27, P["yellow"][3])
    cv.vline(15, 25, 27, P["yellow"][5])

    # === INTRICATE BRASS ARMILLARY SPHERE & PLANETARY ORRERY (x=5..26, y=2..25) ===
    cx, cy = 15.5, 13.5

    # 1) Back-half of horizontal Horizon Ring & Ecliptic Ring (drawn first for true 3D overlap!)
    for x in range(5, 27):
        dx = (x - cx) / 10.5
        if abs(dx) <= 1.0:
            dy = int(round(3.2 * (1.0 - dx * dx) ** 0.5))
            cv.set(x, int(cy) - dy, P["cha"][3])  # back horizon arc

    # 2) Polar Axis Rod tilted at 23.5 deg (from bottom-left x=11,y=22 to top-right x=20,y=4 + finial!)
    cv.line(11, 22, 20, 4, P["yellow"][2])
    cv.set(20, 3, P["yellow"][5])
    cv.set(21, 2, P["cream"][6])  # celestial north pole brass finial star!

    # 3) Inner Meridian / Colure Vertical Ellipse Ring (x=9..22, y=5..22)
    for deg_step in range(72):
        import math
        ang = deg_step * (2 * math.pi / 72)
        rx = int(round(cx + 6.2 * math.cos(ang)))
        ry = int(round(cy + 8.8 * math.sin(ang)))
        c = P["yellow"][3] if math.cos(ang) < 0 else P["cha"][3]
        cv.set(rx, ry, c)

    # 4) Outer Brass Meridian Circle + Lower Cradle Yoke (radius ~10.2, x=5..26, y=3..24)
    import math
    for deg_step in range(120):
        ang = deg_step * (2 * math.pi / 120)
        rx = int(round(cx + 10.0 * math.cos(ang)))
        ry = int(round(cy + 10.2 * math.sin(ang)))
        # Top-left lit bright brass, bottom-right shaded bronze
        light = -math.cos(ang) - math.sin(ang)
        if light > 0.7:
            c = P["yellow"][5]
        elif light > 0.0:
            c = P["yellow"][4]
        elif light > -0.7:
            c = P["yellow"][2]
        else:
            c = P["cha"][2]
        cv.set(rx, ry, c)
    # Thicken outer brass meridian ring slightly at cardinal poles & left/right arcs for crisp silhouette
    cv.hline(14, 17, 3, P["yellow"][5])
    cv.set(15, 2, P["yellow"][4])
    cv.hline(13, 18, 24, P["yellow"][3])
    cv.vline(5, 11, 16, P["yellow"][4])
    cv.vline(26, 11, 16, P["cha"][2])

    # 5) Central Orrery Brass Arms, Blazing Sun, and Orbiting Planets!
    # Tiny brass gear arms radiating from center (15..16, 13..14)
    cv.hline(9, 22, 14, P["yellow"][2])
    cv.line(11, 17, 20, 10, P["yellow"][3])
    # Central Golden Sun Sphere (x=14..17, y=12..15)
    cv.rect(14, 12, 17, 15, P["yellow"][4])
    cv.rect(14, 12, 16, 14, P["yellow"][5])
    cv.set(14, 12, P["cream"][6])
    cv.set(15, 13, P["cream"][6])
    # Planet 1: Azure-Green Earth + tiny silver Moon (left orbit x=9..10, y=12..13)
    cv.rect(9, 12, 10, 13, P["blue"][4])
    cv.set(9, 12, P["green"][4])
    cv.set(8, 11, P["coolwhite"][5])  # tiny Moon
    # Planet 2: Ringed Golden-Ochre Saturn (upper-right orbit x=20..21, y=9..10)
    cv.rect(20, 9, 21, 10, P["straw"][4])
    cv.set(19, 10, P["cream"][5])  # Saturn ring tip
    cv.set(22, 9, P["cream"][5])   # Saturn ring tip
    # Planet 3: Red Mars (lower-left-front x=11, y=17)
    cv.set(11, 17, P["red"][4])
    cv.set(12, 17, P["red"][3])
    # Planet 4: Pale Jupiter (lower-right x=20..21, y=16..17)
    cv.rect(20, 16, 21, 17, P["orange"][4])
    cv.set(20, 16, P["cream"][5])

    # 6) Front-half of Inclined Zodiac Ecliptic Band & Front Horizon Ring (overlapping in front!)
    for x in range(5, 27):
        dx = (x - cx) / 10.5
        if abs(dx) <= 1.0:
            dy = int(round(3.3 * (1.0 - dx * dx) ** 0.5))
            fy = int(cy) + dy
            cv.set(x, fy, P["yellow"][5] if x < 18 else P["yellow"][3])
            if x % 3 == 0:
                cv.set(x, fy + 1, P["cha"][2])  # degree graduation tick
    # Diagonal wide Zodiac Ecliptic Band sweeping across front from bottom-left (8,19) to top-right (23,8)
    cv.line(7, 18, 24, 9, P["yellow"][4])
    cv.line(7, 19, 24, 10, P["yellow"][3])
    cv.set(10, 17, P["cream"][6])
    cv.set(15, 14, P["yellow"][5])

    cv.save("mo2k-c16-globe-orrery")
    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c16-museum-touch-tbl (3x2 = 48x32, Class A)
# 박물관 인터랙티브 유물 탐색 터치 테이블
# ---------------------------------------------------------------------------
def gen_museum_touch_tbl() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    x0, x1 = 2, 44  # strictly vertical left/right outer edges!

    draw_ground_shadow(cv, 4, 25, 42, 29, right_ext=2)

    # === ANGLED MULTI-TOUCH KIOSK TABLE TOP (Class A: y=2..17, 16px deep 3/4 interactive deck!) ===
    # 4px flat brushed-aluminum rear deck shelf (y=2..5) + angled interactive glass top (y=6..16)
    cv.rect(x0, 2, x1, 5, P["steel"][3])
    cv.hline(x0, x1, 2, P["kuro"][0])
    cv.hline(x0 + 1, x1 - 1, 3, P["steel"][5])  # lit 3/4 rear aluminum deck
    # Subtle recessed speaker grille & NFC audio-guide tap pad on rear flat shelf
    cv.hline(8, 18, 4, P["kuro"][2])
    cv.hline(34, 39, 4, P["teal"][4])
    cv.hline(x0 + 1, x1 - 1, 5, P["kuro"][2])   # step seam into angled glass surface

    cv.rect(x0, 6, x1, 16, P["kuro"][2])
    cv.vline(x0, 2, 18, P["kuro"][0])
    cv.vline(x1, 2, 18, P["kuro"][0])
    cv.vline(x0 + 1, 3, 16, P["steel"][4])
    cv.vline(x1 - 1, 3, 16, P["steel"][2])

    # Glowing Multi-Touch Glass Screen Canvas (x=4..42, y=6..15)
    cv.rect(4, 6, 42, 15, P["navy"][0])
    cv.rect(5, 6, 41, 14, P["navy"][1])

    # 1) Left-Center 3D Holographic Artifact Blueprint Viewport (x=6..26, y=6..12)
    cv.rect(6, 6, 26, 12, P["navy"][0])
    cv.box_outline(6, 6, 26, 12, P["blue"][2])
    # Subtle blueprint coordinate grid dots
    for gx in (9, 13, 19, 23):
        for gy in (8, 10):
            cv.set(gx, gy, P["blue"][1])
    # Orbiting 3D cyan rotation ellipse ring around artifact
    cv.hline(10, 22, 10, P["glass"][4])
    cv.set(9, 9, P["glass"][3])
    cv.set(23, 9, P["glass"][3])
    # Glowing Cyan Wireframe 3D Blueprint of an Ancient Bronze/Celadon Vessel (x=13..19, y=7..11)
    cv.hline(15, 17, 7, P["teal"][5])
    cv.hline(13, 19, 8, P["glass"][5])
    cv.hline(12, 20, 9, P["teal"][4])
    cv.hline(14, 18, 10, P["glass"][5])
    cv.hline(14, 18, 11, P["teal"][5])
    cv.vline(16, 7, 11, P["glass"][6])  # bright center wireframe meridian
    cv.set(13, 8, P["white"][6])        # glowing 3D mesh vertex node
    cv.set(19, 9, P["white"][6])
    # Corner 3D axis gizmo (X/Y/Z)
    cv.set(7, 11, P["white"][5])
    cv.set(8, 11, P["red"][4])
    cv.set(7, 10, P["green"][4])

    # 2) Right Curatorial Data Card & Multi-Touch Zoom Controls (x=28..40, y=6..12)
    cv.rect(28, 6, 40, 9, P["blue"][1])
    cv.hline(29, 35, 7, P["yellow"][4])     # artifact title highlight bar
    cv.hline(29, 39, 8, P["coolwhite"][5])  # description line
    # Glowing circular/pill touch buttons below card (y=10..11)
    cv.rect(28, 10, 31, 11, P["teal"][4])   # [360] button
    cv.rect(33, 10, 35, 11, P["blue"][4])   # [+] zoom
    cv.rect(37, 10, 39, 11, P["blue"][3])   # [i] audio/info

    # 3) Bottom Interactive Glowing Era Timeline Slider (x=6..40, y=13..14)
    cv.hline(6, 40, 14, P["blue"][2])
    # Glowing timeline era nodes (BC -> Silla -> Goryeo -> Joseon)
    cv.set(9, 14, P["glass"][5])
    cv.rect(16, 13, 17, 14, P["yellow"][5])  # active selected era node!
    cv.set(16, 13, P["white"][6])
    cv.set(24, 14, P["teal"][5])
    cv.set(31, 14, P["glass"][5])
    cv.set(38, 14, P["orange"][4])

    # Subtle diagonal glass touchscreen sheen
    cv.line(23, 6, 20, 9, P["glass"][6])

    # Crisp 2px sculpted brushed-aluminum front wrist-rest bevel (y=16..17) + eave shadow (y=18..19)
    cv.hline(x0 + 1, x1 - 1, 16, P["steel"][5])
    cv.hline(x0, x1, 17, P["steel"][3])
    cv.set(x0, 17, P["kuro"][0])
    cv.set(x1, 17, P["kuro"][0])
    cv.hline(x0 + 1, x1 - 1, 18, P["kuro"][0])
    # Angled side cheek brackets under table wings
    cv.rect(4, 18, 7, 20, P["kuro"][1])
    cv.rect(39, 18, 42, 20, P["kuro"][1])
    # Subtle glowing cyan ambient LED strip under front lip
    cv.hline(9, 37, 19, P["teal"][3])
    cv.hline(14, 32, 19, P["teal"][4])

    # === ARCHITECTURAL MUSEUM KIOSK PEDESTAL BASE (y=19..29) ===
    # Recessed sculptural double-column charcoal steel pedestal (x=8..38, y=20..26)
    cv.rect(8, 20, 38, 26, P["kuro"][2])
    cv.vline(8, 19, 26, P["kuro"][0])
    cv.vline(38, 19, 26, P["kuro"][0])
    cv.vline(9, 20, 26, P["kuro"][3])
    # Brushed-silver center access panel & headphone jack ports
    cv.rect(18, 21, 28, 25, P["steel"][2])
    cv.box_outline(18, 21, 28, 25, P["kuro"][1])
    cv.set(20, 23, P["teal"][4])   # RFID / audio-guide tap icon
    cv.set(21, 23, P["white"][5])
    cv.set(26, 23, P["kuro"][0])   # headphone jack

    # Wide weighted steel floor baseplate (x=4..42, y=27..29)
    cv.hline(4, 42, 27, P["steel"][4])
    cv.set(4, 27, P["kuro"][0])
    cv.set(42, 27, P["kuro"][0])
    cv.hline(4, 42, 28, P["kuro"][2])
    cv.hline(4, 42, 29, P["kuro"][0])

    cv.save("mo2k-c16-museum-touch-tbl")
    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c16-museum-shop-rack (3x2 = 48x32, Class A)
# 박물관 뮤지엄숍 도록·엽서·굿즈 매대
# ---------------------------------------------------------------------------
def gen_museum_shop_rack() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32
    x0, x1 = 2, 44  # strictly vertical birch gable sides!

    draw_ground_shadow(cv, x0, 3, x1, 29, right_ext=2)

    # === BIRCH-WOOD TOP SHELF DECK (Class A: 6px parallel 3/4 top face y=3..8 + 1px front lip y=9) ===
    cv.rect(x0, 3, x1, 8, P["cream"][4])
    cv.hline(x0, x1, 3, P["cedar"][2])
    cv.rect(x0 + 1, 4, x1 - 1, 7, P["cream"][5])
    cv.hline(x0 + 2, x1 - 6, 4, P["cream"][6])
    cv.vline(x0, 3, 29, P["cedar"][1])
    cv.vline(x1, 3, 29, P["cedar"][0])
    # 1px bright birch front edge (y=9) + 1px under-shelf shadow (y=10)
    cv.hline(x0 + 1, x1 - 1, 9, P["cream"][6])
    cv.hline(x0 + 1, x1 - 1, 10, P["cedar"][2])

    # === TOP-SHELF SOUVENIR REPLICAS & POSTCARD DISPLAY (protruding naturally y=1..7) ===
    # 1) Miniature Celadon & Gold Crown Gift Boxes on left (x=5..16, y=1..7)
    # Mini celadon box + tiny jade vase replica
    cv.rect(5, 3, 9, 7, P["teal"][2])
    cv.hline(5, 9, 3, P["teal"][4])
    cv.rect(6, 4, 8, 6, P["midori"][5])  # mini celadon inside window box
    cv.set(7, 4, P["white"][6])
    # Mini gold crown acrylic gift cube
    cv.rect(11, 2, 16, 7, P["navy"][2])
    cv.hline(11, 16, 2, P["glass"][5])
    cv.rect(12, 4, 15, 6, P["yellow"][4])
    cv.set(13, 3, P["yellow"][5])
    cv.set(14, 3, P["cream"][6])

    # 2) Acrylic Postcard Stand in center (x=19..29, y=1..7)
    cv.rect(19, 2, 29, 7, P["cedar"][3])
    # 3 colorful museum art postcards standing in slots
    cv.rect(20, 1, 22, 6, P["blue"][4])    # starry/cobalt art postcard
    cv.set(21, 2, P["yellow"][5])
    cv.rect(23, 1, 25, 6, P["red"][3])     # vermilion traditional painting card
    cv.set(24, 3, P["cream"][5])
    cv.rect(26, 1, 28, 6, P["midori"][4])  # celadon photo postcard
    cv.set(27, 2, P["white"][6])

    # 3) Rolled Exhibition Poster Tubes & Mini Bookmark Stand on right (x=32..41, y=2..7)
    cv.rect(32, 3, 41, 7, P["cedar"][2])
    for tx, tc in [(33, P["kinari"][4]), (35, P["white"][5]), (37, P["navy"][4]), (39, P["yellow"][4])]:
        cv.vline(tx, 1, 6, tc)
        cv.set(tx, 1, P["cream"][6])

    # === FRONT BIRCH DISPLAY BODY (y=11..29) ===
    # Left & Right birch side panels + center vertical birch divider at x=30
    cv.vline(x0 + 1, 10, 27, P["cedar"][5])
    cv.vline(x1 - 1, 10, 27, P["cedar"][4])
    cv.rect(x0 + 2, 11, x1 - 2, 26, P["cedar"][3])
    cv.vline(30, 11, 26, P["cream"][5])
    cv.vline(31, 11, 26, P["cedar"][1])

    # --- LEFT/CENTER BAY (x=4..29): 2-Tier Face-Out Glossy Art Catalogs (전시 도록 매대) ---
    # Tier 1 catalogs (y=11..17)
    cv.rect(4, 11, 29, 17, P["cedar"][1])
    catalogs_t1 = [
        (5, 9, P["navy"][2], P["yellow"][4], P["white"][6]),     # Royal Gold Crown catalog
        (11, 15, P["midori"][3], P["midori"][6], P["white"][5]), # Goryeo Celadon catalog
        (17, 21, P["cream"][5], P["ink"][1], P["red"][3]),       # Calligraphy & Ink catalog
        (23, 28, P["blue"][3], P["orange"][4], P["white"][6]),   # Modern Art Special catalog
    ]
    for cx0, cx1, bg, art_c, txt_c in catalogs_t1:
        cv.rect(cx0, 11, cx1, 17, bg)
        cv.hline(cx0 + 1, cx1 - 1, 12, txt_c)  # glossy title masthead
        cv.rect(cx0 + 1, 14, cx1 - 1, 16, art_c)
        cv.set(cx0 + 1, 14, P["white"][6])
    # Birch middle book-ledge lip (y=18..19)
    cv.hline(4, 29, 18, P["cream"][6])
    cv.hline(4, 29, 19, P["cedar"][2])

    # Tier 2 catalogs & souvenir artbooks (y=20..26)
    cv.rect(4, 20, 29, 26, P["cedar"][1])
    catalogs_t2 = [
        (5, 10, P["maple"][3], P["yellow"][4]),
        (12, 17, P["white"][5], P["blue"][3]),
        (19, 23, P["stone"][4], P["soil"][1]),  # Dino fossil catalog
        (25, 28, P["teal"][3], P["cream"][5]),
    ]
    for cx0, cx1, bg, art_c in catalogs_t2:
        cv.rect(cx0, 20, cx1, 26, bg)
        cv.hline(cx0 + 1, cx1 - 1, 21, P["white"][6] if bg != P["white"][5] else P["ink"][1])
        cv.rect(cx0 + 1, 23, cx1 - 1, 25, art_c)
    cv.hline(4, 29, 26, P["cream"][5])  # lower book rail

    # --- RIGHT BAY (x=32..42, y=11..26): Hanging Museum Canvas Eco Tote Bags (뮤지엄 에코백 2종) ---
    cv.rect(32, 11, 42, 26, P["cedar"][2])
    # Wooden pegs at y=11
    cv.set(35, 11, P["cream"][6])
    cv.set(39, 11, P["cream"][6])
    # Back/Right Navy Museum Tote Bag (x=37..41, y=12..24)
    cv.vline(38, 12, 15, P["navy"][3])
    cv.vline(40, 12, 15, P["navy"][3])
    cv.rect(37, 16, 41, 24, P["navy"][2])
    cv.vline(41, 16, 24, P["navy"][1])
    cv.rect(38, 18, 40, 21, P["yellow"][4])  # gold museum emblem on navy tote

    # Front/Left Natural Kinari Canvas Eco Tote Bag (x=33..38, y=12..25)
    cv.vline(34, 12, 15, P["kinari"][3])  # left shoulder strap
    cv.vline(36, 12, 15, P["kinari"][4])  # right shoulder strap
    cv.rect(33, 16, 38, 25, P["kinari"][4])
    cv.vline(33, 16, 25, P["cream"][6])   # bright canvas edge
    cv.vline(38, 16, 25, P["kinari"][2])
    cv.hline(33, 38, 25, P["kinari"][2])
    # Stylish geometric celadon/terracotta museum exhibition print on canvas tote!
    cv.rect(34, 18, 37, 22, P["teal"][4])
    cv.set(35, 19, P["white"][6])
    cv.hline(34, 37, 22, P["red"][3])
    cv.hline(34, 36, 17, P["ink"][1])     # tiny "MUSEUM" text bar

    # Solid Birch Plinth Base (y=27..29)
    cv.hline(x0 + 1, x1 - 1, 27, P["cream"][5])
    cv.hline(x0 + 1, x1 - 1, 28, P["cedar"][4])
    cv.hline(x0, x1, 29, P["cedar"][1])

    cv.save("mo2k-c16-museum-shop-rack")
    return cv.img


# ---------------------------------------------------------------------------
# 4x Labeled QA Preview Sheet Builder
# ---------------------------------------------------------------------------
def build_preview_4x(generated: list[tuple[dict, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 284
    cell_h = 278
    pad = 20
    header_h = 46

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h + pad
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 30, 42, 255))
    draw = ImageDraw.Draw(sheet)

    try:
        font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
        font_id = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 11)
        font_meta = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 11)
    except Exception:
        font_title = ImageFont.load_default()
        font_id = font_title
        font_meta = font_title

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c16_b06 (Museum Vitrines, Natural History & Heritage 10) @ 4x QA",
        fill=(242, 238, 234, 255),
        font=font_title,
    )

    for idx, (meta, im) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        # Card background (neutral slate checkerboard for transparent pixel inspection)
        card_x1 = cx0 + cell_w - 12
        card_y1 = cy0 + cell_h - 12
        draw.rectangle([cx0, cy0, card_x1, card_y1], fill=(44, 44, 58, 255), outline=(84, 86, 104, 255))

        up = im.resize((im.width * scale, im.height * scale), resample=Image.Resampling.NEAREST)
        stage_cx = cx0 + (cell_w - 12) // 2
        stage_cy = cy0 + 28 + (cell_h - 68) // 2
        px0 = stage_cx - up.width // 2
        py0 = stage_cy - up.height // 2

        # 16px tile grid at 4x (= 64px grid) behind sprite
        chk_a = (54, 54, 70, 255)
        chk_b = (48, 48, 62, 255)
        for ty in range(meta["h"]):
            for tx in range(meta["w"]):
                gx0 = px0 + tx * 16 * scale
                gy0 = py0 + ty * 16 * scale
                draw.rectangle(
                    [gx0, gy0, gx0 + 16 * scale - 1, gy0 + 16 * scale - 1],
                    fill=chk_a if (tx + ty) % 2 == 0 else chk_b,
                )
        draw.rectangle([px0 - 1, py0 - 1, px0 + up.width, py0 + up.height], outline=(112, 118, 138, 255))
        sheet.alpha_composite(up, (px0, py0))

        # Labels
        short_id = meta["id"].replace("mo2k-c16-", "")
        draw.text((cx0 + 8, cy0 + 6), f"#{idx + 1:02d} {short_id}", fill=(252, 250, 244, 255), font=font_id)
        spec_str = f"{meta['w']}x{meta['h']} ({im.width}x{im.height}px) | Class {meta['formClass']}"
        draw.text((cx0 + 8, card_y1 - 20), spec_str, fill=(164, 220, 192, 255), font=font_meta)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    items = {it["id"]: it for it in cat["batches"]["c16_b06"]["items"]}

    builders = [
        ("mo2k-c16-museum-celadon", gen_museum_celadon),
        ("mo2k-c16-museum-crown", gen_museum_crown),
        ("mo2k-c16-museum-scroll-cs", gen_museum_scroll_cs),
        ("mo2k-c16-dino-skull-ped", gen_dino_skull_ped),
        ("mo2k-c16-mineral-vitrine", gen_mineral_vitrine),
        ("mo2k-c16-ship-model-case", gen_ship_model_case),
        ("mo2k-c16-armor-display", gen_armor_display),
        ("mo2k-c16-globe-orrery", gen_globe_orrery),
        ("mo2k-c16-museum-touch-tbl", gen_museum_touch_tbl),
        ("mo2k-c16-museum-shop-rack", gen_museum_shop_rack),
    ]

    generated: list[tuple[dict, Image.Image]] = []
    for item_id, fn in builders:
        meta = items[item_id]
        im = fn()
        assert im.size == (meta["w"] * 16, meta["h"] * 16), f"Size mismatch for {item_id}: {im.size}"
        generated.append((meta, im))
        print(f"Generated {item_id}.png ({im.width}x{im.height})")

    build_preview_4x(generated)
    print(f"Wrote 4x QA sheet: {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
