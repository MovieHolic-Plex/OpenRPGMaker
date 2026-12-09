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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str):
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


ALLOWED_RGB = {
    hex_to_rgb(shade)
    for shades in PALETTE.values()
    for shade in shades
}


def blit_patch(img, x0, y0, rows, cmap):
    w, h = img.size
    for dy, row in enumerate(rows):
        y = y0 + dy
        if not (0 <= y < h):
            continue
        for dx, ch in enumerate(row):
            if ch == "." or ch == " ":
                continue
            x = x0 + dx
            if 0 <= x < w:
                img.putpixel((x, y), cmap[ch])


def draw_wild_foxglove():
    random.seed(1632)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    F = [hex_to_rgba(c) for c in PALETTE["foliage"]]
    M = [hex_to_rgba(c) for c in PALETTE["moss"]]
    P = [hex_to_rgba(c) for c in PALETTE["pink"]]
    MP0 = hex_to_rgba(PALETTE["maple"][0])
    INK0 = hex_to_rgba(PALETTE["ink"][0])
    SOIL0 = hex_to_rgba(PALETTE["soil"][0])

    cmap = {
        "0": F[0],
        "1": F[1],
        "2": F[2],
        "3": F[3],
        "4": F[4],
        "5": F[5],
        "6": F[6],
        "m": M[3],
        "n": M[4],
        "b": M[5],
        "p": P[0],
        "q": P[1],
        "r": P[2],
        "s": P[3],
        "t": P[4],
        "u": P[5],
        "d": MP0,
        "k": INK0,
        "w": SOIL0,
    }

    # 1. Soft opaque contact shadow beneath the broad 3/4 top-down basal rosette
    draw.line([(5, 28), (26, 28)], fill=INK0)
    draw.line([(7, 29), (24, 29)], fill=INK0)
    draw.line([(11, 30), (19, 30)], fill=INK0)
    shadow_soft = [
        (3, 27), (4, 27), (27, 27), (28, 27),
        (3, 28), (4, 28), (27, 28), (28, 28),
        (5, 29), (6, 29), (25, 29), (26, 29),
        (9, 30), (10, 30), (20, 30), (21, 30),
    ]
    for sx, sy in shadow_soft:
        img.putpixel((sx, sy), SOIL0)
    img.putpixel((26, 27), INK0)

    # 2. Back leaves and inner basin of the broad basal leaf cluster (y = 20..23, x = 2..29)
    back_rosette = [
        "...000................000...",
        "..05540..............04430..",
        ".056443200........002345430.",
        ".00044321100000000112343000.",
    ]
    blit_patch(img, 2, 20, back_rosette, cmap)

    # 3. Bowed foxglove stem, small cauline bracts, spine backing, and nodding green tip buds
    stem_rows = [
        # x = 3..26 (24 columns), y = 1..23
        ".............0000000....",  # y=1: outer top outline of bowed stem arch
        "...........05665544300..",  # y=2: lit top plane of bowed stem arch
        "..........0545300004nb0.",  # y=3: upper arch + nodding moss-green bud
        ".........054300....00mn0",  # y=4: stem curve + second tiny apical bud
        "........054200.......00.",  # y=5
        ".......0530401..........",  # y=6: pedicel spine into Bell 2
        ".......0530530..........",  # y=7
        "......05310.............",  # y=8
        "......05301.............",  # y=9
        ".....0530401............",  # y=10: pedicel spine into Bell 3
        ".....0530530............",  # y=11
        "..0005310...............",  # y=12: mid-left stem bract top
        ".05435301...............",  # y=13: mid-left stem bract blade
        "..000530401.............",  # y=14: pedicel spine into Bell 4
        "...05320530.............",  # y=15
        "...05310................",  # y=16
        ".0005301................",  # y=17: lower-left stem bract top
        "0543532043..............",  # y=18: lower-left stem bract blade + Bell 5 pedicel
        ".001432053..............",  # y=19
        "...04310................",  # y=20
        "...04310................",  # y=21
        "...04210................",  # y=22
        "....04210...............",  # y=23: stem rooted into center of basal rosette
    ]
    blit_patch(img, 3, 1, stem_rows, cmap)

    # 4. Front & side overlapping rosette leaves (y = 24..29, x = 2..29)
    #    Clear top planes (foliage 4..6) above turned-down 3/4 front faces (foliage 1..3)
    front_rosette = [
        "0556640000110000001000045330",  # y=24: overlaps cleanly in front of stem base
        "0566430554305564430344044320",  # y=25: broad lit top planes & midrib veins
        "0332105664205564320345022110",  # y=26: wing front bevels + front leaf blades
        ".00000332210344211022100000.",  # y=27: outer wing outlines + front leaf turn-down
        ".....021110.0221110110......",  # y=28: thick front leaf lips showing depth
        "......0000...00000.00.......",  # y=29: bottom outlines over contact shadow
    ]
    blit_patch(img, 2, 24, front_rosette, cmap)

    # 5. Five large pink bells cascading down the right side of the bowed stem,
    #    each with a green calyx, top-left-lit 3/4 top plane, and dark open lip.

    # Bell 5 (lowest, fullest bell right above the broad basal leaf cluster: x=10..20, y=18..24)
    bell_5 = [
        "043pp......",  # y=18: calyx attachment
        "053utpp....",  # y=19: calyx + upper bell dome
        ".0uuuttpp..",  # y=20: bright 3/4 top plane
        ".pttssttup.",  # y=21: rounded tube + lit upper mouth flare
        "..prsrtddsp",  # y=22: shaded belly + deep dark open lip cavity
        "...ppqddqrp",  # y=23: dark open lower lip
        ".....ppppp.",  # y=24: bottom outline above front leaves
    ]
    blit_patch(img, 10, 18, bell_5, cmap)

    # Bell 4 (lower-mid bell: x=10..19, y=14..20)
    bell_4 = [
        "040.......",
        "053ppp....",
        ".0uuttpp..",
        ".pttssutp.",
        "..prstddsp",
        "...ppqdqrp",
        ".....pppp.",
    ]
    blit_patch(img, 10, 14, bell_4, cmap)

    # Bell 3 (middle bell: x=11..20, y=10..16)
    bell_3 = [
        "040.......",
        "053ppp....",
        ".0uuttpp..",
        ".pttsstup.",
        "..prstddrp",
        "...ppqdqrp",
        ".....pppp.",
    ]
    blit_patch(img, 11, 10, bell_3, cmap)

    # Bell 2 (upper-mid bell: x=13..22, y=6..12)
    bell_2 = [
        "040.......",
        "053ppp....",
        ".0uuttpp..",
        ".pttssutp.",
        "..prstddsp",
        "...ppqdqrp",
        ".....pppp.",
    ]
    blit_patch(img, 13, 6, bell_2, cmap)

    # Bell 1 (topmost bell hanging beneath the bowed stem arch: x=15..23, y=3..7)
    bell_1 = [
        "053ppp...",  # y=3: calyx directly under bowed arch
        ".0uutsp..",  # y=4: bright 3/4 top plane
        ".ptstdtp.",  # y=5: pink bell body + upper open mouth
        "..prqdqrp",  # y=6: dark open lip
        "...ppppp.",  # y=7: bottom outline
    ]
    blit_patch(img, 15, 3, bell_1, cmap)

    return img


def validate_sprite(img, expected_size=(32, 32)):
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
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-wild-foxglove": (draw_wild_foxglove(), (32, 32)),
    }

    for sprite_id, (sprite_img, size) in sprites.items():
        validate_sprite(sprite_img, expected_size=size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()