import os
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


VALID_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}

TOKENS = {
    "..": None,
    # Foliage / greens
    "G0": hex_to_rgba(PALETTE["foliage"][0]),
    "G1": hex_to_rgba(PALETTE["foliage"][1]),
    "G2": hex_to_rgba(PALETTE["foliage"][2]),
    "G3": hex_to_rgba(PALETTE["foliage"][3]),
    "G4": hex_to_rgba(PALETTE["foliage"][4]),
    "G5": hex_to_rgba(PALETTE["foliage"][5]),
    "G6": hex_to_rgba(PALETTE["foliage"][6]),
    "F0": hex_to_rgba(PALETTE["foliage"][0]),
    "F1": hex_to_rgba(PALETTE["foliage"][1]),
    "F2": hex_to_rgba(PALETTE["foliage"][2]),
    "F3": hex_to_rgba(PALETTE["foliage"][3]),
    "F4": hex_to_rgba(PALETTE["foliage"][4]),
    "F5": hex_to_rgba(PALETTE["foliage"][5]),
    "F6": hex_to_rgba(PALETTE["foliage"][6]),
    "T4": hex_to_rgba(PALETTE["green"][3]),
    "T5": hex_to_rgba(PALETTE["green"][4]),
    "T6": hex_to_rgba(PALETTE["green"][5]),
    "M1": hex_to_rgba(PALETTE["moss"][1]),
    "M2": hex_to_rgba(PALETTE["moss"][3]),
    "M3": hex_to_rgba(PALETTE["moss"][4]),
    "M4": hex_to_rgba(PALETTE["moss"][4]),
    "M5": hex_to_rgba(PALETTE["moss"][5]),
    "C7": hex_to_rgba(PALETTE["midori"][7]),
    # Eggplant purples
    "P0": hex_to_rgba(PALETTE["ink"][0]),
    "P1": hex_to_rgba(PALETTE["rooftile"][0]),
    "P2": hex_to_rgba(PALETTE["rooftile"][1]),
    "P3": hex_to_rgba(PALETTE["pink"][1]),
    "P4": hex_to_rgba(PALETTE["pink"][2]),
    "P5": hex_to_rgba(PALETTE["pink"][3]),
    "P6": hex_to_rgba(PALETTE["pink"][5]),
    # Fennel bulb whites
    "B0": hex_to_rgba(PALETTE["white"][0]),
    "B1": hex_to_rgba(PALETTE["white"][1]),
    "B2": hex_to_rgba(PALETTE["white"][2]),
    "B3": hex_to_rgba(PALETTE["white"][3]),
    "B4": hex_to_rgba(PALETTE["white"][4]),
    "B5": hex_to_rgba(PALETTE["white"][5]),
    "B6": hex_to_rgba(PALETTE["white"][6]),
    # Wood & soil
    "W0": hex_to_rgba(PALETTE["wood"][0]),
    "W1": hex_to_rgba(PALETTE["wood"][2]),
    "W2": hex_to_rgba(PALETTE["wood"][4]),
    "E0": hex_to_rgba(PALETTE["soil"][0]),
    "E1": hex_to_rgba(PALETTE["soil"][1]),
    "E2": hex_to_rgba(PALETTE["soil"][2]),
    "E3": hex_to_rgba(PALETTE["soil"][3]),
    "E4": hex_to_rgba(PALETTE["soil"][4]),
    # Strawberry boulder reds & cream seeds
    "R0": hex_to_rgba(PALETTE["red"][0]),
    "R1": hex_to_rgba(PALETTE["red"][1]),
    "R2": hex_to_rgba(PALETTE["red"][2]),
    "R3": hex_to_rgba(PALETTE["red"][3]),
    "R4": hex_to_rgba(PALETTE["red"][4]),
    "R5": hex_to_rgba(PALETTE["red"][5]),
    "C1": hex_to_rgba(PALETTE["cream"][6]),
    "C2": hex_to_rgba(PALETTE["cream"][4]),
}

EGGPLANT_BUSH_GRID = [
    ".. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. G0 G0  G0 G0 G0 G0  .. .. .. ..  .. .. G0 G0  G0 G0 G0 G0  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  G0 G0 G5 G6  G6 G5 G5 G4  G0 G0 .. ..  G0 G0 G4 G5  G4 G4 G3 G2  G0 G0 .. ..  .. .. .. ..",
    ".. .. .. G0  G5 G6 G6 G5  G5 G4 G4 G3  G3 G0 G0 G0  G0 G0 G3 G4  G4 G3 G3 G2  G2 G1 G0 ..  .. .. .. ..",
    ".. .. G0 G5  G6 G5 G5 G4  G5 G4 G2 G0  G0 G5 G6 G5  G4 G4 G0 G0  G3 G4 G3 G3  G2 G2 G1 G0  .. .. .. ..",
    ".. .. G0 G5  G5 G4 G5 G5  G4 G3 G0 G5  G6 G6 G5 G4  G5 G4 G3 G2  G0 G3 G3 G2  G2 G1 G1 G0  .. .. .. ..",
    ".. G0 G5 G5  G4 G4 G3 G4  G3 G2 G0 G5  G5 G5 G4 G5  G4 G3 G3 G2  G0 G2 G3 G3  G2 G2 G1 G1  G0 .. .. ..",
    ".. G0 G5 G6  G5 G4 G3 G2  G2 G0 G4 G5  G5 G4 G4 G5  G4 G3 G3 G2  G2 G0 G3 G4  G3 G2 G2 G1  G1 G0 .. ..",
    ".. G0 G6 G5  G5 G4 G4 G3  G2 G0 G4 G5  G4 G4 G3 G4  G3 G3 G2 G2  G1 G0 G3 G3  G3 G2 G2 G1  G1 G1 G0 ..",
    ".. G0 G5 G5  G4 G5 G4 G3  G2 G1 G0 G4  G4 G3 G3 G4  G3 G2 G2 G1  G0 G1 G3 G3  G2 G3 G2 G2  G1 G1 G0 ..",
    ".. G0 G5 G4  G4 G4 G3 G3  G2 G1 G1 G0  G4 G3 G3 G3  G2 G2 G1 G0  G1 G2 G3 G3  G2 G2 G2 G1  G1 G1 G0 ..",
    ".. G0 G4 G4  G3 G4 G3 G2  G2 G1 G0 G1  G0 G3 G3 G2  G2 G1 G0 G1  G1 G2 G2 G3  G2 G2 G1 G1  G1 G1 G0 ..",
    ".. G0 G4 G3  G3 G3 G2 G2  G1 G0 M2 M1  G0 G0 G2 G2  G0 G0 G1 G1  G0 G1 G2 G2  G2 G2 G1 G1  G1 G0 .. ..",
    ".. G0 G3 G3  G2 G2 G1 G0  M3 M3 M2 M1  M1 G0 G1 G0  G1 G1 G0 M2  M1 G0 G1 G2  G2 G1 G1 G1  G1 G0 .. ..",
    ".. .. G0 G3  G2 G2 G0 M3  M3 M2 M2 M1  M1 G0 G0 G1  G0 G0 M2 M2  M1 M1 M1 G0  G1 G2 G1 G1  G0 .. .. ..",
    ".. .. G0 G2  G1 G0 P0 M3  G0 P3 M2 G0  M1 P0 G0 W0  W1 G0 P0 M2  G0 M1 G0 M1  P0 G0 G1 G1  G0 .. .. ..",
    ".. .. .. G0  G0 .. P0 P3  P2 P3 P2 P1  P1 P0 G0 W2  W1 G0 P0 P3  P2 P2 P1 P1  P1 P0 G0 G1  G0 .. .. ..",
    ".. .. .. ..  .. .. P0 P3  P4 P3 P3 P2  P1 P0 W0 W2  W1 W0 P0 P3  P4 P3 P2 P2  P1 P1 P0 G0  .. .. .. ..",
    ".. .. .. ..  .. .. P0 P3  P4 P5 P3 P3  P2 P1 P0 W2  W1 W0 P0 P3  P4 P5 P3 P2  P2 P1 P1 P0  .. .. .. ..",
    ".. .. .. ..  .. .. P0 P3  P5 P6 P4 P3  P2 P2 P1 P0  W1 W1 W0 P0  P4 P6 P4 P3  P2 P2 P1 P1  P0 .. .. ..",
    ".. .. .. ..  .. .. P0 P3  P5 P6 P4 P3  P3 P2 P1 P0  W2 W1 W0 P0  P4 P6 P5 P3  P3 P2 P2 P1  P1 P0 .. ..",
    ".. .. .. ..  .. .. P0 P3  P4 P5 P5 P4  P3 P2 P2 P1  P0 W1 W0 P0  P3 P4 P4 P3  P3 P2 P2 P1  P1 P0 .. ..",
    ".. .. .. ..  .. .. P0 P3  P3 P4 P5 P4  P3 P3 P2 P1  P0 W2 W1 W0  P0 P3 P4 P3  P3 P2 P2 P1  P1 P0 .. ..",
    ".. .. .. ..  .. .. P0 P2  P3 P4 P6 P4  P3 P3 P2 P2  P1 P0 W1 W0  P0 P3 P3 P3  P2 P2 P1 P1  P1 P0 .. ..",
    ".. .. .. ..  .. .. .. P0  P3 P3 P4 P4  P3 P3 P2 P2  P1 P0 W2 W1  W0 P0 P2 P3  P2 P2 P1 P1  P0 .. .. ..",
    ".. .. .. ..  .. .. .. P0  P2 P3 P4 P5  P3 P3 P2 P1  P1 P0 W2 W1  W0 .. P0 P2  P2 P1 P1 P0  .. .. .. ..",
    ".. .. .. ..  .. .. .. E0  E0 P0 P3 P3  P3 P2 P2 P1  P1 P0 W1 W1  E0 E0 P0 P0  P0 P0 P0 ..  .. .. .. ..",
    ".. .. .. ..  .. .. E0 E2  E1 P0 P2 P3  P2 P2 P1 P1  P0 E1 E0 E0  E1 E2 E1 E0  E0 E1 E0 ..  .. .. .. ..",
    ".. .. .. ..  .. E0 E3 E2  E1 E0 P0 P2  P2 P1 P1 P0  E0 E2 E3 E2  E2 E1 E1 E0  E0 .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. E0 E1  E1 E0 P0 P0  P0 P0 P0 P0  E0 E1 E2 E1  E1 E0 E0 ..  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. .. ..  E0 E0 E0 E0  E0 E0 E0 E0  E0 E0 E0 E0  .. .. .. ..  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..",
]

FENNEL_BULB_GRID = [
    ".. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. .. ..  .. .. .. ..  F0 F0 .. F0  F0 F0 .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. F0 F0 F0  .. .. .. F0  T6 F6 F0 F5  T5 F4 F0 ..  .. .. .. ..  .. .. .. ..  .. .. .. ..",
    ".. .. .. F0  F0 T6 F6 F5  F0 .. F0 T6  F6 T5 F5 T5  F4 F3 F2 F0  .. .. F0 F0  F0 F0 F0 ..  .. .. .. ..",
    ".. .. F0 T6  F6 T5 F5 F4  T5 F0 F0 F5  T6 F5 F4 F5  T4 F3 F2 F0  .. F0 T5 F5  F4 F3 F2 F0  .. .. .. ..",
    ".. F0 T6 F6  F5 F0 T5 F5  F4 F3 F0 F4  F5 T5 F4 F3  F4 F2 F1 F0  F0 T5 F5 T4  F4 F3 F2 F1  F0 .. .. ..",
    ".. F0 F5 T5  F4 F3 F4 F5  F3 F2 F0 F0  F0 F4 F5 F4  F3 F2 F0 ..  F0 F4 T4 F4  F3 F2 F3 F2  F1 F0 .. ..",
    ".. F0 F4 F0  F0 F4 T5 F4  F3 F2 F0 ..  F0 F4 F5 F3  F3 F2 F0 ..  .. F0 F4 F4  F3 F2 F0 F2  F1 F0 .. ..",
    ".. F0 F3 F0  .. F0 F5 F4  F3 F2 F0 ..  .. F0 F5 F4  F3 F2 F0 ..  .. F0 F4 F3  F2 F0 .. F0  F2 F1 F0 ..",
    ".. .. F0 ..  .. F0 F5 F4  F3 F0 .. ..  .. F0 F5 F4  F3 F2 F0 ..  .. .. F0 F4  F3 F2 F0 ..  F0 F0 F0 ..",
    ".. .. .. ..  .. F0 F5 F4  F3 F0 .. ..  .. F0 F5 F4  F3 F2 F0 ..  .. .. F0 F4  F3 F2 F0 ..  .. .. .. ..",
    ".. .. .. ..  .. .. F0 F5  F4 F3 F0 ..  .. F0 F6 F5  F4 F2 F0 ..  .. F0 F4 F3  F2 F0 .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. F0 F6  F5 F3 F0 ..  .. F0 F6 M5  F4 F2 F0 ..  .. F0 F5 F4  F2 F0 .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. F0 F6  M5 F4 F2 F0  .. F0 M5 C7  M4 F3 F0 ..  F0 M5 M4 F3  F2 F0 .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. F0 M5  C7 M5 M4 F0  F0 M5 C7 C7  M5 M4 F0 F0  M4 C7 M5 M4  F2 F0 .. ..  .. .. .. ..",
    ".. .. .. ..  .. B0 C7 B5  B5 C7 B4 B0  C7 B5 B6 B5  C7 B3 B0 B2  C7 B4 B3 C7  M4 B0 .. ..  .. .. .. ..",
    ".. .. .. ..  .. B0 B5 B6  B5 B5 B4 B1  B5 B6 B5 B4  B4 B3 B1 B3  B4 B4 B3 B2  B1 B0 .. ..  .. .. .. ..",
    ".. .. .. ..  B0 B5 B6 B6  B5 B5 B4 B1  B5 B6 B5 B5  B4 B3 B1 B3  B4 B4 B3 B3  B2 B1 B0 ..  .. .. .. ..",
    ".. .. .. ..  B0 B5 B6 B5  B1 B5 B6 B5  B1 B5 B6 B5  B4 B3 B3 B1  B3 B4 B3 B1  B2 B2 B1 B0  .. .. .. ..",
    ".. .. .. ..  B0 B6 B6 B5  B1 B5 B6 B5  B1 B5 B5 B4  B4 B3 B2 B1  B3 B4 B3 B1  B3 B2 B1 B0  .. .. .. ..",
    ".. .. .. ..  B0 B6 B5 B4  B1 B5 B6 B5  B5 B1 B5 B5  B4 B3 B1 B3  B4 B3 B2 B1  B3 B2 B1 B0  .. .. .. ..",
    ".. .. .. ..  B0 B5 B5 B4  B1 B5 B6 B6  B5 B1 B5 B4  B4 B2 B1 B3  B4 B3 B2 B1  B2 B2 B1 B0  .. .. .. ..",
    ".. .. .. ..  B0 B5 B4 B4  B1 B5 B6 B5  B5 B4 B1 B5  B3 B1 B3 B4  B3 B3 B2 B1  B2 B1 B1 B0  .. .. .. ..",
    ".. .. .. ..  B0 B5 B4 B3  B1 B5 B5 B5  B5 B4 B1 B4  B2 B1 B3 B3  B3 B2 B2 B1  B2 B1 B1 B0  .. .. .. ..",
    ".. .. .. ..  B0 B4 B4 B3  B3 B1 B5 B5  B5 B4 B4 B1  B1 B3 B3 B3  B2 B2 B1 B2  B2 B1 B0 B0  .. .. .. ..",
    ".. .. .. E0  B0 B4 B3 B3  B2 B1 B5 B5  B4 B4 B4 B4  B3 B1 B2 B3  B2 B2 B1 B2  B1 B1 B0 E0  .. .. .. ..",
    ".. .. E0 E3  E2 B0 B3 B2  B2 B1 B4 B4  B4 B4 B3 B3  B3 B2 B1 B2  B2 B1 B1 B1  B1 B0 E1 E1  E0 .. .. ..",
    ".. .. E0 E4  E3 E1 B0 B2  B1 B0 B3 B4  B4 B3 B3 B3  B2 B2 B1 B1  B1 B1 B0 B1  B0 E1 E2 E1  E0 .. .. ..",
    ".. .. .. E0  E3 E2 E1 B0  B0 B0 B2 B3  B3 B3 B2 B2  B2 B1 B1 B1  B0 B0 B0 E1  E2 E2 E1 E0  .. .. .. ..",
    ".. .. .. ..  E0 E2 E2 E1  E1 E0 B0 B0  B0 B0 B0 B0  B0 B0 B0 B0  E0 E1 E2 E1  E1 E0 E0 ..  .. .. .. ..",
    ".. .. .. ..  .. .. E0 E0  E1 E1 E0 E0  E1 E2 E1 E0  E0 E1 E0 E0  E0 E0 E0 E0  .. .. .. ..  .. .. .. ..",
    ".. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..  .. .. .. ..",
]

STRAWBERRY_BOULDER_GRID = [
    ".. .. .. ..  .. .. G0 G0  G0 G0 .. ..  .. .. .. ..",
    ".. .. .. G0  G0 G0 G4 G5  G2 G1 G0 G0  G0 .. .. ..",
    ".. .. G0 G4  G5 G4 G3 G1  G2 G3 G2 G1  G1 G0 .. ..",
    ".. G0 G4 G5  G5 G4 G3 G3  G4 G3 G2 G2  G1 G1 G0 ..",
    ".. G0 G4 G4  G3 G4 G4 G3  G3 G2 G2 G1  G2 G1 G0 ..",
    ".. G0 G3 G3  G0 G3 G3 G2  G0 G2 G2 G0  G1 G1 G0 ..",
    ".. R0 G0 G0  R4 G0 G0 G0  R2 G0 G0 R2  G0 G0 R0 ..",
    ".. R0 R4 R5  C1 R4 R2 R3  R3 R2 R2 C2  R1 R1 R0 ..",
    ".. R0 R4 R5  R4 R4 R3 C1  R3 R3 R2 R1  R1 R1 R0 ..",
    ".. .. R0 R4  R4 R3 R3 R2  R3 R2 R2 R1  R1 R0 .. ..",
    ".. .. R0 R4  R3 C1 R3 R3  R2 C2 R1 R1  R1 R0 .. ..",
    ".. .. .. R0  R4 R2 R3 R3  R2 R1 R1 R1  R0 .. .. ..",
    ".. .. .. ..  R0 R3 R3 C2  R2 R1 R1 R0  .. .. .. ..",
    ".. .. .. E0  R0 R2 R2 R1  R1 R1 R1 R0  E0 .. .. ..",
    ".. .. .. E0  E1 R0 R0 R0  R0 R0 R0 E1  E0 .. .. ..",
    ".. .. .. ..  .. E0 E0 E0  E0 E0 E0 ..  .. .. .. ..",
]


def render_grid(grid, expected_size, sprite_id):
    w, h = expected_size
    if len(grid) != h:
        raise ValueError(f"{sprite_id}: expected {h} rows, got {len(grid)}")
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    for y, row in enumerate(grid):
        cols = row.split()
        if len(cols) != w:
            raise ValueError(f"{sprite_id}: row {y} expected {w} cols, got {len(cols)}")
        for x, tok in enumerate(cols):
            if tok not in TOKENS:
                raise ValueError(f"{sprite_id}: unknown token '{tok}' at ({x}, {y})")
            rgba = TOKENS[tok]
            if rgba is not None:
                draw.point((x, y), fill=rgba)
    return img


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    specs = [
        ("fa-eggplant-bush", (32, 32), EGGPLANT_BUSH_GRID),
        ("fa-fennel-bulb", (32, 32), FENNEL_BULB_GRID),
        ("fa-garden-strawberry-boulder", (16, 16), STRAWBERRY_BOULDER_GRID),
    ]

    for sprite_id, size, grid in specs:
        img = render_grid(grid, size, sprite_id)
        validate_image(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()