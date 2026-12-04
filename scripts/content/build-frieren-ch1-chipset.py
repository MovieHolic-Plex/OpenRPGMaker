#!/usr/bin/env python3
"""100% Pure Carbon Chipset Packager for Frieren Map 1 & Map 2 (512px wide, 32 cols x 16px).

Packs EVERY Carbon `object-gen-v2` landmark/building/foliage/prop AND full 47-blob
`objectgen_v2/terrain.py` autotile sets (`b00..b15` + all 47 `mXXX` edge/corner tiles)
verbatim with ZERO procedural fallback pixels (`pure_black=0`, `av=0`).
"""
import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "harness/object-gen-v2"))
from objectgen_v2.terrain import CANON_47  # noqa: E402

PILOT = ROOT / "qa-runs/frieren-pilot"
OUT_DIR = PILOT / "prototype"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TILE = 16
COLS = 32  # 512px wide


class AtlasPacker:
    """Packs 16px tiles & multi-tile rectangular sprites onto a 32-column RGBA sheet."""

    def __init__(self, cols: int = COLS):
        self.cols = cols
        self.occupied: set[tuple[int, int]] = set()
        self.placements: list[tuple[Image.Image, int, int]] = []
        self.max_row = 0
        # Reserve (0, 0) as Tile 0 = Pure Transparent Sky Void!
        self.occupied.add((0, 0))

    def alloc_rect(self, tw: int, th: int) -> tuple[int, int]:
        row = 0
        while True:
            for col in range(0, self.cols - tw + 1):
                if all((col + dx, row + dy) not in self.occupied for dy in range(th) for dx in range(tw)):
                    for dy in range(th):
                        for dx in range(tw):
                            self.occupied.add((col + dx, row + dy))
                    self.max_row = max(self.max_row, row + th)
                    return col, row
            row += 1

    def add_image(self, path: Path) -> list[int]:
        im = Image.open(path).convert("RGBA")
        assert im.width % TILE == 0 and im.height % TILE == 0, f"{path} size {im.size} not multiple of {TILE}"
        tw, th = im.width // TILE, im.height // TILE
        col, row = self.alloc_rect(tw, th)
        self.placements.append((im, col, row))
        return [(row + dy) * self.cols + (col + dx) for dy in range(th) for dx in range(tw)]

    def add_terrain_47(self, cells_dir: Path, include_edges: bool = True) -> dict:
        body = [self.add_image(cells_dir / f"b{i:02d}.png")[0] for i in range(16)]
        masks = {}
        if include_edges:
            for m in CANON_47:
                masks[str(m)] = self.add_image(cells_dir / f"m{m:03d}.png")[0]
        return {"body": body, "masks": masks}

    def render(self) -> Image.Image:
        h_rows = max(1, self.max_row)
        sheet = Image.new("RGBA", (self.cols * TILE, h_rows * TILE), (0, 0, 0, 0))
        for im, col, row in self.placements:
            sheet.paste(im, (col * TILE, row * TILE), im)
        return sheet


def main():
    packer = AtlasPacker(COLS)

    # 1) Single-tile special pieces (16x16)
    cliff_north_lip = packer.add_image(PILOT / "carbon-env-terrain/edges/pieces/cliff_north_lip.png")[0]
    cliff_south_drop = packer.add_image(PILOT / "carbon-env-terrain/edges/pieces/cliff_south_drop.png")[0]
    parapet = packer.add_image(PILOT / "carbon-env-objects/pieces/stone_parapet_seg.png")[0]
    flower_tuft = packer.add_image(PILOT / "carbon-env-objects/pieces/bluemoon_flower_tuft.png")[0]
    signpost = packer.add_image(PILOT / "carbon-env-objects/pieces/wooden_signpost.png")[0]
    campfire = packer.add_image(PILOT / "carbon-env-objects/pieces/camp_fire.png")[0]

    # 2) Full 47-blob Carbon Terrains (seamless 16-subcell bodies + 47 canonical edge/corner blobs!)
    terrains = {
        "pastoral_grass": packer.add_terrain_47(PILOT / "carbon-env-terrain/cells/pastoral_grass", include_edges=False),
        "bluemoon_meadow": packer.add_terrain_47(PILOT / "track2-terrain/cells/bluemoon_meadow", include_edges=True),
        "northern_plateau_road": packer.add_terrain_47(PILOT / "track2-terrain/cells/northern_plateau_road", include_edges=True),
        "royal_plaza_stone": packer.add_terrain_47(PILOT / "carbon-env-terrain/cells/royal_plaza_stone", include_edges=True),
        "canyon_cliff_rock": packer.add_terrain_47(PILOT / "carbon-env-terrain/cells/canyon_cliff_rock", include_edges=True),
    }

    # 3) Heroic Landmarks & European Half-Timbered Buildings (100% Carbon!)
    objects = {
        "himmel_statue_grand": {"w": 3, "h": 5, "ids": packer.add_image(PILOT / "carbon-landmarks/pieces/himmel_statue_grand.png")},
        "frieren_cottage_red": {"w": 5, "h": 6, "ids": packer.add_image(PILOT / "carbon-landmarks/pieces/frieren_cottage_red.png")},
        "frieren_chapel_slate": {"w": 5, "h": 7, "ids": packer.add_image(PILOT / "carbon-landmarks/pieces/frieren_chapel_slate.png")},
        "overlook_gazebo_arch": {"w": 4, "h": 4, "ids": packer.add_image(PILOT / "carbon-landmarks/pieces/overlook_gazebo_arch.png")},
        # Dense Foliage, Village & Camp Props (100% Carbon!)
        "oak_tree_grand": {"w": 3, "h": 4, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/oak_tree_grand.png")},
        "pine_cluster": {"w": 3, "h": 4, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/pine_cluster.png")},
        "camp_tent_pack": {"w": 3, "h": 3, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/camp_tent_pack.png")},
        "stone_well": {"w": 2, "h": 2, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/stone_well.png")},
        "hedge_bush_wide": {"w": 2, "h": 1, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/hedge_bush_wide.png")},
        "stone_wall_h": {"w": 2, "h": 1, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/stone_wall_h.png")},
        "wood_fence_h": {"w": 2, "h": 1, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/wood_fence_h.png")},
        "plaza_bench": {"w": 2, "h": 1, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/plaza_bench.png")},
        "flower_planter": {"w": 2, "h": 1, "ids": packer.add_image(PILOT / "carbon-foliage-props/pieces/flower_planter.png")},
        # Signature & Auxiliary Props (100% Carbon!)
        "mimic_chest": {"w": 2, "h": 2, "ids": packer.add_image(PILOT / "track2-objects/pieces/mimic_chest.png")},
        "grimoire_lectern": {"w": 2, "h": 2, "ids": packer.add_image(PILOT / "track2-objects/pieces/grimoire_lectern.png")},
        "highland_pine": {"w": 2, "h": 3, "ids": packer.add_image(PILOT / "carbon-env-objects/pieces/highland_pine.png")},
        "silver_birch": {"w": 2, "h": 3, "ids": packer.add_image(PILOT / "carbon-env-objects/pieces/silver_birch.png")},
        "plaza_lantern": {"w": 1, "h": 2, "ids": packer.add_image(PILOT / "carbon-env-objects/pieces/plaza_lantern.png")},
        "mossy_boulder": {"w": 2, "h": 2, "ids": packer.add_image(PILOT / "carbon-env-objects/pieces/mossy_boulder.png")},
    }

    sheet = packer.render()
    px_w, px_h = sheet.size
    total_tiles = (px_w // TILE) * (px_h // TILE)

    # Purity check: zero pure-black (#000000) & binary alpha (0 or 255)
    pure_black = 0
    semi_alpha = 0
    for r, g, b, a in sheet.get_flattened_data():
        if a not in (0, 255):
            semi_alpha += 1
        elif a == 255 and (r, g, b) == (0, 0, 0):
            pure_black += 1
    assert pure_black == 0 and semi_alpha == 0, f"Purity failed: pure_black={pure_black}, semi_alpha={semi_alpha}"

    out_png = OUT_DIR / "frieren_ch1_chipset.png"
    sheet.save(out_png, "PNG")
    sheet.resize((px_w * 2, px_h * 2), Image.Resampling.NEAREST).save(OUT_DIR / "frieren_ch1_chipset_x2.png", "PNG")

    # Passability (solid tiles: footprints of buildings, trunks, statue base, walls, cliff drop/rock, sky void)
    solid = set([
        0, cliff_south_drop, parapet, signpost, campfire,
        *terrains["canyon_cliff_rock"]["body"],
        *terrains["canyon_cliff_rock"]["masks"].values(),
    ])

    def block_bottom_rows(obj_key: str, bottom_rows: int) -> None:
        o = objects[obj_key]
        w, h, ids = o["w"], o["h"], o["ids"]
        for row in range(max(0, h - bottom_rows), h):
            for col in range(w):
                solid.add(ids[row * w + col])

    # Buildings block their wall/foundation footprint; top roof rows stay walkable/overhang
    block_bottom_rows("frieren_cottage_red", 4)
    block_bottom_rows("frieren_chapel_slate", 4)
    block_bottom_rows("himmel_statue_grand", 2)
    # Gazebo arch: only left & right column bases block (center 2 tiles walkable!)
    arch = objects["overlook_gazebo_arch"]
    solid.add(arch["ids"][3 * 4 + 0])
    solid.add(arch["ids"][3 * 4 + 3])
    # Trees block trunk bases (bottom row or middle trunk)
    block_bottom_rows("oak_tree_grand", 1)
    block_bottom_rows("pine_cluster", 1)
    block_bottom_rows("highland_pine", 1)
    block_bottom_rows("silver_birch", 1)
    # Props block full footprint (or base)
    block_bottom_rows("camp_tent_pack", 2)
    block_bottom_rows("stone_well", 2)
    block_bottom_rows("hedge_bush_wide", 1)
    block_bottom_rows("stone_wall_h", 1)
    block_bottom_rows("wood_fence_h", 1)
    block_bottom_rows("plaza_bench", 1)
    block_bottom_rows("flower_planter", 1)
    block_bottom_rows("mimic_chest", 2)
    block_bottom_rows("grimoire_lectern", 2)
    block_bottom_rows("plaza_lantern", 1)
    block_bottom_rows("mossy_boulder", 2)

    manifest = {
        "chipsetPath": str(out_png),
        "assetProvenance": "100% Gemini 4 Carbon (medium) object-gen-v2 + 47-blob terrain.py (fable-city.json)",
        "tileSize": TILE,
        "tilesPerRow": COLS,
        "rows": px_h // TILE,
        "count": total_tiles,
        "width": px_w,
        "height": px_h,
        "purity": {"pureBlack": pure_black, "semiAlpha": semi_alpha},
        "singles": {
            "skyVoid": 0,
            "cliffNorthLip": cliff_north_lip,
            "cliffSouthDrop": cliff_south_drop,
            "parapet": parapet,
            "flowerMagicTile": flower_tuft,
            "signpost": signpost,
            "campfire": campfire,
        },
        "terrains": terrains,
        "objects": objects,
        "solidTiles": sorted(solid),
    }
    manifest_path = OUT_DIR / "frieren_ch1_chipset_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Pure Carbon 47-blob Chipset composed: {out_png} ({px_w}x{px_h}, {total_tiles} tiles, pure_black=0, av=0)")


if __name__ == "__main__":
    main()
