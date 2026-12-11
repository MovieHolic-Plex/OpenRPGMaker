import math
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for colors in PAL.values()
    for c in colors
}


def validate_image(img, expected_size):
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
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_mushroom_pie():
    W, H = 32, 16
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    px = img.load()

    dish = PAL["concrete"]
    crust = PAL["orange"]
    gold = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    cx = 15.5

    # 1. Build 3/4 top-down geometry masks for the fluted ceramic dish frustum
    in_dish_top = [[False] * W for _ in range(H)]
    in_dish = [[False] * W for _ in range(H)]

    for y in range(H):
        for x in range(W):
            if ((x - cx) / 13.85) ** 2 + ((y - 5.0) / 5.45) ** 2 <= 1.0:
                in_dish_top[y][x] = True
                in_dish[y][x] = True
            else:
                for step in range(1, 41):
                    t = step / 40.0
                    cy_t = 5.0 + t * 4.30
                    rx_t = 13.85 - t * 1.50
                    ry_t = 5.45 - t * 0.40
                    if ((x - cx) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2 <= 1.0:
                        in_dish[y][x] = True
                        break

    # 4-connected outer dish outline
    is_dish_outline = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not in_dish[y][x]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= W or ny < 0 or ny >= H or not in_dish[ny][nx]:
                    is_dish_outline[y][x] = True
                    break

    # 2. Soft opaque contact shadow beneath the dish (shifted slightly bottom-right)
    for y in range(12, H):
        for x in range(6, 27):
            if in_dish[y][x]:
                continue
            above_dish = y > 0 and in_dish[y - 1][x]
            diag_dish = y > 0 and x > 0 and in_dish[y - 1][x - 1]
            if above_dish or (diag_dish and x >= 18):
                if 11 <= x <= 21 and above_dish:
                    px[x, y] = ink[0]
                elif 9 <= x <= 24:
                    px[x, y] = ink[1]
                else:
                    px[x, y] = dish[0]

    # Vertical flute column definitions (perspective-foreshortened toward sides)
    grooves = {4, 6, 8, 11, 14, 17, 20, 23, 25, 27}
    ridge_lit = {9, 12, 15, 18, 21}

    # 3. Golden pie region nested inside the glazed scalloped dish rim
    in_pie = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not in_dish_top[y][x] or is_dish_outline[y][x]:
                continue
            touches_outline = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < W and 0 <= ny < H and is_dish_outline[ny][nx]:
                    touches_outline = True
                    break
            if touches_outline:
                continue
            if y + 1 >= H or not in_dish_top[y + 1][x]:
                continue
            in_pie[y][x] = True

    # 4. Draw fluted ceramic dish (outline, fluted front face, scalloped glazed rim)
    for y in range(H):
        for x in range(W):
            if not in_dish[y][x]:
                continue
            if is_dish_outline[y][x]:
                px[x, y] = dish[0]
                continue
            if in_pie[y][x]:
                continue

            if not in_dish_top[y][x]:
                # Vertical fluted exterior front wall of the dish
                if x <= 13:
                    if x in grooves:
                        idx = 3
                    elif x in ridge_lit:
                        idx = 6
                    elif x <= 5:
                        idx = 4
                    else:
                        idx = 5
                elif x <= 19:
                    if x in grooves:
                        idx = 3 if x == 14 else 2
                    elif x in ridge_lit:
                        idx = 5 if x == 15 else 4
                    else:
                        idx = 4 if x == 16 else 3
                else:
                    if x in grooves:
                        idx = 2 if x == 20 else 1
                    elif x in ridge_lit:
                        idx = 3
                    else:
                        idx = 2 if x <= 24 else 1

                # Slight base darkening right above bottom outline
                if y + 1 < H and is_dish_outline[y + 1][x]:
                    idx = max(1, idx - 1)
                px[x, y] = dish[idx]
            else:
                # Scalloped glazed top rim framing the pie
                is_groove = x in grooves
                if y >= 6:
                    # Front lip synced directly with flutes below
                    if x <= 16:
                        idx = 5 if is_groove else 6
                    elif x <= 22:
                        idx = 4 if is_groove else 5
                    else:
                        idx = 3 if is_groove else 4
                else:
                    # Back and side glazed rim with top-left light
                    if x <= 16:
                        idx = 5 if is_groove else 6
                    elif x <= 23:
                        idx = 4 if is_groove else 5
                    else:
                        idx = 3 if is_groove else 4
                px[x, y] = dish[idx]

    # 5. Separate crimped pie crust ring from smooth inner golden dome
    is_pie_rim = [[False] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            if not in_pie[y][x]:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not in_pie[ny][nx]:
                    is_pie_rim[y][x] = True
                    break
            # Give left/right ends of the elliptical crust ring 2px perspective width
            if x in (5, 26) and 4 <= y <= 6:
                is_pie_rim[y][x] = True

    for y in range(H):
        for x in range(W):
            if not in_pie[y][x]:
                continue
            if is_pie_rim[y][x]:
                theta = math.atan2((y - 5.5) * 2.2, x - cx)
                crimp_peak = math.cos(16.0 * theta) > 0.0
                light = ((cx - x) / 12.0) * 0.65 + ((5.5 - y) / 4.5) * 0.35
                if crimp_peak:
                    if light > 0.30:
                        px[x, y] = crust[5]
                    elif light > -0.25:
                        px[x, y] = crust[4]
                    else:
                        px[x, y] = crust[3]
                else:
                    if light > 0.30:
                        px[x, y] = crust[3]
                    elif light > -0.20:
                        px[x, y] = crust[2]
                    elif light > -0.55:
                        px[x, y] = crust[1]
                    else:
                        px[x, y] = crust[0]
            else:
                # Smooth domed golden top crust
                d_light = ((14.5 - x) / 11.0) * 0.60 + ((5.0 - y) / 4.0) * 0.40
                if d_light > 0.42:
                    px[x, y] = crust[4]
                elif d_light > -0.18:
                    px[x, y] = crust[3]
                elif d_light > -0.62:
                    px[x, y] = crust[2]
                else:
                    px[x, y] = crust[1]

    # Subtle dark baked-crust seam along shaded outer crust edge
    for x in (22, 24, 26, 27):
        for y in range(6, 10):
            if is_pie_rim[y][x] and (y + 1 >= H or not in_pie[y + 1][x]):
                px[x, y] = crust[0]

    # 6. Decorate top crust with two crisp pastry mushroom shapes (left & right)
    def stamp_pastry_mushroom(mx, my, is_left):
        # Baked amber crease around top/sides of raised pastry cutout for 1x readability
        for dx in range(1, 5):
            if in_pie[my - 1][mx + dx]:
                px[mx + dx, my - 1] = crust[2]
        px[mx, my] = crust[2]
        px[mx + 5, my] = crust[1]
        if in_pie[my + 1][mx - 1]:
            px[mx - 1, my + 1] = crust[2]
        if in_pie[my + 1][mx + 6]:
            px[mx + 6, my + 1] = crust[1]

        # 4px rounded mushroom cap top (y = my) and 6px overhanging cap (y = my + 1)
        if is_left:
            cap_top = [gold[5], gold[5], gold[4], gold[4]]
            cap_mid = [gold[5], gold[4], gold[5], gold[4], gold[4], crust[4]]
        else:
            cap_top = [gold[5], gold[4], gold[4], crust[4]]
            cap_mid = [gold[5], gold[4], gold[4], gold[4], crust[4], crust[4]]

        for i, col in enumerate(cap_top):
            px[mx + 1 + i, my] = col
        for i, col in enumerate(cap_mid):
            px[mx + i, my + 1] = col

        # Deep under-cap overhang shadow + 2px pale pastry stem (y = my + 2)
        px[mx, my + 2] = crust[1]
        px[mx + 1, my + 2] = crust[0]
        px[mx + 2, my + 2] = gold[5]
        px[mx + 3, my + 2] = gold[4]
        px[mx + 4, my + 2] = crust[0]
        px[mx + 5, my + 2] = crust[1]

        # Stem base + cast shadow on golden dome (y = my + 3, my + 4)
        px[mx + 1, my + 3] = crust[2]
        px[mx + 2, my + 3] = gold[5] if is_left else gold[4]
        px[mx + 3, my + 3] = crust[4]
        px[mx + 4, my + 3] = crust[1]

        if in_pie[my + 4][mx + 2] and not is_pie_rim[my + 4][mx + 2]:
            px[mx + 2, my + 4] = crust[1]
        if in_pie[my + 4][mx + 3] and not is_pie_rim[my + 4][mx + 3]:
            px[mx + 3, my + 4] = crust[1]

    stamp_pastry_mushroom(8, 4, True)
    stamp_pastry_mushroom(18, 4, False)

    # 7. Central sunken steam hole revealing dark mushroom filling & lit bottom-right lip
    px[15, 4] = crust[1]
    px[16, 4] = crust[1]
    px[14, 5] = crust[2]
    px[15, 5] = cha[0]
    px[16, 5] = cha[0]
    px[17, 5] = crust[2]
    px[14, 6] = crust[2]
    px[15, 6] = crust[0]
    px[16, 6] = crust[0]
    px[17, 6] = crust[4]
    px[15, 7] = crust[5]
    px[16, 7] = crust[4]

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_mushroom_pie()
    validate_image(sprite, (32, 16))
    out_path = os.path.join(out_dir, "fa-market-mushroom-pie.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()