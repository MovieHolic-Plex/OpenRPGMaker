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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def draw_pallet(px):
    W = RAMPS["wood"]
    C = RAMPS["cedar"]
    DW = RAMPS["darkwood"]
    AS = RAMPS["asphalt"]

    # Soft opaque ground contact shadow under and slightly right of the pallet
    for x in range(3, 31):
        px[x, 30] = AS[1] if x in (3, 4, 29, 30) else AS[0]
    px[30, 27] = AS[1]
    px[30, 28] = AS[0]
    px[30, 29] = AS[0]

    # Top deck boards (4 horizontal slats with 1px notched gaps showing stringers below)
    # Back outline of Board 1 (1px corner chamfer)
    for x in range(3, 29):
        px[x, 10] = W[0]

    def fill_deck_row(y, left_col, mid_col, right_col):
        px[2, y] = W[0]
        px[29, y] = W[0]
        for x in range(3, 11):
            px[x, y] = left_col
        for x in range(11, 21):
            px[x, y] = mid_col
        for x in range(21, 29):
            px[x, y] = right_col

    def fill_slat_gap(y):
        px[3, y] = W[0]
        px[28, y] = W[0]
        for x in range(4, 7):
            px[x, y] = W[2]
        for x in range(7, 13):
            px[x, y] = W[0]
        for x in range(13, 19):
            px[x, y] = W[1]
        for x in range(19, 25):
            px[x, y] = W[0]
        for x in range(25, 28):
            px[x, y] = W[1]

    # Board 1 (y = 11..12)
    fill_deck_row(11, W[6], W[5], W[4])
    for x in range(3, 7):
        px[x, 11] = C[5]
    px[4, 11] = W[2]
    px[27, 11] = W[2]
    fill_deck_row(12, W[5], W[4], W[3])
    px[6, 12] = W[4]
    px[25, 12] = W[2]

    # Gap 1 (y = 13)
    fill_slat_gap(13)

    # Board 2 (y = 14..16)
    fill_deck_row(14, W[6], W[5], W[4])
    px[3, 14] = C[5]
    px[4, 14] = C[5]
    fill_deck_row(15, W[5], W[4], W[3])
    px[4, 15] = W[2]
    px[27, 15] = W[2]
    px[25, 15] = W[2]
    px[26, 15] = W[2]
    fill_deck_row(16, W[4], W[3], W[2])

    # Gap 2 (y = 17)
    fill_slat_gap(17)

    # Board 3 (y = 18..20)
    fill_deck_row(18, W[6], W[5], W[4])
    px[3, 18] = C[5]
    for x in range(24, 27):
        px[x, 18] = W[2]
    fill_deck_row(19, W[5], W[4], W[3])
    px[4, 19] = W[2]
    px[27, 19] = W[1]
    for x in range(23, 27):
        px[x, 19] = W[2]
    fill_deck_row(20, W[4], W[3], W[2])
    for x in range(22, 26):
        px[x, 20] = W[1]

    # Gap 3 (y = 21)
    fill_slat_gap(21)

    # Board 4 (front deck board, y = 22..24)
    fill_deck_row(22, W[6], W[5], W[4])
    for x in range(3, 7):
        px[x, 22] = C[5]
    # Cast contact shadow from the metal disc stack onto Board 4
    px[10, 22] = W[3]
    px[11, 22] = W[2]
    for x in range(12, 22):
        px[x, 22] = W[1]
    for x in range(22, 25):
        px[x, 22] = W[2]

    fill_deck_row(23, W[5], W[4], W[3])
    px[4, 23] = W[2]
    px[6, 23] = W[6]
    px[7, 23] = W[6]
    for x in range(14, 22):
        px[x, 23] = W[3]
    px[15, 23] = W[2]
    px[27, 23] = W[2]

    # Front top bevel edge of Board 4 catching top-left light
    fill_deck_row(24, W[6], W[5], W[4])
    for x in range(3, 7):
        px[x, 24] = C[5]

    # Front vertical elevation of the wooden pallet (y = 25..29)
    # y = 25: front vertical thickness of top deck plank
    px[2, 25] = W[0]
    px[29, 25] = W[0]
    for x in range(3, 12):
        px[x, 25] = W[4]
    px[8, 25] = W[3]
    for x in range(12, 22):
        px[x, 25] = W[3]
    px[17, 25] = W[2]
    for x in range(22, 29):
        px[x, 25] = W[2]

    # y = 26..27: three support stringer blocks & two recessed fork tunnels
    # Left block (x = 2..6)
    for y in (26, 27):
        px[2, y] = W[0]
        px[6, y] = W[0]
    for x in range(3, 6):
        px[x, 26] = W[2]
    px[3, 27] = W[4]
    px[4, 27] = W[4]
    px[5, 27] = W[3]

    # Left fork tunnel (x = 7..12)
    for x in range(7, 13):
        px[x, 26] = DW[0]
        px[x, 27] = DW[0] if x < 10 else DW[1]

    # Center block (x = 13..18)
    for y in (26, 27):
        px[13, y] = W[0]
        px[18, y] = W[0]
    px[14, 26] = W[2]
    px[15, 26] = W[2]
    px[16, 26] = W[1]
    px[17, 26] = W[1]
    px[14, 27] = W[3]
    px[15, 27] = W[3]
    px[16, 27] = W[2]
    px[17, 27] = W[2]

    # Right fork tunnel (x = 19..24)
    for x in range(19, 25):
        px[x, 26] = DW[0]
        px[x, 27] = DW[0] if x < 23 else DW[1]

    # Right block (x = 25..29)
    for y in (26, 27):
        px[25, y] = W[0]
        px[29, y] = W[0]
    for x in range(26, 29):
        px[x, 26] = W[1]
    px[26, 27] = W[2]
    px[27, 27] = W[2]
    px[28, 27] = W[1]

    # y = 28: bottom pallet skid/deck board & block bases
    px[2, 28] = W[0]
    px[3, 28] = W[3]
    px[4, 28] = W[3]
    px[5, 28] = W[2]
    px[6, 28] = W[1]
    for x in range(7, 13):
        px[x, 28] = W[1] if x < 9 else W[2]
    px[13, 28] = W[1]
    px[14, 28] = W[3]
    px[15, 28] = W[3]
    px[16, 28] = W[2]
    px[17, 28] = W[2]
    px[18, 28] = W[1]
    for x in range(19, 25):
        px[x, 28] = W[1] if x < 22 else W[2]
    px[25, 28] = W[1]
    px[26, 28] = W[2]
    px[27, 28] = W[1]
    px[28, 28] = W[1]
    px[29, 28] = W[0]

    # y = 29: pallet bottom outline
    for x in range(2, 30):
        px[x, 29] = W[0]


def draw_disc(px, y0):
    S = RAMPS["steel"]
    bounds = {
        0: (0, 10),
        1: (0, 10),
        2: (0, 10),
        3: (0, 10),
        4: (0, 9),
        5: (1, 9),
        6: (1, 8),
        7: (2, 7),
        8: (3, 6),
        9: (4, 5),
    }

    for dy in range(11):
        y = y0 + dy
        for x in range(6, 26):
            dx = (15 - x) if x <= 15 else (x - 16)
            dy_min, dy_max = bounds[dx]
            if dy < dy_min or dy > dy_max:
                continue

            # Closed 1px outer silhouette & disc-to-disc seam outline
            if dy == dy_min or dy == dy_max:
                px[x, y] = S[0]
                continue

            # 1px vertical outer rim face directly above the bottom seam
            if dy == dy_max - 1:
                if x <= 13:
                    px[x, y] = S[4]
                elif x <= 16:
                    px[x, y] = S[3]
                elif x <= 20:
                    px[x, y] = S[2]
                else:
                    px[x, y] = S[1]
                continue

            # 1px upward-facing outer raised rim lip along front and flanks
            if dy == dy_max - 2 and dy >= 4:
                if x == 7:
                    px[x, y] = S[6]
                elif x <= 12:
                    px[x, y] = S[5]
                elif x <= 14:
                    px[x, y] = S[6]
                elif x == 15:
                    px[x, y] = S[5]
                elif x <= 22:
                    px[x, y] = S[4]
                else:
                    px[x, y] = S[3]
                continue

            # Top plane: raised outer rim ring + recessed flat inner metal disc
            if dy == 1:
                if x <= 14:
                    px[x, y] = S[6]
                elif x <= 18:
                    px[x, y] = S[5]
                else:
                    px[x, y] = S[4]
            elif dy == 2:
                if x <= 12:
                    px[x, y] = S[6]
                elif x <= 17:
                    px[x, y] = S[5]
                elif x <= 20:
                    px[x, y] = S[4]
                else:
                    px[x, y] = S[3]
            elif dy == 3:
                if x <= 9:
                    px[x, y] = S[6]
                elif x == 10:
                    px[x, y] = S[5]
                elif x <= 15:
                    px[x, y] = S[1]
                elif x <= 18:
                    px[x, y] = S[2]
                elif x <= 20:
                    px[x, y] = S[3]
                elif x <= 22:
                    px[x, y] = S[4]
                else:
                    px[x, y] = S[3]
            elif dy == 4:
                if x == 8:
                    px[x, y] = S[5]
                elif x == 9:
                    px[x, y] = S[1]
                elif x == 10:
                    px[x, y] = S[2]
                elif x == 11:
                    px[x, y] = S[5]
                elif x <= 13:
                    px[x, y] = S[6]
                elif x <= 15:
                    px[x, y] = S[5]
                elif x <= 18:
                    px[x, y] = S[4]
                elif x <= 20:
                    px[x, y] = S[3]
                elif x == 21:
                    px[x, y] = S[5]
                else:
                    px[x, y] = S[4]
            elif dy == 5:
                if x == 9:
                    px[x, y] = S[2]
                elif x <= 11:
                    px[x, y] = S[5]
                elif x == 12:
                    px[x, y] = S[4]
                elif x <= 14:
                    px[x, y] = S[6]
                elif x <= 18:
                    px[x, y] = S[4]
                elif x <= 21:
                    px[x, y] = S[3]
                else:
                    px[x, y] = S[6]
            elif dy == 6:
                if x == 10:
                    px[x, y] = S[3]
                elif x <= 14:
                    px[x, y] = S[4]
                elif x == 15:
                    px[x, y] = S[5]
                elif x <= 19:
                    px[x, y] = S[3]
                elif x == 20:
                    px[x, y] = S[5]
                else:
                    px[x, y] = S[6]
            elif dy == 7:
                if x <= 14:
                    px[x, y] = S[5]
                elif x <= 18:
                    px[x, y] = S[6]
                else:
                    px[x, y] = S[5]


def validate_image(img, expected_size=(32, 32)):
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
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def build_stacked_shield_blanks():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    draw_pallet(px)
    # Four flat round grey metal discs with raised rims stacked bottom-to-top
    for y0 in (11, 8, 5, 2):
        draw_disc(px, y0)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_stacked_shield_blanks()
    validate_image(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-stacked-shield-blanks.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()