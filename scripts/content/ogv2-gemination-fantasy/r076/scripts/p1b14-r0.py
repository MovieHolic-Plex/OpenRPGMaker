import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (r, g, b) for shades in PAL.values() for (r, g, b, _) in shades
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def set_px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa = max(0, min(x0, x1))
            xb = min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.px[x, y] = color

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya = max(0, min(y0, y1))
            yb = min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.px[x, y] = color

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def poly(self, pts: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=color)

    def disc(self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    self.px[x, y] = color


def draw_split_lava_rope() -> Image.Image:
    """32x16: A low charcoal slab ends in three thick rounded folds, with smooth
    gray ridges across the top and a rough brick-red break along the front."""
    c = PixelCanvas(32, 16)
    K = PAL["kuro"]
    B = PAL["brick"]

    # Ground contact shadow beneath the three rounded folds
    c.hline(2, 9, 13, K[1])
    c.hline(3, 8, 13, K[0])
    c.hline(11, 20, 14, K[1])
    c.hline(12, 19, 14, K[0])
    c.hline(22, 29, 13, K[1])
    c.hline(23, 28, 13, K[0])
    c.set_px(10, 12, K[0])
    c.set_px(10, 13, K[1])
    c.set_px(21, 12, K[0])
    c.set_px(21, 13, K[1])

    # Unified back charcoal slab silhouette + top base fill
    c.hline(6, 25, 1, K[0])
    c.hline(4, 27, 2, K[2])
    c.set_px(4, 2, K[0])
    c.set_px(5, 2, K[0])
    c.set_px(26, 2, K[0])
    c.set_px(27, 2, K[0])
    c.hline(3, 28, 3, K[2])
    c.set_px(3, 3, K[0])
    c.set_px(28, 3, K[0])
    c.hline(2, 29, 4, K[2])
    c.set_px(2, 4, K[0])
    c.set_px(29, 4, K[0])

    # Three thick rounded folds extending forward (x=1..9, x=11..20, x=22..30)
    for y in range(5, 11):
        c.hline(1, 30, y, K[2])
        c.set_px(1, y, K[0])
        c.set_px(30, y, K[0])
    c.set_px(2, 11, K[0])
    c.set_px(29, 11, K[0])

    # Smooth gray ridge #0 sweeping across the unified back slab (y=2..4)
    c.hline(6, 13, 2, K[5])
    c.hline(14, 21, 2, K[4])
    c.hline(22, 25, 2, K[3])

    c.set_px(4, 3, K[4])
    c.hline(5, 11, 3, K[6])
    c.hline(12, 19, 3, K[5])
    c.hline(20, 24, 3, K[5])
    c.hline(25, 27, 3, K[3])

    # Smooth curved trough behind the splitting folds
    c.set_px(3, 4, K[3])
    c.hline(4, 9, 4, K[1])
    c.set_px(10, 4, K[2])
    c.hline(11, 13, 4, K[1])
    c.hline(14, 17, 4, K[5])  # central arch of back ridge dips forward 1px
    c.hline(18, 20, 4, K[1])
    c.set_px(21, 4, K[2])
    c.hline(22, 27, 4, K[1])
    c.set_px(28, 4, K[2])

    # Deep clefts dividing the slab into three thick rounded folds (x=10 and x=21)
    c.set_px(10, 5, K[1])
    c.vline(10, 6, 9, K[0])
    c.set_px(21, 5, K[1])
    c.vline(21, 6, 9, K[0])

    # --- LEFT FOLD (x=1..9): smooth curved gray ridges on top ---
    c.set_px(2, 5, K[3])
    c.set_px(3, 5, K[5])
    c.hline(4, 7, 5, K[6])
    c.set_px(8, 5, K[4])
    c.set_px(9, 5, K[2])

    c.set_px(2, 6, K[4])
    c.set_px(3, 6, K[5])
    c.hline(4, 7, 6, K[1])  # smooth inner ropy trough
    c.set_px(8, 6, K[4])
    c.set_px(9, 6, K[2])

    # Plump front rounded gray ridge of Left Fold (y=7..8)
    c.set_px(2, 7, K[4])
    c.hline(3, 6, 7, K[6])
    c.set_px(4, 7, K[7])  # top-left glint
    c.hline(7, 8, 7, K[5])
    c.set_px(9, 7, K[2])

    c.set_px(2, 8, K[3])
    c.set_px(3, 8, K[4])
    c.hline(4, 7, 8, K[5])
    c.set_px(8, 8, K[3])
    c.set_px(9, 8, K[1])

    # --- CENTER FOLD (x=11..20): smooth curved gray ridges on top ---
    c.set_px(11, 5, K[3])
    c.hline(12, 13, 5, K[5])
    c.hline(14, 17, 5, K[1])  # trough below center arch
    c.hline(18, 19, 5, K[4])
    c.set_px(20, 5, K[2])

    c.set_px(11, 6, K[4])
    c.set_px(12, 6, K[5])
    c.hline(13, 16, 6, K[6])
    c.hline(17, 18, 6, K[5])
    c.set_px(19, 6, K[4])
    c.set_px(20, 6, K[2])

    c.set_px(11, 7, K[3])
    c.set_px(12, 7, K[4])
    c.hline(13, 18, 7, K[1])  # curved ropy trough
    c.set_px(19, 7, K[3])
    c.set_px(20, 7, K[2])

    # Plump front rounded gray ridge of Center Fold (y=8..9)
    c.set_px(11, 8, K[3])
    c.hline(12, 16, 8, K[6])
    c.set_px(14, 8, K[7])  # top-left glint
    c.hline(17, 18, 8, K[5])
    c.set_px(19, 8, K[4])
    c.set_px(20, 8, K[2])

    c.set_px(11, 9, K[2])
    c.set_px(12, 9, K[4])
    c.hline(13, 16, 9, K[5])
    c.hline(17, 18, 9, K[4])
    c.set_px(19, 9, K[3])
    c.set_px(20, 9, K[1])

    # --- RIGHT FOLD (x=22..30): smooth curved gray ridges on top ---
    c.set_px(22, 5, K[2])
    c.hline(23, 26, 5, K[5])
    c.hline(27, 28, 5, K[4])
    c.set_px(29, 5, K[2])

    c.set_px(22, 6, K[3])
    c.set_px(23, 6, K[5])
    c.hline(24, 27, 6, K[1])  # curved ropy trough
    c.set_px(28, 6, K[3])
    c.set_px(29, 6, K[2])

    # Plump front rounded gray ridge of Right Fold (y=7..8)
    c.set_px(22, 7, K[3])
    c.hline(23, 25, 7, K[6])
    c.hline(26, 27, 7, K[5])
    c.set_px(28, 7, K[4])
    c.set_px(29, 7, K[2])

    c.set_px(22, 8, K[2])
    c.set_px(23, 8, K[4])
    c.hline(24, 26, 8, K[5])
    c.set_px(27, 8, K[4])
    c.set_px(28, 8, K[3])
    c.set_px(29, 8, K[1])

    # --- ROUGH BRICK-RED BREAK ALONG THE FRONT (y=9..13) ---
    # Left Fold jagged crust lip & rough brick-red fracture face (x=2..9, y=9..12)
    c.set_px(2, 9, K[2])
    c.set_px(2, 10, K[1])
    left_lip = [K[0], B[1], K[0], K[0], B[2], K[0], K[1]]  # x=3..9 at y=9
    for i, col in enumerate(left_lip):
        c.set_px(3 + i, 9, col)

    left_y10 = [B[4], B[5], B[2], B[1], B[4], B[3], B[1]]  # x=3..9
    for i, col in enumerate(left_y10):
        c.set_px(3 + i, 10, col)

    left_y11 = [B[0], B[4], B[3], B[0], B[3], B[2], B[0]]  # x=3..9
    for i, col in enumerate(left_y11):
        c.set_px(3 + i, 11, col)
    c.hline(4, 8, 12, B[0])

    # Cleft 1 recessed brick fracture (x=10)
    c.set_px(10, 10, B[1])
    c.set_px(10, 11, B[0])

    # Center Fold jagged crust lip & rough brick-red fracture face (x=11..20, y=10..13)
    center_lip = [K[0], B[2], K[0], K[0], B[1], B[4], K[0], K[0], B[1], K[0]]  # x=11..20 at y=10
    for i, col in enumerate(center_lip):
        c.set_px(11 + i, 10, col)

    center_y11 = [B[3], B[5], B[4], B[2], B[1], B[5], B[4], B[3], B[2], B[1]]  # x=11..20
    for i, col in enumerate(center_y11):
        c.set_px(11 + i, 11, col)

    center_y12 = [B[0], B[3], B[4], B[1], B[3], B[4], B[2], B[3], B[1], B[0]]  # x=11..20
    for i, col in enumerate(center_y12):
        c.set_px(11 + i, 12, col)
    c.hline(12, 19, 13, B[0])

    # Cleft 2 recessed brick fracture (x=21)
    c.set_px(21, 10, B[1])
    c.set_px(21, 11, B[0])

    # Right Fold jagged crust lip & rough brick-red fracture face (x=22..29, y=9..12)
    c.set_px(29, 9, K[1])
    c.set_px(29, 10, K[1])
    right_lip = [K[1], K[0], B[2], K[0], K[0], B[1], K[0]]  # x=22..28 at y=9
    for i, col in enumerate(right_lip):
        c.set_px(22 + i, 9, col)

    right_y10 = [B[2], B[4], B[5], B[3], B[1], B[3], B[2]]  # x=22..28
    for i, col in enumerate(right_y10):
        c.set_px(22 + i, 10, col)

    right_y11 = [B[0], B[3], B[3], B[2], B[0], B[2], B[0]]  # x=22..28
    for i, col in enumerate(right_y11):
        c.set_px(22 + i, 11, col)
    c.hline(23, 27, 12, B[0])

    return c.img


def _outline_mask(c: PixelCanvas, coords: set[tuple[int, int]], outline_col: tuple[int, int, int, int]) -> None:
    border: list[tuple[int, int]] = []
    for (x, y) in coords:
        if (
            (x - 1, y) not in coords
            or (x + 1, y) not in coords
            or (x, y - 1) not in coords
            or (x, y + 1) not in coords
        ):
            border.append((x, y))
    for (x, y) in border:
        c.set_px(x, y, outline_col)


def draw_twin_bole_birch() -> Image.Image:
    """32x48: Two white birch trunks split low from one root and bow outward under
    separate yellow-green crowns, leaving a wide wedge of daylight between them."""
    c = PixelCanvas(32, 48)
    F = PAL["foliage"]
    M = PAL["moss"]
    W = PAL["white"]
    K = PAL["kuro"]

    # --- 1. GROUND CONTACT SHADOW & MOSS TUFT BASE (3/4 footprint, y=43..46) ---
    c.hline(10, 21, 44, K[1])
    c.hline(11, 20, 44, K[0])
    c.hline(8, 23, 45, K[1])
    c.hline(9, 22, 45, K[0])
    c.hline(12, 19, 46, K[0])

    # --- 2. SHARED ROOT BASE & TWO OUTWARD-BOWING WHITE BIRCH TRUNKS ---
    # Spreading 3/4 root toes gripping the ground (y=41..45)
    # Left root toe
    c.hline(9, 12, 44, W[0])
    c.set_px(10, 44, W[5])
    c.set_px(11, 44, K[2])
    c.hline(10, 13, 43, W[0])
    c.set_px(11, 43, W[6])
    c.set_px(12, 43, W[4])
    # Right root toe
    c.hline(19, 22, 44, W[0])
    c.set_px(20, 44, K[2])
    c.set_px(21, 44, W[2])
    c.hline(18, 21, 43, W[0])
    c.set_px(19, 43, W[3])
    c.set_px(20, 43, W[2])
    # Center-front root toe & dark fissured birch basal bark (y=39..45)
    c.hline(14, 17, 45, K[0])
    c.set_px(15, 45, K[2])
    c.set_px(16, 45, K[1])
    c.hline(12, 19, 44, K[1])
    c.set_px(13, 44, W[4])
    c.set_px(14, 44, K[2])
    c.set_px(15, 44, K[0])
    c.set_px(16, 44, K[1])
    c.set_px(17, 44, W[2])

    for y in (42, 41, 40, 39):
        c.hline(12, 19, y, W[0])
        c.set_px(13, y, W[6] if y <= 41 else W[5])
        c.set_px(14, y, W[5] if y <= 40 else K[2])
        c.set_px(15, y, K[0] if y in (39, 41) else K[1])
        c.set_px(16, y, K[1] if y == 39 else K[0])
        c.set_px(17, y, W[4] if y == 39 else K[2])
        c.set_px(18, y, W[2])

    # Small moss collar accents around the roots
    c.set_px(12, 44, M[2])
    c.set_px(13, 43, M[3])
    c.set_px(18, 44, M[1])
    c.set_px(19, 44, M[2])

    # Low split at y=38 and outward-bowing left & right white trunks (y=21..38)
    # Each tuple: (y, lx0, lx1, rx0, rx1) leaving a wide central wedge of daylight
    trunk_rows = [
        (38, 11, 14, 17, 20),  # 2px gap right above root crotch (x=15..16)
        (37, 10, 13, 18, 21),  # 4px gap
        (36, 9, 12, 19, 22),   # 6px gap
        (35, 8, 11, 20, 23),   # 8px gap
        (34, 7, 10, 21, 24),   # 10px gap
        (33, 6, 9, 22, 25),    # 12px gap
        (32, 6, 9, 22, 25),
        (31, 5, 8, 23, 26),    # 14px wide daylight between outward-bowing boles
        (30, 5, 8, 23, 26),
        (29, 5, 8, 23, 26),
        (28, 5, 8, 23, 26),
        (27, 5, 8, 23, 26),
        (26, 6, 9, 23, 26),
        (25, 6, 9, 22, 25),
        (24, 6, 9, 22, 25),
        (23, 6, 9, 22, 25),
    ]
    for (y, lx0, lx1, rx0, rx1) in trunk_rows:
        # Left trunk cylinder (top-left lit)
        c.set_px(lx0, y, W[0])
        c.set_px(lx0 + 1, y, W[6])
        c.set_px(lx0 + 2, y, W[4])
        c.set_px(lx1, y, W[0])
        # Right trunk cylinder (top-left lit)
        c.set_px(rx0, y, W[0])
        c.set_px(rx0 + 1, y, W[6] if y >= 26 else W[5])
        c.set_px(rx0 + 2, y, W[3])
        c.set_px(rx1, y, W[0])

    # Upper branch forks rising into the shaded undersides of the two separate crowns
    # Left fork (y=20..22)
    for (y, x0, x1) in [(22, 4, 6), (21, 4, 6), (22, 8, 10), (21, 8, 10), (20, 8, 10)]:
        c.set_px(x0, y, W[0])
        c.set_px(x0 + 1, y, W[4])
        c.set_px(x1, y, W[0])
    c.set_px(7, 22, K[1])  # dark birch bark V-scar at left branch fork
    # Right fork (y=21..23)
    for (y, x0, x1) in [(23, 21, 23), (22, 21, 23), (23, 24, 26), (22, 24, 26), (21, 24, 26)]:
        c.set_px(x0, y, W[0])
        c.set_px(x0 + 1, y, W[3])
        c.set_px(x1, y, W[0])
    c.set_px(23, 23, K[1])  # dark birch bark V-scar at right branch fork

    # Horizontal dark birch lenticel markings along both white trunks
    left_lenticels = [(10, 36), (11, 36), (8, 34), (7, 31), (8, 31), (6, 28), (7, 25), (8, 25)]
    for (lx, ly) in left_lenticels:
        c.set_px(lx, ly, K[1])
    c.set_px(7, 33, W[1])
    c.set_px(6, 29, W[1])

    right_lenticels = [(19, 37), (20, 37), (22, 34), (23, 34), (25, 31), (24, 28), (25, 28), (23, 25)]
    for (rx, ry) in right_lenticels:
        c.set_px(rx, ry, K[1])
    c.set_px(24, 32, W[1])
    c.set_px(24, 27, W[1])

    # --- 3. TWO SEPARATE YELLOW-GREEN CROWNS (WIDE DAYLIGHT WEDGE BETWEEN THEM) ---
    # Left Crown mask (x=1..12, y=1..21) built from overlapping billowy puffs
    left_puffs = [
        (6.0, 5.2, 4.4, 4.3),   # top sunlit dome
        (4.5, 11.2, 4.0, 4.8),  # outer-left bough
        (8.4, 11.5, 4.2, 4.6),  # inner-mid bough (reaches x=12 max)
        (6.2, 16.8, 4.8, 4.4),  # lower canopy bough
    ]
    left_coords: set[tuple[int, int]] = set()
    for y in range(1, 22):
        for x in range(1, 13):
            for (cx, cy, rx, ry) in left_puffs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    left_coords.add((x, y))
                    break
    # Carve slight organic notches along outer/inner leaf boughs so silhouette feels leafy
    for pt in [(12, 11), (12, 15), (1, 9), (1, 15), (3, 21), (10, 21)]:
        left_coords.discard(pt)

    # Right Crown mask (x=19..30, y=3..23) built from overlapping billowy puffs
    right_puffs = [
        (25.0, 7.2, 4.4, 4.3),   # top sunlit dome
        (23.1, 13.5, 4.3, 4.6),  # inner-mid bough (reaches x=19 min, leaving >=6px sky wedge!)
        (26.6, 13.2, 3.9, 4.8),  # outer-right bough
        (24.6, 18.8, 4.7, 4.4),  # lower canopy bough
    ]
    right_coords: set[tuple[int, int]] = set()
    for y in range(3, 24):
        for x in range(19, 31):
            for (cx, cy, rx, ry) in right_puffs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    right_coords.add((x, y))
                    break
    for pt in [(19, 13), (19, 17), (30, 11), (30, 17), (21, 23), (28, 23)]:
        right_coords.discard(pt)

    # Paint Left Crown interior with 3/4 top-down yellow-green leaf clusters (top-left lit)
    for (x, y) in left_coords:
        if y >= 19:
            col = F[1]
        elif y >= 16:
            col = F[2] if x >= 6 else F[3]
        elif y >= 12:
            col = F[3] if x >= 9 else F[4]
        elif y >= 7:
            col = F[4] if x >= 9 else F[5]
        else:
            col = F[5] if x >= 8 else F[6]
        c.set_px(x, y, col)

    # Sculpt layered yellow-green leaf clusters inside Left Crown
    left_hi_clusters = [
        # Sunlit top-left yellow-green crown dome & upper leaf puffs
        (4, 3, M[5]), (5, 3, M[5]), (6, 3, F[6]), (4, 4, M[5]), (5, 4, F[6]), (6, 4, F[6]), (7, 4, F[6]),
        (3, 6, F[6]), (4, 6, F[6]), (5, 6, F[5]), (2, 8, M[5]), (3, 8, F[6]), (4, 8, F[6]), (3, 9, F[6]),
        (7, 8, F[6]), (8, 8, F[6]), (9, 9, F[5]), (7, 9, F[5]),
        # Mid-level scalloped leaf cluster highlights & dark bough crevices
        (3, 12, F[5]), (4, 12, F[6]), (5, 12, F[5]), (4, 13, F[5]),
        (8, 12, F[5]), (9, 13, F[4]),
        (5, 10, F[3]), (6, 10, F[2]), (7, 11, F[3]),  # upper puff separation shadow
        (4, 15, F[2]), (5, 15, F[2]), (8, 15, F[2]), (9, 16, F[1]),  # lower bough shadow
        (4, 16, F[4]), (5, 16, F[4]), (6, 16, F[3]),
    ]
    for (x, y, col) in left_hi_clusters:
        if (x, y) in left_coords:
            c.set_px(x, y, col)

    # Paint Right Crown interior with 3/4 top-down yellow-green leaf clusters (top-left lit)
    for (x, y) in right_coords:
        if y >= 21:
            col = F[1]
        elif y >= 18:
            col = F[2] if x >= 24 else F[3]
        elif y >= 14:
            col = F[3] if x >= 26 else F[4]
        elif y >= 9:
            col = F[4] if x >= 26 else F[5]
        else:
            col = F[5] if x >= 26 else F[6]
        c.set_px(x, y, col)

    # Sculpt layered yellow-green leaf clusters inside Right Crown
    right_hi_clusters = [
        (23, 5, M[5]), (24, 5, M[5]), (25, 5, F[6]), (23, 6, M[5]), (24, 6, F[6]), (25, 6, F[6]),
        (21, 9, F[6]), (22, 9, F[6]), (21, 10, M[5]), (22, 10, F[6]), (23, 10, F[5]),
        (26, 10, F[6]), (27, 10, F[5]),
        (21, 14, F[5]), (22, 14, F[6]), (23, 14, F[5]), (22, 15, F[5]),
        (26, 14, F[4]), (27, 15, F[3]),
        (24, 12, F[3]), (25, 12, F[2]), (26, 12, F[3]),  # upper puff separation shadow
        (22, 17, F[2]), (23, 17, F[2]), (26, 17, F[1]), (27, 18, F[1]),
        (22, 18, F[4]), (23, 18, F[4]),
    ]
    for (x, y, col) in right_hi_clusters:
        if (x, y) in right_coords:
            c.set_px(x, y, col)

    # Outline both separate crowns in darkest foliage shade F[0]
    _outline_mask(c, left_coords, F[0])
    _outline_mask(c, right_coords, F[0])

    # Small peek of white birch branch bark inside the lower shaded canopy pockets
    c.set_px(6, 19, W[4])
    c.set_px(6, 20, W[5])
    c.set_px(24, 21, W[3])
    c.set_px(24, 22, W[4])

    return c.img


def _draw_serrated_leaf(
    c: PixelCanvas,
    pts: list[tuple[int, int]],
    fill_col: tuple[int, int, int, int],
    hi_pts: list[tuple[int, int]],
    hi_col: tuple[int, int, int, int],
    sh_pts: list[tuple[int, int]],
    sh_col: tuple[int, int, int, int],
    leaf_mask: set[tuple[int, int]],
) -> None:
    tmp = Image.new("L", (c.w, c.h), 0)
    ImageDraw.Draw(tmp).polygon(pts, fill=255)
    tpx = tmp.load()
    for y in range(c.h):
        for x in range(c.w):
            if tpx[x, y] > 0:
                c.set_px(x, y, fill_col)
                leaf_mask.add((x, y))
    for (x, y) in sh_pts:
        if (x, y) in leaf_mask:
            c.set_px(x, y, sh_col)
    for (x, y) in hi_pts:
        if (x, y) in leaf_mask:
            c.set_px(x, y, hi_col)


def draw_closed_poppy_clump() -> Image.Image:
    """32x32: Three plump green poppy buds nod at different heights above a jagged
    mound of blue-green leaves, with a scarlet seam opening on the foremost bud."""
    c = PixelCanvas(32, 32)
    T = PAL["teal"]
    MD = PAL["midori"]
    F = PAL["foliage"]
    R = PAL["red"]
    K = PAL["kuro"]

    # --- 1. GROUND CONTACT SHADOW (y=29..30) ---
    c.hline(5, 26, 29, K[0])
    c.hline(6, 25, 30, T[0])
    c.hline(8, 23, 30, K[0])

    # --- 2. JAGGED MOUND OF BLUE-GREEN LEAVES (3/4 top basin y=15..22 + front blades y=22..29) ---
    leaf_mask: set[tuple[int, int]] = set()

    # Core 3/4 mound body (recessed central rosette basin where stems emerge)
    for y in range(18, 28):
        half_w = 11 if 21 <= y <= 25 else (9 if y in (19, 20, 26) else 7)
        for x in range(16 - half_w, 16 + half_w):
            col = T[1] if y >= 20 else T[2]
            c.set_px(x, y, col)
            leaf_mask.add((x, y))

    # Back spiky crown leaves forming the upper 3/4 rim (y=15..20)
    _draw_serrated_leaf(
        c,
        [(4, 16), (7, 15), (10, 19), (6, 21), (3, 18)],
        T[3],
        [(5, 16), (6, 16), (7, 16), (4, 17)],
        T[4],
        [(8, 19), (7, 20)],
        T[1],
        leaf_mask,
    )
    _draw_serrated_leaf(
        c,
        [(10, 16), (12, 15), (15, 19), (10, 20)],
        T[3],
        [(11, 16), (12, 16)],
        T[4],
        [(13, 18), (12, 19)],
        T[1],
        leaf_mask,
    )
    _draw_serrated_leaf(
        c,
        [(17, 19), (20, 15), (22, 16), (22, 20)],
        T[2],
        [(20, 16), (21, 17)],
        T[3],
        [(19, 19), (20, 19)],
        T[1],
        leaf_mask,
    )
    _draw_serrated_leaf(
        c,
        [(22, 19), (25, 15), (28, 17), (29, 19), (25, 21)],
        T[2],
        [(25, 16), (26, 17)],
        T[3],
        [(27, 19), (26, 20)],
        T[1],
        leaf_mask,
    )

    # Lateral spreading jagged poppy blades (left x=1..8, right x=23..30)
    _draw_serrated_leaf(
        c,
        [(1, 20), (4, 19), (9, 21), (7, 24), (2, 23), (3, 21)],
        T[3],
        [(2, 20), (3, 20), (4, 20), (5, 21), (3, 22)],
        T[4],
        [(6, 23), (7, 23)],
        T[1],
        leaf_mask,
    )
    _draw_serrated_leaf(
        c,
        [(30, 21), (27, 20), (23, 22), (25, 25), (29, 24), (28, 22)],
        MD[2],
        [(27, 21), (28, 21), (26, 22)],
        T[3],
        [(26, 24), (27, 24), (28, 23)],
        T[1],
        leaf_mask,
    )

    # Upper-basin inner rosette leaves around the dark central stem pocket (y=18..22)
    c.hline(10, 21, 19, T[0])
    c.hline(11, 20, 20, T[0])
    c.hline(12, 19, 21, T[1])

    # Front skirt of deeply serrated drooping blue-green poppy leaves (y=21..29)
    # Front-left jagged blade
    _draw_serrated_leaf(
        c,
        [(2, 26), (6, 22), (11, 23), (8, 28), (6, 29), (5, 27)],
        T[3],
        [(5, 23), (6, 23), (4, 25), (5, 25), (6, 26)],
        T[4],
        [(8, 26), (7, 27), (9, 25), (10, 24)],
        T[1],
        leaf_mask,
    )
    # Front-center-left jagged blade
    _draw_serrated_leaf(
        c,
        [(9, 29), (11, 22), (15, 22), (14, 28), (12, 29), (11, 27)],
        T[3],
        [(11, 23), (12, 23), (11, 24), (12, 25), (10, 27)],
        T[4],
        [(14, 24), (14, 26), (13, 27), (15, 23)],
        T[1],
        leaf_mask,
    )
    # Front-center-right jagged blade
    _draw_serrated_leaf(
        c,
        [(16, 22), (20, 22), (22, 28), (19, 29), (18, 27), (16, 29)],
        T[2],
        [(17, 23), (18, 23), (17, 25), (17, 27)],
        T[3],
        [(20, 25), (20, 27), (19, 28), (16, 24)],
        T[1],
        leaf_mask,
    )
    # Front-right jagged blade
    _draw_serrated_leaf(
        c,
        [(21, 23), (25, 22), (29, 26), (26, 27), (25, 29), (23, 28)],
        MD[2],
        [(23, 23), (24, 24), (25, 25)],
        T[2],
        [(26, 26), (24, 27), (27, 25), (22, 25)],
        T[1],
        leaf_mask,
    )

    # Outline entire jagged blue-green mound in darkest teal T[0]
    _outline_mask(c, leaf_mask, T[0])

    # Crisp internal dark leaf-overlap crevices & glaucous top-left tooth glints (T[5])
    for (sx, sy) in [
        (8, 22), (9, 23), (10, 24), (15, 23), (15, 25), (15, 27),
        (21, 23), (22, 24), (22, 26), (11, 20), (19, 20),
    ]:
        c.set_px(sx, sy, T[0])
    for (hx, hy) in [(5, 16), (2, 20), (3, 20), (5, 24), (11, 24)]:
        c.set_px(hx, hy, T[5])

    # --- 3. BUD 1 (TALLEST, LEFT: crook y=1..2, plump green bud x=1..6, y=3..10) ---
    # Stem 1 rising out of left-back rosette pocket (x=8..10, y=2..18)
    for y in range(3, 19):
        c.set_px(8, y, F[0])
        c.set_px(9, y, F[5] if y <= 11 else F[4])
        c.set_px(10, y, F[0])
    # Overlapping blue-green inner leaf tooth anchoring Stem 1 inside the mound
    c.set_px(8, 18, T[3])
    c.set_px(9, 19, T[0])
    c.set_px(10, 18, T[1])

    # Gooseneck shepherd's crook arching over y=1..3 (leaving x=7, y=4..10 clear air!)
    c.hline(4, 8, 1, F[0])
    c.set_px(3, 2, F[0])
    c.hline(4, 7, 2, F[5])
    c.set_px(5, 2, F[6])
    c.set_px(8, 2, F[4])
    c.set_px(9, 2, F[0])
    c.set_px(7, 3, F[0])
    c.set_px(6, 3, F[0])

    # Plump green Bud 1 (x=1..6, y=3..10)
    c.set_px(2, 3, F[0])
    c.set_px(3, 3, F[5])
    c.set_px(4, 3, F[4])
    c.set_px(5, 3, F[0])

    bud1_rows = {
        4: [F[0], F[6], F[5], F[4], F[3], F[0]],
        5: [F[0], F[6], F[5], F[2], F[3], F[0]],
        6: [F[0], F[6], F[5], F[2], F[3], F[0]],
        7: [F[0], F[5], F[4], F[2], F[2], F[0]],
        8: [F[0], F[4], F[4], F[1], F[2], F[0]],
    }
    for y, cols in bud1_rows.items():
        for i, col in enumerate(cols):
            c.set_px(1 + i, y, col)
    c.set_px(2, 9, F[0])
    c.set_px(3, 9, F[3])
    c.set_px(4, 9, F[1])
    c.set_px(5, 9, F[0])
    c.hline(3, 4, 10, F[0])

    # --- 4. BUD 2 (MEDIUM HEIGHT, RIGHT: crook y=4..5, plump green bud x=25..30, y=6..13) ---
    # Stem 2 rising out of right rosette pocket (x=21..23, y=5..18)
    for y in range(6, 19):
        c.set_px(21, y, F[0])
        c.set_px(22, y, F[5] if y <= 11 else F[4])
        c.set_px(23, y, F[0])
    c.set_px(21, 18, T[1])
    c.set_px(22, 19, T[0])
    c.set_px(23, 18, T[2])

    # Gooseneck crook arching right over y=4..6 (leaving x=24, y=7..13 clear air!)
    c.hline(23, 27, 4, F[0])
    c.set_px(22, 5, F[0])
    c.set_px(23, 5, F[5])
    c.hline(24, 26, 5, F[5])
    c.set_px(27, 5, F[4])
    c.set_px(28, 5, F[0])
    c.set_px(24, 6, F[0])
    c.set_px(25, 6, F[0])

    # Plump green Bud 2 (x=25..30, y=6..13)
    c.set_px(26, 6, F[0])
    c.set_px(27, 6, F[5])
    c.set_px(28, 6, F[3])
    c.set_px(29, 6, F[0])

    bud2_rows = {
        7:  [F[0], F[6], F[5], F[4], F[2], F[0]],
        8:  [F[0], F[6], F[5], F[2], F[3], F[0]],
        9:  [F[0], F[5], F[5], F[2], F[2], F[0]],
        10: [F[0], F[5], F[4], F[2], F[2], F[0]],
        11: [F[0], F[4], F[3], F[1], F[1], F[0]],
    }
    for y, cols in bud2_rows.items():
        for i, col in enumerate(cols):
            c.set_px(25 + i, y, col)
    c.set_px(26, 12, F[0])
    c.set_px(27, 12, F[3])
    c.set_px(28, 12, F[1])
    c.set_px(29, 12, F[0])
    c.hline(27, 28, 13, F[0])

    # --- 5. FOREMOST BUD 3 (LOWEST/CLOSEST, CENTER: crook y=6..7, bud x=13..19, y=9..18) ---
    # Stem 3 rising out of foreground center basin (x=12..14, y=8..21)
    for y in range(8, 21):
        c.set_px(12, y, F[0])
        c.set_px(13, y, F[5] if y <= 13 else F[4])
        c.set_px(14, y, F[0])
    # Front-basin blue-green leaf tooth overlapping base of Stem 3 at y=21
    c.set_px(12, 21, T[3])
    c.set_px(13, 21, T[0])
    c.set_px(14, 21, T[2])

    # Gooseneck crook arching forward-right over y=6..8 into top of Foremost Bud 3
    c.hline(14, 17, 6, F[0])
    c.set_px(13, 7, F[0])
    c.set_px(14, 7, F[6])
    c.set_px(15, 7, F[5])
    c.set_px(16, 7, F[5])
    c.set_px(17, 7, F[4])
    c.set_px(18, 7, F[0])
    c.set_px(15, 8, F[0])
    c.set_px(16, 8, F[5])
    c.set_px(17, 8, F[4])
    c.set_px(18, 8, F[0])
    # Clear transparent air notch at (14, 9) inside Bud 3's nodding crook
    c.img.putpixel((14, 9), (0, 0, 0, 0))

    # Plump Foremost Bud 3 (x=13..19, y=9..18) with vivid SCARLET SEAM opening!
    c.set_px(15, 9, F[0])
    c.set_px(16, 9, F[5])
    c.set_px(17, 9, F[4])
    c.set_px(18, 9, F[0])

    # y=10 (x=14..19): top point of parting scarlet seam
    y10 = [F[0], F[6], F[5], R[2], F[3], F[0]]
    for i, col in enumerate(y10):
        c.set_px(14 + i, 10, col)

    # y=11..16 (x=13..19, 7px wide plump foreground capsule with bulging scarlet seam!)
    bud3_belly = {
        11: [F[0], F[6], F[5], R[4], R[2], F[3], F[0]],
        12: [F[0], F[6], R[4], R[5], R[3], F[2], F[0]],
        13: [F[0], F[5], R[4], R[3], R[2], F[2], F[0]],
        14: [F[0], F[5], R[3], R[4], R[2], F[2], F[0]],
        15: [F[0], F[4], F[3], R[3], R[2], F[1], F[0]],
        16: [F[0], F[4], F[2], R[3], F[1], F[1], F[0]],
    }
    for y, cols in bud3_belly.items():
        for i, col in enumerate(cols):
            c.set_px(13 + i, y, col)

    # y=17..18: lower rounded tip of Foremost Bud 3 overlapping front of leaf mound
    y17 = [F[0], F[3], R[2], F[1], F[0]]  # x=14..18
    for i, col in enumerate(y17):
        c.set_px(14 + i, 17, col)
    c.hline(15, 17, 18, F[0])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-split-lava-rope", (32, 16), draw_split_lava_rope()),
        ("fa-twin-bole-birch", (32, 48), draw_twin_bole_birch()),
        ("fa-closed-poppy-clump", (32, 32), draw_closed_poppy_clump()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()