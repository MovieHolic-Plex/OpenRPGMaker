/**
 * 프리렌 팬게임 1장 플레이어블 프로토타입 빌더
 * (창월초 언덕 · 반세기의 유성우 · 첫 마족전)
 *
 * 실행:
 *   npx tsx scripts/content/build-frieren-ch1-prototype.mts
 *
 * 산출물:
 *   qa-runs/frieren-pilot/prototype/frieren-ch1-prototype.project.json
 *   qa-runs/frieren-pilot/prototype/frieren-ch1-prototype.summary.json
 */
import { createHash } from "node:crypto";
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
  EnemyRecord,
  GameEvent,
  GameMap,
  PassFlag,
  Project,
  ProjectPlugin,
  ResourceProfile,
  SkillRecord,
  StateRecord,
  TilesetDef,
  TroopRecord,
  UploadedAsset,
} from "@/project/types";

const ROOT = resolve(process.cwd());
const PILOT = join(ROOT, "qa-runs/frieren-pilot");
const PROTO_DIR = join(PILOT, "prototype");
mkdirSync(PROTO_DIR, { recursive: true });

interface ChipsetManifest {
  chipsetPath: string;
  tileSize: number;
  tilesPerRow: number;
  rows: number;
  count: number;
  tiles: {
    skyVoid: number;
    grass: number[];
    flowerOverlay: number[];
    flowerMagicTile: number;
    cliffNorthLip: number;
    cliffSouthDrop: number;
    cliffRock: number;
    parapet: number;
    plazaStone: number;
    plazaBright: number;
    altarGold: number;
    bluemoonMeadow4x4: number[];
    northernRoad4x4: number[];
    pine2x3: number[];
    birch2x3: number[];
    lantern1x2: number[];
    signpost: number;
    campfire: number;
    boulder2x2: number[];
    himmelStatue2x3: number[];
    mimicChest2x2: number[];
    grimoireLectern2x2: number[];
    pillar1x3: number[];
  };
  solidTiles: number[];
  upperTiles: number[];
}

const manifest: ChipsetManifest = JSON.parse(
  readFileSync(join(PROTO_DIR, "frieren_ch1_chipset_manifest.json"), "utf8"),
);
const T = manifest.tiles;

function pngToDataUrl(absPath: string): string {
  const buf = readFileSync(absPath);
  return `data:image/png;base64,${buf.toString("base64")}`;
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

// ---------- Frieren Magic Core Plugin (uses Track 3 ctx.battle + ctx.field + meteor/petals!) ----------
const FRIEREN_PLUGIN_SOURCE = `
export default definePlugin({
  id: "frieren-magic-core",
  name: "프리렌 마법 코어 (마력억제 · 육각결계 · 민간마법)",
  version: "1.0.0",
  description: "마력 억제 블러핑, MP 소모형 육각 방어결계, 필드 꽃밭 마법 및 민간 마법 도감",
  permissions: ["runtime:state", "runtime:battle", "runtime:hud", "runtime:menu", "runtime:input"],
  params: {
    flowerTileId: { type: "number", label: "창월초 오버레이 타일 ID", default: ${T.flowerMagicTile}, min: 0, max: 512 },
    barrierMpCost: { type: "number", label: "육각결계 피격당 MP 소모", default: 6, min: 1, max: 50 },
    yearsAfterHimmel: { type: "number", label: "힘멜 사후 경과 년수", default: 28, min: 1, max: 200 },
  },
  commands: {
    learnFolkSpell: {
      label: "민간 마법 습득",
      args: {
        spellId: { type: "string", label: "마법 ID", default: "rust_remove" },
      },
      run(ctx, args) {
        const key = "spell_" + String(args.spellId ?? "rust_remove");
        ctx.state.set(key, true);
      },
    },
    castFlowerFieldNow: {
      label: "꽃밭 마법 즉시 시전",
      run(ctx) {
        const pos = ctx.game.player();
        const tile = Number(ctx.params.flowerTileId ?? ${T.flowerMagicTile});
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
                { id: "rust", label: "청동 녹을 깨끗이 벗기는 마법", sublabel: "힘멜 석상 광장 마도서 받침대에서 습득", badge: hasRust ? "보유" : "미습득" },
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
        if (turns === 2) {
          ctx.battle.log("마족이 프리렌의 억제된 마력을 보고 완전히 방심했다! 지금 해방하면 극딜 가능!");
        }
      }
    },
    onModifyDamage(ctx, payload) {
      // 1) 아군이 육각 방어결계 상태에서 마법 피격 시: MP 소모하며 75% 경감, MP 부족 시 붕괴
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
      // 2) 프리렌이 마력 억제 해제 직후 첫 졸트라크 시전 시: 1.8배 해방 극딜!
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
        const tile = Number(ctx.params.flowerTileId ?? ${T.flowerMagicTile});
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
        const tile = Number(ctx.params.flowerTileId ?? ${T.flowerMagicTile});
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
              { kind: "text", value: "힘멜 사후 " + years + "년 · 북부 고원", bold: true, size: "xs" },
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

// ---------- Map Authoring Helpers ----------
function makeGrid(w: number, h: number, fill: number): number[] {
  return new Array(w * h).fill(fill);
}

function setCell(arr: number[], w: number, x: number, y: number, tile: number): void {
  if (x >= 0 && y >= 0 && x < w && y * w + x < arr.length) {
    arr[y * w + x] = tile;
  }
}

function stampRect(
  arr: number[],
  w: number,
  x0: number,
  y0: number,
  tw: number,
  th: number,
  tileIds: number[],
): void {
  for (let dy = 0; dy < th; dy++) {
    for (let dx = 0; dx < tw; dx++) {
      setCell(arr, w, x0 + dx, y0 + dy, tileIds[dy * tw + dx]!);
    }
  }
}

function fill4x4Pattern(
  arr: number[],
  w: number,
  x0: number,
  y0: number,
  rw: number,
  rh: number,
  pattern4x4: number[],
): void {
  for (let y = y0; y < y0 + rh; y++) {
    for (let x = x0; x < x0 + rw; x++) {
      const tid = pattern4x4[(y & 3) * 4 + (x & 3)]!;
      setCell(arr, w, x, y, tid);
    }
  }
}

function fillGrass(arr: number[], w: number, h: number, startY = 0): void {
  for (let y = startY; y < h; y++) {
    for (let x = 0; x < w; x++) {
      const v = (x * 7 + y * 13) & 3;
      setCell(arr, w, x, y, T.grass[v]!);
    }
  }
}

function sayFrieren(expr: "base" | "happy" | "embarrassed" | "mimic", ...lines: string[]): Command[] {
  return [
    {
      kind: "changeFace",
      resourceId: `frieren_full_${expr}`,
      presentation: "full",
      position: "left",
      flipHorizontally: false,
    },
    ...lines.map(
      (body): Command => ({
        kind: "text",
        speaker: "프리렌",
        body,
        position: "bottom",
      }),
    ),
  ];
}

function sayOther(speaker: string, ...lines: string[]): Command[] {
  return lines.map(
    (body): Command => ({
      kind: "text",
      speaker,
      body,
      position: "bottom",
    }),
  );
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
  const cmds: Command[] = [
    ...opts.commands,
    ...(opts.clearFace ? [{ kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false } as Command] : []),
  ];
  return {
    id: opts.id,
    name: opts.name,
    x: opts.x,
    y: opts.y,
    trigger: { kind: opts.trigger },
    commands: cmds,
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

// ---------- Build the 3 Chapter 1 Maps ----------
function buildMap1HimmelPlaza(tilesetId: string): GameMap {
  const w = 24;
  const h = 18;
  const lower = makeGrid(w, h, T.skyVoid);
  const lowerOv = makeGrid(w, h, -1);
  const upper = makeGrid(w, h, -1);

  // Rows 0..1: Transparent Sky Panorama Void (oprn-pano-sky-day visible!)
  // Row 2: Stone Parapet Overlook Wall
  for (let x = 0; x < w; x++) setCell(lower, w, x, 2, T.parapet);
  // Rows 3..17: Pastoral Grass
  fillGrass(lower, w, h, 3);

  // Central Stone Plaza around Himmel Statue (x=8..15, y=4..11)
  for (let y = 4; y <= 11; y++) {
    for (let x = 8; x <= 15; x++) {
      const isEdge = x === 8 || x === 15 || y === 4 || y === 11;
      setCell(lower, w, x, y, isEdge ? T.plazaStone : T.plazaBright);
    }
  }
  // Northern Plateau Stone Road: south entrance (x=10..13, y=12..17) & east road to Canyon (x=16..23, y=8..10)
  fill4x4Pattern(lower, w, 10, 12, 4, 6, T.northernRoad4x4);
  fill4x4Pattern(lower, w, 16, 8, 8, 3, T.northernRoad4x4);

  // Blue-Moon Weed Meadow beds flanking the plaza
  fill4x4Pattern(lower, w, 2, 5, 5, 6, T.bluemoonMeadow4x4);
  fill4x4Pattern(lower, w, 17, 4, 5, 3, T.bluemoonMeadow4x4);
  fill4x4Pattern(lower, w, 2, 13, 6, 4, T.bluemoonMeadow4x4);
  fill4x4Pattern(lower, w, 16, 12, 6, 4, T.bluemoonMeadow4x4);

  // Extra Blue-Moon Weed blossom overlays near statue
  for (const [fx, fy] of [[9, 7], [14, 7], [9, 9], [14, 9], [7, 6], [16, 6]]) {
    setCell(lowerOv, w, fx!, fy!, T.flowerOverlay[(fx! + fy!) & 3]!);
  }

  // Unique Carbon Props on Upper Layer!
  stampRect(upper, w, 11, 5, 2, 3, T.himmelStatue2x3);     // Himmel Statue centerpiece
  stampRect(upper, w, 4, 7, 2, 2, T.grimoireLectern2x2);   // Grimoire Lectern (West)
  stampRect(upper, w, 18, 13, 2, 2, T.mimicChest2x2);      // Mimic Chest (Southeast)

  // Trees, Lanterns, Signpost
  stampRect(upper, w, 1, 3, 2, 3, T.pine2x3);
  stampRect(upper, w, 21, 3, 2, 3, T.birch2x3);
  stampRect(upper, w, 1, 11, 2, 3, T.birch2x3);
  stampRect(upper, w, 21, 12, 2, 3, T.pine2x3);
  stampRect(upper, w, 8, 4, 1, 2, T.lantern1x2);
  stampRect(upper, w, 15, 4, 1, 2, T.lantern1x2);
  setCell(upper, w, 17, 7, T.signpost);

  const events: GameEvent[] = [
    // Opening Intro (runs once when sw_ch1_intro is off)
    makeSwitchEvent({
      id: "ev_ch1_intro",
      name: "1장 오프닝: 힘멜 석상 광장",
      x: 11,
      y: 12,
      switchId: "sw_ch1_intro",
      beforeTrigger: "auto",
      beforeCommands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 800 },
        ...sayFrieren(
          "base",
          "힘멜이 세상을 떠난 지 벌써 28년째네.",
          "이 마을 광장의 석상 주위에도 아직 창월초가 피어 있어.",
        ),
        ...sayOther(
          "페른",
          "프리렌 님, 북부 고원으로 향하기 전에 광장부터 둘러보실 건가요?",
          "동쪽 길을 따라가면 유성우가 보인다는 별빛 협곡으로 이어집니다.",
        ),
        ...sayFrieren(
          "happy",
          "응. 마도서 받침대랑… 저쪽 구석에 수상한 보물상자도 하나 보이네.",
          "(팁: 필드에서 [F] 키나 좌하단 버튼으로 '꽃밭 마법'을 써 볼 수 있어요.)",
        ),
        { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false },
        { kind: "setSwitch", switchId: "sw_ch1_intro", value: true },
      ],
    }),

    // Himmel Statue Inspect Event
    makeTriggerEvent({
      id: "ev_himmel_statue",
      name: "용사 힘멜의 석상",
      x: 11,
      y: 8,
      trigger: "action",
      clearFace: true,
      commands: [
        ...sayFrieren(
          "base",
          "「마왕을 쓰러뜨린 용사 힘멜의 동상」… 언제 봐도 본인이 제일 마음에 들어 했던 포즈야.",
          "「언젠가 네가 혼자 남았을 때 외롭지 않도록」이라고 했지.",
        ),
        ...sayFrieren(
          "happy",
          "…바보 같아. 아직도 이렇게 선명하게 기억나는데.",
        ),
      ],
    }),

    // Grimoire Lectern Event (Teaches Folk Spell via Plugin Command!)
    makeTriggerEvent({
      id: "ev_grimoire_lectern",
      name: "고대 마도서 받침대",
      x: 5,
      y: 9,
      trigger: "action",
      clearFace: true,
      commands: [
        ...sayFrieren(
          "happy",
          "오! 낡은 마도서야. 어디 보자… 「청동 녹을 깨끗이 벗기는 마법」!",
          "힘멜 석상 관리할 때 딱 좋겠네. 챙겨 두자.",
        ),
        { kind: "pluginCommand", pluginId: "frieren-magic-core", command: "learnFolkSpell", args: { spellId: "rust_remove" } },
        ...sayOther("페른", "프리렌 님, 또 민간 마법이군요… 메뉴의 [민간 마법 도감]에 기록됐습니다."),
      ],
    }),

    // Iconic Mimic Chest Event (Triggers full-mimic standing portrait!)
    makeTriggerEvent({
      id: "ev_mimic_chest",
      name: "수상한 보물상자 (미믹)",
      x: 18,
      y: 12,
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
        ...sayFrieren(
          "embarrassed",
          "…으으, 이번엔 진짜 1%에 걸릴 줄 알았는데.",
        ),
        { kind: "pluginCommand", pluginId: "frieren-magic-core", command: "learnFolkSpell", args: { spellId: "mimic_99" } },
      ],
    }),

    // Signpost Event
    makeTriggerEvent({
      id: "ev_plaza_sign",
      name: "동쪽 길 이정표",
      x: 17,
      y: 7,
      trigger: "action",
      commands: [
        ...sayOther("이정표", "동쪽 → 별이 내리는 협곡 (반세기의 유성우 전망대) / 북부 고원 방면"),
      ],
    }),

    // East Exit Transfer -> Map 2 (Meteor Canyon)
    makeTriggerEvent({
      id: "ev_exit_to_canyon_1",
      name: "협곡으로 이동 (상)",
      x: 23,
      y: 8,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_meteor_canyon", x: 1, y: 11, direction: "right" }],
    }),
    makeTriggerEvent({
      id: "ev_exit_to_canyon_2",
      name: "협곡으로 이동 (중)",
      x: 23,
      y: 9,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_meteor_canyon", x: 1, y: 12, direction: "right" }],
    }),
    makeTriggerEvent({
      id: "ev_exit_to_canyon_3",
      name: "협곡으로 이동 (하)",
      x: 23,
      y: 10,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_meteor_canyon", x: 1, y: 13, direction: "right" }],
    }),
  ];

  return {
    id: "map_himmel_plaza",
    name: "왕도 외곽 — 힘멜 석상 광장",
    width: w,
    height: h,
    tilesetId,
    tileSize: 16,
    lowerTiles: lower,
    lowerOverlayTiles: lowerOv,
    upperTiles: upper,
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

function buildMap2MeteorCanyon(tilesetId: string): GameMap {
  const w = 26;
  const h = 18;
  const lower = makeGrid(w, h, T.skyVoid);
  const lowerOv = makeGrid(w, h, -1);
  const upper = makeGrid(w, h, -1);

  // Rows 0..5: WIDE OPEN TRANSPARENT CANYON SKY -> shows oprn-pano-night + meteor shower!
  // Row 6: Dramatic Canyon Cliff Overlook Edge + Parapet Overlook in center (x=8..17)
  for (let x = 0; x < w; x++) {
    setCell(lower, w, x, 6, x >= 8 && x <= 17 ? T.parapet : T.cliffNorthLip);
  }
  // Rows 7..17: Highland Meadow Grass
  fillGrass(lower, w, h, 7);

  // Overlook Stone Terrace (x=8..17, y=7..10)
  for (let y = 7; y <= 10; y++) {
    for (let x = 8; x <= 17; x++) {
      setCell(lower, w, x, y, y === 7 || x === 8 || x === 17 ? T.plazaStone : T.plazaBright);
    }
  }
  // Winding Northern Plateau Road from West (0,11..13) -> Center -> East Exit (25,11..13)
  fill4x4Pattern(lower, w, 0, 11, 26, 3, T.northernRoad4x4);
  // Blue-Moon Weed patches along cliff rim
  fill4x4Pattern(lower, w, 2, 7, 5, 3, T.bluemoonMeadow4x4);
  fill4x4Pattern(lower, w, 19, 7, 5, 3, T.bluemoonMeadow4x4);

  // Southern Cliff Rock Face drop-off (Row 16..17) for valley depth
  for (let x = 0; x < w; x++) {
    setCell(lower, w, x, 16, T.cliffSouthDrop);
    setCell(lower, w, x, 17, T.cliffRock);
  }

  // Campfire rest spot, Lanterns, Pines, Boulders
  setCell(upper, w, 5, 14, T.campfire);
  stampRect(upper, w, 8, 7, 1, 2, T.lantern1x2);
  stampRect(upper, w, 17, 7, 1, 2, T.lantern1x2);
  stampRect(upper, w, 1, 7, 2, 3, T.pine2x3);
  stampRect(upper, w, 23, 7, 2, 3, T.pine2x3);
  stampRect(upper, w, 19, 14, 2, 2, T.boulder2x2);
  setCell(upper, w, 22, 10, T.signpost);

  const events: GameEvent[] = [
    // Auto-start Meteor Shower Weather on entry!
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
          "전망대 난간 쪽으로 가 볼까, 페른.",
        ),
        { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false },
        { kind: "setSwitch", switchId: "sw_canyon_entered", value: true },
      ],
    }),

    // Meteor Overlook Promise Cutscene
    makeTriggerEvent({
      id: "ev_meteor_overlook",
      name: "반세기의 유성우 전망대",
      x: 12,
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

    // Campfire Rest (Full Recover!)
    makeTriggerEvent({
      id: "ev_canyon_campfire",
      name: "협곡 야영 모닥불",
      x: 5,
      y: 14,
      trigger: "action",
      clearFace: true,
      commands: [
        { kind: "recoverAll" } as Command,
        ...sayOther("페른", "따뜻한 수프를 끓였습니다. HP와 MP가 모두 회복됐어요."),
        ...sayFrieren("happy", "고마워 페른. 동쪽 너머 창월초 언덕엔 마족의 기척이 느껴지네. 준비 단단히 하자."),
      ],
    }),

    // West Return -> Map 1
    makeTriggerEvent({
      id: "ev_canyon_back_1",
      name: "광장으로 복귀 (상)",
      x: 0,
      y: 11,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 500 },
        { kind: "transfer", mapId: "map_himmel_plaza", x: 22, y: 8, direction: "left" },
      ],
    }),
    makeTriggerEvent({
      id: "ev_canyon_back_2",
      name: "광장으로 복귀 (중)",
      x: 0,
      y: 12,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "petals", intensity: 0.35, transitionMs: 500 },
        { kind: "transfer", mapId: "map_himmel_plaza", x: 22, y: 9, direction: "left" },
      ],
    }),

    // East Exit -> Map 3 (Blue-Moon Hill Boss)
    makeTriggerEvent({
      id: "ev_canyon_to_hill_1",
      name: "창월초 언덕으로 (상)",
      x: 25,
      y: 11,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_bluemoon_hill", x: 1, y: 12, direction: "right" }],
    }),
    makeTriggerEvent({
      id: "ev_canyon_to_hill_2",
      name: "창월초 언덕으로 (중)",
      x: 25,
      y: 12,
      trigger: "touch",
      commands: [{ kind: "transfer", mapId: "map_bluemoon_hill", x: 1, y: 13, direction: "right" }],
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

function buildMap3BluemoonHill(tilesetId: string): GameMap {
  const w = 24;
  const h = 18;
  const lower = makeGrid(w, h, T.skyVoid);
  const lowerOv = makeGrid(w, h, -1);
  const upper = makeGrid(w, h, -1);

  // Rows 0..3: Open Cloud-Sea Panorama Sky (oprn-pano-cloud-sea)
  for (let x = 0; x < w; x++) setCell(lower, w, x, 4, T.cliffNorthLip);
  // Rows 5..17: Entire Hill covered in Carbon Blue-Moon Weed Meadow!
  fill4x4Pattern(lower, w, 0, 5, w, h - 5, T.bluemoonMeadow4x4);

  // Stone approach path from West (x=0..10, y=12..14) up to Boss Altar (x=11..19, y=6..12)
  fill4x4Pattern(lower, w, 0, 12, 11, 3, T.northernRoad4x4);
  for (let y = 6; y <= 12; y++) {
    for (let x = 11; x <= 19; x++) {
      const center = x === 15 && y === 9;
      const edge = x === 11 || x === 19 || y === 6 || y === 12;
      setCell(lower, w, x, y, center ? T.altarGold : edge ? T.plazaStone : T.plazaBright);
    }
  }

  // Ancient Ruin Pillars framing the Altar
  stampRect(upper, w, 11, 5, 1, 3, T.pillar1x3);
  stampRect(upper, w, 19, 5, 1, 3, T.pillar1x3);
  stampRect(upper, w, 11, 10, 1, 3, T.pillar1x3);
  stampRect(upper, w, 19, 10, 1, 3, T.pillar1x3);
  stampRect(upper, w, 2, 6, 2, 3, T.birch2x3);
  stampRect(upper, w, 5, 7, 2, 3, T.pine2x3);
  stampRect(upper, w, 21, 7, 2, 3, T.birch2x3);

  // Dense Blue-Moon Flower overlays around the hill
  for (const [fx, fy] of [[3, 10], [7, 9], [8, 15], [14, 15], [17, 14], [21, 13]]) {
    setCell(lowerOv, w, fx!, fy!, T.flowerOverlay[(fx! + fy!) & 3]!);
  }

  const events: GameEvent[] = [
    // Petals weather on Hill entry
    makeSwitchEvent({
      id: "ev_hill_weather",
      name: "창월초 꽃잎 날씨",
      x: 2,
      y: 12,
      switchId: "sw_hill_entered",
      beforeTrigger: "auto",
      beforeCommands: [
        { kind: "setWeather", weather: "petals", intensity: 0.65, transitionMs: 600 },
        ...sayOther("페른", "프리렌 님! 언덕 위 제단에 강한 마족의 마력이 느껴집니다!"),
        ...sayFrieren(
          "base",
          "응. 좌상단에서 '마력 억제'를 켠 채 1~2턴 버텨서 방심시킨 뒤, 억제를 풀고 졸트라크를 꽂아 넣자.",
          "마법 공격이 날아오면 '방어 마법(육각 결계)'으로 막아 내면 돼.",
        ),
        { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false },
        { kind: "setSwitch", switchId: "sw_hill_entered", value: true },
      ],
    }),

    // Chapter 1 Boss: Demon Vanguard Licht
    makeSwitchEvent({
      id: "ev_boss_demon_licht",
      name: "마족 선봉장 · 부패의 리히트",
      x: 15,
      y: 9,
      switchId: "sw_ch1_boss_defeated",
      beforeTrigger: "action",
      priority: "same",
      beforeCommands: [
        ...sayOther(
          "부패의 리히트",
          "호오… 엘프 마법사라기에 긴장했더니, 고작 그 정도 마력인가.",
          "아우라 님의 영역에 발을 들인 대가를 치르게 해 주지!",
        ),
        ...sayFrieren(
          "base",
          "…역시 마족은 마력의 크기로만 상대를 재는구나.",
          "간다, 페른. 일반 공격 마법 — 졸트라크.",
        ),
        { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false },
        {
          kind: "battleProcessing",
          troopId: "troop_demon_licht",
          canEscape: false,
          canLose: false,
          branchOnResult: true,
          victoryBranch: [
            { kind: "setSwitch", switchId: "sw_ch1_boss_defeated", value: true },
            { kind: "pluginCommand", pluginId: "frieren-magic-core", command: "castFlowerFieldNow", args: {} },
            ...sayFrieren(
              "happy",
              "끝났어. 자, 제단 주위에도 창월초를 피워 두자.",
              "힘멜이 제일 좋아하던 꽃이니까.",
            ),
            ...sayOther(
              "페른",
              "수고하셨습니다, 프리렌 님. 이제 북부 고원의 다음 마을로 나아갈 수 있겠네요.",
              "【 프리렌 팬게임 1장 프로토타입 클리어! 】",
            ),
            { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false },
          ],
        } as Command,
      ],
      afterCommands: [
        ...sayFrieren("happy", "창월초 꽃밭이 바람에 흔들리고 있어. 북쪽으로 여정을 계속하자."),
        { kind: "changeFace", resourceId: "", presentation: "full", position: "left", flipHorizontally: false },
      ],
    }),

    // West Return -> Map 2
    makeTriggerEvent({
      id: "ev_hill_back_1",
      name: "협곡으로 복귀 (상)",
      x: 0,
      y: 12,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "meteor", intensity: 0.85, transitionMs: 500 },
        { kind: "transfer", mapId: "map_meteor_canyon", x: 24, y: 11, direction: "left" },
      ],
    }),
    makeTriggerEvent({
      id: "ev_hill_back_2",
      name: "협곡으로 복귀 (하)",
      x: 0,
      y: 13,
      trigger: "touch",
      commands: [
        { kind: "setWeather", weather: "meteor", intensity: 0.85, transitionMs: 500 },
        { kind: "transfer", mapId: "map_meteor_canyon", x: 24, y: 12, direction: "left" },
      ],
    }),
  ];

  return {
    id: "map_bluemoon_hill",
    name: "북부 고원 — 창월초 언덕",
    width: w,
    height: h,
    tilesetId,
    tileSize: 16,
    lowerTiles: lower,
    lowerOverlayTiles: lowerOv,
    upperTiles: upper,
    background: {
      imageId: "oprn-pano-cloud-sea",
      scrollX: 0.14,
      scrollY: 0,
      loopX: true,
      loopY: false,
      fit: "cover",
    },
    bgm: { mode: "custom", resourceId: "cc0-music-field-loop" },
    battleBackground: "battle-scenery-plains",
    events,
    mapRole: "field",
  };
}

async function main() {
  const project = createStarterBlankProject();
  project.meta.title = "장송의 프리렌 — 1장: 창월초와 반세기의 유성우 (프로토타입)";
  project.meta.author = "OPRN Frieren Fan Prototype";

  // High-Res 1024x768 + dual-fullbody-veil VN Dialogue
  ensureHighResFullbodyPlayResolution(project.system);
  project.system.dialogueStyle = "dual-fullbody-veil";
  project.system.showFollowers = true;
  project.startMapId = "map_himmel_plaza";
  project.startPos = { x: 11, y: 13 };
  project.system.startActorIds = ["actor_frieren", "actor_fern"];
  project.session.partyActorIds = ["actor_frieren", "actor_fern"];
  project.mapTree = {
    mapId: "map_himmel_plaza",
    children: [
      {
        mapId: "map_meteor_canyon",
        children: [{ mapId: "map_bluemoon_hill", children: [] }],
      },
    ],
  };

  // 1) Embed ALL Track 1 & Track 2 assets into project.assets.uploaded
  addUploadedAsset(project, {
    id: "asset_frieren_ch1_chipset",
    name: "프리렌 1장 전용 칩셋",
    kind: "chipset",
    filePath: join(PROTO_DIR, "frieren_ch1_chipset.png"),
    tileWidth: 16,
    tileHeight: 16,
    imageWidth: 256,
    imageHeight: 160,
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

  // 2) Register Custom TilesetDef with exact passability, priority & terrain arrays
  const solidSet = new Set(manifest.solidTiles);
  const passability: PassFlag[] = Array.from({ length: manifest.count }, (_, idx) => {
    const ok = !solidSet.has(idx);
    return { up: ok, down: ok, left: ok, right: ok };
  });
  const priority: number[] = Array.from({ length: manifest.count }, () => 0);
  const terrain: number[] = Array.from({ length: manifest.count }, () => 0);
  const tilesetId = "tileset_frieren_ch1";
  const frierenTileset: TilesetDef = {
    id: tilesetId,
    name: "프리렌 1장 (창월초·북부석조·고유기물)",
    image: { type: "uploaded", id: "asset_frieren_ch1_chipset" },
    kind: "custom",
    tileSize: 16,
    tilesPerRow: manifest.tilesPerRow,
    count: manifest.count,
    passability,
    priority,
    terrain,
  };
  project.tilesets[tilesetId] = frierenTileset;

  // 3) Ensure Frieren Pixel-FX animations exist in database.battleAnimations
  const pxAnims = retroPixelAnimationRecords();
  for (const anim of pxAnims) {
    if (anim.id.startsWith("anim_px_frieren_") && !project.database.battleAnimations.some((a) => a.id === anim.id)) {
      project.database.battleAnimations.push(anim);
    }
  }

  // 4) States, Skills, Actors, Enemy, Troop
  const stateHexBarrier: StateRecord = {
    id: "state_hex_barrier",
    name: "육각 방어결계",
    restriction: "none",
    priority: 70,
    colorIndex: 1,
    releaseOnBattleEnd: true,
    autoReleaseTurns: 3,
    autoReleaseChance: 0,
  } as StateRecord;
  const stateManaSuppressed: StateRecord = {
    id: "state_mana_suppressed",
    name: "마력 억제",
    restriction: "none",
    priority: 65,
    colorIndex: 3,
    releaseOnBattleEnd: true,
    autoReleaseTurns: 0,
    autoReleaseChance: 0,
  } as StateRecord;
  project.database.states.push(stateHexBarrier, stateManaSuppressed);

  const baseSkill = project.database.skills[0]!;
  const skills: SkillRecord[] = [
    {
      ...structuredClone(baseSkill),
      id: "skill_zoltraak",
      name: "졸트라크",
      description: "마족을 죽이는 일반 공격 마법. 마력 억제를 해방한 직후 위력이 1.8배로 증폭된다.",
      type: "normal",
      mpCost: 8,
      scope: "oneEnemy",
      power: 46,
      hitRate: 100,
      variance: 10,
      animationId: "anim_px_frieren_zoltraak",
      effects: [],
    },
    {
      ...structuredClone(baseSkill),
      id: "skill_rapid_zoltraak",
      name: "속사 졸트라크",
      description: "페른의 초고속 연사 졸트라크. 적은 MP로 마족의 틈을 찌른다.",
      type: "normal",
      mpCost: 6,
      scope: "oneEnemy",
      power: 34,
      hitRate: 100,
      variance: 8,
      animationId: "anim_px_frieren_zoltraak",
      effects: [],
    },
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
    },
    {
      ...structuredClone(baseSkill),
      id: "skill_flower_field",
      name: "꽃밭을 만드는 마법",
      description: "창월초 꽃밭을 피워 아군 전체의 마음을 진정시키고 HP를 회복한다.",
      type: "normal",
      mpCost: 5,
      scope: "allAllies",
      power: -35,
      hitRate: 100,
      variance: 5,
      animationId: "anim_px_frieren_flower_field",
      effects: [],
    },
    {
      ...structuredClone(baseSkill),
      id: "skill_demon_bolt",
      name: "어둠의 마탄",
      description: "마족이 쏘아내는 고밀도 마력탄.",
      type: "normal",
      mpCost: 6,
      scope: "oneEnemy",
      power: 38,
      hitRate: 95,
      variance: 12,
      animationId: "anim_px_frieren_zoltraak",
      effects: [],
    },
  ];
  project.database.skills.push(...skills);

  const baseActor = project.database.actors[0]!;
  const actorFrieren: ActorRecord = {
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
  };
  const actorFern: ActorRecord = {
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
      { level: 1, skillId: "skill_rapid_zoltraak" },
      { level: 1, skillId: "skill_hex_barrier" },
      { level: 1, skillId: "skill_flower_field" },
    ],
  };
  project.database.actors = [actorFrieren, actorFern];
  // Remap starter equipment actor restrictions from removed actor_hero -> Frieren & Fern
  for (const eq of project.database.equipment) {
    if (eq.equippableActorIds?.includes("actor_hero")) {
      eq.equippableActorIds = ["actor_frieren", "actor_fern"];
    }
  }

  const baseEnemy = project.database.enemies[0]!;
  const enemyDemonLicht: EnemyRecord = {
    ...structuredClone(baseEnemy),
    id: "enemy_demon_licht",
    name: "부패의 리히트",
    graphicResourceId: "generated-enemy-archdemon",
    stats: {
      maxHp: 260,
      maxMp: 90,
      atk: 34,
      def: 16,
      int: 42,
      agi: 24,
    },
    rewards: { exp: 180, gold: 250, dropChance: 0 },
    actions: [
      {
        id: "act_licht_bolt",
        kind: "skill",
        skillId: "skill_demon_bolt",
        rating: 8,
        condition: { type: "always" },
      },
      {
        id: "act_licht_atk",
        kind: "attack",
        rating: 4,
        condition: { type: "always" },
      },
    ],
  };
  project.database.enemies.push(enemyDemonLicht);

  const troopDemonLicht: TroopRecord = {
    id: "troop_demon_licht",
    name: "부패의 리히트 (1장 보스)",
    members: [{ enemyId: "enemy_demon_licht", x: 160, y: 120 }],
    pages: [],
    previewBackgroundResourceId: "battle-scenery-plains",
  } as TroopRecord;
  project.database.troops.push(troopDemonLicht);

  // 5) Switches for Chapter 1 Flow
  project.switches.push(
    { id: "sw_ch1_intro", name: "1장 광장 오프닝 완료" },
    { id: "sw_canyon_entered", name: "유성우 협곡 진입" },
    { id: "sw_hill_entered", name: "창월초 언덕 진입" },
    { id: "sw_ch1_boss_defeated", name: "1장 보스 부패의 리히트 격파" },
  );

  // 6) Compile & Install Frieren Magic Core Plugin!
  const compiledRes = await compilePluginAsync(FRIEREN_PLUGIN_SOURCE);
  if (!compiledRes.ok) {
    throw new Error(`Frieren plugin compile failed:\n${compiledRes.diagnostics.map((d) => d.message).join("\n")}`);
  }
  const frierenPlugin: ProjectPlugin = buildProjectPluginRecord(FRIEREN_PLUGIN_SOURCE, compiledRes, {
    order: 0,
    enabled: true,
    params: {
      flowerTileId: T.flowerMagicTile,
      barrierMpCost: 6,
      yearsAfterHimmel: 28,
    },
  });
  project.plugins = [frierenPlugin];

  // 7) Install the 3 Chapter 1 Maps
  project.maps = {
    map_himmel_plaza: buildMap1HimmelPlaza(tilesetId),
    map_meteor_canyon: buildMap2MeteorCanyon(tilesetId),
    map_bluemoon_hill: buildMap3BluemoonHill(tilesetId),
  };

  // 8) Serialize + Round-Trip Deserialize Verification
  const serialized = serialize(project);
  const roundTripped = deserialize(serialized);
  const outJsonPath = join(PROTO_DIR, "frieren-ch1-prototype.project.json");
  writeFileSync(outJsonPath, serialized, "utf8");

  const summary = {
    title: roundTripped.meta.title,
    outputPath: outJsonPath,
    sizeKb: Number((Buffer.byteLength(serialized, "utf8") / 1024).toFixed(1)),
    playResolution: roundTripped.system.playResolution,
    dialogueStyle: roundTripped.system.dialogueStyle,
    maps: Object.values(roundTripped.maps).map((m) => ({
      id: m.id,
      name: m.name,
      size: `${m.width}x${m.height}`,
      panorama: m.background?.imageId ?? null,
      events: m.events.length,
    })),
    uploadedAssets: Object.keys(roundTripped.assets.uploaded),
    actors: roundTripped.database.actors.map((a) => `${a.name}(Lv.${a.initialLevel})`),
    frierenAnimations: roundTripped.database.battleAnimations
      .filter((a) => a.id.startsWith("anim_px_frieren_"))
      .map((a) => a.id),
    plugins: (roundTripped.plugins ?? []).map((p) => ({
      id: p.id,
      version: p.manifest.version,
      permissions: p.manifest.permissions,
    })),
  };
  const summaryPath = join(PROTO_DIR, "frieren-ch1-prototype.summary.json");
  writeFileSync(summaryPath, JSON.stringify(summary, null, 2), "utf8");
  console.log("Built Frieren Chapter 1 Prototype successfully!");
  console.log(JSON.stringify(summary, null, 2));
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
