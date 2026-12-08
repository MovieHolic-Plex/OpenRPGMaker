import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def line(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_image(img, name):
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: invalid RGB {(r,g,b)} at ({x},{y})")


def draw_ice_block(img, x0, y0, x1, y1, top_h, has_air_streak=False, shadowed_left=False):
    gl = P["glass"]
    cw = P["coolwhite"]
    wh = P["white"]
    bl = P["blue"]

    # Outer silhouette with glass[0] / glass[1] dark outline
    rect(img, x0, y0, x1, y1, gl[0])
    # Slightly bevel top corners for squared cut lake-ice feel
    put(img, x0, y0, (0, 0, 0, 0))
    put(img, x1, y0, (0, 0, 0, 0))
    put(img, x0 + 1, y0, cw[1])
    put(img, x1 - 1, y0, cw[1])
    hline(img, x0 + 2, x1 - 2, y0, cw[1])
    put(img, x0, y0 + 1, cw[1])
    put(img, x1, y0 + 1, cw[0])

    top_bottom = y0 + top_h
    # Top frosted white plane (3/4 top-down visible top surface)
    for y in range(y0 + 1, top_bottom):
        for x in range(x0 + 1, x1):
            # Top-left lit frost gradient
            if y == y0 + 1 and x < x1 - 2:
                col = wh[6]
            elif x <= x0 + 3 and y < top_bottom - 1:
                col = wh[6]
            elif x >= x1 - 2 or y == top_bottom - 1:
                col = cw[3]
            else:
                col = cw[5] if (x + y) % 5 != 0 else cw[4]
            put(img, x, y, col)

    # Frosted top rim / lip hanging slightly onto front face
    for x in range(x0 + 1, x1):
        rim_col = wh[6] if x < (x0 + x1) // 2 + 2 else cw[4]
        put(img, x, top_bottom, rim_col)
        # Irregular frost drip / crystals along the upper front edge
        if (x - x0) in (2, 3, 6, 7, 11, 14, 15, 18):
            put(img, x, top_bottom + 1, cw[4] if x < (x0 + x1) // 2 else cw[2])

    # Front lake-ice face
    face_y0 = top_bottom + 1
    for y in range(face_y0, y1):
        t = (y - face_y0) / max(1, (y1 - 1 - face_y0))
        for x in range(x0 + 1, x1):
            # Base translucent lake-ice vertical + horizontal light falloff (top-left light)
            if x >= x1 - 2:
                col = gl[2] if y < y1 - 2 else gl[1]
            elif x == x1 - 3:
                col = gl[3] if t < 0.6 else gl[2]
            elif shadowed_left and x <= x0 + 3:
                col = gl[2]
            elif x == x0 + 1:
                col = gl[5] if t < 0.7 else gl[4]
            else:
                if t < 0.28:
                    col = gl[5] if x < (x0 + x1) // 2 else gl[4]
                elif t < 0.72:
                    col = gl[4] if x < (x0 + x1) // 2 + 2 else gl[3]
                else:
                    col = gl[3] if x < (x0 + x1) // 2 else gl[2]
            put(img, x, y, col)

    # Re-apply frost overhang pixels over top of front face
    for x in range(x0 + 2, x1 - 1):
        if (x * 3 + y0) % 4 in (0, 1):
            put(img, x, face_y0, cw[4] if x < (x0 + x1) // 2 + 2 else cw[3])

    # Subtle internal vertical ice fracture / sheen on non-front blocks
    if not has_air_streak:
        sx = x0 + 4
        if sx < x1 - 3:
            vline(img, sx, face_y0 + 1, y1 - 3, gl[5])
            put(img, sx + 1, face_y0 + 2, gl[6])
            put(img, sx, face_y0 + 1, gl[6])
        # Deep blue inner core tint near lower right
        for yy in range(y1 - 4, y1 - 1):
            for xx in range(max(x0 + 3, (x0 + x1) // 2), x1 - 2):
                if (xx + yy) % 2 == 0:
                    put(img, xx, yy, bl[2])

    # Broad trapped air streak across the blue front block
    if has_air_streak:
        # Give front block rich lake-blue depth around the trapped air band
        for y in range(face_y0 + 1, y1):
            for x in range(x0 + 2, x1 - 1):
                cur = img.getpixel((x, y))
                if cur == gl[3]:
                    put(img, x, y, bl[3])
                elif cur == gl[2] and x < x1 - 2:
                    put(img, x, y, bl[2])

        # Broad diagonal-horizontal trapped air bubble streak spanning across the front face
        width = x1 - x0 - 2
        for dx in range(1, width + 1):
            x = x0 + dx
            # Gentle sweep from upper-left to mid-lower-right across the front block
            cy = face_y0 + 2 + (dx * 3) // max(1, width)
            # Core bright white/cyan air streak (2-3 px thick)
            put(img, x, cy, wh[6] if dx < width - 2 else cw[4])
            put(img, x, cy + 1, cw[5] if dx % 4 != 0 else gl[6])
            if dx in (3, 4, 5, 8, 9, 10, 11, 14, 15):
                put(img, x, cy - 1, gl[6] if dx > 6 else wh[6])
            if dx in (5, 6, 10, 11, 12, 16):
                put(img, x, cy + 2, gl[5])

        # Tiny secondary trapped micro-bubbles near the broad streak
        put(img, x0 + 4, y1 - 3, gl[6])
        put(img, x0 + 7, face_y0 + 2, wh[6])
        put(img, x1 - 4, y1 - 3, gl[5])

    # Crisp outline touches: left/bottom/right ice outline in glass[0]/blue[0]
    vline(img, x0, top_bottom, y1 - 1, gl[1])
    vline(img, x1, top_bottom, y1 - 1, gl[0])
    hline(img, x0 + 1, x1 - 1, y1, gl[0])
    put(img, x0, y1, (0, 0, 0, 0))
    put(img, x1, y1, (0, 0, 0, 0))
    put(img, x0 + 1, y1 - 1, gl[1])
    put(img, x1 - 1, y1 - 1, gl[0])


def make_ice_block_stack():
    # 48x32: Three squared lake-ice blocks form a low pyramid on yellow straw,
    # frosted white tops and a broad trapped air streak across the blue front block.
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = P["straw"]
    yl = P["yellow"]
    so = P["soil"]

    # Contact shadow under straw bed (opaque dark earth/straw ramp shades)
    for y in range(25, 31):
        for x in range(2, 46):
            dx = (x - 24.0) / 22.0
            dy = (y - 26.5) / 4.2
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, so[0] if y >= 29 or x >= 40 else st[0])

    # Yellow straw bed forming a messy insulating nest underneath the ice blocks
    rng = random.Random(4201)
    for y in range(19, 30):
        for x in range(2, 46):
            dx = (x - 24.0) / 21.5
            dy = (y - 24.2) / 5.3
            d = dx * dx + dy * dy
            if d <= 0.96:
                if d > 0.78:
                    col = st[0] if y >= 25 or x >= 38 else st[1]
                elif y >= 27:
                    col = st[1] if (x + y) % 2 == 0 else st[2]
                elif y <= 21 and x < 34:
                    col = st[4] if (x + y) % 3 != 0 else yl[4]
                else:
                    col = st[3] if (x * 3 + y) % 3 != 0 else yl[3]
                put(img, x, y, col)

    # Spiky protruding straw stalks around the perimeter (left, right, bottom front)
    stalks = [
        (4, 22, 1, 21, st[0], st[3]),
        (5, 24, 1, 24, st[0], yl[4]),
        (6, 26, 2, 27, st[0], st[4]),
        (9, 27, 5, 29, st[0], st[3]),
        (14, 28, 11, 30, st[0], yl[4]),
        (19, 28, 17, 30, st[0], st[4]),
        (23, 29, 25, 30, st[0], yl[3]),
        (29, 28, 32, 30, st[0], st[3]),
        (35, 28, 38, 30, st[0], st[2]),
        (40, 26, 45, 27, st[0], st[3]),
        (41, 24, 46, 24, st[0], yl[3]),
        (40, 22, 45, 21, st[0], st[2]),
        (7, 20, 3, 19, st[1], st[4]),
        (39, 20, 44, 19, st[0], st[2]),
    ]
    for x0, y0, x1, y1, c_out, c_in in stalks:
        line(img, x0, y0 + 1, x1, y1 + 1, st[0])
        line(img, x0, y0, x1, y1, c_in)
        put(img, x1, y1, c_out)

    # Criss-cross bright yellow/straw highlights on visible straw bed
    straw_streaks = [
        (4, 23, 9, 25, yl[4]),
        (6, 25, 11, 24, st[5]),
        (8, 27, 13, 26, yl[4]),
        (36, 24, 42, 25, yl[3]),
        (35, 26, 40, 24, st[4]),
        (12, 28, 17, 27, yl[4]),
        (30, 28, 35, 27, st[4]),
        (21, 29, 27, 28, yl[4]),
    ]
    for x0, y0, x1, y1, col in straw_streaks:
        line(img, x0, y0, x1, y1, col)

    # Dark shadow cast by ice blocks directly onto the straw bed
    rect(img, 7, 21, 40, 26, st[0])
    rect(img, 12, 25, 35, 28, st[0])

    # Back-left / base-left ice block (slightly recessed behind front block)
    # x: 6..23 (18px wide), y: 10..24 (15px tall), top_h=5 (~33%)
    draw_ice_block(img, 6, 10, 23, 24, top_h=5, has_air_streak=False, shadowed_left=False)

    # Back-right / base-right ice block
    # x: 24..41 (18px wide), y: 10..24 (15px tall), top_h=5 (~33%)
    draw_ice_block(img, 24, 10, 41, 24, top_h=5, has_air_streak=False, shadowed_left=True)

    # Cast shadow from top pyramid block onto the two lower blocks' frosted tops
    rect(img, 14, 11, 34, 15, P["coolwhite"][1])
    hline(img, 14, 34, 15, P["glass"][2])

    # Wait: "Three squared lake-ice blocks form a low pyramid on yellow straw,
    # with frosted white tops and a broad trapped air streak across the blue front block.."
    # For a 3-block low pyramid where the front block is prominent or top/front reading clearly:
    # Let's place two base blocks slightly back-left & back-right, OR one back-left, one front-right, and one top?
    # No: a classic 3-block low pyramid has 2 base blocks side-by-side and 1 top block centered above them,
    # OR 2 back blocks and 1 front/top block! Wait: if 2 blocks are at the base (left & right) and 1 on top,
    # which one is "the blue front block"? If the base-left and base-right are staggered or if the front-most base block
    # is centered in front? No—a pyramid of 3 blocks has 2 on the bottom row and 1 on top!
    # Wait: if 2 are on the bottom row and 1 on top, neither bottom block is singularly "the front block" unless one is slightly forward
    # OR the top-front block / prominent front-left/center block has it. Wait: what if the 2 bottom blocks are slightly angled/staggered in depth,
    # e.g. back-left block (y:9..22), front-center/left block (y:12..26), right block (y:10..24), with top block? That would be 4 blocks!
    # With EXACTLY THREE blocks forming a low pyramid:
    # Bottom-left block + Bottom-right block + Top-center block, OR Back-left + Back-right + Top-front? A pyramid has a wider base and narrower apex (2 on bottom, 1 on top).
    # What if the bottom-right or bottom-left block sits 2px further forward, OR the front-most block of the base (say, overlapping slightly in front) has the broad trapped air streak, AND/OR let's check the phrasing:
    # "Three squared lake-ice blocks form a low pyramid on yellow straw, with frosted white tops and a broad trapped air streak across the blue front block.."
    # Think! If two blocks are in the bottom row—say left block (x:5..23, y:10..24) and right block (x:24..42, y:10..24)—neither is uniquely "the front block" unless one sits in front!
    # Wait: CAN 3 blocks form a low pyramid in 3/4 view where one block is clearly in front?
    # Look:
    # Case A: Two base blocks (left x:5..23, y:10..24; right x:25..42, y:10..24) and one top block resting on top of them (x:15..33, y:2..16). Wait—if top block is y:2..16, its front face is at y:7..16, sitting OVER the back half of the two base blocks, OR sitting behind? No, if it sits on top of two base blocks, its bottom y=16 is ABOVE the base blocks' bottom y=24! Then BOTH base blocks' front faces are at the front, split at x=24.
    # Case B: What if one base block is back-left (x:5..22, y:9..22), one base block is back-right (x:25..42, y:9..22), no then a block on top wouldn't have a front base block.
    # Case C: What if base-left is slightly back (x:5..23, y:9..23), base-right is in front-center-right (x:18..39, y:12..26), and top block sits on both (x:12..31, y:2..16)? Let's check!
    # If Block 1 (back-left base): x=5..22, y=9..23
    # Block 2 (back-right base): x=25..42, y=9..23
    # Wait—if Block 1 and Block 2 are separated by 2px, that's a gap. If they touch at x=23..24, they form a wide base (x=5..42), and Block 3 sits centered on top (x=14..33, y=2..16). Why did the prompt say "across the blue front block"?
    # Wait: could Block 1 be back-left (y=8..21), Block 3 be top-back/pyramid peak (y=2..15), and Block 2 be the prominent front block (x=14..35, y=12..26)? Wait: if Block 1 is left (x:5..22, y:10..24), Block 2 is right (x:25..42, y:10..24), that has NO single "front block"!
    # Let's re-read carefully!
    # "Three squared lake-ice blocks form a low pyramid on yellow straw, with frosted white tops and a broad trapped air streak across the blue front block.."
    # Imagine 3 blocks on the ground/stacked:
    # What if 2 blocks are at the bottom, staggered in Z:
    # - Left/back base block: x=5..23, y=9..23
    # - Right/back base block? No, if left base block is x=6..24, y=9..23 and front-right base block is x=20..40, y=12..26, AND top block sits centered above them at x=13..32, y=2..15:
    # Let's visualize that!
    # Top block: x=13..32 (20px wide), y=2..15 (14px tall). Peak of the pyramid at y=2!
    # Left base block: x=5..22 (18px wide), y=9..23 (15px tall). Forms left slope of pyramid!
    # Front base block: x=17..39 (23px wide, or 19..39 = 21px wide), y=12..26 (15px tall), with right side extending to x=41! Wait: if left base is x=5..23 (y=10..24), right base is x=21..41 (y=12..26), and top block is x=14..33 (y=2..15):
    # Let's check the silhouette!
    # - Left side steps down from top block (x=14, y=2) to left block (x=5, y=10..24).
    # - Right side steps down from top block (x=33, y=2) to front-right block (x=41, y=12..26).
    # - Overall silhouette is a unmistakable 3-block LOW PYRAMID (wide base x=5..41, centered apex x=14..33 at top)!
    # - All THREE blocks have clearly visible frosted white tops!
    # - AND there is ONE unmistakable prominent front block (x=18..40, y=12..26) overlapping in front at the bottom, with a broad trapped air streak across its blue front face!
    # Wait: let's check if top block y=2..15 overlaps front block's frosted top (y=12..17)!
    # If front block is y=13..26 (14px tall, top plane y=13..17, front face y=18..26), and top block is y=2..15 (14px tall, top plane y=2..6, front face y=7..15):
    # Then top block sits ON TOP OF left block (y=10..24, top plane y=10..15) and the back edge of front block (y=13..17), leaving y=15..17 of front block's frosted white top visible in front of top block, AND x=33..41 of front block's frosted white top completely visible on the right!
    # Even better: what if top block is y=2..14 (13px tall: top y=2..6, front y=7..14), left block is x=5..23, y=10..23 (14px tall: top y=10..14, front y=15..23), and front-right block is x=19..41, y=12..26 (15px tall: top y=12..16, front y=17..26)?
    # Let's check every detail of this arrangement:
    # 1. Left block (x=5..23, y=10..23): frosted white top visible at x=5..13, y=10..14 (9x5 px!). Blue front face visible at x=5..18, y=15..23!
    # 2. Front block (x=19..41, y=12..26): 23px wide, 15px tall! Frosted white top visible across x=19..41, y=14..16 (and full y=12..16 on x=33..41)! Full unobstructed blue front face x=19..41, y=17..26 (23x10 px) displaying a broad trapped air streak right across it!
    # 3. Top apex block (x=14..32, y=2..14): 19px wide, 13px tall! Frosted white top completely visible at x=14..32, y=2..6 (19x5 px)! Blue front face completely visible at x=14..32, y=7..14!
    # Look how clean, readable, 3D, and faithful to EVERY word of the prompt that is:
    # - "Three squared lake-ice blocks" -> 3 distinct blocks, each clearly squared with top + front plane.
    # - "form a low pyramid on yellow straw" -> apex centered at x=14..32, y=2; left wing x=5..23, y=10..23; right/front wing x=19..41, y=12..26; resting in yellow straw y=19..30, x=2..45.
    # - "with frosted white tops" -> all 3 blocks show crisp frosted white top planes (30-38% of each block's height).
    # - "and a broad trapped air streak across the blue front block" -> the unobstructed 23px-wide blue front block has a clear broad trapped air streak sweeping across its face!

    # Redraw blocks cleanly onto fresh straw bed with this exact layout!
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Contact shadow under straw bed
    for y in range(25, 31):
        for x in range(2, 46):
            dx = (x - 24.0) / 22.0
            dy = (y - 27.2) / 3.8
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, so[0] if y >= 29 or x >= 39 else st[0])

    # Straw bed base
    for y in range(19, 30):
        for x in range(2, 46):
            dx = (x - 24.0) / 21.5
            dy = (y - 24.5) / 5.2
            d = dx * dx + dy * dy
            if d <= 0.96:
                if d > 0.78:
                    col = st[0] if y >= 25 or x >= 38 else st[1]
                elif y >= 28:
                    col = st[1] if (x + y) % 2 == 0 else st[2]
                elif y <= 21 and x < 34:
                    col = st[4] if (x + y) % 3 != 0 else yl[4]
                else:
                    col = st[3] if (x * 3 + y) % 3 != 0 else yl[3]
                put(img, x, y, col)

    for x0, y0, x1, y1, c_out, c_in in stalks:
        line(img, x0, y0 + 1, x1, y1 + 1, st[0])
        line(img, x0, y0, x1, y1, c_in)
        put(img, x1, y1, c_out)

    for x0, y0, x1, y1, col in straw_streaks:
        line(img, x0, y0, x1, y1, col)

    # Contact shadow of blocks pressed into the straw
    rect(img, 5, 21, 24, 25, st[0])
    rect(img, 18, 24, 42, 28, st[0])
    hline(img, 6, 17, 25, st[1])

    # 1. Left base block
    draw_ice_block(img, 5, 10, 23, 23, top_h=4, has_air_streak=False, shadowed_left=False)
    # Cast shadow from front block & top block on right side of left base block
    for yy in range(15, 23):
        put(img, 18, yy, P["glass"][1])
        put(img, 17, yy, P["glass"][2])

    # 2. Blue front block (right-center foreground)
    draw_ice_block(img, 19, 12, 41, 26, top_h=4, has_air_streak=True, shadowed_left=False)

    # Shadow cast by top apex block onto left block top & front block top
    rect(img, 13, 11, 23, 14, P["coolwhite"][2])
    rect(img, 19, 13, 33, 15, P["coolwhite"][2])
    hline(img, 19, 32, 15, P["coolwhite"][3])

    # 3. Top apex block forming the low pyramid peak
    draw_ice_block(img, 14, 2, 32, 14, top_h=4, has_air_streak=False, shadowed_left=False)

    # A couple wisps of yellow straw overlapping the very bottom edges of the ice blocks so they sit IN the straw
    straw_over = [
        (7, 24, 10, 22, yl[4]),
        (12, 25, 15, 23, st[4]),
        (22, 27, 25, 25, yl[4]),
        (26, 28, 28, 26, st[5]),
        (34, 27, 37, 25, yl[3]),
        (38, 27, 40, 25, st[3]),
    ]
    for x0, y0, x1, y1, col in straw_over:
        line(img, x0, y0, x1, y1, col)
        put(img, x0, y0 + 1, st[0])

    return img


def draw_single_ski(img, cx, top_y, bot_y, curl_dir):
    """
    Draws one wide red wooden ski resting nearly upright in 3/4 view.
    curl_dir: -1 for left ski tip curling outward-left, +1 for right ski tip curling outward-right.
    """
    rd = P["red"]
    mp = P["maple"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    st = P["steel"]

    # Ski body runs from y = top_y+6 down to bot_y (width 9px: cx-4 .. cx+4, plus 2px wood side thickness on right/bottom)
    # Wait: in 32px total width for TWO wide skis side-by-side:
    # Canvas width = 32. Left ski centered around x=9 (x=5..13, tip curls left to x=2),
    # Right ski centered around x=22 (x=18..26, tip curls right to x=29).
    # Let's check width: 9px wide per ski (x=cx-4..cx+4)! Two 9px wide skis + gap + outward curled tips spans x=2..29 (28px of 32px)!
    xL = cx - 4
    xR = cx + 4  # 9px wide ski! (xR is dark wood side-edge thickness in 3/4 view)

    # 1. Main upright plank (y = top_y + 7 .. bot_y - 1)
    plank_y0 = top_y + 7
    plank_y1 = bot_y - 1

    for y in range(plank_y0, plank_y1 + 1):
        for x in range(xL, xR + 1):
            if x == xL:
                col = mp[0]  # Darkest red-wood outline left
            elif x == xR:
                col = wd[0]  # Darkest wood side-edge outline right
            elif x == xR - 1:
                col = wd[3] if y < plank_y1 - 4 else wd[2]  # Visible wooden side thickness of the ski!
            elif x == xL + 1:
                col = rd[4] if y < plank_y0 + 18 else rd[3]  # Bright top-left lit bevel on red lacquer
            elif x == xL + 2:
                col = rd[3] if (y % 7 != 0) else rd[4]  # Rich red wood grain highlight
            elif x <= cx + 1:
                col = rd[2] if (x + y) % 9 != 0 else mp[3]  # Mid crimson body + subtle wood grain
            else:
                col = rd[1]  # Shaded right side of red face
            put(img, x, y, col)

    # Center ridge / groove down the lower & upper red wooden ski face
    for y in range(plank_y0 + 8, plank_y1 - 2):
        put(img, cx - 1, y, rd[3] if y < 34 else rd[2])
        put(img, cx, y, mp[2])

    # Bottom tail of ski resting on floor in 3/4 perspective (squared wooden tail bevel + top/front thickness)
    hline(img, xL + 1, xR - 1, bot_y, wd[0])
    hline(img, xL + 1, xR - 2, bot_y - 1, wd[3])
    put(img, xL + 1, bot_y - 1, wd[4])
    put(img, xR - 1, bot_y - 1, wd[1])
    hline(img, xL + 1, xR - 2, bot_y - 2, mp[1])

    # 2. Cream toe stripes (below the curling tip, above the bindings!)
    # Double cream heritage stripes across the red ski face
    stripe1_y = plank_y0 + 3  # 3px tall bold cream stripe
    for dy, c_hi, c_mid, c_sh in [
        (0, cr[6], cr[5], cr[3]),
        (1, cr[6], cr[4], cr[2]),
        (2, cr[5], cr[3], cr[1]),
    ]:
        yy = stripe1_y + dy
        put(img, xL, yy, cr[0])
        put(img, xL + 1, yy, c_hi)
        put(img, xL + 2, yy, c_hi)
        put(img, cx - 1, yy, c_mid)
        put(img, cx, yy, c_mid)
        put(img, cx + 1, yy, c_mid)
        put(img, cx + 2, yy, c_sh)
        # Keep wooden side edge at xR-1, xR

    # Thin second cream accent stripe 2px below
    stripe2_y = stripe1_y + 4
    put(img, xL, stripe2_y, cr[0])
    put(img, xL + 1, stripe2_y, cr[6])
    put(img, xL + 2, stripe2_y, cr[5])
    put(img, cx - 1, stripe2_y, cr[4])
    put(img, cx, stripe2_y, cr[4])
    put(img, cx + 1, stripe2_y, cr[3])
    put(img, cx + 2, stripe2_y, cr[2])

    # 3. Outward-curling tip at the top (top_y .. top_y + 7)
    # In 3/4 view, the ski tip bends forward toward the viewer AND curls outward (left ski -> left, right ski -> right),
    # revealing the pale underside/top bevel of the steamed wooden curl!
    for step in range(8):
        yy = plank_y0 - 1 - step  # goes upward from plank_y0-1 to top_y
        # Outward horizontal shift grows non-linearly near the curl apex
        shift = (step * step) // 14 * curl_dir
        if step >= 5:
            shift = (2 + (step - 5)) * curl_dir
        # Narrow slightly toward the pointed/rounded ski tip
        half_w = 4 if step < 4 else (3 if step < 6 else 2)
        sx0 = cx + shift - half_w
        sx1 = cx + shift + half_w

        for x in range(sx0, sx1 + 1):
            if step == 7:
                # Tip apex outline & curled wood lip
                col = wd[0] if (x == sx0 or x == sx1) else wd[5]
            elif step == 6:
                # Forward-curled underside/top thickness of wooden tip showing in 3/4 perspective!
                if x == sx0 or x == sx1:
                    col = wd[0]
                elif x <= cx + shift:
                    col = cr[4]  # Light steamed ash/birch wood curl tip highlight
                else:
                    col = wd[5]
            elif step == 5:
                # Underside curl lip overhanging the red face
                if x == sx0:
                    col = wd[0]
                elif x == sx1:
                    col = wd[0]
                elif x < cx + shift:
                    col = wd[6]
                else:
                    col = wd[4]
            else:
                # Curved transition of red ski into the forward/outward curl (shaded concave bend, then lit upper curve)
                if x == sx0:
                    col = mp[0]
                elif x == sx1:
                    col = wd[0]
                elif x == sx1 - 1:
                    col = wd[4] if step >= 3 else wd[3]
                elif step in (2, 3):
                    # Concave bend shadow just before tip curls forward
                    col = mp[2] if x <= sx0 + 2 else mp[1]
                else:
                    col = rd[4] if x <= sx0 + 2 else (rd[3] if x <= cx + shift else rd[2])
            put(img, x, yy, col)

    # Extra curl overhang tip nub on the outer side so the outward curl reads unmistakably at 1x!
    nub_x = (cx - 5) if curl_dir == -1 else (cx + 5)
    nub_in = (cx - 4) if curl_dir == -1 else (cx + 4)
    put(img, nub_x, top_y + 2, wd[0])
    put(img, nub_x, top_y + 3, wd[0])
    put(img, nub_in, top_y + 2, cr[4] if curl_dir == -1 else wd[5])
    put(img, nub_in, top_y + 3, wd[5] if curl_dir == -1 else wd[4])
    if curl_dir == -1:
        put(img, nub_x - 1, top_y + 3, wd[0])
        put(img, nub_x, top_y + 3, cr[4])
        put(img, nub_x, top_y + 4, wd[0])
    else:
        put(img, nub_x + 1, top_y + 3, wd[0])
        put(img, nub_x, top_y + 3, wd[5])
        put(img, nub_x, top_y + 4, wd[0])

    # 4. Chunky brown binding block protruding forward in 3/4 view (mid-ski, around y = 24..33)
    by0 = 23
    by1 = 32
    # Protrudes 1px wider on left/front than ski groove to read chunky & 3D
    bx0 = xL
    bx1 = xR - 1

    # Cast shadow directly beneath the chunky binding block onto the red ski plank
    for yy in range(by1 + 1, by1 + 4):
        for xx in range(xL + 1, xR - 1):
            put(img, xx, yy, mp[0] if yy == by1 + 1 else mp[1])

    # Top plane of chunky brown binding block (y = by0 .. by0 + 3 -> 4px visible 3/4 top face!)
    hline(img, bx0 + 1, bx1 - 1, by0, dw[0])
    for yy in range(by0 + 1, by0 + 4):
        put(img, bx0, yy, dw[0])
        put(img, bx1, yy, dw[0])
        for xx in range(bx0 + 1, bx1):
            if yy == by0 + 1 and xx < bx1 - 1:
                col = P["cedar"][5]
            elif xx <= bx0 + 2:
                col = P["cedar"][4]
            elif xx >= bx1 - 1:
                col = wd[3]
            else:
                col = wd[5]
            put(img, xx, yy, col)

    # Front face of chunky brown leather/wood binding block (y = by0 + 4 .. by1)
    for yy in range(by0 + 4, by1):
        put(img, bx0, yy, dw[0])
        put(img, bx1, yy, dw[0])
        for xx in range(bx0 + 1, bx1):
            if yy == by0 + 4:
                # Crisp front bevel highlight
                col = P["cedar"][4] if xx < bx1 - 2 else wd[4]
            elif xx == bx1 - 1:
                col = wd[1]
            elif xx == bx0 + 1:
                col = wd[4]
            else:
                col = wd[3] if yy < by1 - 2 else wd[2]
            put(img, xx, yy, col)
    hline(img, bx0 + 1, bx1 - 1, by1, dw[0])

    # Recessed boot-toe leather strap / brass-or-steel buckle detail on the chunky brown block
    strap_y = by0 + 6
    hline(img, bx0 + 1, bx1 - 1, strap_y - 1, dw[1])
    hline(img, bx0 + 1, bx1 - 1, strap_y, wd[5])
    put(img, cx - 1, strap_y, cr[4])  # Tiny buckle catch highlight
    put(img, cx, strap_y, wd[2])
    hline(img, bx0 + 1, bx1 - 1, strap_y + 1, dw[1])

    # Heel pad block / plate slightly below main chunky toe binding block
    hy0 = by1 + 3
    hy1 = by1 + 6
    hline(img, xL + 2, xR - 2, hy0, dw[1])
    for yy in range(hy0 + 1, hy1):
        put(img, xL + 2, yy, dw[1])
        put(img, xL + 3, yy, wd[4])
        put(img, cx, yy, wd[3])
        put(img, cx + 1, yy, wd[2])
        put(img, xR - 2, yy, dw[0])
    hline(img, xL + 2, xR - 2, hy1, dw[0])


def make_ski_pair():
    # 32x48: Two wide red wooden skis rest nearly upright against a wall,
    # their tips curling outward above cream toe stripes and chunky brown binding blocks.
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    pv = P["pavement"]
    asph = P["asphalt"]
    wd = P["wood"]

    # Soft opaque contact shadow on floor & slight wall-lean shadow behind skis
    # Floor shadow at bottom (y=42..46)
    for y in range(42, 47):
        for x in range(3, 29):
            # Two overlapping ovals under left ski (cx=10) and right ski (cx=22)
            dL = ((x - 10.5) / 6.5) ** 2 + ((y - 44.5) / 2.4) ** 2
            dR = ((x - 21.5) / 6.5) ** 2 + ((y - 44.5) / 2.4) ** 2
            if min(dL, dR) <= 1.0:
                col = asph[0] if min(dL, dR) < 0.55 else pv[1]
                put(img, x, y, col)

    # Subtle wall contact shadow cast slightly to the right-back of each leaning ski (top-left light!)
    for y in range(7, 44):
        # Right-side drop shadow behind left ski & right ski
        put(img, 15, y, pv[0] if y > 14 else pv[1])
        if y > 18:
            put(img, 16, y, pv[1])
        put(img, 27, y, pv[0] if y > 14 else pv[1])
        if y > 22:
            put(img, 28, y, pv[1])

    # Draw left ski (centered at x=10, tip curls outward left: curl_dir = -1)
    draw_single_ski(img, cx=10, top_y=3, bot_y=44, curl_dir=-1)

    # Draw right ski (centered at x=21, tip curls outward right: curl_dir = +1)
    draw_single_ski(img, cx=21, top_y=3, bot_y=44, curl_dir=+1)

    return img


def make_holly_bush():
    # 32x32: A low holly bush has a jagged outline of dark green leaves,
    # two thick pillows of snow on top, and a cluster of scarlet berries against the front.
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fl = P["foliage"]
    gr = P["green"]
    md = P["midori"]
    cw = P["coolwhite"]
    wh = P["white"]
    rd = P["red"]
    mp = P["maple"]
    pv = P["pavement"]

    # 1. Ground contact shadow beneath the low wide bush (y=25..30, x=3..28)
    for y in range(25, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.0
            dy = (y - 27.5) / 3.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, fl[0] if d < 0.65 else pv[0])

    # 2. Low holly bush silhouette with spiky/jagged holly leaf points all around perimeter
    # Fill core leafy dome first (x=3..28, y=8..27)
    for y in range(8, 28):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 18.0) / 9.8
            if dx * dx + dy * dy <= 0.92:
                # 3/4 top-down shading: upper-left brighter dark green, bottom-right deep shadow
                if y >= 24 or x >= 25:
                    col = fl[1]
                elif y >= 21 or x >= 22:
                    col = fl[2]
                elif x <= 11 and y <= 16:
                    col = gr[2]
                else:
                    col = fl[2] if (x + y) % 2 == 0 else gr[1]
                put(img, x, y, col)

    # Spiky jagged holly leaf clusters around the entire outer silhouette and across the front face
    # Each tuple: (cx, cy, dir_x, dir_y, brightness_tier)
    # Draws a prickly 3-pointed holly leaf lobe so the outline is unmistakably jagged holly!
    def draw_holly_leaf(cx, cy, tier):
        # tier 0: shadow (fl[0]..fl[2]), tier 1: mid dark green (fl[0], fl[1], gr[2], fl[3]), tier 2: lit (fl[0], gr[2], fl[4], gr[4])
        c_out = fl[0]
        if tier == 0:
            c_dark, c_mid, c_hi = fl[1], fl[2], gr[1]
        elif tier == 1:
            c_dark, c_mid, c_hi = fl[1], gr[2], fl[3]
        else:
            c_dark, c_mid, c_hi = gr[1], fl[3], fl[4]

        # Core 5x4 prickly diamond/star with sharp corner spines
        for dy in range(-2, 3):
            for dx in range(-2, 3):
                if abs(dx) + abs(dy) <= 3:
                    px, py = cx + dx, cy + dy
                    if abs(dx) + abs(dy) == 3:
                        put(img, px, py, c_out)
                    elif dx <= 0 and dy <= 0:
                        put(img, px, py, c_hi)
                    elif dx >= 1 or dy >= 1:
                        put(img, px, py, c_dark)
                    else:
                        put(img, px, py, c_mid)

    leaf_lobes = [
        # Outer left spiky perimeter
        (4, 17, 2), (3, 20, 1), (5, 13, 2), (5, 23, 1),
        # Outer right spiky perimeter
        (27, 17, 0), (28, 20, 0), (26, 13, 1), (26, 23, 0),
        # Bottom jagged skirt of holly leaves
        (8, 25, 1), (12, 26, 1), (16, 26, 1), (20, 26, 0), (24, 25, 0),
        # Top center cleft & upper spikes peeking around snow pillows
        (15, 8, 2), (8, 8, 2), (22, 8, 1), (3, 15, 2), (28, 15, 0),
        # Interior layered holly leaves on front face for rich crisp leaf texture
        (8, 18, 2), (12, 17, 2), (19, 17, 1), (23, 18, 1),
        (7, 22, 1), (11, 22, 1), (20, 22, 0), (24, 22, 0),
        (15, 15, 1),
    ]
    for lx, ly, tier in leaf_lobes:
        draw_holly_leaf(lx, ly, tier)

    # Extra sharp 1-2px prickly holly leaf spine tips jutting out along silhouette
    spines = [
        (1, 16, fl[3]), (1, 20, fl[2]), (2, 12, fl[3]), (3, 24, fl[1]),
        (30, 16, fl[1]), (30, 20, fl[1]), (29, 12, fl[2]), (28, 24, fl[1]),
        (6, 27, fl[1]), (10, 28, fl[1]), (14, 28, fl[1]), (18, 28, fl[1]), (22, 28, fl[1]), (25, 27, fl[1]),
        (15, 5, fl[3]), (4, 9, fl[3]), (27, 9, fl[2]),
    ]
    for sx, sy, c_in in spines:
        # Outline neighbors if empty, then tip
        put(img, sx, sy, fl[0])
        # Step 1px inward toward bush center (15, 18) for leaf spine color
        ix = sx + (1 if sx < 15 else (-1 if sx > 16 else 0))
        iy = sy + (1 if sy < 18 else (-1 if sy > 18 else 0))
        put(img, ix, iy, c_in)

    # Ensure clean dark green outline (foliage[0]) around all exposed leaf edges (never black!)
    snap = img.copy()
    spx = snap.load()
    for y in range(1, 31):
        for x in range(1, 31):
            if spx[x, y][3] == 255 and y < 27:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if spx[nx, ny][3] == 0:
                        put(img, x, y, fl[0])
                        break

    # Crisp leaf vein/spine highlights on dark green holly foliage (left & mid-front leaves)
    leaf_highlights = [
        (4, 15, gr[3]), (5, 16, fl[4]), (3, 19, gr[2]), (4, 19, fl[3]),
        (7, 17, fl[4]), (8, 17, gr[3]), (7, 21, fl[3]), (8, 22, gr[2]),
        (11, 23, fl[3]), (20, 18, fl[3]), (21, 18, gr[2]), (23, 21, gr[2]),
        (15, 14, fl[3]), (15, 7, fl[4]),
    ]
    for hx, hy, hcol in leaf_highlights:
        put(img, hx, hy, hcol)

    # 3. Two thick pillows of snow on top (left pillow & right pillow separated by a holly cleft)
    # Left snow pillow: x=3..15, y=5..15
    # Right snow pillow: x=16..28, y=6..15
    def draw_snow_pillow(x0, x1, y_top, y_base, is_left):
        cx = (x0 + x1) / 2.0
        rx = (x1 - x0) / 2.0
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            # Rounded domed top + scalloped thick overhanging bottom drips
            arch = int(round((1.0 - nx * nx * 0.85) * (y_base - y_top - 2)))
            yt = y_base - 2 - arch
            # Scalloped pillow overhang on bottom
            lob = 1 if ((x - x0) in (2, 3, 4, 7, 8, 9)) else 0
            yb = y_base + lob

            # Cast dark green shadow directly under the thick snow pillow onto leaves
            put(img, x, yb + 1, fl[0])
            if lob == 1:
                put(img, x, yb + 2, fl[0] if x > 16 else fl[1])

            for y in range(yt, yb + 1):
                if y == yt or x == x0 or x == x1:
                    # Outline snow with its own coolwhite ramp darkest/second-darkest shade
                    col = cw[1] if (y == yt and x < cx + 2) else cw[0]
                elif y == yb:
                    # Thick rounded bottom underside of snow pillow (blue-grey bounce shadow + outline)
                    col = cw[0]
                elif y == yb - 1:
                    # Thick pillow volume shadow along underside lip
                    col = cw[2] if x > cx else cw[3]
                elif y == yb - 2 and x > cx + 1:
                    col = cw[3]
                elif (y <= yt + 2 and x <= cx + 1) or (x <= x0 + 3 and y < yb - 1):
                    # Pure bright snow highlight on top-left dome
                    col = wh[6]
                elif x >= x1 - 2:
                    col = cw[3]
                else:
                    col = cw[5] if (x + y) % 6 != 0 else wh[5]
                put(img, x, y, col)

    draw_snow_pillow(3, 15, 5, 14, is_left=True)
    draw_snow_pillow(16, 28, 6, 14, is_left=False)

    # Sharp dark holly leaf spike poking up right in the cleft between the two thick snow pillows!
    put(img, 15, 11, fl[0])
    put(img, 16, 11, fl[0])
    put(img, 15, 12, fl[3])
    put(img, 16, 12, gr[2])
    put(img, 15, 13, fl[4])
    put(img, 16, 13, fl[2])
    put(img, 15, 14, fl[2])
    put(img, 16, 14, fl[1])

    # 4. Cluster of scarlet berries against the front (center-front: x=11..20, y=15..23)
    # Dark foliage pocket behind the berry cluster so scarlet berries pop vividly at 1x!
    for yy in range(15, 25):
        for xx in range(10, 22):
            if (xx - 15.5) ** 2 / 32.0 + (yy - 19.5) ** 2 / 22.0 <= 1.0:
                put(img, xx, yy, fl[0])

    # Individual plump 3x3 / 4x4 scarlet berries (outlined in red[0], shaded red[1]..red[4], tiny specular cream/pink-peach pop red[5])
    def draw_berry(bx, by, big=False):
        if big:
            # 4x4 round berry (corners cut -> 12 px circle + outline)
            for dy in range(4):
                for dx in range(4):
                    if (dx in (0, 3)) and (dy in (0, 3)):
                        continue
                    put(img, bx + dx, by + dy, rd[0])
            # Inner 2x2 + top/left shading
            put(img, bx + 1, by + 1, rd[5])  # Glossy top-left highlight
            put(img, bx + 2, by + 1, rd[3])  # Bright scarlet
            put(img, bx + 1, by + 2, rd[3])  # Bright scarlet
            put(img, bx + 2, by + 2, rd[2])  # Deep crimson core shadow
            put(img, bx + 1, by, rd[2])
            put(img, bx, by + 1, rd[2])
        else:
            # Crisp 3x3 berry + 1px dark rim
            for dy in range(-1, 3):
                for dx in range(-1, 3):
                    if (dx in (-1, 2)) and (dy in (-1, 2)):
                        continue
                    put(img, bx + dx, by + dy, rd[0])
            put(img, bx, by, rd[5])
            put(img, bx + 1, by, rd[3])
            put(img, bx, by + 1, rd[3])
            put(img, bx + 1, by + 1, rd[2])

    # Back berries of the cluster first, then foreground berries overlapping
    draw_berry(11, 18, big=False)
    draw_berry(18, 18, big=False)
    draw_berry(13, 21, big=False)
    draw_berry(16, 21, big=False)
    draw_berry(13, 16, big=True)
    draw_berry(16, 17, big=True)
    draw_berry(14, 19, big=True)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-winter-ice-block-stack": (make_ice_block_stack(), (48, 32)),
        "fa-winter-ski-pair": (make_ski_pair(), (32, 48)),
        "fa-winter-holly-bush": (make_holly_bush(), (32, 32)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()