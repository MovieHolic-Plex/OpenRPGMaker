import math
import os
import pathlib
import random
import sys
from PIL import Image

PALETTE = {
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGBS: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols
}


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()

    def set_px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            raise ValueError(f"Pixel ({x}, {y}) out of bounds for {self.w}x{self.h}")
        self.pix[x, y] = color

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set_px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set_px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set_px(x, y, color)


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
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_sewing_machine() -> Image.Image:
    """
    fa-dwarven-gear-treadle-sewing-machine: 48x32 px.
    A black C-shaped sewing machine sits on a thick oak slab,
    with a bronze handwheel above the right edge and a broad toothed treadle between the legs.
    """
    c = PixelCanvas(48, 32)
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]
    steel = RAMPS["steel"]
    cha = RAMPS["cha"]
    kuro = RAMPS["kuro"]
    bronze = RAMPS["yellow"]
    cream = RAMPS["cream"]
    dwood = RAMPS["darkwood"]

    # 1. Ground contact shadow (opaque dark ramp tones)
    c.hline(5, 42, 29, pave[0])
    c.hline(4, 43, 30, pave[0])
    c.hline(5, 12, 30, ink[0])
    c.hline(15, 32, 30, ink[0])
    c.hline(35, 42, 30, ink[0])
    c.hline(5, 11, 31, pave[0])
    c.hline(36, 42, 31, pave[0])

    # 2. Rear support posts & under-table drive gear/belt
    # Left rear iron strut
    c.rect(9, 21, 11, 26, steel[1])
    c.vline(9, 21, 26, steel[0])
    c.vline(11, 21, 26, steel[0])
    # Right rear iron strut
    c.rect(36, 21, 38, 26, steel[1])
    c.vline(36, 21, 26, steel[0])
    c.vline(38, 21, 26, steel[0])

    # Under-table dwarven bronze drive gear (x=31..35, y=21..27)
    c.rect(32, 22, 35, 26, bronze[2])
    c.hline(32, 35, 21, bronze[0])
    c.hline(32, 35, 27, bronze[0])
    c.vline(31, 22, 26, bronze[0])
    c.vline(35, 22, 26, bronze[0])
    c.set_px(32, 23, bronze[4])
    c.set_px(33, 22, bronze[3])
    c.set_px(33, 24, bronze[0])  # gear hub
    c.set_px(34, 25, bronze[1])
    # Gear teeth peeking out on left/bottom
    c.set_px(30, 23, bronze[0])
    c.set_px(31, 23, bronze[3])
    c.set_px(30, 25, bronze[0])
    c.set_px(31, 25, bronze[2])
    c.set_px(33, 28, bronze[0])
    c.set_px(33, 27, bronze[2])
    # Lower leather belt segment rising toward belt slot
    c.vline(35, 21, 23, dwood[1])
    c.vline(36, 21, 23, dwood[0])

    # Horizontal treadle axle bar connecting the legs
    c.hline(10, 36, 25, steel[3])
    c.hline(10, 36, 26, steel[0])

    # 3. Broad toothed treadle between the legs (x=13..31, y=22..29)
    # Rear gear-teeth edge at y=22
    for tx in (15, 18, 21, 24, 27, 30):
        c.set_px(tx, 22, steel[0])
        c.set_px(tx + 1, 22, steel[0])
    # Tilted 3/4 top plane of treadle (y=23..26)
    c.rect(14, 23, 31, 26, steel[3])
    c.vline(13, 23, 27, steel[0])
    c.vline(32, 23, 27, steel[0])
    c.hline(14, 23, 23, steel[4])
    c.hline(24, 31, 23, steel[3])
    c.hline(14, 20, 24, steel[4])
    c.set_px(14, 23, steel[5])
    c.set_px(15, 23, steel[5])
    # Pierced dwarven treadle slots on top plane
    for sx in (15, 19, 23, 27):
        c.rect(sx, 24, sx + 2, 25, steel[0])
        c.set_px(sx + 1, 24, steel[1])
        if sx + 3 <= 31:
            c.set_px(sx + 3, 24, steel[5])
    # Prominent broad toothed front edge (y=27..29)
    c.hline(14, 31, 27, steel[1])
    c.hline(14, 31, 28, steel[0])
    for tx in (14, 18, 22, 26, 30):
        # 2px wide protruding gear-tooth along front of treadle
        c.set_px(tx, 27, steel[5] if tx < 24 else steel[4])
        c.set_px(tx + 1, 27, steel[4] if tx < 24 else steel[3])
        c.set_px(tx, 28, steel[3] if tx < 24 else steel[2])
        c.set_px(tx + 1, 28, steel[2])
        c.set_px(tx, 29, steel[0])
        c.set_px(tx + 1, 29, steel[0])
        if tx > 14:
            c.set_px(tx - 1, 28, steel[0])

    # Pitman crank link on right of treadle
    c.set_px(32, 25, bronze[3])
    c.set_px(32, 26, bronze[0])

    # 4. Heavy front dwarven cast-iron legs
    # Left front leg (x=4..11, y=21..30)
    c.rect(6, 21, 9, 28, steel[3])
    c.vline(5, 21, 28, steel[0])
    c.vline(10, 21, 28, steel[0])
    c.vline(6, 22, 27, steel[5])
    c.vline(7, 22, 27, steel[4])
    c.vline(9, 21, 28, steel[2])
    c.hline(6, 9, 21, steel[1])  # under-slab shadow
    # Decorative knee rib
    c.hline(5, 10, 24, steel[0])
    c.hline(6, 8, 25, steel[5])
    c.set_px(9, 25, steel[3])
    # Flanged left iron foot
    c.hline(5, 10, 28, steel[5])
    c.set_px(4, 28, steel[0])
    c.set_px(11, 28, steel[0])
    c.hline(5, 8, 29, steel[3])
    c.hline(9, 10, 29, steel[2])
    c.set_px(4, 29, steel[0])
    c.set_px(11, 29, steel[0])
    c.hline(4, 11, 30, steel[0])

    # Right front leg (x=36..43, y=21..30)
    c.rect(38, 21, 41, 28, steel[2])
    c.vline(37, 21, 28, steel[0])
    c.vline(42, 21, 28, steel[0])
    c.vline(38, 22, 27, steel[4])
    c.vline(39, 22, 27, steel[3])
    c.vline(41, 21, 28, steel[1])
    c.hline(38, 41, 21, steel[1])
    # Decorative knee rib
    c.hline(37, 42, 24, steel[0])
    c.hline(38, 40, 25, steel[4])
    c.set_px(41, 25, steel[2])
    # Flanged right iron foot
    c.hline(37, 40, 28, steel[4])
    c.hline(41, 42, 28, steel[3])
    c.set_px(36, 28, steel[0])
    c.set_px(43, 28, steel[0])
    c.hline(37, 40, 29, steel[2])
    c.hline(41, 42, 29, steel[1])
    c.set_px(36, 29, steel[0])
    c.set_px(43, 29, steel[0])
    c.hline(36, 43, 30, steel[0])

    # 5. Thick oak slab (x=2..45, y=10..21)
    # 3/4 Top plane (y=10..16)
    c.hline(4, 43, 10, cha[0])
    c.set_px(3, 11, cha[0])
    c.set_px(44, 11, cha[0])
    c.hline(4, 28, 11, cha[6])
    c.hline(29, 43, 11, cha[5])
    for y in range(12, 17):
        c.set_px(2, y, cha[0])
        c.set_px(45, y, cha[0])
        for x in range(3, 45):
            if x < 18 and y < 15:
                c.set_px(x, y, cha[6])
            elif x < 34:
                c.set_px(x, y, cha[5])
            else:
                c.set_px(x, y, cha[4])
    # Left top-edge light catch & oak plank grain
    c.vline(3, 12, 16, cha[7])
    c.hline(4, 16, 12, cha[7])
    c.hline(4, 43, 14, cha[4])  # plank joint seam
    c.hline(6, 10, 13, cha[5])
    c.hline(20, 26, 12, cha[5])
    c.hline(40, 43, 15, cha[3])
    # Contact shadow of machine bed on oak top
    c.hline(12, 37, 16, cha[3])
    c.vline(37, 13, 16, cha[3])

    # Belt pass-through slot on right side of oak slab
    c.rect(38, 13, 40, 15, cha[0])
    c.set_px(39, 13, cha[1])

    # Front-top chamfer highlight of thick oak slab (y=17)
    c.set_px(2, 17, cha[0])
    c.hline(3, 22, 17, cha[7])
    c.hline(23, 37, 17, cha[6])
    c.hline(38, 44, 17, cha[5])
    c.set_px(45, 17, cha[0])

    # Thick oak front face (y=18..21)
    for y in range(18, 21):
        c.set_px(2, y, cha[0])
        c.set_px(45, y, cha[0])
        for x in range(3, 45):
            if y == 20:
                c.set_px(x, y, cha[2] if x < 30 else cha[1])
            elif x < 16:
                c.set_px(x, y, cha[4])
            elif x < 34:
                c.set_px(x, y, cha[3])
            else:
                c.set_px(x, y, cha[2])
    # End-grain knots, vertical grain divisions, and dwarven bolt plates on oak front
    for gx in (11, 23, 35):
        c.vline(gx, 18, 20, cha[2])
        c.set_px(gx + 1, 18, cha[5])
    c.hline(5, 8, 19, cha[5])
    c.hline(15, 19, 18, cha[5])
    c.hline(26, 31, 19, cha[4])
    # Recessed bronze bolt heads over the legs
    c.rect(7, 18, 8, 19, bronze[0])
    c.set_px(7, 18, bronze[4])
    c.set_px(8, 19, bronze[2])
    c.rect(39, 18, 40, 19, bronze[0])
    c.set_px(39, 18, bronze[3])
    c.set_px(40, 19, bronze[1])
    # Bottom outline of thick oak slab
    c.hline(3, 44, 21, cha[0])

    # 6. Black C-shaped sewing machine (kuro ramp)
    # Machine flat bed inset on oak slab (x=11..36, y=12..16)
    c.hline(12, 35, 12, kuro[0])
    c.rect(12, 13, 35, 15, kuro[2])
    c.hline(12, 28, 13, kuro[4])
    c.hline(12, 27, 14, kuro[3])
    c.vline(11, 13, 15, kuro[0])
    c.vline(36, 13, 15, kuro[0])
    c.hline(12, 35, 16, kuro[0])
    # Polished steel throat plate & slide plate on left of bed
    c.rect(13, 13, 19, 15, steel[4])
    c.hline(13, 18, 13, steel[6])
    c.vline(13, 13, 15, steel[5])
    c.vline(19, 13, 15, steel[2])
    c.set_px(16, 14, steel[0])  # needle hole
    c.set_px(17, 14, steel[2])  # feed dog

    # Right vertical pillar of the C-frame (x=28..36, y=2..14)
    c.rect(29, 2, 35, 14, kuro[2])
    c.vline(28, 7, 12, kuro[0])  # inner C-throat back outline
    c.vline(36, 2, 14, kuro[0])  # right outer outline
    c.vline(29, 5, 13, kuro[4])
    c.vline(30, 5, 13, kuro[3])
    c.vline(34, 5, 14, kuro[1])
    c.vline(35, 3, 14, kuro[1])
    # Inner curve fillets of the C-shape
    c.set_px(27, 7, kuro[0])
    c.set_px(28, 7, kuro[2])
    c.set_px(27, 12, kuro[0])
    c.set_px(28, 12, kuro[3])
    # Dwarven bronze gear emblem on pillar front
    c.rect(31, 8, 33, 10, bronze[2])
    c.set_px(31, 8, bronze[4])
    c.set_px(32, 9, bronze[0])
    c.set_px(33, 10, bronze[1])

    # Upper overhanging horizontal arm of the C-shape (x=13..36, y=1..7)
    c.hline(14, 35, 1, kuro[0])
    # Visible 3/4 top plane of upper C-arm (y=2..4)
    c.hline(14, 32, 2, kuro[4])
    c.hline(33, 35, 2, kuro[3])
    c.hline(14, 30, 3, kuro[5])
    c.hline(16, 26, 3, kuro[6])  # bright top enamel sheen
    c.hline(31, 35, 3, kuro[4])
    c.hline(14, 31, 4, kuro[3])
    c.hline(32, 35, 4, kuro[2])
    # Front face of upper C-arm (y=5..6)
    c.hline(14, 34, 5, kuro[2])
    c.hline(14, 34, 6, kuro[1])
    # Subtle bronze filigree dots along C-arm front
    for fx in (20, 23, 26):
        c.set_px(fx, 5, bronze[4])
        c.set_px(fx + 1, 5, bronze[2])
    # Bottom outline of upper C-arm forming top of open C-throat (x=19..27, y=7)
    c.hline(19, 27, 7, kuro[0])

    # Small cream thread spool on pin atop right arm (x=31..33, y=0..1)
    c.hline(31, 33, 0, cream[0])
    c.set_px(31, 1, cream[0])
    c.set_px(32, 1, cream[6])
    c.set_px(33, 1, cream[0])

    # Left needle head of the C-shape (x=13..18, y=2..10)
    c.vline(13, 2, 9, kuro[0])
    c.vline(18, 7, 9, kuro[0])
    c.rect(14, 2, 17, 9, kuro[2])
    c.rect(14, 2, 16, 3, kuro[6])  # top-left head highlight
    c.hline(14, 17, 4, kuro[4])
    c.vline(14, 5, 9, kuro[4])
    c.vline(15, 5, 9, kuro[3])
    c.vline(17, 5, 9, kuro[1])
    c.hline(14, 17, 10, kuro[0])
    # Bronze thread tension dial on front of needle head
    c.set_px(15, 7, bronze[4])
    c.set_px(16, 7, bronze[2])
    # Steel take-up lever peeking at top-left & needle/presser foot below
    c.set_px(15, 0, steel[0])
    c.set_px(16, 0, steel[0])
    c.set_px(15, 1, steel[6])
    # Needle bar & presser foot reaching down to throat plate (y=11..14)
    c.vline(15, 11, 13, steel[0])
    c.vline(16, 11, 14, steel[6])
    c.vline(17, 11, 13, steel[2])
    c.set_px(15, 14, steel[5])
    c.set_px(17, 14, steel[4])

    # 7. Bronze handwheel above the right edge (x=36..43, y=2..11)
    # Drive belt dropping from behind handwheel into oak slab slot (x=38..39, y=10..14)
    c.vline(38, 10, 14, dwood[2])
    c.vline(39, 10, 14, dwood[0])
    # Axle collar joining right pillar to handwheel
    c.set_px(36, 5, bronze[0])
    c.set_px(36, 6, bronze[3])
    c.set_px(36, 7, bronze[2])
    c.set_px(36, 8, bronze[0])
    # 3D 3/4 oval bronze handwheel (x=37..41, y=2..11)
    c.hline(38, 40, 2, bronze[0])
    c.hline(38, 40, 11, bronze[0])
    c.vline(37, 3, 10, bronze[0])
    c.vline(41, 3, 10, bronze[0])
    # Lit upper bronze rim with geared notches
    c.set_px(38, 3, bronze[5])
    c.set_px(39, 3, bronze[4])
    c.set_px(40, 3, bronze[5])
    c.set_px(38, 4, bronze[4])
    c.set_px(39, 4, bronze[3])
    c.set_px(40, 4, bronze[3])
    # Middle spokes & recessed wheel web
    c.set_px(38, 5, bronze[4])
    c.set_px(39, 5, bronze[1])
    c.set_px(40, 5, bronze[2])
    c.set_px(38, 8, bronze[3])
    c.set_px(39, 8, bronze[1])
    c.set_px(40, 8, bronze[2])
    # Lower shaded bronze rim
    c.set_px(38, 9, bronze[3])
    c.set_px(39, 9, bronze[2])
    c.set_px(40, 9, bronze[1])
    c.set_px(38, 10, bronze[2])
    c.set_px(39, 10, bronze[1])
    c.set_px(40, 10, bronze[1])
    # Central protruding bronze hub & crank handle (y=6..7, x=38..43)
    c.set_px(38, 6, bronze[5])
    c.set_px(39, 6, bronze[4])
    c.set_px(40, 6, bronze[4])
    c.set_px(38, 7, bronze[3])
    c.set_px(39, 7, bronze[3])
    c.set_px(40, 7, bronze[2])
    c.set_px(41, 6, bronze[4])
    c.set_px(41, 7, bronze[2])
    c.set_px(42, 5, bronze[0])
    c.set_px(42, 6, bronze[5])
    c.set_px(42, 7, bronze[2])
    c.set_px(42, 8, bronze[0])
    c.set_px(43, 6, bronze[0])
    c.set_px(43, 7, bronze[0])

    return c.img


def draw_mallet_duffel() -> Image.Image:
    """
    fa-dwarven-mallet-duffel: 32x16 px.
    A barrel-shaped russet leather holdall lies on two flat iron feet,
    with squared end caps, a thick loop handle on top and a wide buckle across the front.
    """
    c = PixelCanvas(32, 16)
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]
    steel = RAMPS["steel"]
    aka = RAMPS["aka"]      # russet leather barrel
    wood = RAMPS["wood"]    # heavy dark leather end-cap rims, straps & thick handle
    brass = RAMPS["yellow"]  # wide front buckle

    # 1. Ground contact shadow (y=14..15)
    c.hline(3, 28, 14, pave[0])
    c.hline(10, 21, 14, ink[0])
    c.hline(3, 11, 15, pave[0])
    c.hline(20, 28, 15, pave[0])
    c.hline(11, 20, 15, pave[0])

    # 2. Barrel-shaped russet leather body (x=7..24, y=3..13)
    # Swollen barrel top outline at y=3 (1px higher than the squared end caps at y=4)
    c.hline(8, 23, 3, aka[0])
    c.set_px(7, 4, aka[0])
    c.set_px(24, 4, aka[0])

    # 3/4 Top plane of russet barrel (y=4..7)
    c.hline(8, 18, 4, aka[5])
    c.hline(19, 23, 4, aka[4])
    c.hline(7, 17, 5, aka[6])
    c.hline(9, 12, 5, aka[7])  # top-left russet leather sheen
    c.hline(18, 24, 5, aka[5])
    c.hline(7, 18, 6, aka[5])
    c.hline(19, 24, 6, aka[4])
    c.hline(7, 16, 7, aka[5])
    c.hline(17, 24, aka[4][0] if False else 7, aka[4])

    # Curved front face of russet barrel (y=8..13)
    c.hline(7, 16, 8, aka[4])
    c.hline(17, 24, 8, aka[3])
    c.hline(7, 15, 9, aka[4])
    c.hline(16, 24, 9, aka[3])
    c.hline(7, 15, 10, aka[3])
    c.hline(16, 24, 10, aka[2])
    c.hline(7, 16, 11, aka[2])
    c.hline(17, 24, 11, aka[1])
    c.hline(7, 24, 12, aka[1])
    c.hline(7, 11, 12, aka[2])
    c.hline(7, 24, 13, aka[0])

    # Subtle curved leather grain & vertical barrel-stave stitch lines
    for sy in (5, 7, 11):
        c.set_px(9, sy, aka[3] if sy > 7 else aka[4])
        c.set_px(22, sy, aka[2] if sy > 7 else aka[3])

    # 3. Squared end caps (boxy mallet-head end caps: left x=2..6, right x=25..29, y=4..13)
    # Left squared end cap
    c.hline(2, 6, 4, wood[0])
    c.hline(2, 6, 13, wood[0])
    c.vline(2, 4, 13, wood[0])
    c.vline(6, 4, 12, wood[1])  # heavy squared cuff seam against barrel
    # Flat 3/4 top plane of left squared cap (y=5..6)
    c.rect(3, 5, 5, 6, wood[5])
    c.set_px(3, 5, wood[6])
    # Crisp 90-degree horizontal square corner ridge at y=7
    c.hline(3, 6, 7, wood[6])
    # Flat vertical front face of left squared cap (y=8..12)
    c.rect(3, 8, 5, 10, wood[4])
    c.rect(3, 11, 5, 12, wood[3])
    c.set_px(4, 9, aka[4])   # inset russet leather panel center
    c.set_px(4, 10, aka[3])
    c.set_px(3, 8, steel[5])  # iron corner stud

    # Right squared end cap
    c.hline(25, 29, 4, wood[0])
    c.hline(25, 29, 13, wood[0])
    c.vline(29, 4, 13, wood[0])
    c.vline(25, 4, 12, wood[1])  # heavy squared cuff seam against barrel
    # Flat 3/4 top plane of right squared cap (y=5..6)
    c.rect(26, 5, 28, 6, wood[4])
    # Crisp 90-degree horizontal square corner ridge at y=7
    c.hline(25, 28, 7, wood[5])
    # Flat vertical front face of right squared cap (y=8..12)
    c.rect(26, 8, 28, 9, wood[3])
    c.rect(26, 10, 28, 12, wood[2])
    c.set_px(27, 9, aka[3])   # inset russet leather panel center
    c.set_px(27, 10, aka[2])
    c.set_px(28, 8, steel[4])  # iron corner stud

    # 4. Two flat iron feet underneath (left x=4..10, right x=21..27, y=13..15)
    # Left flat iron skid foot
    c.set_px(4, 13, steel[0])
    c.hline(5, 8, 13, steel[5])  # protruding flat top lip of iron foot
    c.set_px(9, 13, steel[4])
    c.set_px(10, 13, steel[0])
    c.set_px(4, 14, steel[0])
    c.hline(5, 7, 14, steel[3])
    c.hline(8, 9, 14, steel[2])
    c.set_px(10, 14, steel[0])
    c.hline(4, 10, 15, steel[0])

    # Right flat iron skid foot
    c.set_px(21, 13, steel[0])
    c.hline(22, 24, 13, steel[4])  # protruding flat top lip of iron foot
    c.hline(25, 26, 13, steel[3])
    c.set_px(27, 13, steel[0])
    c.set_px(21, 14, steel[0])
    c.hline(22, 24, 14, steel[2])
    c.hline(25, 26, 14, steel[1])
    c.set_px(27, 14, steel[0])
    c.hline(21, 27, 15, steel[0])

    # 5. Horizontal leather cinch strap & wide buckle across the front
    # Front leather strap spanning x=7..24 at y=8..10
    c.hline(7, 24, 8, wood[1])
    c.hline(7, 12, 9, wood[4])
    c.hline(19, 24, 9, wood[3])
    c.hline(7, 24, 10, wood[0])

    # Wide brass/bronze buckle across the front (x=12..19, y=6..11 -> 8px wide!)
    c.hline(13, 18, 6, brass[0])
    c.hline(13, 18, 11, brass[0])
    c.vline(12, 7, 10, brass[0])
    c.vline(19, 7, 10, brass[0])
    # Top bright bar of wide buckle
    c.hline(13, 15, 7, brass[5])
    c.hline(16, 18, 7, brass[4])
    # Bottom shaded bar of wide buckle
    c.hline(13, 15, 10, brass[3])
    c.hline(16, 18, 10, brass[2])
    # Thick left & right vertical buckle frame bars
    c.vline(13, 8, 9, brass[4])
    c.vline(18, 8, 9, brass[3])
    # Dark strap interior & central metallic buckle tongue/prong
    c.vline(14, 8, 9, wood[1])
    c.set_px(15, 8, brass[5])
    c.set_px(15, 9, brass[4])
    c.set_px(16, 8, brass[3])
    c.set_px(16, 9, brass[2])
    c.vline(17, 8, 9, wood[0])

    # 6. Thick loop handle on top (x=10..21, y=0..5)
    # Clear 1px daylight gap at y=3 (x=13..18) stays transparent!
    c.hline(12, 19, 0, wood[0])
    c.set_px(11, 1, wood[0])
    c.hline(12, 16, 1, wood[6])  # thick lit top ply
    c.hline(17, 19, 1, wood[5])
    c.set_px(20, 1, wood[0])

    c.set_px(10, 2, wood[0])
    c.set_px(11, 2, wood[5])
    c.set_px(12, 2, wood[4])
    c.hline(13, 18, 2, wood[0])  # underside outline of handle arch above y=3 loop hole
    c.set_px(19, 2, wood[3])
    c.set_px(20, 2, wood[4])
    c.set_px(21, 2, wood[0])

    # Left & right handle pillars descending onto barrel top plane (y=3..5)
    c.set_px(10, 3, wood[0])
    c.set_px(11, 3, wood[5])
    c.set_px(12, 3, wood[0])

    c.set_px(19, 3, wood[0])
    c.set_px(20, 3, wood[3])
    c.set_px(21, 3, wood[0])

    # Anchor tabs & iron rivets on the 3/4 top plane (y=4..5)
    c.set_px(10, 4, wood[0])
    c.set_px(11, 4, steel[5])
    c.set_px(12, 4, wood[1])
    c.hline(10, 12, 5, wood[0])

    c.set_px(19, 4, wood[1])
    c.set_px(20, 4, steel[4])
    c.set_px(21, 4, wood[0])
    c.hline(19, 21, 5, wood[0])

    # Soft shadow cast by loop handle onto top plane of russet barrel
    c.hline(13, 18, 5, aka[4])

    return c.img


def draw_towel_spiral(c: PixelCanvas, x0: int, y0: int, mirror: bool = False) -> None:
    """
    Draws a 9x9 circular cream towel roll end with a continuous spiral crease.
    """
    cream = RAMPS["cream"]
    O = cream[0]
    S = cream[1]
    M = cream[2]
    C = cream[3]
    L = cream[4]
    B = cream[5]
    H = cream[6]
    _ = None

    # 9x9 pixel grid with continuous spiral from outer edge into center (4,4)
    grid = [
        [_, _, O, O, O, O, O, _, _],
        [_, O, H, H, H, B, B, O, _],
        [O, H, B, S, S, S, B, L, O],
        [O, H, S, H, H, B, S, L, O],
        [O, B, S, H, S, S, M, C, O],
        [O, B, S, B, B, L, L, C, O],
        [O, L, M, S, S, S, S, C, O],
        [_, O, L, C, C, C, M, O, _],
        [_, _, O, O, O, O, O, _, _],
    ]

    for dy in range(9):
        for dx in range(9):
            sx = (8 - dx) if mirror else dx
            col = grid[dy][sx]
            if col is not None:
                # Preserve top-left lighting even if spiral direction is mirrored
                if mirror:
                    if col == H and dx > 5:
                        col = B
                    elif col == C and dx < 3 and dy < 6:
                        col = B
                c.set_px(x0 + dx, y0 + dy, col)


def draw_slate_bath_caddy() -> Image.Image:
    """
    fa-dwarven-slate-bath-caddy: 32x32 px.
    Two thick slate side plates hold a stack of rolled cream towels above copper wheels,
    with an open front that exposes three large spiral roll ends.
    """
    c = PixelCanvas(32, 32)
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]
    slate = RAMPS["kawara"]
    cream = RAMPS["cream"]
    copper = RAMPS["orange"]

    # 1. Ground contact shadow (y=29..30)
    c.hline(2, 29, 29, pave[0])
    c.hline(2, 8, 30, ink[0])
    c.hline(9, 21, 30, pave[0])
    c.hline(22, 28, 30, ink[0])

    # 2. Rear copper wheels glimpsed in deep undercarriage shadow (y=26..28)
    c.rect(8, 26, 10, 28, copper[0])
    c.set_px(9, 27, copper[1])
    c.rect(20, 26, 22, 28, copper[0])
    c.set_px(21, 27, copper[1])

    # 3. Front copper wheels (left x=2..7, right x=23..28, y=25..30)
    # Left copper caster mount & thick 3D wheel
    c.hline(3, 6, 25, copper[3])
    c.set_px(2, 25, copper[0])
    c.set_px(7, 25, copper[0])
    c.hline(3, 6, 26, copper[0])
    c.hline(3, 6, 30, copper[0])
    c.vline(2, 27, 29, copper[0])
    c.vline(7, 27, 29, copper[0])
    # Wheel circular face (x=3..5) + 1px copper tire cylinder depth (x=6)
    c.set_px(3, 27, copper[5])
    c.set_px(4, 27, copper[4])
    c.set_px(5, 27, copper[3])
    c.set_px(6, 27, copper[1])
    c.set_px(3, 28, copper[4])
    c.set_px(4, 28, copper[0])  # central axle pin
    c.set_px(5, 28, copper[3])
    c.set_px(6, 28, copper[2])
    c.set_px(3, 29, copper[3])
    c.set_px(4, 29, copper[2])
    c.set_px(5, 29, copper[1])
    c.set_px(6, 29, copper[1])

    # Right copper caster mount & thick 3D wheel
    c.hline(24, 27, 25, copper[2])
    c.set_px(23, 25, copper[0])
    c.set_px(28, 25, copper[0])
    c.hline(24, 27, 26, copper[0])
    c.hline(24, 27, 30, copper[0])
    c.vline(23, 27, 29, copper[0])
    c.vline(28, 27, 29, copper[0])
    c.set_px(24, 27, copper[4])
    c.set_px(25, 27, copper[3])
    c.set_px(26, 27, copper[2])
    c.set_px(27, 27, copper[1])
    c.set_px(24, 28, copper[3])
    c.set_px(25, 28, copper[0])  # central axle pin
    c.set_px(26, 28, copper[2])
    c.set_px(27, 28, copper[1])
    c.set_px(24, 29, copper[2])
    c.set_px(25, 29, copper[1])
    c.set_px(26, 29, copper[1])
    c.set_px(27, 29, copper[1])

    # 4. Back slate tie-bar & dark interior caddy cavity + lower slate cradle shelf
    c.hline(6, 24, 4, slate[0])
    c.hline(6, 24, 5, slate[3])
    c.rect(7, 6, 23, 23, slate[0])  # dark shadow cavity behind stacked rolls
    c.rect(7, 6, 23, 9, slate[1])

    # Lower slate base tray holding the towels above the copper wheels (y=23..25)
    c.hline(6, 24, 23, slate[1])
    c.hline(6, 15, 24, slate[3])
    c.hline(16, 24, 24, slate[2])
    c.hline(9, 13, 24, slate[4])
    c.hline(2, 28, 25, slate[0])

    # 5. Two thick slate side plates (left x=1..6, right x=24..29, y=4..25)
    # Left thick slate side plate (6px wide!)
    c.hline(2, 6, 4, slate[0])
    c.vline(1, 5, 24, slate[0])
    c.vline(6, 5, 24, slate[0])
    # 3/4 Top plane of left thick slate plate (y=5..11)
    c.rect(2, 5, 5, 10, slate[5])
    c.vline(2, 5, 10, slate[6])
    c.hline(2, 4, 5, slate[6])
    # Slate cleavage texture on left top plane
    c.set_px(3, 7, slate[4])
    c.set_px(4, 8, slate[4])
    c.set_px(5, 8, slate[3])
    # Front-top chamfer edge of left slate plate (y=11)
    c.hline(2, 5, 11, slate[6])
    c.set_px(2, 11, slate[7])
    c.set_px(3, 11, slate[7])
    # Thick vertical front face of left slate plate (y=12..24)
    c.rect(2, 12, 5, 24, slate[3])
    c.vline(2, 12, 23, slate[4])
    c.vline(5, 12, 24, slate[2])
    # Carved dwarven groove & lower copper axle rivet on left slate face
    c.hline(2, 5, 16, slate[1])
    c.hline(2, 4, 17, slate[5])
    c.rect(3, 22, 4, 23, copper[0])
    c.set_px(3, 22, copper[4])
    c.set_px(4, 23, copper[2])

    # Right thick slate side plate (6px wide!)
    c.hline(24, 28, 4, slate[0])
    c.vline(24, 5, 24, slate[0])
    c.vline(29, 5, 24, slate[0])
    # 3/4 Top plane of right thick slate plate (y=5..11)
    c.rect(25, 5, 28, 10, slate[4])
    c.vline(25, 5, 10, slate[5])
    c.set_px(26, 8, slate[3])
    c.set_px(27, 9, slate[3])
    c.set_px(28, 9, slate[2])
    # Front-top chamfer edge of right slate plate (y=11)
    c.hline(25, 28, 11, slate[5])
    c.set_px(25, 11, slate[6])
    # Thick vertical front face of right slate plate (y=12..24)
    c.rect(25, 12, 28, 24, slate[2])
    c.vline(25, 12, 23, slate[3])
    c.vline(28, 12, 24, slate[1])
    # Carved dwarven groove & lower copper axle rivet on right slate face
    c.hline(25, 28, 16, slate[0])
    c.hline(25, 27, 17, slate[4])
    c.rect(26, 22, 27, 23, copper[0])
    c.set_px(26, 22, copper[3])
    c.set_px(27, 23, copper[1])

    # 6. Stack of three rolled cream towels in 3/4 top-down view
    # First: cylindrical 3/4 top bodies of the two lower rolls receding back (y=7..16)
    # Bottom-left towel cylinder body (x=7..12, y=7..16)
    c.hline(8, 11, 7, cream[0])
    c.set_px(7, 8, cream[0])
    for y in range(8, 17):
        c.set_px(7, y, cream[4] if y < 13 else cream[3])
        c.set_px(8, y, cream[5])
        c.set_px(9, y, cream[5])
        c.set_px(10, y, cream[4])
        c.set_px(11, y, cream[2])  # shadow next to upper towel
    c.hline(8, 10, 11, cream[4])  # subtle woven towel stripe

    # Bottom-right towel cylinder body (x=19..23, y=7..16)
    c.hline(19, 22, 7, cream[0])
    c.set_px(23, 8, cream[0])
    for y in range(8, 17):
        c.set_px(19, y, cream[2])  # shadow next to upper towel
        c.set_px(20, y, cream[4])
        c.set_px(21, y, cream[5] if y < 13 else cream[4])
        c.set_px(22, y, cream[4] if y < 13 else cream[3])
        c.set_px(23, y, cream[3] if y < 12 else cream[2])
    c.hline(20, 22, 11, cream[3])  # subtle woven towel stripe

    # Front large 9x9 spiral roll ends for bottom-left and bottom-right towels (y=15..23)
    draw_towel_spiral(c, 7, 15, mirror=False)
    draw_towel_spiral(c, 15, 15, mirror=True)

    # Top-center towel cylindrical 3/4 top body receding back to y=2 (x=11..19, y=2..10)
    c.hline(13, 17, 2, cream[0])
    c.set_px(12, 3, cream[0])
    c.set_px(18, 3, cream[0])
    c.hline(13, 15, 3, cream[6])
    c.hline(16, 17, 3, cream[5])
    for y in range(4, 11):
        c.set_px(11, y, cream[0])
        c.set_px(12, y, cream[6])
        c.set_px(13, y, cream[6])
        c.set_px(14, y, cream[6] if y < 8 else cream[5])
        c.set_px(15, y, cream[5])
        c.set_px(16, y, cream[5])
        c.set_px(17, y, cream[4])
        c.set_px(18, y, cream[3])
        c.set_px(19, y, cream[0])
    # Woven dwarven border band across the top towel's 3/4 top plane
    c.hline(12, 15, 5, cream[4])
    c.hline(16, 18, 5, cream[3])

    # Soft contact shadow cast by top towel onto the shoulders of the two lower towels
    c.set_px(11, 15, cream[2])
    c.set_px(12, 16, cream[2])
    c.set_px(18, 16, cream[1])
    c.set_px(19, 15, cream[1])

    # Front large 9x9 spiral roll end for the top-center towel (x=11..19, y=8..16)
    draw_towel_spiral(c, 11, 8, mirror=False)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-gear-treadle-sewing-machine", (48, 32), draw_sewing_machine()),
        ("fa-dwarven-mallet-duffel", (32, 16), draw_mallet_duffel()),
        ("fa-dwarven-slate-bath-caddy", (32, 32), draw_slate_bath_caddy()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()