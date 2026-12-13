import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}


def put(px, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = c


def hline(px, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        put(px, x, y, c)


def vline(px, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        put(px, x, y, c)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x, y = idx % expected_size[0], idx // expected_size[0]
                raise ValueError(f"Palette violation #{r:02x}{g:02x}{b:02x} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def draw_dune_slipper_bread_bin() -> Image.Image:
    """
    fa-dune-slipper-bread-bin (32x32):
    Yellow leather bread bin shaped like a big curled-toe slipper resting on its flat sole,
    with a hinged lid propped slightly open and one long golden loaf lying inside lengthwise.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    y0, y1, y2, y3, y4, y5 = RAMP["yellow"]
    w0, w1, w2, w3 = RAMP["wood"][0], RAMP["wood"][1], RAMP["wood"][2], RAMP["wood"][3]
    dw0, dw1, dw2 = RAMP["darkwood"][0], RAMP["darkwood"][1], RAMP["darkwood"][2]
    o0, o1, o2, o3, o4, _ = RAMP["orange"]
    cr3, cr4, cr5 = RAMP["cream"][3], RAMP["cream"][4], RAMP["cream"][5]
    st0, st1, st2, st3, st4, st5, _ = RAMP["steel"]
    sh_dark = RAMP["ink"][0]
    sh_soft = RAMP["pavement"][0]

    # 1. Soft opaque contact shadow under the flat sole and raised curled toe
    hline(px, 4, 5, 26, sh_soft)
    hline(px, 5, 6, 27, sh_soft)
    hline(px, 6, 7, 28, sh_soft)
    hline(px, 8, 28, 28, sh_dark)
    put(px, 29, 28, sh_soft)
    hline(px, 10, 26, 29, sh_soft)

    # 2. Flat brown leather sole
    put(px, 4, 24, w0)
    hline(px, 5, 6, 24, w2)
    put(px, 6, 25, w0)
    hline(px, 7, 8, 25, w3)
    put(px, 28, 25, w1)
    put(px, 29, 25, w0)
    put(px, 7, 26, w0)
    hline(px, 8, 17, 26, w3)
    hline(px, 18, 25, 26, w2)
    hline(px, 26, 28, 26, w1)
    put(px, 29, 26, w0)
    hline(px, 8, 28, 27, w0)

    # 3. Slightly opened hinged yellow leather lid (3/4 top plane visible, y=5..12)
    hline(px, 15, 25, 5, y0)
    # Two small metal back-hinge knuckles along the rear hinge axis
    hline(px, 16, 17, 5, st0)
    hline(px, 23, 24, 5, st0)

    hline(px, 13, 14, 6, y0)
    hline(px, 15, 22, 6, y5)
    hline(px, 23, 25, 6, y4)
    hline(px, 26, 27, 6, y0)
    put(px, 16, 6, st4)
    put(px, 17, 6, st2)
    put(px, 23, 6, st4)
    put(px, 24, 6, st2)

    put(px, 12, 7, y0)
    hline(px, 13, 14, 7, y5)
    hline(px, 15, 24, 7, y4)
    hline(px, 25, 27, 7, y3)
    put(px, 28, 7, y0)

    put(px, 11, 8, y0)
    hline(px, 12, 13, 8, y4)
    # Subtle oval leather stitch groove on lid top plane
    hline(px, 14, 24, 8, y3)
    hline(px, 16, 21, 8, y4)
    hline(px, 25, 26, 8, y3)
    hline(px, 27, 28, 8, y2)
    put(px, 29, 8, y0)

    put(px, 11, 9, y0)
    put(px, 12, 9, y4)
    hline(px, 13, 24, 9, y3)
    hline(px, 15, 21, 9, y4)
    hline(px, 25, 27, 9, y2)
    put(px, 28, 9, y1)
    put(px, 29, 9, y0)

    put(px, 12, 10, y0)
    hline(px, 13, 14, 10, y3)
    hline(px, 15, 24, 10, y4)
    hline(px, 25, 27, 10, y2)
    put(px, 28, 10, y0)

    hline(px, 13, 14, 11, y0)
    hline(px, 15, 24, 11, y2)
    hline(px, 25, 26, 11, y1)
    # Right-side metal hinge prop stay holding the lid open slightly
    put(px, 27, 11, st4)
    put(px, 28, 11, st0)

    # Lid front lip outline + small steel front pull clasp at x=19..20
    hline(px, 15, 25, 12, y0)
    hline(px, 19, 20, 10, st5)
    put(px, 19, 11, st4)
    put(px, 20, 11, st2)
    hline(px, 19, 20, 12, st0)

    # 4. Enclosed bin collar, heel wall, hinge stay, and deep dark interior cavity
    # Left collar enclosing left end of cavity
    put(px, 11, 12, y0)
    put(px, 12, 12, y3)
    hline(px, 13, 14, 12, dw0)
    put(px, 26, 12, dw0)
    put(px, 27, 12, st3)
    put(px, 28, 12, y1)
    put(px, 29, 12, y0)

    put(px, 10, 13, y0)
    put(px, 11, 13, y4)
    put(px, 12, 13, dw1)
    hline(px, 13, 25, 13, dw0)
    put(px, 26, 13, dw1)
    put(px, 27, 13, st2)
    put(px, 28, 13, y2)
    put(px, 29, 13, y0)

    for yy in range(14, 19):
        hline(px, 12, 26, yy, dw0)
        put(px, 12, yy, dw1)
        put(px, 26, yy, dw1)

    put(px, 27, 14, st0)
    put(px, 28, 14, y2)
    put(px, 29, 14, y1)
    put(px, 30, 14, y0)

    put(px, 27, 15, y0)
    put(px, 28, 15, y2)
    put(px, 29, 15, y1)
    put(px, 30, 15, y0)

    for yy in (16, 17):
        put(px, 26, yy, y0)
        put(px, 27, yy, y3)
        put(px, 28, yy, y2)
        put(px, 29, yy, y1)
        put(px, 30, yy, y0)

    # 5. One long golden loaf lying inside lengthwise (x=12..25, y=13..18)
    hline(px, 14, 23, 13, o1)

    put(px, 13, 14, o1)
    hline(px, 14, 23, 14, o4)
    put(px, 24, 14, o1)

    put(px, 12, 15, o0)
    put(px, 13, 15, o3)
    hline(px, 14, 21, 15, o4)
    hline(px, 22, 23, 15, o3)
    put(px, 24, 15, o2)
    put(px, 25, 15, o0)

    put(px, 12, 16, o0)
    put(px, 13, 16, o2)
    hline(px, 14, 23, 16, o3)
    put(px, 24, 16, o2)
    put(px, 25, 16, o0)

    put(px, 12, 17, o0)
    put(px, 13, 17, o1)
    hline(px, 14, 23, 17, o2)
    put(px, 24, 17, o1)
    put(px, 25, 17, o0)

    hline(px, 13, 24, 18, o1)

    # Three crisp diagonal baker's slashes in pale golden crumb across top of loaf
    for sx in (15, 18, 21):
        put(px, sx, 14, cr5)
        put(px, sx + 1, 15, cr4)
        put(px, sx + 2, 16, cr3)
        put(px, sx - 1, 15, o3)

    # 6. Big curled toe (left, x=1..11, y=6..24) & front slipper wall overlapping loaf base
    # Upper curled toe spiral
    hline(px, 4, 7, 6, y0)

    put(px, 3, 7, y0)
    hline(px, 4, 5, 7, y5)
    hline(px, 6, 7, 7, y4)
    put(px, 8, 7, y0)

    put(px, 2, 8, y0)
    hline(px, 3, 4, 8, y5)
    hline(px, 5, 6, 8, y4)
    hline(px, 7, 8, 8, y3)
    put(px, 9, 8, y0)

    put(px, 2, 9, y0)
    put(px, 3, 9, y5)
    hline(px, 4, 5, 9, y4)
    put(px, 6, 9, y2)
    put(px, 7, 9, y4)
    put(px, 8, 9, y3)
    put(px, 9, 9, y0)

    put(px, 1, 10, y0)
    put(px, 2, 10, y5)
    hline(px, 3, 4, 10, y4)
    put(px, 5, 10, y3)
    put(px, 6, 10, y1)
    put(px, 7, 10, y3)
    put(px, 8, 10, y2)
    put(px, 9, 10, y0)

    put(px, 1, 11, y0)
    put(px, 2, 11, y5)
    hline(px, 3, 4, 11, y4)
    put(px, 5, 11, y2)
    hline(px, 6, 8, 11, y0)

    put(px, 1, 12, y0)
    put(px, 2, 12, y5)
    hline(px, 3, 4, 12, y4)
    put(px, 5, 12, y3)
    put(px, 6, 12, y0)

    put(px, 1, 13, y0)
    put(px, 2, 13, y5)
    hline(px, 3, 4, 13, y4)
    put(px, 5, 13, y3)
    put(px, 6, 13, y2)
    put(px, 7, 13, y0)

    put(px, 1, 14, y0)
    hline(px, 2, 3, 14, y5)
    hline(px, 4, 5, 14, y4)
    hline(px, 6, 7, 14, y3)
    put(px, 8, 14, y0)
    # Left collar joining instep
    put(px, 10, 14, y4)
    put(px, 11, 14, y3)
    put(px, 12, 14, y0)

    put(px, 1, 15, y0)
    put(px, 2, 15, y5)
    hline(px, 3, 5, 15, y4)
    hline(px, 6, 8, 15, y3)
    put(px, 9, 15, y2)
    put(px, 10, 15, y4)
    put(px, 11, 15, y3)
    put(px, 12, 15, y0)

    put(px, 1, 16, y0)
    hline(px, 2, 6, 16, y4)
    hline(px, 7, 9, 16, y3)
    hline(px, 10, 11, 16, y4)
    put(px, 12, 16, y0)

    put(px, 1, 17, y0)
    hline(px, 2, 5, 17, y4)
    hline(px, 6, 10, 17, y3)
    hline(px, 11, 12, 17, y4)
    put(px, 13, 17, y0)

    # Front rim of lower slipper body at y=18..19 (tucking loaf inside)
    put(px, 1, 18, y0)
    hline(px, 2, 4, 18, y4)
    hline(px, 5, 11, 18, y3)
    hline(px, 12, 13, 18, y4)
    hline(px, 14, 25, 18, y0)
    put(px, 26, 18, y3)
    hline(px, 27, 28, 18, y2)
    put(px, 29, 18, y1)
    put(px, 30, 18, y0)

    put(px, 2, 19, y0)
    hline(px, 3, 4, 19, y4)
    hline(px, 5, 13, 19, y3)
    hline(px, 14, 22, 19, y4)
    hline(px, 23, 25, 19, y3)
    hline(px, 26, 28, 19, y2)
    put(px, 29, 19, y1)
    put(px, 30, 19, y0)

    # Front face of yellow leather slipper body (y=20..25)
    for yy in (20, 21):
        put(px, 2, yy, y0)
        put(px, 3, yy, y3 if yy == 20 else y2)
        hline(px, 4, 23, yy, y3)
        hline(px, 24, 27, yy, y2)
        hline(px, 28, 29, yy, y1)
        put(px, 30, yy, y0)

    put(px, 3, 22, y0)
    put(px, 4, 22, y2)
    hline(px, 5, 17, 22, y3)
    hline(px, 18, 26, 22, y2)
    hline(px, 27, 29, 22, y1)
    put(px, 30, 22, y0)

    put(px, 3, 23, y0)
    hline(px, 4, 5, 23, y1)
    hline(px, 6, 15, 23, y2)
    hline(px, 16, 25, 23, y2)
    hline(px, 26, 29, 23, y1)
    put(px, 30, 23, y0)

    put(px, 7, 24, y1)
    hline(px, 8, 15, 24, y2)
    hline(px, 16, 28, 24, y1)
    put(px, 29, 24, y0)

    hline(px, 9, 27, 25, y1)

    # Handcrafted leather vamp seam & welt stitch highlights
    put(px, 11, 19, y2)
    put(px, 10, 19, y4)
    put(px, 10, 20, y2)
    put(px, 9, 20, y4)
    put(px, 9, 21, y2)
    put(px, 8, 21, y4)
    put(px, 8, 22, y2)
    put(px, 8, 23, y1)
    for sx in (10, 13, 16, 19, 22, 25):
        put(px, sx, 25, y3)

    return img


def draw_potters_camel_stamp_seat() -> Image.Image:
    """
    fa-potters-camel-stamp-seat (32x32):
    Low red clay stool whose seat has two rounded humps like a camel's back,
    with a turquoise glaze line following the dip across the 3/4 top surface,
    a crisp small camel shape stamped on its front side, sitting on short thick legs.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    a0, a1, a2, a3, a4, a5, a6, a7 = RAMP["aka"]
    _, t1, t2, t3, t4, t5 = RAMP["teal"]
    sh_dark = RAMP["ink"][0]
    sh_soft = RAMP["pavement"][0]

    # 1. Contact shadows under all four feet (keeping central arch open & readable)
    hline(px, 8, 12, 28, sh_soft)
    hline(px, 9, 11, 28, sh_dark)
    hline(px, 19, 23, 28, sh_soft)
    hline(px, 20, 22, 28, sh_dark)

    put(px, 2, 29, sh_soft)
    put(px, 9, 29, sh_soft)
    put(px, 3, 30, sh_soft)
    hline(px, 4, 7, 30, sh_dark)
    put(px, 8, 30, sh_soft)

    put(px, 22, 29, sh_soft)
    put(px, 29, 29, sh_soft)
    put(px, 23, 30, sh_soft)
    hline(px, 24, 27, 30, sh_dark)
    put(px, 28, 30, sh_soft)

    # 2. Back-left and back-right short thick clay legs (3/4 depth behind arch)
    for yy in range(24, 27):
        put(px, 8, yy, a1)
        hline(px, 9, 10, yy, a2 if yy < 26 else a1)
        put(px, 11, yy, a0)

        put(px, 20, yy, a0)
        hline(px, 21, 22, yy, a1)
        put(px, 23, yy, a1)
    hline(px, 9, 11, 27, a0)
    hline(px, 20, 22, 27, a0)

    # 3. Double-hump camel-back seat profile (x=3..28)
    y_back = {
        3: 5, 4: 4, 5: 3, 6: 2, 7: 2, 8: 2, 9: 2,
        10: 3, 11: 4, 12: 5, 13: 6, 14: 7, 15: 7,
        16: 7, 17: 7, 18: 6, 19: 5, 20: 4, 21: 3,
        22: 2, 23: 2, 24: 2, 25: 2, 26: 3, 27: 4, 28: 5,
    }
    y_front = {
        3: 10, 4: 10, 5: 9, 6: 8, 7: 8, 8: 8, 9: 8,
        10: 9, 11: 10, 12: 11, 13: 12, 14: 12, 15: 12,
        16: 12, 17: 12, 18: 12, 19: 11, 20: 10, 21: 9,
        22: 8, 23: 8, 24: 8, 25: 8, 26: 9, 27: 10, 28: 10,
    }

    # Draw 3/4 top seat plane + continuous turquoise glaze line following the dip
    for x in range(3, 29):
        yb = y_back[x]
        yf = y_front[x]

        # Back silhouette outline
        put(px, x, yb, a0)

        # Base clay shade on top plane according to 3/4 top-left light
        if x <= 9:
            top_clay = a6
            lip_clay = a7 if 5 <= x <= 9 else a6
        elif x <= 13:
            top_clay = a5
            lip_clay = a6
        elif x <= 17:
            top_clay = a6
            lip_clay = a6
        elif x <= 22:
            top_clay = a6
            lip_clay = a6
        elif x <= 25:
            top_clay = a5
            lip_clay = a5
        else:
            top_clay = a4
            lip_clay = a4

        for yy in range(yb + 1, yf):
            put(px, x, yy, top_clay)

        # Top-left specular clay highlight on left hump & rising saddle slope
        if 6 <= x <= 8 or 18 <= x <= 20:
            put(px, x, yb + 1, a7)

        # Rounded front lip where top plane meets front vertical face
        put(px, x, yf, lip_clay)

        # 2px turquoise ceramic glaze band running across humps and saddle dip
        if 4 <= x <= 27:
            yg = yb + 2 if 13 <= x <= 18 else yb + 3
            if 5 <= x <= 9:
                g_hi = t5 if 6 <= x <= 8 else t4
                g_lo = t3
            elif 10 <= x <= 13:
                g_hi = t3
                g_lo = t2
            elif 14 <= x <= 17:
                g_hi = t4
                g_lo = t3
            elif 18 <= x <= 22:
                g_hi = t5 if 19 <= x <= 21 else t4
                g_lo = t3
            elif 23 <= x <= 25:
                g_hi = t3
                g_lo = t2
            else:
                g_hi = t2
                g_lo = t1
            put(px, x, yg, g_hi)
            put(px, x, yg + 1, g_lo)

    # Outer vertical outlines of the sculpted clay block (x=2 and x=29)
    vline(px, 2, 6, 22, a0)
    vline(px, 29, 6, 22, a0)
    put(px, 3, 23, a0)
    put(px, 28, 23, a0)

    # 4. Front vertical clay face (y = y_front+1 .. 23)
    for x in range(3, 29):
        y_start = y_front[x] + 1
        for yy in range(y_start, 24):
            if x == 3 and yy == 23:
                continue
            if x == 28 and yy == 23:
                continue
            if x == 3:
                c = a4
            elif 4 <= x <= 6:
                c = a6 if yy <= 18 else a5
            elif 7 <= x <= 21:
                c = a5
            elif x == 22:
                c = a5 if yy <= 19 else a4
            elif 23 <= x <= 25:
                c = a4
            elif 26 <= x <= 27:
                c = a3
            else:
                c = a2
            put(px, x, yy, c)

    # Subtle potter's throw marks on outer humps (kept well clear of central camel stamp)
    put(px, 5, 13, a7)
    put(px, 6, 13, a6)
    put(px, 5, 19, a4)
    put(px, 25, 14, a3)
    put(px, 26, 18, a2)

    # Underside shading & crisp bottom outline of the central arch between legs
    hline(px, 9, 18, 23, a3)
    hline(px, 19, 22, 23, a2)
    hline(px, 9, 22, 24, a0)

    # 5. Short thick front clay legs (front-left x=3..8, front-right x=23..28, y=24..29)
    hline(px, 4, 7, 23, a4)
    hline(px, 24, 27, 23, a3)

    for yy in range(24, 29):
        # Front-left thick leg
        put(px, 3, yy, a0)
        put(px, 4, yy, a6)
        hline(px, 5, 6, yy, a5)
        put(px, 7, yy, a4 if yy < 27 else a3)
        put(px, 8, yy, a3 if yy == 24 else a0)

        # Front-right thick leg
        put(px, 23, yy, a2 if yy == 24 else a0)
        put(px, 24, yy, a4)
        hline(px, 25, 26, yy, a3)
        put(px, 27, yy, a2)
        put(px, 28, yy, a0)

    # Slight potter's foot-ring highlight at bottom of thick front legs
    hline(px, 4, 6, 28, a6)
    hline(px, 24, 26, 28, a4)
    hline(px, 4, 7, 29, a0)
    hline(px, 24, 27, 29, a0)

    # 6. Small camel shape stamped cleanly on the front clay side (x=10..21, y=14..21)
    camel_bitmap = [
        "..#..##.##..",
        "###..##.##..",
        "..#.######..",
        "..#########.",
        "...#######.#",
        "....#....#..",
        "....#....#..",
        "....#....#..",
    ]
    x0, y0 = 10, 14
    for dy, row in enumerate(camel_bitmap):
        for dx, ch in enumerate(row):
            if ch == "#":
                # Deeper top-edge recess shadow inside stamped clay impression
                is_top_recess = (dy == 0) or (dy == 1 and dx == 0) or (dy == 2 and dx in (4, 7))
                put(px, x0 + dx, y0 + dy, a0 if is_top_recess else a1)

    # Bottom bevel catch-light on clay edge directly below recessed muzzle and belly
    put(px, 10, 16, a6)
    put(px, 11, 16, a6)
    hline(px, 15, 17, 19, a6)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dune-slipper-bread-bin": draw_dune_slipper_bread_bin(),
        "fa-potters-camel-stamp-seat": draw_potters_camel_stamp_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()