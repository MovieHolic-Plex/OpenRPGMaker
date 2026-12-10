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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_valid_rgb_set() -> set[tuple[int, int, int]]:
    valid = set()
    for ramp in PALETTE.values():
        for c in ramp:
            r, g, b, _ = hex_to_rgba(c)
            valid.add((r, g, b))
    return valid


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hline(img: Image.Image, x1: int, x2: int, y: int, color_hex: str) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color_hex)


def vline(img: Image.Image, x: int, y1: int, y2: int, color_hex: str) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color_hex)


def rect_fill(draw: ImageDraw.ImageDraw, x1: int, y1: int, x2: int, y2: int, color_hex: str) -> None:
    draw.rectangle([x1, y1, x2, y2], fill=hex_to_rgba(color_hex))


def draw_fa_wicker_pack_chair() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PALETTE["wood"]       # 0..6: dark outline -> bright wood highlight
    S = PALETTE["straw"]      # 0..5: dark wicker outline -> bright straw highlight
    M = PALETTE["maple"]      # 0..5: dark leather outline -> warm oxblood highlight
    ST = PALETTE["steel"]     # 0..6: dark steel -> bright buckle glint
    PV = PALETTE["pavement"]  # 0..6: soft dark contact shadow shades
    AS = PALETTE["asphalt"]   # 0..5: deepest contact shadow shade

    # -------------------------------------------------------------------------
    # 0. OPAQUE CONTACT SHADOWS UNDER THE FOUR CHAIR FEET
    #    Open space is preserved between legs so all 4 chair legs read clearly.
    # -------------------------------------------------------------------------
    # Back-near leg contact shadow (x=10..13, foot at y=28) + subtle left overhang hint
    px(img, 7, 28, PV[1])
    px(img, 8, 28, PV[1])
    px(img, 9, 28, PV[0])
    hline(img, 9, 13, 29, AS[0])
    px(img, 8, 29, PV[1])
    px(img, 14, 28, PV[0])
    px(img, 14, 29, PV[0])
    px(img, 15, 29, PV[1])

    # Front-near leg contact shadow (x=22..25, foot at y=28)
    px(img, 21, 28, PV[1])
    px(img, 26, 28, PV[0])
    px(img, 27, 28, PV[1])
    hline(img, 22, 25, 29, AS[0])
    px(img, 26, 29, PV[0])

    # Back-far leg contact shadow (x=18..20, foot at y=24)
    px(img, 17, 24, PV[1])
    px(img, 21, 24, PV[0])
    hline(img, 18, 20, 25, AS[0])
    px(img, 21, 25, PV[1])

    # Front-far leg contact shadow (x=28..30, foot at y=24)
    px(img, 27, 24, PV[1])
    hline(img, 28, 29, 25, AS[0])
    px(img, 30, 25, PV[0])

    # -------------------------------------------------------------------------
    # 1. WOVEN WICKER BACKPACK BASKET (hanging behind backrest, x=1..15, y=4..22)
    #    Suspended well above the floor (bottom at y=22 vs near floor y=28).
    # -------------------------------------------------------------------------
    # Shaded rear-right wicker face behind the open chair backrest gaps
    rect_fill(draw, 10, 6, 15, 16, S[1])
    for ry in range(6, 17):
        for rx in range(10, 16):
            if (rx + ry) % 2 == 0:
                px(img, rx, ry, S[2])
    hline(img, 10, 15, 17, S[0])

    # 3/4 Top Plane of the wicker pack basket (woven lid, y=4..7)
    hline(img, 7, 14, 4, S[0])

    px(img, 5, 5, S[0])
    px(img, 6, 5, S[0])
    top_row_5 = [S[5], S[4], S[5], S[4], S[3], S[3], S[2]]
    for i, c in enumerate(top_row_5):
        px(img, 7 + i, 5, c)
    px(img, 14, 5, S[0])

    px(img, 3, 6, S[0])
    px(img, 4, 6, S[0])
    top_row_6 = [S[5], S[5], S[4], S[3], S[4], S[3], S[2], S[2]]
    for i, c in enumerate(top_row_6):
        px(img, 5 + i, 6, c)
    px(img, 13, 6, S[0])

    px(img, 2, 7, S[0])
    top_row_7 = [S[5], S[4], S[5], S[4], S[3], S[4], S[3], S[2], S[1]]
    for i, c in enumerate(top_row_7):
        px(img, 3 + i, 7, c)
    px(img, 12, 7, S[0])

    # Overhanging braided wicker lid rim (y=8) + under-rim shadow crease (y=9)
    px(img, 1, 8, S[0])
    rim_row = [S[5], S[3], S[5], S[3], S[4], S[2], S[4], S[2], S[1]]
    for i, c in enumerate(rim_row):
        px(img, 2 + i, 8, c)
    px(img, 11, 8, S[0])

    px(img, 1, 9, S[0])
    crease_row = [S[2], S[1], S[2], S[1], S[2], S[1], S[1], S[1]]
    for i, c in enumerate(crease_row):
        px(img, 2 + i, 9, c)
    px(img, 10, 9, S[0])

    # Woven wicker pack body (x=1..10, y=10..22) with staggered 2px reed weave
    for y in range(10, 20):
        px(img, 1, y, S[0])
        px(img, 10, y, S[0])
        for x in range(2, 10):
            phase = (x + (y % 2) * 2) % 3
            if x <= 5 and y <= 14:
                hi, mid, lo = S[5], S[4], S[2]
            elif x <= 7 and y <= 17:
                hi, mid, lo = S[4], S[3], S[2]
            else:
                hi, mid, lo = S[3], S[2], S[1]
            c = hi if phase == 2 else (mid if phase == 0 else lo)
            px(img, x, y, c)

    # Mid-body twined wicker structural rib (y=15)
    rib = [S[5], S[4], S[4], S[3], S[3], S[2], S[2], S[1]]
    for i, c in enumerate(rib):
        px(img, 2 + i, 15, c)

    # Rounded tapered bottom of the pack basket (y=20..22)
    px(img, 2, 20, S[0])
    bottom_weave = [S[3], S[3], S[2], S[3], S[2], S[1], S[1]]
    for i, c in enumerate(bottom_weave):
        px(img, 3 + i, 20, c)
    px(img, 10, 20, S[0])

    px(img, 2, 21, S[0])
    foot_rim = [S[3], S[2], S[3], S[2], S[1], S[1]]
    for i, c in enumerate(foot_rim):
        px(img, 3 + i, 21, c)
    px(img, 9, 21, S[0])

    hline(img, 3, 8, 22, S[0])

    # Small outer leather flap clasp on the pack lid (x=4..5, y=8..11)
    px(img, 4, 8, M[4])
    px(img, 5, 8, M[2])
    px(img, 4, 9, M[4])
    px(img, 5, 9, M[2])
    px(img, 4, 10, ST[5])
    px(img, 5, 10, M[1])
    px(img, 4, 11, M[3])
    px(img, 5, 11, M[0])

    # Lower leather strap anchor riveted to lower-right of wicker basket (x=8..9, y=17..19)
    px(img, 8, 17, M[0])
    px(img, 9, 17, M[2])
    px(img, 7, 18, M[0])
    px(img, 8, 18, M[4])
    px(img, 9, 18, M[2])
    px(img, 7, 19, M[0])
    px(img, 8, 19, M[2])
    px(img, 9, 19, M[1])
    px(img, 8, 20, M[0])
    px(img, 9, 20, M[0])

    # -------------------------------------------------------------------------
    # 2. FAR CHAIR LEGS & FAR BACKREST POST (x=18..20 and x=28..30)
    # -------------------------------------------------------------------------
    # Back-far leg below seat (x=18..20, y=20..24)
    vline(img, 18, 20, 24, W[0])
    px(img, 19, 21, W[1])
    px(img, 19, 22, W[3])
    px(img, 19, 23, W[2])
    px(img, 19, 24, W[0])
    vline(img, 20, 20, 24, W[0])

    # Front-far leg below seat (x=28..30, y=16..24)
    vline(img, 28, 17, 24, W[0])
    px(img, 29, 17, W[1])
    vline(img, 29, 18, 22, W[3])
    px(img, 29, 23, W[2])
    px(img, 29, 24, W[0])
    vline(img, 30, 16, 24, W[0])

    # Far backrest post above seat (x=18..20, y=2..14)
    hline(img, 18, 20, 2, W[0])
    px(img, 18, 3, W[0])
    px(img, 19, 3, W[6])
    px(img, 20, 3, W[0])
    vline(img, 18, 4, 14, W[0])
    vline(img, 19, 4, 8, W[5])
    vline(img, 19, 9, 14, W[4])
    vline(img, 20, 4, 14, W[0])

    # -------------------------------------------------------------------------
    # 3. WOODEN LADDER-BACK BACKREST SLATS (spanning x=12..18, y=3..14)
    # -------------------------------------------------------------------------
    # Top crest rail stepping up-right along 3/4 depth angle
    crest_steps = [
        (12, 5), (13, 5), (14, 5),
        (15, 4), (16, 4),
        (17, 3), (18, 3),
    ]
    for cx, cy in crest_steps:
        px(img, cx, cy, W[0])
        px(img, cx, cy + 1, W[6] if cx <= 15 else W[5])
        px(img, cx, cy + 2, W[5] if cx <= 15 else W[4])
        px(img, cx, cy + 3, W[4] if cx <= 15 else W[3])
        px(img, cx, cy + 4, W[0])

    # Middle horizontal slat with open gaps above and below
    mid_steps = [
        (12, 11), (13, 11), (14, 11),
        (15, 10), (16, 10),
        (17, 9), (18, 9),
    ]
    for cx, cy in mid_steps:
        px(img, cx, cy, W[0])
        px(img, cx, cy + 1, W[5] if cx <= 15 else W[4])
        px(img, cx, cy + 2, W[3])
        px(img, cx, cy + 3, W[0])

    # -------------------------------------------------------------------------
    # 4. TWO LEATHER SHOULDER STRAPS LOOPING OVER THE BACKREST (maple + steel)
    # -------------------------------------------------------------------------
    # Far shoulder strap (x=17..18, coming from basket top-back, over top rail)
    px(img, 15, 3, M[4])
    px(img, 16, 2, M[0])
    px(img, 17, 2, M[0])
    px(img, 18, 2, M[0])
    px(img, 16, 3, M[4])
    px(img, 17, 3, M[5])
    px(img, 18, 3, M[3])
    for sy in range(4, 13):
        if sy == 7:
            px(img, 17, sy, ST[6])
            px(img, 18, sy, ST[3])
        elif sy <= 6:
            px(img, 17, sy, M[4])
            px(img, 18, sy, M[2])
        else:
            px(img, 17, sy, M[3])
            px(img, 18, sy, M[1])
    # Tuck back through lower backrest gap toward basket
    px(img, 16, 13, M[2])
    px(img, 17, 13, M[1])

    # Near shoulder strap (x=13..14, coming from upper basket, over top rail)
    px(img, 10, 7, M[3])
    px(img, 11, 6, M[4])
    px(img, 12, 5, M[4])
    px(img, 13, 4, M[0])
    px(img, 14, 4, M[0])
    px(img, 13, 5, M[5])
    px(img, 14, 5, M[3])
    for sy in range(6, 16):
        if sy == 9:
            px(img, 13, sy, ST[6])
            px(img, 14, sy, ST[3])
        elif sy <= 8:
            px(img, 13, sy, M[4])
            px(img, 14, sy, M[2])
        else:
            px(img, 13, sy, M[3])
            px(img, 14, sy, M[1])
    # Tuck back under backrest toward lower basket anchor (x=8..9, y=17..19)
    px(img, 12, 16, M[2])
    px(img, 13, 16, M[1])
    px(img, 14, 16, M[0])

    # -------------------------------------------------------------------------
    # 5. WOODEN PLANK SEAT (3/4 top plane y=13..18 + side/front aprons y=15..20)
    # -------------------------------------------------------------------------
    # y=13: far outline of seat
    hline(img, 19, 29, 13, W[0])

    # y=14: far plank upper row
    px(img, 18, 14, W[0])
    hline(img, 19, 23, 14, W[6])
    hline(img, 24, 28, 14, W[5])
    px(img, 29, 14, W[4])
    px(img, 30, 14, W[0])

    # y=15: far plank lower row
    px(img, 16, 15, W[0])
    px(img, 17, 15, W[0])
    hline(img, 18, 24, 15, W[5])
    hline(img, 25, 27, 15, W[4])
    px(img, 28, 15, W[3])
    px(img, 29, 15, W[2])
    px(img, 30, 15, W[0])

    # y=16: horizontal plank joint seam across top plane + right shaded edge
    px(img, 14, 16, W[0])
    px(img, 15, 16, W[0])
    hline(img, 16, 24, 16, W[4])
    px(img, 18, 16, W[3])
    px(img, 23, 16, W[3])
    hline(img, 25, 26, 16, W[3])
    px(img, 27, 16, W[3])
    px(img, 28, 16, W[2])
    px(img, 29, 16, W[0])

    # y=17: near plank upper row
    px(img, 13, 17, W[0])
    hline(img, 14, 20, 17, W[6])
    hline(img, 21, 25, 17, W[5])
    px(img, 26, 17, W[3])
    px(img, 27, 17, W[2])
    px(img, 28, 17, W[0])

    # y=18: near plank top-front highlight bevel
    hline(img, 13, 23, 18, W[6])
    px(img, 24, 18, W[5])
    px(img, 25, 18, W[3])
    px(img, 26, 18, W[2])
    px(img, 27, 18, W[0])

    # y=19: vertical near-side wooden apron
    hline(img, 13, 20, 19, W[4])
    hline(img, 21, 24, 19, W[3])
    px(img, 25, 19, W[2])
    px(img, 26, 19, W[0])

    # y=20: bottom outline of seat apron
    hline(img, 13, 25, 20, W[0])

    # -------------------------------------------------------------------------
    # 6. NEAR CHAIR LEGS & NEAR BACKREST POST (x=10..13 and x=22..25)
    # -------------------------------------------------------------------------
    # Near backrest post (x=10..12, y=5..20) seamlessly joining back-near leg
    hline(img, 10, 12, 5, W[0])
    px(img, 10, 6, W[0])
    px(img, 11, 6, W[6])
    px(img, 12, 6, W[5])

    vline(img, 10, 7, 28, W[0])
    vline(img, 11, 7, 11, W[6])
    vline(img, 11, 12, 20, W[5])
    vline(img, 12, 7, 15, W[4])
    vline(img, 12, 16, 17, W[3])
    vline(img, 12, 18, 20, W[4])

    # Back-near leg below seat (x=10..13, y=21..28)
    px(img, 11, 21, W[4])
    px(img, 12, 21, W[2])
    vline(img, 11, 22, 25, W[5])
    vline(img, 11, 26, 27, W[4])
    vline(img, 12, 22, 25, W[3])
    vline(img, 12, 26, 27, W[2])
    vline(img, 13, 21, 28, W[0])
    hline(img, 10, 13, 28, W[0])

    # Front-near leg below seat (x=22..25, y=21..28)
    vline(img, 22, 21, 28, W[0])
    px(img, 23, 21, W[3])
    px(img, 24, 21, W[1])
    vline(img, 23, 22, 25, W[5])
    vline(img, 23, 26, 27, W[4])
    vline(img, 24, 22, 25, W[3])
    vline(img, 24, 26, 27, W[2])
    vline(img, 25, 21, 28, W[0])
    hline(img, 22, 25, 28, W[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], valid_rgbs: set[tuple[int, int, int]]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in valid_rgbs:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    valid_rgbs = build_valid_rgb_set()
    sprite = draw_fa_wicker_pack_chair()
    validate_sprite(sprite, (32, 32), valid_rgbs)

    out_path = os.path.join(out_dir, "fa-wicker-pack-chair.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()