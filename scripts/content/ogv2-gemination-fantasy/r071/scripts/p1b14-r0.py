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
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for colors in PAL.values() for c in colors
}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def put_row(img: Image.Image, x0: int, y: int, colors: list[tuple[int, int, int, int]]) -> None:
    for i, c in enumerate(colors):
        put_px(img, x0 + i, y, c)


def apply_outline(layer: Image.Image, outline_color: tuple[int, int, int, int]) -> Image.Image:
    w, h = layer.size
    src = layer.load()
    out = layer.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] == 255:
                        dst[x, y] = outline_color
                        break
    return out


def composite(dst: Image.Image, src: Image.Image) -> None:
    dst.alpha_composite(src)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_snow_bent_bracken() -> Image.Image:
    w, h = 32, 16
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(canvas)

    fw = PAL["floorwood"]
    sw = PAL["coolwhite"]
    snow_hi = PAL["white"][6]
    soil0 = PAL["soil"][0]
    ink0 = PAL["ink"][0]

    # Soft ground contact shadow under bent fronds and arch
    cdraw.polygon([(2, 13), (9, 11), (22, 11), (29, 12), (25, 14), (16, 15), (6, 14)], fill=soil0)
    cdraw.polygon([(8, 12), (22, 12), (20, 14), (10, 14)], fill=ink0)

    # Compressed underside bronze bracken stems beneath the snow load
    under = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    udraw = ImageDraw.Draw(under)
    udraw.rectangle([9, 8, 22, 11], fill=fw[1])
    for sx in (10, 13, 18, 21):
        put_px(under, sx, 10, fw[2])
        put_px(under, sx, 11, fw[2])
    composite(canvas, apply_outline(under, fw[0]))

    # 1) Left broad triangular bronze frond tip (serrated fern pinnae)
    left_frond = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    put_row(left_frond, 8, 6, [fw[4], fw[4], fw[3]])
    put_row(left_frond, 6, 7, [fw[4], fw[4], fw[3], fw[3], fw[3], fw[2]])
    put_row(left_frond, 5, 8, [fw[3], fw[4], fw[3], fw[3], fw[4], fw[4], fw[2]])
    put_row(left_frond, 4, 9, [fw[4], fw[4], fw[3], fw[4], fw[5], fw[3], fw[2], fw[1]])
    put_row(left_frond, 3, 10, [fw[4], fw[4], fw[4], fw[5], fw[3], fw[2], fw[2], fw[1], fw[1]])
    put_row(left_frond, 2, 11, [fw[4], fw[4], fw[2], fw[2]])
    put_row(left_frond, 7, 11, [fw[2], fw[1]])
    put_px(left_frond, 10, 11, fw[1])
    put_row(left_frond, 4, 12, [fw[2], fw[1]])
    put_px(left_frond, 7, 12, fw[1])
    composite(canvas, apply_outline(left_frond, fw[0]))

    # 2) Right broad triangular bronze frond tip
    right_frond = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    put_row(right_frond, 21, 6, [fw[3], fw[4], fw[4]])
    put_row(right_frond, 20, 7, [fw[2], fw[3], fw[3], fw[3], fw[3], fw[4], fw[3]])
    put_row(right_frond, 20, 8, [fw[2], fw[3], fw[4], fw[4], fw[4], fw[3], fw[3], fw[4], fw[3]])
    put_row(right_frond, 20, 9, [fw[1], fw[2], fw[2], fw[2], fw[3], fw[3], fw[4], fw[3], fw[3], fw[4]])
    put_row(right_frond, 21, 10, [fw[1], fw[1]])
    put_row(right_frond, 24, 10, [fw[2], fw[1]])
    put_row(right_frond, 27, 10, [fw[2], fw[1]])
    put_px(right_frond, 25, 11, fw[1])
    put_px(right_frond, 27, 11, fw[1])
    composite(canvas, apply_outline(right_frond, fw[0]))

    # 3) Center-front drooping broad triangular bronze frond tip
    front_frond = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    put_row(front_frond, 11, 9, [fw[3], fw[3], fw[1], fw[1], fw[1], fw[1], fw[1], fw[2], fw[2]])
    put_row(front_frond, 11, 10, [fw[4], fw[3], fw[4], fw[4], fw[4], fw[3], fw[2], fw[2], fw[1]])
    put_row(front_frond, 13, 11, [fw[3], fw[3], fw[5], fw[2], fw[2]])
    put_row(front_frond, 12, 12, [fw[4], fw[4], fw[3], fw[4], fw[2], fw[2], fw[1]])
    put_row(front_frond, 14, 13, [fw[3], fw[4], fw[2]])
    put_px(front_frond, 15, 14, fw[4])
    composite(canvas, apply_outline(front_frond, fw[0]))

    # Single heavy white snow cap in 3/4 view (bright top plane + shaded drooping lip)
    snow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(snow)
    sdraw.polygon(
        [(11, 2), (18, 2), (22, 3), (24, 5), (24, 7), (7, 7), (6, 5), (8, 3)],
        fill=sw[4],
    )
    # Top-left lit snow dome
    sdraw.polygon([(9, 2), (17, 2), (18, 4), (15, 5), (7, 5), (8, 3)], fill=sw[5])
    put_row(snow, 10, 2, [snow_hi, snow_hi, snow_hi, snow_hi, snow_hi])
    put_row(snow, 8, 3, [snow_hi, snow_hi, snow_hi, snow_hi, snow_hi, snow_hi, snow_hi])
    put_row(snow, 7, 4, [snow_hi, snow_hi, snow_hi, snow_hi, sw[5], sw[5]])

    # Right slope shading on top plane
    for y_pos, xs in ((3, range(19, 22)), (4, range(19, 24)), (5, range(19, 25))):
        for x_pos in xs:
            put_px(snow, x_pos, y_pos, sw[3])

    # Thick 3D front face & scalloped overhanging snow lobes pressing on the 3 fronds
    put_row(snow, 6, 6, [sw[4]] * 8 + [sw[3]] * 6 + [sw[2]] * 5)
    put_row(snow, 6, 7, [sw[3]] * 5 + [sw[2]] * 9 + [sw[1]] * 5)
    # Left overhang lobe
    put_row(snow, 7, 8, [sw[2], sw[2], sw[1]])
    # Central sagging lobe over front frond
    put_row(snow, 12, 8, [sw[2], sw[2], sw[2], sw[1], sw[1], sw[1], sw[1]])
    put_row(snow, 14, 9, [sw[1], sw[1], sw[1]])
    # Right overhang lobe
    put_row(snow, 21, 8, [sw[1], sw[1], sw[1]])

    composite(canvas, apply_outline(snow, sw[0]))
    return canvas


def draw_pendant_mulberry(canvas: Image.Image, x0: int, y0: int) -> None:
    f = PAL["foliage"]
    p0 = PAL["ink"][0]
    p1 = PAL["rooftile"][1]
    p2 = PAL["pink"][1]
    p3 = PAL["pink"][2]
    p4 = PAL["pink"][3]

    # Pedicel stem & calyx attaching beneath crown
    put_px(canvas, x0 + 2, y0 - 1, f[2])
    put_row(canvas, x0 + 1, y0, [p0, f[3], p0])
    # Bumpy oblong drupelet cluster
    put_row(canvas, x0, y0 + 1, [p0, p3, p4, p2, p0])
    put_row(canvas, x0, y0 + 2, [p0, p4, p2, p3, p0])
    put_row(canvas, x0, y0 + 3, [p0, p3, p3, p1, p0])
    put_row(canvas, x0, y0 + 4, [p0, p2, p1, p1, p0])
    put_row(canvas, x0 + 1, y0 + 5, [p0, p0, p0])


def draw_wild_mulberry_sapling() -> Image.Image:
    w, h = 32, 48
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(canvas)

    wd = PAL["wood"]
    fl = PAL["foliage"]
    soil0 = PAL["soil"][0]
    ink0 = PAL["ink"][0]

    # Soft ground contact shadow beneath root flare
    cdraw.polygon([(7, 44), (11, 43), (20, 43), (24, 44), (22, 46), (9, 46)], fill=soil0)
    cdraw.rectangle([10, 44, 20, 45], fill=ink0)

    # Squat forked trunk + low sideways branch projecting right
    trunk = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Flared roots
    put_row(trunk, 11, 43, [wd[4], wd[4], wd[3], wd[3], wd[2], wd[2], wd[1], wd[1], wd[1]])
    put_row(trunk, 9, 44, [wd[4], wd[4], wd[3]])
    put_row(trunk, 14, 44, [wd[3], wd[2], wd[2]])
    put_row(trunk, 18, 44, [wd[2], wd[1], wd[1]])

    # Squat main trunk (y=33..42)
    for y in range(33, 43):
        row = [wd[5], wd[4], wd[3], wd[3], wd[2], wd[1]]
        if y in (35, 39):
            row[2] = wd[4]
            row[3] = wd[2]
        if y in (37, 41):
            row[1] = wd[3]
            row[4] = wd[1]
        put_row(trunk, 12, y, row)

    # Fork crotch (y=31..32)
    put_row(trunk, 11, 32, [wd[5], wd[4], wd[3], wd[2], wd[2], wd[3], wd[2], wd[1]])
    put_row(trunk, 10, 31, [wd[5], wd[4], wd[3], wd[2]])
    put_row(trunk, 16, 31, [wd[3], wd[2], wd[1], wd[1]])

    # Left forked limb angling up-left (leaves clean space on both sides for berries)
    put_row(trunk, 9, 30, [wd[5], wd[4], wd[2]])
    put_row(trunk, 8, 29, [wd[5], wd[4], wd[2]])
    for y in range(22, 29):
        sh = wd[1] if y < 25 else wd[2]
        hi = wd[3] if y < 24 else wd[5]
        put_row(trunk, 8, y, [hi, wd[3], sh])

    # Right forked limb angling up-right
    put_row(trunk, 18, 30, [wd[3], wd[2], wd[1]])
    put_row(trunk, 19, 29, [wd[3], wd[2], wd[1]])
    for y in range(24, 29):
        hi = wd[2] if y < 26 else wd[4]
        put_row(trunk, 20, y, [hi, wd[2], wd[1]])

    # Low branch projecting sideways to the right (y=35..38)
    put_row(trunk, 18, 36, [wd[4], wd[4], wd[3], wd[3]])
    put_row(trunk, 18, 37, [wd[2], wd[2], wd[1], wd[1]])
    put_row(trunk, 21, 35, [wd[4], wd[4], wd[4], wd[3], wd[3]])
    put_row(trunk, 21, 36, [wd[2], wd[2], wd[1], wd[1], wd[1]])
    put_row(trunk, 25, 36, [wd[3], wd[3], wd[2]])

    composite(canvas, apply_outline(trunk, wd[0]))

    # Small terminal broad leaf pair at tip of sideways branch
    side_leaves = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    put_row(side_leaves, 27, 34, [fl[5], fl[5], fl[4]])
    put_row(side_leaves, 27, 35, [fl[4], fl[3], fl[3]])
    put_row(side_leaves, 26, 37, [fl[4], fl[3], fl[2]])
    put_row(side_leaves, 27, 38, [fl[2], fl[1]])
    composite(canvas, apply_outline(side_leaves, fl[0]))

    # Stepped Crown Tier 3 (lowest step, right side: x=16..29, y=14..24)
    tier3 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    t3d = ImageDraw.Draw(tier3)
    t3d.polygon([(17, 14), (27, 14), (29, 17), (29, 22), (17, 22)], fill=fl[3])
    # 3/4 sunlit top plane of tier 3
    t3d.polygon([(17, 14), (27, 14), (28, 17), (17, 17)], fill=fl[4])
    put_row(tier3, 18, 14, [fl[5], fl[6], fl[6], fl[5], fl[5], fl[5]])
    put_row(tier3, 18, 15, [fl[5], fl[5], fl[6], fl[5], fl[5], fl[4], fl[4]])
    put_row(tier3, 19, 16, [fl[5], fl[5], fl[4], fl[4], fl[4]])
    # Broad front mulberry leaf lobes along bottom/right of tier 3
    for y in range(18, 23):
        put_px(tier3, 28, y, fl[2])
        put_px(tier3, 29, y, fl[1])
    put_row(tier3, 17, 22, [fl[3], fl[2], fl[2], fl[1], fl[3], fl[3], fl[2], fl[1], fl[2], fl[2], fl[1], fl[1]])
    put_row(tier3, 18, 23, [fl[2], fl[1]])
    put_row(tier3, 22, 23, [fl[3], fl[2], fl[1]])
    put_row(tier3, 26, 23, [fl[2], fl[1], fl[1]])
    put_row(tier3, 23, 24, [fl[2], fl[1]])
    put_px(tier3, 27, 24, fl[1])
    # Leaf midrib accents
    put_px(tier3, 23, 19, fl[4])
    put_px(tier3, 23, 20, fl[4])
    put_px(tier3, 27, 19, fl[3])
    composite(canvas, apply_outline(tier3, fl[0]))

    # Stepped Crown Tier 2 (middle step, left side: x=2..16, y=10..22)
    tier2 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    t2d = ImageDraw.Draw(tier2)
    t2d.polygon([(4, 10), (15, 10), (16, 14), (15, 20), (2, 20), (2, 13)], fill=fl[3])
    # 3/4 sunlit top plane of tier 2
    t2d.polygon([(4, 10), (14, 10), (15, 14), (3, 14), (2, 12)], fill=fl[5])
    put_row(tier2, 4, 10, [fl[6], fl[6], fl[6], fl[5], fl[5]])
    put_row(tier2, 3, 11, [fl[6], fl[6], fl[6], fl[6], fl[5], fl[5]])
    put_row(tier2, 3, 12, [fl[6], fl[6], fl[5], fl[5], fl[5]])
    # Broad ovate mulberry leaf blades on front face
    put_row(tier2, 2, 15, [fl[5], fl[4], fl[4], fl[3], fl[4], fl[5], fl[4], fl[3], fl[3], fl[4], fl[3], fl[2], fl[2]])
    put_row(tier2, 2, 16, [fl[4], fl[4], fl[3], fl[2], fl[4], fl[4], fl[4], fl[3], fl[2], fl[3], fl[3], fl[2], fl[1]])
    put_row(tier2, 2, 17, [fl[4], fl[3], fl[3], fl[2], fl[3], fl[4], fl[3], fl[2], fl[2], fl[3], fl[2], fl[2], fl[1]])
    put_row(tier2, 2, 18, [fl[3], fl[3], fl[2], fl[1], fl[3], fl[3], fl[3], fl[2], fl[1], fl[2], fl[2], fl[1], fl[1]])
    put_row(tier2, 2, 19, [fl[3], fl[2], fl[2], fl[1], fl[2], fl[3], fl[2], fl[2], fl[1], fl[2], fl[1], fl[1]])
    put_row(tier2, 2, 20, [fl[2], fl[2], fl[1]])
    put_row(tier2, 6, 20, [fl[2], fl[3], fl[2], fl[1]])
    put_row(tier2, 11, 20, [fl[2], fl[2], fl[1], fl[1]])
    put_row(tier2, 3, 21, [fl[2], fl[1]])
    put_row(tier2, 7, 21, [fl[2], fl[2], fl[1]])
    put_row(tier2, 12, 21, [fl[1], fl[1]])
    put_px(tier2, 8, 22, fl[1])
    composite(canvas, apply_outline(tier2, fl[0]))

    # Cast shadow under highest crown step onto tiers 2 & 3
    for sx in range(6, 16):
        put_px(canvas, sx, 14, fl[1])
    for sx in range(17, 23):
        put_px(canvas, sx, 14, fl[1])

    # Stepped Crown Tier 1 (highest crown step: x=7..21, y=2..13)
    tier1 = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    t1d = ImageDraw.Draw(tier1)
    t1d.polygon([(10, 2), (18, 2), (21, 5), (21, 11), (7, 11), (7, 5)], fill=fl[4])
    # Sunlit 3/4 top plane of tier 1
    t1d.polygon([(10, 2), (18, 2), (20, 6), (8, 6), (7, 4)], fill=fl[5])
    put_row(tier1, 10, 2, [fl[6], fl[6], fl[6], fl[6], fl[5]])
    put_row(tier1, 8, 3, [fl[6], fl[6], fl[6], fl[6], fl[6], fl[6], fl[5], fl[5]])
    put_row(tier1, 8, 4, [fl[6], fl[6], fl[6], fl[6], fl[5], fl[5], fl[5]])
    put_row(tier1, 8, 5, [fl[6], fl[5], fl[5], fl[5]])
    # Right shade on tier 1 top
    for y in range(4, 8):
        put_px(tier1, 20, y, fl[3])
        put_px(tier1, 21, y, fl[2])
    # Three broad overlapping front mulberry leaves on tier 1
    put_row(tier1, 7, 8, [fl[5], fl[5], fl[4], fl[3], fl[2], fl[4], fl[5], fl[4], fl[3], fl[2], fl[4], fl[3], fl[2], fl[1]])
    put_row(tier1, 7, 9, [fl[4], fl[4], fl[4], fl[3], fl[2], fl[4], fl[4], fl[4], fl[3], fl[1], fl[3], fl[3], fl[2], fl[1]])
    put_row(tier1, 7, 10, [fl[4], fl[3], fl[3], fl[2], fl[1], fl[3], fl[4], fl[3], fl[2], fl[1], fl[3], fl[2], fl[1], fl[1]])
    put_row(tier1, 8, 11, [fl[3], fl[3], fl[2]])
    put_row(tier1, 12, 11, [fl[3], fl[3], fl[2], fl[2]])
    put_row(tier1, 17, 11, [fl[2], fl[2], fl[1], fl[1]])
    put_row(tier1, 9, 12, [fl[2], fl[1]])
    put_row(tier1, 13, 12, [fl[3], fl[2], fl[1]])
    put_row(tier1, 18, 12, [fl[2], fl[1]])
    put_px(tier1, 14, 13, fl[1])
    composite(canvas, apply_outline(tier1, fl[0]))

    # Three pendant purple mulberry fruits hanging beneath the stepped crown
    draw_pendant_mulberry(canvas, 1, 23)
    draw_pendant_mulberry(canvas, 13, 22)
    draw_pendant_mulberry(canvas, 25, 25)

    return canvas


def draw_cupped_orange_fungi() -> Image.Image:
    w, h = 32, 16
    canvas = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    s_out = PAL["darkwood"][0]
    sl = PAL["soil"]
    og = PAL["orange"]
    r0 = PAL["maple"][1]
    rd = PAL["red"]

    # Dark soil bed sitting directly under and around the three cup fungi
    soil = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(soil)
    sdraw.polygon(
        [(9, 7), (22, 7), (27, 8), (29, 10), (29, 12), (27, 13), (23, 14), (8, 14), (4, 13), (2, 12), (2, 10), (5, 8)],
        fill=sl[1],
    )
    # 3/4 top soil plane & organic humus clods
    sdraw.polygon([(9, 7), (22, 7), (27, 9), (25, 11), (5, 11), (3, 9)], fill=sl[2])
    for cx, cy in ((4, 9), (5, 9), (10, 8), (21, 8), (26, 9), (9, 12)):
        put_px(soil, cx, cy, sl[3])
    for cx, cy in ((2, 11), (3, 12), (7, 13), (24, 13), (27, 12), (28, 11), (29, 11)):
        put_px(soil, cx, cy, sl[0])
    for cx in range(8, 24):
        put_px(soil, cx, 14, sl[0])
    # Contact shadows directly under each cup
    sdraw.rectangle([3, 10, 9, 11], fill=sl[0])
    sdraw.rectangle([22, 11, 28, 12], fill=sl[0])
    sdraw.rectangle([11, 12, 20, 13], fill=sl[0])
    for cx in range(13, 19):
        put_px(soil, cx, 13, s_out)
    composite(canvas, apply_outline(soil, s_out))

    # 1) Left medium-small orange cup fungus (3/4 upright bowl)
    left_cup = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    put_row(left_cup, 4, 3, [og[5], og[5], og[4], og[4], og[3]])
    put_row(left_cup, 3, 4, [og[5], r0, rd[1], rd[1], rd[2], rd[2], og[3]])
    put_row(left_cup, 3, 5, [og[4], rd[1], rd[2], rd[3], rd[3], rd[3], og[3]])
    put_row(left_cup, 3, 6, [og[4], og[4], og[5], rd[2], og[4], og[3], og[2]])
    put_row(left_cup, 3, 7, [og[3], og[3], og[3], og[4], og[3], og[2], og[1]])
    put_row(left_cup, 3, 8, [og[3], og[2], og[2], og[2], og[1], og[1], og[1]])
    put_row(left_cup, 4, 9, [og[2], og[1], og[1], og[1], og[1]])
    composite(canvas, apply_outline(left_cup, og[0]))

    # 2) Right medium orange cup fungus
    right_cup = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    put_row(right_cup, 23, 5, [og[5], og[4], og[3], og[4], og[3]])
    put_row(right_cup, 22, 6, [og[5], r0, rd[1], rd[1], rd[2], rd[2], og[3]])
    put_row(right_cup, 22, 7, [og[4], rd[1], rd[2], rd[3], rd[3], rd[3], og[2]])
    put_row(right_cup, 22, 8, [og[4], og[4], og[4], rd[2], og[3], og[3], og[2]])
    put_row(right_cup, 22, 9, [og[3], og[3], og[3], og[3], og[2], og[2], og[1]])
    put_row(right_cup, 22, 10, [og[2], og[2], og[2], og[1], og[1], og[1], og[1]])
    put_row(right_cup, 23, 11, [og[2], og[1], og[1], og[1], og[1]])
    composite(canvas, apply_outline(right_cup, og[0]))

    # 3) Largest central orange cup fungus tipped toward the viewer
    center_cup = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Thick uneven wavy upper rim
    put_row(center_cup, 12, 2, [og[5], og[5], og[5], og[4]])
    put_row(center_cup, 17, 2, [og[4], og[4], og[3]])
    put_row(center_cup, 11, 3, [og[5], og[4], r0, r0, og[4], og[4], rd[1], rd[1], og[3], og[3]])
    # Deep red concave interior framed by thick uneven left/right rims
    put_row(center_cup, 10, 4, [og[5], og[4], r0, r0, rd[1], rd[1], rd[1], rd[2], rd[2], og[3], og[3]])
    put_row(center_cup, 10, 5, [og[5], og[4], r0, rd[1], rd[1], rd[2], rd[2], rd[2], rd[3], og[3], og[3], og[2]])
    put_row(center_cup, 11, 6, [og[4], og[4], rd[1], rd[2], rd[2], rd[3], rd[3], rd[3], rd[3], og[3], og[2]])
    put_row(center_cup, 10, 7, [og[4], og[4], rd[1], rd[2], rd[3], rd[3], rd[3], rd[4], rd[4], rd[3], og[3], og[2]])
    put_row(center_cup, 10, 8, [og[4], og[3], rd[2], rd[2], rd[3], rd[3], rd[4], rd[4], rd[3], og[3], og[2]])
    # Thick uneven front rim + shaded lower exterior wall sitting on soil
    put_row(center_cup, 11, 9, [og[4], og[4], og[4], rd[2], rd[3], og[4], og[3], og[3], og[2], og[2]])
    put_row(center_cup, 11, 10, [og[3], og[3], og[4], og[4], og[3], og[3], og[2], og[2], og[1], og[1]])
    put_row(center_cup, 12, 11, [og[2], og[2], og[2], og[2], og[1], og[1], og[1], og[1]])
    put_row(center_cup, 13, 12, [og[1], og[1], og[1], og[1], og[1], og[1]])
    composite(canvas, apply_outline(center_cup, og[0]))

    return canvas


def main() -> None:
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-bent-bracken", (32, 16), draw_snow_bent_bracken()),
        ("fa-wild-mulberry-sapling", (32, 48), draw_wild_mulberry_sapling()),
        ("fa-cupped-orange-fungi", (32, 16), draw_cupped_orange_fungi()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()