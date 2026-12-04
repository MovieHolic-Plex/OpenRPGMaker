/**
 * 프리렌 팬게임 1장 프로토타입 빌더 (Map 1 & Map 2 집중 고밀도판)
 * - 100% Pure Gemini 4 Carbon (medium) 에셋 (char-gen-v2 + object-gen-v2 + 47-blob terrain.py)
 * - Map 1: 왕도 외곽 — 힘멜 석상 마을 광장 (원작 2화: 청동 녹 벗기기 · 창월초 · 미믹)
 * - Map 2: 별이 내리는 협곡 — 반세기의 유성우 전망대 (원작 1화: 유성우 약속 · 야영지)
 *
 * 실행:
 *   npx vite-node --script scripts/content/build-frieren-ch1-prototype.mts
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { createStarterBlankProject } from "@/project/defaults/slimStarter";
import { retroPixelAnimationRecords } from "@/project/defaults/retroPixelAnimationRecords";
import { compilePluginAsync, buildProjectPluginRecord } from "@/editor/plugins/compilePlugin";
import { serialize, deserialize } from "@/project/io";
import { ensureHighResFullbodyPlayResolution } from "@/project/playResolution";
import type {
  ActorRecord,
  Command,
  GameEvent,
  GameMap,
  PassFlag,
  Project,
  ProjectPlugin,
  ResourceProfile,
  SkillRecord,
  StateRecord,
  TilesetDef,
  UploadedAsset,
} from "@/project/types";

const ROOT = resolve(process.cwd());
const PILOT = join(ROOT, "qa-runs/frieren-pilot");
const PROTO_DIR = join(PILOT, "prototype");
mkdirSync(PROTO_DIR, { recursive: true });

interface Terrain47Set {
  body: number[];
  masks: Record<string, number>;
}
interface ObjectStamp {
  w: number;
  h: number;
  ids: number[];
}
interface ChipsetManifest {
  chipsetPath: string;
  tileSize: number;
  tilesPerRow: number;
  rows: number;
  count: number;
  width: number;
  height: number;
  singles: {
    skyVoid: number;
    cliffNorthLip: number;
    cliffSouthDrop: number;
    parapet: number;
    flowerMagicTile: number;
    signpost: number;
    campfire: number;
  };
  terrains: {
    pastoral_grass: Terrain47Set;
    bluemoon_meadow: Terrain47Set;
    northern_plateau_road: Terrain47Set;
    royal_plaza_stone: Terrain47Set;
    canyon_cliff_rock: Terrain47Set;
  };
  objects: Record<string, ObjectStamp>;
  solidTiles: number[];
}

const manifest: ChipsetManifest = JSON.parse(
  readFileSync(join(PROTO_DIR, "frieren_ch1_chipset_manifest.json"), "utf8"),
);
const S = manifest.singles;
const TR = manifest.terrains;
const OBJ = manifest.objects;

function pngToDataUrl(absPath: string): string {
  return `data:image/png;base64,${readFileSync(absPath).toString("base64")}`;
}

function addUploadedAsset(
  project: Project,
  opts: {
    id: string;
    name: string;
    kind: UploadedAsset["kind"];
    filePath: string;
    tileWidth?: number;
    tileHeight?: number;
    imageWidth?: number;
    imageHeight?: number;
    meta?: UploadedAsset["meta"];
  },
): void {
  project.assets.uploaded[opts.id] = {
    id: opts.id,
    name: opts.name,
    kind: opts.kind,
    dataUrl: pngToDataUrl(opts.filePath),
    meta: opts.meta ?? {},
  };
  const profile: ResourceProfile = {
    kind: opts.kind === "tileset" ? "chipset" : opts.kind === "sprite" ? "charset" : opts.kind,
    name: opts.name,
    assetId: opts.id,
    ...(opts.tileWidth ? { tileWidth: opts.tileWidth } : {}),
    ...(opts.tileHeight ? { tileHeight: opts.tileHeight } : {}),
    ...(opts.imageWidth ? { imageWidth: opts.imageWidth } : {}),
    ...(opts.imageHeight ? { imageHeight: opts.imageHeight } : {}),
  };
  project.resourceProfiles.push(profile);
}

// ---------- Exact 47-Blob Autotile Helper (matches objectgen_v2/terrain.py CANON_47) ----------
function canonMask(m: number): number {
  const n = m & 1;
  const e = m & 2;
  const s = m & 4;
  const w = m & 8;
  let out = m & 15;
  if (n && e) out |= m & 16;
  if (s && e) out |= m & 32;
  if (s && w) out |= m & 64;
  if (n && w) out |= m & 128;
  return out;
}

function paintAutotile47(
  lower: number[],
  w: number,
  h: number,
  isIn: (x: number, y: number) => boolean,
  tset: Terrain47Set,
  outOfBoundsSame = true,
): void {
  const has = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= w || y >= h) return outOfBoundsSame;
    return isIn(x, y);
  };
  for (let y = 0; y < h; y++) {
    for (let x = 0; x < w; x++) {
      if (!isIn(x, y)) continue;
      let m = 0;
      if (has(x, y - 1)) m |= 1;
      if (has(x + 1, y)) m |= 2;
      if (has(x, y + 1)) m |= 4;
      if (has(x - 1, y)) m |= 8;
      if (has(x + 1, y - 1)) m |= 16;
      if (has(x + 1, y + 1)) m |= 32;
      if (has(x - 1, y + 1)) m |= 64;
      if (has(x - 1, y - 1)) m |= 128;
      const cm = canonMask(m);
      if (cm === 255 || !tset.masks[String(cm)]) {
        lower[y * w + x] = tset.body[(y & 3) * 4 + (x & 3)]!;
      } else {
        lower[y * w + x] = tset.masks[String(cm)]!;
      }
    }
  }
}

function makeGrid(w: number, h: number, fill: number): number[] {
  return new Array(w * h).fill(fill);
}

function setCell(arr: number[], w: number, x: number, y: number, tile: number): void {
  if (x >= 0 && y >= 0 && x < w && y * w + x < arr.length) {
    arr[y * w + x] = tile;
  }
}

function stampObj(arr: number[], w: number, x0: number, y0: number, key: string): void {
  const o = OBJ[key];
  if (!o) throw new Error(`Unknown object key: ${key}`);
  for (let dy = 0; dy < o.h; dy++) {
    for (let dx = 0; dx < o.w; dx++) {
      setCell(arr, w, x0 + dx, y0 + dy, o.ids[dy * o.w + dx]!);
    }
  }
}

function fillGrassBody(arr: number[], w: number, h: number, startY = 0): void {
  for (let y = startY; y < h; y++) {
    for (let x = 0; x < w; x++) {
      arr[y * w + x] = TR.pastoral_grass.body[(y & 3) * 4 + (x & 3)]!;
    }
  }
}

// ---------- Frieren Magic Core Plugin ----------
const FRIEREN_PLUGIN_SOURCE = `
export default definePlugin({
  id: "frieren-magic-core",
  name: "프리렌 마법 코어 (마력억제 · 육각결계 · 민간마법)",
  version: "1.1.0",
  description: "마력 억제 블러핑, MP 소모형 육각 방어결계, 필드 꽃밭 마법 및 민간 마법 도감",
  permissions: ["runtime:state", "runtime:battle", "runtime:hud", "runtime:menu", "runtime:input"],
  params: {
    flowerTileId: { type: "number", label: "창월초 오버레이 타일 ID", default: ${S.flowerMagicTile}, min: 0, max: 1024 },
    barrierMpCost: { type: "number", label: "육각결계 피격당 MP 소모", default: 6, min: 1, max: 50 },
    yearsAfterHimmel: { type: "number", label: "힘멜 사후 경과 년수", default: 28, min: 1, max: 200 },
  },
  commands: {
    learnFolkSpell: {
      label: "민간 마법 습득",
      args: { spellId: { type: "string", label: "마법 ID", default: "rust_remove" } },
      run(ctx, args) {
        ctx.state.set("spell_" + String(args.spellId ?? "rust_remove"), true);
      },
    },
    castFlowerFieldNow: {
      label: "꽃밭 마법 즉시 시전",
      run(ctx) {
        const pos = ctx.game.player();
        const tile = Number(ctx.params.flowerTileId ?? ${S.flowerMagicTile});
        ctx.field.playFx("anim_px_frieren_flower_field", pos.x, pos.y);
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            if (dx === 0 && dy === 0) continue;
            ctx.field.setOverlayTile(pos.x + dx, pos.y + dy, tile, "lower");
          }
        }
        ctx.field.setWeather("petals", 0.6, 500);
        ctx.state.set("flowersCastCount", Number(ctx.state.get("flowersCastCount") ?? 0) + 1);
      },
    },
  },
  menuTabs: [
    {
      id: "grimoire",
      label: "민간 마법 도감",
      render(ctx) {
        const hasRust = Boolean(ctx.state.get("spell_rust_remove"));
        const hasMimic = Boolean(ctx.state.get("spell_mimic_99"));
        const count = Number(ctx.state.get("flowersCastCount") ?? 0);
        return {
          kind: "panel",
          title: "프리렌의 민간 마법 수집집",
          children: [
            { kind: "text", value: "플람메와 힘멜과 함께 모은 사소하지만 소중한 마법들", tone: "muted", size: "sm" },
            { kind: "divider" },
            {
              kind: "list",
              items: [
                { id: "flower", label: "꽃밭을 만드는 마법", sublabel: "필드에서 [F] 키로 창월초 개화 (시전 " + count + "회)", badge: "보유" },
                { id: "rust", label: "청동 녹을 깨끗이 벗기는 마법", sublabel: "동북쪽 창월초 숲 마도서 받침대에서 습득", badge: hasRust ? "보유" : "미습득" },
                { id: "mimic", label: "99% 미믹 판별 마법", sublabel: "1% 확률로 전설의 마도서가 들어있을지도 모른다", badge: hasMimic ? "체험완료" : "미체험" },
              ],
            },
          ],
        };
      },
    },
  ],
  hooks: {
    onNewGame(ctx) {
      ctx.state.set("suppressed", true);
      ctx.state.set("suppressTurns", 0);
      ctx.state.set("unleashReady", false);
      ctx.state.set("flowersCastCount", 0);
      ctx.state.set("spell_flower_field", true);
    },
    onBattleStart(ctx) {
      ctx.state.set("suppressTurns", 0);
      ctx.state.set("unleashReady", false);
      if (ctx.state.get("suppressed") !== false) {
        ctx.battle.applyState("actor", "actor_frieren", "state_mana_suppressed");
        ctx.battle.log("프리렌이 마력을 1/10로 억제해 마족의 방심을 유도한다.");
      }
    },
    onTurnStart(ctx) {
      if (ctx.state.get("suppressed") !== false) {
        const turns = Number(ctx.state.get("suppressTurns") ?? 0) + 1;
        ctx.state.set("suppressTurns", turns);
      }
    },
    onModifyDamage(ctx, payload) {
      if (payload.targetSide === "actor" && payload.magical) {
        const target = ctx.battle.getBattler("actor", payload.targetId);
        if (target && target.states.includes("state_hex_barrier")) {
          const mpCost = Number(ctx.params.barrierMpCost ?? 6);
          if (target.mp >= mpCost) {
            ctx.battle.consumeMp("actor", payload.targetId, mpCost);
            ctx.battle.playFx("anim_px_frieren_hex_barrier", "actor", payload.targetId);
            ctx.battle.log(target.name + "의 육각 방어결계가 마법을 막아냈다! (MP -" + mpCost + ")");
            return Math.max(1, Math.round(payload.damage * 0.25));
          } else {
            ctx.battle.removeState("actor", payload.targetId, "state_hex_barrier");
            ctx.battle.log(target.name + "의 육각 방어결계가 마력 부족으로 산산조각 났다!");
            return payload.damage;
          }
        }
      }
      if (
        payload.attackerSide === "actor" &&
        payload.attackerId === "actor_frieren" &&
        payload.skillId === "skill_zoltraak" &&
        Boolean(ctx.state.get("unleashReady"))
      ) {
        ctx.state.set("unleashReady", false);
        ctx.battle.playFx("anim_px_frieren_zoltraak", payload.targetSide, payload.targetId);
        ctx.battle.log("프리렌이 억제하던 방대한 마력을 해방했다! — 졸트라크 일격!");
        return Math.round(payload.damage * 1.8);
      }
      return payload.damage;
    },
    onActionInput(ctx, payload) {
      if (payload.phase === "field" && (payload.key === "KeyF" || payload.key === "f" || payload.key === "F")) {
        const pos = ctx.game.player();
        const tile = Number(ctx.params.flowerTileId ?? ${S.flowerMagicTile});
        ctx.field.playFx("anim_px_frieren_flower_field", pos.x, pos.y);
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            if (dx === 0 && dy === 0) continue;
            ctx.field.setOverlayTile(pos.x + dx, pos.y + dy, tile, "lower");
          }
        }
        ctx.field.setWeather("petals", 0.55, 500);
        ctx.state.set("flowersCastCount", Number(ctx.state.get("flowersCastCount") ?? 0) + 1);
      }
    },
    onUiAction(ctx, payload) {
      if (payload.actionId === "toggle_mana_suppress") {
        const cur = ctx.state.get("suppressed") !== false;
        const next = !cur;
        ctx.state.set("suppressed", next);
        if (!next) {
          const turns = Number(ctx.state.get("suppressTurns") ?? 0);
          ctx.battle.removeState("actor", "actor_frieren", "state_mana_suppressed");
          if (turns >= 1) {
            ctx.state.set("unleashReady", true);
            ctx.battle.log("프리렌: 마력 억제 해제. 다음 졸트라크 위력 1.8배!");
          }
        } else {
          ctx.battle.applyState("actor", "actor_frieren", "state_mana_suppressed");
        }
      } else if (payload.actionId === "cast_flower_field") {
        const pos = ctx.game.player();
        const tile = Number(ctx.params.flowerTileId ?? ${S.flowerMagicTile});
        ctx.field.playFx("anim_px_frieren_flower_field", pos.x, pos.y);
        for (let dy = -1; dy <= 1; dy++) {
          for (let dx = -1; dx <= 1; dx++) {
            if (dx === 0 && dy === 0) continue;
            ctx.field.setOverlayTile(pos.x + dx, pos.y + dy, tile, "lower");
          }
        }
        ctx.field.setWeather("petals", 0.55, 500);
        ctx.state.set("flowersCastCount", Number(ctx.state.get("flowersCastCount") ?? 0) + 1);
      }
    },
    onHud(ctx) {
      const suppressed = ctx.state.get("suppressed") !== false;
      const unleash = Boolean(ctx.state.get("unleashReady"));
      const spells =
        1 +
        (ctx.state.get("spell_rust_remove") ? 1 : 0) +
        (ctx.state.get("spell_mimic_99") ? 1 : 0);
      const years = Number(ctx.params.yearsAfterHimmel ?? 28);
      return [
        {
          slot: "hud.topRight",
          scene: "all",
          node: {
            kind: "panel",
            children: [
              { kind: "text", value: "힘멜 사후 " + years + "년 · 왕도 외곽", bold: true, size: "xs" },
              { kind: "badge", label: "민간 마법 " + spells + "/3", tone: "info" },
            ],
          },
        },
        {
          slot: "hud.topLeft",
          scene: "all",
          node: {
            kind: "row",
            gap: 6,
            children: [
              {
                kind: "badge",
                label: suppressed ? "마력 억제 10%" : unleash ? "마력 해방 (극딜 대기)" : "마력 해방 100%",
                tone: suppressed ? "info" : unleash ? "warning" : "primary",
              },
              {
                kind: "button",
                label: suppressed ? "억제 해제" : "마력 억제",
                actionId: "toggle_mana_suppress",
                tone: suppressed ? "warning" : "default",
              },
            ],
          },
        },
        {
          slot: "hud.bottomLeft",
          scene: "field",
          node: {
            kind: "button",
            label: "꽃밭 마법 [F]",
            actionId: "cast_flower_field",
            tone: "info",
          },
        },
      ];
    },
  },
});
`;

// ---------- Dialogue & Event Builders ----------
function sayFrieren(expr: "base" | "happy" | "embarrassed" | "mimic", ...lines: string[]): Command[] {
  return [
    { kind: "changeFace", resourceId: `frieren_full_${expr}`, presentation: "full", position: "left", flipHorizontally: false },
    ...lines.map((body): Command => ({ kind: "text", speaker: "프리렌", body, position: "bottom" })),
  ];
}

function sayOther(speaker: string, ...lines: string[]): Command[] {
  return lines.map((body): Command => ({ kind: "text", speaker, body, position: "bottom" }));
}

function clearFaceCmd(): Command {
  return { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false } as Command;
}

function makeTriggerEvent(opts: {
  id: string;
  name: string;
  x: number;
  y: number;
  trigger: "action" | "touch" | "auto";
  commands: Command[];
  clearFace?: boolean;
}): GameEvent {
  return {
    id: opts.id,
    name: opts.name,
    x: opts.x,
    y: opts.y,
    trigger: { kind: opts.trigger },
    commands: [...opts.commands, ...(opts.clearFace ? [clearFaceCmd()] : [])],
  } as GameEvent;
}

function makeSwitchEvent(opts: {
  id: string;
  name: string;
  x: number;
  y: number;
  switchId: string;
  beforeTrigger: "action" | "touch" | "auto";
  beforeCommands: Command[];
  afterCommands?: Command[];
  priority?: "below" | "same" | "above";
}): GameEvent {
  const prio = opts.priority ?? (opts.beforeTrigger === "action" ? "same" : "below");
  return {
    id: opts.id,
    name: opts.name,
    x: opts.x,
    y: opts.y,
    trigger: { kind: opts.beforeTrigger },
    commands: opts.beforeCommands,
    pages: [
      {
        id: `${opts.id}_p1`,
        name: "진행 전",
        conditions: [],
        graphic: {},
        trigger: { kind: opts.beforeTrigger },
        priority: prio,
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: opts.beforeCommands,
      },
      {
        id: `${opts.id}_p2`,
        name: "완료 후",
        conditions: [{ kind: "switch", switchId: opts.switchId, value: true }],
        graphic: {},
        trigger: { kind: "action" },
        priority: "below",
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: opts.afterCommands ?? [],
      },
    ],
  } as GameEvent;
}

// ---------- MAP 1: 왕도 외곽 — 힘멜 석상 마을 광장 (30x22, Dense European Village + 47-Blob Autotiling!) ----------
function buildMap1HimmelPlaza(tilesetId: string): GameMap {
  const w = 30;
  const h = 22;
  const lower = makeGrid(w, h, S.skyVoid);
  const lowerOv = makeGrid(w, h, -1);
  const upper = makeGrid(w, h, -1);
  const upperOv = makeGrid(w, h, -1);

  // Rows 0..1: Open Daytime Sky Panorama (oprn-pano-sky-day)
  // Row 2: Stone Parapet overlooking northern sky terrace (x=7..23) + Cliff grass lips on forested edges
  for (let x = 0; x < w; x++) {
    setCell(lower, w, x, 2, x >= 7 && x <= 23 ? S.parapet : S.cliffNorthLip);
  }
  // Rows 3..21: Seamless Carbon Pastoral Grass Base
  fillGrassBody(lower, w, h, 3);

  // 1) Organic 47-blob Blue-Moon Weed Sanctuary Meadows (rounded/organic patches, ZERO square boxes!)
  const isBlueMoon = (x: number, y: number): boolean => {
    if (y < 3) return false;
    // Northeast sanctuary around Grimoire Lectern
    const ne = (x - 24.5) ** 2 / 22 + (y - 6.5) ** 2 / 11 <= 1.0;
    // Southeast hidden grove around Mimic Chest
    const se = (x - 24.0) ** 2 / 20 + (y - 17.5) ** 2 / 10 <= 1.0;
    // Southwest cottage flower garden
    const sw = (x - 9.0) ** 2 / 9 + (y - 18.0) ** 2 / 6 <= 1.0;
    return ne || se || sw;
  };
  paintAutotile47(lower, w, h, isBlueMoon, TR.bluemoon_meadow, false);

  // 2) Winding 47-blob Northern Plateau Cobblestone Roads (Curbs baked cleanly!)
  const isRoad = (x: number, y: number): boolean => {
    // South entry avenue (x=14..16, y=15..21)
    if (x >= 14 && x <= 16 && y >= 15 && y <= 21) return true;
    // East highway to Starfall Canyon (x=20..29, y=11..13)
    if (x >= 20 && x <= 29 && y >= 11 && y <= 13) return true;
    // Chapel front lane (x=4..10, y=9..10)
    if (x >= 4 && x <= 10 && y >= 9 && y <= 10) return true;
    // Cottage front lane (x=5..13, y=18..19)
    if (x >= 5 && x <= 13 && y >= 18 && y <= 19) return true;
    // Path up to Northeast Grimoire Glade (x=21..22, y=7..10)
    if (x >= 21 && x <= 22 && y >= 7 && y <= 10) return true;
    return false;
  };
  paintAutotile47(lower, w, h, isRoad, TR.northern_plateau_road, true);

  // 3) Stepped/Octagonal 47-blob Royal Stone Square around Himmel Statue (x=10..20, y=5..15 with chamfered corners!)
  const isPlaza = (x: number, y: number): boolean => {
    if (x < 10 || x > 20 || y < 5 || y > 15) return false;
    const dx = Math.abs(x - 15);
    const dy = Math.abs(y - 10);
    return dx + dy <= 8; // Chamfered octagonal stone plaza!
  };
  paintAutotile47(lower, w, h, isPlaza, TR.royal_plaza_stone, false);

  // --- Architecture & Hero Landmarks (Upper Layer) ---
  // Northwest: Slate-Roof Stone Chapel (5x7 at x=2, y=2..8)
  stampObj(upper, w, 2, 2, "frieren_chapel_slate");
  // Southwest: Red-Roof Half-Timbered Cottage (5x6 at x=2, y=12..17)
  stampObj(upper, w, 2, 12, "frieren_cottage_red");
  // Courtyard Stone Well (2x2 at x=8, y=14..15)
  stampObj(upper, w, 8, 14, "stone_well");
  // Centerpiece: GRAND HERO HIMMEL STATUE (3x5, 48x80 at x=14, y=6..10!)
  stampObj(upper, w, 14, 6, "himmel_statue_grand");

  // Plaza Framing: Stone Walls, Lanterns, Benches, Blue-Moon Planters
  stampObj(upper, w, 11, 5, "stone_wall_h");
  stampObj(upper, w, 17, 5, "stone_wall_h");
  stampObj(upper, w, 11, 7, "plaza_lantern");
  stampObj(upper, w, 19, 7, "plaza_lantern");
  stampObj(upper, w, 11, 10, "flower_planter");
  stampObj(upper, w, 18, 10, "flower_planter");
  stampObj(upper, w, 11, 13, "plaza_bench");
  stampObj(upper, w, 18, 13, "plaza_bench");
  stampObj(upper, w, 8, 7, "hedge_bush_wide");
  stampObj(upper, w, 8, 11, "hedge_bush_wide");
  stampObj(upper, w, 20, 9, "hedge_bush_wide");
  stampObj(upper, w, 2, 18, "wood_fence_h");
  stampObj(upper, w, 23, 14, "wood_fence_h");
  stampObj(upper, w, 25, 14, "wood_fence_h");
  setCell(upper, w, 21, 10, S.signpost);

  // Interactive Signature Props (Grimoire Lectern NE + Mimic Chest SE)
  stampObj(upper, w, 24, 6, "grimoire_lectern");
  stampObj(upper, w, 24, 17, "mimic_chest");
  stampObj(upper, w, 26, 4, "mossy_boulder");
  stampObj(upper, w, 19, 18, "mossy_boulder");

  // --- Dense Forest & Canopy Framing (Upper Overlay Layer so overhangs layer cleanly!) ---
  stampObj(upperOv, w, 0, 8, "highland_pine");
  stampObj(upperOv, w, 7, 2, "silver_birch");
  stampObj(upperOv, w, 21, 2, "oak_tree_grand");
  stampObj(upperOv, w, 27, 2, "pine_cluster");
  stampObj(upperOv, w, 27, 7, "silver_birch");
  stampObj(upperOv, w, 27, 14, "oak_tree_grand");
  stampObj(upperOv, w, 21, 16, "pine_cluster");
  stampObj(upperOv, w, 0, 18, "oak_tree_grand");
  stampObj(upperOv, w, 10, 18, "silver_birch");
  stampObj(upperOv, w, 17, 18, "pine_cluster");

  // Transparent Blue-Moon Weed Blossom Accents (lowerOverlayTiles)
  for (const [fx, fy] of [
    [13, 10], [17, 10], [13, 11], [17, 11],
    [23, 5], [26, 8], [22, 8], [23, 16], [26, 19], [7, 17], [9, 17],
  ]) {
    setCell(lowerOv, w, fx!, fy!, S.flowerMagicTile);
  }

  const events: GameEvent[] = [
    // Opening Intro (runs once)
    makeSwitchEvent({
      id: "ev_ch1_intro",
      name: "1장 오프닝: 힘멜 석상 마을 광장",
      x: 15,
      y: 14,
      switchId: "sw_ch1_intro",
      beforeTrigger: "auto",
      beforeCommands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 800 },
        ...sayFrieren(
          "base",
          "힘멜이 세상을 떠난 지 벌써 28년째네.",
          "이 왕도 외곽 광장의 동상 주위에도 아직 창월초가 피어 있어.",
        ),
        ...sayOther(
          "페른",
          "프리렌 님, 동상이 꽤 낡아 청동 녹이 슬었네요. 동북쪽 숲 공터에 낡은 마도서 받침대가 보입니다.",
          "동쪽 가도를 따라가면 반세기의 유성우가 보인다는 별빛 협곡으로 이어져요.",
        ),
        ...sayFrieren(
          "happy",
          "응. 마을부터 천천히 둘러보자. (팁: 필드에서 [F] 키나 좌하단 버튼으로 '꽃밭 마법'을 쓸 수 있어.)",
        ),
        clearFaceCmd(),
        { kind: "setSwitch", switchId: "sw_ch1_intro", value: true },
      ],
    }),

    // Grand Himmel Statue (2-stage: before vs after learning rust-removal spell!)
    makeSwitchEvent({
      id: "ev_himmel_statue",
      name: "대형 용사 힘멜의 동상",
      x: 15,
      y: 11,
      switchId: "sw_has_rust_spell",
      beforeTrigger: "action",
      priority: "same",
      beforeCommands: [
        ...sayFrieren(
          "base",
          "「마왕을 쓰러뜨린 용사 힘멜의 동상」… 언제 봐도 본인이 제일 마음에 들어 했던 포즈야.",
          "그런데 군데군데 녹이 슬었네. 동북쪽 마도서 받침대에 녹을 벗기는 마법이 있지 않을까?",
        ),
        clearFaceCmd(),
      ],
      afterCommands: [
        ...sayFrieren(
          "base",
          "방금 얻은 「청동 녹을 깨끗이 벗기는 마법」을 써 보자… 그리고 발치에 창월초도 피워 줄게.",
        ),
        { kind: "pluginCommand", pluginId: "frieren-magic-core", command: "castFlowerFieldNow", args: {} },
        ...sayFrieren(
          "happy",
          "…바보 같아. 「언젠가 네가 혼자 남았을 때 외롭지 않도록」이라고 했지.",
          "아직도 이렇게 선명하게 기억나는데.",
        ),
        clearFaceCmd(),
      ],
    }),

    // Grimoire Lectern (Teaches "청동 녹을 벗기는 마법"!)
    makeTriggerEvent({
      id: "ev_grimoire_lectern",
      name: "고대 마도서 받침대",
      x: 24,
      y: 8,
      trigger: "action",
      clearFace: true,
      commands: [
        ...sayFrieren(
          "happy",
          "오! 낡은 마도서야. 어디 보자… 「청동 녹을 깨끗이 벗기는 마법」!",
          "힘멜 동상을 깨끗이 닦아 줄 수 있겠네. 광장으로 돌아가서 써 보자.",
        ),
        { kind: "setSwitch", switchId: "sw_has_rust_spell", value: true },
        { kind: "pluginCommand", pluginId: "frieren-magic-core", command: "learnFolkSpell", args: { spellId: "rust_remove" } },
        ...sayOther("페른", "또 민간 마법이군요… 메뉴의 [민간 마법 도감]에 기록됐습니다."),
      ],
    }),

    // Iconic Mimic Chest Event (99% mimic detection -> full-mimic!)
    makeTriggerEvent({
      id: "ev_mimic_chest",
      name: "수상한 보물상자 (미믹)",
      x: 24,
      y: 16,
      trigger: "action",
      clearFace: true,
      commands: [
        ...sayFrieren(
          "base",
          "음… 99% 미믹 판별 마법 결과는 '미믹'이지만…",
          "아직 1% 확률로 전설의 마도서가 들어 있을지도 모르잖아?",
        ),
        ...sayOther("페른", "프리렌 님, 제발 그만두세요—!"),
        { kind: "playAudio", resourceId: "easyrpg-sound-blow2", loop: false, channel: "se" } as Command,
        ...sayFrieren(
          "mimic",
          "어두워!! 무서워!! 페른, 꺼내 줘어어!!",
          "머리카락이 곱슬곱슬해진다구…!",
        ),
        ...sayOther("페른", "하아… 매번 똑같으시네요. 자, 잡아당깁니다."),
        ...sayFrieren("embarrassed", "…으으, 이번엔 진짜 1%에 걸릴 줄 알았는데."),
        { kind: "pluginCommand", pluginId: "frieren-magic-core", command: "learnFolkSpell", args: { spellId: "mimic_99" } },
      ],
    }),

    // Chapel & Well flavor events
    makeTriggerEvent({
      id: "ev_chapel_door",
      name: "왕도 외곽 예배당",
      x: 4,
      y: 9,
      trigger: "action",
      clearFace: true,
      commands: [
        ...sayFrieren("base", "예배당 종소리가 조용히 울리고 있어. 하이터가 있었으면 또 숙취 얘기를 꺼냈을 텐데."),
      ],
    }),
    makeTriggerEvent({
      id: "ev_village_well",
      name: "마을 석조 우물",
      x: 8,
      y: 16,
      trigger: "action",
      commands: [
        ...sayOther("페른", "맑고 차가운 지하수네요. 협곡 야영지용 수통을 채워 두었습니다."),
      ],
    }),
    makeTriggerEvent({
      id: "ev_plaza_sign",
      name: "동쪽 가도 이정표",
      x: 21,
      y: 10,
      trigger: "action",
      commands: [
        ...sayOther("이정표", "동쪽 → 별이 내리는 협곡 (반세기의 유성우 전망대)"),
      ],
    }),

    // East Exit -> Map 2 (Meteor Canyon)
    makeTriggerEvent({
      id: "ev_exit_to_canyon_1",
      name: "협곡으로 이동 (상)",
      x: 29,
      y: 11,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_meteor_canyon", x: 1, y: 11, direction: "right" }],
    }),
    makeTriggerEvent({
      id: "ev_exit_to_canyon_2",
      name: "협곡으로 이동 (중)",
      x: 29,
      y: 12,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_meteor_canyon", x: 1, y: 12, direction: "right" }],
    }),
    makeTriggerEvent({
      id: "ev_exit_to_canyon_3",
      name: "협곡으로 이동 (하)",
      x: 29,
      y: 13,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_meteor_canyon", x: 1, y: 13, direction: "right" }],
    }),
  ];

  return {
    id: "map_himmel_plaza",
    name: "왕도 외곽 — 힘멜 석상 마을 광장",
    width: w,
    height: h,
    tilesetId,
    tileSize: 16,
    lowerTiles: lower,
    lowerOverlayTiles: lowerOv,
    upperTiles: upper,
    upperOverlayTiles: upperOv,
    background: {
      imageId: "oprn-pano-sky-day",
      scrollX: 0.12,
      scrollY: 0,
      loopX: true,
      loopY: false,
      fit: "cover",
    },
    bgm: { mode: "custom", resourceId: "cc0-music-field-loop" },
    events,
    mapRole: "town",
  };
}

// ---------- MAP 2: 별이 내리는 협곡 — 반세기의 유성우 전망대 (30x20, Dramatic Archway + Camp + 47-Blob!) ----------
function buildMap2MeteorCanyon(tilesetId: string): GameMap {
  const w = 30;
  const h = 20;
  const lower = makeGrid(w, h, S.skyVoid);
  const lowerOv = makeGrid(w, h, -1);
  const upper = makeGrid(w, h, -1);
  const upperOv = makeGrid(w, h, -1);

  // Rows 0..5: WIDE OPEN STARRY NIGHT CANYON SKY (oprn-pano-night + stars + meteor shower!)
  // Row 6: Dramatic cliff rim — stone parapet across central balcony (x=10..19), grassy cliff lips on flanks!
  for (let x = 0; x < w; x++) {
    setCell(lower, w, x, 6, x >= 10 && x <= 19 ? S.parapet : S.cliffNorthLip);
  }
  // Rows 7..16: Highland Pastoral Grass Base
  fillGrassBody(lower, w, h, 7);

  // 1) Organic 47-blob Blue-Moon Weed patches along cliff edges
  const isCanyonFlower = (x: number, y: number): boolean => {
    if (y < 7 || y > 16) return false;
    const westRim = (x - 5.5) ** 2 / 14 + (y - 8.5) ** 2 / 4.5 <= 1.0;
    const eastRim = (x - 23.5) ** 2 / 14 + (y - 8.5) ** 2 / 4.5 <= 1.0;
    const southEast = (x - 21.0) ** 2 / 14 + (y - 15.0) ** 2 / 4.0 <= 1.0;
    return westRim || eastRim || southEast;
  };
  paintAutotile47(lower, w, h, isCanyonFlower, TR.bluemoon_meadow, false);

  // 2) Winding 47-blob Mountain Stone Road (West entry -> curves past camp & balcony -> East trailhead)
  const isCanyonRoad = (x: number, y: number): boolean => {
    if (y >= 11 && y <= 13 && x >= 0 && x <= 25) return true;
    // Branch down to Southwest Campfire clearing
    if (x >= 7 && x <= 9 && y >= 13 && y <= 15) return true;
    return false;
  };
  paintAutotile47(lower, w, h, isCanyonRoad, TR.northern_plateau_road, true);

  // 3) 47-blob Royal Stone Overlook Terrace (x=10..19, y=7..10)
  const isTerrace = (x: number, y: number): boolean => x >= 10 && x <= 19 && y >= 7 && y <= 10;
  paintAutotile47(lower, w, h, isTerrace, TR.royal_plaza_stone, false);

  // 4) Dramatic Southern Canyon Drop-Off (Row 17 cliff_south_drop + Rows 18..19 stratified canyon_cliff_rock!)
  for (let x = 0; x < w; x++) {
    setCell(lower, w, x, 17, S.cliffSouthDrop);
  }
  paintAutotile47(lower, w, h, (_x, y) => y >= 18, TR.canyon_cliff_rock, true);

  // --- Overlook Balcony Props & Camp (Upper Layer) ---
  stampObj(upper, w, 10, 7, "plaza_lantern");
  stampObj(upper, w, 19, 7, "plaza_lantern");
  stampObj(upper, w, 11, 9, "flower_planter");
  stampObj(upper, w, 17, 9, "flower_planter");
  stampObj(upper, w, 11, 7, "plaza_bench");
  stampObj(upper, w, 17, 7, "plaza_bench");
  stampObj(upper, w, 8, 9, "hedge_bush_wide");
  stampObj(upper, w, 20, 9, "hedge_bush_wide");
  stampObj(upper, w, 2, 10, "wood_fence_h");
  stampObj(upper, w, 22, 10, "wood_fence_h");
  setCell(upper, w, 24, 10, S.signpost);

  // Southwest Cozy Canyon Camp (Tent + Frieren Suitcase + Crackling Campfire!)
  stampObj(upper, w, 3, 13, "camp_tent_pack");
  setCell(upper, w, 7, 15, S.campfire);
  stampObj(upper, w, 11, 14, "mossy_boulder");
  stampObj(upper, w, 21, 14, "mossy_boulder");

  // --- Centerpiece Open Stone Gazebo Archway + Highland Forest Silhouette (Upper Overlay Layer!) ---
  // Arch at x=13, y=3..6 rises into the starry night sky — open 32x44 center frames the meteor shower!
  stampObj(upperOv, w, 13, 3, "overlook_gazebo_arch");
  stampObj(upperOv, w, 0, 5, "pine_cluster");
  stampObj(upperOv, w, 6, 5, "highland_pine");
  stampObj(upperOv, w, 22, 5, "highland_pine");
  stampObj(upperOv, w, 26, 5, "pine_cluster");
  stampObj(upperOv, w, 0, 13, "pine_cluster");
  stampObj(upperOv, w, 26, 12, "oak_tree_grand");
  stampObj(upperOv, w, 16, 13, "silver_birch");

  // Moonlit Blue-Moon Weed accents along cliff rim
  for (const [fx, fy] of [[4, 8], [8, 7], [21, 8], [24, 9], [14, 15], [19, 15]]) {
    setCell(lowerOv, w, fx!, fy!, S.flowerMagicTile);
  }

  const events: GameEvent[] = [
    // Auto-start Half-Century Meteor Shower on entry
    makeSwitchEvent({
      id: "ev_canyon_weather",
      name: "반세기의 유성우 날씨 적용",
      x: 2,
      y: 11,
      switchId: "sw_canyon_entered",
      beforeTrigger: "auto",
      beforeCommands: [
        { kind: "setWeather", weather: "meteor", intensity: 0.85, transitionMs: 700 },
        ...sayFrieren(
          "base",
          "…여기가 별이 내리는 협곡이야. 50년에 한 번 내리는 반세기의 유성우.",
          "중앙 석조 아치 전망대 아래에서 같이 바라볼까, 페른.",
        ),
        clearFaceCmd(),
        { kind: "setSwitch", switchId: "sw_canyon_entered", value: true },
      ],
    }),

    // Gazebo Arch Overlook: The 50-Year Promise Cutscene
    makeTriggerEvent({
      id: "ev_meteor_overlook",
      name: "석조 아치 유성우 전망대",
      x: 14,
      y: 7,
      trigger: "action",
      clearFace: true,
      commands: [
        { kind: "setWeather", weather: "meteor", intensity: 1.0, transitionMs: 500 },
        ...sayFrieren(
          "base",
          "50년 전에도 여기서 힘멜, 하이터, 아이젠과 함께 별똥별을 봤어.",
          "그땐 겨우 10년 함께 여행했을 뿐인데… 왜 이렇게 오래 남는 걸까.",
        ),
        ...sayOther("페른", "프리렌 님… 다음 유성우 때는 더 멋진 곳에서 함께 보기로 약속하셨다고 들었습니다."),
        ...sayFrieren(
          "happy",
          "응. 그러니까 북쪽 끝 오레올까지 가야 해. 인간을 더 알아 가기 위해서.",
        ),
      ],
    }),

    // Campfire & Tent Rest Event
    makeTriggerEvent({
      id: "ev_canyon_campfire",
      name: "협곡 야영지 모닥불",
      x: 7,
      y: 15,
      trigger: "action",
      clearFace: true,
      commands: [
        { kind: "recoverAll" } as Command,
        ...sayOther("페른", "따뜻한 수프를 끓였습니다. HP와 MP가 모두 회복됐어요."),
        ...sayFrieren("happy", "고마워 페른. 트렁크에 넣어 둔 낡은 마도서도 이따가 정리해야지."),
      ],
    }),

    // East Trail Signpost (Teaser to Episode 3: Qual's Seal!)
    makeTriggerEvent({
      id: "ev_canyon_east_sign",
      name: "북부 고원 이정표",
      x: 24,
      y: 10,
      trigger: "action",
      clearFace: true,
      commands: [
        ...sayOther("이정표", "동쪽 산길 → 80년 봉인의 숲 (부패의 현자 크발 봉인지 — 다음 장 예정)"),
        ...sayFrieren("base", "벌써 80년이 다 돼 가는구나… 크발의 봉인이 풀리기 전에 준비를 마쳐야 해."),
      ],
    }),

    // West Return -> Map 1
    makeTriggerEvent({
      id: "ev_canyon_back_1",
      name: "마을 광장으로 복귀 (상)",
      x: 0,
      y: 11,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 500 },
        { kind: "transfer", mapId: "map_himmel_plaza", x: 28, y: 11, direction: "left" },
      ],
    }),
    makeTriggerEvent({
      id: "ev_canyon_back_2",
      name: "마을 광장으로 복귀 (중)",
      x: 0,
      y: 12,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 500 },
        { kind: "transfer", mapId: "map_himmel_plaza", x: 28, y: 12, direction: "left" },
      ],
    }),
    makeTriggerEvent({
      id: "ev_canyon_back_3",
      name: "마을 광장으로 복귀 (하)",
      x: 0,
      y: 13,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 500 },
        { kind: "transfer", mapId: "map_himmel_plaza", x: 28, y: 13, direction: "left" },
      ],
    }),
  ];

  return {
    id: "map_meteor_canyon",
    name: "별이 내리는 협곡 — 반세기의 유성우 전망대",
    width: w,
    height: h,
    tilesetId,
    tileSize: 16,
    lowerTiles: lower,
    lowerOverlayTiles: lowerOv,
    upperTiles: upper,
    upperOverlayTiles: upperOv,
    background: {
      imageId: "oprn-pano-night",
      scrollX: 0.06,
      scrollY: 0,
      loopX: true,
      loopY: false,
      fit: "cover",
    },
    bgm: { mode: "custom", resourceId: "cc0-music-field-loop" },
    events,
    mapRole: "field",
  };
}

async function main() {
  const project = createStarterBlankProject();
  project.meta.title = "장송의 프리렌 — 프로토타입 (힘멜 석상 광장 · 반세기의 유성우)";
  project.meta.author = "OPRN Frieren Fan Prototype";

  ensureHighResFullbodyPlayResolution(project.system);
  project.system.dialogueStyle = "dual-fullbody-veil";
  project.system.showFollowers = true;
  project.startMapId = "map_himmel_plaza";
  project.startPos = { x: 15, y: 14 };
  project.system.startActorIds = ["actor_frieren", "actor_fern"];
  project.session.partyActorIds = ["actor_frieren", "actor_fern"];
  project.mapTree = {
    mapId: "map_himmel_plaza",
    children: [{ mapId: "map_meteor_canyon", children: [] }],
  };

  // 1) Embed 100% Pure Carbon Chipset + Char-Gen-V2 Party + 4 Full-Body VN Portraits
  addUploadedAsset(project, {
    id: "asset_frieren_ch1_chipset",
    name: "프리렌 1장 전용 칩셋 (100% Carbon 47-blob)",
    kind: "chipset",
    filePath: join(PROTO_DIR, "frieren_ch1_chipset.png"),
    tileWidth: 16,
    tileHeight: 16,
    imageWidth: manifest.width,
    imageHeight: manifest.height,
    meta: { tileSize: 16 },
  });
  addUploadedAsset(project, {
    id: "frieren_party_charset",
    name: "프리렌·페른 24x32 걷기 시트",
    kind: "charset",
    filePath: join(PILOT, "track1-char-gen/rm2k_pack_01_288x256.png"),
    tileWidth: 24,
    tileHeight: 32,
    imageWidth: 288,
    imageHeight: 256,
    meta: { frameWidth: 24, frameHeight: 32, frames: 96 },
  });
  for (const expr of ["base", "happy", "embarrassed", "mimic"] as const) {
    addUploadedAsset(project, {
      id: `frieren_full_${expr}`,
      name: `프리렌 전신 (${expr})`,
      kind: "faceset",
      filePath: join(PILOT, `track1-portraits/frieren/full-${expr}.png`),
      imageWidth: 768,
      imageHeight: 1130,
    });
    addUploadedAsset(project, {
      id: `frieren_bust_${expr}`,
      name: `프리렌 흉상 (${expr})`,
      kind: "faceset",
      filePath: join(PILOT, `track1-portraits/frieren/bust-${expr}.png`),
      imageWidth: 512,
      imageHeight: 512,
    });
  }

  // 2) Register TilesetDef
  const solidSet = new Set(manifest.solidTiles);
  const passability: PassFlag[] = Array.from({ length: manifest.count }, (_, idx) => {
    const ok = !solidSet.has(idx);
    return { up: ok, down: ok, left: ok, right: ok };
  });
  const tilesetId = "tileset_frieren_ch1";
  project.tilesets[tilesetId] = {
    id: tilesetId,
    name: "프리렌 1장 (100% Carbon 47-blob + 중세유럽 건물·수목)",
    image: { type: "uploaded", id: "asset_frieren_ch1_chipset" },
    kind: "custom",
    tileSize: 16,
    tilesPerRow: manifest.tilesPerRow,
    count: manifest.count,
    passability,
    priority: new Array(manifest.count).fill(0),
    terrain: new Array(manifest.count).fill(0),
  } as TilesetDef;

  // 3) Frieren Pixel-FX Animations
  for (const anim of retroPixelAnimationRecords()) {
    if (anim.id.startsWith("anim_px_frieren_") && !project.database.battleAnimations.some((a) => a.id === anim.id)) {
      project.database.battleAnimations.push(anim);
    }
  }

  // 4) States, Skills, Actors
  project.database.states.push(
    {
      id: "state_hex_barrier",
      name: "육각 방어결계",
      restriction: "none",
      priority: 70,
      colorIndex: 1,
      releaseOnBattleEnd: true,
      autoReleaseTurns: 3,
      autoReleaseChance: 0,
    } as StateRecord,
    {
      id: "state_mana_suppressed",
      name: "마력 억제",
      restriction: "none",
      priority: 65,
      colorIndex: 3,
      releaseOnBattleEnd: true,
      autoReleaseTurns: 0,
      autoReleaseChance: 0,
    } as StateRecord,
  );

  const baseSkill = project.database.skills[0]!;
  project.database.skills.push(
    {
      ...structuredClone(baseSkill),
      id: "skill_zoltraak",
      name: "졸트라크",
      description: "마족을 죽이는 일반 공격 마법.",
      type: "normal",
      mpCost: 8,
      scope: "oneEnemy",
      power: 46,
      hitRate: 100,
      variance: 10,
      animationId: "anim_px_frieren_zoltraak",
      effects: [],
    } as SkillRecord,
    {
      ...structuredClone(baseSkill),
      id: "skill_hex_barrier",
      name: "방어 마법 (육각 결계)",
      description: "육각 벌집 결계를 전개해 마법 피해를 75% 경감한다(피격당 MP 6 소모).",
      type: "normal",
      mpCost: 6,
      scope: "self",
      power: 0,
      hitRate: 100,
      variance: 0,
      animationId: "anim_px_frieren_hex_barrier",
      effects: [{ kind: "addState", stateId: "state_hex_barrier", chance: 100 }],
    } as SkillRecord,
    {
      ...structuredClone(baseSkill),
      id: "skill_flower_field",
      name: "꽃밭을 만드는 마법",
      description: "창월초 꽃밭을 피워 아군 전체를 치유한다.",
      type: "normal",
      mpCost: 5,
      scope: "allAllies",
      power: -35,
      hitRate: 100,
      variance: 5,
      animationId: "anim_px_frieren_flower_field",
      effects: [],
    } as SkillRecord,
  );

  const baseActor = project.database.actors[0]!;
  project.database.actors = [
    {
      ...structuredClone(baseActor),
      id: "actor_frieren",
      name: "프리렌",
      nickname: "장송의 프리렌",
      initialLevel: 18,
      maxLevel: 99,
      characterResourceId: "frieren_party_charset",
      characterIndex: 0,
      faceResourceId: "frieren_bust_base",
      battleMotion: { style: "caster" },
      learnedSkills: [
        { level: 1, skillId: "skill_zoltraak" },
        { level: 1, skillId: "skill_hex_barrier" },
        { level: 1, skillId: "skill_flower_field" },
      ],
    } as ActorRecord,
    {
      ...structuredClone(baseActor),
      id: "actor_fern",
      name: "페른",
      nickname: "일급 마법사 수련생",
      initialLevel: 12,
      maxLevel: 99,
      characterResourceId: "frieren_party_charset",
      characterIndex: 1,
      faceResourceId: "frieren_bust_base",
      battleMotion: { style: "caster" },
      learnedSkills: [
        { level: 1, skillId: "skill_zoltraak" },
        { level: 1, skillId: "skill_hex_barrier" },
        { level: 1, skillId: "skill_flower_field" },
      ],
    } as ActorRecord,
  ];
  for (const eq of project.database.equipment) {
    if (eq.equippableActorIds?.includes("actor_hero")) {
      eq.equippableActorIds = ["actor_frieren", "actor_fern"];
    }
  }

  // 5) Switches
  project.switches.push(
    { id: "sw_ch1_intro", name: "1장 광장 오프닝 완료" },
    { id: "sw_has_rust_spell", name: "청동 녹 벗기기 마법 습득" },
    { id: "sw_canyon_entered", name: "유성우 협곡 진입" },
  );

  // 6) Compile & Install Plugin
  const compiledRes = await compilePluginAsync(FRIEREN_PLUGIN_SOURCE);
  if (!compiledRes.ok) {
    throw new Error(`Frieren plugin compile failed:\n${compiledRes.diagnostics.map((d) => d.message).join("\n")}`);
  }
  const frierenPlugin: ProjectPlugin = buildProjectPluginRecord(FRIEREN_PLUGIN_SOURCE, compiledRes, {
    order: 0,
    enabled: true,
    params: { flowerTileId: S.flowerMagicTile, barrierMpCost: 6, yearsAfterHimmel: 28 },
  });
  project.plugins = [frierenPlugin];

  // 7) Install Map 1 & Map 2 ONLY
  project.maps = {
    map_himmel_plaza: buildMap1HimmelPlaza(tilesetId),
    map_meteor_canyon: buildMap2MeteorCanyon(tilesetId),
  };

  // 8) Serialize & Round-trip Verify
  const serialized = serialize(project);
  const roundTripped = deserialize(serialized);
  const outJsonPath = join(PROTO_DIR, "frieren-ch1-prototype.project.json");
  writeFileSync(outJsonPath, serialized, "utf8");

  const summary = {
    title: roundTripped.meta.title,
    outputPath: outJsonPath,
    sizeKb: Number((Buffer.byteLength(serialized, "utf8") / 1024).toFixed(1)),
    chipsetTiles: manifest.count,
    maps: Object.values(roundTripped.maps).map((m) => ({
      id: m.id,
      name: m.name,
      size: `${m.width}x${m.height}`,
      panorama: m.background?.imageId ?? null,
      events: m.events.length,
    })),
    plugins: (roundTripped.plugins ?? []).map((p) => p.id),
  };
  writeFileSync(join(PROTO_DIR, "frieren-ch1-prototype.summary.json"), JSON.stringify(summary, null, 2), "utf8");
  console.log("Built High-Density Map 1 & Map 2 Prototype:", JSON.stringify(summary, null, 2));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
