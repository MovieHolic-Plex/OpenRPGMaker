// 실내 자동 분위기 조명 · 발광 기물 포인트 라이트 · PostFX 부착(2026-12-04).
// build_hand_interior_room 으로 지은 모든 실내 맵에 칩셋 테마·장소 성격에 맞는
// 따뜻한 화로/촛불/등롱/네온 광원(defaultLighting.sources)과 부드러운 실내 톤·비네트를 자동 부여한다.
// 순수 함수 — 모델의 레이아웃(벽·방·기물)을 바꾸지 않고, 놓인 기물 좌표에서 발광 앵커만 읽어 광원을 붙인다.
import { normalizeAtmosphereEffects, type AtmosphereEffect } from "@/project/atmosphere";
import { normalizeLightingState } from "@/project/lightingRules";
import { patchPostFx, type PostFxPresetId } from "@/project/postFx";
import type { GameMap, LightSource } from "@/project/types";
import type { HandInteriorInput, HandInteriorSpec } from "./builder";

interface InteriorMoodSpec {
  readonly id: string;
  readonly ambient: number;
  readonly color: string;
  readonly blend: "over" | "multiply";
  readonly vignette: number;
  readonly postFx: PostFxPresetId;
  readonly effects: readonly (Partial<AtmosphereEffect> & Pick<AtmosphereEffect, "kind">)[];
  readonly defaultFixtureColor: string;
}

const COZY_HEARTH_RE = /선술집|주점|여관|술집|주막|객잔|지하|감옥|뇌옥|대장간|연금|서재|비밀|tavern|inn\b|pub|cellar|crypt|jail|dungeon|forge|alchem/iu;
const NIGHT_BAR_RE = /바\b|클럽|라운지|이자카야|술집|네온|심야|야간|아지트|bar\b|club|lounge|izakaya|night|neon|hacker/iu;

function resolveInteriorMood(tilesetId: string, mapName: string): InteriorMoodSpec {
  const cozy = COZY_HEARTH_RE.test(mapName);
  const nightBar = NIGHT_BAR_RE.test(mapName);

  switch (tilesetId) {
    case "gothic_manor":
      return {
        id: "gothic_candlelight",
        ambient: 0.25,
        color: "#1b1f3c",
        blend: "multiply",
        vignette: 0.30,
        postFx: "gothic-horror",
        effects: [{ kind: "dust", amount: 0.32, opacity: 0.42, tint: "#d8dcff" }],
        defaultFixtureColor: "#ffc878",
      };
    case "cyberpunk_city":
      return {
        id: "cyberpunk_neon",
        ambient: 0.26,
        color: "#121b3a",
        blend: "multiply",
        vignette: 0.32,
        postFx: "cyber-neon",
        effects: [{ kind: "dust", amount: 0.24, opacity: 0.38, tint: "#84eaff" }],
        defaultFixtureColor: "#4ce6ff",
      };
    case "murim_wuxia":
      return {
        id: "murim_lantern",
        ambient: cozy ? 0.19 : 0.14,
        color: "#2a241b",
        blend: "multiply",
        vignette: 0.22,
        postFx: "eastern-ink",
        effects: [{ kind: "dust", amount: 0.22, opacity: 0.36, tint: "#ffedc4" }],
        defaultFixtureColor: "#ffbe6b",
      };
    case "sengoku_edo":
      return {
        id: "sengoku_shoji",
        ambient: cozy ? 0.18 : 0.13,
        color: "#2e2418",
        blend: "multiply",
        vignette: 0.20,
        postFx: "hd2d-warm",
        effects: [{ kind: "dust", amount: 0.20, opacity: 0.35, tint: "#fff0ce" }],
        defaultFixtureColor: "#ffc872",
      };
    case "steampunk_city":
      return {
        id: "steampunk_gaslamp",
        ambient: 0.21,
        color: "#2c1f14",
        blend: "multiply",
        vignette: 0.26,
        postFx: "hd2d-warm",
        effects: [{ kind: "dust", amount: 0.28, opacity: 0.40, tint: "#ffda9e" }],
        defaultFixtureColor: "#ffb85c",
      };
    case "wizarding_world":
      return {
        id: "wizarding_candlelight",
        ambient: 0.20,
        color: "#201a38",
        blend: "multiply",
        vignette: 0.26,
        postFx: "hd2d-warm",
        effects: [{ kind: "dust", amount: 0.32, opacity: 0.46, tint: "#ffe6a8" }],
        defaultFixtureColor: "#ffd07a",
      };
    case "hunter_gate":
      return {
        id: "hunter_hq",
        ambient: 0.16,
        color: "#1b2436",
        blend: "multiply",
        vignette: 0.22,
        postFx: "dawn-mist",
        effects: [],
        defaultFixtureColor: "#9ee6ff",
      };
    case "occult_zombie":
      return {
        id: "occult_dim",
        ambient: 0.26,
        color: "#162228",
        blend: "multiply",
        vignette: 0.32,
        postFx: "gothic-horror",
        effects: [{ kind: "dust", amount: 0.30, opacity: 0.42, tint: "#b8d2c6" }],
        defaultFixtureColor: "#c8e4b0",
      };
    case "modern_city":
    case "jp_city":
    case "modern_campus":
      if (nightBar) {
        return {
          id: "modern_night_lounge",
          ambient: 0.20,
          color: "#1c2036",
          blend: "multiply",
          vignette: 0.24,
          postFx: "hd2d-warm",
          effects: [],
          defaultFixtureColor: "#ffca78",
        };
      }
      return {
        id: "modern_daylight",
        ambient: 0.15,
        color: "#38425e",
        blend: "multiply",
        vignette: 0.15,
        postFx: "none",
        effects: [],
        defaultFixtureColor: "#fff0c4",
      };
    case "farm_valley":
      return {
        id: "farm_hearth",
        ambient: cozy ? 0.18 : 0.12,
        color: "#2e2214",
        blend: "multiply",
        vignette: 0.20,
        postFx: "hd2d-warm",
        effects: [{ kind: "dust", amount: 0.22, opacity: 0.36, tint: "#fff2ce" }],
        defaultFixtureColor: "#ffbd62",
      };
    case "beodeul_city":
    case "atlas_biome_interior":
    default:
      return {
        id: cozy ? "fantasy_hearth_tavern" : "fantasy_warm_interior",
        ambient: cozy ? 0.20 : 0.13,
        color: "#2b1e14",
        blend: "multiply",
        vignette: cozy ? 0.26 : 0.20,
        postFx: cozy ? "dungeon-torch" : "hd2d-warm",
        effects: [{ kind: "dust", amount: 0.26, opacity: 0.40, tint: "#ffedc6" }],
        defaultFixtureColor: "#ffbe64",
      };
  }
}

const FIRE_RE = /fireplace|hearth|irori|hibachi|stove|oven|forge|furnace|boiler|wok|kiln|cauldron|벽난로|화덕|이로리|히바치|난로|화로|아궁이|용광로|보일러|무쇠솥|가마/iu;
const FLAME_RE = /candle|candelabra|chandelier|torch|brazier|censer|lantern|andon|sconce|촛대|샹들리에|횃불|향로|등롱|홍등|초롱|안돈|등잔|촛불/iu;
const NEON_RE = /neon|holo|monitor|arcade|turntable|dj[-_\s]|cyber|cryo|autodoc|biomonitor|x[-_]?ray|console|server|네온|홀로|모니터|아케이드|턴테이블|사이버|크라이오|콘솔/iu;
const LAMP_RE = /lamp|light|gaslamp|fixture|조명|램프|스탠드|전등|형광등/iu;
const WINDOW_RE = /window|stained|창문|스테인드|격자창|창틀|유리창/iu;

function classifyFixtureLight(
  id: string,
  ko: string,
  use: readonly string[] | undefined,
  kind: string | undefined,
  facing: string | undefined,
  tilesetId: string,
  idx: number,
  defaultColor: string,
): { radius: number; intensity: number; color: string; flicker: boolean; dxOffset?: number; dyOffset: number; windowDir?: "N" | "W" | "E" | "S" } | null {
  const text = `${id} ${ko}`;
  if (FIRE_RE.test(text)) {
    return { radius: 4.8, intensity: 0.90, color: "#ff9e44", flicker: true, dyOffset: 0.4 };
  }
  if (NEON_RE.test(text)) {
    const isAlt = idx % 2 === 1;
    const isCyber = tilesetId === "cyberpunk_city" || tilesetId === "hunter_gate";
    return {
      radius: 3.8,
      intensity: isCyber ? 0.86 : 0.65,
      color: isCyber ? (isAlt ? "#ff58c8" : "#44e6ff") : "#84dcff",
      flicker: false,
      dyOffset: 0.3,
    };
  }
  if (FLAME_RE.test(text)) {
    return { radius: 3.8, intensity: 0.80, color: "#ffcb72", flicker: true, dyOffset: 0.2 };
  }
  if (WINDOW_RE.test(text) || kind === "edgewindow") {
    const isNight = tilesetId === "gothic_manor" || tilesetId === "cyberpunk_city" || tilesetId === "occult_zombie";
    const windowDir: "N" | "W" | "E" | "S" = kind === "edgewindow"
      ? (facing === "W" ? "W" : facing === "E" ? "E" : "S")
      : "N";
    // 방식 A (Stardew Valley / Chrono Trigger 표준 — 좌상↖ → 우하↘ 45° 평행 태양광, azimuth 315°):
    // 북벽('N')과 서벽('W') 창문은 45° 우하향(↘) 바닥 패치 위치에 따뜻한 주 채광을 드리우고,
    // 동벽('E')과 남벽('S') 창문은 위로 역주행하는 빛줄기 없이 창턱 주변에 은은한 반사 잔광만 남긴다.
    if (windowDir === "E" || windowDir === "S") {
      return {
        radius: isNight ? 2.0 : (windowDir === "S" ? 2.5 : 2.2),
        intensity: isNight ? 0.28 : (windowDir === "S" ? 0.44 : 0.35),
        color: isNight ? "#8aaeff" : (windowDir === "S" ? "#fff1cc" : "#dcebff"),
        flicker: false,
        dxOffset: windowDir === "E" ? -0.55 : 0.15,
        dyOffset: windowDir === "S" ? -0.55 : 0.35,
        windowDir,
      };
    }
    const dxOffset = windowDir === "W" ? 1.65 : 1.35;
    const dyOffset = windowDir === "W" ? 1.55 : 2.35;
    return {
      radius: isNight ? 3.6 : 4.8,
      intensity: isNight ? 0.58 : 0.94,
      color: isNight ? "#9cbdff" : "#ffeab0",
      flicker: false,
      dxOffset,
      dyOffset,
      windowDir,
    };
  }
  if (LAMP_RE.test(text) || (use ?? []).includes("light")) {
    return { radius: 3.6, intensity: 0.72, color: defaultColor, flicker: false, dyOffset: 0.2 };
  }
  return null;
}

/**
 * 실내 맵에 테마 분위기 조명 · 놓인 발광 기물(벽난로·촛대·등롱·화로·네온·창문) 포인트 라이트 · PostFX 를 자동 부착한다.
 * 발광 기물이 전혀 없는 어두운 테마 실내에는 방 중심 근처에 부드러운 보조 천장등을 1~2개 깔아 시인성을 보장한다.
 */
export function applyInteriorAtmosphere(
  map: GameMap,
  tilesetId: string,
  input: HandInteriorInput,
  spec: HandInteriorSpec,
  floorCells: readonly { readonly x: number; readonly y: number }[],
): { readonly mood: string; readonly lightCount: number } {
  const mood = resolveInteriorMood(tilesetId, map.name ?? "");
  const sources: LightSource[] = [];
  const placedObjects = input.objects ?? [];

  const tooClose = (x: number, y: number, minDist = 2.1): boolean =>
    sources.some((s) => {
      const at = s.at as { x: number; y: number };
      return Math.hypot(at.x - x, at.y - y) < minDist;
    });

  let idx = 0;
  for (const obj of placedObjects) {
    if (sources.length >= 28) break;
    const def = spec.objects[obj.id];
    if (!def) continue;
    const fx = classifyFixtureLight(obj.id, def.ko ?? "", def.use, def.kind, def.facing, tilesetId, idx, mood.defaultFixtureColor);
    if (!fx) continue;
    idx += 1;
    const cx = Math.min(map.width - 1, Math.max(0, Math.round(obj.x + (Math.max(1, def.w) - 1) * 0.5 + (fx.dxOffset ?? 0))));
    const cy = Math.min(map.height - 1, Math.max(0, Math.round(obj.y + Math.max(0, def.h - 1) * 0.5 + fx.dyOffset)));
    const overlap = tooClose(cx, cy, fx.windowDir ? 1.6 : 2.0);
    if (overlap && !fx.windowDir) continue;
    const span = fx.windowDir === "W" || fx.windowDir === "E"
      ? Math.max(1, def.h)
      : Math.max(1, def.w);
    const sourceId = fx.windowDir
      ? `win-${fx.windowDir}-${obj.x}-${obj.y}-${span}-${sources.length + 1}`
      : `in-light-${sources.length + 1}`;
    sources.push({
      id: sourceId,
      at: { x: cx, y: cy },
      radius: fx.radius,
      intensity: overlap ? Number((fx.intensity * 0.5).toFixed(2)) : fx.intensity,
      color: fx.color,
      flicker: fx.flicker,
    });
  }

  // 발광 기물이 0개인 어두운/아늑한 실내는 바닥 중심에 은은한 보조 광원을 1개 두어 화면이 평탄하게 죽지 않게 한다.
  if (sources.length === 0 && mood.ambient >= 0.14 && floorCells.length > 0) {
    let sx = 0, sy = 0;
    for (const c of floorCells) { sx += c.x; sy += c.y; }
    sources.push({
      id: "in-light-fill-1",
      at: { x: Math.round(sx / floorCells.length), y: Math.round(sy / floorCells.length) },
      radius: Math.min(6.5, Math.max(4.0, Math.sqrt(floorCells.length) * 0.55)),
      intensity: 0.62,
      color: mood.defaultFixtureColor,
      flicker: false,
    });
  }

  map.defaultLighting = normalizeLightingState({
    ambient: mood.ambient,
    color: mood.color,
    blend: mood.blend,
    vignette: mood.vignette,
    sources,
  });
  map.atmosphereEffects = normalizeAtmosphereEffects(mood.effects);
  map.postFx = patchPostFx(map.postFx, { preset: mood.postFx, intensity: mood.postFx === "none" ? 0 : 0.78 });

  return { mood: mood.id, lightCount: sources.length };
}
