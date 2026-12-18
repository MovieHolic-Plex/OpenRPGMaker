import os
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def draw_bucket_shadow(px, dx: int) -> None:
    # Soft multi-step opaque contact shadow shifted slightly down-right for top-left light
    s0 = col("asphalt", 0)
    s1 = col("asphalt", 1)
    s2 = col("asphalt", 2)

    px[dx + 3, 28] = s2
    for x in range(4, 14):
        px[dx + x, 28] = s0
    px[dx + 14, 28] = s1
    px[dx + 15, 28] = s2

    px[dx + 3, 29] = s2
    px[dx + 4, 29] = s1
    px[dx + 5, 29] = s1
    for x in range(6, 13):
        px[dx + x, 29] = s0
    px[dx + 13, 29] = s1
    px[dx + 14, 29] = s1
    px[dx + 15, 29] = s2

    px[dx + 5, 30] = s2
    px[dx + 6, 30] = s1
    for x in range(7, 12):
        px[dx + x, 30] = s0
    px[dx + 12, 30] = s1
    px[dx + 13, 30] = s1
    px[dx + 14, 30] = s2


def draw_iron_bucket(px, dx: int) -> None:
    st = [col("steel", i) for i in range(7)]
    deep_hole = col("kuro", 0)

    # 1. Upper cylinder wall (y = 18..21, width = 14px: x = 2..15)
    upper_shades = {
        3: st[3],
        4: st[4],
        5: st[5],
        6: st[5],
        7: st[4],
        8: st[4],
        9: st[3],
        10: st[3],
        11: st[2],
        12: st[2],
        13: st[1],
        14: st[1],
    }
    for y in range(18, 22):
        px[dx + 2, y] = st[0]
        px[dx + 15, y] = st[0]
        for x in range(3, 15):
            px[dx + x, y] = upper_shades[x]

    # Under-rim cast shadow right below the rolled top lip
    px[dx + 3, 20] = st[2]
    px[dx + 4, 20] = st[2]
    px[dx + 13, 20] = st[1]
    px[dx + 14, 20] = st[1]
    for x in range(5, 9):
        px[dx + x, 21] = st[2]
    for x in range(9, 13):
        px[dx + x, 21] = st[1]

    # 2. Tapered middle/lower cylinder wall (y = 22..26, width = 12px: x = 3..14)
    lower_shades = {
        4: st[3],
        5: st[5],
        6: st[5],
        7: st[4],
        8: st[3],
        9: st[3],
        10: st[2],
        11: st[2],
        12: st[1],
        13: st[1],
    }
    for y in range(22, 27):
        px[dx + 3, y] = st[0]
        px[dx + 14, y] = st[0]
        for x in range(4, 14):
            c = lower_shades[x]
            if y >= 25 and x == 6:
                c = st[4]
            px[dx + x, y] = c

    # Subtle vertical forged seam on right-center
    px[dx + 10, 22] = st[1]
    px[dx + 10, 26] = st[1]

    # Curved middle riveted iron hoop band (y = 23 at sides, dipping to y = 24 in front)
    px[dx + 4, 23] = st[4]
    px[dx + 13, 23] = st[2]
    px[dx + 4, 24] = st[2]
    px[dx + 13, 24] = st[1]

    hoop_front = {
        5: st[6],
        6: st[5],
        7: st[6],  # left rivet glint
        8: st[4],
        9: st[4],
        10: st[3],
        11: st[4],  # right rivet glint
        12: st[2],
    }
    for x, c in hoop_front.items():
        px[dx + x, 24] = c

    # Cast shadow & rivet shadows directly beneath the middle iron hoop
    for x in range(5, 8):
        px[dx + x, 25] = st[2]
    px[dx + 7, 25] = st[1]
    for x in range(8, 13):
        px[dx + x, 25] = st[1]
    px[dx + 11, 25] = st[0]

    # 3. Rounded 3/4 bottom iron chime and base outline (y = 27..29)
    px[dx + 4, 27] = st[0]
    px[dx + 13, 27] = st[0]
    chime_27 = {
        5: st[5],
        6: st[4],
        7: st[4],
        8: st[3],
        9: st[3],
        10: st[2],
        11: st[2],
        12: st[1],
    }
    for x, c in chime_27.items():
        px[dx + x, 27] = c

    px[dx + 4, 28] = st[0]
    px[dx + 5, 28] = st[0]
    px[dx + 6, 28] = st[4]
    px[dx + 7, 28] = st[4]
    px[dx + 8, 28] = st[3]
    px[dx + 9, 28] = st[3]
    px[dx + 10, 28] = st[2]
    px[dx + 11, 28] = st[1]
    px[dx + 12, 28] = st[0]
    px[dx + 13, 28] = st[0]

    for x in range(6, 12):
        px[dx + x, 29] = st[0]

    # 4. 3/4 elliptical top opening (y = 15..20, 6px tall -> 40% of 15px bucket height)
    # Row y = 15: top-back outline
    for x in range(5, 13):
        px[dx + x, 15] = st[0]

    # Row y = 16: back rolled rim surface
    px[dx + 3, 16] = st[0]
    px[dx + 4, 16] = st[0]
    px[dx + 5, 16] = st[5]
    px[dx + 6, 16] = st[5]
    for x in range(7, 11):
        px[dx + x, 16] = st[4]
    px[dx + 11, 16] = st[3]
    px[dx + 12, 16] = st[3]
    px[dx + 13, 16] = st[0]
    px[dx + 14, 16] = st[0]

    # Row y = 17: side lug ears + deep hollow interior (left inner shadow -> right inner wall)
    px[dx + 1, 17] = st[0]
    px[dx + 2, 17] = st[6]
    px[dx + 3, 17] = st[5]
    for x in range(4, 7):
        px[dx + x, 17] = deep_hole
    for x in range(7, 10):
        px[dx + x, 17] = st[0]
    px[dx + 10, 17] = st[1]
    px[dx + 11, 17] = st[1]
    px[dx + 12, 17] = st[2]
    px[dx + 13, 17] = st[2]
    px[dx + 14, 17] = st[3]
    px[dx + 15, 17] = st[4]
    px[dx + 16, 17] = st[0]

    # Row y = 18: lower lug ears + deep hollow interior
    px[dx + 1, 18] = st[0]
    px[dx + 2, 18] = st[0]
    px[dx + 3, 18] = st[5]
    px[dx + 4, 18] = st[4]
    for x in range(5, 8):
        px[dx + x, 18] = deep_hole
    for x in range(8, 11):
        px[dx + x, 18] = st[0]
    px[dx + 11, 18] = st[1]
    px[dx + 12, 18] = st[1]
    px[dx + 13, 18] = st[3]
    px[dx + 14, 18] = st[2]
    px[dx + 15, 18] = st[0]
    px[dx + 16, 18] = st[0]

    # Row y = 19: gleaming rolled front lip highlight
    px[dx + 2, 19] = st[0]
    px[dx + 3, 19] = st[4]
    px[dx + 4, 19] = st[5]
    for x in range(5, 8):
        px[dx + x, 19] = st[6]
    for x in range(8, 11):
        px[dx + x, 19] = st[5]
    px[dx + 11, 19] = st[4]
    px[dx + 12, 19] = st[4]
    px[dx + 13, 19] = st[3]
    px[dx + 14, 19] = st[2]
    px[dx + 15, 19] = st[0]

    # Row y = 20: lower front rolled lip thickness
    for x in range(5, 8):
        px[dx + x, 20] = st[5]
    for x in range(8, 11):
        px[dx + x, 20] = st[4]
    px[dx + 11, 20] = st[3]
    px[dx + 12, 20] = st[3]

    # 5. Arched iron bail handle (y = 11..16) with open transparent gap at y = 14 above back rim
    for x in range(5, 13):
        px[dx + x, 11] = st[0]
        px[dx + x, 13] = st[0]
    px[dx + 5, 12] = st[6]
    px[dx + 6, 12] = st[5]
    px[dx + 7, 12] = st[5]
    px[dx + 8, 12] = st[5]
    px[dx + 9, 12] = st[4]
    px[dx + 10, 12] = st[4]
    px[dx + 11, 12] = st[3]
    px[dx + 12, 12] = st[3]

    # Left bail arch descending to left lug ear
    px[dx + 4, 12] = st[0]
    px[dx + 4, 13] = st[5]
    px[dx + 4, 14] = st[0]

    px[dx + 3, 13] = st[0]
    px[dx + 3, 14] = st[5]
    px[dx + 3, 15] = st[0]

    px[dx + 2, 14] = st[0]
    px[dx + 2, 15] = st[4]
    px[dx + 2, 16] = st[5]
    px[dx + 1, 15] = st[0]
    px[dx + 1, 16] = st[0]

    # Right bail arch descending to right lug ear
    px[dx + 13, 12] = st[0]
    px[dx + 13, 13] = st[3]
    px[dx + 13, 14] = st[0]

    px[dx + 14, 13] = st[0]
    px[dx + 14, 14] = st[3]
    px[dx + 14, 15] = st[0]

    px[dx + 15, 14] = st[0]
    px[dx + 15, 15] = st[2]
    px[dx + 15, 16] = st[3]
    px[dx + 16, 15] = st[0]
    px[dx + 16, 16] = st[0]


def draw_wooden_yoke(px) -> None:
    wd = [col("wood", i) for i in range(7)]
    st = [col("steel", i) for i in range(7)]

    # End caps (x = 2 and x = 45)
    for y in range(3, 6):
        px[2, y] = wd[0]
        px[45, y] = wd[0]

    # Profile per column x in 3..44: (y_top, y_bevel, y_bot)
    # y_top is top outline; y_top+1 .. y_bevel is 3/4 top surface + chamfer; y_bevel+1 .. y_bot-1 is front face; y_bot is bottom outline
    profile = {}
    # Left carved stopper knob (x = 3..6)
    profile[3] = (2, 4, 6)
    profile[4] = (1, 4, 6)
    profile[5] = (1, 4, 6)
    profile[6] = (2, 4, 6)
    # Left rope notch & carrying arm (x = 7..14)
    for x in range(7, 12):
        profile[x] = (2, 4, 6)
    for x in range(12, 15):
        profile[x] = (2, 4, 7)
    # Left iron binding collar (x = 15..16)
    profile[15] = (2, 4, 7)
    profile[16] = (2, 4, 7)
    # Central sculpted oak shoulder saddle with semicircular neck cutout (x = 17..30)
    profile[17] = (1, 5, 8)
    profile[18] = (1, 5, 9)
    profile[19] = (1, 5, 9)
    profile[20] = (1, 5, 8)
    profile[21] = (1, 4, 7)
    profile[22] = (1, 3, 6)
    profile[23] = (1, 3, 6)
    profile[24] = (1, 3, 6)
    profile[25] = (1, 3, 6)
    profile[26] = (1, 4, 7)
    profile[27] = (1, 5, 8)
    profile[28] = (1, 5, 9)
    profile[29] = (1, 5, 9)
    profile[30] = (1, 5, 8)
    # Right iron binding collar (x = 31..32)
    profile[31] = (2, 4, 7)
    profile[32] = (2, 4, 7)
    # Right carrying arm & rope notch (x = 33..40)
    for x in range(33, 36):
        profile[x] = (2, 4, 7)
    for x in range(36, 42):
        profile[x] = (2, 4, 6)
    # Right carved stopper knob (x = 42..44)
    profile[42] = (1, 4, 6)
    profile[43] = (1, 4, 6)
    profile[44] = (2, 4, 6)

    for x, (y_top, y_bev, y_bot) in profile.items():
        # Forged iron collars reinforcing shoulder-block joints
        if x in (15, 16, 31, 32):
            is_left_edge = x in (15, 31)
            px[x, y_top] = st[0]
            px[x, 3] = st[5] if is_left_edge else st[4]
            px[x, 4] = st[6] if x == 15 else (st[5] if x == 31 else st[3])
            px[x, 5] = st[3] if is_left_edge else st[2]
            px[x, 6] = st[2] if is_left_edge else st[1]
            px[x, y_bot] = st[0]
            continue

        px[x, y_top] = wd[0]
        px[x, y_bot] = wd[0]

        # Directional falloff from top-left light (left side brighter than right side)
        right_falloff = 1 if x >= 33 else 0

        # 3/4 Top plane (y_top + 1 .. y_bev - 1)
        for y in range(y_top + 1, y_bev):
            shade = 5 - right_falloff
            if y == y_top + 1 and x < 30:
                shade = 6 if x in (4, 5, 18, 19) else 5
            px[x, y] = wd[shade]

        # Chamfered front-top ridge between top plane and front vertical face
        bev_shade = 6 if x < 28 else 5
        if x >= 38:
            bev_shade = 5
        if 21 <= x <= 26:
            bev_shade = 5 if x <= 23 else 6
        px[x, y_bev] = wd[bev_shade]

        # Vertical front face (y_bev + 1 .. y_bot - 1)
        for y in range(y_bev + 1, y_bot):
            if 20 <= x <= 27 and y >= 4:
                # Concave semicircular neck cutout: left inner wall shaded, right inner wall catches top-left light
                if x in (20, 21):
                    f_shade = 2 if y < y_bot - 1 else 1
                elif x in (22, 23, 24):
                    f_shade = 3 if y < y_bot - 1 else 2
                else:
                    f_shade = 4 if y < y_bot - 1 else 3
            else:
                f_shade = 3 if x < 33 else 2
                if y == y_bev + 1 and x < 20:
                    f_shade = 4
                if y == y_bot - 1 and y_bot - y_bev >= 3:
                    f_shade = max(1, f_shade - 1)
            px[x, y] = wd[f_shade]

    # Subtle oak wood grain texture streaks across top plane and arms
    grain_points = [
        (11, 3, 6), (12, 3, 6), (13, 5, 2), (14, 5, 2),
        (18, 3, 6), (19, 3, 6), (20, 3, 4),
        (22, 2, 4), (23, 2, 4), (24, 2, 5),
        (28, 3, 4), (29, 3, 4), (28, 4, 6),
        (34, 3, 5), (35, 3, 5), (34, 5, 1), (35, 5, 1),
        (42, 2, 5), (43, 2, 4),
    ]
    for gx, gy, g_idx in grain_points:
        px[gx, gy] = wd[g_idx]


def draw_hanging_rope(px, x0: int) -> None:
    rw = [col("straw", i) for i in range(6)]

    # Top crown of rope loop wrapping over the oak notch
    px[x0 + 1, 1] = rw[0]
    px[x0 + 2, 1] = rw[0]

    # Rope coils wrapping across 3/4 top plane and down front face of oak pole (y = 2..5)
    wrap_rows = {
        2: (rw[0], rw[5], rw[4], rw[0]),
        3: (rw[0], rw[4], rw[5], rw[0]),
        4: (rw[0], rw[5], rw[3], rw[0]),
        5: (rw[0], rw[3], rw[2], rw[0]),
        6: (rw[0], rw[4], rw[2], rw[0]),  # whipped collar directly under pole
    }
    for y, colors in wrap_rows.items():
        for i in range(4):
            px[x0 + i, y] = colors[i]

    # Free-hanging twisted vertical hemp rope (y = 7..10)
    hang_rows = {
        7: (rw[0], rw[3], rw[1], rw[0]),
        8: (rw[0], rw[5], rw[3], rw[0]),
        9: (rw[0], rw[3], rw[1], rw[0]),
        10: (rw[0], rw[4], rw[2], rw[0]),
    }
    for y, colors in hang_rows.items():
        for i in range(4):
            px[x0 + i, y] = colors[i]

    # Hitch knot tied securely around the apex of the iron bail handle (y = 11..13)
    knot_rows = {
        11: (rw[0], rw[3], rw[2], rw[0]),
        12: (rw[0], rw[5], rw[3], rw[0]),
        13: (rw[0], rw[0], rw[0], rw[0]),
    }
    for y, colors in knot_rows.items():
        for i in range(4):
            px[x0 + i, y] = colors[i]


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    allowed_rgbs = set()
    for shades in PALETTE.values():
        for hex_str in shades:
            r, g, b, _ = hex_to_rgba(hex_str)
            allowed_rgbs.add((r, g, b))

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette")


def build_iron_bucket_yoke() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    px = img.load()

    # Layer 1: Ground contact shadows under left and right buckets
    draw_bucket_shadow(px, 0)
    draw_bucket_shadow(px, 30)

    # Layer 2: Left (x = 1..16) and right (x = 31..46) 3/4 iron buckets with bail handles
    draw_iron_bucket(px, 0)
    draw_iron_bucket(px, 30)

    # Layer 3: Horizontal sculpted oak shoulder yoke pole (x = 2..45, y = 1..9)
    draw_wooden_yoke(px)

    # Layer 4: Twisted hemp ropes wrapping over yoke ends and knotting onto bucket bails
    draw_hanging_rope(px, 7)
    draw_hanging_rope(px, 37)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_iron_bucket_yoke()
    validate_sprite(sprite, (48, 32))
    sprite.save(os.path.join(out_dir, "fa-iron-bucket-yoke.png"), format="PNG")


if __name__ == "__main__":
    main()