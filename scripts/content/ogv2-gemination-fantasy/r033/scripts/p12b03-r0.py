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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        hline(img, x0, x1, y, color)


def draw_oak_lid(img, cx, cy, clip_y_max, has_crossbar=False):
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # Smooth 17x15 slightly foreshortened circular disc face + 2px 3/4 top rim thickness
    hw = {0: 8, 1: 8, 2: 7, 3: 7, 4: 6, 5: 5, 6: 4, 7: 2}
    unclipped_front = {
        (cx + dx, cy + dy)
        for dy in range(-7, 8)
        for dx in range(-hw[abs(dy)], hw[abs(dy)] + 1)
    }
    unclipped_rim1 = {(x, y - 1) for (x, y) in unclipped_front}
    unclipped_rim2 = {(x, y - 2) for (x, y) in unclipped_front}
    unclipped_total = unclipped_front | unclipped_rim1 | unclipped_rim2

    visible_total = {
        (x, y) for (x, y) in unclipped_total if 0 <= x < 32 and 0 <= y <= clip_y_max
    }

    # Subtle 1px ambient occlusion onto the lid behind this one
    ao_map = {
        cedar[5]: wood[4],
        wood[6]: wood[4],
        wood[5]: wood[3],
        wood[4]: wood[2],
        wood[3]: wood[2],
    }
    for x, y in visible_total:
        for nx, ny in ((x - 1, y), (x, y - 1), (x - 1, y - 1), (x + 1, y - 1)):
            if (nx, ny) not in visible_total and 0 <= nx < 32 and 0 <= ny < 32:
                cur = img.getpixel((nx, ny))
                if cur in ao_map:
                    img.putpixel((nx, ny), ao_map[cur])

    seam_offsets = (-5, -2, 2, 5)

    for x, y in sorted(visible_total, key=lambda p: (p[1], p[0])):
        dx = x - cx
        dy = y - cy

        # Material-darkest outline around the disc's unclipped silhouette
        is_outline = any(
            (x + ox, y + oy) not in unclipped_total
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            pset(img, x, y, wood[0])
            continue

        # 3/4 top thickness plane of the circular oak slab
        if (x, y) not in unclipped_front:
            if -4 <= dx <= -1:
                col = cedar[5]
            elif dx <= 2:
                col = wood[6]
            elif dx <= 5:
                col = wood[5]
            else:
                col = wood[4]

            # Plank joints continuing up over the curved top edge
            if dx in seam_offsets:
                if col in (cedar[5], wood[6]):
                    col = wood[4]
                else:
                    col = wood[3]
            pset(img, x, y, col)
            continue

        # Beveled front chime crease separating top rim plane from flat circular face
        if (x, y - 1) not in unclipped_front:
            col = wood[3] if dx <= 1 else wood[2]
            pset(img, x, y, col)
            continue

        # Flat circular oak face with inner chamfer bevel and vertical head-stave planks
        left_bevel = (x - 1, y) not in unclipped_front
        right_or_bot_bevel = (
            (x + 1, y) not in unclipped_front or (x, y + 1) not in unclipped_front
        )

        if left_bevel:
            col = wood[6] if dy <= 2 else wood[5]
        elif right_or_bot_bevel:
            col = wood[2] if (dx >= 2 or dy >= 4) else wood[3]
        else:
            lit = -dx * 0.6 - dy * 0.7
            if lit >= 2.3:
                col = wood[5]
            elif lit >= -2.4:
                col = wood[4]
            else:
                col = wood[3]

            # Vertical oak plank seams and subtle wood grain highlights
            if dx in seam_offsets:
                col = wood[3] if (dx < 0 and dy < 1) else wood[2]
            elif (dx, dy) in ((-4, -3), (-1, -4), (0, -2), (-3, 2), (3, -2), (1, 3)):
                col = wood[6] if col == wood[5] else wood[5]

        pset(img, x, y, col)

    # Exposed pale wooden crossbar (batten) pegged horizontally across the front lid
    if has_crossbar:
        # 1px top ledge of protruding pale crossbar (y = cy - 2)
        y_top = cy - 2
        if y_top <= clip_y_max:
            pset(img, cx - 6, y_top, cream[1])
            for dx in range(-5, 6):
                if dx <= -1:
                    col = cream[6]
                elif dx <= 3:
                    col = cream[5]
                else:
                    col = cream[4]
                pset(img, cx + dx, y_top, col)
            pset(img, cx + 6, y_top, cream[1])

        # 2px front face of pale crossbar (y = cy - 1 .. cy)
        y_f1 = cy - 1
        if y_f1 <= clip_y_max:
            pset(img, cx - 6, y_f1, cream[2])
            for dx in range(-5, 6):
                if dx <= -1:
                    col = cream[5]
                elif dx <= 3:
                    col = cream[4]
                else:
                    col = cream[3]
                pset(img, cx + dx, y_f1, col)
            pset(img, cx + 6, y_f1, cream[1])

        y_f2 = cy
        if y_f2 <= clip_y_max:
            pset(img, cx - 6, y_f2, cream[2])
            for dx in range(-5, 6):
                if dx <= -2:
                    col = cream[4]
                elif dx <= 3:
                    col = cream[3]
                else:
                    col = cream[2]
                pset(img, cx + dx, y_f2, col)
            pset(img, cx + 6, y_f2, cream[1])

        # Three dark dowel pegs fastening the crossbar into the vertical oak planks
        for px in (-4, 0, 4):
            if y_f1 <= clip_y_max:
                pset(img, cx + px, y_f1, wood[1])
            if y_f2 <= clip_y_max:
                pset(img, cx + px, y_f2, cream[2] if px <= 0 else cream[1])

        # 1px cast shadow directly beneath the crossbar onto the oak planks
        y_sh = cy + 1
        if y_sh <= clip_y_max:
            for dx in range(-6, 7):
                if dx == -6:
                    col = wood[2]
                elif dx in seam_offsets:
                    col = wood[0]
                elif dx < -1:
                    col = wood[2]
                else:
                    col = wood[1]
                pset(img, cx + dx, y_sh, col)


def draw_cask_lid_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the rack feet and raised center rail
    pset(img, 5, 29, pave[0])
    hline(img, 6, 25, 29, ink[0])
    pset(img, 30, 29, pave[0])

    pset(img, 2, 30, pave[0])
    hline(img, 3, 5, 30, ink[0])
    hline(img, 6, 25, 30, pave[0])
    hline(img, 26, 29, 30, ink[0])
    pset(img, 30, 30, pave[0])

    # 2. Short red rack back rail & recessed dark interior slot trough
    hline(img, 1, 29, 12, red[0])
    hline(img, 2, 28, 13, red[3])
    hline(img, 2, 11, 13, red[4])
    pset(img, 1, 13, red[0])
    pset(img, 29, 13, red[0])
    hline(img, 2, 28, 14, red[1])
    pset(img, 1, 14, red[0])
    pset(img, 29, 14, red[0])

    # Back-left and back-right short corner post caps
    hline(img, 1, 3, 11, red[0])
    pset(img, 1, 12, red[0])
    pset(img, 2, 12, red[5])
    pset(img, 3, 12, red[4])
    pset(img, 2, 13, red[4])
    pset(img, 3, 13, red[2])

    hline(img, 26, 29, 11, red[0])
    pset(img, 26, 12, red[0])
    pset(img, 27, 12, red[4])
    pset(img, 28, 12, red[3])
    pset(img, 29, 12, red[0])
    pset(img, 26, 13, red[1])
    pset(img, 27, 13, red[3])
    pset(img, 28, 13, red[2])
    pset(img, 29, 13, red[0])

    # Dark slotted cavity floor inside the rack
    rect(img, 4, 15, 26, 24, red[0])
    rect(img, 4, 15, 26, 16, wood[0])
    rect(img, 4, 19, 26, 20, wood[0])
    hline(img, 4, 26, 23, wood[0])

    # 3. Back solid oak cask lid (slot 1)
    draw_oak_lid(img, cx=12, cy=10, clip_y_max=16, has_crossbar=False)

    # 4. Red rack slot divider bar 1 (between back and middle lids)
    hline(img, 4, 26, 16, red[0])
    hline(img, 4, 26, 17, red[3])
    hline(img, 4, 8, 17, red[4])
    hline(img, 4, 26, 18, red[1])

    # 5. Middle solid oak cask lid (slot 2)
    draw_oak_lid(img, cx=15, cy=14, clip_y_max=20, has_crossbar=False)

    # 6. Red rack slot divider bar 2 (between middle and front lids)
    hline(img, 4, 26, 20, red[0])
    hline(img, 4, 26, 21, red[3])
    hline(img, 4, 10, 21, red[4])
    hline(img, 4, 26, 22, red[1])

    # 7. Front solid oak cask lid with clearly exposed pale crossbar (slot 3)
    draw_oak_lid(img, cx=18, cy=18, clip_y_max=24, has_crossbar=True)

    # 8. Red rack left & right side rails (3/4 top planes)
    for y in range(14, 23):
        pset(img, 1, y, red[0])
        pset(img, 2, y, red[5] if y in (14, 15, 20) else red[4])
        pset(img, 3, y, red[2] if y in (17, 21) else red[3])

        pset(img, 27, y, red[1] if y in (17, 21) else red[3])
        pset(img, 28, y, red[3] if y <= 16 else red[2])
        pset(img, 29, y, red[0])

    # 9. Short red rack front cross-rail and sturdy corner posts/feet
    # Front-left corner post (x=1..4, y=23..29)
    pset(img, 1, 23, red[0])
    pset(img, 2, 23, red[5])
    pset(img, 3, 23, red[4])
    pset(img, 4, 23, red[0])

    pset(img, 1, 24, red[0])
    pset(img, 2, 24, red[5])
    pset(img, 3, 24, red[4])
    pset(img, 4, 24, red[1])

    pset(img, 1, 25, red[0])
    pset(img, 2, 25, red[3])
    pset(img, 3, 25, red[3])
    pset(img, 4, 25, red[1])

    pset(img, 1, 26, red[0])
    pset(img, 2, 26, red[3])
    pset(img, 3, 26, red[1])
    pset(img, 4, 26, red[1])

    pset(img, 1, 27, red[0])
    pset(img, 2, 27, red[2])
    pset(img, 3, 27, red[2])
    pset(img, 4, 27, red[1])

    pset(img, 1, 28, red[0])
    pset(img, 2, 28, red[1])
    pset(img, 3, 28, red[1])
    pset(img, 4, 28, red[0])

    hline(img, 1, 4, 29, red[0])

    # Front-right corner post (x=26..29, y=23..29)
    pset(img, 26, 23, red[0])
    pset(img, 27, 23, red[3])
    pset(img, 28, 23, red[3])
    pset(img, 29, 23, red[0])

    pset(img, 26, 24, red[1])
    pset(img, 27, 24, red[4])
    pset(img, 28, 24, red[3])
    pset(img, 29, 24, red[0])

    pset(img, 26, 25, red[1])
    pset(img, 27, 25, red[2])
    pset(img, 28, 25, red[2])
    pset(img, 29, 25, red[0])

    pset(img, 26, 26, red[1])
    pset(img, 27, 26, red[1])
    pset(img, 28, 26, red[2])
    pset(img, 29, 26, red[0])

    pset(img, 26, 27, red[1])
    pset(img, 27, 27, red[1])
    pset(img, 28, 27, red[1])
    pset(img, 29, 27, red[0])

    pset(img, 26, 28, red[0])
    pset(img, 27, 28, red[1])
    pset(img, 28, 28, red[1])
    pset(img, 29, 28, red[0])

    hline(img, 26, 29, 29, red[0])

    # Low front horizontal cross-rail (x=5..25, y=24..28) cradling the front circular lid
    hline(img, 5, 25, 24, red[0])
    hline(img, 5, 8, 25, red[5])
    hline(img, 9, 18, 25, red[4])
    hline(img, 19, 25, 25, red[3])

    hline(img, 5, 16, 26, red[3])
    hline(img, 8, 10, 26, red[4])
    hline(img, 17, 25, 26, red[2])

    hline(img, 5, 13, 27, red[2])
    hline(img, 14, 25, 27, red[1])

    hline(img, 5, 25, 28, red[0])

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_cask_lid_rack()
    validate_sprite(sprite, (32, 32))
    sprite.save(os.path.join(out_dir, "fa-harbor-cask-lid-rack.png"))


if __name__ == "__main__":
    main()