#!/usr/bin/env python3
"""Generate 5 modular parts for de-bazaar2 (4 upper vendor overlays + 1 courtyard seating snap).

Strictly writes only inside the scratch wave2b_draw/de_bazaar2 folder and verifies every PNG
against desert_east/palette.json via building_gen.palette.verify_part_image (pv=0, av=0, pure_black=0).
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Mapping

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-ebddb79b-1cf492a9db981dab")
REPO_HARNESS = REPO_ROOT / "harness" / "building-gen"
if str(REPO_HARNESS) not in sys.path:
    sys.path.insert(0, str(REPO_HARNESS))

from building_gen.palette import LoadedPalette, load_palette, pixel_sha256, verify_part_image

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "chipsets" / "desert_east" / "palette.json"
OUT_DIR = Path(__file__).resolve().parent
PARTS_DIR = OUT_DIR / "parts"


def build_color_tokens(pal: LoadedPalette) -> dict[str, tuple[int, int, int, int]]:
    """Map single ASCII characters to exact RGBA colors from desert_east/palette.json."""
    r = pal.ramps

    def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
        rgb = r[ramp][idx]
        assert rgb != (0, 0, 0), f"Forbidden pure black in {ramp}[{idx}]"
        assert rgb in pal.allowed_rgb, f"Color {rgb} not in allowed_rgb"
        return (rgb[0], rgb[1], rgb[2], 255)

    return {
        ".": (0, 0, 0, 0),
        # Shadows & dark contours (NO #000000; non-ink0 so interior_dark0_ratio == 0.000)
        "s": c("purple", 0),   # #221835 deep cool-warm ground shadow umbra
        "z": c("purple", 1),   # #2d2041 soft outer courtyard shadow penumbra
        "k": c("magenta", 0),  # #30202e warm counter/ground contact shadow
        "m": c("red", 0),      # #411119 deep maroon-mahogany contour / dark date
        "M": c("red", 3),      # #5b1b1a dark walnut / deep crimson crease
        "p": c("magenta", 1),  # #6f1339 rich plum-berry silk shadow
        # Brass / Gold / Copper / Saffron / Flame
        "b": c("red", 10),     # #753325 dark antique bronze
        "B": c("amber", 0),    # #a15a1f shaded brass / dark amber-bronze
        "c": c("amber", 3),    # #bc681e mid burnished copper
        "C": c("amber", 4),    # #ce7410 bright copper / deep saffron
        "g": c("amber", 6),    # #c9912c antique brass mid
        "G": c("amber", 8),    # #d4962a warm polished golden brass
        "a": c("amber", 10),   # #e79a26 radiant saffron / amber tea glow
        "A": c("amber", 11),   # #f2b71d pure bright gold / saffron peak
        "Y": c("amber", 21),   # #f2ca61 gold specular / amber lantern glass
        "F": c("amber", 36),   # #f5dea2 pale golden flame glow
        "W": c("amber", 49),   # #fbf3e0 white-gold lantern core / pinpoint specular
        # Burlap / Carved Wood / Sandstone / Ivory
        "w": c("red", 18),     # #814a39 dark carved wood / deep burlap fold
        "u": c("red", 20),     # #8d5031 carved wood mid-dark / glossy date
        "U": c("amber", 7),    # #ac7751 burlap sack shade / carved wood mid
        "j": c("amber", 13),   # #c8925a warm woven burlap / sandstone tan
        "J": c("amber", 23),   # #d1ad86 lit burlap / light sandstone
        "h": c("amber", 29),   # #e3cda0 pale burlap rim / carpet fringe shade
        "H": c("amber", 34),   # #ead5ab cream carpet fringe / bright tan
        "I": c("amber", 42),   # #f1e6d0 ivory plate / silk fold highlight
        # Crimson / Paprika / Pomegranate / Rose Silk
        "r": c("red", 5),      # #711228 deep ruby-crimson border / pomegranate shade
        "R": c("red", 17),     # #991c27 classic Persian carpet crimson
        "v": c("red", 26),    # #b9293f vibrant jewel crimson (pouf, silk, carpet)
        "V": c("red", 32),     # #d35460 rose-crimson silk highlight
        "P": c("red", 34),     # #dd9387 soft rose-gold embroidery highlight
        "o": c("red", 12),     # #932a0b dark roasted paprika
        "O": c("red", 19),     # #ab3b13 rich red-orange paprika
        "x": c("red", 27),     # #bf3128 bright scarlet paprika
        "X": c("red", 28),     # #c85c34 spicy terracotta-paprika highlight
        "Z": c("red", 31),     # #d45e51 coral-vermilion specular
        # Turquoise / Emerald Herbs / Cyan Glass / Lapis Lazuli
        "t": c("cyan", 0),     # #0a3b48 deep dark teal contour
        "T": c("cyan", 1),     # #105660 shaded emerald-teal
        "e": c("cyan", 7),     # #1e8f8b rich emerald herb / teal glaze
        "E": c("cyan", 9),     # #229c96 mid turquoise
        "q": c("cyan", 12),    # #2bd9b8 bright turquoise-emerald / glowing cyan
        "Q": c("cyan", 14),    # #49d1b8 luminous jade-turquoise highlight
        "y": c("cyan", 15),    # #6ad3d6 sky-cyan glass / turquoise cup rim
        "K": c("cyan", 17),    # #85ddc2 bright mint-herb tip
        "L": c("cyan", 20),    # #d6f0e9 pale cyan lantern core / glass sparkle
        "n": c("blue", 0),     # #172e5e deep lapis lazuli dark
        "N": c("blue", 1),     # #204077 rich lapis blue mid
        "l": c("blue", 2),     # #2b5390 bright lapis lazuli silk / carpet star
    }


# 1. de-bazaar2-ov-spices.png (16x32, transparent upper)
# - y=3..7: small hanging brass scale
# - y=10..17: 3 overflowing open burlap/brass spice bowls (crimson paprika, golden saffron,
#             turquoise/emerald herbs) on counter (y=14..17), 1px contact shadow at y=17
# - y=18: empty (bright front lip visible)
# - y=23..30: open burlap spice sack resting on ground
OV_SPICES = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    ".......gY.......",  # 3  hanging brass hook
    "....gGAYYAGg....",  # 4  ornate balance beam
    "....b..gB..b....",  # 5  chains + center pointer
    "...b.b....b.b...",  # 6  split pan chains
    "...gYG....GYg...",  # 7  gleaming brass scale pans
    "................",  # 8
    "................",  # 9
    ".......YA.......",  # 10 golden saffron peak
    "..xXo..aYA..qK..",  # 11 paprika, saffron & emerald herb peaks
    ".xZXOoaYAaCQqEe.",  # 12 overflowing conical spice mounds
    ".oXxOoCaAaBqQeT.",  # 13 rich spice bases nestled in rims
    ".hJxoUGYaAGhJqU.",  # 14 rolled burlap rims (L/R) & brass bowl rim (C)
    ".JjJUUgGYGgJjUU.",  # 15 rounded burlap & hammered brass bowls
    "..UwU.bBgBbUwU..",  # 16 bowl bases on counter
    "..kkk..kkk.kkk..",  # 17 1px counter contact shadow
    "................",  # 18 counter bright front lip (kept 100% clear)
    "................",  # 19
    "................",  # 20
    "................",  # 21
    "................",  # 22
    "....whJJHhw.....",  # 23 open burlap spice sack rolled mouth
    "...whZXxYahw....",  # 24 vibrant paprika-saffron spice inside open mouth
    "...wJhxOoJhw....",  # 25 rolled cuff collar
    "....mbbGbbm.....",  # 26 tied twine cord & brass tag
    "...wJJJjJJUw....",  # 27 plump woven burlap sack belly
    "...wjUjjjUUm....",  # 28 burlap weave & crease
    "....mwwwwwm.....",  # 29 heavy sack base
    "....kkkkkkk.....",  # 30 1px ground contact shadow
    "................",  # 31
]

# 2. de-bazaar2-ov-carpets.png (16x32, transparent upper)
# - y=2..12: ornate crimson/gold/cyan woven Persian carpet hanging vertically in back
# - y=12..17: stacked folded silk bolts on counter, 1px contact shadow at y=17
# - y=18..20: empty (y=18 bright front lip visible)
# - y=21..30: 2 upright rolled colorful carpets leaning in front
OV_CARPETS = [
    "................",  # 0
    "................",  # 1
    ".YgGAAAAAAAAYgY.",  # 2  brass hanging rod with golden finials
    "..rRRRRRRRRRRr..",  # 3  Persian carpet upper crimson selvedge
    "..RGYqNNNNqYGR..",  # 4  gold/cyan corner stars & lapis border
    "..RqNvvAAvvNqR..",  # 5  crimson field & upper gold medallion
    "..RNvAYqqYAvNR..",  # 6  ornate gold-and-cyan diamond medallion
    "..RNvAqLWqAvNR..",  # 7  luminous cyan/ivory medallion center
    "..RNvAYqqYAvNR..",  # 8  lower diamond medallion
    "..RqNvvAAvvNqR..",  # 9  crimson field
    "..RGYqNNNNqYGR..",  # 10 lower gold/cyan/lapis guard border
    "..mrrrrrrrrrrm..",  # 11 lower maroon selvedge
    "..Hh..yQqqEe....",  # 12 left hanging fringe + top turquoise silk bolt
    ".....yLqqYAeT...",  # 13 turquoise silk bolt with gold brocade band
    "..vVVvYp.AYYGg..",  # 14 stacked jewel-crimson bolt & golden silk bolt
    ".rvVPIvr.gAYaCb.",  # 15 rolled silk fold ends showing ivory/gold wraps
    ".mrrrrpm.NlNNnm.",  # 16 crimson & lapis-blue bottom bolts on counter
    "..kkkkkkkkkkkk..",  # 17 1px counter contact shadow
    "................",  # 18 counter bright front lip (kept 100% clear)
    "................",  # 19
    "................",  # 20
    "...mHIhm........",  # 21 left rolled Persian carpet spiral top
    "...mhrvm.tHIht..",  # 22 left spiral core; right rolled carpet spiral top
    "...mRvVm.thqEt..",  # 23 left crimson roll; right turquoise spiral core
    "...mGYAm.tEqQt..",  # 24 left gold motif band; right turquoise body
    "...mRqqm.nlYYn..",  # 25 left cyan star band; right lapis-gold band
    "...mUbbm.mRvVm..",  # 26 left leather tie strap; right crimson band
    "...mRvVm.mUbbm..",  # 27 left crimson body; right tie strap
    "...mGYAm.tEqQt..",  # 28 woven lower borders
    "...mHhHm.tHhHt..",  # 29 knotted cream fringes touching ground
    "...kkkkk.kkkkk..",  # 30 1px ground contact shadow
    "................",  # 31
]

# 3. de-bazaar2-ov-lanterns.png (16x32, transparent upper)
# - y=2..9: cluster of 2 glowing filigree brass hanging lanterns (amber & cyan glass glow)
# - y=11..17: ornate Genie-style curved brass oil lamp & copper ewer pitcher on counter
# - y=18..22: empty (y=18 bright front lip visible)
# - y=23..30: tall fluted brass urn with crimson-gold cloisonne band on ground
OV_LANTERNS = [
    "................",  # 0
    "................",  # 1
    "....g......g....",  # 2  brass suspension chains
    "...bGb....bgb...",  # 3  left dome cap; right longer chain
    "..gGYGg..gGYGg..",  # 4  pierced filigree brass lantern roofs
    "..BYWYB..TeLeT..",  # 5  left radiant amber core; right glowing cyan core
    "..BaYaB..TqLqT..",  # 6  left warm amber glass; right turquoise glass
    "..gGYGg..TeqeT..",  # 7  left brass base cup; right lower cyan glass
    "....B....gGYGg..",  # 8  left finial drop; right brass base cup
    "...........B....",  # 9  right lantern bottom finial drop
    "................",  # 10
    "...........YA...",  # 11 tall copper ewer spire lid finial
    ".W...gA...cCCb..",  # 12 tiny lamp spout flame, Genie ruby-gold lid, ewer rim
    ".aY..vG..c.Cb.c.",  # 13 flame base, lid jewel, ewer curved spout/neck/handle
    "..GYgYYGg.cCCbc.",  # 14 curved Genie oil lamp body + ring handle; ewer shoulder
    "...BGaAGb.cCaCb.",  # 15 golden Genie lamp belly; hammered copper ewer belly
    "....gGGg...bCb..",  # 16 pedestal feet resting on counter
    "....kkkk...kkk..",  # 17 1px counter contact shadow
    "................",  # 18 counter bright front lip (kept 100% clear)
    "................",  # 19
    "................",  # 20
    "................",  # 21
    "................",  # 22
    ".....mgYGgm.....",  # 23 tall brass urn flared rim
    "....mb.GA.bm....",  # 24 twin curved ear handles & polished neck
    "....mgGYYGgm....",  # 25 broad gadrooned brass shoulder
    "....mrvVVvrm....",  # 26 ruby-crimson cloisonne enamel belly band
    "....mBGYaGBm....",  # 27 fluted golden-brass lower belly
    ".....mBGaBm.....",  # 28 tapered urn base
    ".....mgGGbm.....",  # 29 flared brass pedestal foot
    ".....kkkkkk.....",  # 30 1px ground contact shadow
    "................",  # 31
]

# 4. de-bazaar2-ov-tea.png (16x32, transparent upper)
# - y=3..7: small hanging beaded Moroccan lamp
# - y=10..17: polished brass tea samovar/teapot + tiny turquoise & amber tea glasses
#             + plate of dates/pomegranates on counter (1px contact shadow at y=17)
# - y=18..23: empty (y=18 bright front lip visible)
# - y=24..29: low carved Arabian stool in front
OV_TEA = [
    "................",  # 0
    "................",  # 1
    "................",  # 2
    ".......gG.......",  # 3  hanging hook
    "......bGYb......",  # 4  pierced brass lamp dome
    ".....gYWWYg.....",  # 5  warm glowing lamp core
    "......Baab......",  # 6  filigree lower ring
    ".....q.YY.q.....",  # 7  dangling turquoise & gold glass beads
    "................",  # 8
    "................",  # 9
    "...YA...........",  # 10 brass tea samovar finial spire
    "..gYYg..........",  # 11 domed samovar crown
    ".g.GAbg.........",  # 12 curved spout tip, neck & upper handle loop
    ".GYWa.g.....vZ..",  # 13 gleaming samovar belly + open C-handle; pomegranate crown
    "..BGaBgLyWYmvZr.",  # 14 samovar waist + handle join; cyan & amber glasses; date + pomegranate
    "..gYYg.qeaCmuvr.",  # 15 samovar base bell; jewel tea glasses; dates & pomegranates
    "..bGGb.gGGgIHHJ.",  # 16 samovar foot; brass saucer; ivory/gold fruit plate
    "..kkkk.kkkkkkkk.",  # 17 1px counter contact shadow
    "................",  # 18 counter bright front lip (kept 100% clear)
    "................",  # 19
    "................",  # 20
    "................",  # 21
    "................",  # 22
    "................",  # 23
    "....mGvvVvGm....",  # 24 low carved stool inlaid crimson-and-gold seat top
    "....mUJJGGUm....",  # 25 carved wood seat rail with brass studs
    "....muwmmwum....",  # 26 mashrabiya arched cutout apron
    "....mw....wm....",  # 27 turned carved wood legs
    "....mb....bm....",  # 28 tapered stool feet
    "....kk....kk....",  # 29 ground contact shadow under feet
    "................",  # 30
    "................",  # 31
]

# 5. de-bazaar2-seat-rugs.png (32x32, lower courtyard snap)
# - 3/4 orthographic Arabian bazaar outdoor tea nook:
#   - ornate patterned crimson-and-gold woven carpet mat (x=2..29, y=10..28)
#   - low octagonal carved brass tea tray table in center (x=12..19, y=14..22)
#     holding polished brass teapot (x=13..16, y=12..18) & 2 glowing tea glasses
#   - flanked by 2 squat plush embroidered crimson/cyan floor cushions (poufs, 7x6)
#   - soft dark ground shadow (NO #000000)
SEAT_RUGS = [
    "................................",  # 0
    "................................",  # 1
    "................................",  # 2
    "................................",  # 3
    "................................",  # 4
    "................................",  # 5
    "................................",  # 6
    "................................",  # 7
    "................................",  # 8
    "................................",  # 9
    "..HmrrrrrrrrrrrrrrrrrrrrrrrrmH..",  # 10 carpet top maroon selvedge & corner fringes (x=2..29)
    "..zrGYGNNqYGGGGYYGGGGYqNNGYGrzz.",  # 11 upper gold/lapis/cyan geometric border
    "..HRGNRvvRRRRmbYYbmRRRRvvRNGRHz.",  # 12 crimson field + brass teapot finial spire
    "..zRNvAqYvRRmbYWWAbmRRvYqAvNRzz.",  # 13 corner gold stars + domed brass teapot lid
    "..HRGNRvvRRRmbGAAgbmRRRvvRNGRHz.",  # 14 octagonal brass tray upper gold rim + teapot neck
    "..zRNRtqqqtmbcYWAgebmrvvvvrNRzz.",  # 15 L cyan pouf top; tray + gleaming teapot; R crimson pouf top
    "..HRGtQyyQtbGYAAgLyGbrVPPVrGRHz.",  # 16 L pouf plush top; teapot belly + cyan glass; R pouf plush top
    "..zRNeqWWqebBgbGGqegbvPYWPvNRzz.",  # 17 L pouf gold tuft; teapot foot + cyan glass; R pouf gold tuft
    "..HRNeqYYqebBcWYaaCgbvPYYPvNRHz.",  # 18 pouf gold embroidery; amber glass on engraved brass tray
    "..zRNtGYeGtmbGYaCYGbmrGvYGrNRzz.",  # 19 gold cord pouf piping; octagonal tray lower gold rim
    "..HRNtTqeTtRmbGYYgbmRrVpVprNRHz.",  # 20 plump 3/4 pleated pouf sides; carved brass tray apron
    "..zRNRttttRRRmbmmbmRRRrpprRNRzz.",  # 21 pouf rounded bases; brass tray feet & arch shadow
    "..HRGRmkkkmRRkmmmmkRRmkkkmRGRHz.",  # 22 soft contact shadows of poufs & brass table on carpet
    "..zRNvvRRRRvvvRYYRvvvRRRRvvNRzz.",  # 23 Persian crimson carpet field & central gold star
    "..HRNvAqYAvvRRvqqvRRvvAYqAvNRHz.",  # 24 symmetric cyan-and-gold arabesque medallions
    "..zRNvvRRRRvvvRYYRvvvRRRRvvNRzz.",  # 25 Persian crimson pile weave
    "..HRGNRvvRRRRRvAAvRRRRRvvRNGRHz.",  # 26 inner crimson & gold guard stripe
    "..zrGYGNNqYGGGGYYGGGGYqNNGYGrzz.",  # 27 lower gold/lapis/cyan geometric border
    "..jmrrrrrrrrrrrrrrrrrrrrrrrrmjz.",  # 28 thick woven maroon carpet front edge (y=28)
    "...zzzzsssssssssssssssssssszzzz.",  # 29 soft dark courtyard ground shadow (NO #000000)
    "................................",  # 30
    "................................",  # 31
]


def render_grid(
    rows: list[str],
    tokens: Mapping[str, tuple[int, int, int, int]],
    w: int,
    h: int,
) -> Image.Image:
    if len(rows) != h:
        raise ValueError(f"Expected {h} rows, got {len(rows)}")
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    for y, row in enumerate(rows):
        if len(row) != w:
            raise ValueError(f"Row {y} length {len(row)} != {w}: {row!r}")
        for x, ch in enumerate(row):
            if ch not in tokens:
                raise KeyError(f"Unknown token {ch!r} at ({x}, {y})")
            arr[y, x] = tokens[ch]
    return Image.fromarray(arr, mode="RGBA")


def assert_overlay_zones(name: str, im: Image.Image) -> None:
    """Enforce shared bay-m alignment zones for 16x32 transparent upper overlays."""
    arr = np.asarray(im)
    assert arr.shape == (32, 16, 4), f"{name}: bad shape {arr.shape}"
    alpha = arr[:, :, 3]
    assert int(alpha[0:2, :].sum()) == 0, f"{name}: y=0..1 must be empty!"
    assert int(alpha[18, :].sum()) == 0, f"{name}: y=18 front lip must be empty!"
    assert int(alpha[:, 0].sum()) == 0, f"{name}: x=0 must be empty (x=1..14 safe zone)!"
    assert int(alpha[:, 15].sum()) == 0, f"{name}: x=15 must be empty (x=1..14 safe zone)!"


def assert_seat_zones(name: str, im: Image.Image) -> None:
    """Enforce 32x32 courtyard rug seating dimensions and bounds."""
    arr = np.asarray(im)
    assert arr.shape == (32, 32, 4), f"{name}: bad shape {arr.shape}"
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 0)
    assert ys.min() == 10 and ys.max() == 29, f"{name}: unexpected y span {ys.min()}..{ys.max()}"
    assert xs.min() == 2 and xs.max() == 30, f"{name}: unexpected x span {xs.min()}..{xs.max()}"


def make_mock_sandstone_bay(pal: LoadedPalette) -> Image.Image:
    """Create a 16x32 mock Arabian sandstone stall counter backdrop matching bay-m geometry."""
    r = pal.ramps
    arr = np.zeros((32, 16, 4), dtype=np.uint8)

    def fill_rows(y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        arr[y0:y1, :, :3] = rgb
        arr[y0:y1, :, 3] = 255

    # Upper canopy valance shadow & shaded alcove (y=0..13)
    fill_rows(0, 1, r["purple"][0])    # #221835 upper valance shadow
    fill_rows(1, 2, r["magenta"][0])   # #30202e beam shadow
    fill_rows(2, 14, r["purple"][1])   # #2d2041 deep shaded bazaar niche
    arr[2:14, 0, :3] = r["red"][20]    # #8d5031 side post
    arr[2:14, 15, :3] = r["red"][20]

    # Flat sandstone counter top (y=14..17)
    fill_rows(14, 15, r["red"][21])    # #8c5334 back counter trim
    fill_rows(15, 16, r["amber"][28])  # #e4cb9c back sandstone slab
    fill_rows(16, 17, r["amber"][34])  # #ead5ab mid sandstone slab
    fill_rows(17, 18, r["amber"][32])  # #efd1a0 front sandstone slab

    # Bright sandstone front lip at y=18 (must stay 100% visible under overlays!)
    fill_rows(18, 19, r["amber"][45])  # #f7ecd9 bright carved front lip

    # Carved sandstone counter fascia with zellij tile band (y=19..28) + plinth (y=29..31)
    fill_rows(19, 20, r["red"][3])     # #5b1b1a under-lip shadow
    fill_rows(20, 28, r["amber"][23])  # #d1ad86 sandstone fascia
    arr[21:26, 2:14, :3] = r["cyan"][9]
    arr[22:25, 4:12, :3] = r["cyan"][12]
    arr[23, 6:10, :3] = r["amber"][8]
    fill_rows(28, 29, r["red"][10])    # #753325 lower molding
    fill_rows(29, 31, r["amber"][28])  # #e4cb9c sandstone plinth
    fill_rows(31, 32, r["purple"][0])  # #221835 base shadow
    return Image.fromarray(arr, mode="RGBA")


def make_desert_courtyard_tile(pal: LoadedPalette, w: int, h: int) -> Image.Image:
    """Warm sandstone courtyard paver backdrop for previewing de-bazaar2-seat-rugs."""
    r = pal.ramps
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    arr[:, :, :3] = r["amber"][29]  # #e3cda0 warm desert sandstone
    arr[:, :, 3] = 255
    for y in range(h):
        for x in range(w):
            if y % 8 == 0 or ((x + (y // 8) * 8) % 16 == 0):
                arr[y, x, :3] = r["amber"][23]  # #d1ad86 sandstone paver joint
            elif (x * 5 + y * 3) % 13 == 0:
                arr[y, x, :3] = r["amber"][34]  # #ead5ab sun-bleached grain
    return Image.fromarray(arr, mode="RGBA")


def make_checker(w: int, h: int) -> Image.Image:
    arr = np.zeros((h, w, 4), dtype=np.uint8)
    c1 = (46, 42, 56, 255)
    c2 = (62, 56, 74, 255)
    for y in range(h):
        for x in range(w):
            arr[y, x] = c1 if ((x // 4) + (y // 4)) % 2 == 0 else c2
    return Image.fromarray(arr, mode="RGBA")


def build_preview_4x(
    pal: LoadedPalette,
    overlays: list[tuple[str, Image.Image]],
    seat_im: Image.Image,
    out_path: Path,
) -> None:
    """Render 4x nearest-neighbor composite preview showing mock sandstone counter + raw checker + rug seat."""
    cw, ch = 132, 78
    canvas = Image.new("RGBA", (cw, ch), (34, 24, 53, 255))  # #221835 palette dark purple frame
    bay_bg = make_mock_sandstone_bay(pal)

    # Top-left: 4 mock sandstone counter bays with vendor overlays (y=4..36)
    # Bottom-left: 4 raw vendor overlays on 4px transparency checkerboard (y=42..74)
    for idx, (_, ov_im) in enumerate(overlays):
        bx = 4 + idx * 18
        comp = bay_bg.copy()
        comp.alpha_composite(ov_im)
        canvas.paste(comp, (bx, 4))

        chk = make_checker(16, 32)
        chk.alpha_composite(ov_im)
        canvas.paste(chk, (bx, 42))

    # Top-right: de-bazaar2-seat-rugs on desert sandstone courtyard (x=82..126, y=4..38)
    court_bg = make_desert_courtyard_tile(pal, 44, 34)
    court_bg.alpha_composite(seat_im, (6, 1))
    canvas.paste(court_bg, (82, 4))

    # Bottom-right: de-bazaar2-seat-rugs on checkerboard (x=82..126, y=41..75)
    chk_seat = make_checker(44, 34)
    chk_seat.alpha_composite(seat_im, (6, 1))
    canvas.paste(chk_seat, (82, 41))

    preview_4x = canvas.resize((cw * 4, ch * 4), resample=Image.Resampling.NEAREST)
    preview_4x.save(out_path)


def main() -> None:
    PARTS_DIR.mkdir(parents=True, exist_ok=True)
    pal = load_palette(PALETTE_PATH)
    tokens = build_color_tokens(pal)

    overlay_specs = [
        ("de-bazaar2-ov-spices.png", OV_SPICES),
        ("de-bazaar2-ov-carpets.png", OV_CARPETS),
        ("de-bazaar2-ov-lanterns.png", OV_LANTERNS),
        ("de-bazaar2-ov-tea.png", OV_TEA),
    ]

    rendered_overlays: list[tuple[str, Image.Image]] = []
    all_paths: list[Path] = []

    for fname, grid in overlay_specs:
        im = render_grid(grid, tokens, 16, 32)
        assert_overlay_zones(fname, im)
        out_p = PARTS_DIR / fname
        im.save(out_p)
        rendered_overlays.append((fname, im))
        all_paths.append(out_p)

    seat_im = render_grid(SEAT_RUGS, tokens, 32, 32)
    assert_seat_zones("de-bazaar2-seat-rugs.png", seat_im)
    seat_path = PARTS_DIR / "de-bazaar2-seat-rugs.png"
    seat_im.save(seat_path)
    all_paths.append(seat_path)

    print(f"Loaded palette '{pal.name}' from {PALETTE_PATH} ({len(pal.allowed_rgb)} allowed colors)")
    all_ok = True
    for p in all_paths:
        rep = verify_part_image(p, pal)
        sha = pixel_sha256(Image.open(p))[:16]
        print(
            f"VERIFY {p.name:28s} | ok={rep.ok} | {rep.width}x{rep.height} | "
            f"opaque={rep.opaque_pixels:3d} | colors={rep.unique_colors:2d} | "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"pure_black={rep.pure_black_pixels} dark0={rep.interior_dark0_ratio:.3f} | "
            f"sha256={sha} | errors={list(rep.errors)}"
        )
        if not rep.ok:
            all_ok = False

    preview_path = OUT_DIR / "preview_b_4x.png"
    build_preview_4x(pal, rendered_overlays, seat_im, preview_path)
    print(f"PREVIEW {preview_path} ({preview_path.stat().st_size} bytes)")

    if not all_ok:
        sys.exit(1)


if __name__ == "__main__":
    main()
