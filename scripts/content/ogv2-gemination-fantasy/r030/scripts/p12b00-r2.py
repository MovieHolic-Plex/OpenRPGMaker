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


def hex_to_rgba(hex_str):
    return (
        int(hex_str[1:3], 16),
        int(hex_str[3:5], 16),
        int(hex_str[5:7], 16),
        255,
    )


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16)): True
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def check_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError("Sprite mode must be RGBA")
    if img.size != (expected_w, expected_h):
        raise ValueError("Sprite size mismatch")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a != 0 and a != 255:
                raise ValueError("Alpha must be binary 0 or 255")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError("Opaque pixel color not in palette")


def draw_dungeon_puzzle_jigsaw():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    oc = RAMPS["yellow"]
    sl = RAMPS["kawara"]
    sh = RAMPS["ink"]

    # Contact shadows beneath both thick stone pieces
    for x in range(2, 10):
        put_px(img, x, 14, sh[0])
    put_px(img, 1, 13, sh[0])
    put_px(img, 9, 11, sh[0])
    put_px(img, 10, 11, sh[0])
    for x in range(11, 14):
        put_px(img, x, 12, sh[0])
    put_px(img, 14, 11, sh[0])

    for x in range(19, 30):
        put_px(img, x, 14, sh[0])
    put_px(img, 18, 13, sh[0])
    put_px(img, 30, 13, sh[0])

    # Left piece: thick ochre stone slab with protruding round tab
    for x in range(2, 9):
        put_px(img, x, 1, oc[0])
        put_px(img, x, 13, oc[0])
    for y in range(2, 13):
        put_px(img, 1, y, oc[0])
    put_px(img, 9, 2, oc[0])
    for y in range(11, 13):
        put_px(img, 9, y, oc[0])

    # Ochre main slab top plane
    for x in range(2, 9):
        put_px(img, x, 2, oc[5])
    for y in range(3, 7):
        for x in range(2, 9):
            if x == 2 and y <= 5:
                put_px(img, x, y, oc[5])
            elif x + y <= 10:
                put_px(img, x, y, oc[4])
            else:
                put_px(img, x, y, oc[3])
    put_px(img, 5, 4, oc[3])
    put_px(img, 6, 4, oc[3])
    put_px(img, 4, 5, oc[4])

    # Ochre beveled front edge
    for x in range(2, 9):
        put_px(img, x, 7, oc[5] if x <= 5 else oc[4])
        put_px(img, x, 8, oc[3] if x <= 6 else oc[2])

    # Ochre vertical front face
    for y in range(9, 13):
        for x in range(2, 9):
            put_px(img, x, y, oc[2] if x <= 5 else oc[1])
    put_px(img, 5, 10, oc[1])
    put_px(img, 5, 11, oc[0])
    put_px(img, 5, 12, oc[0])
    put_px(img, 6, 10, oc[3])
    put_px(img, 3, 11, oc[1])

    # Narrow pinched neck of ochre tab at x 9..10
    for x in (9, 10):
        put_px(img, x, 3, oc[0])
        put_px(img, x, 4, oc[4])
        put_px(img, x, 5, oc[4] if x == 9 else oc[3])
        put_px(img, x, 6, oc[3] if x == 9 else oc[2])
        for y in range(7, 10):
            put_px(img, x, y, oc[1])
        put_px(img, x, 10, oc[0])

    # Round bulb of ochre tab at x 11..14 with outline at x 15
    for x in range(11, 14):
        put_px(img, x, 2, oc[0])
        put_px(img, x, 3, oc[5] if x <= 12 else oc[4])
        put_px(img, x, 4, oc[4])
        put_px(img, x, 5, oc[4] if x <= 12 else oc[3])
        put_px(img, x, 6, oc[4] if x == 11 else oc[3])
        put_px(img, x, 7, oc[3] if x <= 12 else oc[2])
        for y in range(8, 11):
            put_px(img, x, y, oc[2] if x <= 12 else oc[1])
        put_px(img, x, 11, oc[0])

    put_px(img, 14, 3, oc[0])
    put_px(img, 14, 4, oc[4])
    put_px(img, 14, 5, oc[3])
    put_px(img, 14, 6, oc[2])
    for y in range(7, 10):
        put_px(img, 14, y, oc[1])
    put_px(img, 14, 10, oc[0])
    for y in range(4, 10):
        put_px(img, 15, y, oc[0])

    # Right piece: thick slate stone slab with matching hollow cutout
    for x in range(19, 30):
        put_px(img, x, 1, sl[0])
        put_px(img, x, 13, sl[0])
    for y in range(2, 13):
        put_px(img, 30, y, sl[0])

    # Right solid top plane of slate slab
    for x in range(25, 30):
        put_px(img, x, 2, sl[7] if x <= 27 else sl[6])
    for y in range(3, 8):
        for x in range(25, 30):
            if x == 25 and 4 <= y <= 6:
                put_px(img, x, y, sl[7])
            elif x + y <= 31:
                put_px(img, x, y, sl[6])
            else:
                put_px(img, x, y, sl[5])
    put_px(img, 27, 4, sl[5])
    put_px(img, 28, 6, sl[4])

    # Upper prong and circular hollow recess with inner wall and floor gap
    put_px(img, 18, 2, sl[0])
    put_px(img, 18, 3, sl[0])
    put_px(img, 18, 4, sl[0])

    for x in range(19, 25):
        put_px(img, x, 2, sl[7] if x <= 21 else sl[6])

    put_px(img, 19, 3, sl[7])
    put_px(img, 20, 3, sl[6])
    put_px(img, 21, 3, sl[1])
    put_px(img, 22, 3, sl[1])
    put_px(img, 23, 3, sl[2])
    put_px(img, 24, 3, sl[6])

    put_px(img, 19, 4, sl[2])
    put_px(img, 20, 4, sl[2])
    put_px(img, 21, 4, sl[0])
    put_px(img, 22, 4, sl[0])
    put_px(img, 23, 4, sl[0])
    put_px(img, 24, 4, sl[0])

    put_px(img, 19, 5, sl[0])
    put_px(img, 20, 5, sl[0])
    put_px(img, 24, 5, sl[0])

    put_px(img, 24, 6, sl[0])

    put_px(img, 19, 7, sl[0])
    put_px(img, 20, 7, sl[0])
    put_px(img, 24, 7, sl[0])

    # Lower prong top face, bevel ridge, and chamfer
    for y in range(8, 13):
        put_px(img, 18, y, sl[0])

    put_px(img, 19, 8, sl[7])
    put_px(img, 20, 8, sl[7])
    put_px(img, 21, 8, sl[0])
    put_px(img, 22, 8, sl[0])
    put_px(img, 23, 8, sl[0])
    for x in range(24, 30):
        put_px(img, x, 8, sl[7] if x <= 26 else sl[6])

    for x in range(19, 30):
        if x <= 23:
            put_px(img, x, 9, sl[6] if x >= 21 else sl[5])
        else:
            put_px(img, x, 9, sl[4] if x <= 27 else sl[3])

    # Slate vertical front face
    for y in range(10, 13):
        for x in range(19, 30):
            put_px(img, x, y, sl[3] if x <= 24 else sl[2])
    put_px(img, 22, 11, sl[1])
    put_px(img, 22, 12, sl[0])
    put_px(img, 23, 11, sl[4])
    put_px(img, 27, 11, sl[1])

    return img


def build_ellipse_masks(cx, cy, hw_by_dy, thickness):
    top_mask = {}
    for dy in range(-5, 6):
        hw = hw_by_dy[abs(dy)]
        y = cy + dy
        for x in range(cx - hw, cx + hw + 1):
            top_mask[(x, y)] = True
    body_mask = {}
    for pt in top_mask:
        body_mask[pt] = True
        x, y = pt
        for t in range(1, thickness + 1):
            body_mask[(x, y + t)] = True
    return top_mask, body_mask


def has_outside_neighbor(pt, mask):
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_fused_shield_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = RAMPS["steel"]
    wd = RAMPS["wood"]
    fw = RAMPS["floorwood"]
    rd = RAMPS["red"]
    yl = RAMPS["yellow"]
    sh = RAMPS["ink"]

    hw_outer = {0: 11, 1: 11, 2: 10, 3: 9, 4: 7, 5: 4}
    hw_face = {0: 8, 1: 8, 2: 7, 3: 5}

    cx2, cy2, t2 = 12, 7, 2
    cx1, cy1, t1 = 19, 5, 3

    top2, body2 = build_ellipse_masks(cx2, cy2, hw_outer, t2)
    top1, body1 = build_ellipse_masks(cx1, cy1, hw_outer, t1)

    # Contact shadows under both shields
    for pt in body2:
        x, y = pt
        if (x, y + 1) not in body2 and y + 1 < 16:
            put_px(img, x, y + 1, sh[0])
    for pt in body1:
        x, y = pt
        if (x, y + 1) not in body1 and (x, y + 1) not in body2 and y + 1 < 16:
            put_px(img, x, y + 1, sh[0])

    # Lower second shield edge peeking out underneath on left and bottom-left
    for pt in body2:
        if pt in top2:
            continue
        x, y = pt
        if has_outside_neighbor(pt, body2):
            put_px(img, x, y, st[0])
        else:
            put_px(img, x, y, st[3] if x <= 9 else st[1])

    for pt in top2:
        x, y = pt
        if has_outside_neighbor(pt, top2):
            put_px(img, x, y, st[0])
        else:
            dy = abs(y - cy2)
            dx = abs(x - cx2)
            if dy in hw_face and dx <= hw_face[dy]:
                if (y - cy2) in (-1, 2):
                    col = wd[2]
                elif x + y <= 16:
                    col = fw[4]
                else:
                    col = fw[3]
                put_px(img, x, y, col)
            else:
                put_px(img, x, y, st[4] if (x - cx2) + (y - cy2) < -5 else st[3])

    put_px(img, 2, 6, st[5])
    put_px(img, 3, 9, st[5])

    # Cast shadow from upper shield onto lower peeking shield
    shadow_band = {}
    for pt in body1:
        x, y = pt
        for ox, oy in ((-1, 0), (-2, 0), (-1, 1), (0, 1)):
            p = (x + ox, y + oy)
            if p in body2 and p not in body1:
                shadow_band[p] = True
    for pt in shadow_band:
        x, y = pt
        cur = img.getpixel((x, y))
        if cur != st[0]:
            dy = abs(y - cy2)
            dx = abs(x - cx2)
            if pt in top2 and dy in hw_face and dx <= hw_face[dy]:
                put_px(img, x, y, wd[1])
            else:
                put_px(img, x, y, st[1])

    # Main large flat round wooden shield on top: 3D front iron-rimmed edge
    for pt in body1:
        if pt in top1:
            continue
        x, y = pt
        if has_outside_neighbor(pt, body1):
            put_px(img, x, y, st[0])
        else:
            if x <= 14:
                col = st[4]
            elif x <= 20:
                col = st[3]
            elif x <= 25:
                col = st[2]
            else:
                col = st[1]
            put_px(img, x, y, col)

    put_px(img, 13, 11, st[5])
    put_px(img, 19, 12, st[5])
    put_px(img, 25, 11, st[4])

    # Main shield top face: steel outline, iron rim, and painted wooden quarters
    for pt in top1:
        x, y = pt
        if has_outside_neighbor(pt, top1):
            put_px(img, x, y, st[0])
            continue

        dy = y - cy1
        dx = x - cx1
        ady = abs(dy)
        adx = abs(dx)

        if ady in hw_face and adx <= hw_face[ady]:
            if dx == 0 or dy == 0:
                col = wd[2]
                if dy == 0 and adx == hw_face[0]:
                    col = wd[5]
            elif dx < 0 and dy < 0:
                if dy == -2 and dx in (-6, -5, -4):
                    col = yl[2]
                elif dx + dy <= -6:
                    col = yl[5]
                else:
                    col = yl[4]
            elif dx > 0 and dy < 0:
                if dy == -2 and dx in (4, 5, 6):
                    col = rd[2]
                elif dy == -3 and dx <= 4:
                    col = rd[4]
                else:
                    col = rd[3]
            elif dx < 0 and dy > 0:
                if dy == 2 and dx in (-6, -5, -4):
                    col = rd[1]
                elif dx <= -5 and dy == 1:
                    col = rd[3]
                else:
                    col = rd[2]
            else:
                if dy == 2 and dx in (4, 5, 6):
                    col = yl[1]
                elif dx + dy <= 5:
                    col = yl[3]
                else:
                    col = yl[2]
            put_px(img, x, y, col)
        else:
            light_score = dx + 2 * dy
            if light_score < -6:
                col = st[5]
            elif light_score < 2:
                col = st[4]
            elif light_score < 9:
                col = st[3]
            else:
                col = st[2]
            put_px(img, x, y, col)

    # Exposed warm wood grain detail along plank edges and iron rim rivets
    put_px(img, 13, 3, fw[4])
    put_px(img, 25, 7, fw[3])

    for rx, ry, rcol in (
        (15, 1, st[6]),
        (23, 1, st[5]),
        (9, 4, st[6]),
        (29, 4, st[4]),
        (9, 7, st[5]),
        (29, 7, st[3]),
        (15, 9, st[5]),
        (23, 9, st[4]),
    ):
        put_px(img, rx, ry, rcol)

    # Central raised iron boss dome with specular highlight and cast shadow
    put_px(img, 21, 6, yl[1])
    put_px(img, 20, 7, yl[1])

    boss_pixels = {
        (18, 3): st[0], (19, 3): st[0], (20, 3): st[0],
        (17, 4): st[0], (18, 4): st[6], (19, 4): st[5], (20, 4): st[3], (21, 4): st[0],
        (17, 5): st[0], (18, 5): st[5], (19, 5): st[3], (20, 5): st[2], (21, 5): st[0],
        (18, 6): st[0], (19, 6): st[1], (20, 6): st[0],
    }
    for pt, bcol in boss_pixels.items():
        put_px(img, pt[0], pt[1], bcol)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Missing output folder argument")
    out_folder = sys.argv[1]
    os.makedirs(out_folder, exist_ok=True)

    sprites = {
        "fa-dungeon-puzzle-jigsaw": draw_dungeon_puzzle_jigsaw(),
        "fa-fused-shield-stack": draw_fused_shield_stack(),
    }

    for sprite_id, img in sprites.items():
        check_sprite(img, 32, 16)
        out_path = os.path.join(out_folder, sprite_id + ".png")
        img.save(out_path, "PNG")


if __name__ == "__main__":
    main()