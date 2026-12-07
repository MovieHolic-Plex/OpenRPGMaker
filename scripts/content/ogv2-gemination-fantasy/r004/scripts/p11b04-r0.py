import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


VALID_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (16, 16):
        raise ValueError(f"{sprite_id}: expected 16x16 RGBA, got {img.size} {img.mode}")
    pixels = img.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_pollen_puff():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.putpixel

    # Plum mussel shell exterior shades
    S0 = c("ink", 0)
    S1 = c("ink", 1)
    S2 = c("rooftile", 1)
    S3 = c("pink", 1)
    S4 = c("pink", 2)

    # Mussel shell dark nacreous purple interior
    I1 = c("ink", 2)
    I2 = c("pavement", 2)
    I3 = c("pavement", 3)

    # Pearly ridges along near lip
    P0 = c("white", 1)
    P1 = c("coolwhite", 2)
    P2 = c("glass", 6)
    P3 = c("pink", 5)
    P4 = c("white", 5)
    P5 = c("white", 6)

    # Fluffy butter-yellow pollen puff
    Y0 = c("yellow", 1)
    Y1 = c("yellow", 2)
    Y2 = c("yellow", 3)
    Y3 = c("yellow", 4)
    Y4 = c("yellow", 5)
    Y5 = c("cream", 6)

    # Lilac ribbon loop
    L1 = c("navy", 4)
    L2 = c("navy", 5)
    L3 = c("white", 3)

    # Soft ground contact shadow
    draw.line([(5, 15), (10, 15)], fill=c("pavement", 0))
    draw.line([(6, 15), (9, 15)], fill=c("asphalt", 0))

    # Open upper mussel half (hinged at left x=0..2, flaring open to upper-right)
    draw.line([(5, 0), (9, 0)], fill=S0)
    draw.rectangle([3, 1, 10, 1], fill=S0)
    draw.rectangle([2, 2, 12, 2], fill=S0)
    draw.rectangle([1, 3, 13, 3], fill=S0)
    draw.rectangle([1, 4, 12, 4], fill=S0)
    draw.rectangle([0, 5, 10, 5], fill=S0)

    # Upper valve lit plum rim
    draw.line([(5, 1), (6, 1)], fill=S4)
    draw.line([(7, 1), (8, 1)], fill=S3)
    px((9, 1), S2)
    px((3, 2), S4)
    px((4, 2), S3)
    px((10, 2), S2)
    px((11, 2), S1)
    px((2, 3), S3)
    px((12, 3), S1)
    px((2, 4), S3)
    px((11, 4), S2)
    px((1, 5), S3)
    px((2, 5), S2)

    # Upper valve concave interior
    px((5, 2), I3)
    draw.line([(6, 2), (7, 2)], fill=I2)
    draw.line([(8, 2), (9, 2)], fill=I1)
    px((3, 3), I3)
    draw.line([(4, 3), (5, 3)], fill=I2)
    draw.line([(6, 3), (11, 3)], fill=I1)
    px((3, 4), I2)
    draw.line([(4, 4), (10, 4)], fill=I1)
    px((3, 5), I1)

    # Left bivalve hinge pinch (y=6 has notch at x=0 and open V-mouth at x=11..15)
    px((1, 6), S0)
    px((2, 6), S0)
    px((3, 6), I1)

    # Open lower mussel half lying flat on the ground (y=7..14)
    draw.rectangle([0, 7, 13, 7], fill=S0)
    draw.rectangle([0, 8, 14, 8], fill=S0)
    draw.rectangle([1, 9, 14, 9], fill=S0)
    draw.rectangle([1, 10, 14, 10], fill=S0)
    draw.rectangle([2, 11, 13, 11], fill=S0)
    draw.rectangle([2, 12, 13, 12], fill=S0)
    draw.rectangle([3, 13, 12, 13], fill=S0)
    draw.line([(5, 14), (10, 14)], fill=S0)

    # Lower valve plum rim & 3D front face
    px((1, 7), S3)
    px((2, 7), S2)
    px((12, 7), S2)
    px((1, 8), S4)
    px((2, 8), S3)
    px((13, 8), S2)
    px((2, 9), S3)
    px((13, 9), S2)
    px((2, 10), S3)
    px((13, 10), S1)
    px((3, 11), S3)
    px((12, 11), S2)
    px((3, 12), S2)
    px((4, 12), S3)
    px((11, 12), S2)
    px((12, 12), S1)
    px((4, 13), S2)
    px((5, 13), S3)
    px((6, 13), S2)
    px((7, 13), S3)
    px((8, 13), S2)
    draw.line([(9, 13), (11, 13)], fill=S1)

    # Lower valve concave bowl interior
    draw.line([(3, 7), (11, 7)], fill=I1)
    px((3, 8), I2)
    draw.line([(4, 8), (11, 8)], fill=I1)
    px((12, 8), I2)
    px((4, 9), I2)
    draw.line([(5, 9), (10, 9)], fill=I1)
    px((11, 9), I2)
    draw.line([(5, 10), (10, 10)], fill=I1)

    # Fluffy round butter-yellow pollen puff sitting half inside lower shell
    px((5, 4), Y4)
    px((4, 5), Y4)
    px((5, 5), Y5)
    px((6, 5), Y4)
    px((7, 5), Y4)
    px((8, 5), Y4)
    px((9, 5), Y3)
    px((10, 5), Y0)

    px((4, 6), Y5)
    px((5, 6), Y5)
    px((6, 6), Y4)
    px((7, 6), Y5)
    px((8, 6), Y4)
    px((9, 6), Y3)
    px((10, 6), Y0)

    px((4, 7), Y4)
    px((5, 7), Y5)
    px((6, 7), Y4)
    px((7, 7), Y4)
    px((8, 7), Y3)
    px((9, 7), Y4)
    px((10, 7), Y2)
    px((11, 7), Y1)

    px((4, 8), Y3)
    px((5, 8), Y4)
    px((6, 8), Y4)
    px((7, 8), Y3)
    px((8, 8), Y3)
    px((9, 8), Y2)
    px((10, 8), Y1)

    px((5, 9), Y2)
    px((6, 9), Y3)
    px((7, 9), Y3)
    px((8, 9), Y2)
    px((9, 9), Y1)

    px((7, 10), Y1)
    px((8, 10), Y1)

    # Lilac ribbon loop perched on top of the yellow puff
    px((6, 3), L1)
    px((7, 3), L3)
    px((9, 3), L2)
    px((10, 3), L1)
    px((6, 4), L2)
    px((7, 4), L3)
    px((8, 4), L1)
    px((9, 4), L3)
    px((10, 4), L1)
    px((7, 5), L2)
    px((8, 5), L3)

    # Pearly ridges scalloped along the near lip
    px((3, 9), P4)
    px((12, 9), P1)
    px((3, 10), P5)
    px((4, 10), P1)
    px((11, 10), P2)
    px((12, 10), P4)

    px((4, 11), P4)
    px((5, 11), P0)
    px((6, 11), P5)
    px((7, 11), P1)
    px((8, 11), P5)
    px((9, 11), P0)
    px((10, 11), P4)
    px((11, 11), P1)

    px((5, 12), P2)
    px((6, 12), P4)
    px((7, 12), P0)
    px((8, 12), P3)
    px((9, 12), P1)
    px((10, 12), P2)

    return img


def draw_snail_mailbag():
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.putpixel

    # Curved leather saddle strap shades
    B0 = c("wood", 0)
    B1 = c("wood", 2)
    B2 = c("cedar", 2)
    B3 = c("cedar", 3)
    B4 = c("cedar", 4)
    B5 = c("cedar", 5)

    # Botanical leaf flap & top plane greens
    G0 = c("foliage", 0)
    G3 = c("foliage", 3)
    G4 = c("foliage", 4)
    G5 = c("foliage", 5)
    G6 = c("foliage", 6)

    # Deeper emerald satchel pouch & 3D side gusset greens
    K1 = c("green", 1)
    K2 = c("green", 2)
    K3 = c("green", 3)

    # Folded cream envelope & berry-red seal
    E0 = c("cream", 0)
    E1 = c("cream", 2)
    E2 = c("cream", 4)
    E3 = c("cream", 5)
    E4 = c("cream", 6)
    R1 = c("red", 2)

    # Soft ground contact shadow
    draw.line([(4, 15), (11, 15)], fill=c("asphalt", 1))
    draw.line([(5, 15), (10, 15)], fill=c("asphalt", 0))

    # Curved saddle strap looped high over the satchel
    draw.line([(5, 0), (9, 0)], fill=B0)
    draw.line([(3, 1), (11, 1)], fill=B0)
    px((5, 1), B5)
    px((6, 1), B5)
    px((7, 1), B4)
    px((8, 1), B4)
    px((9, 1), B3)

    px((2, 2), B0)
    px((3, 2), B5)
    px((4, 2), B4)
    px((5, 2), B1)
    draw.line([(6, 2), (8, 2)], fill=B0)
    px((9, 2), B1)
    px((10, 2), B3)
    px((11, 2), B2)
    px((12, 2), B0)

    # Left strap rise
    px((1, 3), B0)
    px((2, 3), B5)
    px((3, 3), B3)
    px((4, 3), B0)
    px((1, 4), B0)
    px((2, 4), B4)
    px((3, 4), B0)
    px((1, 5), B0)
    px((2, 5), B4)
    px((3, 5), B0)
    px((1, 6), B0)
    px((2, 6), B3)
    px((3, 6), B0)

    # Right strap descent
    px((10, 3), B0)
    px((11, 3), B3)
    px((12, 3), B2)
    px((13, 3), B0)
    px((13, 4), B2)
    px((14, 4), B0)
    px((13, 5), B2)
    px((14, 5), B0)
    px((13, 6), B1)
    px((14, 6), B0)

    # Satchel base silhouette (3/4 view with left side gusset and front pouch)
    draw.line([(3, 6), (5, 6)], fill=G0)
    draw.rectangle([2, 7, 13, 13], fill=G0)
    draw.rectangle([1, 8, 13, 12], fill=G0)
    draw.line([(3, 14), (12, 14)], fill=G0)

    # Strap side attachments at y=7
    px((1, 7), B0)
    px((2, 7), B2)
    px((13, 7), B1)
    px((14, 7), B0)

    # Top plane visible on upper-left of satchel
    px((3, 7), G5)
    px((4, 7), G6)
    px((5, 7), G5)

    # 3D left side gusset (x=2..3) and vertical seam (x=4)
    px((2, 8), K3)
    px((3, 8), K2)
    px((4, 8), K1)
    px((2, 9), K3)
    px((3, 9), K2)
    px((4, 9), K1)
    px((2, 10), K2)
    px((3, 10), K2)
    px((4, 10), G0)
    px((2, 11), K2)
    px((3, 11), K1)
    px((4, 11), K1)
    px((2, 12), K1)
    px((3, 12), K1)
    px((4, 12), G0)
    px((3, 13), K1)
    px((4, 13), G0)

    # Lower satchel pouch visible beneath the leaf flap
    draw.rectangle([5, 11, 12, 13], fill=K2)
    px((5, 12), K3)
    px((12, 12), K1)
    px((8, 13), K1)
    px((11, 13), K1)
    px((12, 13), K1)

    # Folded cream envelope peeking over the flap with tiny berry-red wax seal on V-crease
    draw.line([(6, 4), (12, 4)], fill=E0)
    px((6, 5), E0)
    px((7, 5), E4)
    px((8, 5), E1)
    px((9, 5), E4)
    px((10, 5), E1)
    px((11, 5), E3)
    px((12, 5), E0)

    px((6, 6), E0)
    px((7, 6), E4)
    px((8, 6), E3)
    px((9, 6), R1)
    px((10, 6), E3)
    px((11, 6), E2)
    px((12, 6), E0)

    px((6, 7), E0)
    px((7, 7), E3)
    px((8, 7), E3)
    px((9, 7), E2)
    px((10, 7), E2)
    px((11, 7), E1)
    px((12, 7), E0)

    # Pointed overlapping leaf flap with diagonal leaf vein and cast shadow underneath
    px((5, 8), G6)
    px((6, 8), G6)
    px((7, 8), G5)
    px((8, 8), G5)
    px((9, 8), G5)
    px((10, 8), G4)
    px((11, 8), G4)
    px((12, 8), G4)

    px((5, 9), G5)
    px((6, 9), G5)
    px((7, 9), G6)
    px((8, 9), G5)
    px((9, 9), G4)
    px((10, 9), G4)
    px((11, 9), G4)
    px((12, 9), G3)

    px((5, 10), G0)
    px((6, 10), G4)
    px((7, 10), G5)
    px((8, 10), G6)
    px((9, 10), G5)
    px((10, 10), G4)
    px((11, 10), G4)
    px((12, 10), G3)

    px((6, 11), G0)
    px((7, 11), G4)
    px((8, 11), G4)
    px((9, 11), G6)
    px((10, 11), G4)
    px((11, 11), G3)
    px((12, 11), G0)

    px((7, 12), G0)
    px((8, 12), G0)
    px((9, 12), G4)
    px((10, 12), G3)
    px((11, 12), G0)

    px((9, 13), G0)
    px((10, 13), G0)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fairy-pollen-puff": draw_pollen_puff(),
        "fa-fairy-snail-mailbag": draw_snail_mailbag(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()