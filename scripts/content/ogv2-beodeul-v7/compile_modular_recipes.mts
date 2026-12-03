/**
 * Compile all 60 modular house recipes in `modular_recipes_v7.json` using the real baked tile IDs
 * in `src/assets/beodeulModularHouseParts.json`, updating `houses` metadata in `beodeulModularHouseParts.json`
 * and injecting the 60 assembled `bd-v7-mod-*` `StructureKitDef` kits into `src/assets/beodeulCityTileset.json`!
 */
import fs from "node:fs";
import path from "node:path";
import {
  assembleBeodeulModularHouse,
  type BeodeulV7HousePartsDoc,
  type BeodeulV7HouseSpec,
  type BeodeulV7HouseTemplateMeta,
} from "../../../src/project/beodeulModularHouseKit";

const ROOT = path.resolve(import.meta.dirname, "../../..");
const PARTS_PATH = path.join(ROOT, "src/assets/beodeulModularHouseParts.json");
const RECIPES_PATH = path.join(ROOT, "scripts/content/ogv2-beodeul-v7/modular_recipes_v7.json");
const TS_PATH = path.join(ROOT, "src/assets/beodeulCityTileset.json");

const partsDoc = JSON.parse(fs.readFileSync(PARTS_PATH, "utf8")) as BeodeulV7HousePartsDoc;
const recipesRaw = JSON.parse(fs.readFileSync(RECIPES_PATH, "utf8")) as {
  recipes?: BeodeulV7HouseSpec[];
  houses?: BeodeulV7HouseSpec[];
};
const recipes = recipesRaw.recipes ?? recipesRaw.houses ?? [];
if (recipes.length !== 60) {
  throw new Error(`Expected 60 modular house recipes, got ${recipes.length}`);
}

const assembledKits = [];
const houseMeta: BeodeulV7HouseTemplateMeta[] = [];

for (const spec of recipes) {
  const kit = assembleBeodeulModularHouse(spec, partsDoc);
  const nonEmptyCells = kit.rows.reduce(
    (acc, r) => acc + r.tiles.filter((t) => t >= 0).length + (r.upperTiles ?? []).filter((t) => t >= 0).length,
    0,
  );
  if (nonEmptyCells < 6) {
    throw new Error(`Assembled kit ${kit.id} has suspiciously few baked cells (${nonEmptyCells})`);
  }
  assembledKits.push(kit);
  const p0 = kit.parts?.[0];
  houseMeta.push({
    id: kit.id,
    name: kit.name,
    description: spec.description,
    shape: spec.shape ?? "gable",
    width: kit.width,
    height: kit.height,
    wall: spec.wall,
    roof: spec.roof,
    doorStamp: spec.doorStamp ?? null,
    doorDx: p0?.dx ?? 0,
    doorDy: p0?.dy ?? kit.height - 1,
    doorW: p0?.w ?? 1,
    tags: kit.ai?.tags ?? [],
  });
}

const nextPartsDoc = { ...partsDoc, houses: houseMeta };
fs.writeFileSync(PARTS_PATH, JSON.stringify(nextPartsDoc, null, 2) + "\n", "utf8");

const ts = JSON.parse(fs.readFileSync(TS_PATH, "utf8"));
const keptKits = (ts.structureKits ?? []).filter((k: { id: string }) => !k.id.startsWith("bd-v7-mod-"));
ts.structureKits = [...keptKits, ...assembledKits];
fs.writeFileSync(TS_PATH, JSON.stringify(ts) + "\n", "utf8");

console.log(`[compile-modular-recipes] Compiled & injected ${assembledKits.length} modular buildings into beodeulCityTileset.json!`);
process.exit(0);
