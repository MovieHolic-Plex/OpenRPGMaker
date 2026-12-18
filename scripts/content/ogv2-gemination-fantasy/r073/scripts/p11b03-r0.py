import os
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def draw_trestle_leg(img, x_foot0, x_post0, is_right):
    wood = PAL["wood"]
    pave = PAL["pavement"]

    # Ground contact shadow strictly under each outer wooden trestle foot (nothing under loofahs)
    for x in range(x_foot0 + 1, x_foot0 + 6):
        shade = pave[1] if (x == x_foot0 + 1 or x == x_foot0 + 5) else pave[0]
        put_px(img, x, 30, shade)
    sx = x_foot0 + 6
    for y in range(24, 30):
        shade = pave[1] if (y == 24 or y == 29) else pave[0]
        put_px(img, sx, y, shade)

    # 3/4 Trestle base skid (x_foot0 .. x_foot0+5, y = 21..29)
    fill_rect(img, x_foot0, 21, x_foot0 + 5, 29, wood[0])

    # Top plane of trestle skid wrapping around and projecting in front of post
    top_cols = [wood[5], wood[5], wood[4], wood[3]] if is_right else [wood[6], wood[6], wood[5], wood[4]]
    for y in range(22, 27):
        for i in range(4):
            put_px(img, x_foot0 + 1 + i, y, top_cols[i])
    # Subtle wood grain / bevel at back edge of skid
    put_px(img, x_foot0 + 1, 22, wood[4] if is_right else wood[5])
    put_px(img, x_foot0 + 4, 26, wood[3])

    # Front vertical end-face of trestle skid (y = 27..28)
    front_cols = [wood[3], wood[3], wood[2], wood[1]] if is_right else [wood[4], wood[4], wood[3], wood[2]]
    for y in range(27, 29):
        for i in range(4):
            put_px(img, x_foot0 + 1 + i, y, front_cols[i])

    # Upright wooden post (x_post0 .. x_post0+3, y = 10..24) mortised into skid
    c_left = wood[4] if is_right else wood[5]
    c_right = wood[2] if is_right else wood[3]
    for y in range(11, 24):
        put_px(img, x_post0, y, wood[0])
        put_px(img, x_post0 + 1, y, c_left)
        put_px(img, x_post0 + 2, y, c_right)
        put_px(img, x_post0 + 3, y, wood[0])

    # Wood grain ticks and mortise seam on upright post
    put_px(img, x_post0 + 1, 15, wood[3] if is_right else wood[4])
    put_px(img, x_post0 + 2, 19, wood[1] if is_right else wood[2])
    put_px(img, x_post0 + 1, 24, wood[2] if is_right else wood[3])
    put_px(img, x_post0 + 2, 24, wood[1])


def draw_overhead_rack(img):
    wood = PAL["wood"]

    # Back horizontal top beam (x = 2..45, y = 1..4)
    fill_rect(img, 2, 1, 45, 4, wood[0])
    for x in range(3, 45):
        top_c = wood[6] if x < 27 else wood[5]
        if x in (9, 23, 38):
            top_c = wood[5] if x < 27 else wood[4]
        face_c = wood[3] if x < 29 else wood[2]
        put_px(img, x, 2, top_c)
        put_px(img, x, 3, face_c)

    # Front main hanging bar (x = 1..46, y = 7..10) with 1px overhanging ends
    fill_rect(img, 1, 7, 46, 10, wood[0])
    for x in range(2, 46):
        top_c = wood[6] if x < 28 else wood[5]
        if x in (7, 16, 32, 41):
            top_c = wood[5] if x < 28 else wood[4]
        face_c = wood[4] if x < 28 else wood[3]
        if x in (6, 17, 26, 39):
            face_c = wood[3] if x < 28 else wood[2]
        put_px(img, x, 8, top_c)
        put_px(img, x, 9, face_c)
    # Shaded underside/end nuance on right overhang
    put_px(img, 45, 9, wood[2])

    # Six 3/4 top-plane front-to-back cross-slats forming the slatted overhead rack (y = 2..8)
    slat_cores = [(3, 4), (11, 12), (19, 20), (27, 28), (35, 36), (43, 44)]
    for xL, xR in slat_cores:
        cL = wood[6] if xL < 30 else wood[5]
        cR = wood[5] if xR < 30 else wood[4]
        for y in range(3, 8):
            put_px(img, xL, y, cL)
            put_px(img, xR, y, cR)
            # Side outlines across the open 3/4 trellis windows (y = 4..7)
            if 4 <= y <= 7:
                put_px(img, xL - 1, y, wood[0])
                put_px(img, xR + 1, y, wood[0])
            elif y == 3:
                if xL > 3:
                    put_px(img, xL - 1, y, wood[2])
                if xR < 44:
                    put_px(img, xR + 1, y, wood[1])
        # Wooden dowel / mortise joint marks where slats meet back and front beams
        put_px(img, xR, 2, wood[4] if xR < 30 else wood[3])
        put_px(img, xL, 8, wood[5] if xL < 30 else wood[4])
        put_px(img, xR, 8, wood[4] if xR < 30 else wood[3])

    # Small diagonal carpenter knee-braces under upper corners
    # Left brace (x = 6..8, y = 11..13)
    put_px(img, 6, 11, wood[4])
    put_px(img, 7, 11, wood[3])
    put_px(img, 8, 11, wood[0])
    put_px(img, 6, 12, wood[3])
    put_px(img, 7, 12, wood[0])
    put_px(img, 6, 13, wood[0])

    # Right brace (x = 39..41, y = 11..13)
    put_px(img, 39, 11, wood[0])
    put_px(img, 40, 11, wood[3])
    put_px(img, 41, 11, wood[2])
    put_px(img, 40, 12, wood[0])
    put_px(img, 41, 12, wood[2])
    put_px(img, 41, 13, wood[0])


def draw_hanging_loofah(img, cx, y_top, y_bot, variant):
    straw = PAL["straw"]
    moss = PAL["moss"]
    cream = PAL["cream"]
    wood = PAL["wood"]

    right_bias = variant == 2

    # Hemp twine loop wrapped tightly over the front wooden top bar (y = 8..10)
    put_px(img, cx - 1, 8, cream[5])
    put_px(img, cx, 8, cream[4])
    put_px(img, cx + 1, 8, wood[2])

    put_px(img, cx - 1, 9, cream[4])
    put_px(img, cx, 9, cream[3])
    put_px(img, cx + 1, 9, wood[1])

    put_px(img, cx - 1, 10, cream[0])
    put_px(img, cx, 10, cream[3])
    put_px(img, cx + 1, 10, cream[0])

    # Optional extra 1px twine drop on center gourd so heights stagger naturally
    if y_top == 13:
        put_px(img, cx - 1, 11, cream[0])
        put_px(img, cx, 11, cream[2])
        put_px(img, cx + 1, 11, cream[0])
        y_stem = 12
    else:
        y_stem = 11

    # Dried olive-green gourd peduncle / stem (y_stem)
    put_px(img, cx - 1, y_stem, moss[0])
    put_px(img, cx, y_stem, moss[2] if right_bias else moss[3])
    put_px(img, cx + 1, y_stem, moss[0])

    # Row y_top: Calyx attachment & upper 3/4 rounded cap (5px wide)
    put_px(img, cx - 2, y_top, straw[0])
    put_px(img, cx - 1, y_top, straw[4] if right_bias else straw[5])
    put_px(img, cx, y_top, moss[1] if right_bias else moss[2])
    put_px(img, cx + 1, y_top, straw[3])
    put_px(img, cx + 2, y_top, straw[0])

    # Row y_top + 1: Top-lit rounded gourd shoulder (7px wide)
    y1 = y_top + 1
    put_px(img, cx - 3, y1, straw[0])
    put_px(img, cx - 2, y1, straw[5])
    put_px(img, cx - 1, y1, straw[4])
    put_px(img, cx, y1, straw[5])
    put_px(img, cx + 1, y1, straw[3])
    put_px(img, cx + 2, y1, straw[2] if right_bias else straw[3])
    put_px(img, cx + 3, y1, straw[0])

    # Row y_top + 2: Upper neck with longitudinal ribs emerging (7px wide)
    y2 = y_top + 2
    put_px(img, cx - 3, y2, straw[0])
    put_px(img, cx - 2, y2, straw[5])
    put_px(img, cx - 1, y2, straw[2])
    put_px(img, cx, y2, straw[5])
    put_px(img, cx + 1, y2, straw[2])
    put_px(img, cx + 2, y2, straw[3])
    put_px(img, cx + 3, y2, straw[0])

    # Main plump cylindrical ridged body (9px wide: 4 distinct vertical ribs, 3 vertical furrows)
    body_start = y_top + 3
    body_end = y_bot - 3
    span = max(1, body_end - body_start)

    for y in range(body_start, body_end + 1):
        t = (y - body_start) / span
        row_idx = y - body_start

        # Outlines
        put_px(img, cx - 4, y, straw[0])
        put_px(img, cx + 4, y, straw[0])

        # Rib 1 (far-left lit rib)
        if t < 0.35:
            r1 = straw[5]
        elif t < 0.80:
            r1 = straw[4]
        else:
            r1 = straw[3]

        # Groove 1 (left furrow)
        g1 = straw[2] if t < 0.65 else straw[1]

        # Rib 2 (front-left highlight rib)
        if t < 0.55:
            r2 = straw[5]
        elif t < 0.85:
            r2 = straw[4]
        else:
            r2 = straw[3]

        # Groove 2 (central furrow)
        g2 = straw[2] if t < 0.50 else straw[1]

        # Rib 3 (front-right midtone rib)
        if t < 0.25:
            r3 = straw[4]
        elif t < 0.80:
            r3 = straw[3]
        else:
            r3 = straw[2]

        # Groove 3 (shaded right furrow)
        g3 = straw[1]

        # Rib 4 (far-right shaded rim rib)
        if t < 0.40:
            r4 = straw[2] if right_bias else straw[3]
        elif t < 0.85:
            r4 = straw[2]
        else:
            r4 = straw[1]

        # Subtle staggered dry-fiber texture along the ribs without breaking vertical continuity
        if (row_idx + variant * 2) % 5 == 2 and t > 0.2:
            r1 = straw[3] if r1 == straw[4] else r1
        if (row_idx + variant * 3) % 5 == 3 and t < 0.75:
            r3 = straw[4] if r3 == straw[3] else r3

        put_px(img, cx - 3, y, r1)
        put_px(img, cx - 2, y, g1)
        put_px(img, cx - 1, y, r2)
        put_px(img, cx, y, g2)
        put_px(img, cx + 1, y, r3)
        put_px(img, cx + 2, y, g3)
        put_px(img, cx + 3, y, r4)

    # Row y_bot - 2: Lower taper with ribs converging (7px wide)
    yb2 = y_bot - 2
    put_px(img, cx - 3, yb2, straw[0])
    put_px(img, cx - 2, yb2, straw[3])
    put_px(img, cx - 1, yb2, straw[1])
    put_px(img, cx, yb2, straw[3])
    put_px(img, cx + 1, yb2, straw[1])
    put_px(img, cx + 2, yb2, straw[2])
    put_px(img, cx + 3, yb2, straw[0])

    # Row y_bot - 1: Rounded bottom tip (5px wide)
    yb1 = y_bot - 1
    put_px(img, cx - 2, yb1, straw[0])
    put_px(img, cx - 1, yb1, straw[2])
    put_px(img, cx, yb1, straw[2])
    put_px(img, cx + 1, yb1, straw[1])
    put_px(img, cx + 2, yb1, straw[0])

    # Row y_bot: Bottom outline & dried blossom nub (3px wide)
    put_px(img, cx - 1, y_bot, straw[0])
    put_px(img, cx, y_bot, straw[0])
    put_px(img, cx + 1, y_bot, straw[0])


def build_sprite():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Left and right wooden trestle legs + grounded contact shadows
    draw_trestle_leg(img, x_foot0=1, x_post0=2, is_right=False)
    draw_trestle_leg(img, x_foot0=41, x_post0=42, is_right=True)

    # 3/4 top-down slatted wooden overhead drying frame & top hanging bar
    draw_overhead_rack(img)

    # Three long ridged tan loofah gourds hanging side by side; open space beneath their tips
    draw_hanging_loofah(img, cx=13, y_top=12, y_bot=27, variant=0)
    draw_hanging_loofah(img, cx=24, y_top=13, y_bot=28, variant=1)
    draw_hanging_loofah(img, cx=35, y_top=12, y_bot=26, variant=2)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_sprite()
    validate_sprite(sprite, (48, 32))

    out_path = os.path.join(out_dir, "fa-garden-drying-loofahs.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()