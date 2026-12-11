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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def render_grid(width, height, rows, legend):
    if len(rows) != height:
        raise ValueError(f"Expected {height} rows, got {len(rows)}")
    img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, raw_row in enumerate(rows):
        row = raw_row.replace(" ", "")
        if len(row) != width:
            raise ValueError(f"Row {y} has length {len(row)}, expected {width}: {row!r}")
        x = 0
        while x < width:
            ch = row[x]
            x_end = x
            while x_end + 1 < width and row[x_end + 1] == ch:
                x_end += 1
            if ch != ".":
                if ch not in legend:
                    raise ValueError(f"Unknown symbol {ch!r} at ({x}, {y})")
                rgba = legend[ch]
                draw.rectangle([x, y, x_end, y], fill=rgba)
            x = x_end + 1
    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def make_snow_crusted_milk_churn():
    legend = {
        "s": c("coolwhite", 0),
        "1": c("coolwhite", 1),
        "2": c("coolwhite", 2),
        "3": c("coolwhite", 3),
        "4": c("coolwhite", 4),
        "5": c("coolwhite", 5),
        "W": c("white", 6),
        "b": c("blue", 0),
        "B": c("blue", 1),
        "c": c("blue", 2),
        "C": c("blue", 3),
        "d": c("blue", 4),
        "D": c("blue", 5),
        "t": c("tile", 0),
        "T": c("tile", 1),
    }
    rows = [
        ".... .... .... .... .... .... .... ....",
        ".... .... ...s ssss ssss s... .... ....",
        ".... .... .ss5 5WWW 5544 4ss. .... ....",
        ".... ...s s55W WW55 5544 433s s... ....",
        ".... ..s5 55WW 5555 5444 4332 2s.. ....",
        ".... ..s5 5555 5554 4444 3332 2s.. ....",
        ".... ..s4 5555 4444 4333 3221 1s.. ....",
        ".... ..s3 4444 4444 4332 2211 1s.. ....",
        ".... ..s1 2223 3454 3221 1111 1s.. ....",
        ".... ...s ssss s554 32ss ssss s... ....",
        ".... .... bcCc s543 2sbB BBbb .... ....",
        ".... .... .bCd Ds54 2sbc BBb. .... ....",
        "...b bbbb bdDD ds54 2sbc cBBb bbbb b...",
        "...b Dddb cdDD ds54 3sBC ccBB bccC b...",
        "...b d..b cdDD ds55 3sBC ccBB b..c b...",
        "...b C..b dDDD s554 2sbC CcBB b..B b...",
        "...b cCCb ccCd s453 1sbc BBBB bBBB b...",
        "...b bbbb cddD ds43 1sbC ccBB bbbb b...",
        ".... ...b cddD dCss sbCc ccBB b... ....",
        ".... ...b cddD dCcB BBCc ccBB b... ....",
        ".... ...b cddD dCCC CCcc ccBB b... ....",
        ".... ...b cddD dCCC CCcc ccBB b... ....",
        ".... sssb cdDD DCCC CCcc cBBB bsss ....",
        "...s 554s sssD dCCC CCcc Bsss s211 s...",
        "..s5 W554 544s sssC ccss s322 2211 1s..",
        "..s5 WW55 5444 433s ss33 2222 1111 1s..",
        "..s4 5555 4444 3333 3322 2211 1111 1s..",
        "..s2 3444 4333 3322 2222 1111 1111 ss..",
        "...s s223 3322 2221 1111 1111 11ss T...",
        ".... Tsss ssss ssss ssss ssss ssTT ....",
        ".... ...T TTTT tttt tttt TTTT T... ....",
        ".... .... .... .... .... .... .... ....",
    ]
    return render_grid(32, 32, rows, legend)


def make_ice_festival_penguin():
    legend = {
        "g": c("glass", 0),
        "1": c("glass", 1),
        "2": c("glass", 2),
        "3": c("glass", 3),
        "4": c("glass", 4),
        "5": c("glass", 5),
        "6": c("glass", 6),
        "W": c("coolwhite", 5),
        "p": c("tile", 0),
        "P": c("tile", 1),
        "q": c("tile", 2),
        "Q": c("tile", 3),
        "r": c("tile", 4),
        "R": c("tile", 5),
        "L": c("tile", 6),
    }
    rows = [
        ".... .... .... .... .... .... .... ....",
        ".... .... .... gggg gggg .... .... ....",
        ".... .... ...g 66WW 6655 g... .... ....",
        ".... .... ..g6 WW66 6554 4g.. .... ....",
        ".... .... ..g6 6665 5544 3g.. .... ....",
        ".... .... ..g5 5666 5443 2g.. .... ....",
        ".... .... ..g4 g4W6 653g 2g.. .... ....",
        ".... .... ..g4 1366 5321 2g.. .... ....",
        ".... .... ..g4 4325 3122 1g.. .... ....",
        ".... .... .g54 3321 1222 11g. .... ....",
        ".... .... g554 4333 3222 211g .... ....",
        ".... ..g6 5544 3333 3322 2112 3g.. ....",
        ".... .g65 g543 3WW6 6662 221g 32g. ....",
        ".... g653 g543 W666 6665 221g 232g ....",
        "...g 64g. g543 W666 6665 221g .g32 g...",
        "..g6 4g.. g543 6666 6665 221g ..g3 1g..",
        "..g5 3g.. g443 6666 6665 221g ..g2 1g..",
        "..g3 g... g433 6666 6655 211g ...g 1g..",
        "...g .... g433 6666 6655 211g .... g...",
        ".... pppp pg43 3666 6552 21gp pppp ....",
        ".... pRRR Rg33 2222 2211 11gP rrrp ....",
        ".... pRRR Rg65 4ggg ggg4 32gP Pqrp ....",
        ".... pRRR Rg54 3gPP PPg3 21gP Pqrp ....",
        ".... pRRR RRgg ggPP PPgg ggPP rrrp ....",
        ".... pLLL LLLL LLLL LLLR RRRR rrrp ....",
        ".... prrr rrrr QQQQ QQQQ qqqq qqqp ....",
        ".... prrq PPPP PPPP PPPP PPPq qqqp ....",
        ".... prrQ rrrr QQQQ QQQq qqqq qqqp p...",
        ".... pQQQ QQQQ qqqq qqqP PPPP PPPp p...",
        ".... pppp pppp pppp pppp pppp pppp P...",
        ".... .PPP pppp pppp pppp pppp pppP ....",
        ".... .... .... .... .... .... .... ....",
    ]
    return render_grid(32, 32, rows, legend)


def make_winter_felt_slipper_basket():
    legend = {
        "r": c("red", 0),
        "1": c("red", 1),
        "2": c("red", 2),
        "3": c("red", 3),
        "4": c("red", 4),
        "5": c("red", 5),
        "c": c("cream", 0),
        "C": c("cream", 2),
        "f": c("cream", 4),
        "F": c("cream", 5),
        "W": c("cream", 6),
        "w": c("darkwood", 0),
        "d": c("darkwood", 1),
        "D": c("darkwood", 2),
        "k": c("darkwood", 3),
        "K": c("darkwood", 4),
        "m": c("darkwood", 5),
        "M": c("wood", 4),
        "s": c("ink", 0),
        "S": c("ink", 1),
    }
    rows = [
        ".... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... ....",
        ".... .... rrrr r... .... .... .... ....",
        ".... ..rr 5544 3rr. ...r rrrr .... ....",
        ".... .r55 4424 332r .rr5 5443 rr.. ....",
        ".... .r54 4423 332r r554 4233 22r. ....",
        ".... .r44 4323 321r r544 3233 21r. ....",
        ".... wr44 3WWW Ff2r r444 3233 21rw ....",
        "...w mr43 WWFF FF2r r43W WFFf 32rw w...",
        "..wM dr4W WFFF ff2r r43W WFFF 32rd kw..",
        "..wm dr4W Frr1 fC2r r4WF FFFf f2rd Dw..",
        ".wMm wd5W Fr11 fC2r r4WF rr1f C2rd Dkw.",
        ".wKm dd5W F11C fC2r r4WF r11f C2rd Dkw.",
        ".wmK dw4F FffF CC2r r4WF 11Cf C2rd Dkw.",
        ".wKm wr54 cFFF C32r r4FF ffFC C2rw dDw.",
        ".wmK wr55 4ccC c32r r44c FFFC 32rw Dkw.",
        ".wMK wr55 4443 332r r544 ccCc 32rw Dkw.",
        "..wM Kmw4 4433 321r r544 4332 1wkD Dw..",
        "..wK kmKm wwww 321r r443 wwww kDkD Dw..",
        "..wd KkmK mKmk wwww wwww kDkD kDdd dw..",
        "...w wwdd mKmK mKmK kDkD kDdd dwww ....",
        "...w MKdw wddd dddd dddd ddww dDkw ....",
        "...w mKdw mKdm KdkK dkDd kDdw Dddw ....",
        ".... wdMm dKmd KkdK dDkd Dddk dddw ....",
        ".... wmKd mKdk KdkD dkDd DddD dddw ....",
        ".... .wdK mdKk dKdk dDkd DddD ddw. ....",
        ".... ..wm KdmK dkKd kDdk DdDd dw.. ....",
        ".... ..ss wwww wwww wwww wwww ss.. ....",
        ".... ...S ssss ssss ssss ssss S... ....",
        ".... .... ..SS ssss ssss SS.. .... ....",
        ".... .... .... .... .... .... .... ....",
    ]
    return render_grid(32, 32, rows, legend)


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-crusted-milk-churn", (32, 32), make_snow_crusted_milk_churn()),
        ("fa-ice-festival-penguin", (32, 32), make_ice_festival_penguin()),
        ("fa-winter-felt-slipper-basket", (32, 32), make_winter_felt_slipper_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()