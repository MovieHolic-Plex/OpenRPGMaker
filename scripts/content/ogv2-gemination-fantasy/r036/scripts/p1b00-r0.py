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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, col)


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_spoked_wheel(
    img: Image.Image,
    cx: int,
    cy: int,
    r: int,
    is_back: bool = False,
    cutout_transparent: bool = False,
) -> None:
    w = PAL["wood"]
    y_pal = PAL["yellow"]
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r * r + 1:
                x, y = cx + dx, cy + dy
                if d2 >= (r - 1) * (r - 1) + 2:
                    px(img, x, y, w[0])
                elif d2 >= (r - 2) * (r - 2) + 1:
                    if is_back:
                        px(img, x, y, w[2] if (dx + dy < 0) else w[1])
                    else:
                        if dx + dy < -1:
                            px(img, x, y, w[5])
                        elif dx + dy <= 1:
                            px(img, x, y, w[4])
                        else:
                            px(img, x, y, w[2])
                else:
                    on_spoke = (dx == 0) or (dy == 0) or (abs(dx) == abs(dy))
                    if on_spoke:
                        px(img, x, y, w[2] if is_back else (w[4] if dx <= 0 else w[3]))
                    else:
                        if cutout_transparent and dy > 0:
                            px(img, x, y, TRANSPARENT)
                        else:
                            px(img, x, y, w[1] if is_back else w[0])

    if not is_back:
        px(img, cx - 1, cy, y_pal[4])
        px(img, cx + 1, cy, y_pal[2])
        px(img, cx, cy - 1, y_pal[4])
        px(img, cx, cy + 1, y_pal[0])
        px(img, cx, cy, y_pal[5])
    else:
        px(img, cx, cy, y_pal[2])


def make_sugar_cone_nippers() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    w = PAL["wood"]
    cd = PAL["cedar"]
    yl = PAL["yellow"]
    bl = PAL["blue"]
    wh = PAL["white"]
    st = PAL["steel"]
    sh = PAL["asphalt"]

    # 1. Contact shadows on floor
    hline(img, 3, 8, 26, sh[1])
    hline(img, 4, 7, 25, sh[0])
    hline(img, 6, 14, 30, sh[1])
    hline(img, 7, 13, 29, sh[0])
    hline(img, 19, 22, 28, sh[1])
    hline(img, 21, 26, 30, sh[1])
    hline(img, 22, 25, 29, sh[0])

    # 2. Far-side axle wheel (second wheel of two-wheeled cart, peeking left/under)
    draw_spoked_wheel(img, 6, 21, 4, is_back=True, cutout_transparent=False)

    # 3. Far-side rear support leg
    vline(img, 20, 24, 27, w[0])
    vline(img, 21, 24, 27, w[1])
    px(img, 20, 27, yl[1])
    px(img, 21, 27, yl[0])

    # 4. Right push-handle brackets & crossbar
    # Back bracket
    px(img, 24, 15, w[0])
    px(img, 25, 14, w[3])
    px(img, 25, 13, w[0])
    px(img, 26, 13, w[4])
    px(img, 26, 12, w[0])
    px(img, 27, 12, yl[4])
    px(img, 27, 11, yl[0])
    px(img, 28, 12, yl[0])

    # Handle crossbar diagonal (27,12) -> (29,16)
    handle_pts = [(27, 13, w[5]), (28, 13, w[0]), (27, 14, w[0]), (28, 14, w[5]),
                  (29, 14, w[0]), (28, 15, w[3]), (29, 15, w[4]), (30, 15, w[0])]
    for hx, hy, hc in handle_pts:
        px(img, hx, hy, hc)

    # Front bracket
    px(img, 25, 19, w[0])
    px(img, 26, 19, w[4])
    px(img, 26, 20, w[0])
    px(img, 27, 18, w[4])
    px(img, 27, 19, w[0])
    px(img, 28, 17, w[3])
    px(img, 28, 18, w[0])
    px(img, 29, 16, yl[5])
    px(img, 30, 16, yl[0])
    px(img, 29, 17, yl[0])

    # 5. Low serving cart tray (3/4 top plane y=14..21, front face y=22..24)
    # Back brass gallery rail
    hline(img, 5, 24, 14, yl[0])
    hline(img, 5, 16, 15, yl[4])
    hline(img, 17, 24, 15, yl[3])

    # Tray side rims
    vline(img, 4, 15, 21, yl[0])
    vline(img, 5, 16, 20, yl[4])
    vline(img, 24, 16, 20, yl[2])
    vline(img, 25, 15, 21, yl[0])

    # Wooden tray top deck (y=16..20, x=6..23)
    for ty in range(16, 21):
        for tx in range(6, 24):
            base = cd[5] if (tx < 12 and ty < 18) else (cd[4] if tx < 19 else cd[3])
            if ty == 18 and tx % 5 == 0:
                base = cd[3]
            if ty == 16:
                base = cd[2]
            px(img, tx, ty, base)

    # Front brass tray lip (y=21)
    hline(img, 5, 14, 21, yl[5])
    hline(img, 15, 21, 21, yl[4])
    hline(img, 22, 24, 21, yl[3])

    # Cart wooden front apron (y=22..24)
    vline(img, 4, 22, 24, w[0])
    vline(img, 25, 22, 24, w[0])
    hline(img, 5, 15, 22, w[4])
    hline(img, 16, 24, 22, w[3])
    hline(img, 5, 15, 23, w[3])
    hline(img, 16, 24, 23, w[2])
    hline(img, 5, 24, 24, w[0])
    # Brass corner mounts & trim rivets on apron
    px(img, 5, 22, yl[4])
    px(img, 5, 23, yl[2])
    px(img, 24, 22, yl[3])
    px(img, 24, 23, yl[1])
    px(img, 17, 22, yl[4])

    # 6. Near-side curved support leg on right (x=22..25, y=24..29)
    leg_pixels = [
        (22, 24, w[0]), (23, 24, w[4]), (24, 24, w[2]), (25, 24, w[0]),
        (22, 25, w[0]), (23, 25, w[4]), (24, 25, w[2]), (25, 25, w[0]),
        (22, 26, w[0]), (23, 26, w[3]), (24, 26, w[2]), (25, 26, w[0]),
        (23, 27, w[0]), (24, 27, w[3]), (25, 27, w[0]),
        (23, 28, yl[0]), (24, 28, yl[4]), (25, 28, yl[2]), (26, 28, yl[0]),
        (23, 29, yl[0]), (24, 29, yl[3]), (25, 29, yl[0]),
    ]
    for lx, ly, lc in leg_pixels:
        px(img, lx, ly, lc)

    # 7. Near-side spoked front wheel (centered at 10, 25, radius 4)
    draw_spoked_wheel(img, 10, 25, 4, is_back=False, cutout_transparent=True)

    # 8. Steel sugar nippers resting on right half of tray deck (x=18..23, y=16..20)
    # Shadow on tray
    hline(img, 19, 23, 20, cd[2])
    # Curved jaws gripping a tiny white sugar lump
    nipper_pts = [
        (19, 16, st[0]), (20, 16, st[6]), (21, 16, st[4]),
        (18, 17, st[0]), (19, 17, st[5]), (21, 17, st[0]),
        (18, 18, st[0]), (19, 18, st[4]), (20, 18, st[5]),
        (21, 18, yl[4]),  # brass pivot rivet
        (22, 17, st[5]), (23, 17, st[3]), (23, 16, st[0]),
        (21, 19, st[0]), (22, 19, st[5]), (23, 19, st[4]), (23, 20, st[0]),
        (22, 18, st[2]),
    ]
    for nx, ny, nc in nipper_pts:
        px(img, nx, ny, nc)
    # Small nipped sugar crumbs on tray
    px(img, 20, 17, wh[6])
    px(img, 18, 19, wh[5])

    # 9. Tall white sugarloaf (pointed bare top y=1..11, centered at x=11)
    cone_spans = {
        1: (10, 12),
        2: (9, 13),
        3: (9, 13),
        4: (8, 14),
        5: (8, 14),
        6: (8, 14),
        7: (7, 15),
        8: (7, 15),
        9: (7, 15),
        10: (7, 15),
        11: (7, 15),
    }
    for cy, (x0, x1) in cone_spans.items():
        if cy == 1:
            for cx in range(x0, x1 + 1):
                px(img, cx, cy, wh[0])
            continue
        px(img, x0, cy, wh[0])
        px(img, x1, cy, wh[0])
        inner_w = max(1, x1 - x0 - 1)
        for cx in range(x0 + 1, x1):
            rel = (cx - (x0 + 1)) / max(1, inner_w - 1)
            if rel < 0.35:
                col = wh[6]
            elif rel < 0.62:
                col = wh[5]
            elif rel < 0.85:
                col = wh[4]
            else:
                col = wh[3] if cy < 6 else wh[2]
            px(img, cx, cy, col)
    # Crystalline sugar sparkle highlights & texture
    px(img, 10, 2, wh[6])
    px(img, 11, 2, wh[5])
    px(img, 12, 5, wh[6])
    px(img, 10, 7, wh[5])
    px(img, 11, 8, wh[6])
    px(img, 13, 8, wh[3])

    # 10. Blue paper collar wrapping cone (y=9..16) + flaring folded skirt over tray (y=17..21)
    # Curved 3/4 upper lip of paper collar
    collar_top = {7: 9, 8: 10, 9: 11, 10: 11, 11: 11, 12: 11, 13: 11, 14: 10, 15: 9}
    for cx in range(7, 16):
        y_start = collar_top[cx]
        for cy in range(y_start, 17):
            if cx == 7 or cx == 15:
                px(img, cx, cy, bl[0])
            elif cy == y_start:
                # Crisp paper top edge rim
                px(img, cx, cy, bl[5] if cx <= 11 else (bl[4] if cx <= 13 else bl[2]))
            else:
                if cx in (8, 9):
                    col = bl[5] if cx == 9 else bl[4]
                elif cx in (10, 11):
                    col = bl[4]
                elif cx == 12:
                    col = bl[3]
                elif cx == 13:
                    col = bl[2]
                else:
                    col = bl[1]
                px(img, cx, cy, col)

    # Diagonal wrapped paper seam on collar front-right
    px(img, 12, 12, bl[1])
    px(img, 13, 12, bl[4])
    px(img, 12, 13, bl[1])
    px(img, 13, 13, bl[4])
    px(img, 13, 14, bl[1])
    px(img, 14, 14, bl[3])
    px(img, 13, 15, bl[1])
    px(img, 14, 15, bl[3])

    # Subtle cinch crease at base of cone before flaring (y=16)
    hline(img, 6, 16, 16, bl[0])
    for cx, col in [(7, bl[3]), (8, bl[4]), (9, bl[4]), (10, bl[3]), (11, bl[3]), (12, bl[2]), (13, bl[2]), (14, bl[1]), (15, bl[1])]:
        px(img, cx, 16, col)

    # Flaring folded paper pleats spreading over the tray (y=17..21)
    # Row 17 (x=5..17)
    r17 = [bl[0], bl[4], bl[5], bl[4], bl[2], bl[5], bl[4], bl[3], bl[1], bl[4], bl[3], bl[2], bl[0]]
    for i, col in enumerate(r17):
        px(img, 5 + i, 17, col)

    # Row 18 (x=4..18)
    r18 = [bl[0], bl[4], bl[5], bl[4], bl[3], bl[1], bl[5], bl[5], bl[3], bl[2], bl[1], bl[4], bl[3], bl[1], bl[0]]
    for i, col in enumerate(r18):
        px(img, 4 + i, 18, col)

    # Row 19 (x=4..18, wide pleated flare on tray)
    r19 = [bl[0], bl[3], bl[5], bl[4], bl[0], bl[1], bl[5], bl[4], bl[3], bl[1], bl[0], bl[3], bl[2], bl[1], bl[0]]
    for i, col in enumerate(r19):
        px(img, 4 + i, 19, col)

    # Row 20 (zig-zag folded tips resting on tray & draping toward front lip)
    r20_pts = [
        (5, bl[0]), (6, bl[4]), (7, bl[0]),
        (9, bl[0]), (10, bl[5]), (11, bl[4]), (12, bl[2]), (13, bl[0]),
        (15, bl[0]), (16, bl[3]), (17, bl[0]),
    ]
    for fx, fc in r20_pts:
        px(img, fx, 20, fc)
    # Front-most paper corner draping 1px onto front brass lip
    px(img, 10, 21, bl[0])
    px(img, 11, 21, bl[4])
    px(img, 12, 21, bl[0])

    return img


def make_royal_slipper_bench() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    br = PAL["brick"]
    pk = PAL["pink"]
    rt = PAL["rooftile"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    sh = PAL["asphalt"]

    # 1. Contact shadows under rear seat legs, side rails, and front curled feet
    # Note: center x=9..22, y=14..17 remains 100% transparent to showcase the broad gap
    hline(img, 3, 7, 17, sh[1])
    hline(img, 4, 6, 16, sh[0])
    hline(img, 24, 28, 17, sh[1])
    hline(img, 25, 27, 16, sh[0])

    vline(img, 5, 17, 19, sh[1])
    vline(img, 26, 17, 19, sh[1])

    hline(img, 2, 9, 30, sh[1])
    hline(img, 3, 8, 29, sh[0])
    hline(img, 22, 29, 30, sh[1])
    hline(img, 23, 28, 29, sh[0])

    # 2. Low plum-velvet seat in the back (y=2..16, x=3..28)
    # Cushion top plane (y=2..8)
    hline(img, 6, 25, 2, br[0])
    px(img, 5, 3, br[0])
    px(img, 26, 3, br[0])
    hline(img, 6, 18, 3, pk[3])
    hline(img, 19, 25, 3, pk[2])

    for cy in range(4, 8):
        px(img, 4, cy, br[0])
        px(img, 27, cy, br[0])
        for cx in range(5, 27):
            if cx < 11:
                col = pk[3] if cy <= 5 else pk[2]
            elif cx < 20:
                col = pk[2]
            else:
                col = pk[2] if cy == 4 else pk[1]
            px(img, cx, cy, col)

    # Three velvet diamond button tufts on seat top plane
    for tx in (9, 16, 22):
        px(img, tx, 5, br[0])
        px(img, tx - 1, 5, pk[3])
        px(img, tx, 4, pk[3])
        px(img, tx + 1, 5, rt[1])
        px(img, tx, 6, pk[1])

    # Plump front bolster highlight ridge (y=8)
    px(img, 4, 8, br[0])
    px(img, 27, 8, br[0])
    hline(img, 5, 14, 8, pk[3])
    hline(img, 15, 22, 8, pk[2])
    hline(img, 23, 26, 8, pk[1])

    # Front face of plum-velvet pad (y=9..10) + bottom outline/piping (y=11)
    for cy in (9, 10):
        px(img, 4, cy, br[0])
        px(img, 27, cy, br[0])
        for cx in range(5, 27):
            if cx < 12:
                col = pk[1] if cy == 9 else rt[1]
            elif cx < 21:
                col = rt[1] if cy == 9 else pk[0]
            else:
                col = pk[0]
            if cx in (9, 16, 22) and cy == 9:
                col = pk[0]
            px(img, cx, cy, col)

    hline(img, 4, 27, 11, br[0])
    for gx in (6, 11, 16, 20, 25):
        px(img, gx, 11, yl[3])

    # Gilded carved wood seat apron (y=12..13)
    px(img, 4, 12, yl[0])
    hline(img, 5, 13, 12, yl[4])
    hline(img, 14, 21, 12, yl[3])
    hline(img, 22, 26, 12, yl[2])
    px(img, 27, 12, yl[0])
    # Central gilded medallion on seat apron
    px(img, 15, 12, yl[5])
    px(img, 16, 12, yl[4])
    hline(img, 7, 24, 13, yl[0])
    px(img, 15, 13, yl[3])
    px(img, 16, 13, yl[2])

    # Short rear cabriole legs on left (x=3..6) and right (x=25..28)
    rear_left_leg = [
        (4, 13, yl[0]), (5, 13, yl[4]), (6, 13, yl[2]),
        (3, 14, yl[0]), (4, 14, yl[5]), (5, 14, yl[3]), (6, 14, yl[0]),
        (3, 15, yl[0]), (4, 15, yl[4]), (5, 15, yl[2]),
        (4, 16, yl[0]), (5, 16, yl[0]),
    ]
    rear_right_leg = [
        (25, 13, yl[2]), (26, 13, yl[3]), (27, 13, yl[0]),
        (25, 14, yl[0]), (26, 14, yl[3]), (27, 14, yl[2]), (28, 14, yl[0]),
        (26, 15, yl[2]), (27, 15, yl[3]), (28, 15, yl[0]),
        (26, 16, yl[0]), (27, 16, yl[0]),
    ]
    for lx, ly, lc in rear_left_leg + rear_right_leg:
        px(img, lx, ly, lc)

    # 3. Low sculpted side stretchers flanking the broad open gap (y=14..18)
    # Left stretcher (x=6..8) & Right stretcher (x=23..25); x=9..22 is completely open gap!
    for sy in range(14, 19):
        # Left rail
        px(img, 6, sy, yl[0])
        px(img, 7, sy, yl[4] if sy < 17 else yl[3])
        px(img, 8, sy, yl[0])
        # Right rail
        px(img, 23, sy, yl[0])
        px(img, 24, sy, yl[3] if sy < 17 else yl[2])
        px(img, 25, sy, yl[0])

    # 4. Sloping gilded footrest in front (y=18..26, x=5..26)
    # Elevated back ridge of footrest (y=18..19) sloping downward to front lip (y=25)
    hline(img, 6, 25, 18, yl[0])
    px(img, 6, 19, yl[0])
    hline(img, 7, 16, 19, yl[5])
    hline(img, 17, 24, 19, yl[4])
    px(img, 25, 19, yl[0])

    # Wedge-shaped side cheeks showing forward-downward slope (y=20..24)
    for fy in range(20, 25):
        # Left sloping cheek
        px(img, 5, fy, yl[0])
        px(img, 6, fy, yl[4] if fy < 23 else yl[3])
        # Right sloping cheek
        px(img, 25, fy, yl[2] if fy < 23 else yl[1])
        px(img, 26, fy, yl[0])

    # Sloping gilded footrest pad surface (x=7..24, y=20..24)
    for fy in range(20, 25):
        for fx in range(7, 25):
            # Recessed gilded seam border around the sloped pad
            if fx in (7, 24) or fy == 24:
                col = yl[2] if fx < 17 else yl[1]
            else:
                # Diagonal top-left golden specular sheen across sloped pad
                diag = (fx - 8) + (fy - 20) * 2
                if diag <= 4:
                    col = yl[5]
                elif diag <= 10:
                    col = yl[4]
                elif diag <= 16:
                    col = yl[3]
                else:
                    col = og[3] if (fx + fy) % 2 == 0 else yl[2]
            px(img, fx, fy, col)

    # Embossed golden slipper-rest scroll motif in center of sloped pad
    px(img, 13, 21, yl[2])
    px(img, 14, 21, yl[5])
    px(img, 15, 21, yl[5])
    px(img, 16, 21, yl[4])
    px(img, 17, 21, yl[2])
    px(img, 14, 22, yl[2])
    px(img, 15, 22, yl[4])
    px(img, 16, 22, yl[2])

    # Low front heel-stop molding lip (y=25) & carved under-apron (y=26)
    px(img, 5, 25, yl[0])
    hline(img, 6, 15, 25, yl[5])
    hline(img, 16, 22, 25, yl[4])
    hline(img, 23, 25, 25, yl[3])
    px(img, 26, 25, yl[0])

    hline(img, 8, 23, 26, yl[0])
    px(img, 15, 26, yl[3])
    px(img, 16, 26, yl[2])
    px(img, 15, 27, yl[0])
    px(img, 16, 27, yl[0])

    # 5. Ornate curled gilded scroll feet at the front corners (y=24..29)
    # Left spiral scroll foot curling outward to x=2..8
    left_curl = [
        # Outer scroll spiral outline
        (3, 24, yl[0]), (4, 24, yl[0]),
        (2, 25, yl[0]), (5, 25, yl[0]), (6, 26, yl[0]), (8, 26, yl[0]),
        (2, 26, yl[0]), (2, 27, yl[0]), (8, 27, yl[0]),
        (2, 28, yl[0]), (8, 28, yl[0]),
        (3, 29, yl[0]), (4, 29, yl[0]), (5, 29, yl[0]), (6, 29, yl[0]), (7, 29, yl[0]),
        # Golden spiral body & bright volute tip
        (3, 25, yl[5]), (4, 25, yl[5]),
        (3, 26, yl[5]), (4, 26, yl[4]), (5, 26, yl[0]), (7, 26, yl[4]),  # (5,26) dark spiral eye
        (3, 27, yl[4]), (4, 27, yl[0]), (5, 27, yl[3]), (6, 27, yl[4]), (7, 27, yl[3]),
        (3, 28, yl[3]), (4, 28, yl[4]), (5, 28, yl[4]), (6, 28, yl[3]), (7, 28, yl[2]),
    ]
    # Right spiral scroll foot curling outward to x=23..29
    right_curl = [
        # Outer scroll spiral outline
        (27, 24, yl[0]), (28, 24, yl[0]),
        (26, 25, yl[0]), (29, 25, yl[0]), (23, 26, yl[0]), (25, 26, yl[0]),
        (23, 27, yl[0]), (29, 26, yl[0]), (29, 27, yl[0]),
        (23, 28, yl[0]), (29, 28, yl[0]),
        (24, 29, yl[0]), (25, 29, yl[0]), (26, 29, yl[0]), (27, 29, yl[0]), (28, 29, yl[0]),
        # Golden spiral body & volute tip
        (27, 25, yl[4]), (28, 25, yl[5]),
        (24, 26, yl[3]), (26, 26, yl[0]), (27, 26, yl[5]), (28, 26, yl[4]),  # (26,26) dark spiral eye
        (24, 27, yl[2]), (25, 27, yl[3]), (26, 27, yl[3]), (27, 27, yl[0]), (28, 27, yl[3]),
        (24, 28, yl[2]), (25, 28, yl[3]), (26, 28, yl[3]), (27, 28, yl[2]), (28, 28, yl[2]),
    ]
    for cx, cy, cc in left_curl + right_curl:
        px(img, cx, cy, cc)

    return img


def sample_half_ellipse(cx: float, cy: float, rx: float, ry: float, is_front: bool) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()
    steps = 240
    for i in range(steps + 1):
        if is_front:
            theta = math.pi * (i / steps)
        else:
            theta = math.pi + math.pi * (i / steps)
        x = int(round(cx + rx * math.cos(theta)))
        y = int(round(cy + ry * math.sin(theta)))
        if (x, y) not in seen:
            seen.add((x, y))
            pts.append((x, y))
    return pts


def draw_outlined_cane_arc(
    img: Image.Image,
    pts: list[tuple[int, int]],
    is_front: bool,
) -> None:
    cd = PAL["cedar"]
    # Pass 1: 4-connected dark cane outline
    for x, y in pts:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            px(img, nx, ny, cd[0])
    # Pass 2: shaded golden-rattan cane rod core
    for x, y in pts:
        if not is_front:
            if x < 12:
                col = cd[3]
            elif x <= 20:
                col = cd[2]
            else:
                col = cd[1]
        else:
            if 7 <= x <= 14:
                col = cd[6]
            elif x < 7 or x <= 19:
                col = cd[5]
            elif x <= 25:
                col = cd[4]
            else:
                col = cd[3]
            # Subtle cane node tick marks
            if x in (11, 20):
                col = cd[3]
        px(img, x, y, col)


def make_court_dress_hoop() -> Image.Image:
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    cd = PAL["cedar"]
    cr = PAL["cream"]
    sh = PAL["asphalt"]

    # Three wide cane hoops tapering from broad floor ring up toward narrow waist
    hoops = [
        # (cx, cy, rx, ry)
        (15.5, 9.0, 9.5, 2.0),    # Hoop 1 (upper wide cane hoop, x=6..25)
        (15.5, 17.5, 12.5, 2.5),  # Hoop 2 (middle wide cane hoop, x=3..28)
        (15.5, 26.5, 14.5, 2.5),  # Hoop 3 (broad floor cane ring, x=1..30)
    ]

    back_arcs = [sample_half_ellipse(cx, cy, rx, ry, is_front=False) for (cx, cy, rx, ry) in hoops]
    front_arcs = [sample_half_ellipse(cx, cy, rx, ry, is_front=True) for (cx, cy, rx, ry) in hoops]

    # 1. Floor contact shadow under the broad floor ring (Hoop 3)
    for x, y in back_arcs[2]:
        px(img, x, y + 2, sh[1])
    for x, y in front_arcs[2]:
        px(img, x, y + 2, sh[0] if 8 <= x <= 23 else sh[1])

    # 2. Back halves of the 3 cane hoops
    for arc in back_arcs:
        draw_outlined_cane_arc(img, arc, is_front=False)

    # 3. Back half of the narrow cream waistband at top (x=11..20, y=1..4)
    hline(img, 13, 18, 1, cr[0])
    px(img, 12, 2, cr[0])
    hline(img, 13, 15, 2, cr[3])
    hline(img, 16, 18, 2, cr[2])
    px(img, 19, 2, cr[0])

    # 4. Four bell-curved cream tapes holding the open skirt frame upright
    # Compute smooth convex bell curves for Left (Tape 1), Front-Left (Tape 2),
    # Front-Right (Tape 3), and Right (Tape 4)
    tape1_core: list[tuple[int, int]] = []
    tape2_core: list[tuple[int, int]] = []
    tape3_core: list[tuple[int, int]] = []
    tape4_core: list[tuple[int, int]] = []

    for y in range(3, 29):
        t = (y - 3) / 25.0
        # Convex bell flare (steep outward curve near top, curving downward near floor)
        bell = math.pow(t, 0.72)

        # Outer left & right tapes (waist x=11/20 -> floor ring x=1/30)
        if y <= 27:
            xl = int(round(11.0 - 10.0 * bell))
            xr = 31 - xl
            tape1_core.append((xl, y))
            tape4_core.append((xr, y))
            if y >= 15:
                tape1_core.append((xl + 1, y))
                tape4_core.append((xr - 1, y))

        # Front-left & front-right tapes (waist x=13/18 -> floor ring front x=8/23)
        if y >= 4:
            t_f = (y - 4) / 25.0
            bell_f = math.pow(t_f, 0.75)
            xfl = int(round(13.0 - 5.0 * bell_f))
            xfr = 31 - xfl
            tape2_core.append((xfl, y))
            tape3_core.append((xfr, y))
            if y >= 15:
                tape2_core.append((xfl + 1, y))
                tape3_core.append((xfr - 1, y))

    # Draw outer & front tapes BEFORE front cane arcs where they tuck behind, or
    # draw tapes in front of back cane arcs and clasp them neatly over front cane arcs!
    all_tapes = [
        (tape1_core, cr[6], cr[5]),
        (tape4_core, cr[4], cr[3]),
        (tape2_core, cr[6], cr[5]),
        (tape3_core, cr[5], cr[4]),
    ]
    for core_pts, hi_col, lo_col in all_tapes:
        for x, y in core_pts:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                px(img, nx, ny, cr[0])
        for x, y in core_pts:
            px(img, x, y, hi_col if (x % 2 == 0) else lo_col)

    # 5. Front halves of the 3 wide cane hoops
    for arc in front_arcs:
        draw_outlined_cane_arc(img, arc, is_front=True)

    # 6. Stitched cream tape loops clasping over the front & outer sides of all 3 cane hoops
    clasps = [
        # Hoop 1 clasps (left, front-left, front-right, right)
        (6, 9, True), (11, 11, True), (20, 11, False), (25, 9, False),
        # Hoop 2 clasps
        (3, 17, True), (9, 20, True), (21, 20, False), (27, 17, False),
        # Hoop 3 clasps
        (1, 26, True), (8, 29, True), (22, 29, False), (29, 26, False),
    ]
    for bx, by, is_left_side in clasps:
        w_clasp = 2 if by >= 17 else 1
        for dx in range(w_clasp):
            cx = bx + dx
            px(img, cx, by - 1, cr[0])
            px(img, cx, by + 2, cr[0])
            px(img, cx, by, cr[6] if is_left_side else cr[5])
            px(img, cx, by + 1, cr[5] if is_left_side else cr[3])
        px(img, bx - 1, by, cr[0])
        px(img, bx - 1, by + 1, cr[0])
        px(img, bx + w_clasp, by, cr[0])
        px(img, bx + w_clasp, by + 1, cr[0])

    # Restore clean cane continuity right next to front clasps so cane hoop reads uninterrupted
    px(img, 15, 11, cd[6])
    px(img, 16, 11, cd[5])
    px(img, 15, 20, cd[6])
    px(img, 16, 20, cd[5])
    px(img, 15, 29, cd[6])
    px(img, 16, 29, cd[5])

    # 7. Front half of narrow cream waistband at top (x=11..20, y=3..5) with tiny tie clasp
    px(img, 11, 3, cr[0])
    px(img, 12, 3, cr[6])
    hline(img, 13, 18, 3, cr[0])  # inner rim separating hollow open waist top from front band
    px(img, 19, 3, cr[4])
    px(img, 20, 3, cr[0])

    px(img, 11, 4, cr[0])
    hline(img, 12, 15, 4, cr[6])
    hline(img, 16, 18, 4, cr[5])
    px(img, 19, 4, cr[4])
    px(img, 20, 4, cr[0])
    # Center waist tie knot detail
    px(img, 15, 4, cr[4])
    px(img, 16, 4, cr[6])

    hline(img, 12, 19, 5, cr[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-court-sugar-cone-nippers": (make_sugar_cone_nippers(), (32, 32)),
        "fa-royal-slipper-bench": (make_royal_slipper_bench(), (32, 32)),
        "fa-court-dress-hoop": (make_court_dress_hoop(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        verify_sprite(img, size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()