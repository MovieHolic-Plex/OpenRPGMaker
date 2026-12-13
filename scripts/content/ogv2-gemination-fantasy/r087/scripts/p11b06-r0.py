import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def rgba(ramp, idx):
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def hspan(px, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        px[x, y] = color


def rect_fill(px, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px[x, y] = color


def draw_rice_scoop_chair():
    """32x32 3/4 top-down low wooden chair seen from the side:
    wide shallow red rice-scoop seat on four wooden block feet, cream seat cushion
    nestled in the scoop bowl, and the scoop's flat broad handle rising up on the
    right as the backrest slat."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow on the floor beneath feet and scoop seat
    hspan(px, 26, 5, 24, rgba("asphalt", 1))
    hspan(px, 27, 4, 25, rgba("asphalt", 1))
    hspan(px, 27, 6, 23, rgba("asphalt", 0))
    hspan(px, 28, 4, 25, rgba("asphalt", 1))
    hspan(px, 28, 6, 23, rgba("asphalt", 0))
    hspan(px, 29, 5, 23, rgba("asphalt", 1))
    hspan(px, 29, 7, 21, rgba("asphalt", 0))
    hspan(px, 30, 7, 11, rgba("asphalt", 1))
    hspan(px, 30, 17, 21, rgba("asphalt", 1))

    # 2. Recessed back wooden block feet (back-left and back-right)
    rect_fill(px, 4, 21, 8, 26, rgba("wood", 0))
    for y in range(22, 26):
        px[5, y] = rgba("wood", 2)
        px[6, y] = rgba("wood", 1)
        px[7, y] = rgba("wood", 1)

    rect_fill(px, 21, 21, 25, 26, rgba("wood", 0))
    for y in range(22, 26):
        px[22, y] = rgba("wood", 2)
        px[23, y] = rgba("wood", 1)
        px[24, y] = rgba("wood", 1)

    # 3. Prominent front wooden block feet (front-left and front-right)
    # Front-left foot (x=7..11, y=23..29)
    rect_fill(px, 7, 23, 11, 29, rgba("wood", 0))
    px[8, 24] = rgba("wood", 2)
    px[9, 24] = rgba("wood", 2)
    px[10, 24] = rgba("wood", 1)
    for y in range(25, 29):
        px[8, y] = rgba("wood", 5 if y < 28 else 4)
        px[9, y] = rgba("wood", 4 if y < 28 else 3)
        px[10, y] = rgba("wood", 2 if y < 27 else 1)

    # Front-right foot (x=17..21, y=23..29)
    rect_fill(px, 17, 23, 21, 29, rgba("wood", 0))
    px[18, 24] = rgba("wood", 2)
    px[19, 24] = rgba("wood", 2)
    px[20, 24] = rgba("wood", 1)
    for y in range(25, 29):
        px[18, y] = rgba("wood", 4 if y < 28 else 3)
        px[19, y] = rgba("wood", 3 if y < 28 else 2)
        px[20, y] = rgba("wood", 1)

    # 4. Deep red wooden rice-scoop bowl (wide shallow paddle seat)
    # Top plane & concave rim (y=13..20)
    hspan(px, 13, 8, 18, rgba("maple", 0))

    hspan(px, 14, 5, 20, rgba("maple", 4))
    px[5, 14] = rgba("maple", 0)
    px[6, 14] = rgba("maple", 5)
    px[7, 14] = rgba("maple", 5)
    px[20, 14] = rgba("maple", 0)

    hspan(px, 15, 3, 21, rgba("maple", 3))
    px[3, 15] = rgba("maple", 0)
    hspan(px, 15, 4, 6, rgba("maple", 5))
    px[20, 15] = rgba("maple", 4)
    px[21, 15] = rgba("maple", 0)

    for y in (16, 17):
        hspan(px, y, 2, 22, rgba("maple", 2))
        px[2, y] = rgba("maple", 0)
        px[3, y] = rgba("maple", 5)
        px[4, y] = rgba("maple", 4)
        px[5, y] = rgba("maple", 4 if y == 16 else 3)
        px[21, y] = rgba("maple", 3)
        px[22, y] = rgba("maple", 0)

    hspan(px, 18, 2, 22, rgba("maple", 2))
    px[2, 18] = rgba("maple", 0)
    px[3, 18] = rgba("maple", 4)
    px[4, 18] = rgba("maple", 4)
    px[5, 18] = rgba("maple", 3)
    px[20, 18] = rgba("maple", 3)
    px[21, 18] = rgba("maple", 3)
    px[22, 18] = rgba("maple", 0)

    # Front rim of shallow scoop visible in front of the cushion
    hspan(px, 19, 2, 22, rgba("maple", 4))
    px[2, 19] = rgba("maple", 0)
    px[3, 19] = rgba("maple", 3)
    hspan(px, 19, 7, 15, rgba("maple", 5))
    px[20, 19] = rgba("maple", 3)
    px[21, 19] = rgba("maple", 2)
    px[22, 19] = rgba("maple", 0)

    # Curved front/side belly thickness of the shallow wooden scoop (y=20..24)
    hspan(px, 20, 3, 22, rgba("maple", 3))
    px[3, 20] = rgba("maple", 0)
    hspan(px, 20, 5, 13, rgba("maple", 4))
    hspan(px, 20, 18, 20, rgba("maple", 2))
    px[21, 20] = rgba("maple", 1)
    px[22, 20] = rgba("maple", 0)

    hspan(px, 21, 4, 22, rgba("maple", 2))
    px[4, 21] = rgba("maple", 0)
    hspan(px, 21, 5, 12, rgba("maple", 3))
    hspan(px, 21, 7, 10, rgba("maple", 4))  # subtle lacquer wood sheen
    hspan(px, 21, 18, 21, rgba("maple", 1))
    px[22, 21] = rgba("maple", 0)

    hspan(px, 22, 5, 21, rgba("maple", 2))
    px[5, 22] = rgba("maple", 0)
    hspan(px, 22, 6, 10, rgba("maple", 3))
    hspan(px, 22, 16, 20, rgba("maple", 1))
    px[21, 22] = rgba("maple", 0)

    hspan(px, 23, 6, 20, rgba("maple", 1))
    px[6, 23] = rgba("maple", 0)
    hspan(px, 23, 7, 10, rgba("maple", 2))
    px[20, 23] = rgba("maple", 0)

    hspan(px, 24, 7, 19, rgba("maple", 0))

    # 5. Broad flat rice-scoop handle curving up from right side as backrest slat
    # Top rounded flat edge of paddle handle (y=2..4)
    hspan(px, 2, 23, 27, rgba("maple", 0))

    px[22, 3] = rgba("maple", 0)
    hspan(px, 3, 23, 26, rgba("maple", 5))
    px[27, 3] = rgba("maple", 4)
    px[28, 3] = rgba("maple", 0)

    px[21, 4] = rgba("maple", 0)
    hspan(px, 4, 22, 25, rgba("maple", 5))
    px[26, 4] = rgba("maple", 4)
    px[27, 4] = rgba("maple", 2)
    px[28, 4] = rgba("maple", 0)

    # Upper broad flat handle slat (y=5..8)
    for y in range(5, 9):
        px[21, y] = rgba("maple", 0)
        px[22, y] = rgba("maple", 5)
        hspan(px, y, 23, 25, rgba("maple", 4))
        px[26, y] = rgba("maple", 3)
        px[27, y] = rgba("maple", 1)
        px[28, y] = rgba("maple", 0)
    px[24, 6] = rgba("maple", 3)
    px[24, 7] = rgba("maple", 3)

    # Mid handle slat tapering gently toward scoop neck (y=9..12)
    for y in range(9, 13):
        px[20, y] = rgba("maple", 0)
        px[21, y] = rgba("maple", 5 if y < 11 else 4)
        hspan(px, y, 22, 24, rgba("maple", 4 if y < 12 else 3))
        px[25, y] = rgba("maple", 3 if y < 12 else 2)
        px[26, y] = rgba("maple", 1)
        px[27, y] = rgba("maple", 0)
    px[23, 10] = rgba("maple", 3)
    px[22, 12] = rgba("maple", 4)

    # Lower curved neck smoothly joining the scoop seat bowl (y=13..20)
    px[19, 13] = rgba("maple", 0)
    px[20, 13] = rgba("maple", 4)
    hspan(px, 13, 21, 23, rgba("maple", 3))
    px[24, 13] = rgba("maple", 2)
    px[25, 13] = rgba("maple", 1)
    px[26, 13] = rgba("maple", 0)

    for y in (14, 15):
        px[19, y] = rgba("maple", 4)
        px[20, y] = rgba("maple", 4 if y == 14 else 3)
        hspan(px, y, 21, 23, rgba("maple", 3))
        px[24, y] = rgba("maple", 2)
        px[25, y] = rgba("maple", 1)
        px[26, y] = rgba("maple", 0)

    for y in (16, 17, 18):
        px[20, y] = rgba("maple", 2)
        hspan(px, y, 21, 22, rgba("maple", 3))
        px[23, y] = rgba("maple", 2)
        px[24, y] = rgba("maple", 1)
        px[25, y] = rgba("maple", 0)

    px[21, 19] = rgba("maple", 2)
    px[22, 19] = rgba("maple", 2)
    px[23, 19] = rgba("maple", 1)
    px[24, 19] = rgba("maple", 0)

    px[21, 20] = rgba("maple", 1)
    px[22, 20] = rgba("maple", 1)
    px[23, 20] = rgba("maple", 0)

    # 6. Plump low cream cushion nestled flat in the scoop seat bowl (x=6..19, y=13..18)
    hspan(px, 13, 8, 17, rgba("cream", 0))

    px[7, 14] = rgba("cream", 0)
    hspan(px, 14, 8, 11, rgba("cream", 6))
    hspan(px, 14, 12, 16, rgba("cream", 5))
    px[17, 14] = rgba("cream", 4)
    px[18, 14] = rgba("cream", 0)

    px[6, 15] = rgba("cream", 0)
    hspan(px, 15, 7, 9, rgba("cream", 6))
    hspan(px, 15, 10, 11, rgba("cream", 5))
    px[12, 15] = rgba("cream", 3)  # center cushion tuft dimple
    px[13, 15] = rgba("cream", 4)
    hspan(px, 15, 14, 16, rgba("cream", 5))
    hspan(px, 15, 17, 18, rgba("cream", 4))
    px[19, 15] = rgba("cream", 0)

    px[6, 16] = rgba("cream", 0)
    hspan(px, 16, 7, 15, rgba("cream", 5))
    px[12, 16] = rgba("cream", 6)
    hspan(px, 16, 16, 18, rgba("cream", 4))
    px[19, 16] = rgba("cream", 0)

    px[6, 17] = rgba("cream", 0)
    hspan(px, 17, 7, 9, rgba("cream", 4))
    hspan(px, 17, 10, 15, rgba("cream", 3))
    hspan(px, 17, 16, 18, rgba("cream", 2))
    px[19, 17] = rgba("cream", 0)

    hspan(px, 18, 7, 18, rgba("cream", 0))

    return img


def draw_plum_blossom_candle():
    """16x16 3/4 top-down short white pillar candle standing on a small brass dish
    with a single 5-petal pink plum blossom carved on its front face and a lit flame."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow on floor (y=14..15)
    px[2, 14] = rgba("asphalt", 1)
    px[13, 14] = rgba("asphalt", 1)
    hspan(px, 15, 3, 12, rgba("asphalt", 1))
    hspan(px, 15, 5, 10, rgba("asphalt", 0))

    # 2. Small antique brass dish (y=11..14, x=1..14)
    px[2, 11] = rgba("yellow", 0)
    px[13, 11] = rgba("yellow", 0)

    px[1, 12] = rgba("yellow", 0)
    px[2, 12] = rgba("yellow", 4)
    px[3, 12] = rgba("yellow", 1)
    px[12, 12] = rgba("yellow", 1)
    px[13, 12] = rgba("yellow", 3)
    px[14, 12] = rgba("yellow", 0)

    px[1, 13] = rgba("yellow", 0)
    px[2, 13] = rgba("yellow", 3)
    hspan(px, 13, 3, 4, rgba("yellow", 4))
    hspan(px, 13, 5, 6, rgba("yellow", 5))
    hspan(px, 13, 7, 9, rgba("yellow", 3))
    hspan(px, 13, 10, 11, rgba("yellow", 2))
    hspan(px, 13, 12, 13, rgba("yellow", 1))
    px[14, 13] = rgba("yellow", 0)

    px[3, 14] = rgba("yellow", 0)
    hspan(px, 14, 4, 6, rgba("yellow", 2))
    hspan(px, 14, 7, 9, rgba("yellow", 1))
    hspan(px, 14, 10, 12, rgba("yellow", 0))

    # 3. Short white pillar candle top plane & cylinder body (x=3..12, y=3..12)
    # Top back outline behind flame
    px[4, 3] = rgba("white", 0)
    px[5, 3] = rgba("white", 0)
    px[10, 3] = rgba("white", 0)
    px[11, 3] = rgba("white", 0)

    # Top plane with warm recessed wax pool around wick (y=4..6)
    px[3, 4] = rgba("white", 0)
    px[4, 4] = rgba("white", 5)
    px[5, 4] = rgba("white", 6)
    px[6, 4] = rgba("cream", 6)
    px[7, 4] = rgba("darkwood", 1)  # wick
    px[8, 4] = rgba("cream", 5)
    px[9, 4] = rgba("white", 5)
    px[10, 4] = rgba("white", 4)
    px[11, 4] = rgba("white", 3)
    px[12, 4] = rgba("white", 0)

    px[3, 5] = rgba("white", 0)
    px[4, 5] = rgba("white", 6)
    px[5, 5] = rgba("white", 5)
    px[6, 5] = rgba("cream", 5)
    px[7, 5] = rgba("cream", 4)
    px[8, 5] = rgba("cream", 5)
    px[9, 5] = rgba("white", 5)
    px[10, 5] = rgba("white", 4)
    px[11, 5] = rgba("white", 3)
    px[12, 5] = rgba("white", 0)

    px[3, 6] = rgba("white", 0)
    px[4, 6] = rgba("white", 5)
    hspan(px, 6, 5, 8, rgba("white", 6))
    hspan(px, 6, 9, 10, rgba("white", 5))
    px[11, 6] = rgba("white", 3)
    px[12, 6] = rgba("white", 0)

    # Front cylinder face shaded top-left to right (y=7..11)
    for y in range(7, 12):
        px[3, y] = rgba("white", 0)
        px[4, y] = rgba("white", 5 if y < 11 else 4)
        px[5, y] = rgba("white", 6 if y < 11 else 5)
        px[6, y] = rgba("white", 5)
        px[7, y] = rgba("white", 5 if y < 9 else 4)
        px[8, y] = rgba("white", 4)
        px[9, y] = rgba("white", 4 if y < 11 else 3)
        px[10, y] = rgba("white", 3)
        px[11, y] = rgba("white", 2)
        px[12, y] = rgba("white", 0)

    # Curved candle bottom seated inside brass dish well (y=12)
    px[4, 12] = rgba("white", 1)
    px[5, 12] = rgba("white", 4)
    px[6, 12] = rgba("white", 4)
    px[7, 12] = rgba("white", 3)
    px[8, 12] = rgba("white", 3)
    px[9, 12] = rgba("white", 2)
    px[10, 12] = rgba("white", 2)
    px[11, 12] = rgba("white", 0)

    # 4. Carved 5-petal rose-pink plum blossom on the candle front face
    px[7, 7] = rgba("pink", 4)   # top petal
    px[5, 8] = rgba("pink", 4)   # upper-left petal tip
    px[6, 8] = rgba("pink", 3)
    px[7, 8] = rgba("pink", 3)
    px[8, 8] = rgba("pink", 3)
    px[9, 8] = rgba("pink", 2)   # upper-right petal tip
    px[6, 9] = rgba("pink", 3)
    px[7, 9] = rgba("yellow", 4)  # golden stamen center
    px[8, 9] = rgba("pink", 2)
    px[6, 10] = rgba("pink", 3)  # lower-left petal
    px[8, 10] = rgba("pink", 1)  # shaded lower-right petal

    # 5. Lit flame above the wick (y=0..3)
    px[7, 0] = rgba("orange", 3)
    px[7, 1] = rgba("yellow", 4)
    px[8, 1] = rgba("orange", 3)
    px[6, 2] = rgba("orange", 3)
    px[7, 2] = rgba("yellow", 5)
    px[8, 2] = rgba("yellow", 4)
    px[9, 2] = rgba("orange", 2)
    px[6, 3] = rgba("orange", 2)
    px[7, 3] = rgba("yellow", 5)
    px[8, 3] = rgba("yellow", 4)
    px[9, 3] = rgba("orange", 1)

    return img


def validate_and_save(img, expected_size, out_path):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")

    img.save(out_path, format="PNG")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-rice-scoop-chair", (32, 32), draw_rice_scoop_chair()),
        ("fa-temple-plum-blossom-candle", (16, 16), draw_plum_blossom_candle()),
    ]

    for sprite_id, size, img in sprites:
        validate_and_save(img, size, os.path.join(out_dir, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()