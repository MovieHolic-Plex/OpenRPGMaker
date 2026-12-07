import { spawnSync } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import type { StructureKitDef, TilesetDef } from "../../../project/types";
import { kitServesBuilding, kitTier } from "../../../project/kitTier";
import { askedBuildingKits, isSeatableBuilding, nearestBuildingKits } from "../../../editor/tools/beodeulAskedBuildings";
import { bboxVillageCatalog } from "../../../editor/tools/bboxVillage";
import { kitInteriorKinds, tierProgramFor, tierTableOf } from "../../../editor/handInterior/tierPlan";
import { matchesQuery } from "../../../editor/tools/sharedDesignCatalog";

const ROOT = resolve(import.meta.dirname, "../../../..");
const SUBREPO = join(ROOT, "harness/building-gen");
const SEED_PATH = join(ROOT, "harness-data/building-gen-v2/seed.json");
const CATALOG_ROOT = join(ROOT, "tiledata/beodeul-city/bgen-v1/catalog100");

interface V2PackEntry {
  readonly slug: string;
  readonly title: string;
  readonly script: string;
  readonly spec: string;
  readonly expectedTypes: number;
  readonly archetypeFocus: string;
}

interface V2Seed {
  readonly schema: string;
  readonly version: number;
  readonly packs: readonly V2PackEntry[];
}

function loadSeed(): V2Seed {
  if (!existsSync(SEED_PATH)) throw new Error(`Missing seed file: ${SEED_PATH}`);
  return JSON.parse(readFileSync(SEED_PATH, "utf8")) as V2Seed;
}

function runPy(args: string[]): number {
  const res = spawnSync("python3", args, {
    cwd: ROOT,
    stdio: "inherit",
    env: { ...process.env, PYTHONPATH: SUBREPO },
  });
  return res.status ?? 1;
}

function cmdStatus(): number {
  const seed = loadSeed();
  let totalTypes = 0;
  let totalNewParts = 0;
  let missing = 0;
  console.log("=== building-gen-v2 (2-Layer Modular Catalog + Spatial Depth SD1~SD5) ===");
  for (const p of seed.packs) {
    const absSpec = join(ROOT, p.spec);
    if (!existsSync(absSpec)) {
      console.log(`  [MISSING] ${p.slug.padEnd(28)} expected=${p.expectedTypes}`);
      missing += 1;
      continue;
    }
    const doc = JSON.parse(readFileSync(absSpec, "utf8")) as {
      typesCount: number;
      newPartsCount: number;
      unique2LayerTiles: number;
      pvErrors: number;
      overlapErrors: number;
    };
    totalTypes += doc.typesCount;
    totalNewParts += doc.newPartsCount;
    console.log(
      `  [OK]      ${p.slug.padEnd(28)} types=${String(doc.typesCount).padStart(2)} newParts=${String(doc.newPartsCount).padStart(2)} tiles=${String(doc.unique2LayerTiles).padStart(3)} pv=${doc.pvErrors} ov=${doc.overlapErrors}`,
    );
  }
  const manifestPath = join(CATALOG_ROOT, "catalog100_manifest.json");
  if (existsSync(manifestPath)) {
    const m = JSON.parse(readFileSync(manifestPath, "utf8")) as {
      totalTypes: number;
      addedUniqueTiles: number;
      naiveFlatCells: number;
      tileCompressionRatio: number;
      pinDiffs: number;
      newCount: number;
    };
    console.log(
      `\nBaked manifest: types=${m.totalTypes}, addedTiles=${m.addedUniqueTiles}/${m.naiveFlatCells} (${m.tileCompressionRatio}x), count=${m.newCount}, pinDiffs=${m.pinDiffs}`,
    );
  }
  console.log(`Totals: packs=${seed.packs.length} (missing=${missing}), types=${totalTypes}, newParts=${totalNewParts}`);
  return missing > 0 ? 1 : 0;
}

function cmdInventory(): number {
  const code = `
from pathlib import Path
from PIL import Image
root = Path('tiledata/beodeul-city/bgen-v1')
out = root / 'catalog100' / '_part_inventory.txt'
dirs = [('parts', root/'parts'), ('parts_v2', root/'parts_v2')]
for g in ('modular_styles', 'arch_types', 'catalog100'):
    if not (root/g).is_dir(): continue
    for sub in sorted((root/g).iterdir()):
        if (sub/'parts').is_dir():
            dirs.append((f'{g}/{sub.name}', sub/'parts'))
lines = []
total = 0
for label, d in dirs:
    items = []
    for p in sorted(d.glob('*.png')):
        with Image.open(p) as im:
            items.append(f'{p.stem}({im.width//16}x{im.height//16})')
    total += len(items)
    lines.append(f'=== {label} ({len(items)}) ===')
    lines.append(', '.join(items))
    lines.append('')
out.write_text('\\n'.join(lines), encoding='utf-8')
print(f'[building-gen-v2] wrote {out} ({total} parts across {len(dirs)} dirs)')
`;
  return runPy(["-c", code]);
}

function cmdBuild(rest: string[]): number {
  const seed = loadSeed();
  const packIdx = rest.indexOf("--pack");
  const target = packIdx >= 0 ? rest[packIdx + 1] : undefined;
  const list = target ? seed.packs.filter((p) => p.slug === target) : seed.packs;
  if (!list.length) {
    console.error(`Unknown --pack '${target}'`);
    return 1;
  }
  for (const p of list) {
    console.log(`[building-gen-v2] building ${p.slug} (${p.script})...`);
    const rc = runPy([join(ROOT, p.script)]);
    if (rc !== 0) return rc;
  }
  return 0;
}

function cmdVerify(): number {
  const seed = loadSeed();
  const code = `
import json
from pathlib import Path
from building_gen.catalog100_lib import UnifiedPartLibrary, verify_part_png
from building_gen.combinator import LayeredTileAtlas

seed = json.loads(Path(${JSON.stringify(SEED_PATH)}).read_text(encoding='utf-8'))
root = Path(${JSON.stringify(ROOT)})
extra = [root / Path(p['spec']).parent / 'parts' for p in seed['packs'] if (root / Path(p['spec']).parent / 'parts').is_dir()]
lib = UnifiedPartLibrary(extra)
atlas = LayeredTileAtlas()
seen = set()
total = 0
for p in seed['packs']:
    sp = root / p['spec']
    assert sp.is_file(), f"Missing pack_spec: {sp}"
    doc = json.loads(sp.read_text(encoding='utf-8'))
    assert doc['pvErrors'] == 0 and doc['overlapErrors'] == 0, f"{p['slug']}: gate errors"
    bs = doc['buildings']
    assert len(bs) == p['expectedTypes'], f"{p['slug']}: got {len(bs)} expected {p['expectedTypes']}"
    for b in bs:
        assert b['id'] not in seen, f"Duplicate building id: {b['id']}"
        seen.add(b['id'])
        res = lib.compile_building(b, atlas, render_images=True)
        assert res['pixelDiff'] == 0, f"{b['id']}: pixelDiff != 0"
        verify_part_png(res['closedImage'], b['id'])
        assert b.get('doorEvents'), f"{b['id']}: missing doorEvents"
        assert b.get('tags') and b.get('interior') and b.get('cat'), f"{b['id']}: incomplete assistant metadata"
        total += 1
print(f"[building-gen-v2] VERIFY PASS: {len(seed['packs'])} packs, {total} buildings, {atlas.total_tiles} unique 2-layer tiles, pv=0, overlap=0, diff=0")
`;
  return runPy(["-c", code]);
}

function cmdVerifyAssistant(): number {
  const seed = loadSeed();
  const expectedTotal = seed.packs.reduce((a, p) => a + p.expectedTypes, 0);
  const ts = JSON.parse(readFileSync(join(ROOT, "src/assets/beodeulCityTileset.json"), "utf8")) as TilesetDef;
  const kits = (ts.structureKits ?? []) as StructureKitDef[];
  const m100 = kits.filter((k) => k.id.startsWith("bd-bgen-m100-"));
  if (m100.length < expectedTotal) {
    console.error(`[building-gen-v2] expected >= ${expectedTotal} bd-bgen-m100-* kits, found ${m100.length}`);
    return 1;
  }

  const entranceTids = new Set<number>();
  const nonEntranceTids = new Set<number>();
  const passArr = ts.passability as { down?: boolean }[];
  const table = tierTableOf("beodeul_city");
  if (!table) {
    console.error("[building-gen-v2] missing beodeul_city tierTable");
    return 1;
  }

  let seatable = 0;
  let courtyardOk = 0;
  let courtyardTotal = 0;
  let multiRoomOk = 0;
  let multiRoomTotal = 0;

  for (const k of m100) {
    if (isSeatableBuilding(k)) seatable += 1;
    const t = kitTier(k);
    const entParts = (k.parts ?? []).filter((p) => p.kind === "entrance");
    if (!entParts.length) {
      console.error(`[building-gen-v2] ${k.id} missing entrance part`);
      return 1;
    }
    const entCells = new Set<string>();
    for (const p of entParts) {
      for (let x = p.dx; x < p.dx + (p.w ?? 1); x++) {
        entCells.add(`${x},${p.dy}`);
        const row = k.rows?.[p.dy];
        const lo = row?.tiles?.[x] ?? -1;
        const up = row?.upperTiles?.[x] ?? -1;
        if (lo >= 0) {
          entranceTids.add(lo);
          if (passArr[lo]?.down !== false) {
            console.error(`[building-gen-v2] entrance tile ${lo} in ${k.id} is passable`);
            return 1;
          }
        }
        if (up >= 0) entranceTids.add(up);
        if (p.dy < k.height - 1) {
          courtyardTotal += 1;
          const frow = k.rows?.[p.dy + 1];
          const flo = frow?.tiles?.[x] ?? -1;
          const fup = frow?.upperTiles?.[x] ?? -1;
          const loPass = flo < 0 || passArr[flo]?.down === true;
          const upPass = fup < 0 || passArr[fup]?.down === true;
          if (loPass && upPass) courtyardOk += 1;
          else {
            console.error(`[building-gen-v2] blocked recessed front (${x},${p.dy + 1}) in ${k.id}`);
            return 1;
          }
        }
      }
    }
    for (let y = 0; y < k.height; y++) {
      const r = k.rows?.[y];
      for (let x = 0; x < k.width; x++) {
        if (entCells.has(`${x},${y}`)) continue;
        const lo = r?.tiles?.[x] ?? -1;
        const up = r?.upperTiles?.[x] ?? -1;
        if (lo >= 0) nonEntranceTids.add(lo);
        if (up >= 0) nonEntranceTids.add(up);
      }
    }
    if (t && t !== "small") {
      multiRoomTotal += 1;
      const tags = k.ai?.tags ?? [];
      const cat = tags.find((x) => x.startsWith("cat:"))?.slice(4);
      const kinds = kitInteriorKinds(table, tags);
      if (tierProgramFor(table, t, kinds, k.id, cat)) multiRoomOk += 1;
      else {
        console.error(`[building-gen-v2] no multi-room tierPlan for ${k.id} (${t}, ${cat}, ${kinds.join("+")})`);
        return 1;
      }
    }
  }

  let collisions = 0;
  for (const tid of entranceTids) if (nonEntranceTids.has(tid)) collisions += 1;
  if (collisions > 0) {
    console.error(`[building-gen-v2] entrance/wall tile collisions=${collisions}`);
    return 1;
  }

  const bboxCount = bboxVillageCatalog(ts).filter((b) => b.id.startsWith("bd-bgen-m100-")).length;
  const queries = [
    "빵집", "여관", "대장간", "풍차", "물레방아", "온실", "천문대", "도서관",
    "등대", "어시장", "대성당", "시계탑", "은행", "우체국", "길드", "대저택",
    "망루", "성문", "감옥", "병영", "마구간", "우물", "폐가", "사당", "평지붕",
    "bakery", "windmill", "lighthouse", "prison", "observatory", "library", "cathedral", "smithy", "tavern", "flatroof",
  ];
  for (const q of queries) {
    const a = askedBuildingKits(kits, q).filter((k) => k.id.startsWith("bd-bgen-m100-"));
    const n = nearestBuildingKits(kits, q).kits.filter((k) => k.id.startsWith("bd-bgen-m100-"));
    const m = m100.filter((k) => matchesQuery({ id: `kit:beodeul_city/${k.id}`, name: k.name ?? k.id, tags: k.ai?.tags ?? [] }, q));
    if ((!a.length && !n.length) || !m.length) {
      console.error(`[building-gen-v2] assistant query failed for "${q}"`);
      return 1;
    }
  }

  const coreNeeds = [
    { kinds: ["house", "living"], tiers: ["small", "medium"], cat: "town" },
    { kinds: ["shop", "general_store"], tiers: ["medium"], cat: "town" },
    { kinds: ["tavern"], tiers: ["medium", "large"], cat: "town" },
    { kinds: ["smithy", "forge"], tiers: ["medium", "large"], cat: "town" },
    { kinds: ["apothecary", "pharmacy_shop"], tiers: ["small", "medium"], cat: "town" },
    { kinds: ["chapel"], tiers: ["medium", "large", "xlarge"], cat: "town" },
    { kinds: ["great_hall"], tiers: ["large", "xlarge"], cat: "town" },
    { kinds: ["study", "library"], tiers: ["medium", "large"], cat: "town" },
    { kinds: ["warehouse", "storeroom"], tiers: ["large", "xlarge"], cat: "harbour" },
    { kinds: ["barracks", "guard_room", "jail"], tiers: ["small", "medium", "large", "xlarge"], cat: "castle" },
  ];
  for (const need of coreNeeds) {
    if (!m100.some((k) => kitServesBuilding(k, need))) {
      console.error(`[building-gen-v2] no kit serves need ${JSON.stringify(need)}`);
      return 1;
    }
  }

  console.log(
    JSON.stringify(
      {
        status: "PASS",
        bakedTypes: m100.length,
        seatable: `${seatable}/${m100.length}`,
        bboxVillage: `${bboxCount}/${m100.length}`,
        entranceWallCollisions: collisions,
        courtyardApproachPassable: `${courtyardOk}/${courtyardTotal}`,
        multiRoomInteriorMatched: `${multiRoomOk}/${multiRoomTotal}`,
        queriesVerified: `${queries.length}/${queries.length}`,
      },
      null,
      2,
    ),
  );
  return 0;
}

export async function run(argv: string[]): Promise<number> {
  const [stage = "status", ...rest] = argv;
  if (stage === "status") return cmdStatus();
  if (stage === "inventory") return cmdInventory();
  if (stage === "build") return cmdBuild(rest);
  if (stage === "verify") return cmdVerify();
  if (stage === "bake") return runPy(["-m", "building_gen.bake_catalog100", ...rest]);
  if (stage === "verify-assistant") return cmdVerifyAssistant();
  console.error(`알 수 없는 단계: ${stage} (status|inventory|build|verify|bake|verify-assistant)`);
  return 1;
}
