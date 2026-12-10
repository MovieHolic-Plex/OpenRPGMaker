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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {ramp: [hex_to_rgb(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for cols in PAL.values() for rgb in cols}


def px(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img, x0, x1, y, rgb):
    for x in range(x0, x1 + 1):
        px(img, x, y, rgb)


def vline(img, x, y0, y1, rgb):
    for y in range(y0, y1 + 1):
        px(img, x, y, rgb)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_clamshell_camp_basket():
    """32x32 closed rectangular wicker picnic basket with two flat lids meeting
    at a center hinge, a single arched handle on top, and a checked cloth corner
    poking out the right side."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    C = PAL["cha"]
    S = PAL["steel"]
    R = PAL["red"]
    CR = PAL["cream"]
    A = PAL["asphalt"]

    # 1. Opaque ground contact shadow
    px(img, 25, 28, A[1])
    px(img, 4, 29, A[1])
    hline(img, 5, 25, 29, A[0])
    px(img, 26, 29, A[1])
    hline(img, 6, 25, 30, A[1])

    # 2. Rectangular woven wicker lower basket body (X=4..25, Y=20..28)
    vline(img, 4, 20, 27, C[0])
    vline(img, 25, 20, 27, C[0])
    hline(img, 5, 24, 28, C[0])

    # Cast shadow directly beneath overhanging closed lids (Y=20)
    hline(img, 5, 13, 20, C[2])
    px(img, 14, 20, C[1])
    px(img, 15, 20, C[0])
    hline(img, 16, 24, 20, C[1])

    # Woven wicker front wall (X=5..24, Y=21..26)
    for y in range(21, 27):
        for x in range(5, 25):
            if x <= 10:
                base = 5
            elif x <= 17:
                base = 4
            else:
                base = 3
            if y >= 25:
                base -= 1

            phase = (x + (y % 2) * 2) % 4
            if phase in (0, 1):
                idx = min(7, base + 1)
                if x <= 9 and y <= 23 and phase == 0:
                    idx = min(7, idx + 1)
            elif phase == 2:
                idx = base
            else:
                idx = max(1, base - 1)

            if x == 5 and y <= 23:
                idx = min(7, idx + 1)
            elif x == 24:
                idx = max(1, idx - 1)

            px(img, x, y, C[idx])

    # Braided wicker bottom base trim (Y=27)
    for x in range(5, 25):
        if x <= 13:
            idx = 5 if x % 2 == 0 else 4
        elif x <= 19:
            idx = 4 if x % 2 == 0 else 3
        else:
            idx = 3 if x % 2 == 0 else 2
        px(img, x, 27, C[idx])

    # 3. Two closed flat wicker lids meeting at a center hinge (X=3..26, Y=10..19)
    hline(img, 5, 24, 10, C[0])

    # Back bevel row (Y=11, slight 1px perspective taper)
    px(img, 4, 11, C[0])
    hline(img, 5, 13, 11, C[7])
    px(img, 14, 11, C[2])
    px(img, 15, 11, C[0])
    hline(img, 16, 24, 11, C[6])
    px(img, 25, 11, C[0])

    # Lid side outlines
    vline(img, 3, 12, 18, C[0])
    vline(img, 26, 12, 18, C[0])

    # Left flat lid top surface (X=4..13, Y=12..17)
    for y in range(12, 18):
        for x in range(4, 14):
            if x == 4:
                idx = 7
            elif x == 13:
                idx = 5
            elif y == 17:
                idx = 6
            else:
                phase = (x + (y % 2) * 2) % 4
                if phase == 0 and x <= 9 and y <= 14:
                    idx = 7
                elif phase in (0, 1):
                    idx = 6
                else:
                    idx = 5
            px(img, x, y, C[idx])

    # Center split seam (X=14..15)
    vline(img, 14, 12, 18, C[2])
    vline(img, 15, 12, 18, C[0])

    # Right flat lid top surface (X=16..25, Y=12..17)
    for y in range(12, 18):
        for x in range(16, 26):
            if x == 16:
                idx = 6
            elif x == 25:
                idx = 4
            elif y == 17:
                idx = 5
            else:
                phase = (x + (y % 2) * 2) % 4
                if phase == 0 and x <= 20 and y <= 14:
                    idx = 6
                elif phase in (0, 1):
                    idx = 5
                else:
                    idx = 4
            px(img, x, y, C[idx])

    # Two center steel hinges joining the left and right flat lids (X=13..16)
    for hy in (12, 15):
        px(img, 13, hy, S[6])
        px(img, 14, hy, S[1])
        px(img, 15, hy, S[5])
        px(img, 16, hy, S[0])
        px(img, 13, hy + 1, S[0])
        px(img, 14, hy + 1, S[0])
        px(img, 15, hy + 1, S[3])
        px(img, 16, hy + 1, S[0])

    # Front thickness & split lip of the two flat closed lids (Y=18..19)
    hline(img, 4, 8, 18, C[7])
    hline(img, 9, 12, 18, C[6])
    px(img, 13, 18, C[4])
    px(img, 14, 18, C[1])
    px(img, 15, 18, C[0])
    hline(img, 16, 19, 18, C[6])
    hline(img, 20, 23, 18, C[5])
    hline(img, 24, 25, 18, C[4])
    hline(img, 4, 25, 19, C[0])

    # 4. Red-and-cream checked cloth corner poking out the right side (X=23..30, Y=17..25)
    px(img, 22, 19, C[0])
    px(img, 22, 20, C[1])
    px(img, 22, 21, C[1])
    px(img, 23, 22, C[1])
    px(img, 23, 23, C[1])
    px(img, 24, 24, C[1])
    px(img, 25, 25, C[0])

    cloth_spans = {
        17: (26, 28),
        18: (24, 29),
        19: (23, 30),
        20: (23, 30),
        21: (23, 30),
        22: (24, 29),
        23: (25, 29),
        24: (26, 28),
        25: (27, 27),
    }
    for y, (xl, xr) in cloth_spans.items():
        for x in range(xl, xr + 1):
            is_top = (y == 17) or (y == 18 and x in (24, 25, 29)) or (y == 19 and x in (23, 30))
            is_side = (x == xl) or (x == xr)
            is_bot = (y == 25) or (y == 24 and x in (26, 28))
            if is_top or is_side or is_bot:
                px(img, x, y, R[0])
            else:
                gx = ((x - 24) // 2) % 2
                gy = ((y - 18) // 2) % 2
                shaded = (x >= 28) or (y >= 22)
                if gx == 0 and gy == 0:
                    col = CR[5] if shaded else CR[6]
                elif gx != gy:
                    col = R[3] if shaded else R[4]
                else:
                    col = R[1] if shaded else R[2]
                px(img, x, y, col)

    # 5. Single arched wicker handle on top (X=6..23, Y=2..14) with clear gap below arch
    hline(img, 11, 18, 2, C[0])

    px(img, 9, 3, C[0])
    px(img, 10, 3, C[0])
    hline(img, 11, 14, 3, C[7])
    hline(img, 15, 18, 3, C[6])
    px(img, 13, 3, C[5])
    px(img, 16, 3, C[5])
    px(img, 19, 3, C[0])
    px(img, 20, 3, C[0])

    px(img, 8, 4, C[0])
    px(img, 9, 4, C[7])
    px(img, 10, 4, C[6])
    hline(img, 11, 14, 4, C[5])
    hline(img, 15, 18, 4, C[4])
    px(img, 19, 4, C[5])
    px(img, 20, 4, C[5])
    px(img, 21, 4, C[0])

    px(img, 7, 5, C[0])
    px(img, 8, 5, C[7])
    px(img, 9, 5, C[6])
    px(img, 10, 5, C[4])
    hline(img, 11, 18, 5, C[0])
    px(img, 19, 5, C[3])
    px(img, 20, 5, C[4])
    px(img, 21, 5, C[5])
    px(img, 22, 5, C[0])

    px(img, 6, 6, C[0])
    px(img, 7, 6, C[7])
    px(img, 8, 6, C[6])
    px(img, 9, 6, C[4])
    px(img, 10, 6, C[0])
    px(img, 19, 6, C[0])
    px(img, 20, 6, C[3])
    px(img, 21, 6, C[4])
    px(img, 22, 6, C[5])
    px(img, 23, 6, C[0])

    for y in range(7, 13):
        px(img, 6, y, C[0])
        px(img, 7, y, C[7] if y <= 8 else C[6])
        px(img, 8, y, C[5] if y <= 9 else C[4])
        px(img, 9, y, C[0])

        px(img, 20, y, C[0])
        px(img, 21, y, C[3] if y <= 9 else C[2])
        px(img, 22, y, C[5] if y <= 8 else C[4])
        px(img, 23, y, C[0])

    # Steel handle mounting brackets on the lids (Y=13..14)
    px(img, 6, 13, S[0])
    px(img, 7, 13, S[6])
    px(img, 8, 13, S[4])
    px(img, 9, 13, S[0])
    hline(img, 6, 8, 14, S[0])
    px(img, 9, 14, C[3])

    px(img, 20, 13, S[0])
    px(img, 21, 13, S[5])
    px(img, 22, 13, S[3])
    px(img, 23, 13, S[0])
    hline(img, 20, 23, 14, S[0])

    return img


def draw_crescent_pack_pillow():
    """32x16 U-shaped travel neck pillow in green canvas with stitched seams
    and a small strap and buckle across the open ends, seen from 3/4 above at
    a slight angle; strictly no red or meat colors."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    M = PAL["midori"]
    A = PAL["asphalt"]
    S = PAL["steel"]

    # 1. Opaque ground contact shadow
    px(img, 11, 7, A[1])
    px(img, 20, 7, A[1])
    px(img, 27, 12, A[1])
    hline(img, 22, 25, 13, A[0])
    hline(img, 26, 27, 13, A[1])
    px(img, 11, 13, A[1])
    hline(img, 6, 9, 14, A[0])
    hline(img, 10, 11, 14, A[1])

    # 2. U-shaped green canvas pillow body with open transparent central neck hole
    # Y=1: Back outer arch outline
    hline(img, 7, 23, 1, M[0])

    # Y=2: Back arch upper top plane
    hline(img, 5, 6, 2, M[0])
    hline(img, 7, 12, 2, M[6])
    hline(img, 13, 20, 2, M[5])
    hline(img, 21, 23, 2, M[4])
    hline(img, 24, 26, 2, M[0])

    # Y=3: Back arch main top plane with subtle radial gather creases
    px(img, 4, 3, M[0])
    hline(img, 5, 10, 3, M[6])
    hline(img, 11, 21, 3, M[5])
    hline(img, 22, 26, 3, M[4])
    px(img, 27, 3, M[0])
    px(img, 13, 3, M[3])
    px(img, 19, 3, M[3])

    # Y=4: Left/right shoulders + stitched piping seam along inner back rim
    px(img, 3, 4, M[0])
    hline(img, 4, 7, 4, M[6])
    hline(img, 8, 10, 4, M[5])
    for x in range(11, 22):
        px(img, x, 4, M[7] if x % 2 == 0 else M[3])
    hline(img, 22, 26, 4, M[4])
    px(img, 27, 4, M[2])
    px(img, 28, 4, M[0])

    # Y=5: Side curves + shaded vertical inner front wall of back arch
    px(img, 2, 5, M[0])
    px(img, 3, 5, M[7])
    hline(img, 4, 6, 5, M[6])
    hline(img, 7, 9, 5, M[5])
    px(img, 10, 5, M[3])
    hline(img, 11, 15, 5, M[2])
    hline(img, 16, 19, 5, M[1])
    hline(img, 20, 21, 5, M[2])
    px(img, 22, 5, M[3])
    hline(img, 23, 25, 5, M[4])
    px(img, 26, 5, M[3])
    px(img, 27, 5, M[7])
    px(img, 28, 5, M[1])
    px(img, 29, 5, M[0])

    # Y=6: Side arms + bottom inner outline of back arch
    px(img, 2, 6, M[0])
    px(img, 3, 6, M[3])
    hline(img, 4, 6, 6, M[6])
    hline(img, 7, 8, 6, M[5])
    px(img, 9, 6, M[7])
    px(img, 10, 6, M[2])
    hline(img, 11, 20, 6, M[0])
    px(img, 21, 6, M[2])
    px(img, 22, 6, M[7])
    hline(img, 23, 26, 6, M[4])
    px(img, 27, 6, M[2])
    px(img, 28, 6, M[1])
    px(img, 29, 6, M[0])

    # Y=7: Left arm (X=2..10), transparent neck hole (X=11..20), Right arm (X=21..29)
    px(img, 2, 7, M[0])
    px(img, 3, 7, M[7])
    hline(img, 4, 5, 7, M[6])
    hline(img, 6, 7, 7, M[5])
    px(img, 8, 7, M[3])
    px(img, 9, 7, M[1])
    px(img, 10, 7, M[0])

    px(img, 21, 7, M[0])
    px(img, 22, 7, M[1])
    px(img, 23, 7, M[3])
    hline(img, 24, 26, 7, M[4])
    px(img, 27, 7, M[7])
    px(img, 28, 7, M[1])
    px(img, 29, 7, M[0])

    # Y=8: Left arm (X=2..10), transparent neck hole (X=11..20), Right arm (X=21..29)
    px(img, 2, 8, M[0])
    px(img, 3, 8, M[3])
    px(img, 4, 8, M[6])
    hline(img, 5, 7, 8, M[5])
    px(img, 8, 8, M[7])
    px(img, 9, 8, M[2])
    px(img, 10, 8, M[0])

    px(img, 21, 8, M[0])
    px(img, 22, 8, M[2])
    px(img, 23, 8, M[7])
    hline(img, 24, 26, 8, M[4])
    px(img, 27, 8, M[2])
    px(img, 28, 8, M[1])
    px(img, 29, 8, M[0])

    # Y=9: Left arm lower top plane (X=2..11), neck hole (X=12..19), Right tip stitched seam (X=20..28)
    px(img, 2, 9, M[0])
    px(img, 3, 9, M[7])
    hline(img, 4, 8, 9, M[5])
    px(img, 9, 9, M[7])
    px(img, 10, 9, M[2])
    px(img, 11, 9, M[0])

    px(img, 20, 9, M[0])
    for x in range(21, 28):
        px(img, x, 9, M[7] if x % 2 == 0 else M[3])
    px(img, 28, 9, M[0])

    # Y=10: Left tip stitched front seam (X=3..11), Right tip shaded front face (X=20..28)
    px(img, 3, 10, M[0])
    for x in range(4, 11):
        px(img, x, 10, M[7] if x % 2 == 1 else M[3])
    px(img, 11, 10, M[0])

    px(img, 20, 10, M[0])
    hline(img, 21, 24, 10, M[2])
    hline(img, 25, 27, 10, M[1])
    px(img, 28, 10, M[0])

    # Y=11: Left tip front vertical wall (X=3..11), Right tip lower front wall (X=20..27)
    px(img, 3, 11, M[0])
    hline(img, 4, 7, 11, M[3])
    hline(img, 8, 9, 11, M[2])
    px(img, 10, 11, M[1])
    px(img, 11, 11, M[0])

    px(img, 20, 11, M[0])
    hline(img, 21, 23, 11, M[2])
    hline(img, 24, 26, 11, M[1])
    px(img, 27, 11, M[0])

    # Y=12: Left tip lower front wall (X=4..11), Right tip bottom outline (X=20..26)
    px(img, 4, 12, M[0])
    hline(img, 5, 7, 12, M[2])
    hline(img, 8, 10, 12, M[1])
    px(img, 11, 12, M[0])

    hline(img, 20, 26, 12, M[0])

    # Y=13: Left tip bottom outline (X=5..10)
    hline(img, 5, 10, 13, M[0])

    # 3. Small dark webbing strap and steel buckle bridging the open U-ends (X=11..20, Y=10..13)
    px(img, 11, 11, A[2])
    hline(img, 12, 13, 10, A[0])
    px(img, 12, 11, A[4])
    px(img, 13, 11, A[3])
    hline(img, 12, 13, 12, A[0])

    hline(img, 18, 19, 10, A[0])
    px(img, 18, 11, A[3])
    px(img, 19, 11, A[2])
    hline(img, 18, 19, 12, A[0])
    px(img, 20, 11, A[1])

    hline(img, 15, 16, 10, S[0])
    px(img, 14, 11, S[0])
    px(img, 15, 11, S[6])
    px(img, 16, 11, S[4])
    px(img, 17, 11, S[0])
    px(img, 14, 12, S[0])
    px(img, 15, 12, S[5])
    px(img, 16, 12, S[2])
    px(img, 17, 12, S[0])
    hline(img, 15, 16, 13, S[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-clamshell-camp-basket", (32, 32), draw_clamshell_camp_basket()),
        ("fa-crescent-pack-pillow", (32, 16), draw_crescent_pack_pillow()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()