#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator:
Fallen Star (atlas_biome_interior P2 remake) — Wave 7 Interior Kitchen & Lighting (6 sprites).

Produces 1x RGBA PNGs in ../pieces/:
  1. fs-p2-hi-wall-sconce.png      (16x16)
  2. fs-p2-hi-hanging-lantern.png  (16x16)
  3. fs-p2-hi-stove.png            (16x32)
  4. fs-p2-hi-kcounter-1x1.png     (16x32)
  5. fs-p2-hi-kcounter-2x1.png     (32x32)
  6. fs-p2-hi-chopping-block.png   (16x16)

Strict constraints:
  - Locked palette: harness/object-gen-v2/palettes/fable-city.json (palette_violations = 0)
  - Binary alpha: ONLY 0 or 255 (alpha_violations = 0)
  - Zero pure black (#000000 = 0); material-native dark outlines
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in raw.items():
        cols = []
        for hx in hex_list:
            rgb = (int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16))
            allowed.add(rgb)
            cols.append((*rgb, 255))
        ramps[name] = cols
    return ramps, allowed


def build_token_map(ramps: dict[str, list[tuple[int, int, int, int]]]) -> dict[str, tuple[int, int, int, int]]:
    t: dict[str, tuple[int, int, int, int]] = {"....": (0, 0, 0, 0)}
    prefixes = {
        "ink": "ink",
        "con": "concrete",
        "pav": "pavement",
        "asp": "asphalt",
        "ste": "steel",
        "til": "tile",
        "gla": "glass",
        "whi": "white",
        "coo": "coolwhite",
        "cre": "cream",
        "kin": "kinari",
        "sto": "stone",
        "fla": "flagstone",
        "woo": "wood",
        "ced": "cedar",
        "dar": "darkwood",
        "flo": "floorwood",
        "roo": "rooftile",
        "bri": "brick",
        "soi": "soil",
        "str": "straw",
        "fol": "foliage",
        "mos": "moss",
        "red": "red",
        "ora": "orange",
        "yel": "yellow",
        "gre": "green",
        "blu": "blue",
        "nav": "navy",
        "tea": "teal",
        "pin": "pink",
        "map": "maple",
        "law": "lawn",
        "ear": "earth",
        "tar": "tarmac",
        "lan": "lane",
        "kaw": "kawara",
        "ibu": "ibushi",
        "kur": "kuro",
        "cha": "cha",
        "mid": "midori",
        "aka": "aka",
    }
    for short, full in prefixes.items():
        for idx, rgba in enumerate(ramps[full]):
            t[f"{short}{idx}"] = rgba
    return t


def render_grid(rows: list[str], tok: dict[str, tuple[int, int, int, int]], w: int, h: int) -> Image.Image:
    assert len(rows) == h, f"Expected {h} rows, got {len(rows)}"
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = im.load()
    for y, line in enumerate(rows):
        cells = line.split()
        assert len(cells) == w, f"Row {y}: expected {w} tokens, got {len(cells)} -> {line}"
        for x, cell in enumerate(cells):
            if cell not in tok:
                raise KeyError(f"Unknown palette token '{cell}' at ({x}, {y})")
            px[x, y] = tok[cell]
    return im


def make_wall_sconce(tok: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    # 16x16: Medieval wrought-iron wall candle sconce with brass drip cup,
    # crisp cream wax candle, warm layered flame, and scrolled dark-iron bracket (zero semi-alpha halo).
    rows = [
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... ora3 ora2 .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... ora3 yel5 yel4 ora2 .... .... .... .... .... ....",
        ".... .... .... .... .... .... ora2 cre6 yel5 ora3 .... .... .... .... .... ....",
        ".... .... .... .... .... .... cha1 cre6 cre5 cha1 .... .... .... .... .... ....",
        ".... .... .... .... .... kur0 cha1 cre6 cre4 cha1 kur0 .... .... .... .... ....",
        ".... .... .... .... .... ste1 cre5 cre6 cre4 cha1 ste0 .... .... .... .... ....",
        ".... .... .... .... kur0 yel4 yel5 cre5 yel4 yel3 yel2 kur0 .... .... .... ....",
        ".... .... .... .... kur0 yel2 yel3 yel4 yel2 yel1 ora1 kur0 .... .... .... ....",
        ".... .... .... .... .... kur0 ste2 yel2 yel1 ste1 kur0 .... .... .... .... ....",
        ".... .... .... .... .... kur0 ste3 ste4 ste2 ste1 kur0 .... .... .... .... ....",
        ".... .... .... .... kur0 ste2 kur0 ste3 ste1 kur0 ste1 kur0 .... .... .... ....",
        ".... .... .... .... .... kur0 ste2 ste2 ste1 ste0 kur0 .... .... .... .... ....",
        ".... .... .... .... .... .... kur0 ste3 ste1 kur0 .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... kur0 ste0 .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
    ]
    return render_grid(rows, tok, 16, 16)


def make_hanging_lantern(tok: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    # 16x16: Medieval hanging brass-and-iron ceiling lantern:
    # short iron chain, domed dark-bronze cap, hexagonal glowing warm amber panes with crisp mullion bars.
    rows = [
        ".... .... .... .... .... .... .... kur0 ste3 kur0 .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... ste2 .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... kur0 ste4 ste0 .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... yel2 yel4 yel1 .... .... .... .... .... ....",
        ".... .... .... .... .... kur0 ste2 yel2 yel3 ste2 ste1 kur0 .... .... .... ....",
        ".... .... .... .... kur0 ste3 yel2 ste2 ste2 ste1 yel1 ste0 kur0 .... .... ....",
        ".... .... .... kur0 yel3 yel4 yel2 yel2 yel3 yel1 yel1 ora1 ste0 kur0 .... ....",
        ".... .... .... .... kur0 ora3 ste0 yel4 yel5 ora4 ste0 ora2 kur0 .... .... ....",
        ".... .... .... .... kur0 ora4 kur0 yel5 cre6 yel4 kur0 ora3 kur0 .... .... ....",
        ".... .... .... .... ste0 yel4 kur0 cre6 cre6 yel5 kur0 ora4 kur0 .... .... ....",
        ".... .... .... .... ste0 ora4 kur0 yel4 cre5 ora4 kur0 ora3 kur0 .... .... ....",
        ".... .... .... .... kur0 ora3 ste0 ora4 yel3 ora3 ste0 ora2 kur0 .... .... ....",
        ".... .... .... .... kur0 yel3 yel4 yel3 yel2 yel2 yel1 ora1 kur0 .... .... ....",
        ".... .... .... .... .... .... kur0 ste2 yel1 ste1 kur0 .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... kur0 .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
    ]
    return render_grid(rows, tok, 16, 16)


def make_stove(tok: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    # 16x32: Authentic medieval cast-iron & brick kitchen wood-stove:
    # riveted stovepipe at back-top, cast-iron 3/4 cooktop aligned with counters,
    # simmering hammered copper pot, glowing orange hearth fire behind small arched iron grate door,
    # red-clay brick masonry base plinth.
    rows = [
        ".... .... .... .... .... .... .... .... .... .... kur0 ste3 ste2 ste1 kur0 ....",
        ".... .... .... .... .... .... .... .... .... .... ste0 ste4 ste2 ste1 kur0 ....",
        ".... .... .... .... .... .... .... .... .... .... ste0 ste4 ste2 ste1 kur0 ....",
        ".... .... .... .... .... .... .... .... .... .... ste0 ste3 ste2 ste1 kur0 ....",
        ".... .... .... .... .... .... .... .... .... kur0 ste4 ste5 ste3 ste1 kur0 ....",
        ".... .... .... bri0 ora4 yel4 ora4 bri1 .... .... ste0 ste3 ste2 ste1 kur0 ....",
        ".... .... bri0 ora5 cre6 yel5 ora4 yel4 bri0 .... ste0 ste3 ste2 ste1 kur0 ....",
        ".... .... bri1 yel4 ora5 ora4 ora3 aka4 bri0 .... ste0 ste3 ste2 ste1 kur0 ....",
        "kur0 ste2 ora4 yel4 ora4 ora3 aka4 bri3 bri0 ste1 kur0 ste2 ste1 kur0 ste0 kur0",
        "kur0 kur0 ora4 ora5 ora4 ora3 bri3 bri2 bri0 kur0 ste3 kur1 kur1 ste2 ste1 kur0",
        "kur0 ste3 bri1 ora4 ora3 aka4 bri3 bri1 kur0 ste2 ste2 ste3 ste2 ste1 ste1 kur0",
        "kur0 ste3 bri0 ora3 ora3 bri3 bri2 bri0 kur0 ste2 kur1 ste1 ste1 kur1 ste1 kur0",
        "kur0 ste3 ste2 kur0 bri2 bri1 kur0 ora2 ste2 ste2 kur1 ste2 ora2 kur1 ste1 kur0",
        "kur0 ste3 ste2 ste2 kur0 kur0 ora2 ste2 ste2 ste2 ste1 kur1 kur1 ste1 ste1 kur0",
        "kur0 ste3 ste2 ste2 ibu2 ibu2 ste2 ste2 ibu2 ste2 ste2 ste2 ste2 ste1 ste1 kur0",
        "kur0 ste3 ste2 ibu2 ibu2 ste2 ste2 ibu2 ibu2 ibu2 ste2 ste2 ste1 ste1 ste1 kur0",
        "kur0 ste5 ste4 ste4 ste3 ste3 ste3 ste3 ste3 ste3 ste3 ste3 ste3 ste3 ste4 kur0",
        "kur0 ste2 ste2 ste2 ste2 ste2 ste2 ste2 ste1 ste1 ste1 ste1 ste1 ste1 ste1 kur0",
        "kur0 kur0 kur1 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur1 kur0",
        "kur0 ste3 ste1 ste1 ste2 ste3 ste3 ste3 ste2 ste2 ste2 ste1 ste1 ste1 kur2 kur0",
        "kur0 ste4 ste1 ste2 kur0 kur0 red2 ora2 ora2 red1 kur0 kur0 ste1 ste1 ste3 kur0",
        "kur0 ste2 ste1 ste2 red1 ora3 kur0 ora4 ora3 kur0 ora2 red1 ste1 ste1 kur2 kur0",
        "kur0 ste2 ste1 ste2 ora2 ora4 kur0 yel4 ora4 kur0 ora3 ora2 ste1 ste1 kur2 kur0",
        "kur0 ste2 ste1 ste2 ora3 yel4 kur0 yel5 yel4 kur0 ora4 ora3 yel4 yel2 kur2 kur0",
        "kur0 ste2 ste1 ste2 ora4 yel5 ste0 cre6 yel5 ste0 yel4 ora3 ste1 ste1 kur2 kur0",
        "kur0 ste2 ste1 ste2 bri2 ora4 kur0 yel5 ora5 kur0 ora4 bri1 ste1 ste1 kur2 kur0",
        "kur0 ste4 ste1 ste2 ste2 ste3 ora3 yel3 ora3 ste2 ste2 ste1 ste1 ste1 ste3 kur0",
        "kur0 kur1 kur1 kur1 kur0 kur0 kur1 kur1 kur1 kur0 kur0 kur1 kur1 kur1 kur1 kur0",
        "bri0 bri4 bri4 bri4 sto2 bri5 bri5 ora3 bri5 bri5 sto2 bri4 bri4 bri3 bri3 bri0",
        "bri0 bri3 bri3 bri2 bri1 bri4 bri4 bri4 bri4 bri3 bri1 bri3 bri3 bri2 bri2 bri0",
        "bri0 bri3 bri1 bri3 bri3 bri3 bri2 bri1 bri3 bri3 bri3 bri2 bri1 bri2 bri2 bri0",
        "kur0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 bri0 kur0",
    ]
    return render_grid(rows, tok, 16, 32)


def make_kcounter_1x1(tok: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    # 16x32: Rustic medieval 1x2 wooden kitchen prep counter:
    # weathered flagstone & oak 3/4 top (aligned y=8..18 with P0 counter & 2x1 counter),
    # warm butcher-block cutting board + green herb sprig, panelled oak cabinet door + wrought-iron handle.
    rows = [
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        ".... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        "dar0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 dar0",
        "woo0 ced6 ced6 sto6 sto6 sto5 sto5 sto5 sto3 sto5 sto5 sto5 sto4 ced5 ced5 woo0",
        "woo0 ced5 sto5 ced6 cre5 cre5 ced6 ced6 ced6 ced5 ced5 sto4 sto4 fla4 ced4 woo0",
        "woo0 ced5 sto4 ced5 ced5 cha5 fol4 fol5 fol2 ced5 ced5 sto4 fla4 fla3 ced4 woo0",
        "woo0 ced5 fla4 ced5 cre6 fol5 fol6 fol4 woo3 cha5 ced5 ced4 fla4 fla3 ced4 woo0",
        "woo0 ced5 fla4 ced5 cre5 ced5 fol4 mos4 ced5 ced5 ced4 woo2 sto3 fla3 ced4 woo0",
        "woo0 ced5 sto4 woo3 woo3 woo3 woo2 woo2 woo2 woo2 woo2 sto2 fla4 fla3 ced4 woo0",
        "woo0 ced5 fla4 fla4 sto4 sto4 fla4 fla4 sto2 fla4 fla4 fla3 fla3 sto3 ced4 woo0",
        "woo0 ced6 ced6 sto5 sto5 cre5 cre5 sto5 sto5 sto5 fla5 fla4 ced5 ced5 ced5 woo0",
        "dar0 ced5 cha5 cha5 cha5 cha5 cha5 cha5 woo5 woo5 woo5 woo5 woo5 woo5 woo4 dar0",
        "dar0 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 dar0",
        "dar0 dar1 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar1 dar0",
        "dar0 woo5 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo3 dar0",
        "dar0 woo5 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar2 woo3 dar0",
        "dar0 woo5 kur0 ste3 ced5 ced5 woo5 woo5 woo5 woo5 woo5 woo5 woo4 woo4 woo3 dar0",
        "dar0 woo5 dar2 woo4 woo4 woo5 woo4 woo4 woo4 woo4 woo4 ste4 kur0 woo4 woo3 dar0",
        "dar0 woo5 dar2 woo4 woo4 woo4 woo4 woo3 woo3 woo3 woo3 ste2 kur0 woo4 woo3 dar0",
        "dar0 woo5 dar2 woo4 woo4 woo4 woo3 woo3 woo3 woo3 woo3 kur0 dar1 woo4 woo3 dar0",
        "dar0 woo5 kur0 ste2 woo2 woo2 woo2 woo2 woo2 woo2 woo2 woo2 woo2 woo4 woo3 dar0",
        "dar0 woo5 woo2 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 woo4 woo3 dar0",
        "dar0 woo4 woo3 woo3 woo3 woo3 woo3 woo3 woo3 woo3 woo3 woo3 woo3 woo3 woo3 dar0",
        "dar0 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar0",
        "dar0 dar4 dar4 dar3 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar3 dar3 dar4 dar0",
        "dar0 dar0 dar0 dar0 dar0 kur0 kur0 kur0 kur0 kur0 kur0 dar0 dar0 dar0 dar0 dar0",
    ]
    return render_grid(rows, tok, 16, 32)


def make_kcounter_2x1(tok: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    # 32x32: Rustic medieval 2x2 wooden kitchen prep counter & stone wash-basin
    # matching fs-p2-hi-kcounter-1x1 family:
    # 3/4 oak & flagstone counter top, recessed carved stone wash-basin with water & brass spout on left,
    # wooden butcher-block board & glazed ceramic bowl on right,
    # upper spice drawers + twin panelled oak cabinet doors with wrought-iron hardware below.
    rows = [
        ".... " * 32,
        ".... " * 32,
        ".... " * 32,
        ".... " * 32,
        ".... " * 32,
        ".... " * 32,
        ".... " * 32,
        ".... .... .... .... .... .... .... .... kur0 yel3 .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... .... ....",
        "dar0 woo0 woo0 woo0 woo0 woo0 woo0 kur0 yel4 yel2 kur0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 woo0 dar0",
        "woo0 ced6 sto6 sto6 sto6 sto5 sto5 sto5 yel3 yel1 sto5 sto5 sto5 sto4 sto3 sto5 sto6 sto6 sto5 sto5 sto5 sto5 sto3 sto5 sto5 sto5 sto5 sto4 sto4 ced5 ced5 woo0",
        "woo0 ced5 sto5 sto6 sto1 sto1 sto1 sto1 yel3 sto1 sto1 sto1 sto2 sto4 sto2 sto4 ced6 cre5 cre5 ced6 ced6 ced5 ced5 sto4 sto4 woo1 woo1 woo1 woo1 fla4 ced4 woo0",
        "woo0 ced5 sto5 sto5 sto2 tea1 gla2 gla2 gla6 gla2 tea1 tea1 sto1 sto4 sto4 fla4 ced5 ced5 cha5 ced5 ora5 fol4 ced5 sto4 woo1 cre6 yel4 cre4 cre5 woo1 ced4 woo0",
        "woo0 ced5 fla4 sto5 sto2 gla3 gla3 gla4 gla5 gla5 gla3 tea2 sto2 fla4 sto2 fla4 ced5 cha5 ced5 ora4 fol5 ced5 ced4 fla4 woo1 cre5 cre6 cre6 cre3 woo1 ced4 woo0",
        "woo0 ced5 fla4 sto4 sto2 gla4 gla4 gla4 gla4 gla4 gla6 gla3 sto2 fla4 fla4 sto4 ced5 ced5 ced5 ced5 ced5 ced4 fla4 fla3 woo1 bri5 bri4 bri4 bri2 kur0 ced4 woo0",
        "woo0 ced5 sto4 sto5 sto5 sto5 sto5 sto4 sto4 sto4 sto4 sto4 sto3 fla4 fla4 fla4 woo3 woo3 woo3 woo2 woo2 woo2 sto3 fla3 fla3 woo1 cre2 cre2 kur0 fla3 ced4 woo0",
        "woo0 ced5 fla4 fla4 fla4 sto4 sto4 fla4 fla4 sto2 fla4 fla4 fla3 sto2 fla4 fla4 fla4 sto4 sto4 fla4 fla4 sto2 fla4 fla4 fla3 fla3 sto3 fla3 fla3 sto3 ced4 woo0",
        "woo0 ced6 ced6 sto5 sto5 cre5 sto5 sto5 sto5 sto5 fla5 fla4 sto5 sto5 sto5 cre5 cre5 sto5 sto5 sto5 fla5 fla4 sto5 sto5 fla5 fla4 fla4 fla4 ced5 ced5 ced5 woo0",
        "dar0 ced5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 cha5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo5 woo4 dar0",
        "dar0 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 woo1 dar0",
        "dar0 dar1 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar0 dar1 dar0",
        "dar0 woo5 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar2 woo5 woo3 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar2 woo3 dar0",
        "dar0 woo5 dar2 ced5 woo5 woo5 woo4 yel4 yel3 kur0 woo4 woo4 woo4 woo4 woo3 woo5 woo3 dar2 ced5 woo5 woo5 woo4 yel4 yel3 kur0 woo4 woo4 woo4 woo4 woo3 woo3 dar0",
        "dar0 woo5 woo2 woo2 woo2 woo2 woo2 dar1 dar1 dar1 woo2 woo2 woo2 woo2 dar1 woo4 woo3 woo2 woo2 woo2 woo2 woo2 dar1 dar1 dar1 woo2 woo2 woo2 woo2 dar1 woo3 dar0",
        "dar0 woo5 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo5 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo4 woo3 dar0",
        "dar0 woo5 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar2 woo5 woo3 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar2 woo3 dar0",
        "dar0 woo5 kur0 ste3 ced5 ced5 woo5 woo5 woo5 woo5 woo5 woo4 ste4 kur0 woo4 woo5 woo3 dar2 ced5 woo5 woo5 woo4 ste4 kur0 woo4 woo4 woo4 woo4 ste3 kur0 woo3 dar0",
        "dar0 woo5 dar2 woo4 woo4 woo4 woo4 woo3 woo3 woo3 woo3 woo3 ste2 kur0 woo4 woo5 woo3 dar2 woo4 woo4 woo3 woo3 ste2 kur0 woo3 woo3 woo3 woo3 woo3 dar2 woo3 dar0",
        "dar0 woo5 kur0 ste2 woo2 woo2 woo2 woo2 woo2 woo2 woo2 woo2 kur0 dar1 woo4 woo5 woo3 dar2 woo2 woo2 woo2 woo2 kur0 dar1 woo2 woo2 woo2 woo2 ste2 kur0 woo3 dar0",
        "dar0 woo4 woo2 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 woo3 woo3 woo4 woo3 woo2 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 ced4 woo2 woo3 woo3 dar0",
        "dar0 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar1 dar0",
        "dar0 dar4 dar4 dar3 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar3 dar4 dar4 dar3 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar2 dar3 dar3 dar4 dar0",
        "dar0 dar0 dar0 dar0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 dar0 dar0 dar0 dar0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 kur0 dar0 dar0 dar0 dar0",
    ]
    return render_grid([r.strip() for r in rows], tok, 32, 32)


def make_chopping_block(tok: dict[str, tuple[int, int, int, int]]) -> Image.Image:
    # 16x16: Heavy butcher/kitchen oak log chopping block:
    # thick round 3/4 end-grain oak stump top with warm knife marks,
    # steel cleaver embedded cleanly into the right side, sturdy furrowed bark/hewn log base.
    rows = [
        ".... .... .... .... .... .... .... .... .... .... .... .... .... dar0 ced5 dar0",
        ".... .... .... .... .... .... .... .... .... .... .... .... dar0 yel4 woo4 dar0",
        ".... .... .... .... .... .... .... .... .... ste0 coo5 ste6 woo5 dar0 dar0 ....",
        ".... .... .... .... .... .... .... .... ste0 coo5 ste5 ste1 ste4 ste0 .... ....",
        ".... .... .... .... dar0 dar0 dar0 dar0 ste0 ste6 ste5 ste4 ste3 ste0 .... ....",
        ".... .... dar0 dar0 cre5 ced6 ced6 ced5 ste6 ste5 ste4 ste2 ste0 .... .... ....",
        ".... dar0 cre5 ced6 cha5 woo3 ced5 dar1 ste4 ste3 woo1 ced6 ced4 dar0 .... ....",
        ".... dar0 ced6 cha5 ced5 ced6 woo3 cha4 ced5 cha5 ced5 ced4 cha5 dar0 .... ....",
        ".... woo0 ced5 ced6 cha5 cha5 ced5 ced5 ced5 cha5 cha5 ced4 woo4 dar0 .... ....",
        ".... dar0 woo1 ced6 ced6 ced6 ced5 ced5 ced5 ced5 cha5 cha5 woo1 dar0 .... ....",
        ".... dar0 woo4 woo5 woo2 woo4 woo4 dar2 woo3 woo3 woo2 dar3 dar1 dar0 .... ....",
        ".... dar0 woo4 ced3 woo2 woo4 woo3 dar2 woo3 woo2 dar3 dar2 dar1 dar0 .... ....",
        ".... dar0 woo3 woo4 woo2 woo3 woo2 dar2 woo2 dar3 dar2 woo1 dar1 dar0 .... ....",
        ".... dar0 woo3 woo4 dar2 woo3 woo2 dar1 woo2 dar3 dar2 dar1 dar1 kur0 kur0 ....",
        ".... .... dar0 woo2 dar2 woo2 woo2 dar1 dar2 dar2 dar1 dar1 dar0 kur0 kur0 ....",
        ".... .... .... dar0 dar0 dar0 dar0 dar0 dar0 kur0 kur0 kur0 kur0 .... .... ....",
    ]
    return render_grid(rows, tok, 16, 16)


def verify_image(im: Image.Image, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> dict[str, int]:
    assert im.size == expected_size, f"Size mismatch: expected {expected_size}, got {im.size}"
    w, h = im.size
    pv = 0
    av = 0
    pb = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a not in (0, 255):
                av += 1
            if a > 0:
                opaque += 1
                if (r, g, b) == (0, 0, 0):
                    pb += 1
                if (r, g, b) not in allowed_rgb:
                    pv += 1
    return {"opaque": opaque, "pv": pv, "av": av, "pb": pb}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette()
    tok = build_token_map(ramps)

    specs = [
        ("fs-p2-hi-wall-sconce.png", (16, 16), make_wall_sconce(tok)),
        ("fs-p2-hi-hanging-lantern.png", (16, 16), make_hanging_lantern(tok)),
        ("fs-p2-hi-stove.png", (16, 32), make_stove(tok)),
        ("fs-p2-hi-kcounter-1x1.png", (16, 32), make_kcounter_1x1(tok)),
        ("fs-p2-hi-kcounter-2x1.png", (32, 32), make_kcounter_2x1(tok)),
        ("fs-p2-hi-chopping-block.png", (16, 16), make_chopping_block(tok)),
    ]

    for filename, expected_size, img in specs:
        stats = verify_image(img, expected_size, allowed_rgb)
        assert stats["pv"] == 0, f"{filename}: palette_violations={stats['pv']}"
        assert stats["av"] == 0, f"{filename}: alpha_violations={stats['av']}"
        assert stats["pb"] == 0, f"{filename}: pure_black={stats['pb']}"
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        print(
            f"OK {filename:28s} size={img.size[0]}x{img.size[1]} "
            f"opaque={stats['opaque']:3d} pv={stats['pv']} av={stats['av']} pure_black={stats['pb']}"
        )


if __name__ == "__main__":
    main()
