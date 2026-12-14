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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def build_allowed_rgb():
    allowed = set()
    for ramp in PALETTE.values():
        for h in ramp:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def validate_image(img, allowed_rgb):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255.")
            if a == 255 and (r, g, b) not in allowed_rgb:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette.")


def draw_lotus_bud_seat():
    random.seed(42)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pink = [hex_to_rgba(c) for c in PALETTE["pink"]]
    kinari = [hex_to_rgba(c) for c in PALETTE["kinari"]]
    stone = [hex_to_rgba(c) for c in PALETTE["stone"]]

    cx = 15

    # Silhouette half-widths per row (y = 4..27): plump smooth round drum stool, zero spikes
    body_hw = {
        4: 6,
        5: 9,
        6: 11,
        7: 12,
        8: 12,
        9: 12,
        10: 13,
        11: 13,
        12: 13,
        13: 13,
        14: 13,
        15: 13,
        16: 13,
        17: 13,
        18: 12,
        19: 12,
        20: 12,
        21: 11,
        22: 11,
        23: 10,
        24: 10,
        25: 9,
        26: 7,
        27: 4,
    }

    # Smooth flat circular top plane in 3/4 view (y = 4..13, ~42% of stool height)
    top_hw = {
        4: 6,
        5: 9,
        6: 11,
        7: 12,
        8: 12,
        9: 12,
        10: 12,
        11: 11,
        12: 9,
        13: 6,
    }

    body_mask = set()
    for y, hw in body_hw.items():
        for x in range(cx - hw, cx + hw + 1):
            body_mask.add((x, y))

    top_mask = set()
    for y, hw in top_hw.items():
        for x in range(cx - hw, cx + hw + 1):
            top_mask.add((x, y))

    # Precompute bottom-most y of top plane and stool body for each x column
    y_top_front = {}
    for x in range(w):
        ys = [y for (px_x, y) in top_mask if px_x == x]
        if ys:
            y_top_front[x] = max(ys)

    y_bot = {}
    for x in range(w):
        ys = [y for (px_x, y) in body_mask if px_x == x]
        if ys:
            y_bot[x] = max(ys)

    # 1. Soft opaque contact shadow underneath the stone base (offset slightly bottom-right)
    for x, yb in y_bot.items():
        if 6 <= x <= 25:
            sy1 = yb + 1
            if 0 <= sy1 < h and (x, sy1) not in body_mask:
                col1 = stone[0] if 11 <= x <= 24 else stone[1]
                draw.point((x, sy1), fill=col1)
        if 12 <= x <= 21:
            sy2 = yb + 2
            if 0 <= sy2 < h and (x, sy2) not in body_mask:
                draw.point((x, sy2), fill=stone[1])
    # Slight right-side shadow tuck
    if (23, 27) not in body_mask:
        draw.point((23, 27), fill=stone[1])

    # Identify outer 1px outline of the pink granite stool (4-connected boundary)
    outline_mask = set()
    for (x, y) in body_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in body_mask:
                outline_mask.add((x, y))
                break

    # 2. Fill smooth flat top surface
    granite_flecks = {
        (10, 7): kinari[5],
        (14, 6): pink[4],
        (12, 10): pink[4],
        (18, 8): pink[5],
        (21, 9): pink[3],
        (16, 11): pink[3],
    }

    for (x, y) in top_mask:
        if (x, y) in outline_mask:
            continue
        if y == y_top_front.get(x):
            # Crisp front stone rim bevel catching top-left light
            if x <= 13:
                col = kinari[5]
            elif x <= 21:
                col = pink[5]
            else:
                col = pink[4]
        else:
            val = (x - 6) + (y - 5) * 1.6
            if val < 11.5:
                col = pink[5]
            elif val < 20.5:
                col = pink[4]
            else:
                col = pink[3]
            if (x, y) in granite_flecks:
                col = granite_flecks[(x, y)]
        draw.point((x, y), fill=col)

    # 3. Fill front drum carved with one ring of 8 wide rounded lotus petals (4 visible across front 180 deg)
    # Petal arch top y-coordinates: wide rounded domes pointing up, zero sharp spikes
    arch_start = {
        # Far-left foreshortened petal (x = 3..5)
        3: 13,
        4: 13,
        5: 14,
        # Front-left wide rounded petal (x = 7..14)
        7: 17,
        8: 16,
        9: 15,
        10: 15,
        11: 15,
        12: 15,
        13: 16,
        14: 17,
        # Front-right wide rounded petal (x = 16..23)
        16: 17,
        17: 16,
        18: 15,
        19: 15,
        20: 15,
        21: 15,
        22: 16,
        23: 17,
        # Far-right foreshortened petal (x = 25..27)
        25: 14,
        26: 13,
        27: 13,
    }

    for (x, y) in body_mask:
        if (x, y) in outline_mask or (x, y) in top_mask:
            continue

        yb = y_bot[x]
        yt = y_top_front.get(x, 9)

        # 1px dark overhang lip directly under the smooth flat seat
        if y == yt + 1:
            col = pink[2] if x <= 14 else pink[1]
            draw.point((x, y), fill=col)
            continue

        # 2px carved round base plinth ring at bottom of petals (for x = 5..25)
        if 5 <= x <= 25 and y >= yb - 2:
            if y == yb - 2:
                # Recessed horizontal base crease
                col = pink[2] if x <= 13 else pink[1]
            else:
                # Rounded stone foot ring shaded top-left to bottom-right
                if x <= 11:
                    col = pink[4]
                elif x <= 17:
                    col = pink[3]
                elif x <= 21:
                    col = pink[2]
                else:
                    col = pink[1]
            draw.point((x, y), fill=col)
            continue

        # Curved vertical petal grooves following the drum taper (4 petals in front = 8 around cylinder)
        left_groove_x = 7 if y >= 21 else 6
        right_groove_x = 23 if y >= 21 else 24

        if x == 15:
            # Center groove between the two main front petals
            col = pink[1] if y <= 17 else pink[2]
            if y >= yb - 3:
                col = pink[1]
            draw.point((x, y), fill=col)
            continue

        if x == left_groove_x:
            col = pink[2] if y >= 16 else pink[1]
            draw.point((x, y), fill=col)
            continue

        if x == right_groove_x:
            col = pink[1]
            draw.point((x, y), fill=col)
            continue

        # Determine which of the 4 visible rounded petals (x) belongs to and shade with 3D relief
        if x < left_groove_x:
            # Far-left side petal (lit cylinder edge)
            ys = arch_start.get(x, 14)
            if y < ys:
                col = pink[2]
            elif y == ys:
                col = pink[5] if x <= 4 else pink[4]
            else:
                if x <= 4 and y <= 18:
                    col = pink[4]
                else:
                    col = pink[3]
        elif x < 15:
            # Front-left wide rounded lotus petal (8px wide, catches main top-left light)
            xl = left_groove_x + 1
            ys = arch_start.get(x, 17)
            if y < ys:
                # Recessed spandrel pocket between petal arches
                col = pink[1] if y == ys - 1 else pink[2]
            elif y == ys:
                # Rounded petal arch crown catching top-left light
                col = pink[5] if x <= 12 else pink[4]
            else:
                # Convex petal volume + vertical shading toward base
                if x == xl:
                    col = pink[5] if y <= 19 else pink[4]
                elif x <= 11:
                    if y <= 17 and x in (9, 10):
                        col = pink[5]
                    elif y <= 21:
                        col = pink[4]
                    else:
                        col = pink[3]
                elif x <= 13:
                    col = pink[4] if y <= 18 else pink[3]
                else:
                    col = pink[3] if y <= 20 else pink[2]
        elif x < right_groove_x:
            # Front-right wide rounded lotus petal (8px wide, shaded right side of cylinder)
            xr = right_groove_x - 1
            ys = arch_start.get(x, 17)
            if y < ys:
                col = pink[1]
            elif y == ys:
                # Top-left ridge of petal still catches light
                if x in (18, 19):
                    col = pink[5]
                elif x <= 21:
                    col = pink[4]
                else:
                    col = pink[3]
            else:
                if x in (16, 17):
                    col = pink[4] if y <= 19 else pink[3]
                elif x in (18, 19):
                    col = pink[4] if y <= 17 else pink[3]
                elif x in (20, 21):
                    col = pink[3] if y <= 19 else pink[2]
                elif x == xr:
                    col = pink[2] if y <= 21 else pink[1]
                else:
                    col = pink[2]
        else:
            # Far-right side petal (deepest cylinder shadow)
            ys = arch_start.get(x, 14)
            if y < ys:
                col = pink[1]
            elif y == ys:
                col = pink[3] if x == 25 else pink[2]
            else:
                col = pink[2] if (x == 25 and y <= 18) else pink[1]

        draw.point((x, y), fill=col)

    # 4. Draw clean 1px dark material outline around the entire pink stone stool
    for (x, y) in outline_mask:
        draw.point((x, y), fill=pink[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()
    sprite = draw_lotus_bud_seat()

    if sprite.size != (32, 32):
        raise ValueError(f"Expected 32x32 sprite, got {sprite.size}")

    validate_image(sprite, allowed_rgb)

    out_path = pathlib.Path(out_dir) / "fa-temple-stone-lotus-bud-seat.png"
    sprite.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()