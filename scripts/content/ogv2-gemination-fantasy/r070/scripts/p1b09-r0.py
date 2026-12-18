import math
import os
from pathlib import Path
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}


def new_layer(w: int = 32, h: int = 32) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vspan(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def outline_4conn(layer: Image.Image, outline_color: tuple[int, int, int, int]) -> Image.Image:
    w, h = layer.size
    out = layer.copy()
    src = layer.load()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                if (
                    (x > 0 and src[x - 1, y][3] == 255)
                    or (x + 1 < w and src[x + 1, y][3] == 255)
                    or (y > 0 and src[x, y - 1][3] == 255)
                    or (y + 1 < h and src[x, y + 1][3] == 255)
                ):
                    dst[x, y] = outline_color
    return out


def stamp(dst: Image.Image, src: Image.Image) -> None:
    dp = dst.load()
    sp = src.load()
    for y in range(dst.height):
        for x in range(dst.width):
            if sp[x, y][3] == 255:
                dp[x, y] = sp[x, y]


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    pix = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def build_comet_cradle_lamp() -> Image.Image:
    canvas = new_layer()
    ink = PAL["ink"]
    brass = PAL["yellow"]
    amber = PAL["orange"]
    cream = PAL["cream"]

    # Soft opaque floor contact shadow
    d_base = ImageDraw.Draw(canvas)
    d_base.ellipse([4, 23, 18, 28], fill=ink[1])
    d_base.polygon([(13, 24), (27, 22), (29, 24), (27, 28), (13, 28)], fill=ink[1])
    d_base.ellipse([6, 24, 17, 27], fill=ink[0])
    d_base.polygon([(14, 25), (26, 23), (27, 25), (25, 27), (14, 27)], fill=ink[0])

    # Stepped tail fin 1 (back/upper tier sweeping backward)
    fin1 = new_layer()
    df1 = ImageDraw.Draw(fin1)
    df1.polygon([(14, 12), (24, 11), (26, 11), (25, 13), (15, 14)], fill=brass[2])
    df1.polygon([(14, 11), (21, 9), (26, 9), (24, 11), (15, 12)], fill=brass[4])
    df1.line([(15, 10), (22, 9)], fill=brass[5])
    df1.line([(16, 12), (24, 11)], fill=brass[3])
    df1.line([(16, 14), (24, 13)], fill=brass[1])
    stamp(canvas, outline_4conn(fin1, brass[0]))

    # Stepped tail fin 2 (middle tier sweeping furthest back)
    fin2 = new_layer()
    df2 = ImageDraw.Draw(fin2)
    df2.polygon([(15, 17), (26, 16), (29, 15), (28, 18), (22, 19), (15, 19)], fill=brass[2])
    df2.polygon([(14, 14), (23, 13), (28, 13), (29, 14), (26, 16), (15, 17)], fill=brass[4])
    df2.line([(16, 14), (25, 13)], fill=brass[5])
    hspan(fin2, 17, 23, 14, brass[5])
    px(fin2, 27, 14, brass[3])
    px(fin2, 28, 14, brass[3])
    df2.line([(16, 17), (26, 16)], fill=brass[3])
    df2.line([(17, 19), (27, 18)], fill=brass[1])
    stamp(canvas, outline_4conn(fin2, brass[0]))

    # Rear curved brass socket behind the amber star
    cradle_back = new_layer()
    dcb = ImageDraw.Draw(cradle_back)
    dcb.polygon([(7, 15), (16, 14), (17, 20), (7, 20)], fill=brass[1])
    dcb.polygon([(6, 15), (9, 12), (15, 12), (17, 14), (15, 16), (8, 16)], fill=brass[3])
    hspan(cradle_back, 9, 14, 12, brass[4])
    hspan(cradle_back, 9, 11, 12, brass[5])
    hspan(cradle_back, 8, 12, 16, brass[2])
    stamp(canvas, outline_4conn(cradle_back, brass[0]))

    # 3D Amber glass star resting directly in the nose
    star = new_layer()
    ds = ImageDraw.Draw(star)
    top_pts = [
        (10, 5),
        (12, 9),
        (17, 10),
        (13, 13),
        (15, 17),
        (10, 15),
        (5, 17),
        (7, 13),
        (3, 10),
        (8, 9),
    ]
    bot_pts = [(x, y + 2) for (x, y) in top_pts]
    ds.polygon(bot_pts, fill=amber[1])
    for i in range(len(top_pts)):
        x0, y0 = top_pts[i]
        x1, y1 = top_pts[(i + 1) % len(top_pts)]
        col = amber[2] if (x0 + x1) < 20 else amber[1]
        ds.polygon([(x0, y0), (x1, y1), (x1, y1 + 2), (x0, y0 + 2)], fill=col)

    # Faceted 3/4 top planes of the glass star
    cx, cy = 10, 11
    ds.polygon([(cx, cy), (8, 9), (10, 5), (12, 9)], fill=amber[4])
    ds.polygon([(cx, cy), (8, 9), (10, 5)], fill=amber[5])
    ds.polygon([(cx, cy), (7, 13), (3, 10), (8, 9)], fill=amber[4])
    ds.polygon([(cx, cy), (3, 10), (8, 9)], fill=amber[5])
    ds.polygon([(cx, cy), (12, 9), (17, 10), (13, 13)], fill=amber[3])
    ds.polygon([(cx, cy), (12, 9), (17, 10)], fill=amber[4])
    ds.polygon([(cx, cy), (10, 15), (5, 17), (7, 13)], fill=amber[3])
    ds.polygon([(cx, cy), (5, 17), (7, 13)], fill=amber[4])
    ds.polygon([(cx, cy), (13, 13), (15, 17), (10, 15)], fill=amber[2])
    ds.polygon([(cx, cy), (13, 13), (15, 17)], fill=amber[3])

    # Crisp star tips, glowing core, and internal glass refraction
    px(star, 10, 5, amber[5])
    px(star, 10, 6, cream[6])
    px(star, 3, 10, amber[5])
    px(star, 4, 10, amber[5])
    px(star, 17, 10, amber[4])
    px(star, 5, 17, amber[4])
    px(star, 5, 18, amber[2])
    px(star, 15, 17, amber[3])
    px(star, 15, 18, amber[1])
    # Warm incandescent heart
    for gx in range(8, 12):
        for gy in range(9, 13):
            px(star, gx, gy, amber[4])
    for gx, gy in [(9, 10), (10, 10), (9, 11), (10, 11), (8, 10), (10, 9)]:
        px(star, gx, gy, amber[5])
    px(star, 9, 10, cream[6])
    px(star, 10, 10, cream[6])
    px(star, 9, 11, brass[5])
    # Refractive lower-right rim catchlight
    px(star, 13, 15, amber[4])
    px(star, 14, 16, amber[4])
    stamp(canvas, outline_4conn(star, amber[0]))

    # Curved front brass cradle nose & hull cupping the star
    cradle_front = new_layer()
    dcf = ImageDraw.Draw(cradle_front)
    dcf.polygon([(6, 20), (10, 19), (14, 18), (17, 15), (18, 16), (18, 24), (13, 25), (8, 25), (6, 23)], fill=brass[2])
    # Curved top plane / lip of the cradle socket
    dcf.polygon([(6, 20), (10, 19), (14, 18), (17, 15), (18, 16), (15, 19), (10, 20), (6, 21)], fill=brass[4])
    # Amber light bounce from star onto cradle rim
    hspan(cradle_front, 9, 12, 19, brass[5])
    px(cradle_front, 13, 18, amber[4])
    px(cradle_front, 8, 20, amber[4])
    # Curved front hull shading and rivets
    dcf.polygon([(6, 21), (11, 20), (11, 24), (7, 24)], fill=brass[3])
    hspan(cradle_front, 7, 9, 21, brass[4])
    hspan(cradle_front, 8, 17, 25, brass[1])
    hspan(cradle_front, 13, 18, 24, brass[1])
    px(cradle_front, 9, 22, brass[5])
    px(cradle_front, 9, 23, brass[1])
    px(cradle_front, 13, 22, brass[5])
    px(cradle_front, 13, 23, brass[1])
    stamp(canvas, outline_4conn(cradle_front, brass[0]))

    # Stepped tail fin 3 (foreground/floor tier sweeping backward along the floor)
    fin3 = new_layer()
    df3 = ImageDraw.Draw(fin3)
    df3.polygon([(14, 22), (25, 21), (27, 21), (26, 24), (21, 25), (14, 25)], fill=brass[2])
    df3.polygon([(14, 20), (22, 19), (27, 20), (25, 22), (14, 22)], fill=brass[4])
    df3.line([(15, 20), (22, 19)], fill=brass[5])
    df3.line([(15, 22), (24, 21)], fill=brass[3])
    hspan(fin3, 15, 25, 25, brass[1])
    px(fin3, 26, 24, brass[1])
    stamp(canvas, outline_4conn(fin3, brass[0]))

    return canvas


def build_rabbit_hat_statue() -> Image.Image:
    canvas = new_layer()
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    marble = PAL["white"]
    stone = PAL["flagstone"]

    # Opaque floor contact shadow under black plinth
    d_base = ImageDraw.Draw(canvas)
    d_base.polygon([(4, 28), (27, 28), (28, 29), (26, 30), (5, 30), (3, 29)], fill=ink[1])
    hspan(canvas, 6, 25, 30, ink[0])
    hspan(canvas, 7, 24, 29, ink[0])

    # Black plinth in 3/4 top-down perspective (visible top plane + molded front face)
    plinth = new_layer()
    dp = ImageDraw.Draw(plinth)
    # Top plane (y=20..23)
    dp.polygon([(8, 20), (23, 20), (24, 23), (7, 23)], fill=kuro[3])
    hspan(plinth, 8, 19, 20, kuro[4])
    vspan(plinth, 7, 21, 23, kuro[4])
    px(plinth, 8, 21, kuro[4])
    hspan(plinth, 7, 19, 23, kuro[4])
    px(plinth, 7, 23, kuro[5])
    px(plinth, 8, 23, kuro[5])
    # Contact shadow of statue on top plane of plinth
    hspan(plinth, 10, 21, 22, kuro[1])
    hspan(plinth, 11, 20, 21, kuro[2])
    # Front architectural face (y=24..28)
    dp.rectangle([7, 24, 15, 26], fill=kuro[2])
    dp.rectangle([16, 24, 24, 26], fill=kuro[1])
    # Recessed front panel with subtle bottom rim highlight
    dp.rectangle([9, 25, 22, 26], fill=kuro[1])
    hspan(plinth, 9, 16, 26, kuro[3])
    hspan(plinth, 17, 21, 26, kuro[2])
    # Molded wider plinth foot (y=27..28)
    hspan(plinth, 6, 16, 27, kuro[3])
    hspan(plinth, 17, 25, 27, kuro[2])
    px(plinth, 6, 27, kuro[4])
    hspan(plinth, 6, 15, 28, kuro[2])
    hspan(plinth, 16, 25, 28, kuro[1])
    stamp(canvas, outline_4conn(plinth, kuro[0]))

    # White marble rabbit statue (body, head, and raised paw pushing up the brim)
    rabbit = new_layer()
    dr = ImageDraw.Draw(rabbit)
    # Seated plump torso & haunch (x=10..20, y=15..22)
    dr.ellipse([11, 15, 20, 22], fill=marble[4])
    dr.ellipse([13, 16, 20, 22], fill=marble[3])
    # Sculpted marble cotton-tail on right
    for tx, ty in [(20, 19), (21, 19), (20, 20), (21, 20), (20, 21)]:
        px(rabbit, tx, ty, marble[3])
    px(rabbit, 20, 19, marble[5])
    # Chest & front seated paw
    dr.polygon([(10, 16), (14, 15), (14, 22), (10, 22)], fill=marble[5])
    hspan(rabbit, 10, 12, 22, marble[4])
    hspan(rabbit, 15, 19, 22, marble[3])
    # Haunch & paw sculpting creases
    px(rabbit, 13, 21, marble[2])
    px(rabbit, 14, 22, marble[1])
    vspan(rabbit, 15, 19, 21, marble[2])
    hspan(rabbit, 16, 18, 17, marble[5])
    hspan(rabbit, 11, 13, 17, marble[6])
    hspan(rabbit, 10, 12, 18, marble[6])

    # Rabbit head & muzzle under the lifted brim (x=9..15, y=11..16)
    dr.ellipse([9, 11, 15, 16], fill=marble[5])
    px(rabbit, 9, 13, marble[6])
    px(rabbit, 9, 14, marble[5])
    px(rabbit, 10, 12, marble[6])
    px(rabbit, 11, 12, marble[6])
    px(rabbit, 12, 12, marble[5])
    # Carved statue eye & cheek shadow
    px(rabbit, 11, 13, marble[0])
    px(rabbit, 12, 13, marble[2])
    hspan(rabbit, 10, 13, 16, marble[3])
    px(rabbit, 14, 15, marble[2])
    # Under-brim shadow across upper head
    hspan(rabbit, 11, 15, 11, marble[2])

    # Raised front marble paw pushing up the underside of the tilted stone brim
    dr.polygon([(15, 16), (15, 13), (17, 13), (18, 14), (17, 16)], fill=marble[4])
    vspan(rabbit, 15, 13, 15, marble[5])
    px(rabbit, 16, 13, marble[6])
    px(rabbit, 17, 14, marble[3])
    px(rabbit, 14, 14, marble[1])
    px(rabbit, 14, 15, marble[2])
    stamp(canvas, outline_4conn(rabbit, marble[0]))

    # Tilted stone top hat pushed up on the left, dipping down to the right
    hat = new_layer()
    dh = ImageDraw.Draw(hat)
    # Tilted stone brim (x=10..26, y=8..15)
    dh.polygon(
        [(10, 8), (13, 7), (25, 12), (26, 14), (24, 15), (17, 13), (12, 10), (10, 9)],
        fill=stone[3],
    )
    # Bright top-left rim of lifted brim
    dh.line([(10, 8), (14, 8)], fill=stone[5])
    dh.line([(10, 9), (15, 10)], fill=stone[4])
    dh.line([(22, 12), (26, 13)], fill=stone[4])
    # Thick shaded underside of stone brim where rabbit pushes up
    dh.line([(11, 10), (17, 12)], fill=stone[1])
    dh.line([(17, 13), (24, 15)], fill=stone[1])
    dh.line([(18, 12), (25, 14)], fill=stone[2])

    # Tilted cylindrical stone crown (axis tilted ~22 deg right)
    dh.polygon([(15, 3), (25, 6), (23, 12), (13, 8)], fill=stone[3])
    # Left lit stone cylinder face
    dh.polygon([(15, 3), (18, 4), (16, 9), (13, 8)], fill=stone[4])
    dh.line([(15, 4), (14, 7)], fill=stone[5])
    # Right shaded stone cylinder face
    dh.polygon([(21, 5), (25, 6), (23, 12), (19, 10)], fill=stone[2])
    dh.polygon([(23, 6), (25, 6), (23, 12), (21, 11)], fill=stone[1])
    # Carved darker stone hatband above brim
    dh.line([(13, 8), (18, 10)], fill=stone[2])
    dh.line([(18, 10), (23, 12)], fill=stone[1])
    dh.line([(13, 7), (17, 9)], fill=stone[2])

    # Prominent 3/4 elliptical top plane of the tilted top hat crown
    dh.polygon(
        [(15, 3), (17, 2), (22, 3), (25, 5), (25, 6), (22, 6), (17, 5), (15, 4)],
        fill=stone[4],
    )
    hspan(hat, 17, 21, 2, stone[5])
    hspan(hat, 15, 19, 3, stone[5])
    hspan(hat, 16, 21, 5, stone[4])
    hspan(hat, 22, 24, 6, stone[3])
    px(hat, 19, 7, stone[2])
    stamp(canvas, outline_4conn(hat, stone[0]))

    # One long white marble ear visible outside the lifted left brim
    ear = new_layer()
    ear_rows = {
        4: (5, 6),
        5: (5, 7),
        6: (5, 7),
        7: (5, 8),
        8: (5, 8),
        9: (6, 8),
        10: (6, 9),
        11: (7, 10),
        12: (8, 10),
    }
    for ey, (x0, x1) in ear_rows.items():
        hspan(ear, x0, x1, ey, marble[4])
        px(ear, x0, ey, marble[6] if ey <= 9 else marble[5])
        if x0 + 1 <= x1:
            px(ear, x0 + 1, ey, marble[5])
    # Sculpted inner ear hollow
    for ix, iy in [(6, 6), (7, 7), (7, 8), (7, 9), (8, 10), (8, 11)]:
        px(ear, ix, iy, marble[2])
    px(ear, 6, 7, marble[3])
    px(ear, 6, 8, marble[3])

    ear_outlined = outline_4conn(ear, marble[0])
    stamp(canvas, ear_outlined)
    # Seamlessly blend ear base into the marble rabbit head
    for bx, by, bcol in [
        (8, 12, marble[5]),
        (9, 11, marble[4]),
        (9, 12, marble[5]),
        (10, 12, marble[6]),
        (10, 11, marble[3]),
        (8, 13, marble[5]),
    ]:
        px(canvas, bx, by, bcol)

    return canvas


def build_sunburst_handbellows() -> Image.Image:
    canvas = new_layer()
    ink = PAL["ink"]
    gold = PAL["yellow"]
    leather = PAL["red"]
    copper = PAL["aka"]

    # Opaque floor contact shadow under round body & copper nozzle
    d_base = ImageDraw.Draw(canvas)
    d_base.ellipse([4, 24, 23, 29], fill=ink[1])
    d_base.polygon([(21, 22), (29, 21), (30, 23), (23, 25)], fill=ink[1])
    d_base.ellipse([6, 25, 21, 28], fill=ink[0])
    hspan(canvas, 22, 28, 23, ink[0])

    # Lower gold plate rim resting on floor beneath leather folds
    bot_plate = new_layer()
    dbp = ImageDraw.Draw(bot_plate)
    dbp.ellipse([6, 21, 21, 26], fill=gold[2])
    hspan(bot_plate, 7, 13, 25, gold[3])
    hspan(bot_plate, 8, 11, 25, gold[4])
    hspan(bot_plate, 9, 14, 26, gold[3])
    hspan(bot_plate, 15, 20, 25, gold[1])
    hspan(bot_plate, 15, 19, 26, gold[1])
    stamp(canvas, outline_4conn(bot_plate, gold[0]))

    # Red leather accordion folds across the front face
    folds = new_layer()
    for x in range(5, 22):
        if x in (5, 6, 20, 21):
            c = 0
        elif x in (7, 8, 9, 17, 18, 19):
            c = 1
        else:
            c = 2
        # Top seal under upper gold plate
        vspan(folds, x, 13, 14 + c, leather[2])

        # 3 distinct curved accordion pleats with scalloped side notches
        y_base = 15 + c
        is_edge = x in (5, 21)

        # Pleat 1 (upper fold)
        col_top1 = leather[5] if 8 <= x <= 11 else (leather[4] if x <= 14 else (leather[3] if x <= 18 else leather[2]))
        col_mid1 = leather[3] if x <= 13 else (leather[2] if x <= 18 else leather[1])
        px(folds, x, y_base, col_top1)
        px(folds, x, y_base + 1, col_mid1)
        if not is_edge:
            px(folds, x, y_base + 2, leather[1] if x <= 18 else leather[0])

        # Pleat 2 (middle fold)
        col_top2 = leather[5] if 8 <= x <= 10 else (leather[4] if x <= 13 else (leather[3] if x <= 17 else leather[2]))
        col_mid2 = leather[3] if x <= 12 else (leather[2] if x <= 18 else leather[1])
        px(folds, x, y_base + 3, col_top2)
        px(folds, x, y_base + 4, col_mid2)
        if not is_edge and x <= 20:
            px(folds, x, y_base + 5, leather[1] if x <= 17 else leather[0])

        # Pleat 3 (lower fold tapering toward right hinge)
        if x <= 20:
            col_top3 = leather[4] if x <= 12 else (leather[3] if x <= 16 else leather[2])
            col_mid3 = leather[3] if x <= 10 else (leather[2] if x <= 16 else leather[1])
            px(folds, x, y_base + 6, col_top3)
            if 6 <= x <= 19:
                px(folds, x, y_base + 7, col_mid3)

    stamp(canvas, outline_4conn(folds, leather[0]))

    # Short copper nozzle emerging on the right
    nozzle = new_layer()
    # Flared copper mounting collar (x=21..23, y=16..21)
    for nx in range(21, 24):
        px(nozzle, nx, 16, copper[6])
        px(nozzle, nx, 17, copper[5])
        px(nozzle, nx, 18, copper[4])
        px(nozzle, nx, 19, copper[3])
        px(nozzle, nx, 20, copper[2])
        px(nozzle, nx, 21, copper[1])
    px(nozzle, 22, 16, copper[7])
    # Short tapered copper spout (x=24..29, y=17..21)
    for nx in range(24, 27):
        px(nozzle, nx, 17, copper[6])
        px(nozzle, nx, 18, copper[5])
        px(nozzle, nx, 19, copper[4])
        px(nozzle, nx, 20, copper[3])
        px(nozzle, nx, 21, copper[2])
    px(nozzle, 25, 17, copper[7])
    for nx in range(27, 30):
        px(nozzle, nx, 18, copper[6] if nx < 29 else copper[5])
        px(nozzle, nx, 19, copper[4])
        px(nozzle, nx, 20, copper[3])
        px(nozzle, nx, 21, copper[2])
    # Dark nozzle bore opening at tip
    px(nozzle, 29, 19, copper[1])
    px(nozzle, 29, 20, copper[0])
    stamp(canvas, outline_4conn(nozzle, copper[0]))

    # Round gold upper plate with 5 blunt sun rays in 3/4 top-down perspective
    top_plate = new_layer()
    dtp = ImageDraw.Draw(top_plate)

    # 3D front rim thickness of circular upper plate
    dtp.ellipse([6, 8, 21, 16], fill=gold[2])
    dtp.pieslice([6, 8, 21, 16], start=130, end=260, fill=gold[3])
    for rx in range(18, 22):
        for ry in range(12, 16):
            if top_plate.getpixel((rx, ry))[3] == 255:
                px(top_plate, rx, ry, gold[1])

    # Circular upper gold top plane
    dtp.ellipse([6, 7, 21, 15], fill=gold[4])
    # Top-left highlight crescent & right edge falloff on disc
    for y in range(7, 15):
        for x in range(6, 22):
            if top_plate.getpixel((x, y)) == gold[4]:
                if x + y <= 22 and y <= 12:
                    px(top_plate, x, y, gold[5])
                elif x >= 19 and y >= 10:
                    px(top_plate, x, y, gold[3])

    # Five blunt sun rays around the upper plate (each with flat top + 1px 3D edge)
    # Ray 1: Front-left blunt ray
    hspan(top_plate, 2, 5, 13, gold[5])
    hspan(top_plate, 2, 5, 14, gold[4])
    hspan(top_plate, 4, 6, 12, gold[5])
    hspan(top_plate, 3, 5, 15, gold[4])
    px(top_plate, 2, 15, gold[2])
    hspan(top_plate, 3, 5, 16, gold[2])

    # Ray 2: Upper-left blunt ray
    hspan(top_plate, 3, 4, 6, gold[5])
    hspan(top_plate, 2, 6, 7, gold[5])
    hspan(top_plate, 2, 6, 8, gold[4])
    hspan(top_plate, 4, 6, 9, gold[4])
    px(top_plate, 2, 9, gold[2])
    px(top_plate, 3, 9, gold[2])
    px(top_plate, 4, 10, gold[2])
    px(top_plate, 5, 10, gold[3])

    # Ray 3: Top-center blunt ray
    for ry in range(4, 7):
        x0 = 11 if ry < 6 else 10
        x1 = 14 if ry < 6 else 15
        for rx in range(x0, x1 + 1):
            px(top_plate, rx, ry, gold[5] if rx <= 12 else gold[4])
    px(top_plate, 15, 5, gold[2])

    # Ray 4: Upper-right blunt ray
    hspan(top_plate, 20, 21, 4, gold[4])
    hspan(top_plate, 19, 22, 5, gold[4])
    hspan(top_plate, 18, 22, 6, gold[3])
    hspan(top_plate, 17, 20, 7, gold[4])
    px(top_plate, 21, 7, gold[2])
    px(top_plate, 22, 7, gold[2])

    # Ray 5: Right-side blunt ray (cleanly above the copper nozzle)
    hspan(top_plate, 21, 25, 10, gold[4])
    hspan(top_plate, 21, 25, 11, gold[3])
    hspan(top_plate, 21, 23, 12, gold[3])
    hspan(top_plate, 24, 25, 12, gold[2])
    hspan(top_plate, 21, 23, 13, gold[1])

    # Embossed sun medallion & rivets on center of upper gold plate
    dtp.ellipse([10, 9, 17, 13], fill=gold[3])
    hspan(top_plate, 11, 16, 10, gold[4])
    hspan(top_plate, 11, 16, 11, gold[4])
    hspan(top_plate, 12, 15, 12, gold[4])
    px(top_plate, 11, 10, gold[5])
    px(top_plate, 12, 10, gold[5])
    px(top_plate, 13, 10, gold[5])
    px(top_plate, 12, 11, gold[5])
    hspan(top_plate, 13, 16, 13, gold[2])
    px(top_plate, 17, 11, gold[2])
    px(top_plate, 17, 12, gold[2])
    for rvx, rvy in [(8, 11), (13, 8), (19, 11), (13, 14)]:
        px(top_plate, rvx, rvy, gold[5])

    stamp(canvas, outline_4conn(top_plate, gold[0]))

    return canvas


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-comet-cradle-lamp": build_comet_cradle_lamp(),
        "fa-rabbit-hat-statue": build_rabbit_hat_statue(),
        "fa-sunburst-handbellows": build_sunburst_handbellows(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()