import os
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_row(img: Image.Image, y: int, x_start: int, colors: list[tuple[int, int, int, int] | None]) -> None:
    for i, col in enumerate(colors):
        if col is not None:
            img.putpixel((x_start + i, y), col)


def draw_ointment_slab() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    k = PAL["kuro"]
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    t = PAL["teal"]
    st = PAL["steel"]
    fw = PAL["floorwood"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    sn = PAL["stone"]
    rt = PAL["rooftile"]

    # 1. Opaque soft contact shadow beneath and to the right of the marble slab
    draw.line([(3, 15), (29, 15)], fill=ink[0])
    img.putpixel((2, 15), asp[0])
    img.putpixel((30, 15), asp[0])
    draw.line([(31, 5), (31, 13)], fill=ink[0])
    img.putpixel((31, 4), asp[0])
    img.putpixel((31, 14), asp[0])

    # 2. Black marble slab in strict 3/4 top-down view (top plane y=3..10, front face y=11..14)
    # Outer dark kuro[0] stone outline with subtly chamfered corners
    draw.line([(2, 2), (29, 2)], fill=k[0])
    draw.line([(1, 3), (1, 13)], fill=k[0])
    draw.line([(30, 3), (30, 13)], fill=k[0])
    draw.line([(2, 14), (29, 14)], fill=k[0])

    # Polished black marble top surface
    draw.rectangle([2, 3, 29, 10], fill=k[2])
    # Top-left lit bevels on the marble top plane
    draw.line([(2, 3), (18, 3)], fill=k[4])
    draw.line([(19, 3), (28, 3)], fill=k[3])
    draw.line([(2, 4), (2, 10)], fill=k[4])
    img.putpixel((2, 3), k[5])
    # Subtle darker marble falloff toward bottom-right of top plane
    draw.rectangle([27, 8, 29, 10], fill=k[1])
    draw.line([(23, 10), (29, 10)], fill=k[1])

    # Subtle natural marble veins in exposed top-plane areas
    for vx, vy, vc in [
        (3, 10, k[3]), (4, 9, k[4]), (5, 9, k[3]), (7, 8, k[3]), (8, 7, k[3]),
        (21, 4, k[3]), (22, 4, k[4]), (23, 5, k[3]),
    ]:
        img.putpixel((vx, vy), vc)

    # Front 3/4 bevel ridge (y=11) and vertical marble thickness face (y=12..13)
    draw.line([(2, 11), (13, 11)], fill=k[4])
    draw.line([(14, 11), (24, 11)], fill=k[3])
    draw.line([(25, 11), (29, 11)], fill=k[2])
    img.putpixel((2, 11), k[5])
    img.putpixel((7, 11), k[5])
    img.putpixel((8, 11), k[5])

    draw.rectangle([2, 12, 14, 12], fill=k[2])
    draw.rectangle([15, 12, 29, 12], fill=k[1])
    draw.rectangle([2, 13, 27, 13], fill=k[1])
    draw.line([(28, 13), (29, 13)], fill=k[0])
    # Vein continuing down the front marble face
    img.putpixel((7, 12), k[3])
    img.putpixel((6, 13), k[2])
    img.putpixel((22, 12), k[2])

    # 3. Two small lidded apothecary jars at the top-left edge of the slab
    # Back-right jar (Jar 2, x=7..11, y=0..6): amber glazed pot with dark wood lid
    put_row(img, 0, 8, [wd[0], wd[0], wd[0]])
    put_row(img, 1, 7, [wd[0], wd[6], wd[5], wd[4], wd[0]])
    put_row(img, 2, 7, [wd[0], wd[4], wd[3], wd[2], wd[0]])
    put_row(img, 3, 7, [rt[0], rt[6], rt[5], rt[3], rt[0]])
    put_row(img, 4, 7, [rt[0], rt[5], rt[4], rt[3], rt[0]])
    put_row(img, 5, 7, [rt[0], rt[4], rt[3], rt[2], rt[0]])
    put_row(img, 6, 8, [rt[0], rt[0], rt[0], k[1]])

    # Front-left jar (Jar 1, x=2..6, y=2..8): pale stoneware jar with warm cedar lid
    put_row(img, 2, 3, [cd[0], cd[0], cd[0]])
    put_row(img, 3, 2, [cd[0], cd[6], cd[5], cd[4], cd[0]])
    put_row(img, 4, 2, [cd[0], cd[4], cd[3], cd[2], cd[0]])
    put_row(img, 5, 2, [sn[0], sn[6], sn[5], sn[3], sn[0]])
    put_row(img, 6, 2, [sn[0], sn[6], sn[5], sn[3], sn[0]])
    put_row(img, 7, 2, [sn[0], sn[5], sn[4], sn[2], sn[0], k[1]])
    put_row(img, 8, 3, [sn[0], sn[0], sn[0], k[0]])

    # 4. Thick fan of pale mint-green salve with three broad mixing ridges & single front spill curl
    salve_rows = [
        (4, 14, [t[0], t[0], t[0], t[0], t[0], t[0]]),
        (5, 13, [t[0], t[5], t[5], t[4], t[2], t[5], t[4], t[0]]),
        (6, 12, [t[0], t[5], t[5], t[4], t[2], t[5], t[5], t[4], t[2], t[4], t[0]]),
        (7, 10, [t[0], t[5], t[5], t[4], t[3], t[2], t[5], t[5], t[4], t[2], t[5], t[4], t[0]]),
        (8, 10, [t[0], t[5], t[4], t[3], t[2], t[5], t[5], t[4], t[2], t[5], t[5], t[3], t[0]]),
        (9, 11, [t[0], t[0], t[2], t[5], t[5], t[4], t[2], t[5], t[4], t[3], t[2], t[0]]),
        (10, 13, [t[0], t[5], t[4], t[3], t[0], t[0], t[0], t[0], t[0]]),
        # Single thick curl rolling over the near bevel (y=11) onto the front face (y=12..13)
        (11, 13, [t[0], t[5], t[5], t[4], t[0]]),
        (12, 14, [t[0], t[5], t[4], t[2], t[0], k[0]]),
        (13, 15, [t[0], t[0], t[0], k[0]]),
    ]
    for y, x0, row in salve_rows:
        put_row(img, y, x0, row)

    # Subtle contact shadow from the salve heap onto the right marble surface
    img.putpixel((21, 5), k[1])
    img.putpixel((22, 10), k[0])

    # 5. Flat steel spatula with wooden handle resting beside the salve (x=24..28, y=3..12)
    put_row(img, 3, 25, [st[0], st[0], st[0]])
    put_row(img, 4, 24, [st[0], st[6], st[5], st[4], st[0]])
    put_row(img, 5, 24, [st[0], st[6], st[5], st[3], st[0]])
    put_row(img, 6, 24, [st[0], st[5], st[4], st[3], st[0]])
    put_row(img, 7, 24, [st[0], st[0], st[3], st[0], st[0]])
    put_row(img, 8, 25, [fw[0], fw[5], fw[0], k[1]])
    put_row(img, 9, 25, [fw[0], fw[4], fw[0], k[1]])
    put_row(img, 10, 25, [fw[0], fw[4], fw[0], k[0]])
    put_row(img, 11, 25, [fw[0], fw[3], fw[0], k[1]])
    put_row(img, 12, 26, [fw[0], k[0]])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_ointment_slab()
    verify_sprite(sprite, (32, 16))
    sprite.save(os.path.join(out_dir, "fa-ointment-slab.png"), format="PNG")


if __name__ == "__main__":
    main()