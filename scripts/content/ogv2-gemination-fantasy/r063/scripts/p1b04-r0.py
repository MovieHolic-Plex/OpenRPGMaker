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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in colors] for name, colors in PALETTE_HEX.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for ramp in RAMPS.values() for rgba in ramp
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), (0, 0, 0, 0) if color is None else color)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def is_boundary(pt: tuple[int, int], mask: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_elm_leaf_trundle_bed() -> Image.Image:
    c = Canvas(48, 32)
    elm = RAMPS["cedar"]
    sheet = RAMPS["cream"]
    leaf = RAMPS["foliage"]
    wheel_wood = RAMPS["wood"]
    metal = RAMPS["steel"]
    shadow = RAMPS["ink"]

    # 1. Soft opaque contact shadows under bed legs and pulled-out trundle
    c.rect(1, 22, 7, 24, shadow[1])
    c.rect(2, 22, 6, 23, shadow[0])
    c.rect(40, 22, 46, 24, shadow[1])
    c.rect(41, 22, 45, 23, shadow[0])
    c.hline(7, 40, 22, shadow[1])

    c.rect(9, 28, 38, 30, shadow[1])
    c.px(9, 30, None)
    c.px(38, 30, None)
    c.rect(11, 28, 36, 29, shadow[0])
    c.hline(12, 16, 30, shadow[0])
    c.hline(31, 35, 30, shadow[0])

    # 2. Rear frame rail and headboard/footboard back posts
    # Back elm rail
    c.hline(6, 42, 3, elm[0])
    c.hline(6, 41, 4, elm[5])
    c.hline(26, 41, 4, elm[4])

    # Left pale elm headboard (arched rear crown sloping to front post)
    c.rect(2, 2, 6, 15, elm[4])
    c.hline(3, 5, 1, elm[0])
    c.px(2, 2, elm[0])
    c.px(6, 2, elm[0])
    c.vline(2, 3, 15, elm[0])
    c.vline(6, 3, 14, elm[0])
    c.hline(3, 5, 2, elm[6])
    c.vline(3, 3, 11, elm[5])
    c.vline(5, 4, 14, elm[3])
    # Recessed panel detail on inner headboard face
    c.vline(5, 5, 12, elm[2])
    c.vline(4, 5, 11, elm[4])

    # Right pale elm footboard (slightly shorter than headboard)
    c.rect(42, 5, 45, 16, elm[3])
    c.hline(43, 44, 4, elm[0])
    c.px(42, 5, elm[0])
    c.px(45, 5, elm[0])
    c.vline(42, 6, 15, elm[0])
    c.vline(45, 6, 16, elm[0])
    c.hline(43, 44, 5, elm[5])
    c.vline(43, 6, 13, elm[4])
    c.vline(44, 6, 15, elm[2])

    # 3. Main bed mattress top plane (3/4 view) and plump pillow
    c.rect(6, 5, 41, 14, sheet[5])
    c.rect(6, 5, 24, 9, sheet[6])
    c.hline(6, 41, 5, sheet[4])
    c.rect(37, 6, 41, 14, sheet[4])
    # Front thickness of main mattress above front rail
    c.hline(6, 41, 15, sheet[3])
    c.hline(32, 41, 15, sheet[2])

    # Pillow resting against left headboard
    c.rect(7, 6, 14, 13, sheet[3])
    c.px(7, 6, sheet[5])
    c.px(14, 6, sheet[5])
    c.px(7, 13, sheet[4])
    c.px(14, 13, sheet[4])
    c.rect(8, 7, 13, 12, sheet[5])
    c.rect(8, 7, 12, 10, sheet[6])
    c.hline(8, 13, 12, sheet[4])
    c.vline(13, 8, 12, sheet[4])
    # Soft pillow shadow on sheet
    c.vline(15, 7, 13, sheet[3])
    c.hline(8, 14, 14, sheet[4])

    # 4. Main bed front side rail and front posts/legs
    c.hline(6, 41, 16, elm[0])
    c.hline(6, 24, 17, elm[5])
    c.hline(25, 41, 17, elm[4])
    c.hline(6, 26, 18, elm[4])
    c.hline(27, 41, 18, elm[3])
    c.hline(6, 41, 19, elm[2])
    # Wood grain highlights on front rail
    c.hline(9, 13, 18, elm[5])
    c.hline(35, 39, 18, elm[4])
    c.hline(6, 41, 20, elm[0])

    # Front-left post & leg
    c.rect(2, 10, 5, 22, elm[4])
    c.hline(3, 4, 9, elm[0])
    c.hline(3, 4, 10, elm[6])
    c.vline(2, 10, 22, elm[0])
    c.vline(5, 10, 22, elm[0])
    c.hline(2, 5, 23, elm[0])
    c.vline(3, 11, 22, elm[5])
    c.vline(4, 11, 22, elm[3])
    c.hline(3, 4, 13, elm[2])
    c.hline(3, 4, 21, elm[3])

    # Front-right post & leg
    c.rect(42, 11, 45, 22, elm[3])
    c.hline(43, 44, 10, elm[0])
    c.hline(43, 44, 11, elm[5])
    c.vline(42, 11, 22, elm[0])
    c.vline(45, 11, 22, elm[0])
    c.hline(42, 45, 23, elm[0])
    c.vline(43, 12, 22, elm[4])
    c.vline(44, 12, 22, elm[2])
    c.hline(43, 44, 14, elm[1])
    c.hline(43, 44, 21, elm[2])

    # 5. Pulled-out smaller wheeled trundle mattress (front long side)
    # Trundle mattress top plane (pulled halfway forward from under front rail)
    c.vline(10, 19, 24, sheet[0])
    c.vline(37, 19, 24, sheet[0])
    c.rect(11, 19, 36, 23, sheet[5])
    c.hline(11, 36, 19, sheet[2])  # shadow cast by main bed rail
    c.hline(11, 36, 20, sheet[4])
    c.rect(11, 21, 25, 23, sheet[6])
    c.rect(31, 20, 36, 23, sheet[4])
    # Quilted mattress tuft dimples on trundle
    for tx in (15, 21, 27, 33):
        c.px(tx, 21, sheet[2])
        c.px(tx, 22, sheet[4])
    # Front vertical edge of trundle mattress
    c.hline(11, 25, 24, sheet[3])
    c.hline(26, 36, 24, sheet[2])

    # Trundle pale elm rolling drawer base
    c.hline(10, 37, 25, elm[0])
    c.vline(9, 25, 27, elm[0])
    c.vline(38, 25, 27, elm[0])
    c.hline(10, 26, 26, elm[5])
    c.hline(27, 37, 26, elm[4])
    c.hline(10, 26, 27, elm[3])
    c.hline(27, 37, 27, elm[2])
    c.hline(10, 37, 28, elm[0])
    # Recessed wooden pull handle in center of trundle frame
    c.hline(21, 26, 26, elm[1])
    c.hline(21, 26, 27, elm[4])

    # Caster wheels under front corners of trundle
    for wx in (13, 32):
        # Steel caster fork bracket
        c.hline(wx, wx + 2, 27, metal[3])
        c.px(wx + 1, 27, metal[5])
        # Round wooden caster wheel (3x3)
        c.rect(wx, 28, wx + 2, 29, wheel_wood[0])
        c.px(wx + 1, 30, wheel_wood[0])
        c.px(wx + 1, 28, wheel_wood[5])
        c.px(wx + 1, 29, wheel_wood[3])

    # 6. Leaf-shaped green quilt on top of main bed, draping slightly over front rail
    leaf_spans = {
        13: (10, 11),
        14: (9, 11),
        15: (8, 13),
        16: (7, 14),
        17: (6, 15),
        18: (6, 16),
        19: (5, 16),
        20: (6, 17),
        21: (5, 17),
        22: (5, 18),
        23: (6, 17),
        24: (5, 18),
        25: (5, 18),
        26: (5, 18),
        27: (6, 17),
        28: (5, 18),
        29: (5, 18),
        30: (6, 17),
        31: (5, 17),
        32: (6, 17),
        33: (6, 16),
        34: (7, 15),
        35: (6, 15),
        36: (7, 14),
        37: (8, 13),
        38: (8, 12),
        39: (9, 11),
        40: (9, 11),
        41: (10, 10),
    }
    leaf_mask: set[tuple[int, int]] = set()
    for lx, (y0, y1) in leaf_spans.items():
        for ly in range(y0, y1 + 1):
            leaf_mask.add((lx, ly))

    # Cast shadow from draped quilt onto front rail and trundle crease
    for lx, (_, y1) in leaf_spans.items():
        if y1 >= 16 and 6 <= lx <= 41:
            if y1 + 1 <= 19:
                c.px(lx, y1 + 1, elm[1])
            if y1 + 1 == 19 and 11 <= lx <= 36:
                c.px(lx, 19, sheet[1])

    for lx, ly in leaf_mask:
        if is_boundary((lx, ly), leaf_mask):
            c.px(lx, ly, leaf[0])
        else:
            if ly <= 9:
                col = leaf[5] if lx <= 32 else leaf[4]
            elif ly <= 13:
                col = leaf[4] if lx <= 34 else leaf[3]
            elif ly == 14:
                # Top-to-front fold catches light
                col = leaf[5] if lx <= 30 else leaf[4]
            elif ly == 15:
                col = leaf[3]
            else:
                col = leaf[2] if lx <= 29 else leaf[1]
            c.px(lx, ly, col)

    # Elm leaf central midrib vein and diagonal lateral veins
    c.hline(15, 40, 10, leaf[6])
    c.hline(17, 38, 11, leaf[3])
    c.px(14, 10, leaf[4])

    upper_veins = [
        ((18, 9), (21, 6)),
        ((23, 9), (26, 6)),
        ((28, 9), (31, 6)),
        ((33, 9), (35, 7)),
    ]
    for (x0, y0), (x1, y1) in upper_veins:
        c.line(x0, y0, x1, y1, leaf[6])
        c.line(x0 + 1, y0, x1 + 1, y1 + 1, leaf[3])

    lower_veins = [
        ((18, 11), (21, 15)),
        ((23, 11), (26, 16)),
        ((28, 11), (31, 16)),
        ((33, 11), (35, 14)),
    ]
    for (x0, y0), (x1, y1) in lower_veins:
        steps = max(abs(x1 - x0), abs(y1 - y0))
        for s in range(steps + 1):
            vx = round(x0 + (x1 - x0) * s / steps)
            vy = round(y0 + (y1 - y0) * s / steps)
            if (vx, vy) in leaf_mask and not is_boundary((vx, vy), leaf_mask):
                c.px(vx, vy, leaf[5] if vy <= 14 else leaf[4])

    return c.img


def draw_acorn_writing_chair() -> Image.Image:
    c = Canvas(32, 32)
    oak = RAMPS["floorwood"]
    cap = RAMPS["wood"]
    leaf = RAMPS["foliage"]
    shadow = RAMPS["ink"]

    # 1. Contact shadow beneath legs
    c.rect(4, 28, 11, 30, shadow[1])
    c.rect(5, 28, 9, 29, shadow[0])
    c.rect(19, 28, 26, 30, shadow[1])
    c.rect(21, 28, 25, 29, shadow[0])
    c.hline(11, 19, 28, shadow[1])

    # 2. Rear legs and lower oak stretchers
    # Back-left leg
    c.rect(8, 22, 10, 27, oak[0])
    c.vline(9, 23, 26, oak[2])
    # Back-right leg
    c.rect(20, 22, 22, 27, oak[0])
    c.vline(21, 23, 26, oak[1])
    # Horizontal stretcher bar
    c.hline(7, 23, 25, oak[0])
    c.hline(7, 17, 26, oak[3])
    c.hline(18, 23, 26, oak[2])
    c.hline(7, 23, 27, oak[0])

    # 3. Acorn-shaped backrest: golden oak nut body + darker scalloped cap
    nut_rows = {
        9: (7, 23),
        10: (7, 23),
        11: (7, 23),
        12: (7, 23),
        13: (7, 23),
        14: (8, 22),
        15: (8, 22),
        16: (9, 21),
        17: (10, 20),
    }
    nut_mask: set[tuple[int, int]] = set()
    for ny, (x0, x1) in nut_rows.items():
        for nx in range(x0, x1 + 1):
            nut_mask.add((nx, ny))

    for nx, ny in nut_mask:
        if is_boundary((nx, ny), nut_mask):
            c.px(nx, ny, oak[0])
        else:
            if nx <= 11:
                col = oak[5] if ny <= 14 else oak[4]
            elif nx <= 16:
                col = oak[4]
            elif nx <= 19:
                col = oak[3]
            else:
                col = oak[2]
            c.px(nx, ny, col)

    # Specular curved sheen on top-left of acorn nut
    c.vline(9, 11, 14, oak[5])
    c.vline(10, 11, 15, oak[5])
    c.px(11, 12, oak[5])

    # Acorn top stem
    c.rect(14, 1, 16, 3, cap[0])
    c.px(16, 1, cap[4])
    c.px(15, 1, cap[5])
    c.px(15, 2, cap[4])
    c.px(17, 1, cap[0])
    c.px(17, 2, cap[0])

    # Scalloped acorn cap with 5 distinct rounded bottom lobes
    cap_mask: set[tuple[int, int]] = set()
    cap_base_rows = {
        3: (10, 20),
        4: (8, 22),
        5: (6, 24),
        6: (5, 25),
        7: (5, 25),
        8: (5, 25),
    }
    for cy, (x0, x1) in cap_base_rows.items():
        for cx in range(x0, x1 + 1):
            cap_mask.add((cx, cy))

    # 5 scallops across x=5..25: lobes at (5..8), (9..12), (13..17), (18..21), (22..25)
    scallop_depths = {
        5: 9, 6: 10, 7: 10, 8: 9,
        9: 9, 10: 10, 11: 10, 12: 9,
        13: 9, 14: 10, 15: 11, 16: 10, 17: 9,
        18: 9, 19: 10, 20: 10, 21: 9,
        22: 9, 23: 10, 24: 10, 25: 9,
    }
    for cx, max_y in scallop_depths.items():
        for cy in range(9, max_y + 1):
            cap_mask.add((cx, cy))

    # Cast 1px shadow from scalloped cap onto acorn nut body
    for cx, max_y in scallop_depths.items():
        if (cx, max_y + 1) in nut_mask and not is_boundary((cx, max_y + 1), nut_mask):
            c.px(cx, max_y + 1, oak[1] if cx >= 15 else oak[2])

    # Fill cap with cross-hatched diamond scale texture
    for cx, cy in cap_mask:
        if is_boundary((cx, cy), cap_mask):
            c.px(cx, cy, cap[0])
        else:
            checker = (cx + cy) % 2 == 0
            if cx <= 11 and cy <= 6:
                col = cap[6] if checker else cap[4]
            elif cx <= 16 and cy <= 8:
                col = cap[5] if checker else cap[3]
            elif cx <= 20:
                col = cap[4] if checker else cap[2]
            else:
                col = cap[3] if checker else cap[1]
            c.px(cx, cy, col)

    # 4. Warm oak seat top plane (3/4 view) and front apron
    c.rect(7, 16, 23, 20, oak[4])
    c.vline(7, 16, 20, oak[0])
    c.vline(23, 16, 20, oak[0])
    # Shadow tucked against backrest base
    c.hline(8, 22, 16, oak[2])
    c.hline(9, 21, 17, oak[3])
    # Sunlit front-left saddle bevel of seat
    c.rect(8, 18, 14, 20, oak[5])
    c.hline(15, 22, 20, oak[4])
    # Shadow cast onto right half of seat by overhanging writing leaf
    c.rect(13, 18, 22, 20, oak[2])
    c.rect(16, 17, 22, 19, oak[1])

    # Seat front apron
    c.hline(7, 23, 21, oak[0])
    c.hline(7, 14, 22, oak[4])
    c.hline(15, 20, 22, oak[3])
    c.hline(21, 23, 22, oak[2])
    c.hline(7, 23, 23, oak[0])

    # 5. Front oak legs and armrests
    # Front-left leg
    c.rect(5, 21, 7, 29, oak[0])
    c.vline(6, 21, 28, oak[4])
    c.px(6, 22, oak[5])
    c.px(6, 28, oak[5])

    # Front-right leg
    c.rect(23, 21, 25, 29, oak[0])
    c.vline(24, 21, 28, oak[3])
    c.vline(24, 25, 28, oak[2])

    # Left curved oak armrest
    c.rect(5, 15, 7, 21, oak[0])
    c.vline(6, 15, 20, oak[4])
    c.rect(4, 13, 7, 15, oak[0])
    c.hline(5, 6, 14, oak[5])
    c.px(4, 14, oak[4])
    c.px(3, 14, oak[0])

    # Right armrest support post (anchoring the writing leaf)
    c.rect(23, 16, 26, 21, oak[0])
    c.vline(24, 17, 20, oak[3])
    c.vline(25, 17, 20, oak[2])

    # 6. Broad writing leaf projecting inward from the right arm over the seat
    leaf_cols = {
        12: (15, 16),
        13: (14, 17),
        14: (13, 18),
        15: (13, 18),
        16: (12, 19),
        17: (12, 19),
        18: (12, 19),
        19: (12, 19),
        20: (12, 19),
        21: (12, 19),
        22: (13, 18),
        23: (13, 18),
        24: (14, 17),
        25: (14, 17),
        26: (14, 17),
        27: (15, 16),
    }
    wleaf_mask: set[tuple[int, int]] = set()
    for lx, (y0, y1) in leaf_cols.items():
        for ly in range(y0, y1 + 1):
            wleaf_mask.add((lx, ly))

    for lx, ly in wleaf_mask:
        if is_boundary((lx, ly), wleaf_mask):
            c.px(lx, ly, leaf[0])
        else:
            _, y_bot = leaf_cols[lx]
            if ly == y_bot - 1:
                # 1px front bevel showing flat leaf tablet thickness
                col = leaf[2] if lx >= 18 else leaf[3]
            elif ly <= 14 and lx <= 22:
                col = leaf[5]
            else:
                col = leaf[4] if lx <= 23 else leaf[3]
            c.px(lx, ly, col)

    # Central midrib and lateral veins across the broad writing leaf
    c.hline(13, 26, 15, leaf[6])
    c.hline(15, 24, 16, leaf[3])
    c.line(22, 14, 19, 13, leaf[5])
    c.line(18, 14, 16, 13, leaf[5])
    c.line(22, 16, 19, 17, leaf[5])
    c.line(18, 16, 16, 17, leaf[5])

    # Small oak mounting clasp on right arm edge
    c.rect(26, 14, 27, 17, oak[0])
    c.px(26, 15, oak[4])
    c.px(26, 16, oak[3])

    return c.img


def draw_willow_peapod_canoe() -> Image.Image:
    c = Canvas(48, 16)
    willow = RAMPS["foliage"]
    seat = RAMPS["cream"]
    paddle = RAMPS["cedar"]
    shore_shadow = RAMPS["soil"]
    deep_shadow = RAMPS["ink"]

    # Hull profile parameterized by distance d = min(x - 1, 46 - x) from pointed leaf tips
    # Returns (y_far_outline, y_near_rim, y_keel_outline)
    def profile(d: int) -> tuple[int, int, int]:
        table = [
            (1, 1, 2),    # d=0: sharp curled leaf tip
            (1, 2, 4),    # d=1
            (2, 3, 6),    # d=2
            (2, 4, 7),    # d=3
            (2, 5, 9),    # d=4
            (3, 6, 10),   # d=5
            (3, 6, 11),   # d=6
            (3, 7, 11),   # d=7
            (3, 7, 12),   # d=8
            (3, 8, 12),   # d=9
            (3, 8, 13),   # d=10
            (3, 8, 13),   # d=11
        ]
        if d < len(table):
            return table[d]
        return (3, 8, 13)  # flat bottom resting on shore across d=12..22

    # 1. Flat shore contact shadow beneath canoe belly
    for x in range(5, 43):
        d = min(x - 1, 46 - x)
        _, _, y_keel = profile(d)
        if y_keel + 1 < 16:
            c.px(x, y_keel + 1, deep_shadow[0] if 11 <= x <= 36 else shore_shadow[0])
    c.hline(9, 38, 14, deep_shadow[0])
    c.hline(7, 8, 13, shore_shadow[0])
    c.hline(39, 40, 13, shore_shadow[0])

    # 2. Green willow peapod canoe hull (far rim, hollow interior, near rim, front exterior)
    for x in range(1, 47):
        d = min(x - 1, 46 - x)
        y_far, y_near, y_keel = profile(d)
        is_right_side = x > 26

        if d == 0:
            c.px(x, 1, willow[0])
            c.px(x, 2, willow[0])
            continue
        if d == 1:
            c.px(x, 1, willow[0])
            c.px(x, 2, willow[6] if not is_right_side else willow[5])
            c.px(x, 3, willow[4] if not is_right_side else willow[3])
            c.px(x, 4, willow[0])
            continue
        if d == 2:
            c.px(x, 2, willow[0])
            c.px(x, 3, willow[6] if not is_right_side else willow[5])
            c.px(x, 4, willow[4])
            c.px(x, 5, willow[3] if not is_right_side else willow[2])
            c.px(x, 6, willow[0])
            continue

        # Far rim outer outline and inner sunlit lip
        c.px(x, y_far, willow[0])
        if y_far + 1 < y_near:
            c.px(x, y_far + 1, willow[4] if is_right_side else willow[5])

        # Hollow concave interior (3/4 top plane)
        for y in range(y_far + 2, y_near):
            if y == y_far + 2:
                col = willow[1]  # overhang shadow below far rim
            elif (x % 5 == 0) and 8 <= x <= 39:
                col = willow[1]  # curved willow hull ribs inside hollow
            elif y == y_near - 1:
                col = willow[3] if not is_right_side else willow[2]
            else:
                col = willow[2] if not is_right_side else willow[1]
            c.px(x, y, col)

        # Near rim (front gunwale) separating hollow top from front exterior face
        c.px(x, y_near, willow[5] if is_right_side else willow[6])

        # Front exterior peapod face with longitudinal leaf-vein ridge
        for y in range(y_near + 1, y_keel):
            rel = y - (y_near + 1)
            span = max(1, y_keel - (y_near + 1))
            if rel == 0:
                col = willow[3] if is_right_side else willow[4]
            elif rel == 1 and span >= 3:
                # Peapod lateral ridge highlight
                col = willow[4] if is_right_side else willow[5]
            elif rel == span - 1:
                col = willow[1] if is_right_side else willow[2]
            else:
                col = willow[2] if is_right_side else willow[3]
            c.px(x, y, col)

        # Bottom keel outline
        c.px(x, y_keel, willow[0])

    # Accentuate leaf-tip veins curling smoothly into both pointed ends
    c.px(4, 3, willow[6])
    c.px(5, 4, willow[5])
    c.px(43, 3, willow[5])
    c.px(42, 4, willow[4])

    # 3. Pale seat (thwart) spanning the hollow center from far rim to near rim
    c.vline(21, 4, 7, seat[0])
    c.vline(25, 4, 7, seat[0])
    c.hline(22, 24, 3, seat[0])
    c.vline(22, 4, 7, seat[6])
    c.vline(23, 4, 7, seat[5])
    c.vline(24, 4, 7, seat[4])
    # Front bevel of seat mortised into the near rim
    c.hline(22, 24, 8, seat[3])
    c.px(21, 8, willow[3])
    c.px(25, 8, willow[3])
    # Seat shadow cast onto hollow interior to its right
    c.vline(26, 5, 7, willow[1])

    # 4. One wooden paddle resting diagonally across the near rim
    paddle_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    # T-grip handle resting inside hollow
    paddle_pixels[(29, 5)] = paddle[6]
    paddle_pixels[(28, 6)] = paddle[5]
    paddle_pixels[(29, 6)] = paddle[5]
    # Shaft crossing diagonally over the near rim (y=8)
    paddle_pixels[(30, 6)] = paddle[4]
    paddle_pixels[(30, 7)] = paddle[5]
    paddle_pixels[(31, 7)] = paddle[4]
    paddle_pixels[(31, 8)] = paddle[6]
    paddle_pixels[(32, 8)] = paddle[4]
    paddle_pixels[(32, 9)] = paddle[5]
    paddle_pixels[(33, 9)] = paddle[4]
    # Tapered oval paddle blade extending forward over front hull
    blade_coords = [
        (33, 10, paddle[5]), (34, 10, paddle[6]), (35, 10, paddle[4]),
        (34, 11, paddle[5]), (35, 11, paddle[5]), (36, 11, paddle[4]), (37, 11, paddle[3]),
        (35, 12, paddle[4]), (36, 12, paddle[5]), (37, 12, paddle[4]), (38, 12, paddle[3]),
        (36, 13, paddle[3]), (37, 13, paddle[4]), (38, 13, paddle[3]),
    ]
    for bx, by, bcol in blade_coords:
        paddle_pixels[(bx, by)] = bcol

    # Cast 1px shadow from paddle onto hull near rim & front face
    c.px(30, 8, willow[2])
    c.px(31, 9, willow[1])
    c.px(32, 10, willow[1])
    c.px(33, 11, willow[1])

    # Draw 4-connected dark wood outline around paddle, then inner pixels
    for px_x, px_y in list(paddle_pixels.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = px_x + dx, px_y + dy
            if (nx, ny) not in paddle_pixels and 0 <= nx < 48 and 0 <= ny < 16:
                c.px(nx, ny, paddle[0])

    for (px_x, px_y), pcol in paddle_pixels.items():
        c.px(px_x, px_y, pcol)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = str(pathlib.Path(sys.argv[1]))
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elm-leaf-trundle-bed", (48, 32), draw_elm_leaf_trundle_bed()),
        ("fa-acorn-writing-chair", (32, 32), draw_acorn_writing_chair()),
        ("fa-willow-peapod-canoe", (48, 16), draw_willow_peapod_canoe()),
    ]

    for sprite_id, expected_size, img in sprites:
        _ = math.hypot(expected_size[0], expected_size[1])
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()