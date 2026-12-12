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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], name: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{name}: pixel {idx} has non-binary alpha {a}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: pixel {idx} RGB {(r, g, b)} not in palette")
    if opaque_count == 0:
        raise ValueError(f"{name}: image has no opaque pixels")


def is_border_4(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_mitten_press() -> Image.Image:
    """32x16 single brown leather mitten lying flat with clear thumb and round grey river stone on palm."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    L = RAMP["wood"]
    STITCH = RAMP["cha"][6]
    S = RAMP["pavement"]
    K = RAMP["ink"]

    # Soft opaque contact shadow underneath the mitten
    for x in range(4, 27):
        px[x, 15] = K[0] if 6 <= x <= 24 else K[1]
    for x in (2, 3, 27, 28):
        px[x, 14] = K[1]
    px[29, 13] = K[1]
    px[30, 12] = K[1]

    # Single horizontal leather mitten silhouette: flared cuff (left), wrist cinch, palm + rounded tip (right)
    col_spans = {
        1: (5, 12),
        2: (4, 13),
        3: (4, 14),
        4: (4, 14),
        5: (4, 14),
        6: (4, 14),
        7: (4, 14),
        8: (5, 14),
        9: (5, 13),
        10: (5, 14),
        11: (5, 14),
        12: (5, 14),
        13: (5, 14),
        14: (5, 14),
        15: (5, 14),
        16: (5, 14),
        17: (5, 14),
        18: (5, 14),
        19: (4, 14),
        20: (4, 14),
        21: (4, 14),
        22: (4, 14),
        23: (4, 14),
        24: (4, 14),
        25: (4, 14),
        26: (5, 14),
        27: (5, 13),
        28: (6, 13),
        29: (6, 12),
        30: (7, 11),
    }

    mitten_mask: set[tuple[int, int]] = set()
    for x, (y0, y1) in col_spans.items():
        for y in range(y0, y1 + 1):
            mitten_mask.add((x, y))

    # Distinct upward-angled thumb with clear open notch at x=16..18, y=1..4
    thumb_rows = {
        1: range(12, 15),
        2: range(11, 16),
        3: range(10, 16),
        4: range(10, 16),
    }
    for y, xs in thumb_rows.items():
        for x in xs:
            mitten_mask.add((x, y))

    # Paint brown leather mitten interior (3/4 top-down: lit top plane + 2-3px front thickness edge)
    for x, y in mitten_mask:
        if x == 2 and 6 <= y <= 11:
            # Dark hollow interior of gauntlet cuff opening
            c = L[1] if 7 <= y <= 10 else L[2]
        elif x == 3:
            # Rolled cuff rim catching top-left light
            if y <= 8:
                c = L[6]
            elif y <= 10:
                c = L[5]
            elif y <= 12:
                c = L[3]
            else:
                c = L[2]
        elif 4 <= x <= 7:
            # Flared cuff body
            if y <= 6:
                c = L[6]
            elif y <= 9:
                c = L[5]
            elif y <= 11:
                c = L[4]
            elif y == 12:
                c = L[3]
            else:
                c = L[2]
        elif x == 8:
            # Cuff seam binding
            c = L[3] if y <= 10 else L[2]
        elif x == 9:
            # Gathered wrist cinch
            if y <= 7:
                c = L[4]
            elif y <= 10:
                c = L[3]
            else:
                c = L[2]
        elif y <= 4 and 10 <= x <= 15:
            # Thumb top plane and underside
            if (x, y) in ((12, 2), (13, 2), (11, 3)):
                c = L[6]
            elif (x, y) in ((14, 2), (12, 3), (13, 3), (11, 4), (12, 4)):
                c = L[5]
            elif (x, y) in ((14, 3), (13, 4)):
                c = L[4]
            else:
                c = L[3]
        else:
            # Main palm & rounded mitten finger-pouch
            if y == 5:
                c = L[6] if 19 <= x <= 25 else L[5]
            elif y == 6:
                c = L[6] if (10 <= x <= 13 or 19 <= x <= 24) else L[5]
            elif y in (7, 8):
                c = L[5] if x <= 25 else L[4]
            elif y in (9, 10):
                c = L[4] if x <= 26 else L[3]
            elif y == 11:
                # 3/4 side welt seam separating top leather plane from front wall
                if x in (22, 24, 26):
                    c = L[5]
                elif x <= 27:
                    c = L[3]
                else:
                    c = L[2]
            elif y == 12:
                c = L[3] if x <= 22 else L[2]
            else:
                c = L[2]
        px[x, y] = c

    # Cuff stitching detail and thumb-base fold crease
    for sy in (6, 8, 10):
        px[7, sy] = STITCH
    px[15, 5] = L[1]
    px[14, 5] = L[3]
    px[14, 6] = L[2]

    # Indentation shadow where the stone weighs down the soft leather palm
    for sx in range(15, 20):
        px[sx, 13] = L[1]
    px[20, 12] = L[1]
    px[21, 10] = L[2]
    px[21, 11] = L[2]

    # Outline leather mitten with darkest wood/leather ramp shade
    for x, y in mitten_mask:
        if is_border_4(mitten_mask, x, y):
            px[x, y] = L[0]

    # Small round grey river stone (8x6 oval) resting on the palm
    stone_rows = {
        7: range(15, 19),
        8: range(14, 20),
        9: range(13, 21),
        10: range(13, 21),
        11: range(14, 20),
        12: range(15, 19),
    }
    stone_mask: set[tuple[int, int]] = set()
    for y, xs in stone_rows.items():
        for x in xs:
            stone_mask.add((x, y))

    for x, y in stone_mask:
        if is_border_4(stone_mask, x, y):
            px[x, y] = S[0]
        else:
            if y == 8:
                if x in (15, 16):
                    c = S[6]
                elif x == 17:
                    c = S[5]
                else:
                    c = S[4]
            elif y == 9:
                if x == 15:
                    c = S[6]
                elif x in (14, 16, 17):
                    c = S[5]
                elif x == 18:
                    c = S[4]
                else:
                    c = S[3]
            elif y == 10:
                if x <= 16:
                    c = S[4]
                elif x <= 18:
                    c = S[3]
                else:
                    c = S[2]
            else:
                if x == 15:
                    c = S[3]
                elif x in (16, 17):
                    c = S[2]
                else:
                    c = S[1]
            px[x, y] = c

    return img


def curve_dy(x: int) -> int:
    """Elliptical 3/4 cylinder front-curve vertical offset across x=3..28."""
    if x in (3, 4, 27, 28):
        return 0
    if x in (5, 6, 25, 26):
        return 1
    if x in (7, 8, 9, 10, 21, 22, 23, 24):
        return 2
    return 3


def draw_barrel_chair() -> Image.Image:
    """32x32 low upright wooden barrel with iron hoops, flat wooden seat top, and plain flat round wooden backrest."""
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    W = RAMP["wood"]
    C = RAMP["cedar"]
    M = RAMP["steel"]
    K = RAMP["ink"]

    # Ground contact shadow
    for x in range(6, 26):
        px[x, 30] = K[0] if 8 <= x <= 23 else K[1]
    for x in range(5, 27):
        px[x, 29] = K[0] if 7 <= x <= 24 else K[1]
    px[4, 28] = K[1]
    px[27, 28] = K[1]

    # Low broad barrel cylinder spans
    barrel_spans = {
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (4, 27),
        25: (4, 27),
        26: (4, 27),
        27: (5, 26),
        28: (7, 24),
        29: (11, 20),
    }

    # Flat wooden seat cut into barrel top (3/4 top-down ellipse)
    seat_spans = {
        11: (10, 21),
        12: (7, 24),
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (5, 26),
        17: (7, 24),
        18: (11, 20),
    }

    # Plain flat round wooden backrest attached at the back (no spikes, no slats, no cushion)
    backrest_spans = {
        2: (12, 19),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (7, 24),
        10: (8, 23),
        11: (8, 23),
        12: (9, 22),
        13: (11, 20),
    }

    barrel_mask: set[tuple[int, int]] = {
        (x, y) for y, (x0, x1) in barrel_spans.items() for x in range(x0, x1 + 1)
    }
    seat_mask: set[tuple[int, int]] = {
        (x, y) for y, (x0, x1) in seat_spans.items() for x in range(x0, x1 + 1)
    }
    backrest_mask: set[tuple[int, int]] = {
        (x, y) for y, (x0, x1) in backrest_spans.items() for x in range(x0, x1 + 1)
    }
    total_mask = barrel_mask | seat_mask | backrest_mask
    hoop_pixels: set[tuple[int, int]] = set()

    # 1. Paint vertical wooden barrel staves with top-left cylindrical lighting
    for x, y in barrel_mask:
        if x <= 6:
            c = W[3] if x <= 4 else W[4]
        elif x == 7:
            c = W[2]
        elif x <= 10:
            c = W[6] if y <= 22 else W[5]
        elif x == 11:
            c = W[3]
        elif x <= 15:
            c = W[5] if x <= 13 else W[4]
        elif x == 16:
            c = W[3]
        elif x <= 20:
            c = W[4] if y <= 23 else W[3]
        elif x == 21:
            c = W[2]
        elif x <= 24:
            c = W[3] if y <= 22 else W[2]
        elif x == 25:
            c = W[1]
        else:
            c = W[2] if x == 26 else W[1]

        # Subtle barrel rim lip directly under the flat seat cut
        y_seat_front = 15 + curve_dy(x)
        if y == y_seat_front + 1:
            c = W[4] if x <= 11 else (W[3] if x <= 20 else W[2])
        px[x, y] = c

    # 2. Paint two curved iron hoops wrapping around the barrel
    for x in range(3, 29):
        dy = curve_dy(x)
        for yh_top, yh_bot in ((17 + dy, 18 + dy), (22 + dy, 23 + dy)):
            if (x, yh_top) in barrel_mask:
                hoop_pixels.add((x, yh_top))
                if x <= 5:
                    c = M[3]
                elif x <= 11:
                    c = M[5]
                elif x <= 16:
                    c = M[4]
                elif x <= 21:
                    c = M[3]
                elif x <= 24:
                    c = M[2]
                else:
                    c = M[1]
                # Four small evenly-spaced rivets along hoop
                if x in (7, 13):
                    c = M[6]
                elif x == 18:
                    c = M[4]
                elif x == 24:
                    c = M[3]
                px[x, yh_top] = c

            if (x, yh_bot) in barrel_mask:
                hoop_pixels.add((x, yh_bot))
                if x <= 12:
                    c = M[2]
                elif x <= 21:
                    c = M[1]
                else:
                    c = M[0]
                px[x, yh_bot] = c

            # 1px shadow cast by hoop onto staves immediately below
            y_sh = yh_bot + 1
            if (x, y_sh) in barrel_mask and x not in (7, 11, 16, 21, 25):
                px[x, y_sh] = W[3] if x <= 13 else (W[2] if x <= 21 else W[1])

    # 3. Paint flat wooden seat planks cut into the top of the barrel
    for x, y in seat_mask:
        y_front = 15 + curve_dy(x)
        if x <= 11:
            c = C[6] if y >= 15 else C[5]
        elif x <= 18:
            c = C[5]
        elif x <= 23:
            c = C[4]
        else:
            c = C[3]

        # Inset flat wooden plank seams framed inside the circular barrel rim
        if y < y_front:
            if x in (9, 13):
                c = C[3]
            elif x in (18, 22):
                c = C[2]
            elif x in (10, 14) and y >= 14:
                c = C[6]

        # Front cut-wood barrel rim highlight
        if y == y_front and 5 <= x <= 26:
            c = C[6] if x <= 15 else (C[5] if x <= 21 else C[4])

        # Soft ambient occlusion shadow immediately in front of the backrest
        if (y == 14 and 11 <= x <= 20) or (y == 13 and x in (9, 10, 21, 22)):
            c = C[3] if x <= 15 else C[2]

        px[x, y] = c

    # 4. Paint plain flat round wooden backrest attached at the rear of the seat
    backrest_ymin: dict[int, int] = {}
    for x, y in backrest_mask:
        if x not in backrest_ymin or y < backrest_ymin[x]:
            backrest_ymin[x] = y

    for x, y in backrest_mask:
        x_left, x_right = backrest_spans[y]
        # Flat front face of round wooden board with vertical carpentry plank joints
        if x <= 11:
            c = W[6] if y <= 7 else W[5]
        elif x <= 16:
            c = W[5] if y <= 8 else W[4]
        elif x <= 20:
            c = W[4] if y <= 8 else W[3]
        else:
            c = W[3] if y <= 8 else W[2]

        if x in (11, 15):
            c = W[3]
        elif x == 19:
            c = W[2]
        elif x == 12 and 5 <= y <= 9:
            c = W[6]
        elif x == 16 and 5 <= y <= 9:
            c = W[5]

        # Shaded right-side thickness of the flat round board
        if 5 <= y <= 11 and x == x_right - 1:
            c = W[2] if y <= 8 else W[1]

        # Bright upward-facing 3/4 board-thickness bevel along top arch
        if 8 <= x <= 22 and y == backrest_ymin[x] + 1:
            if x in (10, 14, 18):
                c = C[3]
            elif x <= 15:
                c = C[6]
            elif x <= 19:
                c = C[5]
            else:
                c = C[4]

        # Crisp join line where the round backrest attaches onto the flat seat
        if (y == 12 and x in (9, 10, 21, 22)) or (y == 13 and 11 <= x <= 20):
            c = W[1]

        px[x, y] = c

    # 5. Material-specific outer outline (iron hoops -> steel[0], wood -> wood[0])
    for x, y in total_mask:
        if is_border_4(total_mask, x, y):
            px[x, y] = M[0] if (x, y) in hoop_pixels else W[0]

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-mitten-press", (32, 16), draw_mitten_press()),
        ("fa-forge-barrel-chair", (32, 32), draw_barrel_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()