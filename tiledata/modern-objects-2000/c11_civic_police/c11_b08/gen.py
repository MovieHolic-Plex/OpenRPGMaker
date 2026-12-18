#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c11_b08.

Batch: 부동산·세무서·변호사·금융 상담실 10종 (c11_b08)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, pv=0, av=0, #000000=0px)
Perspective: Strict Form-Class A/B 3/4 Orthographic (zero trapezoids, zero isometric side walls).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAW_PAL = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
P: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in RAW_PAL.items()
}
ALLOWED_RGB = {(r, g, b) for ramp in P.values() for (r, g, b, _) in ramp}
assert (0, 0, 0) not in ALLOWED_RGB, "Pure black must never exist in locked palette"


class Canvas:
    """Strict palette-locked pixel canvas with binary alpha."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if c[3] == 0:
                self.px[x, y] = (0, 0, 0, 0)
            else:
                rgb = (c[0], c[1], c[2])
                assert rgb in ALLOWED_RGB and rgb != (0, 0, 0), f"Illegal RGB {rgb}"
                self.px[x, y] = (c[0], c[1], c[2], 255)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.dot(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.dot(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.dot(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ground_shadow(self, x0: int, x1: int, y0: int, y1: int) -> None:
        """Opaque bottom-right directional ground shadow."""
        self.rect(x0 + 1, y0, x1, y1, P["pavement"][0])
        self.hline(x0 + 2, x1 + 1, y1, P["asphalt"][0])
        self.dot(x0, y0, P["pavement"][1])
        self.dot(x1 + 1, y0, P["pavement"][0])

    def save(self, stem: str) -> Path:
        PIECES_DIR.mkdir(parents=True, exist_ok=True)
        out = PIECES_DIR / f"{stem}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# 1. mo2k-c11-realtor-window-ls (3x2 = 48x32, Class B)
# 공인중개사 매물 시세 안내보드 — illuminated Korean realtor window display + counter base
# ---------------------------------------------------------------------------
def build_realtor_window_ls() -> tuple[str, str, str, Path]:
    c = Canvas(3, 2)
    c.ground_shadow(2, 45, 29, 31)

    # Upper illuminated display frame (Class B: slim 2px top aluminum bezel, y=1..20)
    c.box(2, 1, 45, 21, P["steel"][1], P["kuro"][1])
    c.hline(3, 44, 1, P["steel"][5])
    c.hline(3, 44, 2, P["steel"][3])
    c.vline(3, 2, 20, P["steel"][4])
    c.vline(44, 2, 20, P["steel"][2])

    # Illuminated Korean Realtor green/gold header band (y=3..6)
    c.rect(4, 3, 43, 6, P["green"][2])
    c.hline(4, 43, 3, P["green"][3])
    c.hline(4, 43, 6, P["green"][1])
    # Mini house roof emblem on left (x=6..10, y=3..6)
    c.hline(7, 9, 3, P["yellow"][5])
    c.hline(6, 10, 4, P["yellow"][4])
    c.rect(7, 5, 9, 6, P["white"][6])
    c.dot(8, 6, P["green"][2])
    # Crisp separated Korean sign blocks ("공인중개 · 시세")
    for bx in (13, 17, 21, 25):
        c.rect(bx, 4, bx + 2, 5, P["white"][6])
        c.dot(bx + 1, 5, P["green"][2])
    c.dot(29, 4, P["yellow"][5])
    for bx in (31, 34):
        c.rect(bx, 4, bx + 1, 5, P["yellow"][5])
    # Right badge "급매" pill
    c.rect(37, 4, 42, 5, P["red"][3])
    c.dot(38, 4, P["white"][6])
    c.dot(40, 4, P["yellow"][5])
    c.dot(41, 5, P["white"][6])

    # Backlit LED matrix holding 2 rows x 4 cols of distinctly separated glowing A4 cards (y=7..20)
    c.rect(4, 7, 43, 20, P["glass"][1])
    c.hline(4, 43, 7, P["glass"][5])
    c.hline(4, 43, 13, P["glass"][2])  # crisp 1px horizontal LED rail between row 1 & row 2!
    c.hline(4, 43, 20, P["glass"][0])

    badges = [
        P["red"][3],     # 급매
        P["blue"][3],    # 전세
        P["green"][3],   # 매매
        P["orange"][3],  # 월세
        P["blue"][3],
        P["red"][3],
        P["teal"][3],
        P["orange"][3],
    ]
    idx = 0
    for cy in (8, 14):
        for cx in (5, 15, 25, 35):
            # 8x5 glowing backlit paper card (cy..cy+4) leaving crisp 1px gap at y=13 and y=20
            c.rect(cx, cy, cx + 7, cy + 4, P["white"][6])
            c.hline(cx, cx + 7, cy + 4, P["coolwhite"][4])
            bcol = badges[idx]
            c.rect(cx, cy, cx + 3, cy, bcol)
            c.hline(cx + 4, cx + 7, cy, P["coolwhite"][3])
            # Miniature apartment floorplan schematic (left)
            plan_col = P["glass"][4] if (idx % 2 == 0) else P["lawn"][4]
            c.rect(cx + 1, cy + 1, cx + 3, cy + 3, P["glass"][6])
            c.dot(cx + 1, cy + 1, plan_col)
            c.dot(cx + 3, cy + 2, plan_col)
            c.dot(cx + 2, cy + 3, P["steel"][3])
            # Price highlight tag (right)
            pcol = P["yellow"][4] if idx not in (0, 5) else P["red"][4]
            c.hline(cx + 5, cx + 6, cy + 1, P["steel"][3])
            c.rect(cx + 4, cy + 2, cx + 6, cy + 3, pcol)
            if idx == 5:
                c.dot(cx + 2, cy + 2, P["red"][3])
            idx += 1

    # Lower 3/4 counter/sill base (Class B: 5px deep horizontal top ledge y=21..25 + front skirt y=26..29)
    c.box(1, 21, 46, 29, P["steel"][0], P["steel"][2])
    c.rect(2, 21, 45, 25, P["cedar"][5])
    c.hline(2, 45, 21, P["cedar"][3])
    c.hline(2, 45, 22, P["cedar"][6])
    c.hline(2, 45, 25, P["cedar"][4])
    c.hline(2, 45, 26, P["cream"][5])
    c.hline(2, 45, 27, P["wood"][1])
    c.rect(2, 28, 45, 29, P["green"][1])
    c.hline(3, 22, 28, P["green"][2])
    c.hline(25, 44, 28, P["green"][2])
    c.vline(23, 27, 29, P["steel"][1])

    # Take-away listing flyer stack & yellow business-card stand on counter ledge
    c.rect(6, 22, 11, 24, P["white"][6])
    c.hline(6, 11, 22, P["green"][3])
    c.hline(6, 11, 25, P["coolwhite"][3])
    c.rect(36, 22, 40, 24, P["yellow"][4])
    c.hline(37, 39, 23, P["white"][6])

    return ("mo2k-c11-realtor-window-ls", "3x2", "B", c.save("mo2k-c11-realtor-window-ls"))


# ---------------------------------------------------------------------------
# 2. mo2k-c11-realtor-desk-map (3x2 = 48x32, Class B)
# 부동산 중개사 상담 책상 & 지적도
# ---------------------------------------------------------------------------
def build_realtor_desk_map() -> tuple[str, str, str, Path]:
    c = Canvas(3, 2)
    c.ground_shadow(2, 45, 29, 31)

    # Subtle top of realtor's dark-leather office chair peeking behind the desk (x=20..28, y=4..7)
    c.box(20, 4, 28, 7, P["kuro"][0], P["kuro"][2])
    c.hline(21, 27, 4, P["kuro"][4])
    c.hline(21, 27, 5, P["kuro"][3])

    # Consultation desk outer vertical body (x=2..45, y=8..29)
    c.box(2, 8, 45, 29, P["wood"][0], P["wood"][3])

    # 9px deep 3/4 oak/cedar desktop surface (y=8..16)
    c.rect(3, 8, 44, 16, P["cedar"][5])
    c.hline(3, 44, 8, P["cedar"][6])
    c.hline(3, 28, 9, P["cedar"][6])
    for gx, gy in [(6, 12), (12, 15), (37, 11), (41, 14)]:
        c.hline(gx, gx + 2, gy, P["cedar"][4])
    c.hline(3, 44, 17, P["cream"][5])
    c.hline(3, 44, 18, P["wood"][1])

    # Front elevation: left cabinet door, center kneehole recess, right 2-drawer pedestal (y=19..28)
    c.rect(3, 19, 12, 28, P["wood"][4])
    c.box(4, 19, 11, 28, P["wood"][1], P["cedar"][3])
    c.hline(5, 10, 20, P["cedar"][4])
    c.vline(10, 22, 24, P["steel"][5])  # cabinet pull
    # Center recessed modesty panel
    c.rect(13, 19, 31, 27, P["wood"][1])
    c.rect(14, 20, 30, 26, P["wood"][2])
    c.rect(13, 28, 31, 29, P["pavement"][0])
    # Right 2-drawer pedestal with tactile 3D relief
    c.rect(32, 19, 44, 28, P["wood"][4])
    for dy in (19, 24):
        c.box(33, dy, 43, dy + 4, P["wood"][1], P["cedar"][3])
        c.hline(34, 42, dy + 1, P["cedar"][4])
        c.hline(37, 39, dy + 2, P["steel"][6])

    # Tucked 3/4 guest stool in front of center kneehole (x=17..26, y=21..30)
    c.rect(18, 29, 27, 30, P["asphalt"][0])
    c.box(17, 21, 26, 25, P["navy"][0], P["navy"][3])
    c.hline(18, 25, 22, P["navy"][4])
    c.hline(18, 25, 25, P["navy"][5])
    c.hline(17, 26, 26, P["navy"][1])
    c.vline(18, 27, 30, P["steel"][2])
    c.vline(19, 27, 30, P["steel"][4])
    c.vline(24, 27, 30, P["steel"][2])
    c.vline(25, 27, 30, P["steel"][4])

    # Spread Neighborhood Cadastral / Zoning Map (지적도) on desktop (x=15..33, y=9..16)
    c.box(15, 9, 33, 16, P["coolwhite"][3], P["white"][6])
    c.rect(16, 10, 20, 12, P["lawn"][4])
    c.rect(22, 10, 27, 12, P["yellow"][4])
    c.rect(29, 10, 32, 12, P["pink"][4])
    c.rect(16, 14, 20, 15, P["cream"][4])
    c.rect(22, 14, 27, 15, P["orange"][4])
    c.rect(29, 14, 32, 15, P["lawn"][5])
    c.hline(16, 32, 13, P["white"][6])
    c.vline(21, 10, 15, P["white"][6])
    c.vline(28, 10, 15, P["blue"][4])
    c.dot(25, 11, P["red"][3])
    c.dot(25, 10, P["red"][4])
    c.dot(19, 14, P["steel"][2])
    c.dot(20, 14, P["glass"][6])

    # Contract folder, red stamp pad (인주) & wooden seal (도장) on right desktop (x=35..43)
    c.rect(35, 9, 41, 13, P["blue"][2])
    c.rect(36, 10, 40, 12, P["white"][6])
    c.hline(37, 39, 11, P["coolwhite"][3])
    c.dot(39, 12, P["red"][3])
    c.rect(35, 14, 37, 15, P["red"][3])
    c.dot(36, 14, P["red"][4])
    c.vline(42, 12, 14, P["wood"][2])
    c.dot(42, 11, P["cedar"][5])
    c.dot(42, 15, P["red"][3])

    # Back-left Slim GIS LCD Monitor (Class B: 1-2px slim top bezel, x=4..14, y=2..11)
    c.rect(7, 10, 11, 11, P["steel"][2])
    c.vline(9, 9, 10, P["steel"][3])
    c.box(4, 2, 14, 9, P["kuro"][0], P["kuro"][1])
    c.hline(5, 13, 2, P["steel"][4])
    c.rect(5, 3, 13, 8, P["glass"][2])
    c.rect(5, 3, 9, 6, P["glass"][5])
    c.rect(6, 4, 8, 5, P["lawn"][4])
    c.dot(7, 4, P["red"][4])
    c.rect(10, 3, 13, 8, P["white"][5])
    c.hline(11, 12, 4, P["red"][3])
    c.hline(11, 12, 6, P["blue"][3])

    return ("mo2k-c11-realtor-desk-map", "3x2", "B", c.save("mo2k-c11-realtor-desk-map"))


# ---------------------------------------------------------------------------
# 3. mo2k-c11-bank-loan-booth (3x2 = 48x32, Class B)
# 은행 프라이빗 자산관리(PB) 상담대 — dark-walnut fluted desk contrasting 2 cream leather chairs
# ---------------------------------------------------------------------------
def build_bank_loan_booth() -> tuple[str, str, str, Path]:
    c = Canvas(3, 2)
    c.ground_shadow(3, 44, 28, 31)

    # Low back frosted-glass & walnut privacy divider (Class B: slim 1-2px top rail, y=2..7)
    c.box(4, 2, 43, 8, P["darkwood"][1], P["glass"][4])
    c.hline(4, 43, 2, P["yellow"][3])
    c.hline(5, 42, 3, P["glass"][6])
    c.rect(5, 4, 42, 7, P["glass"][5])
    for gx in (11, 12, 24, 25, 36):
        c.dot(gx, 4, P["white"][6])
        c.dot(gx - 1, 5, P["glass"][6])
    # Brass VIP PB crest plaque on back glass (x=21..26, y=4..6)
    c.rect(21, 4, 26, 6, P["navy"][1])
    c.rect(22, 4, 25, 5, P["yellow"][4])
    c.dot(23, 5, P["yellow"][5])

    # Upscale Dark-Walnut PB Desk (x=3..44, y=8..27)
    c.box(3, 8, 44, 27, P["darkwood"][0], P["darkwood"][3])
    # 8px deep 3/4 dark-walnut desktop (y=8..15)
    c.rect(4, 8, 43, 15, P["darkwood"][5])
    c.hline(4, 43, 8, P["wood"][5])
    c.hline(4, 43, 16, P["yellow"][3])       # 1px brass-inlaid front bevel
    c.hline(4, 43, 17, P["darkwood"][0])     # 1px eave shadow

    # Recessed Cream Leather Desk Blotter Pad (x=15..32, y=9..14)
    c.box(15, 9, 32, 14, P["cream"][2], P["cream"][5])
    c.hline(16, 31, 10, P["cream"][6])
    c.rect(17, 10, 23, 13, P["navy"][1])
    c.hline(18, 21, 11, P["yellow"][4])
    c.rect(24, 10, 29, 13, P["white"][6])
    c.hline(25, 28, 11, P["coolwhite"][3])
    c.dot(28, 12, P["red"][3])
    c.vline(31, 10, 13, P["yellow"][4])

    # Left: Sleek Wealth-Portfolio Tablet on stand (Class B 1px bezel, x=6..13, y=5..12)
    c.rect(8, 11, 11, 12, P["steel"][3])
    c.box(6, 5, 13, 11, P["kuro"][0], P["navy"][1])
    c.hline(7, 12, 5, P["steel"][5])
    c.rect(7, 7, 9, 9, P["yellow"][4])
    c.dot(9, 7, P["teal"][4])
    c.vline(11, 7, 9, P["green"][4])
    c.vline(12, 6, 9, P["red"][4])

    # Right: Delicate Porcelain Coffee/Tea Service on brass-trimmed walnut tray (x=34..42, y=10..14)
    c.box(34, 10, 42, 14, P["yellow"][2], P["darkwood"][2])
    # Porcelain saucer + espresso cup 1 (x=35..37, y=11..13)
    c.hline(35, 37, 13, P["coolwhite"][4])
    c.rect(35, 11, 36, 12, P["white"][6])
    c.dot(36, 11, P["wood"][2])
    # Silver teapot / carafe on right (x=39..41, y=10..13)
    c.rect(39, 11, 41, 13, P["white"][5])
    c.dot(40, 10, P["yellow"][4])
    c.dot(39, 11, P["white"][6])

    # Rich Fluted Dark-Walnut Front Apron with Brass Center Medallion (y=18..26)
    # Contrasts dramatically against the two cream-leather guest chairs!
    c.rect(4, 18, 43, 26, P["darkwood"][2])
    c.box(5, 19, 42, 25, P["darkwood"][1], P["darkwood"][3])
    for fx in range(7, 41, 3):
        c.vline(fx, 20, 24, P["wood"][3])
    # Center brass bank crest panel visible between the two chairs (x=21..26, y=20..24)
    c.box(21, 20, 26, 24, P["yellow"][2], P["darkwood"][2])
    c.rect(23, 21, 24, 23, P["yellow"][4])
    c.hline(5, 42, 26, P["yellow"][2])

    # Two Symmetrical Plush Cream-Leather Guest Armchairs in 3/4 view (x=7..18 and x=29..40, y=19..30)
    for cx in (7, 29):
        c.rect(cx + 1, 29, cx + 11, 30, P["asphalt"][0])
        # Visible 3/4 seat cushion ahead of backrest
        c.box(cx + 1, 19, cx + 10, 23, P["cream"][2], P["cream"][5])
        c.hline(cx + 2, cx + 9, 20, P["cream"][6])
        # Walnut armrests (left & right vertical arms)
        c.rect(cx, 20, cx + 1, 26, P["wood"][4])
        c.dot(cx, 20, P["cedar"][5])
        c.rect(cx + 10, 20, cx + 11, 26, P["wood"][3])
        c.dot(cx + 10, 20, P["wood"][5])
        # Plush cream leather backrest (3px top thickness + shaded back)
        c.box(cx + 1, 22, cx + 10, 27, P["cream"][1], P["cream"][4])
        c.hline(cx + 2, cx + 9, 22, P["white"][6])
        c.hline(cx + 2, cx + 9, 23, P["cream"][6])
        c.hline(cx + 2, cx + 9, 26, P["cream"][3])
        # Four walnut chair legs
        c.vline(cx + 1, 27, 29, P["darkwood"][2])
        c.vline(cx + 2, 28, 30, P["wood"][4])
        c.vline(cx + 9, 28, 30, P["wood"][4])
        c.vline(cx + 10, 27, 29, P["darkwood"][2])

    return ("mo2k-c11-bank-loan-booth", "3x2", "B", c.save("mo2k-c11-bank-loan-booth"))


# ---------------------------------------------------------------------------
# 4. mo2k-c11-insurance-desk (3x2 = 48x32, Class B)
# 세무·회계사무소 결산 장부 책상 — binders, slim spreadsheet monitor, paper-roll calculator, stamps
# ---------------------------------------------------------------------------
def build_insurance_desk() -> tuple[str, str, str, Path]:
    c = Canvas(3, 2)
    c.ground_shadow(2, 45, 29, 31)

    # Accountant desk outer steel & birch body (x=2..45, y=8..29)
    c.box(2, 8, 45, 29, P["steel"][0], P["steel"][2])

    # 9px deep 3/4 light-birch / warm-white desktop (y=8..16)
    c.rect(3, 8, 44, 16, P["cream"][5])
    c.hline(3, 44, 8, P["cream"][6])
    c.hline(3, 30, 9, P["cream"][6])
    c.hline(3, 44, 17, P["white"][6])
    c.hline(3, 44, 18, P["steel"][1])

    # Front steel 3-drawer filing pedestal (left, x=3..15) + kneehole + right ledger cabinet (x=33..44)
    c.rect(3, 19, 15, 28, P["steel"][3])
    for dy in (19, 22, 25):
        c.box(4, dy, 14, dy + 2, P["steel"][1], P["steel"][4])
        c.hline(8, 10, dy + 1, P["steel"][6])
    c.rect(16, 19, 32, 26, P["steel"][1])
    c.rect(17, 20, 31, 25, P["steel"][2])
    c.rect(16, 27, 32, 29, P["pavement"][0])
    c.rect(33, 19, 44, 28, P["steel"][3])
    c.box(34, 19, 43, 28, P["steel"][1], P["steel"][4])
    c.vline(35, 22, 25, P["steel"][6])

    # Back-left: Neat row of 5 upright Tax & Receipt Ring-Binders (x=4..14, y=3..11)
    binder_cols = [P["navy"][2], P["blue"][3], P["teal"][2], P["navy"][3], P["maple"][3]]
    for bi, bc in enumerate(binder_cols):
        bx = 4 + bi * 2
        c.rect(bx, 4, bx + 1, 11, bc)
        c.hline(bx, bx + 1, 3, P["white"][5])      # 3/4 top paper edge
        c.dot(bx, 6, P["white"][6])                # spine white label
        c.dot(bx, 7, P["coolwhite"][4])
        c.dot(bx, 9, P["steel"][5])                # ring pull hole

    # Front-left: Rubber Stamp Rack (고무인) + red stamp pad + clipped receipt stack
    c.rect(4, 13, 9, 15, P["steel"][3])
    for sx in (5, 7, 9):
        c.dot(sx, 12, P["blue"][3])
        c.dot(sx, 13, P["wood"][4])
    c.rect(11, 13, 13, 15, P["red"][3])
    c.dot(12, 14, P["red"][4])
    c.rect(14, 12, 17, 15, P["white"][6])          # neat receipt slip bundle
    c.hline(14, 17, 12, P["yellow"][4])            # yellow tax clip

    # Back-center: Slim Widescreen Spreadsheet Monitor (Class B: 1px bezel, x=18..31, y=2..10)
    c.rect(22, 10, 27, 11, P["steel"][2])
    c.vline(24, 9, 10, P["steel"][4])
    c.vline(25, 9, 10, P["steel"][3])
    c.box(18, 2, 31, 9, P["kuro"][0], P["white"][6])
    c.hline(19, 30, 2, P["steel"][4])
    c.hline(19, 30, 3, P["green"][2])
    for gx in (21, 24, 27):
        c.vline(gx, 4, 8, P["coolwhite"][3])
    c.hline(19, 30, 5, P["coolwhite"][4])
    c.hline(19, 30, 7, P["coolwhite"][4])
    c.hline(28, 29, 4, P["blue"][3])
    c.hline(28, 29, 6, P["green"][3])
    c.hline(28, 29, 8, P["red"][3])
    c.rect(19, 13, 28, 15, P["steel"][1])
    c.hline(20, 27, 14, P["coolwhite"][4])
    c.rect(30, 14, 31, 15, P["steel"][2])

    # Front-right: Heavy Desktop Paper-Roll Printing Calculator (x=34..43, y=4..15)
    # Curling white receipt paper tape roll arching out top (x=36..41, y=4..8)
    c.rect(37, 4, 41, 5, P["coolwhite"][4])        # curled back of paper roll
    c.box(36, 5, 40, 8, P["coolwhite"][3], P["white"][6])
    c.hline(37, 39, 6, P["blue"][4])
    c.dot(39, 7, P["red"][4])
    c.box(34, 8, 43, 15, P["steel"][1], P["steel"][5])
    c.hline(35, 42, 9, P["kuro"][0])
    c.hline(37, 41, 9, P["teal"][5])
    for ky in (11, 12, 13, 14):
        for kx in (35, 37, 39):
            c.dot(kx, ky, P["white"][5])
        c.dot(41, ky, P["blue"][3] if ky < 13 else P["orange"][4])

    return ("mo2k-c11-insurance-desk", "3x2", "B", c.save("mo2k-c11-insurance-desk"))


# ---------------------------------------------------------------------------
# 5. mo2k-c11-notary-seal-desk (2x2 = 32x32, Class A)
# 공증사무소 인감·도장 캐비닛 — Class A 7px top deck, brass embossing press, red ink, tubes
# ---------------------------------------------------------------------------
def build_notary_seal_desk() -> tuple[str, str, str, Path]:
    c = Canvas(2, 2)
    c.ground_shadow(3, 29, 29, 31)

    # Strictly vertical mahogany/walnut cabinet outer box (x=3..28, y=6..29)
    c.box(3, 6, 28, 29, P["darkwood"][0], P["darkwood"][3])

    # STRICT CLASS A 3/4 TOP DECK: 7px flat horizontal surface (y=6..12)
    c.rect(4, 6, 27, 12, P["wood"][4])
    c.hline(4, 27, 6, P["cedar"][5])
    c.box(5, 7, 26, 11, P["brick"][2], P["brick"][3])
    c.hline(4, 27, 13, P["cedar"][5])        # 1px crisp front bevel
    c.hline(4, 27, 14, P["darkwood"][0])     # 1px deep under-lip eave shadow

    # Front cabinet elevation (y=15..29): top row of 4 traditional seal drawers + symmetrical twin doors
    for dx in (4, 10, 16, 22):
        c.box(dx, 15, dx + 5, 18, P["darkwood"][1], P["wood"][3])
        c.hline(dx + 1, dx + 4, 16, P["wood"][4])
        c.dot(dx + 2, 17, P["yellow"][4])
        c.dot(dx + 3, 16, P["cream"][5])

    # Symmetrical mahogany panelled doors with brass corner accents & vertical brass handles (y=19..28)
    c.box(4, 19, 15, 28, P["darkwood"][1], P["darkwood"][3])
    c.box(6, 21, 13, 26, P["darkwood"][2], P["wood"][2])
    c.hline(7, 12, 21, P["wood"][4])
    c.box(16, 19, 27, 28, P["darkwood"][1], P["darkwood"][3])
    c.box(18, 21, 25, 26, P["darkwood"][2], P["wood"][2])
    c.hline(19, 24, 21, P["wood"][4])
    # Symmetrical gleaming brass handles + centered gold Notary balance crest medallion
    c.vline(14, 22, 25, P["yellow"][4])
    c.vline(17, 22, 25, P["yellow"][4])
    c.dot(9, 23, P["yellow"][4])
    c.dot(10, 23, P["yellow"][3])
    c.dot(21, 23, P["yellow"][4])
    c.dot(22, 23, P["yellow"][3])
    c.hline(3, 28, 29, P["darkwood"][1])

    # Props resting cleanly on the 7px 3/4 counter top:
    # 1) Left: Gleaming Brass Lever Embossing Seal Press (압인기, x=5..10, y=3..11)
    c.rect(5, 9, 9, 11, P["yellow"][2])
    c.hline(6, 9, 10, P["white"][6])
    c.rect(5, 5, 7, 9, P["yellow"][3])
    c.vline(6, 5, 8, P["yellow"][5])
    c.hline(6, 9, 6, P["yellow"][4])
    c.vline(8, 3, 6, P["yellow"][4])
    c.hline(8, 10, 3, P["yellow"][5])

    # 2) Center: Round Vermilion Ink Case (인주함) + boxwood seal (x=12..17, y=7..11)
    c.box(12, 8, 15, 11, P["yellow"][3], P["red"][3])
    c.rect(13, 9, 14, 10, P["red"][4])
    c.vline(17, 7, 10, P["cream"][4])
    c.dot(17, 7, P["cream"][6])
    c.dot(17, 10, P["red"][3])

    # 3) Right: Cylindrical Navy Certificate Tube + Red-Wax Stamped Document (x=19..26, y=3..11)
    c.rect(23, 5, 26, 10, P["navy"][2])
    c.vline(24, 5, 10, P["navy"][4])
    c.hline(23, 26, 4, P["yellow"][4])
    c.hline(24, 25, 3, P["yellow"][5])
    c.rect(19, 8, 22, 11, P["white"][6])
    c.hline(19, 22, 11, P["cream"][4])
    c.dot(20, 9, P["red"][3])
    c.dot(21, 10, P["yellow"][4])

    return ("mo2k-c11-notary-seal-desk", "2x2", "A", c.save("mo2k-c11-notary-seal-desk"))


# ---------------------------------------------------------------------------
# 6. mo2k-c11-pawnshop-cage (3x3 = 48x48, Class A)
# 전당포·환전소 철창 쇼케이스 카운터 — Class A top canopy, iron bars, watches, cameras, exchange sign
# ---------------------------------------------------------------------------
def build_pawnshop_cage() -> tuple[str, str, str, Path]:
    c = Canvas(3, 3)
    c.ground_shadow(2, 45, 45, 47)

    # Strictly vertical armored booth & showcase outer body (x=2..45, y=2..45)
    c.box(2, 2, 45, 45, P["kuro"][0], P["ibushi"][2])

    # STRICT CLASS A 3/4 TOP CORNICE DECK: 7px flat rectangular roof slab (y=2..8)
    c.rect(3, 2, 44, 8, P["ibushi"][4])
    c.hline(3, 44, 2, P["ibushi"][6])
    c.box(5, 3, 42, 7, P["ibushi"][2], P["ibushi"][3])
    for rx in (7, 18, 29, 40):
        c.dot(rx, 5, P["ibushi"][5])
    c.hline(3, 44, 9, P["ibushi"][6])
    c.hline(3, 44, 10, P["kuro"][0])

    c.rect(3, 11, 4, 26, P["ibushi"][3])
    c.rect(43, 11, 44, 26, P["ibushi"][2])

    # Glowing Urban Pawnshop & Currency Exchange Header Sign (y=11..15, x=5..42)
    c.box(5, 11, 42, 15, P["yellow"][2], P["kuro"][0])
    c.dot(8, 12, P["yellow"][5])
    c.dot(7, 14, P["yellow"][4])
    c.dot(9, 14, P["yellow"][4])
    for gx in (13, 14, 16, 17, 20, 21, 23, 24):
        c.dot(gx, 12, P["yellow"][5])
        c.dot(gx, 13, P["orange"][4])
    c.rect(28, 12, 33, 14, P["green"][1])
    c.hline(29, 32, 13, P["green"][5])
    c.rect(35, 12, 40, 14, P["red"][1])
    c.hline(36, 39, 13, P["red"][5])

    # Barred Teller Security Glass Window (y=16..26, x=5..42)
    c.rect(5, 16, 42, 26, P["glass"][0])
    c.rect(6, 17, 41, 25, P["glass"][1])
    c.rect(10, 17, 37, 19, P["straw"][1])
    c.hline(14, 33, 17, P["yellow"][4])
    for d in range(5):
        c.dot(8 + d, 18 + d, P["glass"][4])
        c.dot(34 + d, 18 + d, P["glass"][4])

    c.hline(5, 42, 20, P["ibushi"][4])
    for bx in (8, 12, 16, 31, 35, 39):
        c.vline(bx, 16, 26, P["ibushi"][5])
        c.vline(bx + 1, 16, 26, P["kuro"][0])
    c.box(20, 17, 27, 21, P["yellow"][2], P["steel"][2])
    c.dot(22, 19, P["kuro"][0])
    c.dot(25, 19, P["kuro"][0])
    c.box(19, 23, 28, 26, P["yellow"][3], P["kuro"][1])
    c.hline(20, 27, 25, P["steel"][3])

    # Mid 3/4 Counter Ledge above glass showcase (y=27..30, 4px wood & brass trim)
    c.rect(2, 27, 45, 29, P["wood"][4])
    c.hline(3, 44, 27, P["cedar"][5])
    c.hline(3, 44, 29, P["yellow"][3])
    c.hline(3, 44, 30, P["darkwood"][0])

    # Lower Illuminated Glass Display Showcase (y=31..44, x=3..44)
    c.box(3, 31, 44, 44, P["darkwood"][1], P["navy"][0])
    c.rect(5, 32, 22, 42, P["navy"][1])
    c.rect(25, 32, 42, 42, P["navy"][1])
    c.vline(23, 31, 43, P["yellow"][2])
    c.vline(24, 31, 43, P["darkwood"][1])
    c.hline(5, 22, 32, P["glass"][6])
    c.hline(25, 42, 32, P["glass"][6])
    c.hline(5, 22, 38, P["glass"][4])
    c.hline(25, 42, 38, P["glass"][4])

    # Left bay: 3 distinct luxury wristwatches (gold, brown-leather gold, silver chrono) + jewelry
    watches = [
        (7, P["yellow"][4], P["yellow"][5]),
        (12, P["wood"][4], P["yellow"][5]),
        (17, P["steel"][5], P["blue"][4]),
    ]
    for wx, strap_c, dial_c in watches:
        c.vline(wx + 1, 34, 37, strap_c)
        c.rect(wx, 35, wx + 2, 36, P["white"][6])
        c.dot(wx + 1, 35, dial_c)
    c.hline(7, 12, 40, P["yellow"][4])
    c.dot(8, 41, P["yellow"][5])
    c.dot(11, 41, P["yellow"][5])
    c.rect(15, 40, 19, 41, P["red"][4])
    c.dot(16, 40, P["white"][6])

    # Right bay: Vintage SLR & rangefinder cameras + telephoto lens + yellow pawn tags
    c.rect(27, 34, 32, 37, P["kuro"][1])
    c.hline(28, 31, 34, P["steel"][5])
    c.rect(29, 35, 30, 36, P["glass"][5])
    c.dot(29, 35, P["white"][6])
    c.rect(35, 34, 40, 37, P["steel"][4])
    c.rect(37, 35, 38, 36, P["glass"][4])
    c.dot(35, 34, P["red"][4])
    c.rect(27, 39, 30, 41, P["kuro"][2])
    c.dot(28, 40, P["glass"][6])
    c.rect(33, 40, 36, 41, P["yellow"][5])
    c.rect(38, 39, 40, 41, P["yellow"][4])
    # Subtle glass glint on lower showcase
    c.dot(6, 34, P["glass"][5])
    c.dot(7, 35, P["glass"][5])
    c.dot(40, 33, P["glass"][5])

    c.hline(2, 45, 44, P["ibushi"][3])
    c.hline(2, 45, 45, P["kuro"][1])

    return ("mo2k-c11-pawnshop-cage", "3x3", "A", c.save("mo2k-c11-pawnshop-cage"))


# ---------------------------------------------------------------------------
# 7. mo2k-c11-stock-ticker-wall (4x2 = 64x32, Class B)
# 증권사 객장 대형 주가 시세전광판 — red-up & blue-down indices, candlesticks, scrolling ticker + dado shelf
# ---------------------------------------------------------------------------
def build_stock_ticker_wall() -> tuple[str, str, str, Path]:
    c = Canvas(4, 2)
    c.ground_shadow(2, 61, 29, 31)

    # Upper Wide Dark OLED Brokerage Wall Board (x=2..61, y=1..22; Class B slim 2px top bezel!)
    c.box(2, 1, 61, 22, P["kuro"][0], P["navy"][0])
    c.hline(3, 60, 1, P["steel"][5])
    c.hline(3, 60, 2, P["steel"][2])
    c.vline(3, 2, 21, P["steel"][3])
    c.vline(60, 2, 21, P["steel"][1])

    c.rect(4, 3, 59, 21, P["kuro"][0])

    # Row 1 (y=4..7): 3 Major Index Header Cards (KOSPI Red-Up, KOSDAQ Blue-Down, FX/NASDAQ)
    c.box(5, 4, 21, 7, P["navy"][1], P["kuro"][1])
    c.hline(6, 10, 5, P["white"][6])
    c.dot(13, 5, P["red"][4])
    c.hline(12, 14, 6, P["red"][4])
    c.hline(16, 20, 5, P["red"][4])
    c.hline(17, 20, 6, P["red"][3])

    c.box(23, 4, 39, 7, P["navy"][1], P["kuro"][1])
    c.hline(24, 28, 5, P["white"][6])
    c.hline(30, 32, 5, P["blue"][4])
    c.dot(31, 6, P["blue"][5])
    c.hline(34, 38, 5, P["blue"][5])
    c.hline(35, 38, 6, P["blue"][3])

    c.box(41, 4, 58, 7, P["navy"][1], P["kuro"][1])
    c.hline(42, 46, 5, P["yellow"][5])
    c.dot(49, 5, P["red"][4])
    c.hline(48, 50, 6, P["red"][4])
    c.hline(52, 57, 5, P["green"][4])
    c.hline(53, 57, 6, P["yellow"][4])

    # Main Split Body (y=8..17): Left Stock Quote Table + Right Candlestick Chart
    c.vline(40, 8, 17, P["navy"][2])
    quote_rows = [
        (9, True, 4),
        (11, False, 3),
        (13, True, 5),
        (15, True, 3),
        (17, False, 4),
    ]
    for ry, is_up, bar_w in quote_rows:
        c.hline(6, 11, ry, P["coolwhite"][4])
        c.hline(14, 19, ry, P["yellow"][4])
        col = P["red"][4] if is_up else P["blue"][4]
        c.dot(22, ry, col)
        c.hline(24, 24 + bar_w, ry, col)
        c.hline(32, 38, ry, P["red"][3] if is_up else P["blue"][3])

    c.rect(41, 8, 58, 17, P["navy"][0])
    for gy in (10, 13, 16):
        c.hline(42, 57, gy, P["navy"][1])
    candles = [
        (43, 13, 16, False),
        (45, 11, 15, True),
        (47, 12, 14, False),
        (49, 10, 13, True),
        (51, 11, 13, False),
        (53, 9, 12, True),
        (55, 8, 11, True),
        (57, 9, 10, False),
    ]
    for cx, y_hi, y_lo, bull in candles:
        ccol = P["red"][4] if bull else P["blue"][4]
        wcol = P["red"][3] if bull else P["blue"][3]
        c.vline(cx, max(8, y_hi - 1), min(17, y_lo + 1), wcol)
        c.vline(cx, y_hi, y_lo, ccol)
    for mx, my in [(42, 15), (44, 14), (46, 13), (48, 13), (50, 12), (52, 11), (54, 10), (56, 10)]:
        c.dot(mx, my, P["yellow"][4])

    # Bottom Scrolling LED Ticker Ribbon (y=18..21)
    c.hline(4, 59, 18, P["navy"][2])
    c.rect(4, 19, 59, 21, P["ink"][0])
    ticker_segs = [
        (6, P["white"][5], P["red"][4]),
        (15, P["yellow"][5], P["red"][4]),
        (24, P["white"][5], P["blue"][5]),
        (33, P["yellow"][5], P["red"][4]),
        (42, P["white"][5], P["blue"][5]),
        (51, P["yellow"][5], P["green"][4]),
    ]
    for tx, lcol, vcol in ticker_segs:
        c.hline(tx, tx + 2, 20, lcol)
        c.dot(tx + 4, 20, vcol)
        c.hline(tx + 5, tx + 6, 20, vcol)

    # Lower Class B Brokerage Walnut & Steel Console / Dado Ledge (x=1..62, y=22..29)
    c.box(1, 22, 62, 29, P["kuro"][0], P["darkwood"][2])
    c.rect(2, 22, 61, 25, P["darkwood"][5])
    c.hline(2, 61, 22, P["darkwood"][2])
    c.hline(2, 61, 23, P["wood"][5])
    c.hline(2, 61, 26, P["cedar"][5])
    c.hline(2, 61, 27, P["darkwood"][0])
    c.rect(2, 28, 61, 29, P["steel"][1])
    for sx in (16, 32, 48):
        c.vline(sx, 27, 29, P["steel"][3])
    # Morning market-brief stacks + central live data receiver box on shelf
    c.rect(8, 23, 13, 25, P["white"][6])
    c.hline(8, 13, 23, P["red"][3])
    c.rect(29, 23, 34, 25, P["kuro"][1])
    c.dot(30, 24, P["green"][4])
    c.dot(32, 24, P["red"][4])
    c.rect(49, 23, 54, 25, P["white"][6])
    c.hline(49, 54, 23, P["blue"][3])

    return ("mo2k-c11-stock-ticker-wall", "4x2", "B", c.save("mo2k-c11-stock-ticker-wall"))


# ---------------------------------------------------------------------------
# 8. mo2k-c11-atm-outdoor-kiosk (2x3 = 32x48, Class A)
# 거리 독립형 유리 부스 ATM — Class A 7px roof canopy, glowing 24H ATM fascia, mirror, glass enclosure
# ---------------------------------------------------------------------------
def build_atm_outdoor_kiosk() -> tuple[str, str, str, Path]:
    c = Canvas(2, 3)
    c.ground_shadow(3, 28, 45, 47)

    # Strictly vertical standalone booth outer frame (x=3..28, y=2..45)
    c.box(3, 2, 28, 45, P["navy"][0], P["steel"][3])

    # STRICT CLASS A 3/4 TOP ROOF CANOPY: 7px flat horizontal slab (y=2..8)
    c.rect(4, 2, 27, 8, P["steel"][5])
    c.hline(4, 27, 2, P["steel"][6])
    c.box(6, 3, 25, 7, P["blue"][2], P["blue"][3])
    c.hline(7, 24, 4, P["blue"][4])
    c.hline(4, 27, 9, P["white"][6])
    c.hline(4, 27, 10, P["navy"][0])

    # Illuminated Royal-Blue "ATM 24" Fascia Sign Box (y=11..15, x=4..27)
    c.rect(4, 11, 27, 15, P["blue"][2])
    c.hline(4, 27, 11, P["blue"][4])
    c.hline(4, 27, 15, P["navy"][1])
    c.vline(7, 13, 14, P["white"][6])
    c.dot(8, 12, P["white"][6])
    c.dot(8, 13, P["white"][6])
    c.vline(9, 13, 14, P["white"][6])
    c.hline(11, 13, 12, P["white"][6])
    c.vline(12, 12, 14, P["white"][6])
    c.vline(15, 12, 14, P["white"][6])
    c.dot(16, 13, P["white"][6])
    c.vline(17, 12, 14, P["white"][6])
    c.rect(20, 12, 25, 14, P["yellow"][4])
    c.dot(21, 13, P["navy"][0])
    c.dot(24, 13, P["green"][3])

    # Tempered-glass side mullions with crisp diagonal specular sheen (y=16..43)
    c.rect(4, 16, 5, 43, P["blue"][3])
    c.vline(4, 16, 43, P["blue"][4])
    c.rect(26, 16, 27, 43, P["blue"][2])
    c.rect(6, 16, 7, 43, P["glass"][3])
    c.rect(24, 16, 25, 43, P["glass"][2])
    for gy in (20, 21, 31, 32):
        c.dot(6, gy, P["glass"][6])
        c.dot(7, gy + 1, P["glass"][5])
        c.dot(24, gy + 2, P["glass"][5])

    # Recessed ATM machine inside glass shelter (x=8..23, y=16..43)
    c.rect(8, 16, 23, 43, P["steel"][4])
    c.hline(8, 23, 16, P["white"][6])
    # Security CCTV dome (left) + convex oval security mirror (center)
    c.dot(9, 17, P["kuro"][1])
    c.dot(9, 18, P["red"][4])
    c.rect(13, 17, 18, 19, P["steel"][2])
    c.rect(14, 18, 17, 18, P["glass"][6])
    c.dot(15, 17, P["white"][6])

    # Glowing Cyan Touchscreen (x=9..22, y=20..27)
    c.box(9, 20, 22, 27, P["steel"][1], P["glass"][5])
    c.rect(10, 21, 21, 26, P["glass"][6])
    c.hline(11, 20, 21, P["blue"][3])
    c.rect(11, 23, 14, 25, P["blue"][4])
    c.rect(17, 23, 20, 25, P["yellow"][4])

    # 3/4 Recessed PIN Keypad Shelf + Glowing Green Card Slot (y=28..32)
    c.rect(8, 28, 23, 32, P["steel"][2])
    c.rect(9, 29, 22, 31, P["steel"][5])
    c.rect(12, 29, 16, 31, P["steel"][3])
    c.rect(19, 28, 21, 29, P["green"][4])
    c.hline(10, 11, 28, P["kuro"][0])

    # Cash Dispenser Shutter & Royal-Blue Lower Vault (y=33..43)
    c.rect(11, 34, 20, 36, P["kuro"][1])
    c.hline(12, 19, 35, P["steel"][3])
    c.rect(8, 37, 23, 43, P["blue"][2])
    c.hline(8, 23, 38, P["yellow"][4])
    c.box(11, 39, 20, 42, P["navy"][1], P["blue"][1])

    # Stainless threshold floor plate (y=44..45)
    c.rect(3, 44, 28, 45, P["steel"][4])
    c.hline(4, 27, 44, P["steel"][6])
    c.hline(3, 28, 45, P["steel"][1])

    return ("mo2k-c11-atm-outdoor-kiosk", "2x3", "A", c.save("mo2k-c11-atm-outdoor-kiosk"))


# ---------------------------------------------------------------------------
# 9. mo2k-c11-key-safe-realtor (2x2 = 32x32, Class A)
# 부동산·관리사무소 열쇠 보관함 — Class A 6px steel top deck + 2 clean, breathable rows of tagged keys
# ---------------------------------------------------------------------------
def build_key_safe_realtor() -> tuple[str, str, str, Path]:
    c = Canvas(2, 2)
    c.ground_shadow(3, 28, 29, 31)

    # Strictly vertical heavy steel key cabinet box (x=3..28, y=3..29)
    c.box(3, 3, 28, 29, P["steel"][0], P["steel"][3])

    # STRICT CLASS A 3/4 TOP DECK: 6px flat horizontal steel top (y=3..8)
    c.rect(4, 3, 27, 8, P["steel"][5])
    c.hline(4, 27, 3, P["steel"][6])
    c.vline(4, 3, 8, P["steel"][6])
    # Key-checkout register clipboard resting flat on right side of top deck
    c.rect(17, 4, 25, 7, P["blue"][3])
    c.rect(18, 5, 24, 6, P["white"][6])
    c.dot(23, 5, P["red"][3])

    c.hline(4, 27, 9, P["coolwhite"][5])     # 1px bright steel front top edge
    c.hline(4, 27, 10, P["steel"][0])        # 1px under-eave shadow

    # Thick 2px vertical brushed-steel cabinet walls + chrome lock latch
    c.rect(4, 11, 5, 28, P["steel"][4])
    c.rect(26, 11, 27, 28, P["steel"][3])
    c.dot(4, 14, P["steel"][1])
    c.dot(4, 24, P["steel"][1])
    c.rect(26, 18, 27, 20, P["steel"][6])
    c.dot(27, 19, P["kuro"][1])

    # Recessed dark-slate interior key board (x=6..25, y=11..27)
    c.rect(6, 11, 25, 27, P["asphalt"][1])
    c.hline(6, 25, 11, P["kuro"][0])
    c.vline(6, 11, 27, P["kuro"][0])

    # 2 Cleanly Spaced Horizontal Steel Hook Rails (5 keys per rail, 2px dark gap between tags & rows!)
    rails = [
        (
            12,
            [
                (P["red"][3], P["red"][4], True),
                (P["blue"][3], P["blue"][4], False),
                (P["yellow"][4], P["yellow"][5], True),
                (P["green"][3], P["green"][4], False),
                (P["orange"][3], P["orange"][4], True),
            ],
        ),
        (
            20,
            [
                (P["blue"][3], P["blue"][4], True),
                (P["pink"][3], P["pink"][4], False),
                None,  # 1 checked-out apartment key hook!
                (P["teal"][3], P["teal"][4], True),
                (P["red"][3], P["red"][4], False),
            ],
        ),
    ]
    for ry, slots in rails:
        c.hline(7, 24, ry, P["steel"][4])    # numbered steel hook bar
        for ki, item in enumerate(slots):
            kx = 7 + ki * 4                  # 4px pitch -> 2px tag + 2px crisp dark gap!
            c.dot(kx, ry, P["white"][5])     # white number label on rail
            if item is None:
                c.dot(kx, ry + 1, P["steel"][3])  # empty hook
                continue
            tag_sh, tag_hi, is_brass = item
            # 2x2 colored plastic apartment/office key fob tag
            c.rect(kx, ry + 1, kx + 1, ry + 2, tag_sh)
            c.dot(kx, ry + 1, tag_hi)
            # Distinct gleaming silver or brass key shaft + tooth (3px tall, leaving 2px gap below!)
            b_hi = P["yellow"][5] if is_brass else P["steel"][6]
            b_sh = P["yellow"][3] if is_brass else P["steel"][4]
            c.dot(kx, ry + 3, b_hi)
            c.dot(kx, ry + 4, b_hi)
            c.dot(kx, ry + 5, b_sh)
            c.dot(kx + 1, ry + 5, b_sh)      # crisp key tooth!

    c.hline(4, 27, 28, P["steel"][4])
    c.hline(3, 28, 29, P["steel"][1])

    return ("mo2k-c11-key-safe-realtor", "2x2", "A", c.save("mo2k-c11-key-safe-realtor"))


# ---------------------------------------------------------------------------
# 10. mo2k-c11-coin-exchange-m (2x3 = 32x48, Class A)
# 은행 동전교환기·지폐교환기 — Class A 7px brushed-steel top deck, coin hopper scoop, bill acceptor
# ---------------------------------------------------------------------------
def build_coin_exchange_m() -> tuple[str, str, str, Path]:
    c = Canvas(2, 3)
    c.ground_shadow(3, 28, 45, 47)

    # Strictly vertical brushed-steel & royal-blue kiosk chassis (x=3..28, y=2..45)
    c.box(3, 2, 28, 45, P["steel"][0], P["steel"][4])

    # STRICT CLASS A 3/4 TOP DECK: 7px flat horizontal stainless top (y=2..8)
    c.rect(4, 2, 27, 8, P["steel"][5])
    c.hline(4, 27, 2, P["steel"][6])
    c.box(6, 3, 25, 7, P["steel"][3], P["steel"][4])
    c.rect(19, 4, 23, 6, P["yellow"][4])
    c.hline(4, 27, 9, P["white"][6])
    c.hline(4, 27, 10, P["steel"][0])

    c.vline(4, 11, 44, P["steel"][5])
    c.vline(27, 11, 44, P["steel"][2])

    # Upper Royal-Blue Bank Header Panel with Coin & Bill Icons (y=11..16, x=5..26)
    c.rect(5, 11, 26, 16, P["blue"][2])
    c.hline(5, 26, 11, P["blue"][4])
    c.hline(5, 26, 16, P["navy"][1])
    c.rect(6, 12, 8, 14, P["yellow"][4])
    c.dot(7, 13, P["yellow"][5])
    c.rect(10, 13, 13, 14, P["green"][4])
    c.dot(11, 13, P["white"][6])
    for tx in (15, 16, 18, 19, 21, 22, 24):
        c.dot(tx, 13, P["white"][6])
        c.dot(tx, 14, P["coolwhite"][4])

    # Digital Coin-Sorting Counter Display Panel (y=17..23, x=5..26)
    c.box(5, 17, 26, 23, P["steel"][1], P["kuro"][0])
    c.hline(7, 15, 18, P["green"][4])
    c.hline(8, 15, 19, P["green"][5])
    c.hline(7, 13, 21, P["yellow"][4])
    c.dot(23, 18, P["green"][5])
    c.dot(23, 20, P["yellow"][4])
    c.rect(18, 18, 21, 21, P["blue"][2])
    c.hline(19, 20, 19, P["white"][6])

    # Mid 3/4 Work Ledge: Sculpted Coin Dump Hopper Scoop (Left) + Bill Changer Slot (Right) (y=24..31)
    c.rect(4, 24, 27, 31, P["steel"][3])
    c.hline(5, 26, 24, P["steel"][6])
    # Left: 3/4 Projecting Stainless Coin Hopper Funnel Scoop (x=6..16, y=24..30)
    c.box(6, 24, 16, 30, P["steel"][1], P["asphalt"][0])
    c.vline(6, 25, 29, P["steel"][6])
    c.vline(16, 25, 29, P["steel"][5])
    c.hline(7, 15, 25, P["steel"][3])
    c.hline(7, 15, 26, P["steel"][2])
    c.hline(6, 16, 30, P["white"][5])        # bright front scoop lip
    # Pile of gleaming brass & silver coins inside hopper funnel
    for cx, cy, cc in [
        (8, 27, P["yellow"][4]),
        (9, 28, P["yellow"][5]),
        (10, 27, P["steel"][6]),
        (12, 28, P["yellow"][5]),
        (13, 27, P["yellow"][4]),
        (14, 28, P["steel"][5]),
    ]:
        c.dot(cx, cy, cc)
    c.hline(10, 11, 29, P["kuro"][0])        # intake throat

    # Right: Green-Lit Bill Acceptor Slot + Denomination Buttons (x=18..25, y=25..30)
    c.box(18, 25, 25, 28, P["steel"][1], P["kuro"][1])
    c.hline(19, 24, 26, P["green"][4])
    c.dot(21, 25, P["green"][5])
    c.hline(19, 24, 27, P["kuro"][0])
    c.dot(19, 30, P["blue"][4])
    c.dot(21, 30, P["yellow"][4])
    c.dot(23, 30, P["red"][4])

    # Lower Coin Dispensing Bowl + Rolled-Coin Chute & Vault Door (y=32..44)
    c.hline(4, 27, 32, P["steel"][1])
    c.box(6, 33, 16, 37, P["steel"][1], P["kuro"][0])
    c.hline(7, 15, 36, P["steel"][4])
    c.dot(9, 35, P["steel"][6])
    c.dot(11, 35, P["yellow"][5])
    c.dot(13, 35, P["steel"][5])
    c.hline(6, 16, 37, P["steel"][6])
    c.box(18, 33, 25, 37, P["steel"][1], P["steel"][2])
    c.hline(19, 24, 35, P["kuro"][0])

    # Heavy Locked Lower Coin-Vault Service Door (y=38..44, x=5..26)
    c.box(5, 38, 26, 44, P["steel"][1], P["blue"][1])
    c.rect(6, 39, 25, 43, P["steel"][3])
    c.hline(14, 16, 40, P["steel"][6])
    c.vline(15, 40, 42, P["steel"][6])
    for ly in (40, 42):
        c.hline(8, 11, ly, P["steel"][1])
        c.hline(19, 22, ly, P["steel"][1])

    c.hline(3, 28, 45, P["steel"][1])

    return ("mo2k-c11-coin-exchange-m", "2x3", "A", c.save("mo2k-c11-coin-exchange-m"))


def build_preview_4x(results: list[tuple[str, str, str, Path]]) -> Path:
    """Render a crisp 4x QA contact sheet with dark/light checker cards and labels."""
    cols = 5
    rows = 2
    card_w = 292
    card_h = 256
    pad = 16
    header_h = 44
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad * 2 + rows * card_h + (rows - 1) * 12

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (24, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c11_b08 (Realtor / Tax / Notary / Finance 10) | 4x QA Sheet (fable-city locked)",
        fill=(238, 242, 242, 255),
        font=font,
    )

    for idx, (stem, dim_s, fcls, png_p) in enumerate(results):
        r = idx // cols
        col = idx % cols
        x0 = pad + col * (card_w + 12)
        y0 = header_h + pad + r * (card_h + 12)

        draw.rectangle([x0, y0, x0 + card_w, y0 + card_h], fill=(38, 38, 52, 255), outline=(84, 88, 108, 255))
        label = f"{idx + 1}. {stem.replace('mo2k-c11-', '')}"
        sub = f"{dim_s} ({Image.open(png_p).width}x{Image.open(png_p).height}px) | Class {fcls}"
        draw.text((x0 + 10, y0 + 8), label, fill=(252, 250, 244, 255), font=font)
        draw.text((x0 + 10, y0 + 22), sub, fill=(164, 172, 190, 255), font=font)

        sp = Image.open(png_p).convert("RGBA")
        up = sp.resize((sp.width * 4, sp.height * 4), Image.Resampling.NEAREST)

        stage_x = x0 + (card_w - up.width) // 2
        stage_y = y0 + 42 + (card_h - 52 - up.height) // 2
        for cy in range(0, up.height, 8):
            for cx in range(0, up.width, 8):
                chk = (56, 56, 72, 255) if ((cx // 8 + cy // 8) % 2 == 0) else (48, 48, 62, 255)
                draw.rectangle(
                    [stage_x + cx, stage_y + cy, stage_x + min(cx + 7, up.width - 1), stage_y + min(cy + 7, up.height - 1)],
                    fill=chk,
                )
        sheet.alpha_composite(up, (stage_x, stage_y))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    builders = [
        build_realtor_window_ls,
        build_realtor_desk_map,
        build_bank_loan_booth,
        build_insurance_desk,
        build_notary_seal_desk,
        build_pawnshop_cage,
        build_stock_ticker_wall,
        build_atm_outdoor_kiosk,
        build_key_safe_realtor,
        build_coin_exchange_m,
    ]
    results = [fn() for fn in builders]
    preview = build_preview_4x(results)
    print(f"Generated {len(results)} sprites in {PIECES_DIR}")
    print(f"Wrote 4x preview sheet: {preview}")


if __name__ == "__main__":
    main()
