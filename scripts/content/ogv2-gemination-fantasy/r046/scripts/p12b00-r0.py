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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RGB_RAMPS = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {rgb for cols in RGB_RAMPS.values() for rgb in cols}


def rgba(ramp, idx):
    r, g, b = RGB_RAMPS[ramp][idx]
    return (r, g, b, 255)


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def draw_bellows():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Smooth wide teardrop profile for the broad oak top board (x = 8..24)
    y_wood_top = {
        8: 10,
        9: 9,
        10: 8,
        11: 7,
        12: 6,
        13: 5,
        14: 5,
        15: 4,
        16: 4,
        17: 4,
        18: 4,
        19: 4,
        20: 5,
        21: 5,
        22: 6,
        23: 7,
        24: 9,
    }
    y_wood_bot = {
        8: 16,
        9: 17,
        10: 18,
        11: 18,
        12: 19,
        13: 19,
        14: 20,
        15: 20,
        16: 20,
        17: 20,
        18: 20,
        19: 20,
        20: 20,
        21: 19,
        22: 18,
        23: 16,
        24: 13,
    }
    # Lower paddle bottom profile below the 3 front accordion folds (x = 8..23)
    y_lower_bot = {
        8: 19,
        9: 20,
        10: 22,
        11: 24,
        12: 26,
        13: 27,
        14: 28,
        15: 28,
        16: 28,
        17: 28,
        18: 28,
        19: 28,
        20: 28,
        21: 27,
        22: 26,
        23: 24,
    }

    shadow_dark = rgba("darkwood", 0)
    shadow_soft = rgba("ink", 0)

    # 1. Soft opaque contact shadow under collar, lower paddle, and lower handle
    put(px, 5, 18, shadow_soft)
    put(px, 6, 19, shadow_soft)
    put(px, 7, 19, shadow_soft)
    for x in range(10, 23):
        put(px, x, y_lower_bot[x] + 1, shadow_dark if 13 <= x <= 20 else shadow_soft)
    for x in range(24, 30):
        put(px, x, 23, shadow_dark if x < 29 else shadow_soft)

    # 2. Dark pleated oxblood leather edge along the upper contour of the teardrop
    for x in range(8, 25):
        yt = y_wood_top[x]
        if x in (8, 24):
            put(px, x, yt - 1, rgba("maple", 0))
        else:
            is_crease = x in (10, 13, 16, 19, 22)
            inner_col = (
                rgba("maple", 0)
                if is_crease
                else (rgba("maple", 2) if x < 20 else rgba("maple", 1))
            )
            put(px, x, yt - 1, inner_col)
            # Scalloped outer edge so the upper border visibly reads as pleated leather
            if not (yt == 4 and x in (16, 19)):
                put(px, x, yt - 2, rgba("maple", 0))

    # 3. Three dark oxblood leather folds at the front + lower oak paddle rim (3/4 depth)
    for x in range(8, 24):
        yb = y_wood_bot[x]
        yl = y_lower_bot[x]
        span = yl - yb

        if span >= 8:
            # 6px front leather accordion wall = 3 distinct ridge/crease folds + 2px lower wood rim
            ridge1 = rgba("maple", 3) if x <= 17 else (rgba("maple", 2) if x <= 20 else rgba("maple", 1))
            ridge2 = rgba("maple", 3) if 13 <= x <= 16 else (rgba("maple", 2) if x <= 20 else rgba("maple", 1))
            ridge3 = rgba("maple", 2) if x <= 18 else rgba("maple", 1)

            put(px, x, yb + 1, ridge1)
            put(px, x, yb + 2, rgba("maple", 0))
            put(px, x, yb + 3, ridge2)
            put(px, x, yb + 4, rgba("maple", 0))
            put(px, x, yb + 5, ridge3)
            put(px, x, yb + 6, rgba("maple", 0))

            low_wood = rgba("wood", 4) if x <= 17 else rgba("wood", 3)
            put(px, x, yb + 7, low_wood)
            put(px, x, yb + 8, rgba("wood", 0))
        elif x == 12:
            put(px, x, 20, rgba("maple", 3))
            put(px, x, 21, rgba("maple", 0))
            put(px, x, 22, rgba("maple", 2))
            put(px, x, 23, rgba("maple", 0))
            put(px, x, 24, rgba("maple", 2))
            put(px, x, 25, rgba("wood", 4))
            put(px, x, 26, rgba("wood", 0))
        elif x == 11:
            put(px, x, 19, rgba("maple", 3))
            put(px, x, 20, rgba("maple", 0))
            put(px, x, 21, rgba("maple", 2))
            put(px, x, 22, rgba("maple", 0))
            put(px, x, 23, rgba("wood", 4))
            put(px, x, 24, rgba("wood", 0))
        elif x == 10:
            put(px, x, 19, rgba("maple", 2))
            put(px, x, 20, rgba("maple", 0))
            put(px, x, 21, rgba("maple", 2))
            put(px, x, 22, rgba("wood", 1))
        elif x == 9:
            put(px, x, 18, rgba("maple", 2))
            put(px, x, 19, rgba("maple", 0))
            put(px, x, 20, rgba("wood", 1))
        elif x == 8:
            put(px, x, 17, rgba("maple", 2))
            put(px, x, 18, rgba("maple", 0))
            put(px, x, 19, rgba("wood", 1))

    # Rear pleated leather gusset tucked between the two paddle handles (x = 24..25, y = 14..17)
    put(px, 24, 14, rgba("maple", 0))
    put(px, 24, 15, rgba("maple", 1))
    put(px, 25, 15, rgba("maple", 0))
    put(px, 24, 16, rgba("maple", 0))
    put(px, 24, 17, rgba("maple", 1))
    put(px, 25, 17, rgba("maple", 0))

    # 4. Lower paddle handle at the wide right end (x = 24..30, y = 18..22)
    for x in range(24, 30):
        put(px, x, 18, rgba("wood", 0))
        put(px, x, 19, rgba("wood", 6) if x < 29 else rgba("wood", 5))
        put(px, x, 20, rgba("wood", 4))
        put(px, x, 21, rgba("wood", 2))
        put(px, x, 22, rgba("wood", 0))
    # Rounded tip of lower handle
    put(px, 30, 19, rgba("wood", 0))
    put(px, 30, 20, rgba("wood", 2))
    put(px, 30, 21, rgba("wood", 0))
    # Oxblood leather grip band on lower handle (x = 27..28)
    for dx, shade_top, shade_mid in ((27, 2, 1), (28, 1, 0)):
        put(px, dx, 18, rgba("maple", 0))
        put(px, dx, 19, rgba("maple", shade_top))
        put(px, dx, 20, rgba("maple", 1))
        put(px, dx, 21, rgba("maple", shade_mid))
        put(px, dx, 22, rgba("maple", 0))

    # 5. Broad flat teardrop of brown oak wood (x = 8..24)
    grain_dark = {
        (13, 9), (14, 9), (15, 9), (16, 9), (20, 9), (21, 9),
        (9, 13), (10, 13), (15, 13), (16, 13),
        (13, 16), (14, 16), (15, 16), (20, 16), (21, 16),
    }
    grain_light = {
        (14, 10), (15, 10), (16, 10),
        (14, 12), (15, 12),
        (10, 14), (14, 17), (15, 17),
    }

    for x in range(8, 25):
        yt = y_wood_top[x]
        yb = y_wood_bot[x]
        for y in range(yt, yb + 1):
            if y == yt:
                put(px, x, y, rgba("wood", 1) if x < 21 else rgba("wood", 0))
            elif y == yb:
                put(px, x, y, rgba("wood", 0))
            elif x == 24 and y in (9, 13):
                put(px, x, y, rgba("wood", 0))
            elif y == yt + 1 and 9 <= x <= 22:
                put(px, x, y, rgba("cedar", 5) if 10 <= x <= 19 else rgba("wood", 6))
            elif y == yb - 1 and 9 <= x <= 23:
                put(px, x, y, rgba("wood", 4) if x <= 14 else rgba("wood", 3))
            else:
                if (x, y) in grain_dark:
                    col = rgba("wood", 4) if x < 20 else rgba("wood", 3)
                elif (x, y) in grain_light:
                    col = rgba("cedar", 5) if y <= 10 else rgba("wood", 6)
                else:
                    diag = x + y
                    if diag <= 27:
                        col = rgba("wood", 6)
                    elif diag <= 35:
                        col = rgba("wood", 5)
                    else:
                        col = rgba("wood", 4)
                put(px, x, y, col)

    # Clean wood contour step on right shoulder of the oak teardrop
    put(px, 23, 8, rgba("wood", 2))
    put(px, 23, 15, rgba("wood", 2))

    # 6. Upper paddle handle at the wide right end (x = 24..30, y = 9..13)
    for x in range(24, 30):
        put(px, x, 9, rgba("wood", 0))
        put(px, x, 10, rgba("cedar", 5) if x < 27 else rgba("wood", 6))
        put(px, x, 11, rgba("wood", 5))
        put(px, x, 12, rgba("wood", 3))
        put(px, x, 13, rgba("wood", 0))
    # Rounded tip of upper handle
    put(px, 30, 10, rgba("wood", 0))
    put(px, 30, 11, rgba("wood", 3))
    put(px, 30, 12, rgba("wood", 0))
    # Oxblood leather grip band on upper handle (x = 27..28)
    for dx, shade_top, shade_mid, shade_bot in ((27, 3, 2, 1), (28, 2, 1, 0)):
        put(px, dx, 9, rgba("maple", 0))
        put(px, dx, 10, rgba("maple", shade_top))
        put(px, dx, 11, rgba("maple", shade_mid))
        put(px, dx, 12, rgba("maple", shade_bot))
        put(px, dx, 13, rgba("maple", 0))

    # 7. Two oxblood leather straps across the oak top board (x = 11..12 and x = 18..19)
    for sx in (11, 18):
        # Left lit column of strap (sx) and right shaded column of strap (sx + 1)
        for col_idx, x in enumerate((sx, sx + 1)):
            yt = y_wood_top[x]
            yb = y_wood_bot[x]
            put(px, x, yt, rgba("maple", 0))
            put(px, x, yb, rgba("maple", 0))
            for y in range(yt + 1, yb):
                frac = (y - yt) / float(yb - yt)
                if col_idx == 0:
                    if frac < 0.28:
                        c_idx = 4
                    elif frac < 0.68:
                        c_idx = 3
                    else:
                        c_idx = 2
                else:
                    if frac < 0.35:
                        c_idx = 2
                    elif frac < 0.80:
                        c_idx = 1
                    else:
                        c_idx = 0
                put(px, x, y, rgba("maple", c_idx))

        # 1px contact shadow cast on the oak wood immediately to the right of each strap
        rx = sx + 2
        for y in range(y_wood_top[rx] + 1, y_wood_bot[rx]):
            put(px, rx, y, rgba("wood", 4) if y < 13 else rgba("wood", 3))

        # Small brass tacks anchoring each strap near the top and bottom oak rims
        put(px, sx, y_wood_top[sx] + 1, rgba("yellow", 4))
        put(px, sx, y_wood_bot[sx] - 1, rgba("yellow", 2))

    # 8. Blunt brass nozzle & stepped ferrule collar pointing left (x = 1..7)
    # Wide brass ferrule collar clamping the wooden snout (x = 6..7, y = 10..18)
    for x in (6, 7):
        put(px, x, 10, rgba("yellow", 0))
        put(px, x, 11, rgba("yellow", 4) if x == 6 else rgba("yellow", 3))
        put(px, x, 12, rgba("yellow", 5) if x == 6 else rgba("yellow", 4))
        put(px, x, 13, rgba("yellow", 3))
        put(px, x, 14, rgba("yellow", 3) if x == 6 else rgba("yellow", 2))
        put(px, x, 15, rgba("yellow", 2) if x == 6 else rgba("yellow", 1))
        put(px, x, 16, rgba("yellow", 1))
        put(px, x, 17, rgba("yellow", 1) if x == 6 else rgba("yellow", 0))
        put(px, x, 18, rgba("yellow", 0))

    # Stepped brass neck ring (x = 5, y = 11..17)
    put(px, 5, 11, rgba("yellow", 0))
    put(px, 5, 12, rgba("yellow", 4))
    put(px, 5, 13, rgba("yellow", 3))
    put(px, 5, 14, rgba("yellow", 2))
    put(px, 5, 15, rgba("yellow", 2))
    put(px, 5, 16, rgba("yellow", 1))
    put(px, 5, 17, rgba("yellow", 0))

    # Blunt cylindrical brass nozzle barrel (x = 1..4, y = 12..16)
    for x in range(2, 5):
        put(px, x, 12, rgba("yellow", 0))
        put(px, x, 13, rgba("yellow", 4))
        put(px, x, 14, rgba("yellow", 3))
        put(px, x, 15, rgba("yellow", 1))
        put(px, x, 16, rgba("yellow", 0))

    # Flat blunt nozzle mouth at x = 1 with dark hollow bore pixel
    put(px, 1, 12, rgba("yellow", 0))
    put(px, 1, 13, rgba("yellow", 2))
    put(px, 1, 14, rgba("darkwood", 0))
    put(px, 1, 15, rgba("yellow", 1))
    put(px, 1, 16, rgba("yellow", 0))

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_bellows()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-double-strap-bellows.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()