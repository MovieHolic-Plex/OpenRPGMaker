#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Fallen Star P2 Wave 9:
Interior Props A (`atlas_biome_interior`, 6 sprites, 1x RGBA PNGs).

Target sprites:
  1. fs-p2-hi-keg-rack.png        (32x32, 2x2)
  2. fs-p2-hi-display-potion.png  (16x16, 1x1)
  3. fs-p2-hi-globe.png           (16x32, 1x2)
  4. fs-p2-hi-stone-bench.png     (32x16, 2x1)
  5. fs-p2-hi-firewood-bundle.png (16x16, 1x1)
  6. fs-p2-hi-firewood-rack.png   (16x32, 1x2)

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Constraints:
  - palette_violations == 0
  - alpha_violations == 0 (alpha strictly 0 or 255)
  - pure_black (#000000) == 0
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"


def load_palette(path: Path) -> set[tuple[int, int, int]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    for colors in data["ramps"].values():
        for hex_str in colors:
            h = hex_str.lstrip("#")
            allowed.add((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)))
    return allowed


def hex_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# Exact locked tokens from fable-city.json
PAL: dict[str, tuple[int, int, int, int] | None] = {
    "..": None,
    # Deep warm umber, charcoal, and contact floor shadows (no #000000)
    "D0": hex_rgba("#140c14"),  # darkwood[0]
    "D1": hex_rgba("#22141c"),  # darkwood[1]
    "D2": hex_rgba("#331e22"),  # darkwood[2]
    "D3": hex_rgba("#462a28"),  # darkwood[3]
    "D4": hex_rgba("#5c3a30"),  # darkwood[4]
    "D5": hex_rgba("#744e3c"),  # darkwood[5]
    "K0": hex_rgba("#14121f"),  # kuro[0]
    "K1": hex_rgba("#201e30"),  # kuro[1]
    "K2": hex_rgba("#2f2e42"),  # kuro[2]
    "A0": hex_rgba("#1c1a2c"),  # asphalt[0]
    "A1": hex_rgba("#2a2838"),  # asphalt[1]
    # Oak, cedar, and turned mahogany ramps
    "W0": hex_rgba("#1e1420"),  # wood[0]
    "W1": hex_rgba("#33202a"),  # wood[1]
    "W2": hex_rgba("#4a2e2c"),  # wood[2]
    "W3": hex_rgba("#633f2e"),  # wood[3]
    "W4": hex_rgba("#7e5536"),  # wood[4]
    "W5": hex_rgba("#9b6f44"),  # wood[5]
    "W6": hex_rgba("#b88c5c"),  # wood[6]
    "C2": hex_rgba("#7a543e"),  # cedar[2]
    "C3": hex_rgba("#9a7048"),  # cedar[3]
    "C4": hex_rgba("#b88e5c"),  # cedar[4]
    "C5": hex_rgba("#d2ac78"),  # cedar[5]
    "C6": hex_rgba("#e6c898"),  # cedar[6]
    "M0": hex_rgba("#3c1e24"),  # floorwood[0]
    "M1": hex_rgba("#5c3020"),  # floorwood[1]
    "M2": hex_rgba("#804818"),  # floorwood[2]
    "M3": hex_rgba("#a4662c"),  # floorwood[3]
    "M4": hex_rgba("#c48a48"),  # floorwood[4]
    "M5": hex_rgba("#dcb070"),  # floorwood[5]
    # Cream / parchment / birch-oak cut end-grain & straw hemp rope
    "E2": hex_rgba("#ab9a78"),  # cream[2]
    "E3": hex_rgba("#cdbd92"),  # cream[3]
    "E4": hex_rgba("#e4d6a8"),  # cream[4]
    "E5": hex_rgba("#f2e8c4"),  # cream[5]
    "E6": hex_rgba("#faf3dc"),  # cream[6]
    "H1": hex_rgba("#5f5230"),  # straw[1]
    "H2": hex_rgba("#857644"),  # straw[2]
    "H3": hex_rgba("#aa9c5c"),  # straw[3]
    "H4": hex_rgba("#cabe7c"),  # straw[4]
    # Wrought iron & steel
    "S0": hex_rgba("#1c1c2c"),  # steel[0]
    "S1": hex_rgba("#30303f"),  # steel[1]
    "S2": hex_rgba("#484a58"),  # steel[2]
    "S3": hex_rgba("#646874"),  # steel[3]
    "S4": hex_rgba("#848a92"),  # steel[4]
    "S5": hex_rgba("#a8aeb0"),  # steel[5]
    "S6": hex_rgba("#cdd2d0"),  # steel[6]
    # Sanctuary / castle carved pale-grey stone & glass speculars
    "P0": hex_rgba("#2a2640"),  # pavement[0]
    "P1": hex_rgba("#403a56"),  # pavement[1]
    "P2": hex_rgba("#5a546c"),  # pavement[2]
    "P3": hex_rgba("#767084"),  # pavement[3]
    "P4": hex_rgba("#948e98"),  # pavement[4]
    "P5": hex_rgba("#b2aca8"),  # pavement[5]
    "P6": hex_rgba("#cec8bc"),  # pavement[6]
    "N4": hex_rgba("#b0aaa6"),  # concrete[4]
    "N5": hex_rgba("#cdc8ba"),  # concrete[5]
    "N6": hex_rgba("#e6e2d0"),  # concrete[6]
    "Q4": hex_rgba("#c4cad6"),  # coolwhite[3]
    "Q5": hex_rgba("#eef2f2"),  # coolwhite[5]
    "Q6": hex_rgba("#fcfaf4"),  # white[6]
    # Antique brass & gold
    "Y0": hex_rgba("#4a3020"),  # yellow[0]
    "Y1": hex_rgba("#7a5420"),  # yellow[1]
    "Y2": hex_rgba("#aa8024"),  # yellow[2]
    "Y3": hex_rgba("#d4ac38"),  # yellow[3]
    "Y4": hex_rgba("#ecd060"),  # yellow[4]
    "Y5": hex_rgba("#f8eca0"),  # yellow[5]
    # Ruby red, sapphire blue, emerald green, and teal ocean
    "R0": hex_rgba("#3a1030"),  # red[0]
    "R1": hex_rgba("#641a30"),  # red[1]
    "R2": hex_rgba("#8e2a30"),  # red[2]
    "R3": hex_rgba("#b84434"),  # red[3]
    "R4": hex_rgba("#d86a44"),  # red[4]
    "R5": hex_rgba("#ee9a6a"),  # red[5]
    "B0": hex_rgba("#101a40"),  # blue[0]
    "B1": hex_rgba("#1c3068"),  # blue[1]
    "B2": hex_rgba("#2c4c90"),  # blue[2]
    "B3": hex_rgba("#4470b0"),  # blue[3]
    "B4": hex_rgba("#6c98cc"),  # blue[4]
    "B5": hex_rgba("#a0c0e0"),  # blue[5]
    "G0": hex_rgba("#0e2a2c"),  # green[0]
    "G1": hex_rgba("#164838"),  # green[1]
    "G2": hex_rgba("#247048"),  # green[2]
    "G3": hex_rgba("#3c9858"),  # green[3]
    "G4": hex_rgba("#68bc74"),  # green[4]
    "G5": hex_rgba("#a0dca0"),  # green[5]
    "T0": hex_rgba("#0c2a34"),  # teal[0]
    "T1": hex_rgba("#144a50"),  # teal[1]
    "T2": hex_rgba("#20706c"),  # teal[2]
    "T3": hex_rgba("#3c9888"),  # teal[3]
    "T4": hex_rgba("#6cbca0"),  # teal[4]
    "T5": hex_rgba("#a4dcc0"),  # teal[5]
}


def render_grid(name: str, rows: list[str], size: tuple[int, int]) -> Image.Image:
    w, h = size
    assert len(rows) == h, f"{name}: expected {h} rows, got {len(rows)}"
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        tokens = row.split()
        assert len(tokens) == w, f"{name} row {y}: expected {w} tokens, got {len(tokens)}"
        for x, tok in enumerate(tokens):
            if tok not in PAL:
                raise KeyError(f"{name} ({x},{y}): unknown token {tok!r}")
            rgba = PAL[tok]
            if rgba is not None:
                px[x, y] = rgba
    return im


def build_keg_rack() -> Image.Image:
    """
    fs-p2-hi-keg-rack.png (32x32, 2x2 tiles)
    Heavy oak tavern cellar keg rack holding two side-by-side horizontal wooden
    ale barrels on notched timber cradles/beams, dark wrought-iron hoops,
    protruding brass spigots on circular front heads, grounded in x=1..30, y=4..31.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 03
        ".. .. .. .. .. .. .. D0 D0 D0 D0 D0 .. .. .. .. .. .. .. .. D0 D0 D0 D0 D0 .. .. .. .. .. .. ..",  # 04 rear crown of both horizontal barrels
        ".. D0 D0 D0 .. D0 D0 C5 C6 C5 W6 W5 D0 D0 .. .. .. .. D0 D0 C5 C5 W6 W5 W4 D0 D0 .. D0 D0 D0 ..",  # 05 rack post caps + rear stave crown
        ".. D0 C6 C5 D0 K0 S4 S5 S6 S5 S4 S3 S2 K0 D0 D0 D0 D0 K0 S4 S5 S5 S4 S3 S2 S1 K0 D0 C5 W5 D0 ..",  # 06 3/4 post bevels + arched rear iron hoops
        ".. D0 W5 W4 K0 S4 S5 C5 C6 W5 C4 W4 S2 S1 K0 C4 W5 K0 S3 S4 C5 W6 W5 C4 W3 S2 S1 K0 W4 W3 D0 ..",  # 07 rear hoop flanks + oak staves + tie-beam
        ".. D0 W5 W3 D0 W5 C5 W4 E4 D2 W5 W4 W3 W2 D0 W2 W1 D0 W4 C5 W4 E4 D2 W4 W3 W3 W2 D0 W4 W2 D0 ..",  # 08 oak stave grain + top wooden bung plugs
        ".. D0 W4 W3 D0 W5 C6 W4 C5 W6 W5 W3 W4 W2 D0 D1 D0 D0 W5 C5 W4 C4 W5 W4 W3 W3 W2 D0 W3 W2 D0 ..",  # 09 sunlit 3/4 barrel backs (stave lines)
        ".. D0 W4 W2 K0 W4 W5 S5 S6 S5 S4 S3 W3 W2 K0 D1 D0 K0 W4 W5 S5 S5 S4 S3 S2 W3 W2 K0 W3 W2 D0 ..",  # 10 arched front wrought-iron hoop crowns
        ".. D0 W4 W2 K0 S4 S5 C5 C6 W6 C5 W4 S2 S1 K0 D1 D0 K0 S3 S4 C5 C5 W5 C4 W3 S2 S1 K0 W3 W1 D0 ..",  # 11 front iron hoop flanks + front stave rim
        ".. D0 W3 W2 D0 W5 C5 D1 D1 D1 D1 D1 W3 W2 D0 D1 D0 D0 W4 C4 D1 D1 D1 D1 D1 W3 W2 D0 W3 W1 D0 ..",  # 12 shadow crease behind raised front chime
        ".. D0 W3 W2 D0 D1 C5 C6 C6 C5 C5 C4 W4 D1 D0 D1 D0 D0 D1 C4 C5 C6 C5 C4 W5 W3 D1 D0 W2 W1 D0 ..",  # 13 circular barrel head upper chime bevel
        ".. D0 W3 W1 D0 C6 C5 W1 W1 W1 W1 W2 W4 W3 D0 D1 D0 D0 C5 C4 W1 W1 W1 W1 W2 W3 W2 D0 W2 W1 D0 ..",  # 14 recessed inner shadow under top chime
        ".. D0 W3 W1 D0 C5 W2 W5 W4 W5 W3 W4 W2 W3 D0 D1 D0 D0 C4 W2 W5 W4 W5 W3 W4 W2 W2 D0 W2 W1 D0 ..",  # 15 sunken vertical head planks upper
        ".. D0 W3 W1 D0 C5 W4 W5 W4 C4 W3 W4 W2 W3 D0 D1 D0 D0 C4 W4 W5 W3 C4 W3 W3 W2 W2 D0 W2 W1 D0 ..",  # 16 head planks mid
        ".. D0 W2 W1 D0 C4 W4 W5 Y4 Y5 Y3 W3 W2 W3 D0 D1 D0 D0 W5 W4 W4 Y4 Y5 Y3 W3 W2 W2 D0 W2 W1 D0 ..",  # 17 gleaming brass spigot T-handles
        ".. D0 W2 W1 D0 W5 W4 W3 Y1 Y4 Y2 W3 W2 W2 D0 D1 D0 D0 W4 W3 W3 Y1 Y4 Y2 W2 W2 W1 D0 W2 D1 D0 ..",  # 18 brass spigot collars & valve stems
        ".. D0 W2 W1 D0 W4 W4 W3 D1 Y5 Y3 W2 W1 W2 D0 W2 W1 D0 W4 W3 W2 D1 Y5 Y3 W2 W1 W1 D0 W2 D1 D0 ..",  # 19 protruding forward brass spouts
        ".. D0 W2 W1 D0 W3 W3 W2 D1 Y2 D0 W2 W1 W2 D0 C5 C4 D0 W3 W3 W2 D1 Y2 D0 W2 W1 W1 D0 W2 D1 D0 ..",  # 20 downward brass tap tips + center chock bevel
        ".. D0 W3 W2 C5 D0 W3 W4 W5 W4 W4 W3 W2 D0 C4 W5 W4 C4 D0 W3 W4 W4 W4 W3 W3 W2 D0 W4 W2 D1 D0 ..",  # 21 lower chime inner rim + notched wood chocks
        ".. D0 C5 C4 C4 C5 D0 D0 D0 D0 D0 D0 W4 W3 W5 W4 W3 W4 W3 D0 D0 D0 D0 D0 D0 W4 W3 C4 W3 W2 D0 ..",  # 22 barrel bottoms seated in V-cradle saddles
        ".. D0 S5 S4 C6 C6 C5 C5 W5 W5 C4 C5 C5 C6 C5 C5 C4 C5 C5 C4 W5 W5 C4 C4 C5 C5 C4 S4 S3 W3 D0 ..",  # 23 continuous 3/4 cradle beam top + iron brackets
        ".. D0 S4 S2 W5 W5 W4 W5 W4 C4 W4 W4 W5 W4 S5 S2 W4 W5 W4 W4 W3 W4 W4 W3 W4 W4 W3 S4 S1 W2 D0 ..",  # 24 heavy oak front cradle beam upper plank + bolts
        ".. D0 W3 W2 W3 W3 W4 W3 W3 W3 W2 W3 W3 W2 W3 W2 W3 W3 W2 W3 W3 W2 W2 W3 W2 W2 W2 W2 W1 W1 D0 ..",  # 25 heavy oak front cradle beam lower chamfer
        ".. D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 ..",  # 26 beam underside shadow edge
        ".. .. D0 W5 W4 D0 W2 W2 W2 W2 W1 W1 W1 D0 W5 W4 W3 D0 W2 W2 W1 W1 W1 W1 D1 D0 W4 W3 W2 D0 .. ..",  # 27 3 heavy timber legs + rear lower stretcher rail
        ".. .. D0 W5 W3 D0 D1 D1 D1 D1 D1 D1 D1 D0 W4 W3 W2 D0 D1 D1 D1 D1 D1 D1 D1 D0 W4 W3 W1 D0 .. ..",  # 28 timber legs + stretcher bottom shadow
        ".. .. D0 W4 W2 D0 A0 A0 A0 A0 A0 A0 A0 D0 W4 W3 W1 D0 A0 A0 A0 A0 A0 A0 A0 D0 W3 W2 W1 D0 A1 ..",  # 29 grounded oak feet + deep cellar shadow under rack
        ".. .. D0 D0 D0 D0 A0 A0 A1 A1 A1 A0 A0 D0 D0 D0 D0 D0 A0 A0 A1 A1 A1 A0 A0 D0 D0 D0 D0 D0 A0 ..",  # 30 leg base outlines + floor contact shadow
        ".. .. .. A1 A0 A0 A0 A1 .. .. .. .. A1 A0 A0 A0 A0 A0 A0 A1 .. .. .. .. A1 A0 A0 A0 A0 A0 A1 ..",  # 31 crisp soft-edged floor contact shadow
    ]
    return render_grid("fs-p2-hi-keg-rack", rows, (32, 32))


def build_display_potion() -> Image.Image:
    """
    fs-p2-hi-display-potion.png (16x16, 1x1 tile)
    Tabletop apothecary display of 3 jewel-like glass potion flasks (vivid ruby-red
    health bottle front-left, sapphire-blue mana flask front-right, emerald elixir
    vial center-back) with cork stoppers and crisp white specular glints sitting
    inside a tiny 3/4 dark mahogany tray. Clean silhouette in x=2..14, y=2..15.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. .. C5 C3 .. .. .. .. .. .. ..",  # 02 center-back elixir cork stopper
        ".. .. .. .. C5 C3 G0 Q5 Q4 G0 .. .. .. .. .. ..",  # 03 left ruby cork + center glass lip
        ".. .. .. .. K0 Q6 Q4 Q6 G4 G0 C5 C3 .. .. .. ..",  # 04 left glass lip + emerald neck + right cork
        ".. .. .. .. R0 Q5 R2 G5 G3 K0 Q6 Q4 K0 .. .. ..",  # 05 ruby neck + emerald meniscus + mana lip
        ".. .. .. R0 R5 R5 R3 R0 G4 B0 Q5 B3 B0 .. .. ..",  # 06 3/4 ruby meniscus + mana glass neck
        ".. .. .. R0 Q6 R4 R3 R0 G3 B0 B5 B5 B3 B0 .. ..",  # 07 ruby white glint + 3/4 mana meniscus
        ".. .. D0 R0 Q6 R3 R2 R0 G2 B0 Q6 B4 B2 B0 D0 ..",  # 08 tray rear corners + white specular glints
        ".. .. M4 R0 R4 R3 R1 R0 D2 B0 B4 B3 B1 B0 M1 ..",  # 09 rich jewel bellies + dark tray recess
        ".. .. M5 R0 R3 R2 R1 R0 D1 B0 B3 B2 B1 B0 D0 ..",  # 10 bottle bases nestled inside 3/4 tray bed
        ".. .. D0 M5 M4 M4 M4 Y4 Y3 M3 M3 M3 M2 M1 D0 ..",  # 11 3/4 front mahogany tray lip + brass plaque top
        ".. .. D0 M3 M2 M2 M1 Y3 Y1 M1 M1 M1 M0 D2 A0 ..",  # 12 carved dark mahogany tray front + brass label
        ".. .. D0 M1 M0 M0 D2 D2 D2 M0 M0 M0 D1 D0 A0 ..",  # 13 lower tray molding + cast right shadow
        ".. .. .. D0 D0 D0 D0 D0 D0 D0 D0 D0 D0 A0 A1 ..",  # 14 grounded tray base + floor contact shadow
        ".. .. .. A1 A0 A0 A0 A0 A0 A0 A0 A0 A0 A1 .. ..",  # 15 crisp contact shadow
    ]
    return render_grid("fs-p2-hi-display-potion", rows, (16, 16))


def build_globe() -> Image.Image:
    """
    fs-p2-hi-globe.png (16x32, 1x2 tiles)
    Antique brass-mounted world globe on a turned mahogany pedestal stand.
    Upper tile (y=2..16): tilted teal-blue & parchment-gold map sphere inside a
    curved antique brass meridian ring with crisp white specular highlight.
    Lower tile (y=16..31): brass saddle, slender turned mahogany baluster column,
    and flared 3/4 circular/tripod base with subtle floor shadow.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. Y3 Y5 Y4 Y1 .. .. .. .. .. ..",  # 02 brass north axis finial & meridian crown
        ".. .. .. .. Y3 Y4 Y2 T0 T0 T0 T0 .. .. .. .. ..",  # 03 curved brass meridian upper arc + sphere cap
        ".. .. .. Y4 Y3 T0 T4 T5 E5 E4 T2 T0 .. .. .. ..",  # 04 meridian + north sea & parchment continent
        ".. .. Y4 Y2 T0 T4 Q6 T5 E5 E4 E3 T2 T0 .. .. ..",  # 05 crisp white specular glint + northern landmass
        ".. .. Y5 Y2 T0 Q6 T4 E5 E6 E4 C4 T3 T1 T0 .. ..",  # 06 sunlit continent coast + curved meridian tick
        ".. .. Y4 Y1 T0 T4 T3 E4 E5 C4 T3 T2 T1 T0 .. ..",  # 07 mid-northern ocean & golden continent
        ".. .. Y4 Y2 T0 T3 E4 E3 Y3 T3 E4 C4 T1 T0 .. ..",  # 08 tilted brass ecliptic hint + eastern continent
        ".. .. Y3 Y1 T0 T3 E3 C4 T2 T2 E3 C3 T1 T0 .. ..",  # 09 southern archipelago & deep teal ocean crescent
        ".. .. Y3 Y2 T0 T2 T2 T2 T3 C4 C3 T1 T0 T0 .. ..",  # 10 lower ocean curvature
        ".. .. .. Y3 Y2 T0 T2 T2 T2 C3 T1 T0 T0 .. .. ..",  # 11 meridian lower-left curve + south ocean
        ".. .. .. Y2 Y3 T0 T1 T2 T1 T1 T0 T0 .. .. .. ..",  # 12 south polar sea
        ".. .. .. .. Y2 Y3 Y4 T0 T0 T0 T0 .. .. .. .. ..",  # 13 meridian sweeping under south pole
        ".. .. .. .. .. Y1 Y3 Y5 Y4 Y3 Y1 .. .. .. .. ..",  # 14 lower brass meridian arc & axis pin
        ".. .. .. .. .. .. D0 Y3 Y4 Y2 D0 .. .. .. .. ..",  # 15 brass meridian cradle neck
        ".. .. .. .. .. .. D0 Y4 Y3 Y1 D0 .. .. .. .. ..",  # 16 brass mounting collar (tile boundary)
        ".. .. .. .. .. .. D0 M5 M4 M2 D0 .. .. .. .. ..",  # 17 upper turned mahogany capital ring
        ".. .. .. .. .. .. .. D0 M4 M1 D0 .. .. .. .. ..",  # 18 slender lathed mahogany neck
        ".. .. .. .. .. .. D0 M5 M4 M2 M0 D0 .. .. .. ..",  # 19 decorative turned baluster bulb (lit left)
        ".. .. .. .. .. .. D0 M4 M3 M1 M0 D0 .. .. .. ..",  # 20 baluster bulb lower curve
        ".. .. .. .. .. .. .. D0 M4 M2 D0 .. .. .. .. ..",  # 21 slender turned column shaft
        ".. .. .. .. .. .. .. D0 M3 M1 D0 .. .. .. .. ..",  # 22 column shaft mid
        ".. .. .. .. .. .. .. D0 M3 M1 D0 .. .. .. .. ..",  # 23 column shaft lower
        ".. .. .. .. .. .. D0 M5 M4 M2 M0 D0 .. .. .. ..",  # 24 turned base collar ring
        ".. .. .. .. .. D0 M5 M4 Y4 Y2 M2 M1 D0 .. .. ..",  # 25 stepped 3/4 circular base + brass boss
        ".. .. .. .. D0 M5 M4 M4 M3 M3 M2 M1 M0 D0 .. ..",  # 26 wide 3/4 mahogany pedestal top plane
        ".. .. .. D0 M5 M4 M3 M3 M2 M2 M2 M1 M0 D0 .. ..",  # 27 flared 3/4 circular base rim highlight
        ".. .. .. D0 M3 M2 M2 M1 M2 M1 M1 M0 D2 D0 A1 ..",  # 28 carved mahogany base apron
        ".. .. .. D0 M2 M1 D0 D2 M1 D2 D0 M0 D1 D0 A0 ..",  # 29 three carved tripod paw feet + recess
        ".. .. .. D0 D0 D0 A0 A0 D0 D0 A0 D0 D0 A0 A1 ..",  # 30 grounded feet + subtle floor shadow
        ".. .. .. .. A1 A0 A0 A0 A0 A0 A0 A0 A0 A1 .. ..",  # 31 soft contact shadow edge
    ]
    return render_grid("fs-p2-hi-globe", rows, (16, 32))


def build_stone_bench() -> Image.Image:
    """
    fs-p2-hi-stone-bench.png (32x16, 2x1 tiles)
    Carved pale-grey castle/sanctuary stone bench in 3/4 view:
    wide chamfered top slab (y=2..8) with crisp upper-left bevel highlight,
    subtle carved front apron, and two sturdy carved stone pedestal legs (y=9..15)
    with dark floor shadow underneath.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. P0 P1 P1 P1 P1 P1 P1 P1 P0 P1 P1 P1 P1 P1 P1 P1 P1 P0 P1 P1 P1 P1 P1 P1 P1 P0 .. .. ..",  # 02 rear chamfered slab silhouette + joint ticks
        ".. .. P1 N6 N6 N6 N6 N6 N6 N6 N6 P5 N6 N6 N6 N6 N6 N6 N6 N6 P5 P6 P6 P6 P6 P6 P6 P5 P4 P0 .. ..",  # 03 crisp upper-left stone bevel highlight
        ".. P1 N6 P6 P6 N5 P6 P6 P6 P5 P6 P4 P6 P6 N5 P6 P6 P5 P6 P5 P4 P6 P5 P5 P5 P5 P5 P4 P4 P3 P0 ..",  # 04 3/4 dressed sanctuary stone slab upper
        ".. P1 N6 P5 P4 P4 P4 P4 P4 P4 P5 P4 P5 P4 P4 P4 P4 P4 P4 P5 P4 P5 P4 P4 P4 P4 P4 P4 P4 P3 P0 ..",  # 05 carved sanctuary inset border groove
        ".. P1 P6 P5 P5 P6 P5 N5 P5 P5 P5 P3 P5 P5 P5 P6 P5 P5 N4 P5 P3 P5 P5 N4 P5 P4 P4 P4 P4 P3 P0 ..",  # 06 3/4 stone seat lower plane + ashlar seams
        ".. P0 N6 N6 P6 P6 N6 P6 P6 P6 P6 P5 P6 P6 N6 P6 P6 P6 P5 P5 P4 P5 P5 P5 P5 P5 P4 P4 P4 P2 P0 ..",  # 07 front chamfered slab lip catching overhead light
        ".. P0 P4 P5 P3 P2 P4 P5 P3 P2 P4 P3 P4 P5 P3 P2 P4 P5 P3 P2 P3 P4 P5 P3 P2 P4 P5 P3 P2 P1 P0 ..",  # 08 subtle carved Romanesque/Gothic front apron
        ".. .. P0 P1 P2 P1 P1 P1 P2 P1 P0 P0 P0 P1 P0 P0 P0 P1 P0 P0 P0 P0 P1 P2 P1 P1 P1 P2 P1 P0 .. ..",  # 09 under-slab overhang cornice shadow & leg capitals
        ".. .. .. P0 P5 P4 P2 P3 P2 P0 P1 P0 .. .. .. .. .. .. .. .. P0 P1 P0 P5 P4 P2 P3 P1 P0 .. .. ..",  # 10 carved stone pedestal legs + corbel brackets
        ".. .. .. P0 P6 P4 P2 P3 P2 P0 .. .. .. .. .. .. .. .. .. .. .. .. P0 P5 P4 P2 P3 P1 P0 .. .. ..",  # 11 fluted stone pedestal shafts (open space between)
        ".. .. .. P0 P5 P4 P2 P3 P1 P0 .. .. .. .. .. .. .. .. .. .. .. .. P0 P5 P3 P2 P3 P1 P0 .. .. ..",  # 12 lower pedestal shafts
        ".. .. P0 P6 P5 P5 P4 P4 P3 P2 P0 .. .. .. .. .. .. .. .. .. .. P0 P5 P5 P4 P4 P3 P2 P1 P0 .. ..",  # 13 flared stepped stone plinth 3/4 top bevels
        ".. .. P0 P4 P3 P3 P2 P2 P1 P1 P0 A0 A0 A0 A0 A0 A0 A0 A0 A0 A0 P0 P4 P3 P3 P2 P2 P1 P1 P0 A0 ..",  # 14 plinth front faces + dark floor shadow underneath
        ".. .. .. A1 A0 A0 A0 A0 A0 A0 A0 A1 A1 A0 A0 A0 A0 A1 A1 A0 A0 A0 A0 A0 A0 A0 A0 A0 A0 A1 .. ..",  # 15 grounded dark floor contact shadow
    ]
    return render_grid("fs-p2-hi-stone-bench", rows, (32, 16))


def build_firewood_bundle() -> Image.Image:
    """
    fs-p2-hi-firewood-bundle.png (16x16, 1x1 tile)
    Cozy hearthside stack of split firewood logs bound with a braided hemp rope
    strap: pale cream/ochre cut log-end rings facing front-left, warm textured
    oak bark sides angled back-right in 3/4 view, grounded in x=1..14, y=3..15.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
        ".. .. .. .. .. .. D0 D0 H4 H3 D0 D0 .. .. .. ..",  # 03 top log rear bark edge + hemp rope knot crest
        ".. .. .. .. .. D0 C4 W5 H4 H3 W4 W3 D0 .. .. ..",  # 04 sunlit 3/4 oak bark top + braided hemp strap
        ".. .. .. .. D0 E6 E5 D1 W4 H3 H2 W3 W2 D0 .. ..",  # 05 top log cream cut face + receding bark + rope
        ".. .. .. D0 W5 E5 C4 E3 D1 H4 H2 W5 W4 W2 D0 ..",  # 06 top log pith ring + rope cinch + lower-right bark
        ".. .. D0 C4 W4 D1 E4 E3 D1 W4 H3 H2 W4 W3 D0 ..",  # 07 left bark shoulder + mid-right bark + hemp strap
        ".. D0 E6 E5 D1 D0 E6 E5 D1 W5 W4 H3 W3 W2 D0 ..",  # 08 two split middle log cut-ends + bark & rope
        ".. D0 E5 C4 E3 D1 E5 C4 E3 D1 W4 H2 W3 W1 D0 ..",  # 09 cream/ochre end-grain rings + rope wrapping side
        ".. D0 D1 E4 E3 D0 D1 E4 E2 D1 W3 H2 H1 W2 D0 ..",  # 10 split log crevices + shaded right bark & rope
        ".. D0 E6 E5 D1 E6 E5 D1 D0 W4 W3 H2 W2 W1 D0 ..",  # 11 bottom row split log ends + lower bark length
        ".. D0 E5 C4 E3 E5 C3 E3 D1 W3 W2 H1 W1 D0 A1 ..",  # 12 bottom cut log-end rings + rope tucked under
        ".. D0 E4 E3 D1 E4 E3 E2 D0 W2 W1 D0 D0 A0 A1 ..",  # 13 grounded log bottoms + angled 3/4 right shadow
        ".. .. D0 D0 D0 D0 D0 D0 D0 D0 A0 A0 A1 .. .. ..",  # 14 crisp bottom bark outline + floor contact shadow
        ".. .. .. A1 A0 A0 A0 A0 A0 A0 A1 .. .. .. .. ..",  # 15 hearth floor contact shadow
    ]
    return render_grid("fs-p2-hi-firewood-bundle", rows, (16, 16))


def build_firewood_rack() -> Image.Image:
    """
    fs-p2-hi-firewood-rack.png (16x32, 1x2 tiles)
    Tall wrought-iron hearth firewood holder packed with neat staggered rows of
    split birch & oak logs (bright creamy cut ends on front, textured birch/oak
    bark tops visible in 3/4 view), arched iron side frame in x=1..14, y=4..31.
    """
    rows = [
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 00
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 01
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 02
        ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # 03
        ".. .. .. .. .. K0 S3 S4 S4 S3 S2 K0 .. .. .. ..",  # 04 rear wrought-iron arch crest (3/4 depth)
        ".. .. .. K0 S3 S4 K0 .. .. .. K0 S2 S1 K0 .. ..",  # 05 rear iron arch shoulders
        ".. .. K0 S3 K0 S5 S6 S5 S4 S3 S2 K0 S1 K0 .. ..",  # 06 gleaming front wrought-iron arch crown
        ".. .. K0 S5 S4 K0 E5 P6 D2 W5 W4 K0 S3 S2 .. ..",  # 07 front arch + 3/4 top birch/oak bark logs
        ".. K0 S5 S3 W5 W4 D1 E6 E5 D2 E4 W5 S3 K0 .. ..",  # 08 iron finials + receding birch & oak bark tops
        ".. K0 S4 D1 W4 W3 D1 E5 D2 E4 D1 W4 S2 K0 .. ..",  # 09 3/4 bark log tops (white birch lenticels + oak)
        ".. K0 S4 D1 D1 W4 D1 D2 E4 D1 D1 D1 S2 K0 .. ..",  # 10 front bark lip above cut faces
        ".. K0 S4 E6 E5 E4 D1 E6 E5 E4 D1 E5 S2 K0 .. ..",  # 11 tier 1 split birch/oak cut log-ends (lit tops)
        ".. K0 S3 E5 C4 E3 D1 E5 C4 E3 D1 C4 S2 K0 .. ..",  # 12 tier 1 heartwood pith rings
        ".. K0 S3 E4 E3 D1 D1 E4 E3 D1 E4 E3 S1 K0 .. ..",  # 13 tier 1 lower ochre end-grain
        ".. K0 S3 D1 D1 D1 D2 D1 D1 D1 D2 D1 S1 K0 .. ..",  # 14 tier 1/2 dark bark crevice shadow
        ".. K0 S4 D1 E6 E5 E4 D1 E6 E5 D1 E5 S2 K0 .. ..",  # 15 tier 2 staggered split log cut-ends
        ".. K0 S3 E6 E5 C4 E3 D1 E5 C3 E3 C4 S2 K0 .. ..",  # 16 tier 2 creamy birch/oak rings
        ".. K0 S3 E4 E4 E3 D1 D1 E4 E3 D1 E3 S1 K0 .. ..",  # 17 tier 2 lower cut wedges
        ".. K0 S3 D1 D2 D1 D1 D2 D1 D1 D1 D1 S1 K0 .. ..",  # 18 tier 2 crevice shadow
        ".. K0 S5 S4 S4 S3 S4 S3 S3 S2 S3 S2 S4 K0 .. ..",  # 19 riveted horizontal wrought-iron retaining strap
        ".. K0 S3 E6 E5 D1 E6 E5 E4 D1 E6 E4 S2 K0 .. ..",  # 20 tier 3 neat split cordwood ends
        ".. K0 S3 E5 C4 E3 E5 C4 E3 D1 E4 C3 S1 K0 .. ..",  # 21 tier 3 ochre pith checks
        ".. K0 S2 D1 E3 D1 D1 E3 D1 D1 E3 D1 S1 K0 .. ..",  # 22 tier 3/4 bark crevices
        ".. K0 S3 D1 E6 E5 E4 D1 E6 E5 E4 D1 S2 K0 .. ..",  # 23 tier 4 heavy split oak/birch base logs
        ".. K0 S3 E6 E5 C4 E3 D1 E5 C4 E4 E3 S1 K0 .. ..",  # 24 tier 4 heartwood rings
        ".. K0 S2 E5 C3 E4 E3 D1 E4 E3 E3 W4 S1 K0 .. ..",  # 25 tier 4 lower warm grain
        ".. K0 S2 D1 E3 E3 D1 D1 D1 E3 W3 D1 S0 K0 .. ..",  # 26 bottom bark resting on iron shelf
        ".. K0 S5 S4 S4 S4 S3 S3 S3 S2 S2 S2 S3 K0 .. ..",  # 27 wrought-iron bottom cradle rail 3/4 top bevel
        ".. K0 S3 S2 S1 S1 S1 S1 S1 S1 S1 S0 S1 K0 .. ..",  # 28 wrought-iron bottom rail front face
        ".. K0 S4 S2 K0 A0 A0 A0 A0 A0 A0 K0 S2 S1 .. ..",  # 29 scrolled iron side feet + hearth shadow under
        ".. K0 K0 K0 A0 A0 A1 A1 A1 A1 A0 A0 K0 K0 .. ..",  # 30 grounded iron foot pads + cast floor shadow
        ".. .. A1 A0 A0 A1 .. .. .. .. A1 A0 A0 A1 .. ..",  # 31 crisp hearth floor contact shadow
    ]
    return render_grid("fs-p2-hi-firewood-rack", rows, (16, 32))


def verify_sprite(
    im: Image.Image,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> dict[str, int | tuple[int, int, int, int] | None]:
    assert im.mode == "RGBA", f"Expected RGBA, got {im.mode}"
    assert im.size == expected_size, f"Expected size {expected_size}, got {im.size}"
    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                opaque_pixels += 1
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in allowed_rgb:
                    palette_violations += 1

    return {
        "opaque_pixels": opaque_pixels,
        "bbox": im.getbbox(),
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    allowed_rgb = load_palette(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p2-hi-keg-rack.png", (32, 32), build_keg_rack()),
        ("fs-p2-hi-display-potion.png", (16, 16), build_display_potion()),
        ("fs-p2-hi-globe.png", (16, 32), build_globe()),
        ("fs-p2-hi-stone-bench.png", (32, 16), build_stone_bench()),
        ("fs-p2-hi-firewood-bundle.png", (16, 16), build_firewood_bundle()),
        ("fs-p2-hi-firewood-rack.png", (16, 32), build_firewood_rack()),
    ]

    print(
        f"{'Sprite':<30} {'Size':<10} {'Opaque':>7} {'BBox':<18} {'PV':>4} {'AV':>4} {'PB':>4}"
    )
    print("-" * 83)

    for filename, expected_size, im in specs:
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        reloaded = Image.open(out_path).convert("RGBA")
        stats = verify_sprite(reloaded, expected_size, allowed_rgb)
        size_str = f"{reloaded.size[0]}x{reloaded.size[1]}"
        bbox_str = str(stats["bbox"])
        print(
            f"{filename:<30} {size_str:<10} {stats['opaque_pixels']:>7} "
            f"{bbox_str:<18} {stats['palette_violations']:>4} "
            f"{stats['alpha_violations']:>4} {stats['pure_black']:>4}"
        )
        assert stats["palette_violations"] == 0, f"Palette violation in {filename}"
        assert stats["alpha_violations"] == 0, f"Alpha violation in {filename}"
        assert stats["pure_black"] == 0, f"Pure black pixel in {filename}"


if __name__ == "__main__":
    main()
