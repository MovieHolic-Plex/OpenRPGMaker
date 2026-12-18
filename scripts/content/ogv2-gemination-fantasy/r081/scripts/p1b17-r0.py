import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_ellipse_mask(mask, cx, cy, rx, ry):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask[y][x] = True


def draw_berry(img, bx, by, size, tone_shift, white_ramp, white_set):
    w = white_ramp

    def cl(idx):
        return w[max(0, min(len(w) - 1, idx + tone_shift))]

    outline_pts = []
    interior_pts = []

    if size == 4:
        for dx in (1, 2):
            outline_pts.append((dx, 0))
            outline_pts.append((dx, 3))
        for dy in (1, 2):
            outline_pts.append((0, dy))
            outline_pts.append((3, dy))
        interior_pts = [
            (1, 1, cl(6)),
            (2, 1, cl(5)),
            (1, 2, cl(4)),
            (2, 2, cl(3)),
        ]
    elif size == 5:
        for dx in (1, 2, 3):
            outline_pts.append((dx, 0))
            outline_pts.append((dx, 4))
        for dy in (1, 2, 3):
            outline_pts.append((0, dy))
            outline_pts.append((4, dy))
        interior_pts = [
            (1, 1, cl(6)), (2, 1, cl(6)), (3, 1, cl(4)),
            (1, 2, cl(5)), (2, 2, cl(5)), (3, 2, cl(3)),
            (1, 3, cl(4)), (2, 3, cl(3)), (3, 3, cl(2)),
        ]
    elif size == 6:
        for dx in (2, 3):
            outline_pts.append((dx, 0))
            outline_pts.append((dx, 5))
        for dy in (1, 4):
            outline_pts.append((1, dy))
            outline_pts.append((4, dy))
        for dy in (2, 3):
            outline_pts.append((0, dy))
            outline_pts.append((5, dy))
        interior_pts = [
            (2, 1, cl(6)), (3, 1, cl(5)),
            (1, 2, cl(6)), (2, 2, cl(6)), (3, 2, cl(5)), (4, 2, cl(4)),
            (1, 3, cl(5)), (2, 3, cl(5)), (3, 3, cl(4)), (4, 3, cl(3)),
            (2, 4, cl(3)), (3, 4, cl(2)),
        ]

    half = size / 2.0
    for dx, dy in outline_pts:
        px, py = bx + dx, by + dy
        if 0 <= px < img.width and 0 <= py < img.height:
            cur = img.getpixel((px, py))
            if cur in white_set:
                if dx < half and dy < half:
                    put_px(img, px, py, w[2])
                else:
                    put_px(img, px, py, w[1])
            else:
                put_px(img, px, py, w[0])

    for dx, dy, col in interior_pts:
        put_px(img, bx + dx, by + dy, col)


def draw_wild_snowberry_spray():
    random.seed(42)
    W, H = 32, 32
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    _draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    grn = PAL["green"]
    mid = PAL["midori"]
    wd = PAL["wood"]
    wh = PAL["white"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under mound and overhanging front bunch/stem
    shadow_outer = [[False] * W for _ in range(H)]
    shadow_inner = [[False] * W for _ in range(H)]
    fill_ellipse_mask(shadow_outer, 8.5, 25.5, 6.2, 2.2)
    fill_ellipse_mask(shadow_outer, 22.5, 25.5, 6.2, 2.2)
    fill_ellipse_mask(shadow_outer, 15.0, 27.8, 5.5, 2.1)

    fill_ellipse_mask(shadow_inner, 9.0, 25.3, 4.8, 1.5)
    fill_ellipse_mask(shadow_inner, 22.0, 25.3, 4.8, 1.5)
    fill_ellipse_mask(shadow_inner, 15.0, 27.6, 4.0, 1.4)

    for y in range(H):
        for x in range(W):
            if shadow_inner[y][x]:
                put_px(img, x, y, ink[0])
            elif shadow_outer[y][x]:
                put_px(img, x, y, asp[0])

    # 2. Dark green foliage mound (3/4 top-down crown + front leafy banks + front stem alcove)
    fmask = [[False] * W for _ in range(H)]
    fill_ellipse_mask(fmask, 15.5, 10.5, 8.2, 5.2)   # Upper-back crown (top plane)
    fill_ellipse_mask(fmask, 8.2, 14.5, 6.2, 5.2)    # Mid-left bough
    fill_ellipse_mask(fmask, 22.8, 14.8, 6.2, 5.2)   # Mid-right bough
    fill_ellipse_mask(fmask, 8.6, 20.2, 5.8, 4.8)    # Front-left face
    fill_ellipse_mask(fmask, 22.4, 20.2, 5.8, 4.8)   # Front-right face
    fill_ellipse_mask(fmask, 15.5, 16.5, 5.8, 4.8)   # Center core behind front cluster

    # Organic stray leaf tips along outer contour
    leaf_protrusions = [
        (2, 13), (2, 14), (1, 18), (2, 19),
        (4, 24), (5, 25), (26, 25), (27, 24),
        (29, 18), (29, 19), (28, 12), (14, 5), (17, 5),
    ]
    for lx, ly in leaf_protrusions:
        if 0 <= lx < W and 0 <= ly < H:
            fmask[ly][lx] = True

    # Carve slight front-bottom recess so bare front stem sits cleanly in front of dark cleft
    for y in range(23, 28):
        for x in range(13, 18):
            fmask[y][x] = False

    # Base 3/4 top-left directional shading across the foliage mound
    for y in range(H):
        for x in range(W):
            if not fmask[y][x]:
                continue
            # Top plane (~y 5..15) vs front face (~y 16..25), lit from top-left
            light_val = (15.5 - x) * 0.45 + (15.0 - y) * 0.85
            if 12 <= x <= 18 and y >= 19:
                col = fol[0] if y >= 21 else fol[1]
            elif light_val > 4.5:
                col = fol[3]
            elif light_val > 0.5:
                col = fol[2]
            elif light_val > -4.0:
                col = grn[1] if (x + y) % 3 == 0 else fol[1]
            else:
                col = mid[1] if (x + y) % 2 == 0 else fol[1]
            put_px(img, x, y, col)

    # Hand-placed oval snowberry leaf clumps (highlight, mid-leaf, dark tuck shadow)
    leaf_clumps = [
        # Upper-left & top crown (top plane, brightest dark-green leaves)
        (10, 8, fol[4], fol[3], fol[1]),
        (13, 7, fol[4], fol[3], fol[1]),
        (17, 7, fol[3], fol[2], fol[1]),
        (6, 12, fol[4], fol[3], fol[1]),
        (10, 12, fol[4], fol[3], fol[1]),
        (4, 15, fol[3], fol[2], fol[1]),
        (8, 16, fol[3], fol[2], fol[0]),
        # Front-left face (layered depth)
        (5, 19, fol[3], fol[2], fol[0]),
        (9, 19, fol[2], grn[1], fol[0]),
        (6, 22, fol[2], fol[1], fol[0]),
        (10, 22, fol[2], fol[1], fol[0]),
        # Right crown & front-right face (shaded side)
        (20, 11, fol[3], fol[2], fol[1]),
        (25, 13, fol[2], grn[2], fol[0]),
        (22, 16, fol[2], grn[1], fol[0]),
        (26, 17, fol[2], fol[1], fol[0]),
        (21, 20, fol[2], fol[1], fol[0]),
        (25, 21, grn[1], fol[1], fol[0]),
        (22, 23, fol[1], mid[1], fol[0]),
    ]
    for lx, ly, c_hi, c_mid, c_sh in leaf_clumps:
        pts = [
            (lx, ly, c_hi), (lx + 1, ly, c_hi),
            (lx - 1, ly + 1, c_mid), (lx, ly + 1, c_mid), (lx + 1, ly + 1, c_mid),
            (lx, ly + 2, c_sh), (lx + 1, ly + 2, c_sh),
        ]
        for px, py, c in pts:
            if 0 <= px < W and 0 <= py < H and fmask[py][px]:
                put_px(img, px, py, c)

    # Subtle cool bluish-green snowberry leaf accents on top-left plane
    for ax, ay in [(11, 8), (6, 12), (9, 11)]:
        if fmask[ay][ax]:
            put_px(img, ax, ay, mid[4])

    # Cast shadows on the dark green mound directly beneath the three snowberry bunches
    bunch_shadows = []
    for y in range(4, 12):
        for x in range(3, 11):
            bunch_shadows.append((x, y))
    for y in range(5, 13):
        for x in range(21, 29):
            bunch_shadows.append((x, y))
    for y in range(12, 22):
        for x in range(9, 22):
            bunch_shadows.append((x, y))
    for sx, sy in bunch_shadows:
        if 0 <= sx < W and 0 <= sy < H and fmask[sy][sx]:
            put_px(img, sx, sy, fol[0] if sy >= 15 or sx >= 18 else fol[1])

    # Enforce foliage[0] outline on outer boundary of the green mound
    for y in range(H):
        for x in range(W):
            if not fmask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < W and 0 <= ny < H) or not fmask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put_px(img, x, y, fol[0])

    # 3. Three low arching branches + bare front stem (wood ramp)
    wood_core = {}

    # Central fork & Branch 1 (left low branch carrying upper-left bunch + twig tip)
    branch_1_pixels = [
        (14, 8, wd[5]), (13, 7, wd[5]), (12, 7, wd[5]), (11, 6, wd[5]), (10, 6, wd[4]), (9, 6, wd[4]),
        (14, 9, wd[2]), (13, 8, wd[3]), (12, 8, wd[2]), (11, 7, wd[3]), (10, 7, wd[2]), (9, 7, wd[2]),
        (2, 7, wd[4]),  # Far-left terminal twig tip
    ]
    # Branch 2 (right low branch carrying upper-right bunch + twig tip)
    branch_2_pixels = [
        (16, 8, wd[4]), (17, 7, wd[4]), (18, 7, wd[5]), (19, 7, wd[4]), (20, 7, wd[4]), (21, 7, wd[3]), (22, 7, wd[3]),
        (16, 9, wd[2]), (17, 8, wd[2]), (18, 8, wd[2]), (19, 8, wd[2]), (20, 8, wd[1]), (21, 8, wd[1]),
        (29, 9, wd[3]),  # Far-right terminal twig tip
    ]
    # Branch 3 (front-center low branch arching forward from upper hub into largest bunch)
    branch_3_pixels = [
        (15, 8, wd[5]),
        (15, 9, wd[4]),
        (14, 10, wd[5]), (15, 10, wd[4]), (16, 10, wd[2]),
        (13, 10, wd[4]), (17, 10, wd[2]),
        (15, 11, wd[3]),
    ]
    # Bare front stem below overhanging largest bunch (y=20..28), including side node & root flare
    bare_stem_pixels = [
        # Cast shadow zone directly under overhanging white berry cluster (y=20..21)
        (14, 20, wd[1]), (15, 20, wd[1]),
        (14, 21, wd[1]), (15, 21, wd[1]),
        # Transition out of overhang shadow (y=22)
        (14, 22, wd[3]), (15, 22, wd[2]), (16, 22, wd[1]),
        # Lit bare stem shaft (y=23..26) + small pruned twig node on left (y=24)
        (14, 23, wd[5]), (15, 23, wd[4]), (16, 23, wd[2]),
        (12, 24, wd[4]), (13, 24, wd[4]), (14, 24, wd[5]), (15, 24, wd[3]), (16, 24, wd[2]),
        (14, 25, wd[5]), (15, 25, wd[4]), (16, 25, wd[2]),
        (14, 26, wd[4]), (15, 26, wd[3]), (16, 26, wd[1]),
        # Root collar flare at base (y=27..28)
        (13, 27, wd[4]), (14, 27, wd[4]), (15, 27, wd[3]), (16, 27, wd[2]), (17, 27, wd[1]),
        (14, 28, wd[2]), (15, 28, wd[1]),
    ]

    for px, py, col in branch_1_pixels + branch_2_pixels + branch_3_pixels + bare_stem_pixels:
        wood_core[(px, py)] = col

    # Outline all wood pixels with wood[0] (darkest shade of wood ramp)
    for (px, py) in wood_core:
        for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
            if (nx, ny) not in wood_core:
                put_px(img, nx, ny, wd[0])

    # Paint wood core pixels
    for (px, py), col in wood_core.items():
        put_px(img, px, py, col)

    # Small foliage leaf tuck at the very back of the branch junction so it roots into the crown
    put_px(img, 15, 7, fol[0])
    put_px(img, 15, 6, fol[3])

    # 4. Three bunches of chalk-white snowberries (white ramp)
    white_set = set(wh)

    # Bunch 1: Upper-left branch cluster (x=3..9, y=3..10)
    bunch_1 = [
        (6, 3, 4, -1),
        (5, 7, 4, -1),
        (3, 6, 4, 0),
        (5, 5, 5, 0),
        (3, 3, 5, 0),
    ]
    for bx, by, sz, sh in bunch_1:
        draw_berry(img, bx, by, sz, sh, wh, white_set)

    # Bunch 2: Upper-right branch cluster (x=22..28, y=4..11)
    bunch_2 = [
        (25, 7, 4, -1),
        (23, 8, 4, -1),
        (25, 4, 4, -1),
        (24, 6, 5, -1),
        (22, 4, 5, 0),
    ]
    for bx, by, sz, sh in bunch_2:
        draw_berry(img, bx, by, sz, sh, wh, white_set)

    # Bunch 3: Largest front-center cluster projecting forward over the bare front stem (x=9..21, y=10..20)
    bunch_3 = [
        (12, 10, 4, 0),
        (16, 10, 4, -1),
        (9, 12, 4, 0),
        (18, 12, 4, -1),
        (10, 15, 4, 0),
        (17, 15, 4, -1),
        (16, 13, 5, -1),
        (10, 13, 5, 0),
        (13, 16, 5, 0),   # Lowest hanging front berry projecting over bare front stem
        (12, 11, 6, 0),   # Plump focal crown berry at front-top center of largest bunch
    ]
    for bx, by, sz, sh in bunch_3:
        draw_berry(img, bx, by, sz, sh, wh, white_set)

    # Ensure every exterior pixel of every white snowberry bunch is outlined strictly in white[0]
    to_outline = []
    for y in range(H):
        for x in range(W):
            if img.getpixel((x, y)) in white_set:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < W and 0 <= ny < H) or img.getpixel((nx, ny)) not in white_set:
                        to_outline.append((x, y))
                        break
    for x, y in to_outline:
        put_px(img, x, y, wh[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    opaque_pixels = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")
    if opaque_pixels == 0:
        raise ValueError("Sprite contains no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-wild-snowberry-spray"
    img = draw_wild_snowberry_spray()
    validate_sprite(img, (32, 32))

    out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()