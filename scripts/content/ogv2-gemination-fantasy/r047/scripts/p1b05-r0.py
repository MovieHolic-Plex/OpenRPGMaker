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
VALID_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect_fill(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_w
                y = idx // expected_w
                raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_hinged_double_reading_desk():
    """
    48x32 px: Two sloping oak tops angle inward over a shared trestle,
    each carrying an open book with a broad page edge facing the reader.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    w0, w1, w2, w3, w4, w5, w6 = PAL["wood"]
    fw3, fw4, fw5 = PAL["floorwood"][3], PAL["floorwood"][4], PAL["floorwood"][5]
    cr0, cr1, cr2, cr3, cr4, cr5, cr6 = PAL["cream"]
    mp0, mp1, mp2, mp3, mp4, _ = PAL["maple"]
    md0, md1, md2, md3, md4 = PAL["midori"][0:5]
    yl0, yl1, yl2, yl3, yl4, yl5 = PAL["yellow"]
    sh_deep = PAL["ink"][0]
    sh_soft = PAL["asphalt"][0]

    # 1. Grounded contact shadow (opaque dark ramp shades)
    hline(img, 5, 16, 29, sh_deep)
    hline(img, 6, 14, 30, sh_soft)
    hline(img, 31, 42, 29, sh_deep)
    hline(img, 33, 41, 30, sh_soft)
    hline(img, 17, 30, 29, sh_soft)

    # 2. Shared oak trestle base (3/4 perspective back legs, skids, stretcher, front legs)
    # Back-left and back-right trestle legs (receded 2 px higher and shaded darker)
    rect_fill(img, 12, 18, 15, 26, w0)
    rect_fill(img, 13, 19, 14, 25, w2)
    vline(img, 14, 19, 25, w1)

    rect_fill(img, 32, 18, 35, 26, w0)
    rect_fill(img, 33, 19, 34, 25, w1)

    # 3/4 transverse trestle foot skids uniting front and back legs
    # Left skid
    hline(img, 10, 15, 26, w0)
    hline(img, 6, 15, 27, w0)
    hline(img, 10, 14, 27, w4)
    hline(img, 6, 14, 28, w3)
    put(img, 6, 28, w0)
    put(img, 15, 28, w0)
    hline(img, 7, 10, 27, fw4)
    hline(img, 6, 13, 29, w0)

    # Right skid
    hline(img, 32, 37, 26, w0)
    hline(img, 32, 41, 27, w0)
    hline(img, 33, 37, 27, w3)
    hline(img, 33, 41, 28, w2)
    put(img, 32, 28, w0)
    put(img, 41, 28, w0)
    hline(img, 37, 40, 27, w4)
    hline(img, 34, 41, 29, w0)

    # Shared under-desk cross-apron bearer & central king-post under the hinge
    rect_fill(img, 9, 16, 38, 20, w0)
    rect_fill(img, 10, 17, 37, 19, w1)
    hline(img, 10, 22, 19, w2)

    # Central king-post dropping from hinge axis into the shared stretcher
    rect_fill(img, 22, 16, 25, 25, w0)
    vline(img, 23, 17, 24, w4)
    vline(img, 24, 17, 24, w2)

    # Heavy shared horizontal stretcher beam with protruding wedged tusk tenons
    rect_fill(img, 4, 22, 43, 25, w0)
    hline(img, 5, 22, 23, fw4)
    hline(img, 25, 42, 23, w5)
    hline(img, 5, 22, 24, w4)
    hline(img, 25, 42, 24, w3)
    # Tusk tenon vertical wooden wedges outside the legs
    vline(img, 5, 21, 25, w0)
    vline(img, 5, 22, 24, fw5)
    vline(img, 42, 21, 25, w0)
    vline(img, 42, 22, 24, w5)

    # Front trestle posts (overlapping stretcher with mortise peg highlights)
    # Left front post
    rect_fill(img, 7, 18, 10, 28, w0)
    vline(img, 8, 19, 27, fw4)
    vline(img, 9, 19, 27, w4)
    put(img, 8, 23, fw5)
    put(img, 9, 23, w2)

    # Right front post
    rect_fill(img, 37, 18, 40, 28, w0)
    vline(img, 38, 19, 27, w4)
    vline(img, 39, 19, 27, w2)
    put(img, 38, 23, fw4)
    put(img, 39, 23, w1)

    # 3. Two inward-angling sloping oak tops meeting at central hinged spine
    # Concave chevron shift: center seam (x=23..24) sits at y=2..17,
    # outer wings swing forward by +4 px toward the reader so both tops angle inward.
    def wing_shift(x):
        if x <= 23:
            d = 23 - x
        else:
            d = x - 24
        return (d + 2) // 5

    # Outer side thickness cheeks of the two oak boards
    vline(img, 2, 7, 20, w0)
    vline(img, 45, 7, 20, w0)

    for x in range(3, 45):
        s = wing_shift(x)
        is_left = x <= 23

        # Cast shadow onto trestle apron right below the overhanging desk bottom
        if 8 <= x <= 39 and img.getpixel((x, 18 + s))[3] == 255:
            put(img, x, 18 + s, w0)

        # Back outline
        put(img, x, 2 + s, w0)

        # Top moulding bevel
        if is_left:
            top_col = fw5 if x < 16 else fw4
        else:
            top_col = fw4 if x < 36 else w5
        put(img, x, 3 + s, top_col)

        # Sloping oak reading plane (y = 4+s .. 13+s)
        for dy in range(4, 14):
            y = dy + s
            if is_left:
                if x == 3:
                    col = fw5
                elif dy <= 7:
                    col = fw4
                elif dy <= 11:
                    col = w5
                else:
                    col = w4
                # Subtle oak grain streaks following the angled board
                if (x + dy * 2) % 7 == 0 and 4 < x < 22 and dy < 13:
                    col = w4 if dy <= 8 else w3
            else:
                if x == 44:
                    col = w2
                elif dy <= 6 and x < 37:
                    col = w6
                elif dy <= 10:
                    col = w5 if x < 38 else w4
                else:
                    col = w4 if x < 38 else w3
                if (47 - x + dy * 2) % 7 == 0 and 25 < x < 43 and dy < 13:
                    col = w3
            put(img, x, y, col)

        # Groove shadow just behind raised front book-stop lip
        put(img, x, 13 + s, w3 if is_left else w2)

        # Raised front book-stop lip top highlight
        if is_left:
            lip_top = fw5 if x < 19 else fw4
        else:
            lip_top = fw4 if x < 37 else w5
        put(img, x, 14 + s, lip_top)

        # Front face of oak book-stop lip & board thickness
        put(img, x, 15 + s, w4 if is_left else w3)
        put(img, x, 16 + s, w3 if is_left else w2)

        # Bottom outline of oak desk board
        put(img, x, 17 + s, w0)

    # Central hinged joint between the two angled oak tops (x=23..24)
    vline(img, 23, 3, 16, w2)
    vline(img, 24, 2, 17, w0)
    vline(img, 25, 3, 16, fw4)

    # Two brass butterfly hinges bridging the central seam
    for hy in (5, 11):
        rect_fill(img, 22, hy, 25, hy + 1, yl0)
        put(img, 22, hy, yl4)
        put(img, 23, hy, yl5)
        put(img, 24, hy, yl3)
        put(img, 25, hy, yl2)
        put(img, 22, hy + 1, yl2)
        put(img, 23, hy + 1, yl3)
        put(img, 24, hy + 1, yl1)

    # 4. Two open books, each resting on its angled top with a broad page edge facing the reader
    def draw_angled_book(x_start, x_end, cov_ramp, accent_col, is_left_wing):
        c0, c1, c2, c3, c4 = cov_ramp[0], cov_ramp[1], cov_ramp[2], cov_ramp[3], cov_ramp[4]
        spine_x = (x_start + x_end) // 2

        for x in range(x_start, x_end + 1):
            s = wing_shift(x)
            dist_spine = abs(x - spine_x)
            # Gentle page arch (pages lift 1 px in the middle of each leaf, dip at spine & outer rim)
            arch = -1 if 2 <= dist_spine <= 5 else 0

            # Outer binding rim around left, right, and top
            if x == x_start or x == x_end:
                vline(img, x, 5 + s, 13 + s, c0)
                if x == x_start and is_left_wing:
                    vline(img, x, 6 + s, 12 + s, c3)
                    put(img, x, 5 + s, c0)
                    put(img, x, 13 + s, c0)
                continue

            # Top cover edge & top page contour
            put(img, x, 4 + s + arch, c0 if arch == 0 else cr0)
            if arch == -1:
                put(img, x, 4 + s, cr6 if (x < spine_x and is_left_wing) else cr5)

            # Open reading spread (y = 5+s .. 9+s)
            for py in range(5, 10):
                y = py + s
                if x == spine_x:
                    col = cr1 if py in (5, 9) else cr2
                elif x < spine_x:
                    if is_left_wing:
                        col = cr6 if dist_spine >= 2 else cr5
                    else:
                        col = cr5 if dist_spine >= 2 else cr4
                else:
                    if is_left_wing:
                        col = cr5 if dist_spine <= 4 else cr4
                    else:
                        col = cr4 if dist_spine <= 4 else cr3
                put(img, x, y, col)

            # Readable script lines & illuminated initial on open pages
            if x < spine_x and 2 <= dist_spine <= 5:
                s_loc = s
                if dist_spine in (4, 5):
                    put(img, x, 5 + s_loc, accent_col)
                    put(img, x, 6 + s_loc, accent_col)
                else:
                    put(img, x, 6 + s_loc, cr2)
                put(img, x, 8 + s_loc, cr2 if (x % 2 == 0) else cr5)
            elif x > spine_x and 2 <= dist_spine <= 5:
                put(img, x, 6 + s, cr2 if (x % 2 == 1) else cr4)
                put(img, x, 8 + s, cr1 if (x % 2 == 0) else cr4)

            # Broad 4-px page-edge block facing the reader (y = 10+s .. 13+s)
            if x == spine_x:
                put(img, x, 10 + s, cr1)
                put(img, x, 11 + s, cr0)
                put(img, x, 12 + s, c2)
                put(img, x, 13 + s, c0)
            else:
                # Crisp fold between open page face and broad fore/tail page block
                fold_col = cr4 if (2 <= dist_spine <= 5 and x < spine_x) else cr3
                put(img, x, 10 + s, fold_col)
                # Layered page-stack horizontal striations facing the viewer
                put(img, x, 11 + s, cr2 if (x % 2 == 0) else cr3)
                put(img, x, 12 + s, cr3 if (x % 2 == 0) else cr1)
                # Bottom edge of thick page stack resting against the oak book-stop lip
                put(img, x, 13 + s, cr0)

        # Tiny gold bookmark ribbon draping from left book's broad page edge over the lip
        if is_left_wing:
            rs = wing_shift(spine_x - 1)
            put(img, spine_x - 1, 12 + rs, yl4)
            put(img, spine_x - 1, 13 + rs, yl3)
            put(img, spine_x - 1, 14 + rs, yl2)

    draw_angled_book(5, 19, [mp0, mp1, mp2, mp3, mp4], PAL["red"][3], True)
    draw_angled_book(28, 42, [md0, md1, md2, md3, md4], PAL["blue"][3], False)

    return img


def draw_quilted_floor_book_pillow():
    """
    32x16 px: An open blue book rests in the central groove of a rust-colored
    floor pillow, with its heavy covers sinking between two plump quilted ends.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    r0, r1, r2, r3, r4, r5, r6, _ = PAL["aka"]
    b0, b1, b2, b3, b4, b5 = PAL["blue"]
    cr0, cr1, cr2, cr3, cr4, cr5, cr6 = PAL["cream"]
    st2, st3, st4 = PAL["straw"][2], PAL["straw"][3], PAL["straw"][4]
    yl2, yl3, yl4 = PAL["yellow"][2], PAL["yellow"][3], PAL["yellow"][4]
    sh_deep = PAL["ink"][0]

    # 1. Soft opaque contact shadow beneath plump lobes and central saddle
    hline(img, 3, 28, 14, sh_deep)
    hline(img, 9, 22, 15, sh_deep)

    # 2. Rust-colored quilted floor pillow (left plump end, central saddle, right plump end)
    # Left plump quilted end silhouette (x=1..10, y=1..13)
    hline(img, 4, 8, 1, r0)
    hline(img, 2, 9, 2, r0)
    hline(img, 4, 8, 2, r6)
    for y in range(3, 13):
        x_left = 1 if 4 <= y <= 10 else 2
        hline(img, x_left, 10, y, r4)
        put(img, x_left, y, r0)
    put(img, 2, 3, r0)
    put(img, 2, 11, r0)
    put(img, 2, 12, r0)
    hline(img, 3, 9, 13, r0)

    # Right plump quilted end silhouette (x=21..30, y=1..13)
    hline(img, 23, 27, 1, r0)
    hline(img, 22, 29, 2, r0)
    hline(img, 23, 27, 2, r5)
    for y in range(3, 13):
        x_right = 30 if 4 <= y <= 10 else 29
        hline(img, 21, x_right, y, r3)
        put(img, x_right, y, r0)
    put(img, 29, 3, r0)
    put(img, 29, 11, r0)
    put(img, 29, 12, r0)
    hline(img, 22, 28, 13, r0)

    # Central groove / compressed saddle connecting the two plump ends (x=9..22, y=3..14)
    hline(img, 10, 21, 3, r0)
    rect_fill(img, 9, 4, 22, 13, r2)
    hline(img, 9, 22, 14, r0)

    # Top-plane diamond quilting & tufted buttons on the LEFT plump end (y=2..7, x=2..9)
    # Four plump puffs around central tuft (5, 5)
    rect_fill(img, 3, 3, 8, 7, r5)
    put(img, 4, 3, r6)
    put(img, 5, 3, r6)
    put(img, 6, 3, r6)
    put(img, 3, 4, r6)
    put(img, 3, 5, r6)
    # Crossed diagonal quilting stitch grooves
    for d in (-2, -1, 1, 2):
        put(img, 5 + d, 5 + d, r2)
        put(img, 5 + d, 5 - d, r2)
    put(img, 5, 5, st4)  # Gold thread tuft button
    put(img, 5, 6, r1)   # Deep tuft dimple shadow

    # Horizontal piped welt seam & plump quilted front ribs on LEFT end (y=8..12)
    hline(img, 2, 8, 8, r2)
    hline(img, 3, 7, 7, r5)
    for y, c_lit, c_mid in ((9, r5, r4), (10, r4, r3), (11, r3, r2), (12, r2, r1)):
        x_start = 2 if y <= 10 else 3
        hline(img, x_start, 9, y, c_lit)
        if y == 12:
            hline(img, 3, 9, 12, r1)
        # Vertical quilted stitch seams at x=4 and x=7
        put(img, 4, y, c_mid if y == 9 else r2 if y <= 11 else r1)
        put(img, 7, y, r2 if y <= 10 else r1)

    # Top-plane diamond quilting & tufted button on the RIGHT plump end (y=2..7, x=22..29)
    rect_fill(img, 23, 3, 28, 7, r4)
    put(img, 24, 3, r5)
    put(img, 25, 3, r5)
    put(img, 23, 4, r5)
    put(img, 24, 4, r5)
    put(img, 28, 5, r3)
    put(img, 28, 6, r3)
    put(img, 28, 7, r2)
    for d in (-2, -1, 1, 2):
        put(img, 26 + d, 5 + d, r2)
        put(img, 26 + d, 5 - d, r2)
    put(img, 26, 5, st3)  # Tuft button
    put(img, 26, 6, r1)   # Dimple shadow

    # Piped welt seam & plump quilted front ribs on RIGHT end (y=8..12)
    hline(img, 23, 29, 8, r1)
    hline(img, 24, 28, 7, r4)
    for y, c_puff in ((9, r4), (10, r3), (11, r2), (12, r1)):
        x_end = 29 if y <= 10 else 28
        hline(img, 22, x_end, y, c_puff)
        put(img, 24, y, r2 if y == 9 else r1)
        put(img, 27, y, r1)
        if x_end == 29:
            put(img, 29, y, r2 if y == 9 else r1)

    # 3. Open blue book resting deep in the central groove (x=7..24, y=2..11)
    # Heavy blue outer covers (thick left, right, and front boards)
    rect_fill(img, 7, 3, 24, 10, b0)
    # Left heavy blue cover rim & front board
    vline(img, 8, 4, 9, b4)
    put(img, 7, 3, r2)  # Rounded top-left cover corner revealing rust groove
    put(img, 8, 3, b0)
    hline(img, 9, 14, 10, b3)
    put(img, 9, 10, b4)
    hline(img, 10, 14, 11, b0)

    # Right heavy blue cover rim & front board
    vline(img, 23, 4, 9, b2)
    put(img, 24, 3, r2)
    put(img, 23, 3, b0)
    hline(img, 17, 22, 10, b2)
    put(img, 21, 10, b1)
    put(img, 22, 10, b1)
    hline(img, 17, 21, 11, b0)

    # Heavy central blue book spine dipping deepest into the pillow groove
    hline(img, 15, 16, 10, b1)
    hline(img, 15, 16, 11, b2)
    hline(img, 15, 16, 12, b0)

    # Open arched cream pages (x=9..22, y=2..9)
    # Top arched page outline
    hline(img, 10, 13, 2, cr0)
    put(img, 9, 3, cr0)
    hline(img, 14, 17, 3, cr0)
    hline(img, 18, 21, 2, cr0)
    put(img, 22, 3, cr0)

    # Left open page (x=9..15, y=3..7)
    for x in range(9, 16):
        y_top = 3 if 10 <= x <= 13 else 4
        for y in range(y_top, 8):
            if x == 15:
                col = cr2
            elif x == 14:
                col = cr4
            elif 10 <= x <= 12:
                col = cr6
            else:
                col = cr5
            put(img, x, y, col)

    # Right open page (x=16..22, y=3..7)
    for x in range(16, 23):
        y_top = 3 if 18 <= x <= 21 else 4
        for y in range(y_top, 8):
            if x == 16:
                col = cr1
            elif 18 <= x <= 20:
                col = cr5
            else:
                col = cr4
            put(img, x, y, col)

    # Tiny readable blue illuminated header & page text lines
    put(img, 10, 4, b3)
    put(img, 11, 4, b3)
    put(img, 12, 4, cr2)
    put(img, 10, 6, cr2)
    put(img, 12, 6, cr2)
    put(img, 13, 6, cr2)

    put(img, 18, 4, cr2)
    put(img, 19, 4, cr1)
    put(img, 21, 4, cr2)
    put(img, 18, 6, cr1)
    put(img, 20, 6, cr2)
    put(img, 21, 6, cr1)

    # Front page block thickness sitting above the heavy blue covers (y=8..9)
    for x in range(9, 23):
        if x in (15, 16):
            put(img, x, 8, cr1)
            put(img, x, 9, cr0)
        elif x < 15:
            put(img, x, 8, cr4 if 10 <= x <= 13 else cr3)
            put(img, x, 9, cr2 if x % 2 == 0 else cr3)
        else:
            put(img, x, 8, cr3 if 18 <= x <= 21 else cr2)
            put(img, x, 9, cr1 if x % 2 == 1 else cr2)

    # Gold bookmark ribbon draping over the sunken spine
    put(img, 15, 9, yl4)
    put(img, 15, 10, yl3)
    put(img, 15, 11, yl2)

    # 4. Sinking overlap: plump quilted pillow cheeks swell in front of the outer cover corners
    # Left swelling cushion cheek & compression pinch folds
    put(img, 7, 9, r4)
    put(img, 7, 10, r3)
    put(img, 8, 9, r0)
    put(img, 8, 10, r4)
    put(img, 8, 11, r3)
    put(img, 9, 11, r0)
    put(img, 10, 12, r1)  # Diagonal compression crease

    # Right swelling cushion cheek & compression pinch folds
    put(img, 24, 9, r2)
    put(img, 24, 10, r2)
    put(img, 23, 9, r0)
    put(img, 23, 10, r3)
    put(img, 23, 11, r2)
    put(img, 22, 11, r0)
    put(img, 21, 12, r1)  # Diagonal compression crease

    # Compressed front center cushion folds under the heavy sunken book (x=10..21, y=12..13)
    hline(img, 11, 14, 12, r3)
    hline(img, 11, 14, 13, r2)
    put(img, 12, 12, r4)
    put(img, 13, 12, r4)
    # Central quilted saddle seam
    put(img, 15, 13, r1)
    put(img, 16, 13, r1)
    hline(img, 17, 20, 12, r2)
    hline(img, 17, 20, 13, r1)
    put(img, 18, 12, r3)

    return img


def draw_marble_scroll_seat():
    """
    32x32 px: A pale marble scroll curls under at both ends to form a stool,
    exposing two dark spiral recesses beneath the broad seat.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Cohesive 10-step pale marble + dark spiral recess palette
    m_ink = PAL["ink"][0]         # #1a1226 deepest spiral core & floor contact shadow
    m_out = PAL["stone"][0]       # #2b203f dark stone outline & deep spiral recess
    m_con0 = PAL["concrete"][0]   # #3a3452 upper-left stone outline & recess outer ring
    m_con1 = PAL["concrete"][1]   # #544c68 shaded inner scroll barrel
    m_w0 = PAL["white"][0]        # #6e6a84 deep marble shadow
    m_w1 = PAL["white"][1]        # #9490a4 shaded marble / vein accent
    m_w2 = PAL["white"][2]        # #b4b0be mid-shaded marble / delicate vein
    m_w3 = PAL["white"][3]        # #d0ccd4 cool marble midtone
    m_w4 = PAL["white"][4]        # #e4e0e2 pale marble main surface
    m_w5 = PAL["white"][5]        # #f2eeea bright lit pale marble
    m_w6 = PAL["white"][6]        # #fcfaf4 specular top-left marble highlight
    sh_soft = PAL["pavement"][0]  # #2a2640 soft contact shadow fringe

    # 1. Grounded floor contact shadows under both scroll rolls & 3D barrels
    hline(img, 2, 12, 28, m_ink)
    hline(img, 4, 10, 29, sh_soft)
    hline(img, 19, 29, 28, m_ink)
    hline(img, 21, 27, 29, sh_soft)
    hline(img, 12, 19, 26, sh_soft)
    hline(img, 11, 14, 27, m_ink)
    hline(img, 17, 20, 27, m_ink)

    # 2. 3D receding cylindrical scroll barrels visible beneath the central seat arch (x=12..19, y=18..25)
    # Left scroll's inner barrel receding into shadow
    for y in range(18, 26):
        put(img, 12, y, m_con1 if y < 24 else m_con0)
        if y <= 25:
            put(img, 13, y, m_con0 if y < 20 else m_con1)
        if y <= 24:
            put(img, 14, y, m_out)

    # Right scroll's inner barrel receding backward (catches slight left-facing bounce light)
    for y in range(18, 26):
        put(img, 19, y, m_con1 if y < 20 else m_w0)
        if y <= 25:
            put(img, 18, y, m_con0 if y < 20 else m_con1)
        if y <= 24:
            put(img, 17, y, m_out)

    # Deep underside cast shadow directly under the central seat bridge
    hline(img, 14, 17, 18, m_ink)

    # 3. Broad Top Plane of the Marble Scroll Seat (y=3..13, x=1..30)
    # Rolled outer shoulders rise 1 px higher (y=3) than the comfortable broad central saddle (y=4)
    hline(img, 3, 7, 3, m_con0)
    hline(img, 8, 23, 4, m_con0)
    hline(img, 19, 23, 4, m_out)
    hline(img, 24, 28, 3, m_out)

    for y in range(4, 14):
        x0 = 2 if y <= 5 else 1
        x1 = 29 if y <= 5 else 30
        put(img, x0, y, m_con0)
        put(img, x1, y, m_out)

        for x in range(x0 + 1, x1):
            if y == 4 and 8 <= x <= 23:
                continue  # Saddle back outline already drawn at y=4

            # Cylindrical roll shading across the two scroll shoulders + broad central seat
            if x <= 7:
                # Left rolled scroll shoulder crest
                if x == 2:
                    col = m_w3
                elif x in (3, 4):
                    col = m_w6
                elif x == 5:
                    col = m_w5
                elif x == 6:
                    col = m_w4
                else:
                    col = m_w3 if 6 <= y <= 11 else m_w4
            elif x <= 23:
                # Broad central saddle seat
                if y == 5:
                    col = m_w6 if x <= 18 else m_w5
                elif y <= 9:
                    col = m_w5 if x <= 17 else m_w4
                else:
                    col = m_w4 if x <= 19 else m_w3
            else:
                # Right rolled scroll shoulder crest (lit on its left rise, shaded down the right side)
                if x in (24, 25):
                    col = m_w6 if y <= 7 else m_w5
                elif x == 26:
                    col = m_w5 if y <= 9 else m_w4
                elif x == 27:
                    col = m_w4
                elif x == 28:
                    col = m_w3
                else:
                    col = m_w2
            put(img, x, y, col)

    # Subtle carved classical seat inset contour & organic diagonal marble veins on top plane
    # Delicate diagonal marble vein 1 (left-center)
    for vx, vy, vc in ((9, 6, m_w3), (10, 7, m_w2), (11, 7, m_w6), (11, 8, m_w3),
                       (12, 9, m_w2), (13, 10, m_w3), (14, 10, m_w6), (14, 11, m_w3)):
        put(img, vx, vy, vc)

    # Delicate diagonal marble vein 2 (right-center onto right shoulder)
    for vx, vy, vc in ((18, 6, m_w3), (19, 7, m_w2), (20, 8, m_w2), (21, 8, m_w5),
                       (21, 9, m_w3), (22, 10, m_w2), (23, 11, m_w2), (25, 6, m_w3), (26, 7, m_w3)):
        put(img, vx, vy, vc)

    # Chiseled front top lip highlight of the two rolled shoulders (y=13)
    hline(img, 2, 7, 13, m_w6)
    hline(img, 24, 27, 13, m_w5)
    put(img, 28, 13, m_w4)
    put(img, 29, 13, m_w2)

    # 4. Central Bridge Front Thickness (x=12..19, y=14..17)
    hline(img, 12, 18, 14, m_w6)
    put(img, 19, 14, m_w5)
    hline(img, 12, 15, 15, m_w3)
    hline(img, 16, 19, 15, m_w2)
    hline(img, 12, 19, 16, m_w1)
    hline(img, 12, 19, 17, m_out)

    # 5. Left & Right Curled Scroll Ends with Two Dark Spiral Recesses (y=14..27)
    sym_map = {
        "k": m_ink,   # Deepest dark spiral recess core
        "D": m_out,   # Dark spiral recess
        "d": m_con0,  # Spiral recess bevel shadow
        "o": m_out,   # Dark stone outline
        "c": m_con0,  # Top-left stone outline
        "W": m_w6,    # Specular highlight
        "H": m_w5,    # Bright pale marble
        "M": m_w4,    # Main pale marble
        "N": m_w3,    # Mid-pale marble
        "S": m_w2,    # Shaded marble
        "V": m_w1,    # Deeper shaded right marble
    }

    # Left clockwise scroll curl (x=1..11, y=14..27)
    left_volute = [
        "cHHMMMMWWWW",
        "cHMMNNNNNNN",
        "oHMSdDDDDkd",
        "oHMDkkkkkDo",
        "oHMDdMHHMSo",
        "oHNDMHMSMNo",
        "oHNDMNdkdMo",
        "oMNDNHMkkNo",
        "oMNDSNSkDNo",
        "oMNdDkkDNSo",
        ".oMNdDDNNSo",
        ".oMSNNNNSo.",
        "..oNNSSSo..",
        "...ooooo...",
    ]

    for row_idx, row_str in enumerate(left_volute):
        y = 14 + row_idx
        for col_idx, ch in enumerate(row_str):
            if ch != ".":
                put(img, 1 + col_idx, y, sym_map[ch])

    # Right counter-clockwise scroll curl shaded for top-left lighting (x=20..30, y=14..27)
    right_volute = [
        "WWWWHMMMNSo",
        "NNNNNNNSSVo",
        "dkDDDDdSNSo",
        "oDkkkkkDNSo",
        "oMHMMNdDNSo",
        "oHMSNMNDNSo",
        "oHNdkdNDNSo",
        "oMNkkHNDNSo",
        "oMNDkNSDSVo",
        "oNMDkkDdSVo",
        "oNMMDDdNSo.",
        ".oNMNNSSVo.",
        "..oSSSVVo..",
        "...ooooo...",
    ]

    for row_idx, row_str in enumerate(right_volute):
        y = 14 + row_idx
        for col_idx, ch in enumerate(row_str):
            if ch != ".":
                put(img, 20 + col_idx, y, sym_map[ch])

    # Subtle marble vein ticks on the outer front faces of the scroll curls
    put(img, 2, 19, m_w3)
    put(img, 3, 20, m_w2)
    put(img, 28, 18, m_w1)
    put(img, 29, 19, m_w0)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hinged-double-reading-desk", 48, 32, draw_hinged_double_reading_desk),
        ("fa-quilted-floor-book-pillow", 32, 16, draw_quilted_floor_book_pillow),
        ("fa-marble-scroll-seat", 32, 32, draw_marble_scroll_seat),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()