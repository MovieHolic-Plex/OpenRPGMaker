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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


class ShapeLayer:
    """Draws a masked material shape and outlines its 4-neighbor boundary with ramp[0]."""

    def __init__(self, w: int, h: int, default_fill: tuple[int, int, int, int], outline: tuple[int, int, int, int]):
        self.w = w
        self.h = h
        self.outline = outline
        self.mask = Image.new("L", (w, h), 0)
        self.mdraw = ImageDraw.Draw(self.mask)
        self.col = Image.new("RGBA", (w, h), default_fill)
        self.cdraw = ImageDraw.Draw(self.col)

    def add_poly(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int] | None = None) -> None:
        self.mdraw.polygon(pts, fill=255)
        if fill is not None:
            self.cdraw.polygon(pts, fill=fill)

    def add_ellipse(self, box: tuple[int, int, int, int], fill: tuple[int, int, int, int] | None = None) -> None:
        self.mdraw.ellipse(box, fill=255)
        if fill is not None:
            self.cdraw.ellipse(box, fill=fill)

    def add_rect(self, box: tuple[int, int, int, int], fill: tuple[int, int, int, int] | None = None) -> None:
        self.mdraw.rectangle(box, fill=255)
        if fill is not None:
            self.cdraw.rectangle(box, fill=fill)

    def sub_poly(self, pts: list[tuple[int, int]]) -> None:
        self.mdraw.polygon(pts, fill=0)

    def paint_poly(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int]) -> None:
        self.cdraw.polygon(pts, fill=fill)

    def paint_line(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int], width: int = 1) -> None:
        self.cdraw.line(pts, fill=fill, width=width)

    def paint_px(self, x: int, y: int, fill: tuple[int, int, int, int]) -> None:
        pset(self.col, x, y, fill)

    def add_px(self, x: int, y: int, fill: tuple[int, int, int, int] | None = None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.mask.putpixel((x, y), 255)
            if fill is not None:
                self.col.putpixel((x, y), fill)

    def sub_px(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.mask.putpixel((x, y), 0)

    def composite(self, dst: Image.Image) -> None:
        m = self.mask.load()
        c = self.col.load()
        d = dst.load()
        for y in range(self.h):
            for x in range(self.w):
                if m[x, y] == 0:
                    continue
                is_edge = (
                    x == 0
                    or x == self.w - 1
                    or y == 0
                    or y == self.h - 1
                    or m[x - 1, y] == 0
                    or m[x + 1, y] == 0
                    or m[x, y - 1] == 0
                    or m[x, y + 1] == 0
                )
                d[x, y] = self.outline if is_edge else c[x, y]


def draw_saffron_parcel(
    dst: Image.Image,
    cx: int,
    top_y: int,
    bot_y: int,
    half_w: int,
    shade_shift: int = 0,
    split_front: bool = False,
) -> None:
    """Draws one fat triangular folded ocher-paper parcel with top plane and folded paper ears."""
    yel = PAL["yellow"]
    w, h = dst.size

    def sh(idx: int) -> tuple[int, int, int, int]:
        return yel[max(1, min(5, idx + shade_shift))]

    layer = ShapeLayer(w, h, sh(3), yel[0])

    shoulder_y = top_y + 3
    ridge_y = top_y + 6
    hip_y = bot_y - 3

    # Plump triangular cushion body
    body_pts = [
        (cx - 3, top_y + 2),
        (cx + 3, top_y + 2),
        (cx + half_w - 1, ridge_y + 1),
        (cx + half_w, hip_y),
        (cx + half_w - 2, bot_y),
        (cx - half_w + 2, bot_y),
        (cx - half_w, hip_y),
        (cx - half_w + 1, ridge_y + 1),
    ]
    layer.add_poly(body_pts, fill=sh(3))

    # Left folded ocher paper ear on top
    left_ear = [
        (cx - half_w + 1, top_y),
        (cx - 2, top_y + 2),
        (cx - 3, ridge_y),
        (cx - half_w + 1, shoulder_y + 2),
    ]
    layer.add_poly(left_ear, fill=sh(4))

    # Right folded ocher paper ear on top
    right_ear = [
        (cx + half_w - 1, top_y),
        (cx + half_w - 1, shoulder_y + 2),
        (cx + 3, ridge_y),
        (cx + 2, top_y + 2),
    ]
    layer.add_poly(right_ear, fill=sh(3))

    # Top plane (3/4 perspective upper facet, ~38% of parcel height)
    top_plane = [
        (cx - 4, top_y + 2),
        (cx + 4, top_y + 2),
        (cx + half_w - 2, ridge_y),
        (cx, ridge_y + 1),
        (cx - half_w + 2, ridge_y),
    ]
    layer.paint_poly(top_plane, sh(4))

    # Sunlit top-left highlight facet & left paper ear highlight
    layer.paint_poly(
        [
            (cx - half_w + 2, top_y + 1),
            (cx - 1, top_y + 2),
            (cx - 1, ridge_y),
            (cx - half_w + 2, shoulder_y + 1),
        ],
        sh(5),
    )

    # Right front face shading (light from top-left -> right/bottom darker)
    right_face = [
        (cx + 1, ridge_y + 1),
        (cx + half_w, ridge_y + 1),
        (cx + half_w, bot_y),
        (cx, bot_y),
    ]
    layer.paint_poly(right_face, sh(2))

    # Deep bottom-right corner volume shadow
    layer.paint_poly(
        [
            (cx + 3, hip_y - 1),
            (cx + half_w, hip_y - 2),
            (cx + half_w, bot_y),
            (cx + 1, bot_y),
        ],
        sh(1),
    )

    # Bottom core curve shadow
    layer.paint_line([(cx - half_w + 2, bot_y - 1), (cx + half_w - 2, bot_y - 1)], sh(1))

    # Crisp front ridge catchlight separating top plane from front face
    layer.paint_line([(cx - half_w + 3, ridge_y), (cx, ridge_y + 1)], sh(5))
    layer.paint_line([(cx + 1, ridge_y + 1), (cx + half_w - 3, ridge_y)], sh(4))

    # Envelope diagonal paper fold creases & ear tuck shadows
    layer.paint_line([(cx - half_w + 3, shoulder_y + 1), (cx - 3, top_y + 3)], sh(2))
    layer.paint_line([(cx + half_w - 3, shoulder_y + 1), (cx + 3, top_y + 3)], sh(1))
    layer.paint_line([(cx - half_w + 3, bot_y - 2), (cx, ridge_y + 2)], sh(2))
    layer.paint_line([(cx - half_w + 3, bot_y - 3), (cx - 1, ridge_y + 2)], sh(4))
    layer.paint_line([(cx + half_w - 3, bot_y - 2), (cx, ridge_y + 2)], sh(1))

    # Subtle paper grain speckles
    layer.paint_px(cx - 3, ridge_y + 3, sh(4))
    layer.paint_px(cx + 3, ridge_y + 2, sh(3))

    layer.composite(dst)

    if split_front:
        red = PAL["red"]
        org = PAL["orange"]

        # Curled-open ocher paper flaps flanking the split tear
        flap_y = ridge_y + 1
        for dx, dy in [(-4, 1), (-4, 2), (-3, 3), (4, 1), (4, 2), (3, 3)]:
            pset(dst, cx + dx, flap_y + dy, yel[5] if dx < 0 else yel[4])
        for dx in range(-3, 4):
            pset(dst, cx + dx, flap_y + 4, yel[1])

        # Lush red saffron tuft bursting from the split front packet
        tuft = ShapeLayer(w, h, red[3], red[0])
        # Three plump splayed saffron thread clusters (>=3px wide for clean 1px red[0] outline)
        tuft.add_poly(
            [
                (cx - 4, flap_y - 1),
                (cx - 1, flap_y - 3),
                (cx + 2, flap_y - 3),
                (cx + 4, flap_y - 1),
                (cx + 3, flap_y + 3),
                (cx - 3, flap_y + 3),
            ],
            fill=red[3],
        )
        # Left upper flare lobe
        tuft.add_rect((cx - 4, flap_y - 2, cx - 1, flap_y + 1), fill=red[4])
        # Center tall saffron spire
        tuft.add_rect((cx - 1, flap_y - 4, cx + 1, flap_y), fill=red[4])
        # Right flare lobe
        tuft.add_rect((cx + 1, flap_y - 2, cx + 4, flap_y + 1), fill=red[3])

        # Shading inside the saffron tuft: dark root in split pocket, glowing crimson/scarlet tips
        tuft.paint_line([(cx - 2, flap_y + 2), (cx + 2, flap_y + 2)], red[1])
        tuft.paint_line([(cx - 2, flap_y + 1), (cx + 2, flap_y + 1)], red[2])
        tuft.paint_px(cx - 3, flap_y - 1, red[5])
        tuft.paint_px(cx - 2, flap_y, red[4])
        tuft.paint_px(cx, flap_y - 3, red[5])
        tuft.paint_px(cx, flap_y - 2, org[4])
        tuft.paint_px(cx - 1, flap_y - 1, red[4])
        tuft.paint_px(cx + 2, flap_y - 1, red[4])
        tuft.paint_px(cx + 2, flap_y, red[2])
        tuft.composite(dst)

        # Tiny stray red saffron stigmas resting on front fold below the split
        pset(dst, cx - 1, flap_y + 4, red[0])
        pset(dst, cx - 2, flap_y + 5, red[3])
        pset(dst, cx + 2, flap_y + 4, red[2])


def make_saffron_parcel_pyramid() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    soil = PAL["soil"]

    # Grounded contact shadow under the low pyramid
    draw.ellipse((2, 23, 29, 30), fill=soil[1])
    draw.ellipse((4, 24, 27, 29), fill=soil[0])

    # 1. Back-right base parcel (slightly deeper shade)
    draw_saffron_parcel(img, cx=22, top_y=12, bot_y=26, half_w=7, shade_shift=0, split_front=False)

    # 2. Front-left/front-center base parcel ("the split front packet")
    draw_saffron_parcel(img, cx=11, top_y=15, bot_y=29, half_w=8, shade_shift=0, split_front=False)

    # Cast shadow on base parcels just beneath the apex parcel
    for x in range(8, 23):
        if 0 <= x < w:
            for y in (15, 16, 17):
                r, g, b, a = img.getpixel((x, y))
                if a == 255 and (r, g, b, a) != PAL["yellow"][0]:
                    pset(img, x, y, PAL["yellow"][1])

    # 3. Top apex parcel perched over both base parcels to form the low pyramid
    draw_saffron_parcel(img, cx=16, top_y=3, bot_y=16, half_w=7, shade_shift=0, split_front=False)

    # Split seam & red saffron tuft poking out of the front packet (unobstructed in front)
    red = PAL["red"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    cx, flap_y = 10, 21

    # Curled paper tear lips on the front packet
    for dx, dy in [(-4, 0), (-4, 1), (-3, 2), (4, 0), (4, 1), (3, 2)]:
        pset(img, cx + dx, flap_y + dy, yel[5] if dx < 0 else yel[4])
    for dx in range(-2, 3):
        pset(img, cx + dx, flap_y + 3, yel[1])

    tuft = ShapeLayer(w, h, red[3], red[0])
    tuft.add_poly(
        [
            (cx - 4, flap_y),
            (cx - 2, flap_y - 3),
            (cx + 2, flap_y - 3),
            (cx + 4, flap_y),
            (cx + 3, flap_y + 3),
            (cx - 3, flap_y + 3),
        ],
        fill=red[3],
    )
    tuft.add_rect((cx - 4, flap_y - 2, cx - 1, flap_y + 1), fill=red[4])
    tuft.add_rect((cx - 1, flap_y - 4, cx + 1, flap_y), fill=red[4])
    tuft.add_rect((cx + 1, flap_y - 2, cx + 4, flap_y + 1), fill=red[3])

    tuft.paint_line([(cx - 2, flap_y + 2), (cx + 2, flap_y + 2)], red[1])
    tuft.paint_line([(cx - 2, flap_y + 1), (cx + 2, flap_y + 1)], red[2])
    tuft.paint_px(cx - 3, flap_y - 1, red[5])
    tuft.paint_px(cx - 2, flap_y, red[4])
    tuft.paint_px(cx, flap_y - 3, red[5])
    tuft.paint_px(cx, flap_y - 2, org[4])
    tuft.paint_px(cx - 1, flap_y - 1, red[4])
    tuft.paint_px(cx + 2, flap_y - 1, red[4])
    tuft.paint_px(cx + 2, flap_y, red[2])
    tuft.composite(img)

    # Loose saffron threads draped over the split paper lip
    pset(img, cx - 2, flap_y + 4, red[3])
    pset(img, cx - 1, flap_y + 4, red[0])
    pset(img, cx + 2, flap_y + 4, red[3])

    return img


def draw_palm_fan_broom(dst: Image.Image, side: str) -> None:
    """Draws one broad fan-shaped palm broom (side='left' or 'right') splayed outward."""
    w, h = dst.size
    yel = PAL["yellow"]
    wood = PAL["wood"]
    red = PAL["red"]

    fan = ShapeLayer(w, h, yel[3], yel[0])

    if side == "left":
        # Stalk planted in left-center of pot mouth, fanning up-left (x=1..14, y=3..31)
        fan.add_rect((10, 22, 13, 31), fill=yel[2])
        fan.add_poly(
            [
                (10, 23),
                (1, 12),
                (2, 7),
                (6, 4),
                (10, 3),
                (14, 6),
                (14, 16),
                (13, 23),
            ],
            fill=yel[3],
        )
        # Splayed golden bristle tip lobes along upper fan arc
        fan.add_rect((1, 10, 4, 13), fill=yel[4])
        fan.add_rect((2, 6, 6, 10), fill=yel[5])
        fan.add_rect((6, 3, 10, 8), fill=yel[5])
        fan.add_rect((10, 4, 14, 9), fill=yel[4])

        # Carve crisp V-notches between splayed golden bristle tufts
        fan.sub_px(2, 10)
        fan.sub_px(5, 4)
        fan.sub_px(5, 5)
        fan.sub_px(10, 3)
        fan.sub_px(10, 4)
        fan.sub_px(14, 5)

        # 3/4 top-plane splayed crown (y=3..10 bright gold) vs lower ribbed front face
        fan.paint_poly([(2, 5), (13, 5), (12, 10), (2, 12)], yel[4])
        fan.paint_poly([(2, 4), (9, 4), (8, 8), (2, 10)], yel[5])

        # Shaded lower-right underside tapering into neck
        fan.paint_poly([(9, 13), (14, 10), (13, 29), (10, 29)], yel[2])
        fan.paint_line([(12, 15), (12, 29)], yel[1])

        # Radiating palm-pith bristle striations
        fan.paint_line([(10, 21), (3, 12)], yel[4])
        fan.paint_line([(10, 20), (4, 9)], yel[2])
        fan.paint_line([(11, 20), (6, 6)], yel[5])
        fan.paint_line([(11, 20), (8, 6)], yel[2])
        fan.paint_line([(12, 20), (10, 6)], yel[4])
        fan.paint_line([(12, 20), (12, 7)], yel[2])

        fan.composite(dst)

        # Woven palm-cord spreader band & lower neck binding
        bind1 = ShapeLayer(w, h, wood[4], wood[0])
        bind1.add_poly([(5, 16), (13, 14), (14, 17), (6, 19)], fill=wood[3])
        bind1.paint_line([(6, 17), (10, 16)], wood[5])
        bind1.paint_px(9, 16, red[3])
        bind1.paint_px(12, 16, wood[2])
        bind1.composite(dst)

        bind2 = ShapeLayer(w, h, wood[3], wood[0])
        bind2.add_rect((9, 22, 14, 25), fill=wood[3])
        bind2.paint_line([(10, 23), (12, 23)], wood[5])
        bind2.paint_px(13, 24, wood[1])
        bind2.composite(dst)

    else:
        # Stalk planted in right-center of pot mouth, fanning up-right (x=17..30, y=3..31)
        fan.add_rect((18, 22, 21, 31), fill=yel[2])
        fan.add_poly(
            [
                (18, 23),
                (17, 15),
                (17, 6),
                (21, 3),
                (25, 4),
                (29, 7),
                (30, 12),
                (21, 23),
            ],
            fill=yel[3],
        )
        # Splayed golden bristle tip lobes along upper fan arc
        fan.add_rect((17, 4, 21, 9), fill=yel[5])
        fan.add_rect((21, 3, 25, 8), fill=yel[4])
        fan.add_rect((25, 6, 29, 10), fill=yel[4])
        fan.add_rect((27, 10, 30, 13), fill=yel[3])

        # Carve crisp V-notches between splayed golden bristle tufts
        fan.sub_px(17, 5)
        fan.sub_px(21, 3)
        fan.sub_px(21, 4)
        fan.sub_px(26, 4)
        fan.sub_px(26, 5)
        fan.sub_px(29, 10)

        # 3/4 top-plane golden crown (lit from top-left)
        fan.paint_poly([(18, 5), (28, 6), (28, 11), (18, 10)], yel[4])
        fan.paint_poly([(18, 4), (24, 4), (23, 8), (18, 9)], yel[5])

        # Shaded right & underside tapering into pot mouth
        fan.paint_poly([(22, 12), (29, 11), (21, 23), (19, 29)], yel[2])
        fan.paint_poly([(24, 14), (29, 12), (21, 28), (20, 28)], yel[1])

        # Radiating palm-pith bristle striations
        fan.paint_line([(19, 20), (19, 6)], yel[5])
        fan.paint_line([(19, 20), (21, 6)], yel[2])
        fan.paint_line([(20, 20), (23, 6)], yel[4])
        fan.paint_line([(20, 20), (25, 7)], yel[2])
        fan.paint_line([(20, 21), (27, 9)], yel[4])
        fan.paint_line([(21, 21), (28, 12)], yel[1])

        fan.composite(dst)

        # Woven palm-cord spreader band & lower neck binding
        bind1 = ShapeLayer(w, h, wood[3], wood[0])
        bind1.add_poly([(18, 14), (26, 16), (25, 19), (17, 17)], fill=wood[3])
        bind1.paint_line([(18, 15), (21, 16)], wood[5])
        bind1.paint_px(22, 16, red[3])
        bind1.paint_px(24, 17, wood[1])
        bind1.composite(dst)

        bind2 = ShapeLayer(w, h, wood[3], wood[0])
        bind2.add_rect((17, 22, 22, 25), fill=wood[3])
        bind2.paint_line([(18, 23), (20, 23)], wood[4])
        bind2.paint_px(21, 24, wood[1])
        bind2.composite(dst)


def make_caravan_palm_pith_broom() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    soil = PAL["soil"]
    brick = PAL["brick"]

    # Soft opaque contact shadow under the squat pot
    draw.ellipse((4, 41, 27, 46), fill=soil[1])
    draw.ellipse((6, 42, 25, 45), fill=soil[0])

    # 1. Back rim & dark oval mouth of the squat terracotta pot (3/4 top-down)
    back_rim = ShapeLayer(w, h, brick[4], brick[0])
    back_rim.add_ellipse((6, 26, 25, 33), fill=brick[4])
    back_rim.paint_poly([(7, 27), (16, 27), (14, 30), (7, 30)], brick[5])
    back_rim.paint_poly([(17, 27), (24, 27), (24, 32), (17, 32)], brick[3])
    back_rim.composite(img)

    # Deep dark oval mouth hollow
    draw.ellipse((8, 27, 23, 32), fill=brick[0])
    draw.arc((8, 27, 23, 31), start=195, end=345, fill=brick[1])

    # 2. Two broad fan-shaped palm brooms standing bristles-up inside the dark mouth
    draw_palm_fan_broom(img, "left")
    draw_palm_fan_broom(img, "right")

    # Reinforce visible dark oval mouth pixels around & between the stalks
    for mx in [8, 9, 14, 15, 16, 17, 22, 23]:
        for my in [28, 29, 30]:
            if (mx in (8, 9, 22, 23)) or (mx in (15, 16) and my in (28, 29, 30)):
                pset(img, mx, my, brick[0])

    # 3. Squat terracotta pot belly + front rim lip overlapping the base of the stalks
    pot = ShapeLayer(w, h, brick[3], brick[0])
    pot.add_poly(
        [
            (6, 30),
            (8, 31),
            (23, 31),
            (25, 30),
            (26, 36),
            (26, 40),
            (23, 44),
            (19, 45),
            (12, 45),
            (8, 44),
            (5, 40),
            (5, 36),
        ],
        fill=brick[3],
    )

    # Left/top-left lit terracotta curvature
    pot.paint_poly([(6, 32), (15, 32), (14, 44), (8, 43), (6, 39)], brick[4])
    pot.paint_poly([(7, 34), (12, 34), (11, 41), (7, 39)], brick[5])
    # Specular clay highlight on upper-left belly
    pot.paint_rect_pts = [(8, 35), (9, 35), (8, 36), (9, 36), (8, 37)]
    for px, py in pot.paint_rect_pts:
        pot.paint_px(px, py, brick[6])

    # Right & bottom core shadow
    pot.paint_poly([(18, 32), (25, 32), (25, 41), (22, 44), (16, 44)], brick[2])
    pot.paint_poly([(21, 34), (25, 34), (25, 41), (22, 44), (13, 44), (19, 42)], brick[1])

    # Thick rolled front lip highlight & under-rim neck groove
    pot.paint_line([(7, 31), (15, 32)], brick[6])
    pot.paint_line([(16, 32), (21, 32)], brick[4])
    pot.paint_line([(22, 31), (24, 31)], brick[3])
    pot.paint_line([(7, 33), (24, 33)], brick[2])
    pot.paint_line([(18, 33), (24, 33)], brick[1])

    # Carved decorative horizontal caravan band around the squat belly
    for bx in range(6, 26):
        by = 38 if (bx < 10 or bx > 21) else 39
        pot.paint_px(bx, by, brick[2] if bx < 17 else brick[1])
        if bx < 16:
            pot.paint_px(bx, by + 1, brick[5] if bx < 12 else brick[4])
        else:
            pot.paint_px(bx, by + 1, brick[3] if bx < 21 else brick[2])

    pot.composite(img)

    # Cleanly tie the left and right outer rim turns so back rim flows into front lip
    pset(img, 7, 30, brick[5])
    pset(img, 7, 31, brick[6])
    pset(img, 24, 30, brick[3])
    pset(img, 24, 31, brick[2])

    return img


def make_dune_hare_sandstone() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    soil = PAL["soil"]
    cedar = PAL["cedar"]
    yel = PAL["yellow"]

    # 1. Grounded contact shadow beneath rectangular plinth & fallen corner chip
    draw.polygon([(2, 26), (27, 25), (30, 28), (24, 30), (3, 30)], fill=soil[1])
    draw.polygon([(4, 27), (25, 26), (28, 28), (23, 29), (4, 29)], fill=soil[0])

    # 2. Low rectangular plinth in 3/4 view with a chipped front-right corner
    plinth = ShapeLayer(w, h, cedar[3], cedar[0])
    # Main rectangular slab minus missing front-right corner chunk
    plinth.add_poly(
        [
            (5, 19),   # back-left top
            (26, 19),  # back-right top
            (28, 22),  # right-top edge before fracture
            (26, 25),  # stepped fracture right
            (22, 27),  # chipped front-right corner recess
            (20, 28),  # intact front-bottom right end
            (3, 28),   # front-bottom left
            (3, 24),   # front-top left
        ],
        fill=cedar[3],
    )

    # Plinth top plane (y=19..24, clearly visible 3/4 top surface)
    plinth.paint_poly(
        [
            (5, 20),
            (25, 20),
            (27, 22),
            (20, 24),
            (4, 24),
        ],
        cedar[4],
    )
    # Bright top-left lit slab corner & front-top bevel edge
    plinth.paint_poly([(5, 20), (13, 20), (11, 24), (4, 24)], cedar[5])
    plinth.paint_line([(4, 24), (19, 24)], cedar[6])

    # Cast shadow of the hare seated on the plinth top plane
    plinth.paint_poly([(8, 21), (22, 21), (21, 23), (8, 23)], cedar[2])

    # Intact front vertical face (y=25..27, x=4..19)
    plinth.paint_poly([(4, 25), (12, 25), (12, 27), (4, 27)], cedar[3])
    plinth.paint_poly([(13, 25), (20, 25), (20, 27), (13, 27)], cedar[2])
    plinth.paint_line([(4, 27), (19, 27)], cedar[1])
    # Weathering masonry nick on front face
    plinth.paint_px(7, 26, cedar[2])
    plinth.paint_px(8, 26, cedar[4])
    plinth.paint_px(15, 26, cedar[1])

    # Jagged chipped front-right corner facets (x=20..27, y=22..26)
    plinth.paint_poly([(20, 24), (27, 22), (26, 25), (21, 27)], cedar[1])
    # Stepped rough stone fracture ledges catching top-left light
    plinth.paint_px(21, 24, cedar[4])
    plinth.paint_px(22, 23, cedar[5])
    plinth.paint_px(23, 23, cedar[3])
    plinth.paint_px(24, 22, cedar[4])
    plinth.paint_px(25, 22, cedar[3])
    plinth.paint_px(22, 25, cedar[2])
    plinth.paint_px(24, 24, cedar[2])
    plinth.composite(img)

    # Small broken sandstone corner chip resting on the ground at bottom-right
    chip = ShapeLayer(w, h, cedar[4], cedar[0])
    chip.add_rect((25, 26, 28, 28), fill=cedar[3])
    chip.paint_px(26, 27, cedar[5])
    chip.paint_px(27, 27, cedar[2])
    chip.composite(img)

    # 3. Back/Right Ear of the desert hare — angled strongly back-right (~48 deg)
    ear_r = ShapeLayer(w, h, yel[3], yel[0])
    ear_r.add_poly(
        [
            (13, 9),
            (15, 7),
            (22, 3),
            (26, 3),
            (26, 5),
            (21, 8),
            (15, 10),
        ],
        fill=yel[3],
    )
    # Lit upper ridge & carved darker inner ear trough
    ear_r.paint_line([(15, 7), (24, 4)], yel[5])
    ear_r.paint_line([(16, 8), (24, 5)], yel[2])
    ear_r.paint_line([(17, 9), (22, 7)], yel[1])
    ear_r.composite(img)

    # 4. Seated desert hare carved from ocher sandstone (head, chest, paws, plump haunch)
    hare = ShapeLayer(w, h, yel[3], yel[0])

    # Plump seated body, folded hindquarter, tail nub, chest & grounded paws
    hare.add_poly(
        [
            (10, 12),
            (17, 12),
            (22, 15),
            (23, 18),
            (24, 18),  # carved tail nub
            (24, 21),
            (21, 22),
            (15, 23),  # hind foot pad
            (8, 23),   # front paws resting on plinth
            (8, 20),
            (9, 15),
        ],
        fill=yel[3],
    )

    # Sculpted desert-hare head with 3/4 top cranial plane & blunt projecting muzzle
    hare.add_poly(
        [
            (9, 7),
            (15, 7),
            (16, 10),
            (16, 13),
            (12, 14),
            (7, 13),
            (7, 10),
        ],
        fill=yel[3],
    )

    # Top-left lighting: 3/4 top skull, nose bridge, back spine & puffed chest
    hare.paint_poly([(8, 8), (14, 8), (13, 10), (8, 11)], yel[5])
    hare.paint_poly([(8, 10), (12, 10), (12, 13), (8, 12)], yel[4])
    hare.paint_poly([(14, 12), (19, 13), (18, 15), (13, 14)], yel[4])
    hare.paint_px(15, 13, yel[5])
    hare.paint_px(16, 13, yel[5])

    # Proud seated chest & forelegs lit on left
    hare.paint_poly([(9, 14), (13, 14), (13, 21), (9, 21)], yel[4])
    hare.paint_line([(9, 15), (9, 21)], yel[5])
    hare.paint_px(10, 15, yel[5])

    # Shaded right haunch, lower belly & tail underside
    hare.paint_poly([(17, 15), (22, 16), (23, 21), (15, 22)], yel[2])
    hare.paint_poly([(19, 18), (23, 19), (23, 21), (17, 22)], yel[1])

    # Carved sandstone relief grooves: chin, foreleg cleft, spiral haunch fold, paws
    hare.paint_line([(9, 13), (13, 14)], yel[2])
    hare.paint_line([(11, 17), (11, 22)], yel[1])  # cleft between parallel front legs
    hare.paint_px(9, 21, yel[5])                   # left paw top catchlight
    hare.paint_px(12, 21, yel[4])                  # right paw top catchlight

    # Chiseled hindquarter spiral & large hind foot pad
    hare.paint_line([(15, 16), (18, 16), (19, 18), (17, 20)], yel[1])
    hare.paint_line([(16, 15), (19, 15), (20, 17)], yel[4])
    hare.paint_line([(15, 21), (18, 21)], yel[4])  # top plane of carved hind foot
    hare.paint_px(21, 19, yel[1])                  # tail separation groove
    hare.paint_px(23, 19, yel[4])                  # tail top catchlight

    # Sculpted stone almond eye & muzzle notch
    hare.paint_px(11, 10, yel[0])
    hare.paint_px(12, 10, yel[1])
    hare.paint_px(11, 9, yel[2])
    hare.paint_px(11, 11, yel[5])
    hare.paint_px(12, 11, yel[4])
    hare.paint_px(8, 12, yel[1])  # carved nostril/mouth cleft

    # Weathered sandstone pitting texture
    hare.paint_px(17, 17, yel[3])
    hare.paint_px(18, 19, yel[1])
    hare.paint_px(14, 18, yel[2])

    hare.composite(img)

    # 5. Front/Left Ear — raised nearly upright (~10 deg forward-left tilt)
    ear_l = ShapeLayer(w, h, yel[4], yel[0])
    ear_l.add_poly(
        [
            (9, 1),
            (12, 1),
            (13, 5),
            (13, 9),
            (10, 9),
            (9, 4),
        ],
        fill=yel[4],
    )
    # Sunlit outer-left sandstone edge & carved inner ear hollow
    ear_l.paint_line([(10, 2), (10, 8)], yel[5])
    ear_l.paint_line([(11, 2), (11, 7)], yel[2])
    ear_l.paint_line([(12, 4), (12, 8)], yel[1])
    ear_l.composite(img)

    # Blend front ear seamlessly into carved stone crown of skull (remove dark seam at y=9)
    pset(img, 10, 9, yel[5])
    pset(img, 11, 9, yel[4])
    pset(img, 12, 9, yel[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-saffron-parcel-pyramid", (32, 32), make_saffron_parcel_pyramid()),
        ("fa-caravan-palm-pith-broom", (32, 48), make_caravan_palm_pith_broom()),
        ("fa-dune-hare-sandstone", (32, 32), make_dune_hare_sandstone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()