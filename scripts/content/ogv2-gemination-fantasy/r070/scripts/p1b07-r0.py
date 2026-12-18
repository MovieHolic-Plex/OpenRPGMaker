import math
import os
import pathlib
import random
import sys
from PIL import Image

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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS: dict[str, list[tuple[int, int, int]]] = {
    name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    rgb for cols in RAMPS.values() for rgb in cols
}


class PixelCanvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def rgba(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        r, g, b = RAMPS[ramp][idx]
        return (r, g, b, 255)

    def set(self, x: int, y: int, ramp: str, idx: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = self.rgba(ramp, idx)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, ramp: str, idx: int) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, ramp, idx)

    def vline(self, x: int, y1: int, y2: int, ramp: str, idx: int) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, ramp, idx)

    def rect(self, x1: int, y1: int, x2: int, y2: int, ramp: str, idx: int) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.hline(x1, x2, y, ramp, idx)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = i % img.width, i // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = i % img.width, i // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_buckler_lid_lamp_oil_case() -> Image.Image:
    c = PixelCanvas(32, 32)

    # 1. Soft opaque contact shadow under the flat iron shoe
    c.hline(4, 27, 29, "asphalt", 0)
    c.hline(7, 24, 29, "ink", 0)
    c.hline(7, 24, 30, "asphalt", 0)
    c.hline(11, 20, 30, "ink", 0)

    # 2. Flat iron shoe base (kuro ramp: dark forged iron)
    c.hline(5, 26, 22, "kuro", 0)
    c.set(4, 23, "kuro", 0)
    c.hline(5, 14, 23, "kuro", 4)
    c.hline(15, 26, 23, "kuro", 2)
    c.set(27, 23, "kuro", 0)

    for y in (24, 25):
        c.set(3, y, "kuro", 0)
        c.hline(4, 7, y, "kuro", 4)
        c.hline(8, 23, y, "kuro", 3)
        c.hline(24, 27, y, "kuro", 2)
        c.set(28, y, "kuro", 0)

    # Corner rivets & upturned side toe-tabs on the flat iron shoe
    c.set(5, 24, "kuro", 6)
    c.set(5, 25, "kuro", 2)
    c.set(26, 24, "kuro", 4)
    c.set(26, 25, "kuro", 1)
    c.set(6, 24, "kuro", 5)
    c.set(6, 25, "kuro", 4)
    c.set(25, 24, "kuro", 3)
    c.set(25, 25, "kuro", 2)

    # Front top ledge & vertical iron edge of the flat shoe
    c.set(3, 26, "kuro", 0)
    c.hline(4, 13, 26, "kuro", 5)
    c.hline(14, 21, 26, "kuro", 4)
    c.hline(22, 27, 26, "kuro", 3)
    c.set(28, 26, "kuro", 0)

    c.set(3, 27, "kuro", 0)
    c.set(4, 27, "kuro", 4)
    c.hline(5, 13, 27, "kuro", 3)
    c.hline(14, 21, 27, "kuro", 2)
    c.hline(22, 27, 27, "kuro", 1)
    c.set(28, 27, "kuro", 0)
    c.set(8, 27, "kuro", 5)
    c.set(23, 27, "kuro", 3)

    c.hline(4, 27, 28, "kuro", 0)

    # 3. Small round shield (buckler) folded back as lid (steel + brass trim)
    shield_spans = {
        1: (12, 19),
        2: (10, 21),
        3: (9, 22),
        4: (8, 23),
        5: (8, 23),
        6: (8, 23),
        7: (8, 23),
        8: (8, 23),
        9: (9, 22),
        10: (10, 21),
        11: (12, 19),
    }
    shield_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in shield_spans.items():
        for x in range(x1, x2 + 1):
            shield_mask.add((x, y))

    for (x, y) in shield_mask:
        is_edge = any(
            (nx, ny) not in shield_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            c.set(x, y, "steel", 0)
        else:
            # Rolled outer steel rim vs recessed shield face
            on_rim = any(
                (nx, ny) not in shield_mask
                for nx, ny in (
                    (x - 2, y),
                    (x + 2, y),
                    (x, y - 2),
                    (x, y + 2),
                    (x - 1, y - 1),
                    (x + 1, y + 1),
                )
            )
            if on_rim:
                if x + y <= 20:
                    c.set(x, y, "steel", 6)
                elif x + y <= 25:
                    c.set(x, y, "steel", 5)
                elif x + y <= 29:
                    c.set(x, y, "steel", 4)
                else:
                    c.set(x, y, "steel", 2)
            else:
                # Inner buckler dish with subtle metallic sheen & rim shadow
                if y == 3 or x == 10:
                    c.set(x, y, "steel", 1)
                elif (x - y) in (7, 8, 9):
                    c.set(x, y, "steel", 4)
                elif x + y <= 23:
                    c.set(x, y, "steel", 3)
                else:
                    c.set(x, y, "steel", 2)

    # Perimeter rivets on buckler flange
    for rx, ry, sh in (
        (12, 3, 6),
        (19, 3, 5),
        (10, 6, 6),
        (21, 6, 4),
        (11, 9, 5),
        (20, 9, 3),
    ):
        c.set(rx, ry, "steel", sh)

    # Central domed buckler boss (umbo)
    c.hline(14, 17, 4, "steel", 5)
    c.hline(13, 18, 5, "steel", 4)
    c.hline(13, 18, 6, "steel", 4)
    c.hline(13, 18, 7, "steel", 3)
    c.hline(14, 17, 8, "steel", 1)
    c.set(18, 6, "steel", 2)
    c.set(18, 7, "steel", 1)
    c.set(14, 5, "steel", 6)
    c.set(15, 5, "steel", 6)
    c.set(14, 6, "steel", 6)
    c.set(16, 5, "steel", 5)
    c.set(15, 6, "steel", 5)
    # Brass boss rivets
    c.set(13, 5, "yellow", 4)
    c.set(18, 5, "yellow", 3)
    c.set(13, 7, "yellow", 3)
    c.set(18, 7, "yellow", 2)

    # Top lid clasp tongue on the buckler rim
    c.set(14, 1, "yellow", 0)
    c.set(15, 1, "yellow", 4)
    c.set(16, 1, "yellow", 3)
    c.set(17, 1, "yellow", 0)

    # Rear hinge straps connecting the folded-back buckler to the leather case
    for hx in (9, 21):
        c.vline(hx, 10, 12, "steel", 0)
        c.vline(hx + 1, 10, 12, "steel", 0)
    c.set(10, 11, "yellow", 4)
    c.set(10, 12, "yellow", 3)
    c.set(21, 11, "yellow", 3)
    c.set(21, 12, "yellow", 2)

    # 4. Squat leather oil case back/side top rim & dark opening interior
    c.hline(8, 23, 12, "wood", 0)
    c.set(10, 12, "yellow", 3)
    c.set(21, 12, "yellow", 2)

    c.set(7, 13, "wood", 0)
    c.hline(8, 9, 13, "wood", 5)
    c.hline(10, 21, 13, "ink", 0)
    c.hline(22, 23, 13, "wood", 4)
    c.set(24, 13, "wood", 0)

    for y in range(14, 18):
        c.set(6, y, "wood", 0)
        c.set(7, y, "wood", 6 if y < 17 else 5)
        c.set(8, y, "wood", 5)
        c.set(9, y, "ink", 0)
        c.hline(10, 21, y, "ink", 0)
        c.set(22, y, "ink", 0)
        c.set(23, y, "wood", 4)
        c.set(24, y, "wood", 3)
        c.set(25, y, "wood", 0)

    # 5. One square copper can filling the opening (3/4 square top + upper front wall)
    # 3/4 square top plane (y = 10..14, x = 10..21)
    c.hline(11, 20, 10, "orange", 0)

    c.set(10, 11, "orange", 0)
    c.hline(11, 17, 11, "orange", 4)
    c.hline(18, 20, 11, "orange", 3)
    c.set(21, 11, "orange", 0)

    c.set(10, 12, "orange", 0)
    c.set(11, 12, "orange", 5)
    c.hline(12, 18, 12, "orange", 3)
    c.hline(19, 20, 12, "orange", 2)
    c.set(21, 12, "orange", 0)

    c.set(10, 13, "orange", 0)
    c.set(11, 13, "orange", 5)
    c.hline(12, 16, 13, "orange", 3)
    c.hline(17, 19, 13, "orange", 2)
    c.set(20, 13, "orange", 2)
    c.set(21, 13, "orange", 0)

    c.set(10, 14, "orange", 0)
    c.hline(11, 15, 14, "orange", 5)
    c.hline(16, 19, 14, "orange", 4)
    c.set(20, 14, "orange", 3)
    c.set(21, 14, "orange", 0)

    # Corner brass screw-cap spout & small flat pull ring on top of copper can
    c.set(12, 9, "yellow", 0)
    c.set(13, 9, "yellow", 0)
    c.set(11, 10, "yellow", 0)
    c.set(12, 10, "yellow", 5)
    c.set(13, 10, "yellow", 4)
    c.set(14, 10, "yellow", 0)
    c.set(11, 11, "yellow", 0)
    c.set(12, 11, "yellow", 4)
    c.set(13, 11, "yellow", 3)
    c.set(14, 11, "yellow", 1)
    c.set(12, 12, "orange", 1)
    c.set(13, 12, "orange", 1)

    c.set(17, 12, "steel", 5)
    c.set(18, 12, "steel", 4)
    c.set(18, 13, "orange", 1)

    # Upper front wall of the square copper can rising out of the case opening
    for y in (15, 16):
        c.set(10, y, "orange", 0)
        c.set(11, y, "orange", 4)
        c.set(12, y, "orange", 4)
        c.hline(13, 17, y, "orange", 3)
        c.hline(18, 19, y, "orange", 2)
        c.set(20, y, "orange", 1)
        c.set(21, y, "orange", 0)
    c.hline(12, 16, 16, "orange", 5)
    c.hline(17, 19, 16, "orange", 3)

    # Inner dark leather collar outline separating copper can from front leather lip
    c.hline(9, 22, 17, "wood", 0)

    # 6. Squat leather oil case front lip & stitched body (y = 18..25)
    c.set(6, 18, "wood", 0)
    c.hline(7, 13, 18, "wood", 6)
    c.hline(14, 18, 18, "wood", 5)
    c.hline(19, 24, 18, "wood", 4)
    c.set(25, 18, "wood", 0)

    for y in range(19, 25):
        c.set(6, y, "wood", 0)
        c.set(7, y, "wood", 5 if y < 23 else 4)
        c.set(8, y, "wood", 4 if y < 24 else 3)
        c.hline(9, 15, y, "wood", 4 if y < 22 else (3 if y < 24 else 2))
        c.hline(16, 21, y, "wood", 3 if y < 22 else (2 if y < 24 else 1))
        c.set(22, y, "wood", 2 if y < 24 else 1)
        c.hline(23, 24, y, "wood", 1)
        c.set(25, y, "wood", 0)

    c.hline(7, 24, 25, "wood", 0)

    # Saddle stitching down left & right leather seams
    for sy, sh_l, sh_r in ((19, 6, 4), (21, 6, 4), (23, 5, 3)):
        c.set(9, sy, "cha", sh_l)
        c.set(22, sy, "wood", sh_r)

    # Front brass buckle clasp aligned with the folded-back buckler lid
    c.rect(14, 19, 17, 22, "wood", 1)
    c.set(15, 19, "yellow", 4)
    c.set(16, 19, "yellow", 3)
    c.set(14, 20, "yellow", 1)
    c.set(15, 20, "yellow", 5)
    c.set(16, 20, "yellow", 3)
    c.set(17, 20, "yellow", 1)
    c.set(14, 21, "yellow", 1)
    c.set(15, 21, "yellow", 3)
    c.set(16, 21, "yellow", 2)
    c.set(17, 21, "yellow", 0)
    c.set(15, 22, "yellow", 0)
    c.set(16, 22, "yellow", 0)

    return c.img


def _closest_on_polyline(
    px: float, py: float, pts: list[tuple[float, float, float]]
) -> tuple[float, float, float, float]:
    best_dist = 1e9
    best_cx, best_cy, best_r = 0.0, 0.0, 1.0
    for i in range(len(pts) - 1):
        x1, y1, r1 = pts[i]
        x2, y2, r2 = pts[i + 1]
        dx, dy = x2 - x1, y2 - y1
        seg_len2 = dx * dx + dy * dy
        if seg_len2 <= 1e-9:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((px - x1) * dx + (py - y1) * dy) / seg_len2))
        cx = x1 + t * dx
        cy = y1 + t * dy
        cr = r1 + t * (r2 - r1)
        d = math.hypot(px - cx, py - cy)
        # Prefer segments where the pixel lies deepest inside the local radius
        if d - cr < best_dist - best_r:
            best_dist = d
            best_cx, best_cy, best_r = cx, cy, cr
    return best_dist, best_cx, best_cy, best_r


def _render_copper_tube(
    c: PixelCanvas, pts: list[tuple[float, float, float]]
) -> set[tuple[int, int]]:
    mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(c.h):
        for x in range(c.w):
            dist, cx, cy, cr = _closest_on_polyline(x + 0.5, y + 0.5, pts)
            if dist <= cr:
                nx = (x + 0.5 - cx) / max(cr, 0.001)
                ny = (y + 0.5 - cy) / max(cr, 0.001)
                mask[(x, y)] = (nx, ny, dist / max(cr, 0.001))

    coords = set(mask.keys())
    for (x, y), (nx, ny, _) in mask.items():
        is_edge = any(
            (qx, qy) not in coords
            for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            c.set(x, y, "orange", 0)
        else:
            dot = nx * (-0.65) + ny * (-0.76)
            if dot > 0.54:
                c.set(x, y, "orange", 5)
            elif dot > 0.22:
                c.set(x, y, "orange", 4)
            elif dot > -0.14:
                c.set(x, y, "orange", 3)
            elif dot > -0.46:
                c.set(x, y, "orange", 2)
            elif dot > -0.68:
                c.set(x, y, "orange", 1)
            else:
                c.set(x, y, "brick", 1)
    return coords


def draw_bent_copper_tuba_planter() -> Image.Image:
    c = PixelCanvas(32, 32)

    # 1. Ground contact shadow under broad lower bend
    c.hline(6, 26, 29, "asphalt", 0)
    c.hline(9, 23, 29, "ink", 0)
    c.hline(9, 23, 30, "asphalt", 0)
    c.hline(12, 20, 30, "ink", 0)

    # 2. Pre-fill dark opening cavity behind the coiled front so it reads deeply shadowed
    c.rect(16, 12, 24, 21, "ink", 0)
    c.set(18, 14, "brick", 0)
    c.set(22, 18, "brick", 0)

    # 3. Inner & top-right coiled tubing branch (frames top, left, and bottom of the dark opening)
    inner_coil = [
        (25.2, 16.5, 2.8),
        (24.4, 12.6, 2.6),
        (20.6, 10.7, 2.5),
        (16.8, 11.4, 2.4),
        (15.2, 14.4, 2.3),
        (15.2, 18.6, 2.3),
        (17.8, 21.1, 2.3),
        (22.4, 20.8, 2.3),
    ]
    _render_copper_tube(c, inner_coil)

    # 4. Foreground conical tuba trunk, broad lower bend, and outer right bow
    main_bow = [
        (10.5, 11.2, 6.2),
        (10.1, 14.5, 4.9),
        (9.9, 18.2, 4.3),
        (10.8, 22.0, 4.2),
        (13.3, 24.6, 4.2),
        (16.8, 25.3, 4.1),
        (20.4, 24.9, 3.9),
        (23.5, 22.9, 3.5),
        (25.2, 19.4, 3.1),
        (25.3, 15.8, 2.8),
    ]
    _render_copper_tube(c, main_bow)

    # Ensure the one dark opening through the coiled front (x=18..22, y=14..18) is crisp and unobstructed
    opening_pixels = set()
    for oy in range(14, 19):
        for ox in range(18, 23):
            if (ox in (18, 22)) and (oy in (14, 18)):
                continue
            opening_pixels.add((ox, oy))
    for (ox, oy) in opening_pixels:
        c.set(ox, oy, "ink", 0)
    for (ox, oy) in opening_pixels:
        for nx, ny in ((ox - 1, oy), (ox + 1, oy), (ox, oy - 1), (ox, oy + 1)):
            if (nx, ny) not in opening_pixels:
                c.set(nx, ny, "orange", 0)

    # 5. Battered copper details: inward dents, bright crease ridges, brass ferrules, verdigris, valves
    # Dent 1 on broad lower front bow
    c.set(14, 24, "brick", 1)
    c.set(15, 24, "orange", 1)
    c.set(15, 25, "brick", 1)
    c.set(16, 25, "orange", 1)
    c.set(14, 25, "orange", 4)
    c.set(15, 26, "orange", 5)
    c.set(16, 26, "orange", 4)
    c.set(15, 29, "ink", 0)  # slight battered flat/dent on bottom contour
    c.set(15, 28, "orange", 0)

    # Dent 2 on left bell trunk
    c.set(7, 16, "orange", 1)
    c.set(7, 17, "brick", 1)
    c.set(8, 17, "orange", 1)
    c.set(7, 18, "orange", 5)
    c.set(8, 18, "orange", 4)

    # Subtle green-copper verdigris tarnish in shadowed creases
    c.set(12, 23, "midori", 4)
    c.set(13, 23, "midori", 3)
    c.set(22, 23, "midori", 3)
    c.set(23, 22, "midori", 4)

    # Brass joint ferrules, bottom keel guard, rotary valves & mouthpiece leadpipe
    for i, bx in enumerate(range(7, 14)):
        by = 19 + (i // 3)
        sh = 5 if i == 1 else (4 if i < 3 else (3 if i < 5 else 1))
        c.set(bx, by, "yellow", sh)
    c.set(23, 17, "yellow", 4)
    c.set(24, 17, "yellow", 4)
    c.set(25, 17, "yellow", 3)
    c.set(26, 17, "yellow", 2)
    c.set(27, 17, "yellow", 1)

    # Brass keel guard plate along bottom-right bend
    c.hline(18, 22, 27, "yellow", 2)
    c.hline(19, 21, 27, "yellow", 3)
    c.set(23, 26, "yellow", 2)

    # Three brass rotary valve keys along inner front branch
    for vy in (14, 16, 18):
        c.set(14, vy, "yellow", 5)
        c.set(15, vy, "yellow", 3)
        c.set(15, vy + 1, "yellow", 1)

    # Brass leadpipe receiver stub on right
    c.rect(28, 13, 29, 15, "yellow", 0)
    c.set(28, 14, "yellow", 4)
    c.set(29, 14, "yellow", 5)
    c.set(30, 14, "yellow", 0)

    # 6. Upturned flaring copper bell rim (3/4 ellipse at x=3..18, y=7..13) & potting soil
    for y in range(7, 14):
        for x in range(3, 19):
            dx = (x - 10.5) / 7.6
            dy = (y - 10.0) / 3.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.72:
                    c.set(x, y, "orange", 0)
                elif d > 0.44:
                    # Rolled copper bell lip
                    if y >= 11 and x <= 13:
                        c.set(x, y, "orange", 5)
                    elif x <= 8 or y >= 11:
                        c.set(x, y, "orange", 4)
                    else:
                        c.set(x, y, "orange", 3)
                else:
                    # Dark potting soil inside upturned bell
                    if (x + y) % 3 == 0:
                        c.set(x, y, "soil", 2)
                    elif y <= 9:
                        c.set(x, y, "soil", 0)
                    else:
                        c.set(x, y, "soil", 1)
    c.hline(5, 16, 13, "orange", 0)
    c.hline(6, 12, 12, "orange", 5)
    c.hline(13, 15, 12, "orange", 4)

    # 7. Pale fern leaves spilling from the upturned bell (midori & moss pale shades)
    fern_leaf_pixels: list[tuple[int, int, str, int]] = [
        # Crown / upper-center arching frond
        (10, 8, "midori", 4), (11, 7, "midori", 5), (11, 6, "midori", 6),
        (12, 5, "midori", 6), (12, 4, "midori", 7), (13, 3, "midori", 7),
        (14, 2, "midori", 7), (15, 2, "midori", 6), (10, 5, "midori", 6),
        (14, 4, "midori", 6), (11, 3, "midori", 7), (13, 2, "midori", 7),
        # Upper-left feathery frond
        (8, 8, "midori", 4), (7, 7, "midori", 5), (6, 6, "midori", 6),
        (5, 5, "midori", 7), (4, 4, "midori", 7), (3, 4, "midori", 6),
        (7, 5, "midori", 7), (5, 3, "midori", 7), (6, 4, "midori", 6),
        (4, 6, "midori", 6), (8, 6, "moss", 5),
        # Far-left cascading frond spilling over left bell lip
        (6, 9, "midori", 5), (5, 9, "midori", 6), (4, 9, "midori", 7),
        (3, 10, "midori", 7), (2, 11, "midori", 6), (2, 12, "midori", 7),
        (2, 13, "midori", 6), (3, 12, "midori", 5), (4, 11, "midori", 6),
        (3, 14, "midori", 6),
        # Rightward spilling frond (stays high above y=10 so dark opening stays 100% clear)
        (13, 9, "moss", 3), (14, 8, "moss", 4), (15, 7, "moss", 5),
        (16, 6, "midori", 7), (17, 6, "midori", 6), (18, 7, "midori", 7),
        (19, 8, "midori", 6), (16, 8, "moss", 4), (15, 5, "moss", 5),
        (17, 8, "midori", 5),
        # Hero front-spilling frond cascading down over the front copper bell rim
        (10, 10, "moss", 4), (9, 10, "midori", 6), (11, 10, "midori", 5),
        (9, 11, "midori", 7), (10, 11, "moss", 5), (8, 12, "midori", 7),
        (9, 12, "midori", 6), (11, 12, "moss", 4), (8, 13, "midori", 6),
        (9, 13, "midori", 7), (10, 13, "moss", 5), (7, 14, "midori", 7),
        (8, 14, "midori", 6), (9, 15, "midori", 7), (8, 15, "midori", 5),
        (8, 16, "midori", 6),
    ]

    fern_coords = {(fx, fy) for fx, fy, _, _ in fern_leaf_pixels}
    # Outline the fern silhouette cleanly with dark midori[1], plus drop shadow on copper bell
    for fx, fy in fern_coords:
        for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)):
            if (nx, ny) not in fern_coords and 0 <= nx < 32 and 0 <= ny < 32:
                # Inside/over copper bell throat, cast dark green/copper edge outline
                c.set(nx, ny, "midori", 1)

    for fx, fy, ramp, idx in fern_leaf_pixels:
        c.set(fx, fy, ramp, idx)

    # Restore crisp shadow on copper bell immediately under the front spilling frond
    c.set(10, 15, "orange", 0)
    c.set(10, 16, "brick", 1)
    c.set(9, 17, "brick", 1)

    return c.img


def draw_miners_slate_fan() -> Image.Image:
    c = PixelCanvas(32, 16)

    # Stepped contact shadows beneath the three fanned tablets & corner ring
    c.hline(3, 5, 10, "asphalt", 0)
    c.hline(5, 8, 8, "ink", 0)
    c.hline(9, 13, 12, "ink", 0)
    c.hline(14, 29, 15, "asphalt", 0)
    c.hline(16, 27, 15, "ink", 0)

    # --- TABLET C (Bottom blank blue slate tablet, fanned furthest right & down) ---
    # Top blank plane (y = 5..12, emerging on the right & across y = 12 front shelf)
    c.hline(24, 28, 5, "tile", 0)
    for y, x2 in ((6, 29), (7, 30), (8, 30), (9, 30), (10, 29), (11, 29), (12, 29)):
        x1 = 14 if y >= 11 else 20
        c.hline(x1, x2 - 2, y, "tile", 3 if y < 11 else 2)
        # Pale chipped right bevel of Tablet C
        c.set(x2 - 1, y, "tile", 5 if y == 8 else 6)
        c.set(x2, y, "tile", 1)
        if x2 + 1 < 32:
            c.set(x2 + 1, y, "tile", 0)
    c.set(29, 6, "tile", 0)
    c.set(30, 7, "tile", 0)

    # Step 3: Chipped pale front edge of Tablet C (y = 13, x = 14..28)
    c.set(13, 12, "tile", 0)
    c.set(13, 13, "tile", 0)
    c.set(13, 14, "tile", 0)
    for x in range(14, 29):
        if x in (18, 19, 25):
            c.set(x, 13, "tile", 4 if x != 19 else 3)  # chipped notches
        elif x % 3 == 0:
            c.set(x, 13, "coolwhite", 3)
        else:
            c.set(x, 13, "tile", 6)
    c.set(29, 13, "tile", 1)
    c.set(30, 13, "tile", 0)

    # Thick front vertical face of Tablet C (y = 14) + dark bottom outline (y = 15)
    for x in range(14, 29):
        sh = 1 if (x >= 23 or x in (18, 19, 25)) else 2
        c.set(x, 14, "tile", sh)
    c.set(29, 14, "tile", 0)
    c.hline(14, 28, 15, "tile", 0)

    # --- TABLET B (Middle blank blue slate tablet, intermediate fan angle) ---
    # Drop shadow cast by Tablet B onto Tablet C's right top plane
    for sy in range(6, 12):
        c.set(25, sy, "tile", 1)

    c.hline(18, 23, 2, "tile", 0)
    for y, x2 in ((3, 24), (4, 24), (5, 24), (6, 24), (7, 23), (8, 23)):
        x1 = 8 if y >= 7 else 14
        c.hline(x1, x2 - 2, y, "tile", 3)
        # Pale chipped right bevel of Tablet B
        c.set(x2 - 1, y, "tile", 4 if y == 5 else 6)
        c.set(x2, y, "tile", 1)
        c.set(x2 + 1, y, "tile", 0)
    c.set(24, 3, "tile", 0)

    # Step 2: Chipped pale front edge of Tablet B (y = 9, x = 9..23)
    c.set(7, 8, "tile", 0)
    c.set(8, 9, "tile", 0)
    c.set(8, 10, "tile", 0)
    c.set(8, 11, "tile", 0)
    for x in range(9, 24):
        if x in (13, 19, 20):
            c.set(x, 9, "tile", 3 if x == 19 else 4)  # chipped notches
        elif x % 3 == 1:
            c.set(x, 9, "coolwhite", 3)
        else:
            c.set(x, 9, "tile", 6)
    c.set(24, 9, "tile", 1)
    c.set(25, 9, "tile", 0)

    # Thick front vertical face of Tablet B (y = 10) + dark step outline (y = 11)
    for x in range(9, 24):
        sh = 1 if (x >= 19 or x == 13) else 2
        c.set(x, 10, "tile", sh)
    c.set(24, 10, "tile", 0)
    c.hline(9, 23, 11, "tile", 0)

    # --- Lower/back arc of the bronze corner ring tucked under the corner stack ---
    c.set(2, 8, "yellow", 0)
    c.set(3, 8, "yellow", 2)
    c.set(4, 8, "yellow", 2)
    c.set(5, 8, "yellow", 1)
    c.set(6, 8, "yellow", 0)
    c.hline(3, 5, 9, "yellow", 0)

    # --- TABLET A (Topmost blank blue slate tablet) ---
    # Drop shadow cast by Tablet A onto Tablet B's right top plane
    for sy in range(3, 8):
        c.set(20, sy, "tile", 1)

    c.hline(6, 18, 0, "tile", 0)
    for y in range(1, 5):
        c.set(4, y, "tile", 0)
        # Smooth blank blue slate top plane (subtle top-left stone sheen, zero writing)
        for x in range(5, 18):
            if x == 5:
                c.set(x, y, "tile", 5)
            elif x + y <= 12:
                c.set(x, y, "tile", 4)
            else:
                c.set(x, y, "tile", 3)
        # Pale chipped right bevel of Tablet A
        c.set(18, y, "tile", 4 if y == 3 else 6)
        c.set(19, y, "tile", 1)
        c.set(20, y, "tile", 0)
    c.set(5, 0, "tile", 0)
    c.set(19, 1, "tile", 0)

    # Step 1: Chipped pale front edge of Tablet A (y = 5, x = 5..18)
    c.set(4, 5, "tile", 0)
    c.set(4, 6, "tile", 0)
    c.set(4, 7, "tile", 0)
    for x in range(5, 19):
        if x in (9, 14, 15):
            c.set(x, 5, "tile", 3 if x == 14 else 4)  # chipped notches
        elif x in (6, 7, 11, 17):
            c.set(x, 5, "coolwhite", 4 if x == 6 else 3)
        else:
            c.set(x, 5, "tile", 6)
    c.set(19, 5, "tile", 1)
    c.set(20, 5, "tile", 0)

    # Thick front vertical face of Tablet A (y = 6) + dark step outline (y = 7)
    for x in range(5, 19):
        sh = 1 if (x >= 14 or x == 9) else 2
        c.set(x, 6, "tile", sh)
    c.set(19, 6, "tile", 0)
    c.hline(5, 18, 7, "tile", 0)

    # --- ONE BRONZE CORNER RING binding the corner punch-hole at (7, 3) ---
    # Corner punch-hole in Top Tablet
    c.set(7, 3, "ink", 0)
    c.set(7, 4, "ink", 0)
    c.set(8, 3, "tile", 2)
    c.set(8, 4, "tile", 2)
    c.set(6, 4, "tile", 2)

    # Upper & outer bronze ring looping out of (7, 3) around the left corner
    c.hline(2, 6, 1, "yellow", 0)
    c.set(1, 2, "yellow", 0)
    c.set(2, 2, "yellow", 5)
    c.set(3, 2, "yellow", 5)
    c.set(4, 2, "yellow", 4)
    c.set(5, 2, "yellow", 3)
    c.set(6, 2, "yellow", 2)
    c.set(7, 2, "yellow", 0)

    c.set(1, 3, "yellow", 0)
    c.set(2, 3, "yellow", 5)
    c.set(3, 3, "yellow", 0)
    c.set(6, 3, "yellow", 3)

    for ry, sh in ((4, 4), (5, 4), (6, 3), (7, 3)):
        c.set(1, ry, "yellow", 0)
        c.set(2, ry, "yellow", sh)
        c.set(3, ry, "yellow", 0)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-buckler-lid-lamp-oil-case", (32, 32), draw_buckler_lid_lamp_oil_case()),
        ("fa-bent-copper-tuba-planter", (32, 32), draw_bent_copper_tuba_planter()),
        ("fa-miners-slate-fan", (32, 16), draw_miners_slate_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()