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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def set_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_outlined_region(
    img: Image.Image,
    pixel_colors: dict[tuple[int, int], tuple[int, int, int, int]],
    outline_col: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for (x, y) in pixel_colors:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in pixel_colors:
                img.putpixel((nx, ny), outline_col)
    for (x, y), col in pixel_colors.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def draw_rhubarb_stalk(
    img: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    leaf_r: float,
) -> None:
    w, h = img.size
    dx = x1 - x0
    dy = y1 - y0
    seg_len = math.hypot(dx, dy)
    if seg_len == 0:
        return
    ux, uy = dx / seg_len, dy / seg_len
    # Normal pointing toward top-left as much as possible
    nx, ny = -uy, ux
    if nx * (-0.7) + ny * (-0.7) < 0:
        nx, ny = -nx, -ny

    stalk_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for py in range(h):
        for px in range(w):
            vx = px - x0
            vy = py - y0
            t = (vx * ux + vy * uy) / seg_len
            if -0.04 <= t <= 1.02:
                d_perp = vx * nx + vy * ny
                # Slight flare near base and slight narrow before leaf
                cur_hw = half_w * (1.05 - 0.12 * t)
                if abs(d_perp) <= cur_hw:
                    norm_pos = d_perp / max(cur_hw, 0.01)
                    if norm_pos > 0.32:
                        col = PAL["pink"][3] if t < 0.28 else PAL["red"][3]
                    elif norm_pos >= -0.25:
                        col = PAL["red"][2]
                    else:
                        col = PAL["maple"][2] if t > 0.5 else PAL["red"][1]
                    stalk_pixels[(px, py)] = col

    draw_outlined_region(img, stalk_pixels, PAL["maple"][0])

    # Ruffled dark-green rhubarb leaf tuft at tip
    lx = x1 + ux * (leaf_r * 0.65)
    ly = y1 + uy * (leaf_r * 0.65)
    leaf_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for py in range(max(1, int(ly - leaf_r - 2)), min(h - 1, int(ly + leaf_r + 3))):
        for px in range(max(1, int(lx - leaf_r - 2)), min(w - 1, int(lx + leaf_r + 3))):
            rx = px - lx
            ry = py - ly
            ang = math.atan2(ry, rx)
            ruffle = 1.0 + 0.22 * math.sin(ang * 5.0 + x1)
            dist = math.hypot(rx, ry) / (leaf_r * ruffle)
            if dist <= 1.0:
                lit = (rx * (-0.7) + ry * (-0.7)) / max(leaf_r, 1.0)
                if lit > 0.35:
                    col = PAL["foliage"][4]
                elif lit > -0.1:
                    col = PAL["foliage"][3]
                elif lit > -0.45:
                    col = PAL["foliage"][2]
                else:
                    col = PAL["foliage"][1]
                leaf_pixels[(px, py)] = col

    # Tiny crimson midrib extending 1px into leaf base
    rib_x, rib_y = int(round(x1 + ux * 0.6)), int(round(y1 + uy * 0.6))
    if (rib_x, rib_y) in leaf_pixels:
        leaf_pixels[(rib_x, rib_y)] = PAL["red"][2]

    draw_outlined_region(img, leaf_pixels, PAL["foliage"][0])


def make_rhubarb_crate_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque ground contact shadow
    fill_rect(img, 5, 30, 27, 30, PAL["pavement"][0])
    fill_rect(img, 3, 29, 29, 29, PAL["pavement"][0])
    fill_rect(img, 4, 28, 28, 29, PAL["ink"][0])
    fill_rect(img, 28, 26, 29, 28, PAL["pavement"][0])

    # 2. Crate back rim & open right-half interior (3/4 top plane y=8..15)
    fill_rect(img, 3, 8, 28, 16, PAL["wood"][0])
    # Top edge of back crate wall (visible on right half x=16..27)
    fill_rect(img, 16, 9, 26, 9, PAL["wood"][4])
    fill_rect(img, 16, 9, 20, 9, PAL["wood"][5])
    fill_rect(img, 16, 10, 26, 10, PAL["wood"][2])
    # Right side top rim going front-to-back (x=26..28, y=9..15)
    fill_rect(img, 27, 9, 27, 15, PAL["wood"][3])
    set_px(img, 27, 9, PAL["wood"][4])
    fill_rect(img, 26, 10, 26, 15, PAL["wood"][1])

    # Deep interior of right half before stalks
    fill_rect(img, 16, 11, 25, 15, PAL["darkwood"][0])
    fill_rect(img, 17, 11, 25, 12, PAL["wood"][1])
    fill_rect(img, 17, 14, 25, 14, PAL["darkwood"][1])

    # 3. Fan of thick crimson rhubarb stalks emerging from inside the right half
    draw_rhubarb_stalk(img, 18.0, 14.2, 16.5, 4.5, 1.15, 2.0)
    draw_rhubarb_stalk(img, 20.2, 14.5, 20.8, 3.8, 1.25, 2.1)
    draw_rhubarb_stalk(img, 22.2, 14.5, 25.5, 5.0, 1.25, 2.1)
    draw_rhubarb_stalk(img, 23.5, 14.8, 28.0, 8.2, 1.15, 1.9)

    # 4. Crate front face: slatted boards & corner posts (y=15..28, x=3..28)
    fill_rect(img, 3, 15, 28, 27, PAL["wood"][0])

    # Dark interior behind slat gaps (y=19 and y=23)
    fill_rect(img, 7, 19, 14, 19, PAL["darkwood"][0])
    fill_rect(img, 7, 23, 14, 23, PAL["darkwood"][0])

    # Crimson rhubarb stalks visible through right-half slat gaps!
    for gx, col in (
        (17, PAL["maple"][1]),
        (18, PAL["red"][2]),
        (19, PAL["red"][3]),
        (20, PAL["maple"][0]),
        (21, PAL["red"][1]),
        (22, PAL["red"][2]),
        (23, PAL["maple"][1]),
        (24, PAL["red"][1]),
    ):
        set_px(img, gx, 19, col)
        set_px(img, gx, 23, PAL["maple"][1] if col == PAL["red"][3] else col)

    # Center internal divider post
    fill_rect(img, 15, 16, 15, 26, PAL["wood"][2])
    fill_rect(img, 16, 16, 16, 26, PAL["wood"][1])

    # Three horizontal front slats: top (16..18), middle (20..22), bottom (24..26)
    slat_specs = [(16, 18, True), (20, 22, False), (24, 26, False)]
    for sy0, sy1, is_top in slat_specs:
        for sx in range(4, 28):
            top_col = PAL["wood"][5] if sx < 17 else PAL["wood"][4]
            mid_col = PAL["wood"][4] if sx < 18 else PAL["wood"][3]
            bot_col = PAL["wood"][2] if sx < 18 else PAL["wood"][1]
            if (sx + sy0) % 7 == 0:
                mid_col = PAL["wood"][3] if sx < 18 else PAL["wood"][2]
            set_px(img, sx, sy0, top_col if is_top or sx < 16 else PAL["wood"][4])
            set_px(img, sx, sy0 + 1, mid_col)
            set_px(img, sx, sy1, bot_col)

    # Vertical corner posts (left x=3..6, right x=25..28) + crate feet at y=28
    for py in range(16, 28):
        set_px(img, 3, py, PAL["wood"][0])
        set_px(img, 4, py, PAL["wood"][5] if py < 24 else PAL["wood"][4])
        set_px(img, 5, py, PAL["wood"][4] if py < 25 else PAL["wood"][3])
        set_px(img, 6, py, PAL["wood"][2])

        set_px(img, 25, py, PAL["wood"][2])
        set_px(img, 26, py, PAL["wood"][4] if py < 23 else PAL["wood"][3])
        set_px(img, 27, py, PAL["wood"][2] if py > 22 else PAL["wood"][3])
        set_px(img, 28, py, PAL["wood"][0])

    # Crate feet at y=28
    fill_rect(img, 3, 27, 6, 28, PAL["wood"][0])
    fill_rect(img, 4, 27, 5, 27, PAL["wood"][3])
    fill_rect(img, 25, 27, 28, 28, PAL["wood"][0])
    fill_rect(img, 26, 27, 27, 27, PAL["wood"][2])

    # Steel nail rivets on corner posts
    for ny in (17, 21, 25):
        set_px(img, 5, ny, PAL["steel"][3])
        set_px(img, 26, ny, PAL["steel"][2])

    # Front-most 5th rhubarb stalk leaning out across the front-right crate rim
    draw_rhubarb_stalk(img, 22.0, 14.5, 27.8, 12.2, 1.15, 1.9)
    # Small cast shadow under overhanging stalk on front-right rim
    set_px(img, 25, 16, PAL["wood"][1])
    set_px(img, 26, 16, PAL["wood"][1])

    # 5. Plank seat across the left half (x=2..16, y=7..17), overhanging 1px
    # Cast shadow from overhanging plank seat onto front of crate
    fill_rect(img, 4, 18, 16, 18, PAL["wood"][1])
    set_px(img, 17, 16, PAL["wood"][2])
    set_px(img, 17, 17, PAL["wood"][1])

    # Cedar plank seat outline
    fill_rect(img, 2, 7, 16, 17, PAL["cedar"][0])

    # 3 sturdy front-to-back cedar boards: x=3..6, x=7..11, x=12..15
    planks = [(3, 6), (8, 11), (12, 15)]
    # Plank seams at x=7 and x=11/12: let's make 3 symmetric 4px planks: (3..6), (7..10), (11..15) -> with 1px groove at x=7 and x=11!
    planks = [(3, 6), (8, 10), (12, 15)]
    for gx in (7, 11):
        fill_rect(img, gx, 8, gx, 14, PAL["cedar"][1])
        fill_rect(img, gx, 15, gx, 16, PAL["cedar"][0])

    for idx, (px0, px1) in enumerate(planks):
        # Top plane of plank (y=8..14)
        for py in range(8, 15):
            for px in range(px0, px1 + 1):
                if py == 8 or (px == px0 and py < 13):
                    col = PAL["cedar"][6] if (idx == 0 and py == 8) else PAL["cedar"][5]
                elif py == 14:
                    # Bright front bevel edge catching top light
                    col = PAL["cedar"][5] if idx < 2 else PAL["cedar"][4]
                else:
                    col = PAL["cedar"][4]
                    if px == px1 and idx == 2:
                        col = PAL["cedar"][3]
                    elif (px * 3 + py) % 7 == 0:
                        col = PAL["cedar"][3]
                set_px(img, px, py, col)

        # Front board thickness / end-grain (y=15..16)
        for px in range(px0, px1 + 1):
            set_px(img, px, 15, PAL["cedar"][3] if px < px1 else PAL["cedar"][2])
            set_px(img, px, 16, PAL["cedar"][2] if px == px0 else PAL["cedar"][1])

        # Subtle nail heads fastening plank to crate rims
        mid_x = (px0 + px1) // 2
        set_px(img, mid_x, 9, PAL["cedar"][2])
        set_px(img, mid_x, 13, PAL["cedar"][2])

    return img


def draw_parsnip_root(
    img: Image.Image,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    max_r: float,
    curve_x: float = 0.0,
) -> None:
    w, h = img.size
    steps = 48
    pts = []
    for i in range(steps + 1):
        t = i / steps
        # Broad bulbous shoulder near t=0.16, tapering smoothly to fine root tip at t=1.0
        if t < 0.16:
            u = t / 0.16
            r = max_r * (0.68 + 0.32 * math.sin(u * math.pi * 0.5))
        else:
            u = (t - 0.16) / 0.84
            r = max_r * ((1.0 - u) ** 1.35) + 0.45 * (1.0 - u * 0.5)
        cx = x0 + (x1 - x0) * t + curve_x * math.sin(t * math.pi)
        cy = y0 + (y1 - y0) * t
        pts.append((t, cx, cy, r))

    dx = x1 - x0
    dy = y1 - y0
    slen = max(math.hypot(dx, dy), 0.01)
    ux, uy = dx / slen, dy / slen
    nx, ny = -uy, ux
    if nx * (-0.65) + ny * (-0.75) < 0:
        nx, ny = -nx, -ny

    body_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for py in range(h):
        for px in range(w):
            best_ratio = 999.0
            best_t = 0.0
            best_d_perp = 0.0
            best_r = 1.0
            for t, cx, cy, r in pts:
                dist = math.hypot(px - cx, py - cy)
                ratio = dist / max(r, 0.35)
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_t = t
                    best_d_perp = (px - cx) * nx + (py - cy) * ny
                    best_r = max(r, 0.5)
            if best_ratio <= 1.0:
                # Top-left cylindrical shading + 3/4 top-plane highlight on shoulder
                lit = (best_d_perp / best_r) * 0.72 + (0.28 if best_t < 0.38 else 0.05)
                if best_t < 0.10 and abs(best_d_perp) < best_r * 0.45:
                    # Sunken woody crown collar ring where green stem attaches
                    col = PAL["cream"][2]
                elif lit > 0.48:
                    col = PAL["cream"][6]
                elif lit > 0.18:
                    col = PAL["cream"][5]
                elif lit > -0.18:
                    col = PAL["cream"][4]
                elif lit > -0.52:
                    col = PAL["cream"][3]
                else:
                    col = PAL["cream"][2]

                # Characteristic horizontal parsnip root lenticel ridges
                if best_t in (0.35, 0.55) or (
                    0.28 < best_t < 0.72 and (py + int(x0)) % 3 == 0 and abs(best_d_perp) < 0.55
                ):
                    if col in (PAL["cream"][5], PAL["cream"][6]):
                        col = PAL["cream"][3]
                    elif col == PAL["cream"][4]:
                        col = PAL["cream"][2]

                body_pixels[(px, py)] = col

    draw_outlined_region(img, body_pixels, PAL["cream"][0])


def make_parsnip_bundle() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadows under leafy bunch and fanning roots
    for sx, sy in (
        (7, 5), (8, 5), (23, 5), (24, 5),
        (5, 11), (6, 11), (7, 11), (3, 12), (4, 12), (5, 12), (2, 13), (3, 13), (2, 14),
        (24, 11), (25, 11), (26, 11), (26, 12), (27, 12), (28, 12), (28, 13), (29, 13), (29, 14),
        (11, 11), (12, 12), (13, 13), (14, 14), (15, 15), (16, 15), (17, 14), (18, 13), (19, 12), (20, 11),
    ):
        set_px(img, sx, sy, PAL["pavement"][0])
    for sx, sy in (
        (6, 10), (7, 10), (4, 12), (3, 13),
        (24, 10), (25, 10), (27, 12), (28, 13),
        (13, 12), (14, 13), (15, 14), (16, 14), (17, 13), (18, 12),
    ):
        set_px(img, sx, sy, PAL["ink"][0])

    # 2. Single tied bunch of dark greens at top/back (x=6..25, y=0..6)
    leaf_clusters = [
        (8.8, 2.8, 2.5, 1.7),
        (11.8, 2.0, 2.7, 1.8),
        (15.5, 1.8, 3.0, 1.8),
        (19.2, 2.0, 2.7, 1.8),
        (22.2, 2.8, 2.5, 1.7),
        (15.5, 4.2, 4.2, 1.6),
    ]
    greens_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for py in range(0, 8):
        for px in range(5, 27):
            inside = False
            best_lit = -1.0
            for cx, cy, rx, ry in leaf_clusters:
                ang = math.atan2(py - cy, px - cx)
                lobe = 1.0 + 0.18 * math.cos(ang * 4.0 + cx)
                d = math.hypot((px - cx) / rx, (py - cy) / ry) / lobe
                if d <= 1.0:
                    # Keep outer boundary inside 1px outline at y=0
                    if py == 0:
                        continue
                    inside = True
                    lit = ((cx - px) * 0.45 + (cy - py) * 0.65) / max(rx, 1.0)
                    if lit > best_lit:
                        best_lit = lit
            if inside:
                if best_lit > 0.35:
                    col = PAL["foliage"][4]
                elif best_lit > 0.05:
                    col = PAL["foliage"][3]
                elif best_lit > -0.25:
                    col = PAL["foliage"][2]
                else:
                    col = PAL["foliage"][1]
                greens_px[(px, py)] = col

    # Add 3 dark green stem necks branching toward the 3 parsnip shoulders
    for sx in (10, 11, 15, 16, 20, 21):
        greens_px[(sx, 5)] = PAL["foliage"][2] if sx in (10, 15, 20) else PAL["foliage"][1]
        greens_px[(sx, 6)] = PAL["foliage"][1]

    draw_outlined_region(img, greens_px, PAL["foliage"][0])

    # 3. Left and Right broad-shouldered ivory parsnips fanning toward viewer
    draw_parsnip_root(img, 10.2, 6.2, 2.0, 12.8, 2.65, curve_x=-0.35)
    draw_parsnip_root(img, 20.8, 6.2, 29.0, 12.8, 2.65, curve_x=0.35)

    # 4. Center broad-shouldered ivory parsnip lying side-by-side between them
    draw_parsnip_root(img, 15.5, 6.2, 15.5, 13.8, 3.05, curve_x=0.0)

    # Tiny green stem attachment tips tucked into each parsnip's crown dimple
    for cx, cy in ((10, 6), (15, 6), (16, 6), (21, 6)):
        set_px(img, cx, cy, PAL["foliage"][2] if cx in (10, 15) else PAL["foliage"][1])
    set_px(img, 10, 5, PAL["foliage"][3])
    set_px(img, 15, 5, PAL["foliage"][3])
    set_px(img, 21, 5, PAL["foliage"][2])

    # 5. Single rustic straw/twine tie binding the dark greens behind the 3 crowns
    tie_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for tx in range(12, 20):
        tie_px[(tx, 4)] = PAL["straw"][4] if tx in (14, 15, 16) else (
            PAL["straw"][3] if tx < 17 else PAL["straw"][2]
        )
    # Twine knot bump in center
    tie_px[(15, 3)] = PAL["straw"][4]
    tie_px[(16, 3)] = PAL["straw"][3]
    draw_outlined_region(img, tie_px, PAL["straw"][0])

    return img


def draw_heart_leaf(
    img: Image.Image,
    bx: float,
    by: float,
    dx: float,
    dy: float,
    half_w: float,
    length: float,
) -> None:
    w, h = img.size
    dlen = max(math.hypot(dx, dy), 0.01)
    vx, vy = dx / dlen, dy / dlen
    ux, uy = -vy, vx

    leaf_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for py in range(h):
        for px in range(w):
            rx = px - bx
            ry = py - by
            v = (rx * vx + ry * vy) / length
            u = (rx * ux + ry * uy) / half_w

            inside = False
            edge_dist = 9.0
            # Two rounded basal heart lobes around v in [-0.42, 0.20]
            d_left = math.hypot((u + 0.46) / 0.56, (v + 0.08) / 0.36)
            d_right = math.hypot((u - 0.46) / 0.56, (v + 0.08) / 0.36)
            if d_left <= 1.0 or d_right <= 1.0:
                inside = True
                edge_dist = min(d_left, d_right)

            # Pointed heart blade tapering to tip at v = 1.0
            if 0.0 <= v <= 1.0:
                taper = ((1.0 - v) ** 0.78) * 1.02
                if abs(u) <= taper:
                    # Carve slight basal cleft right behind stem attachment
                    if not (v < 0.08 and abs(u) < 0.14):
                        inside = True
                        edge_dist = min(edge_dist, abs(u) / max(taper, 0.08))

            if inside:
                lit = (px - bx) * (-0.08) + (py - by) * (-0.08) + (
                    0.18 if (u * ux + v * vx) < 0 else -0.1
                )
                # Cyclamen signature silvery-green heart ring inside dark blue-green blade
                is_silver_ring = (0.15 <= v <= 0.72) and (0.32 <= abs(u) / max(1.0 - v * 0.85, 0.2) <= 0.68)
                if is_silver_ring:
                    col = PAL["midori"][6] if lit >= -0.05 else PAL["midori"][5]
                elif abs(u) < 0.14 and 0.10 <= v <= 0.78:
                    # Central midrib vein
                    col = PAL["midori"][4] if lit >= 0 else PAL["midori"][3]
                else:
                    if lit > 0.12:
                        col = PAL["midori"][4]
                    elif lit > -0.18:
                        col = PAL["midori"][3]
                    else:
                        col = PAL["midori"][2]
                leaf_px[(px, py)] = col

    draw_outlined_region(img, leaf_px, PAL["midori"][0])


def draw_cyclamen_bloom(img: Image.Image, bx: int, by: int, variant: int) -> None:
    # 7x9 templates of upward-swept reflexed pink cyclamen petals with crimson mouth at bottom
    # '.' = transparent, '0'..'5' = pink[0..5], 'M' = maple[1] (deep crimson mouth)
    if variant == 0:
        # Left bloom: petals sweeping straight upward with slight airy flutter
        grid = [
            ".0..0..",
            "050040.",
            "0553430",
            "0542430",
            "0542320",
            "0431320",
            ".03120.",
            ".01M10.",
            "..000..",
        ]
    elif variant == 1:
        # Center focal bloom: tall triple-tipped upward-swept crown
        grid = [
            ".0.0.0.",
            "0504030",
            "0554430",
            "0542430",
            "0542420",
            "0432320",
            ".03120.",
            ".01M10.",
            "..000..",
        ]
    else:
        # Right bloom: petals sweeping straight upward
        grid = [
            "..0..0.",
            ".050040",
            "0543430",
            "0542420",
            "0432320",
            "0431310",
            ".03120.",
            ".01M10.",
            "..000..",
        ]

    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            if ch == "M":
                col = PAL["maple"][1]
            else:
                col = PAL["pink"][int(ch)]
            set_px(img, bx + dx, by + dy, col)


def make_potted_cyclamen() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow under pot
    fill_rect(img, 9, 30, 22, 30, PAL["pavement"][0])
    fill_rect(img, 6, 29, 25, 29, PAL["pavement"][0])
    fill_rect(img, 8, 28, 23, 29, PAL["ink"][0])

    # 2. Low cream ceramic pot (y=19..29, x=6..25)
    pot_px: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    row_spans = {
        19: (7, 24),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (8, 23),
        24: (8, 23),
        25: (8, 23),
        26: (8, 23),
        27: (9, 22),
        28: (10, 21),
    }
    for py, (x0, x1) in row_spans.items():
        span = max(x1 - x0, 1)
        for px in range(x0, x1 + 1):
            u = (px - x0) / span  # 0.0 left -> 1.0 right
            if py <= 20:
                # Rolled pot rim collar
                if u < 0.15:
                    col = PAL["cream"][5]
                elif u < 0.45:
                    col = PAL["cream"][6]
                elif u < 0.72:
                    col = PAL["cream"][4]
                elif u < 0.88:
                    col = PAL["cream"][3]
                else:
                    col = PAL["cream"][2]
            elif py == 21:
                # Neck crease under rolled rim
                col = PAL["cream"][3] if u < 0.55 else PAL["cream"][2]
            else:
                # Rounded low pot belly shaded from top-left
                if u < 0.10:
                    col = PAL["cream"][4]
                elif u < 0.34:
                    col = PAL["cream"][6] if py < 26 else PAL["cream"][5]
                elif u < 0.58:
                    col = PAL["cream"][5] if py < 25 else PAL["cream"][4]
                elif u < 0.78:
                    col = PAL["cream"][3]
                elif u < 0.90:
                    col = PAL["cream"][2]
                else:
                    col = PAL["cream"][1]
                if py == 28 and col in (PAL["cream"][5], PAL["cream"][6]):
                    col = PAL["cream"][3]
            pot_px[(px, py)] = col

    draw_outlined_region(img, pot_px, PAL["cream"][0])

    # Dark potting soil visible inside rim before leaf skirt overhangs it
    fill_rect(img, 9, 17, 22, 19, PAL["soil"][0])
    fill_rect(img, 10, 18, 21, 18, PAL["soil"][1])

    # 3. Skirt of heart-shaped leaves overhanging the low cream pot (3/4 rosette)
    # Back tier (foreshortened)
    draw_heart_leaf(img, 12.0, 14.5, -0.85, -0.45, 3.0, 4.2)
    draw_heart_leaf(img, 19.5, 14.5, 0.85, -0.45, 3.0, 4.2)
    draw_heart_leaf(img, 15.8, 13.8, 0.0, -0.75, 3.2, 3.6)

    # Side overhanging leaves extending beyond pot rim (x=3..28)
    draw_heart_leaf(img, 11.2, 16.2, -0.96, 0.26, 3.2, 5.8)
    draw_heart_leaf(img, 20.2, 16.2, 0.96, 0.26, 3.2, 5.8)

    # Cast shadow on cream pot directly under the 3 front overhanging leaves
    for sx, sy in (
        (8, 23), (9, 23), (8, 24), (9, 24), (10, 23),
        (14, 24), (15, 25), (16, 25), (17, 24),
        (21, 23), (22, 23), (22, 24), (23, 24),
        (11, 22), (12, 22), (19, 22), (20, 22),
    ):
        if img.getpixel((sx, sy))[3] == 255 and img.getpixel((sx, sy)) != PAL["cream"][0]:
            set_px(img, sx, sy, PAL["cream"][1] if sx > 17 else PAL["cream"][2])

    # Front overhanging heart-shaped leaves (distinct bilobed hearts & pointed tips)
    draw_heart_leaf(img, 11.2, 17.2, -0.48, 0.88, 3.3, 5.6)
    draw_heart_leaf(img, 20.2, 17.2, 0.48, 0.88, 3.3, 5.6)
    draw_heart_leaf(img, 15.5, 17.6, 0.0, 1.0, 3.6, 6.0)

    # Central rosette shadow pocket where slender flower stems rise
    for rx, ry, col in (
        (14, 15, PAL["midori"][1]),
        (15, 15, PAL["midori"][0]),
        (16, 15, PAL["midori"][0]),
        (17, 15, PAL["midori"][1]),
        (15, 16, PAL["midori"][1]),
        (16, 16, PAL["midori"][1]),
    ):
        set_px(img, rx, ry, col)

    # 4. Three slender arched reddish-brown cyclamen stems rising from rosette center
    # Left stem -> hooks to left bloom base (x=8, y=11)
    for sx, sy, col in (
        (13, 15, PAL["maple"][1]),
        (12, 14, PAL["maple"][2]),
        (11, 13, PAL["maple"][2]),
        (10, 12, PAL["maple"][3]),
        (9, 11, PAL["maple"][1]),
        (12, 15, PAL["maple"][0]),
        (11, 14, PAL["maple"][0]),
        (10, 13, PAL["maple"][0]),
    ):
        set_px(img, sx, sy, col)

    # Center stem -> rises straight to center bloom base (x=16, y=9)
    for sy in range(10, 16):
        set_px(img, 15, sy, PAL["maple"][2] if sy < 14 else PAL["maple"][1])
        set_px(img, 16, sy, PAL["maple"][0])

    # Right stem -> arches to right bloom base (x=24, y=12)
    for sx, sy, col in (
        (18, 15, PAL["maple"][1]),
        (19, 14, PAL["maple"][2]),
        (20, 13, PAL["maple"][2]),
        (21, 12, PAL["maple"][2]),
        (22, 12, PAL["maple"][1]),
        (19, 15, PAL["maple"][0]),
        (20, 14, PAL["maple"][0]),
        (21, 13, PAL["maple"][0]),
    ):
        set_px(img, sx, sy, col)

    # 5. Three pink cyclamen blooms sweeping their petals straight upward
    draw_cyclamen_bloom(img, 5, 3, variant=0)
    draw_cyclamen_bloom(img, 13, 1, variant=1)
    draw_cyclamen_bloom(img, 21, 4, variant=2)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-rhubarb-crate-seat", (32, 32), make_rhubarb_crate_seat()),
        ("fa-garden-parsnip-bundle", (32, 16), make_parsnip_bundle()),
        ("fa-garden-potted-cyclamen", (32, 32), make_potted_cyclamen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()