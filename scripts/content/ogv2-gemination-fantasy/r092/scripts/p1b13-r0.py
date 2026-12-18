import math
import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (c[0], c[1], c[2])
    for ramp in P.values()
    for c in ramp
}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x0, x1, y, col):
        if 0 <= y < self.h:
            xa = max(0, min(x0, x1))
            xb = min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.px[x, y] = col

    def vline(self, x, y0, y1, col):
        if 0 <= x < self.w:
            ya = max(0, min(y0, y1))
            yb = min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.px[x, y] = col

    def rect(self, x0, y0, x1, y1, col):
        self.draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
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
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def draw_rainbow_rice_cake():
    c = PixelCanvas(32, 16)
    dw = P["darkwood"]
    wh = P["white"]
    pk = P["pink"]
    yl = P["yellow"]
    gr = P["green"]
    ku = P["kuro"]
    ink = P["ink"]
    asp = P["asphalt"]

    # 1. Soft opaque contact shadows under the two feet and recessed under-board gap
    c.hline(4, 8, 15, ku[0])
    c.set(3, 15, asp[0])
    c.set(9, 15, asp[0])
    c.hline(23, 27, 15, ku[0])
    c.set(22, 15, asp[0])
    c.set(28, 15, asp[0])

    c.hline(9, 22, 13, ku[0])
    c.set(9, 14, ink[0])
    c.set(22, 14, ink[0])

    # 2. Dark footed board (3/4 top-down)
    # Board top surface (y=7..10, x=2..29) + darkwood[0] outer rim
    c.hline(3, 28, 6, dw[0])
    c.set(2, 7, dw[0])
    c.set(29, 7, dw[0])
    c.vline(1, 8, 11, dw[0])
    c.vline(30, 8, 11, dw[0])

    c.rect(2, 7, 16, 10, dw[4])
    c.rect(17, 7, 29, 10, dw[3])
    # Wood highlights and grain on visible top edges & exposed missing-corner board floor
    c.hline(2, 3, 8, dw[5])
    c.hline(2, 14, 10, dw[5])
    c.hline(15, 22, 10, dw[4])
    c.hline(18, 22, 10, dw[5])
    c.hline(25, 27, 9, dw[4])
    c.hline(20, 24, 9, dw[2])
    c.hline(27, 29, 10, dw[2])

    # Board front apron (y=11..12)
    c.hline(2, 13, 11, dw[3])
    c.hline(14, 24, 11, dw[2])
    c.hline(25, 29, 11, dw[1])

    c.hline(2, 3, 12, dw[0])
    c.hline(4, 8, 12, dw[2])
    c.hline(9, 22, 12, dw[0])
    c.hline(23, 27, 12, dw[1])
    c.hline(28, 29, 12, dw[0])

    # Board carved feet (left x=4..8, right x=23..27, y=13..14)
    c.set(4, 13, dw[0])
    c.set(5, 13, dw[3])
    c.hline(6, 7, 13, dw[2])
    c.set(8, 13, dw[0])
    c.hline(4, 8, 14, dw[0])

    c.set(23, 13, dw[0])
    c.set(24, 13, dw[2])
    c.hline(25, 26, 13, dw[1])
    c.set(27, 13, dw[0])
    c.hline(23, 27, 14, dw[0])

    # Contact shadow of rice cake cast onto right/cut board surface
    c.vline(28, 8, 9, dw[1])
    c.hline(15, 27, 9, dw[1])

    # 3. Rectangular slab of layered rice cake (x=4..27, y=0..10)
    # Back and left outer white[0] outline
    c.hline(5, 26, 0, wh[0])
    c.vline(4, 1, 9, wh[0])

    # Intact left half: smooth white top plane (y=1..4, x=5..13)
    c.rect(5, 1, 13, 4, wh[5])
    c.hline(5, 11, 1, wh[6])
    c.hline(5, 9, 2, wh[6])
    c.hline(5, 10, 4, wh[6])
    # Subtle steamed rice dimples on white top
    c.set(11, 2, wh[4])
    c.set(7, 3, wh[4])
    c.set(12, 3, wh[4])

    # Intact left front face (white outer coating, y=5..9, x=5..13)
    c.rect(5, 5, 8, 6, wh[4])
    c.rect(9, 5, 13, 6, wh[3])
    c.rect(5, 7, 7, 8, wh[3])
    c.rect(8, 7, 13, 8, wh[2])
    c.hline(5, 8, 9, wh[2])
    c.hline(9, 13, 9, wh[1])
    c.set(6, 6, wh[5])
    c.set(10, 7, wh[3])
    c.set(12, 8, wh[1])
    c.hline(5, 13, 10, wh[0])

    # Back-right intact white top strip behind the missing front-right corner (x=14..27, y=1..2)
    c.hline(14, 20, 1, wh[5])
    c.hline(21, 25, 1, wh[4])
    c.set(26, 1, wh[3])
    c.set(27, 1, wh[0])

    c.set(14, 2, wh[6])
    c.hline(15, 22, 2, wh[6])
    c.hline(23, 26, 2, wh[4])
    c.set(19, 1, wh[4])
    c.set(27, 2, wh[0])

    # Angled inner-left cut wall stepping from intact front (x=13) into cut back wall (x=16)
    # Column x=14
    c.set(14, 3, wh[5])
    c.set(14, 4, pk[2])
    c.set(14, 5, pk[1])
    c.set(14, 6, yl[2])
    c.set(14, 7, yl[1])
    c.set(14, 8, gr[2])
    c.set(14, 9, gr[1])
    c.set(14, 10, gr[0])

    # Column x=15
    c.set(15, 3, pk[3])
    c.set(15, 4, pk[2])
    c.set(15, 5, yl[3])
    c.set(15, 6, yl[2])
    c.set(15, 7, gr[3])
    c.set(15, 8, gr[2])
    c.set(15, 9, gr[0])

    # Broad exposed interior bands across missing corner (x=16..26, right outline x=27)
    # Band 1: Broad Pink Band (y=3..4)
    c.hline(16, 21, 3, pk[5])
    c.hline(22, 24, 3, pk[4])
    c.hline(25, 26, 3, pk[3])
    c.set(27, 3, pk[0])

    c.hline(16, 20, 4, pk[4])
    c.hline(21, 24, 4, pk[3])
    c.hline(25, 26, 4, pk[2])
    c.set(18, 4, pk[5])
    c.set(20, 3, pk[4])
    c.set(27, 4, pk[0])

    # Band 2: Broad Yellow Band (y=5..6)
    c.hline(16, 21, 5, yl[5])
    c.hline(22, 24, 5, yl[4])
    c.hline(25, 26, 5, yl[3])
    c.set(27, 5, yl[0])

    c.hline(16, 20, 6, yl[4])
    c.hline(21, 24, 6, yl[3])
    c.hline(25, 26, 6, yl[2])
    c.set(19, 6, yl[5])
    c.set(17, 5, yl[4])
    c.set(27, 6, yl[0])

    # Band 3: Broad Green Band (y=7..8) + bottom green[0] outline at y=9
    c.hline(16, 21, 7, gr[5])
    c.hline(22, 24, 7, gr[4])
    c.hline(25, 26, 7, gr[3])
    c.set(27, 7, gr[0])

    c.hline(16, 20, 8, gr[4])
    c.hline(21, 24, 8, gr[3])
    c.hline(25, 26, 8, gr[2])
    c.set(17, 8, gr[5])
    c.set(21, 7, gr[4])
    c.set(27, 8, gr[0])

    c.hline(16, 26, 9, gr[0])

    return c.img


def draw_paired_sandalwood_drums():
    c = PixelCanvas(32, 32)
    rd = P["red"]
    ch = P["cha"]
    cr = P["cream"]
    yl = P["yellow"]
    ku = P["kuro"]
    ink = P["ink"]

    # 1. Opaque contact shadow under the low red sled base
    c.hline(3, 28, 29, ku[0])
    c.set(2, 29, ink[0])
    c.set(29, 29, ink[0])
    c.hline(5, 13, 30, ink[0])
    c.hline(18, 26, 30, ink[0])

    # 2. Low red sled base (shared by both drums)
    # Back sled runner upturned tips peeking behind deck
    c.set(2, 19, rd[0])
    c.set(2, 20, rd[4])
    c.set(1, 20, rd[0])
    c.set(3, 20, rd[3])
    c.set(29, 19, rd[0])
    c.set(29, 20, rd[2])
    c.set(30, 20, rd[0])
    c.set(28, 20, rd[2])

    # Sled upper deck platform (x=3..28, y=21..24)
    c.hline(3, 28, 20, rd[0])
    c.rect(3, 21, 28, 23, rd[3])
    c.hline(4, 15, 21, rd[4])
    c.hline(4, 10, 22, rd[4])
    c.rect(22, 21, 28, 23, rd[2])
    # Plank seams & shadows on deck
    c.hline(4, 27, 24, rd[0])
    c.vline(3, 21, 24, rd[0])
    c.vline(28, 21, 24, rd[0])
    c.vline(15, 21, 23, rd[1])
    c.vline(16, 21, 23, rd[2])

    # Under-sled recessed shadow gap & red vertical struts (y=25)
    c.hline(4, 27, 25, ku[0])
    for sx in (6, 7, 15, 16, 24, 25):
        c.set(sx, 24, rd[2] if sx < 20 else rd[1])
        c.set(sx, 25, rd[3] if sx % 2 == 0 else rd[2])
    c.set(5, 25, rd[0])
    c.set(8, 25, rd[0])
    c.set(14, 25, rd[0])
    c.set(17, 25, rd[0])
    c.set(23, 25, rd[0])
    c.set(26, 25, rd[0])

    # Front sled runner beam (x=4..27, y=26..28) + curved upturned sled toes
    c.hline(4, 27, 26, rd[0])
    for sx in (6, 7, 15, 16, 24, 25):
        c.set(sx, 26, rd[4] if sx < 16 else rd[3])
    c.hline(4, 14, 27, rd[4])
    c.hline(15, 22, 27, rd[3])
    c.hline(23, 27, 27, rd[2])
    c.hline(3, 28, 28, rd[0])
    # Brass corner pins on runner struts
    c.set(7, 27, yl[4])
    c.set(15, 27, yl[4])
    c.set(24, 27, yl[3])

    # Left upturned sled runner toe
    c.set(1, 22, rd[0])
    c.set(2, 22, rd[0])
    c.set(1, 23, rd[0])
    c.set(2, 23, rd[5])
    c.set(3, 23, rd[0])
    c.set(1, 24, rd[0])
    c.set(2, 24, rd[4])
    c.set(3, 24, rd[0])
    c.set(1, 25, rd[0])
    c.set(2, 25, rd[4])
    c.set(3, 25, rd[3])
    c.set(2, 26, rd[0])
    c.set(3, 26, rd[4])
    c.set(2, 27, rd[0])
    c.set(3, 27, rd[3])

    # Right upturned sled runner toe
    c.set(29, 22, rd[0])
    c.set(30, 22, rd[0])
    c.set(28, 23, rd[0])
    c.set(29, 23, rd[4])
    c.set(30, 23, rd[0])
    c.set(28, 24, rd[0])
    c.set(29, 24, rd[3])
    c.set(30, 24, rd[0])
    c.set(28, 25, rd[2])
    c.set(29, 25, rd[2])
    c.set(30, 25, rd[0])
    c.set(28, 26, rd[3])
    c.set(29, 26, rd[0])
    c.set(28, 27, rd[2])
    c.set(29, 27, rd[0])

    # 3. Left Drum: Upright sandalwood barrel drum with pale oval skin (x=3..15, y=3..23)
    # Recessed shadow cradle on sled deck
    c.hline(5, 13, 23, rd[1])
    barrel_spans = {
        8: (5, 13),
        9: (4, 14),
        10: (4, 14),
        11: (3, 15),
        12: (3, 15),
        13: (3, 15),
        14: (3, 15),
        15: (3, 15),
        16: (3, 15),
        17: (3, 15),
        18: (3, 15),
        19: (3, 15),
        20: (4, 14),
        21: (4, 14),
        22: (5, 13),
        23: (6, 12),
    }
    for y, (x0, x1) in barrel_spans.items():
        if y == 23:
            c.hline(x0, x1, y, ch[0])
            continue
        c.set(x0, y, ch[0])
        c.set(x1, y, ch[0])
        span = max(1, x1 - x0 - 2)
        for x in range(x0 + 1, x1):
            t = (x - (x0 + 1)) / span
            if t < 0.14:
                idx = 5
            elif t < 0.34:
                idx = 7 if 11 <= y <= 14 else 6
            elif t < 0.54:
                idx = 5
            elif t < 0.74:
                idx = 4
            elif t < 0.89:
                idx = 3
            else:
                idx = 2 if y < 19 else 1

            # Decorative carved equatorial sandalwood band & subtle vertical wood stave grain
            if y == 15:
                idx = min(7, idx + 1)
            elif y == 16:
                idx = max(1, idx - 1)
            elif x in (8, 11) and y in (12, 13, 18, 19):
                idx = max(1, idx - 1)

            if y == 22 and (x == x0 + 1 or x == x1 - 1):
                c.set(x, y, ch[0])
            else:
                c.set(x, y, ch[idx])

    # Drumhead iron/brass tacks along upright collar (y=10..11)
    for tx, ty in ((5, 10), (7, 11), (9, 11), (11, 11), (13, 10)):
        c.set(tx, ty, ku[1])
    c.set(7, 10, yl[4])
    c.set(9, 10, yl[3])

    # Small red chocks holding upright drum base
    c.set(4, 22, rd[4])
    c.set(4, 23, rd[2])
    c.set(14, 22, rd[3])
    c.set(14, 23, rd[1])

    # Pale oval skin on top of upright drum (y=3..9, x=4..14)
    c.hline(7, 11, 3, cr[0])
    c.hline(5, 6, 4, cr[0])
    c.hline(7, 10, 4, cr[6])
    c.set(11, 4, cr[5])
    c.hline(12, 13, 4, cr[0])

    c.set(4, 5, cr[0])
    c.hline(5, 9, 5, cr[6])
    c.hline(10, 12, 5, cr[5])
    c.set(13, 5, cr[4])
    c.set(14, 5, cr[0])

    c.set(4, 6, cr[0])
    c.hline(5, 7, 6, cr[6])
    c.hline(8, 11, 6, cr[5])
    c.hline(12, 13, 6, cr[4])
    c.set(14, 6, cr[0])

    c.set(4, 7, cr[0])
    c.hline(5, 9, 7, cr[5])
    c.hline(10, 12, 7, cr[4])
    c.set(13, 7, cr[3])
    c.set(14, 7, cr[0])

    c.hline(5, 6, 8, ch[0])
    c.hline(7, 9, 8, cr[4])
    c.hline(10, 11, 8, cr[3])
    c.hline(12, 13, 8, ch[0])
    c.hline(7, 11, 9, ch[0])

    # 4. Right Drum: Tilted forward to show its round end (x=16..29, y=6..23)
    # Build lofted 3D tilted barrel mask from back ellipse (cy=11.0) to front round face (cy=17.8)
    barrel_mask = [[False] * 32 for _ in range(32)]
    steps = 28
    for s in range(steps + 1):
        u = s / steps
        cy = 10.8 + u * 7.0
        bulge = 0.75 * math.sin(math.pi * u)
        rx = 5.1 + u * 0.6 + bulge
        ry = 4.6 + u * 0.8 + bulge * 0.5
        for y in range(5, 25):
            for x in range(16, 30):
                dx = (x - 22.5) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    barrel_mask[y][x] = True

    for y in range(5, 25):
        for x in range(16, 30):
            if not barrel_mask[y][x]:
                continue
            is_edge = (
                not barrel_mask[y - 1][x]
                or not barrel_mask[y + 1][x]
                or not barrel_mask[y][x - 1]
                or not barrel_mask[y][x + 1]
            )
            if is_edge:
                c.set(x, y, ch[0])
            else:
                nx = (x - 22.5) / 6.0
                ny = (y - 10.0) / 6.0
                light = -0.65 * nx - 0.45 * ny
                if light > 0.42:
                    idx = 7
                elif light > 0.20:
                    idx = 6
                elif light > -0.02:
                    idx = 5
                elif light > -0.24:
                    idx = 4
                elif light > -0.46:
                    idx = 3
                else:
                    idx = 2

                # Curved equatorial carved ridge across the tilted barrel top
                arch_y = 8 + int(round(0.18 * (x - 22.5) * (x - 22.5)))
                if y == arch_y:
                    idx = min(7, idx + 1)
                elif y == arch_y + 1:
                    idx = max(1, idx - 1)
                c.set(x, y, ch[idx])

    # Front round drumhead mask (centered at cx=22.5, cy=17.8, round 12x11 hoop, 10x9 pale round skin)
    hoop_mask = [[False] * 32 for _ in range(32)]
    skin_mask = [[False] * 32 for _ in range(32)]
    for y in range(11, 25):
        for x in range(16, 30):
            dxh = (x - 22.5) / 5.7
            dyh = (y - 17.8) / 5.5
            if dxh * dxh + dyh * dyh <= 1.0:
                hoop_mask[y][x] = True
            dxs = (x - 22.5) / 4.6
            dys = (y - 17.8) / 4.4
            if dxs * dxs + dys * dys <= 1.0:
                skin_mask[y][x] = True

    # Tack studs along the tilted barrel collar just above the round front hoop
    for tx, ty in ((18, 13), (20, 11), (22, 11), (25, 11), (27, 13)):
        if barrel_mask[ty][tx]:
            c.set(tx, ty, ku[1])
    c.set(21, 11, yl[4])

    for y in range(11, 25):
        for x in range(16, 30):
            if not hoop_mask[y][x]:
                continue
            if not skin_mask[y][x]:
                is_outer = (
                    not hoop_mask[y - 1][x]
                    or not hoop_mask[y + 1][x]
                    or not hoop_mask[y][x - 1]
                    or not hoop_mask[y][x + 1]
                )
                if is_outer:
                    c.set(x, y, ch[0])
                else:
                    # Inner rim bevel between sandalwood hoop and pale round skin
                    if x < 22 and y < 18:
                        c.set(x, y, cr[0])
                    elif x < 23:
                        c.set(x, y, ch[5])
                    else:
                        c.set(x, y, ch[2])
            else:
                d2 = ((x - 22.5) ** 2) + ((y - 17.8) ** 2)
                nx = (x - 22.5) / 4.5
                ny = (y - 17.8) / 4.4
                shade = -0.6 * nx - 0.6 * ny
                if 2.2 <= d2 <= 5.2 and (x + y) % 2 == 0:
                    # Subtle central strike ring texture on round drumhead
                    c.set(x, y, cr[4])
                elif shade > 0.32:
                    c.set(x, y, cr[6])
                elif shade > -0.15:
                    c.set(x, y, cr[5])
                elif shade > -0.52:
                    c.set(x, y, cr[4])
                else:
                    c.set(x, y, cr[3])

    # Red sled cradle chocks propping the tilted round drum on both lower flanks
    c.set(17, 22, rd[4])
    c.set(17, 23, rd[3])
    c.set(18, 23, rd[2])
    c.set(28, 22, rd[3])
    c.set(28, 23, rd[2])
    c.set(27, 23, rd[1])

    return c.img


def draw_bamboo_scoop_fountain():
    c = PixelCanvas(32, 32)
    cn = P["concrete"]
    gl = P["glass"]
    wh = P["white"]
    fl = P["foliage"]
    st = P["straw"]
    ms = P["moss"]
    ku = P["kuro"]
    ink = P["ink"]

    # 1. Soft opaque contact shadow under the square stone basin
    c.hline(4, 27, 29, ku[0])
    c.set(3, 29, ink[0])
    c.set(28, 29, ink[0])
    c.hline(6, 25, 30, ink[0])

    # 2. Square stone basin in strict 3/4 top-down perspective (x=3..28, y=7..28)
    # Outer silhouette outline in concrete[0] with 1px chamfered corners
    c.hline(4, 27, 7, cn[0])
    c.vline(3, 8, 27, cn[0])
    c.vline(28, 8, 27, cn[0])
    c.hline(4, 27, 28, cn[0])

    # Front vertical carved stone face (y=18..27, x=4..27)
    for y in range(18, 28):
        for x in range(4, 28):
            if y == 18:
                col = cn[4] if x < 16 else cn[3]
                if 15 <= x <= 20:
                    col = cn[2]  # damp stone under water splash zone
            elif y == 26:
                col = cn[1]  # recessed plinth groove
            elif y == 27:
                col = cn[3] if x < 15 else (cn[2] if x < 23 else cn[1])
            else:
                if x < 11:
                    col = cn[4]
                elif x < 20:
                    col = cn[3]
                elif x < 25:
                    col = cn[2]
                else:
                    col = cn[1]
            c.set(x, y, col)

    # Dressed stone block seams, chisel highlights, and damp lower-left temple moss
    c.hline(4, 27, 22, cn[1])
    c.hline(5, 16, 23, cn[4])
    c.vline(14, 19, 22, cn[2])
    c.vline(15, 19, 21, cn[4])
    c.vline(20, 23, 25, cn[1])
    c.rect(4, 19, 7, 20, cn[5])
    c.hline(5, 8, 23, cn[5])
    c.vline(17, 19, 21, cn[2])

    # Moss cluster on lower-left stone plinth (outlined on exterior edge with moss[0])
    moss_pts = [
        (3, 25, ms[0]), (3, 26, ms[0]), (3, 27, ms[0]),
        (4, 28, ms[0]), (5, 28, ms[0]), (6, 28, ms[0]), (7, 28, ms[0]),
        (4, 24, ms[2]), (5, 24, ms[3]),
        (4, 25, ms[4]), (5, 25, ms[3]), (6, 25, ms[2]),
        (4, 26, ms[3]), (5, 26, ms[4]), (6, 26, ms[2]), (7, 26, ms[1]),
        (4, 27, ms[2]), (5, 27, ms[3]), (6, 27, ms[2]), (7, 27, ms[1]), (8, 27, ms[1]),
    ]
    for mx, my, mcol in moss_pts:
        c.set(mx, my, mcol)

    # Top plane of square stone basin (y=8..17, x=4..27)
    for y in range(8, 17):
        for x in range(4, 28):
            if x + y < 22:
                c.set(x, y, cn[5])
            elif x < 23:
                c.set(x, y, cn[4])
            else:
                c.set(x, y, cn[3])
    # Specular stone highlights on top-left rim & wet front inner lip
    c.hline(4, 13, 8, cn[6])
    c.vline(4, 8, 13, cn[6])
    c.hline(14, 21, 16, cn[6])
    # Crisp front top bevel crease separating top plane (y=7..17) from front face (y=18..28)
    c.hline(4, 15, 17, cn[3])
    c.hline(16, 27, 17, cn[2])

    # Interior basin hollow & clear water pool (x=7..24, y=9..15)
    c.vline(6, 9, 15, cn[2])
    c.vline(25, 9, 15, cn[3])
    c.hline(7, 24, 9, cn[1])
    c.hline(7, 24, 10, cn[0])

    # Clear water filling the square basin (visible front half y=12..15)
    c.hline(7, 11, 11, gl[1])
    c.hline(12, 24, 11, gl[2])
    c.hline(7, 24, 12, gl[3])
    c.set(7, 12, gl[2])
    c.set(24, 12, gl[2])

    for y in (13, 14, 15):
        c.hline(7, 24, y, gl[4])
        c.set(7, y, gl[3])
        c.set(8, y, gl[3])
        c.set(23, y, gl[3])
        c.set(24, y, gl[3])
    c.rect(12, 13, 21, 15, gl[5])
    c.hline(9, 13, 15, gl[5])

    # Contact shadows cast by diagonal bamboo onto left/back & right stone rims
    c.hline(4, 9, 9, cn[1])
    c.hline(25, 27, 12, cn[2])
    c.hline(25, 27, 13, cn[1])

    # 3. Giant hollow bamboo scoop resting diagonally across the basin (x=1..26, y=1..12)
    # Section A: Thick hollow cylindrical bamboo culm with joint nodes (x=1..13)
    for x in range(1, 14):
        cy = 4.1 + 0.27 * (x - 1)
        y0 = int(round(cy - 3.0))
        y1 = int(round(cy + 3.0))

        if x == 1:
            c.vline(1, y0 + 1, y1 - 1, fl[0])
            continue
        if x == 2:
            c.set(2, y0, fl[0])
            c.set(2, y1, fl[0])
            c.set(2, y0 + 1, st[4])
            c.set(2, y1 - 1, st[3])
            for yy in range(y0 + 2, y1 - 1):
                c.set(2, yy, fl[0] if yy == y0 + 2 else st[0])
            continue

        c.set(x, y0, fl[0])
        c.set(x, y1, fl[0])
        for yy in range(y0 + 1, y1):
            rel = yy - y0
            if rel == 1:
                col = fl[6] if x < 11 else fl[5]
            elif rel == 2:
                col = fl[5]
            elif rel == 3:
                col = fl[4]
            elif rel == 4:
                col = fl[3]
            else:
                col = fl[2] if rel == 5 else fl[1]

            # Transverse bamboo node rings at two joints along the culm
            skew_x = x + int((rel - 1) * 0.35)
            if skew_x in (7, 13):
                col = st[4] if rel <= 2 else (fl[5] if rel <= 4 else st[2])
            elif skew_x in (8, 14):
                col = fl[2] if rel <= 3 else fl[1]

            c.set(x, yy, col)

        if x == 3:
            c.set(3, y0 + 1, st[5])
            c.set(3, y0 + 2, st[4])

    # Section B: Hollowed-out giant bamboo scoop trough & cut lip (x=14..26)
    for x in range(14, 27):
        cy = 4.1 + 0.27 * (x - 1)
        y0 = int(round(cy - 2.5))
        y1 = int(round(cy + 3.0))
        if x >= 24:
            y0 += 1
        if x == 26:
            c.vline(26, y0 + 1, y1 - 1, fl[0])
            continue

        c.set(x, y0, fl[0])

        if x == 25:
            # Rounded scoop nose resting on the right stone rim
            c.set(25, y0 + 1, st[4])
            for yy in range(y0 + 2, y1):
                c.set(25, yy, fl[3] if yy < y1 - 1 else fl[2])
            c.set(25, y1, fl[0])
            continue

        # Upper cut bamboo wall & concave pale straw interior of scoop
        c.set(x, y0 + 1, st[5] if x < 21 else st[4])
        if y0 + 2 < y1:
            c.set(x, y0 + 2, st[3] if x % 2 == 0 else st[2])

        # Flowing clear water channel inside the hollow scoop
        for yy in range(y0 + 3, y1):
            if yy == y0 + 3:
                c.set(x, yy, gl[6] if 15 <= x <= 20 else gl[5])
            else:
                c.set(x, yy, gl[4] if x > 20 else gl[5])

        # Lower front cut lip & green bamboo belly supporting the scoop
        if 16 <= x <= 20:
            # Lowered cut lip where clear water brims over
            c.set(x, y1, gl[5])
        else:
            c.set(x, y1 - 1, st[4] if x < 16 else st[3])
            c.set(x, y1, fl[2])
            c.set(x, y1 + 1, fl[0])

    # Transition bevel where full cylinder opens into the hollow scoop (x=14..15)
    c.set(14, 6, st[5])
    c.set(14, 7, st[4])
    c.set(14, 8, st[3])
    c.set(15, 10, st[4])
    c.set(21, 11, st[4])

    # 4. Clear water spilling from the scoop's cut lip into the visible front half (x=16..20, y=10..15)
    # Cresting over the cut lip (y=10..11)
    c.set(16, 10, wh[6])
    c.set(17, 10, gl[6])
    c.set(18, 10, gl[6])
    c.set(19, 10, gl[5])
    c.set(20, 10, gl[4])

    c.set(16, 11, wh[6])
    c.set(17, 11, gl[6])
    c.set(18, 11, gl[5])
    c.set(19, 11, gl[5])
    c.set(20, 11, gl[4])

    # Falling clear water cascade into the front half of the basin (y=12..13)
    for wy in (12, 13):
        c.set(16, wy, wh[6] if wy == 12 else gl[6])
        c.set(17, wy, gl[6])
        c.set(18, wy, gl[5] if wy == 12 else gl[6])
        c.set(19, wy, gl[4])
        c.set(20, wy, gl[3])

    # Impact splash foam & bright concentric ripples across the visible front half (y=13..15)
    c.set(15, 14, gl[6])
    c.set(16, 14, wh[6])
    c.set(17, 14, gl[6])
    c.set(18, 14, wh[6])
    c.set(19, 14, gl[6])
    c.set(20, 14, gl[6])

    # Concentric ripple arcs spreading across the open front basin water
    c.set(12, 14, gl[6])
    c.set(13, 13, gl[5])
    c.set(13, 15, gl[6])
    c.set(14, 15, gl[5])
    c.set(16, 15, gl[6])
    c.set(17, 15, wh[6])
    c.set(18, 15, gl[6])
    c.set(19, 15, gl[6])
    c.set(21, 15, gl[6])
    c.set(22, 14, gl[6])
    c.set(10, 14, gl[5])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rainbow-rice-cake", (32, 16), draw_rainbow_rice_cake()),
        ("fa-temple-paired-sandalwood-drums", (32, 32), draw_paired_sandalwood_drums()),
        ("fa-temple-bamboo-scoop-fountain", (32, 32), draw_bamboo_scoop_fountain()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()