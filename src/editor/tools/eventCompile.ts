// editor/tools/eventCompile.ts
// place_npc 등이 받는 고수준 입력(SimplePage/graphic.query)을 EventPage/graphic으로 컴파일한다.
// graphic.query 해석은 charsetQuery의 별칭/자유 질의 매처에 위임한다.

import { fixActorPartyConditions, fixVarConditions } from "@/project/eventCommands/commandFieldAliases";
import { canonicalizeCommandFieldAlias, canonicalizeCommandFieldAliases } from "@/project/eventCommands/commandFieldAliases";
import { sharedFaceFromEventGraphic, sharedFaceForCharset } from "@/project/sharedCharacterFaceResolver";
import { appearancePrimaryPortrait, findAppearanceForCharset, getCharacterAppearance, resolveEventAppearanceGraphic } from "@/project/characterAppearances";
import { EASYRPG_RTP_ASSETS, charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { CHARSET_ASSETS } from "@/assets/charsetCatalog";
import { GIANT_BOSS_CHARSET_ASSETS, findGiantBossCharsetAsset } from "@/assets/giantBossCharsets";
import {
  GIANT_AIRSHIP_CHARSET_ASSETS,
  GIANT_AIRSHIP_MAX_CHARACTER_INDEX,
  isGiantAirshipCharsetTextureKey,
} from "@/assets/giantAirshipCharsets";
import { resolveCc0IconAssetUrl } from "@/assets/cc0IconAssets";
import { interactivePropFrameIndex, interactivePropFromSpriteId } from "@/project/interactiveProps";
import { resolveNonCharsetObjectGraphic } from "./eventCompileObjectGraphic";
import { reconcileSharedFaceWithCharset as reconcileFaceWithCharset } from "@/project/sharedCharacterFaceResolver";
import { npcGraphicCatalogIsFiltered, npcGraphicExampleLabels, npcGraphicMissNote, pickNpcGraphic, queryNpcGraphics, type NpcGraphicPickOptions } from "@/assets/charsetQuery";
import { HARNESS_CHARACTER_PREFIX } from '@/project/sharedCharacters';
import { searchResources } from "@/assets/resourceSearch";
import { COMMAND_KINDS, CONDITION_KINDS } from "@/project/commandKindRegistry";
import { validateConditionShape } from "@/project/io/shapeCommandFields";
import { stripSpeakerEcho } from "@/project/dialogueSpeakerEcho";
import { readMap } from "@/project/lazyTilesetRead";
import type { Command, EventPage, EventPageCondition, EventPageGraphic, FaceGraphic, Project } from "@/project/types";
import { ToolError } from "./types";
import { validateLowLevelCommandArray } from "./commandArgs";
import { nestedCommandLists } from "@/project/authoredCommandIndex";
import type { SimplePage, SimplePageChoice } from "./types";

const PASSIVE_MOVEMENT: EventPage["movement"] = { type: "fixed", speed: 3, frequency: 3 };
// movement 를 안 준 페이지의 기본. 정지가 아니라 배회다 — AI 조수가 흔한 이름으로 NPC 를 깔았을 때
// 예전에는 전부 제자리에 얼어붙었다(2026-10-05 실측: place_npc 9개 중 7개 fixed).
// 제자리 이벤트가 필요하면 호출자가 movement:PASSIVE_MOVEMENT 를 명시한다.
const DEFAULT_NPC_MOVEMENT: EventPage["movement"] = { type: "random", speed: 2, frequency: 3 };
const CONDITION_KIND_SET: ReadonlySet<string> = new Set(CONDITION_KINDS);
const SIMPLE_PAGE_EXAMPLE = `{"pages":[{"lines":["안녕하세요"],"conditions":[],"commands":[{"kind":"text","body":"안녕하세요"}]}]}`;

/**
 * 모델이 반복해서 내는 커맨드 kind 오표기 → 정규 이름.
 *
 * 2026-08-28 실측: place_npc 가 `kind:"dialogue"` 로 한 번 튕기고 재시도해서야 통과했다.
 * 의미가 1:1 로 대응하는 표기만 넣는다 — 애매한 이름은 그대로 오류를 내야 모델이 스키마를 다시 본다.
 */
const COMMAND_KIND_ALIASES: Readonly<Record<string, string>> = {
  dialogue: "text",
  message: "text",
  say: "text",
  showtext: "text",
  showmessage: "text",
  choice: "choices",
  conditionalbranch: "fork",
  teleport: "transfer",
  transferplayer: "transfer",
  // RPG Maker MV 명령 이름(2026-11-01 cheap r11 flash: controlSelfSwitch 로 단서 쓰기가 두 번 거절돼 멈췄다).
  controlselfswitch: "setSelfSwitch",
  controlswitch: "setSwitch",
  controlswitches: "setSwitch",
  controlvariable: "setVariable",
  controlvariables: "setVariable",
  showchoices: "choices",
};

const COMMAND_KIND_SET: ReadonlySet<string> = new Set(COMMAND_KINDS);
/** 대소문자·구분자만 다른 표기를 정규 이름으로 되돌리는 색인(`change_gold` → `changeGold`). */
const COMMAND_KIND_BY_NORMALIZED: ReadonlyMap<string, string> = new Map(
  COMMAND_KINDS.map((kind) => [kind.toLowerCase(), kind]),
);

/** 정규 이름이면 그대로, 알려진 오표기면 정규 이름으로, 그 외에는 null. */
export function resolveCommandKind(raw: string): string | null {
  if (COMMAND_KIND_SET.has(raw)) return raw;
  // 구분자 제거 + 소문자화로 snake_case/kebab-case/PascalCase 를 한 번에 흡수한다.
  const normalized = raw.replace(/[\s_-]/gu, "").toLowerCase();
  return COMMAND_KIND_BY_NORMALIZED.get(normalized) ?? COMMAND_KIND_ALIASES[normalized] ?? null;
}

type EventCompileOptions = {
  readonly movement?: EventPage["movement"];
  readonly priority?: EventPage["priority"];
  readonly warnings?: string[];
  readonly path?: string;
  /** 대화 시 표시할 페이스. 생략 시 graphic charset에서 자동 매핑. */
  readonly face?: FaceGraphic | null;
  /** false면 changeFace를 넣지 않음. 기본 true도 매핑된 얼굴만 삽입한다. */
  readonly injectFace?: boolean;
  /** 프로젝트 컨텍스트(스토어·char-gen-v2 외형 레코드 자동 초상 매핑용). 생략 시 runTool 스코프 프로젝트 사용. */
  readonly project?: Pick<Project, "database" | "assets">;
};

type RecordValue = Record<string, unknown>;

export type GraphicSpec =
  | { readonly selectionId: string; readonly query?: string }
  | { readonly query: string }
  | { readonly textureKey: string; readonly characterIndex?: number }
  | { readonly transparent: true };

type CharsetGraphicSelection = {
  readonly textureKey: string;
  readonly characterIndex: number;
};

const CHARSET_SEARCH_ID_PATTERN = /^charset:(.+):(\d+)$/;
const KNOWN_CHARSET_TEXTURE_KEYS = [
  ...new Set([
    ...EASYRPG_RTP_ASSETS.flatMap((asset) => (asset.category === "charset" && "textureKey" in asset ? [asset.textureKey] : [])),
    // 번들 차셋 전부(스칼록시·농장 동물 포함). 빠지면 대응표에 행이 있는 닭·소를 place_npc 가 해석하지 못해 거절했다(2026-09-28).
    ...CHARSET_ASSETS.map((asset) => asset.textureKey),
    ...GIANT_BOSS_CHARSET_ASSETS.map((asset) => asset.textureKey),
    ...GIANT_AIRSHIP_CHARSET_ASSETS.map((asset) => asset.textureKey),
    ...searchResources("charset", "*").flatMap((result) => {
      const parsed = parseCharsetSearchId(result.id);
      return parsed ? [parsed.textureKey] : [];
    }),
  ]),
];

function parseCharsetSearchId(input: string): CharsetGraphicSelection | null {
  const match = CHARSET_SEARCH_ID_PATTERN.exec(input.trim());
  if (!match) return null;
  const textureKey = match[1];
  const indexText = match[2];
  if (textureKey === undefined || indexText === undefined) return null;
  const characterIndex = Number(indexText);
  if (!Number.isInteger(characterIndex)) return null;
  return { textureKey, characterIndex };
}

function charsetKeyShape(key: string): string {
  return key.toLowerCase().replace(/[^a-z0-9]/g, "").replace(/^tex/, "");
}

/** textureKey 자리에 시트 키가 아닌 라벨이 왔을 때 검색이 가리키는 시트와 칸. 시트 키면 null. */
function searchedCharsetSelection(input: string): CharsetGraphicSelection | null {
  const trimmed = input.trim();
  if (!trimmed || KNOWN_CHARSET_TEXTURE_KEYS.some((key) => key.toLowerCase() === trimmed.toLowerCase())) return null;
  const shape = charsetKeyShape(trimmed);
  if (shape && KNOWN_CHARSET_TEXTURE_KEYS.some((key) => charsetKeyShape(key) === shape)) return null;
  const top = searchResources("charset", trimmed)[0];
  return top ? parseCharsetSearchId(top.id) : null;
}

function resolveCharsetTextureKeyCandidate(input: string): string | null {
  const trimmed = input.trim();
  const exact = KNOWN_CHARSET_TEXTURE_KEYS.find((textureKey) => textureKey === trimmed);
  if (exact) return exact;
  const lower = trimmed.toLowerCase();
  const folded = KNOWN_CHARSET_TEXTURE_KEYS.find((textureKey) => textureKey.toLowerCase() === lower);
  if (folded) return folded;
  const modernShort = /^modern([123])$/iu.exec(trimmed);
  if (modernShort) return `tex_oprn_charset_modern${modernShort[1]}`;
  const shape = charsetKeyShape(trimmed);
  const shaped = KNOWN_CHARSET_TEXTURE_KEYS.filter((textureKey) => charsetKeyShape(textureKey) === shape);
  if (shape && shaped.length === 1) return shaped[0]!;
  if (/modern/iu.test(trimmed)) return null;
  const top = searchResources("charset", trimmed)[0];
  if (!top) return null;
  const key = parseCharsetSearchId(top.id)?.textureKey ?? null;
  if (key && npcGraphicCatalogIsFiltered() && /^tex_easyrpg_charset_/iu.test(key)) return null;
  return key;
}

function charsetTextureKeyCandidates(input: string): readonly string[] {
  const matches = searchResources("charset", input)
    .map((result) => parseCharsetSearchId(result.id)?.textureKey)
    .filter((textureKey) => textureKey !== undefined);
  const candidates = matches.length > 0 ? matches : KNOWN_CHARSET_TEXTURE_KEYS;
  return [...new Set(candidates)].slice(0, 5);
}

export function resolveCharsetTextureKey(input: string): string {
  const parsed = parseCharsetSearchId(input);
  const resolved = resolveCharsetTextureKeyCandidate(parsed?.textureKey ?? input);
  if (resolved) return resolved;
  const candidates = charsetTextureKeyCandidates(input).join(", ");
  throw new ToolError(
    `charset 그래픽 textureKey를 해석하지 못했습니다: "${input}". 후보 textureKey: ${candidates}. list_resources(kind:"charset")를 호출하거나 graphic을 {query}로 지정하세요.`,
    { code: "graphic-not-found" }
  );
}

function resolveCharsetGraphicSelection(textureKey: string, characterIndex: number | undefined): CharsetGraphicSelection {
  // textureKey 자리에 「보물상자」 같은 라벨을 넣으면 검색이 칸까지 찾는다. 시트만 받고 칸을 0 으로 두면
  // 보물상자가 나무 문(object1#0)이 됐다(2026-09-27 전수 조사). 검색 결과의 칸을 함께 쓴다.
  const parsed = parseCharsetSearchId(textureKey) ?? searchedCharsetSelection(textureKey);
  const resolvedTextureKey = resolveCharsetTextureKey(textureKey);
  const rawIndex = parsed && (characterIndex === undefined || characterIndex === 0) ? parsed.characterIndex : characterIndex ?? 0;
  const resolvedCharacterIndex = isGiantAirshipCharsetTextureKey(resolvedTextureKey)
    ? Math.min(GIANT_AIRSHIP_MAX_CHARACTER_INDEX, Math.max(0, Math.trunc(rawIndex)))
    : rawIndex;
  return { textureKey: resolvedTextureKey, characterIndex: resolvedCharacterIndex };
}

// textureKey + characterIndex → 아래방향 1프레임 그래픽.
// 프로젝트에 업로드·스토어·char-gen-v2 로 등록된 charset 에셋이면 KNOWN_CHARSET_TEXTURE_KEYS 를 거치지 않고 uploaded 로 바로 해석한다.
export function charsetGraphic(
  textureKey: string,
  characterIndex: number | undefined = 0,
  project?: Pick<Project, "assets" | "charsetLabels">,
): EventPageGraphic {
  const proj = project ?? scopedGraphicResolveProject;
  const parsed = parseCharsetSearchId(textureKey);
  const rawKey = (parsed?.textureKey ?? textureKey).trim();
  const idx = parsed && (characterIndex === undefined || characterIndex === 0) ? parsed.characterIndex : characterIndex ?? 0;
  const isUploaded = Boolean(
    proj?.assets?.uploaded?.[rawKey]?.kind === "charset"
    || proj?.charsetLabels?.some((label) => label.spriteType === "uploaded" && label.textureKey === rawKey),
  );
  if (isUploaded) {
    return {
      sprite: { type: "uploaded", id: rawKey },
      direction: "down",
      pattern: charsetFrameIndex({ characterIndex: idx, direction: "down", pattern: 1 }),
    };
  }
  const graphic = resolveCharsetGraphicSelection(textureKey, characterIndex);
  return {
    sprite: { type: graphic.textureKey.startsWith(HARNESS_CHARACTER_PREFIX) ? "uploaded" : "bundled", id: graphic.textureKey },
    direction: "down",
    pattern: charsetFrameIndex({ characterIndex: graphic.characterIndex, direction: "down", pattern: 1 }),
  };
}

/**
 * 수정·보석 그림. 걷기 칩 시트에는 수정이 없다 — 물건 2 의 6번은 회색 바위다(2026-11-07 원본 화소 재대조,
 * 「ai 조수가 자꾸 이거 왜 보석이라 판단하는거임」). 번들 CC0 아이콘(모든 프로젝트에 있다)의 진짜 수정 그림을 쓴다.
 * 런타임은 아이콘을 한 칸(16px)에 맞춰 그린다(eventSpriteResources fitSize).
 */
export const CRYSTAL_ICON_ID = "cc0-jetrel-crystal";
export function crystalGraphic(): EventPageGraphic {
  return { sprite: { type: "bundled", id: CRYSTAL_ICON_ID } };
}

// query 문자열을 별칭/자유 질의 매처로 해석해 charset 그래픽을 만든다.
export type GraphicQueryResolveOptions = NpcGraphicPickOptions & {
  /** 프로젝트 커스텀 상호작용 프롭(`iprop:<id>`) 조회용 컨텍스트. 생략 시 runTool 스코프 프로젝트로 폴백. */
  readonly project?: Project;
};

let scopedGraphicResolveProject: Project | undefined;

/** 동기 도구 실행 구간 동안 resolveGraphic 이 프로젝트 커스텀 프롭을 조회할 대상 프로젝트를 묶는다(store 싱글톤 비의존). */
export function withGraphicResolveProject<T>(project: Project | undefined, run: () => T): T {
  const previous = scopedGraphicResolveProject;
  scopedGraphicResolveProject = project;
  try {
    return run();
  } finally {
    scopedGraphicResolveProject = previous;
  }
}

export function resolveGraphicQuery(query: string, pick?: GraphicQueryResolveOptions): EventPageGraphic {
  // 못 찾으면 거절한다. 2026-09-18 부터 주민 그림으로 대체하고 경고만 남겼는데, 조수는 경고를 읽지 않아
  // 「가시덫」「경비병」「제단」이 전부 마을 사람으로 저장됐다(2026-09-27 전수 조사). 거절 문구에 후보를 준다.
  const entry = pickNpcGraphic(query, pick ?? {});
  if (!entry) {
    const examples = npcGraphicExampleLabels(12).join(", ");
    throw new ToolError(
      `그래픽 검색어에 맞는 charset 을 찾지 못했습니다: "${query}".${npcGraphicMissNote(query, pick?.overrides)} 다른 그림으로 대체하지 않습니다. ` +
        `사람이면 list_npc_graphics 로 고르고, 물건이면 그 칸에 place_props·paint_tiles 로 물건 타일을 깔고 graphic:{transparent:true} 를 주세요. ` +
        `charset 라벨 예시: ${examples}.` +
        // 필터는 장르 잠금(몬스터 수집·현대 연애)일 수도, 사람 칩 잠금(처음 놓은 사람 칩의 계열)일 수도 있다 — 현대 거리에서 「몬스터 수집 칩만」이라고 적어
        // 모델이 헷갈렸다(2026-10-31 asst-parity 마왕 편의점 opus 후: 사람 칩 잠금 RTP 에서 「여학생」 0개).
        (npcGraphicCatalogIsFiltered() ? " 이 프로젝트는 캐릭터 칩 잠금(장르 잠금 또는 처음 놓은 사람 칩 계열로 정해진 사람 칩 잠금)이 걸려 허용 계열 칩만 검색한다 — list_npc_graphics 로 허용 칩 안에서 고르거나, 「villager」 같은 일반 말로 다시 부른다." : ""),
      { code: "graphic-not-found" }
    );
  }
  if (entry.spriteType === "uploaded") {
    return {
      sprite: { type: "uploaded", id: entry.textureKey },
      direction: "down",
      pattern: charsetFrameIndex({ characterIndex: entry.characterIndex, direction: "down", pattern: 1 }),
    };
  }
  return charsetGraphic(entry.textureKey, entry.characterIndex, pick?.project);
}

/**
 * 모델이 graphic 의 모든 칸을 빈 값으로 채워 보내는 일을 걷어 낸다: 빈 문자열·null 칸, transparent:false, 시트가 없는 characterIndex.
 * GPT 계열은 선택 칸을 다 채운다 — `{selectionId:"", query:"wolf", textureKey:"", characterIndex:0, transparent:false}` 가 와서
 * `"transparent" in spec` 이 참이 되어 그 필드 적이 투명 이벤트로 저장됐다(2026-10-31 asst-parity 숲 추격 terra: 들개 무리가 안 보였다).
 */
export function compactGraphicSpec(spec: unknown): GraphicSpec | undefined {
  if (!spec || typeof spec !== "object" || Array.isArray(spec)) return spec as GraphicSpec | undefined;
  const out: Record<string, unknown> = {};
  for (const [key, value] of Object.entries(spec as Record<string, unknown>)) {
    if (value === null || value === undefined || (typeof value === "string" && !value.trim())) continue;
    if (key === "transparent" && value !== true) continue;
    out[key] = value;
  }
  if (!["selectionId", "textureKey", "resourceId", "spriteId", "id", "sprite"].some((key) => key in out)) delete out.characterIndex;
  return out as GraphicSpec;
}

/** 빈 칸을 걷어 낸 뒤 아무 지정도 남지 않으면 undefined — 「graphic 생략」과 같게 다룬다. */
export function graphicSpecArg(spec: unknown): GraphicSpec | undefined {
  const compact = compactGraphicSpec(spec);
  return compact && typeof compact === "object" && Object.keys(compact).length > 0 ? compact : undefined;
}

// GraphicSpec을 EventPageGraphic으로 변환.
export function resolveGraphic(spec0: GraphicSpec | undefined, pick?: GraphicQueryResolveOptions): EventPageGraphic {
  if (!spec0) return { transparent: true };
  // transparent 는 값이 true 일 때만 투명이다(compactGraphicSpec 이 transparent:false 를 걷어 낸다). 이벤트 페이지 graphic 을 그대로 베껴 온
  // {sprite, pattern, transparent:false} 가 키만 보고 투명이 되어 용의자·지목 NPC 가 보이지 않던 결함(해원 2026-10-31: author_mystery_case 용의자 셋이 모두 투명).
  const spec = compactGraphicSpec(spec0)!;
  // 빈 칸뿐인 지정은 예전처럼 「그림 없음」(생략과 같다) — 도구마다 생략 기본값이 다르므로 그 판단은 graphicSpecArg 를 쓰는 호출자가 한다.
  if ("transparent" in spec || Object.keys(spec).length === 0) return { transparent: true };
  const looseSpec = spec as unknown as Record<string, unknown>;
  const activeProject = pick?.project ?? scopedGraphicResolveProject;
  if (typeof looseSpec.appearanceId === "string" && looseSpec.appearanceId.trim() && activeProject) {
    const appearanceId = looseSpec.appearanceId.trim();
    if (getCharacterAppearance(activeProject, appearanceId)?.charset) {
      const dir = looseSpec.direction;
      const direction = dir === "up" || dir === "down" || dir === "left" || dir === "right" ? dir : "down";
      return resolveEventAppearanceGraphic(activeProject, { appearanceId, direction });
    }
  }
  if ('selectionId' in spec) {
    const selected = parseCharsetSearchId(spec.selectionId);
    if (!selected || selected.characterIndex < 0 || selected.characterIndex > 7) throw new ToolError('selectionId는 칩 검색 결과의 charset:<시트>:<칸>이어야 합니다.', { code: 'graphic-not-found' });
    if (spec.query && !queryNpcGraphics(spec.query, 100, pick?.overrides).some(match => match.entry.textureKey === selected.textureKey && match.entry.characterIndex === selected.characterIndex)) {
      throw new ToolError(`selectionId ${spec.selectionId}는 요청한 외형 '${spec.query}'의 후보가 아닙니다. 같은 검색 결과의 selectionId를 쓰세요.`, { code: 'graphic-selection-mismatch' });
    }
    return charsetGraphic(selected.textureKey, selected.characterIndex, activeProject);
  }
  if ("query" in spec) return resolveGraphicQuery(spec.query, pick);
  // 모델이 textureKey 대신 resourceId·spriteId 로 적는 일이 잦다(같은 칩 id). 별칭으로 받고, 문자열이 아니면 도구 예외 대신 인자 오류로 알린다(2026-10-16 잠금 누수 감사 #12: `input.trim` TypeError).
  const loose = looseSpec;
  // 이벤트 페이지 graphic 모양({sprite:{id}, pattern}) — 다른 이벤트의 외형을 베껴 온 경우. 칩 칸은 pattern 에서 읽는다.
  const sprite = loose.sprite && typeof loose.sprite === "object" ? (loose.sprite as Record<string, unknown>) : undefined;
  const textureKey = [loose.textureKey, loose.resourceId, loose.spriteId, loose.id, sprite?.id].find((value): value is string => typeof value === "string" && value.trim().length > 0);
  // 번들 CC0 아이콘(수정·보석 등)은 한 장 그림이다 — 칩 시트로 해석하지 않고 그대로 쓴다.
  if (textureKey !== undefined && resolveCc0IconAssetUrl(textureKey.trim())) return { sprite: { type: "bundled", id: textureKey.trim() } };
  // 멀티프레임 상호작용 오브젝트 정식 이벤트 그래픽(`iprop:<id>`).
  if (textureKey !== undefined) {
    const trimmedKey = textureKey.trim();
    const interactiveProp = interactivePropFromSpriteId(trimmedKey, activeProject);
    if (interactiveProp) {
      return {
        sprite: { type: "bundled", id: trimmedKey },
        pattern: interactivePropFrameIndex(interactiveProp, typeof loose.pattern === "number" || typeof loose.pattern === "string" ? loose.pattern : undefined),
      };
    }
    const objectGraphic = resolveNonCharsetObjectGraphic(trimmedKey, loose, activeProject);
    if (objectGraphic) return objectGraphic;
  }
  if (textureKey === undefined) {
    throw new ToolError(
      `graphic 은 {query:"…"} 또는 {textureKey:"<시트>", characterIndex:0~7} 이어야 합니다 — 받은 모양: ${JSON.stringify(spec).slice(0, 120)}. 칩 id 는 textureKey 칸에 문자열로 적고, 그림을 고르려면 list_npc_graphics 로 허용 칩을 보세요.`,
      { code: "invalid-args" },
    );
  }
  const fromPattern = sprite && typeof loose.pattern === "number" ? decodeCharsetFrameIndex(loose.pattern).characterIndex : undefined;
  const index = typeof loose.characterIndex === "number" ? loose.characterIndex : fromPattern;
  const graphic = charsetGraphic(textureKey, index, activeProject);
  const direction = loose.direction;
  return sprite && (direction === "up" || direction === "down" || direction === "left" || direction === "right")
    ? { ...graphic, direction, pattern: charsetFrameIndex({ characterIndex: decodeCharsetFrameIndex(graphic.pattern ?? 0).characterIndex, direction, pattern: 1 }) }
    : graphic;
}

/** 맵 이벤트에 이미 쓰인 charset 슬롯 키 집합. */
export function usedCharsetGraphicKeysOnMap(map: {
  readonly events: readonly { readonly pages?: readonly { readonly graphic?: EventPageGraphic }[] }[];
}): Set<string> {
  const used = new Set<string>();
  for (const event of map.events) {
    for (const page of event.pages ?? []) {
      const g = page.graphic;
      const spriteId = g?.sprite?.id;
      if (!spriteId || g?.transparent) continue;
      const pattern = typeof g.pattern === "number" ? g.pattern : 0;
      const characterIndex = decodeCharsetFrameIndex(pattern).characterIndex;
      used.add(`${spriteId}#${characterIndex}`);
    }
  }
  return used;
}

/**
 * 프로젝트 전체 맵에서 이미 쓰인 걷기 칩 키(시트+인물 번호) — 같은 이름의 이벤트(`exceptName`, 같은 사람이 다른 맵에 다시 선 것)는 뺀다.
 * 허용 칩이 적은 장르 잠금(현대 연애 24칸 · 몬스터 수집 10칸) 아래에서 맵이 달라도 서로 다른 인물이 같은 얼굴이 되지 않게 고르는 데 쓴다.
 */
export function usedCharsetGraphicKeysOnProject(project: {
  readonly maps: Readonly<Record<string, { readonly events: readonly { readonly name?: string; readonly pages?: readonly { readonly graphic?: EventPageGraphic }[] }[] }>>;
  readonly database?: { readonly actors?: readonly { readonly characterResourceId?: string; readonly characterIndex?: number }[] };
}, exceptName?: string): Set<string> {
  const used = new Set<string>();
  const hero = project.database?.actors?.[0];
  if (hero?.characterResourceId) {
    const idx = hero.characterIndex ?? 0;
    used.add(`${hero.characterResourceId}#${idx}`);
    used.add(`${hero.characterResourceId.replace(/^oprn-charset-/u, "tex_oprn_charset_")}#${idx}`);
  }
  const except = exceptName?.trim();
  for (const id of Object.keys(project.maps)) {
    const map = readMap(project.maps, id);
    if (!map) continue;
    for (const key of usedCharsetGraphicKeysOnMap({ events: map.events.filter((event) => !except || event.name?.trim() !== except) })) used.add(key);
  }
  return used;
}

/** 이 맵에서 같은 걷기 칩(시트+인물 번호)을 첫 페이지 그림으로 쓰는 이벤트 수. */
export function usedCharsetGraphicKeysOnMapCount(map: {
  readonly events: readonly { readonly pages?: readonly { readonly graphic?: EventPageGraphic }[] }[];
}, graphic: EventPageGraphic): number {
  const id = graphic.sprite?.id;
  if (!id) return 0;
  const index = decodeCharsetFrameIndex(typeof graphic.pattern === "number" ? graphic.pattern : 0).characterIndex;
  let count = 0;
  for (const event of map.events) {
    const g = event.pages?.[0]?.graphic;
    if (!g || g.transparent || g.sprite?.id !== id) continue;
    if (decodeCharsetFrameIndex(typeof g.pattern === "number" ? g.pattern : 0).characterIndex === index) count += 1;
  }
  return count;
}

/**
 * 대사 속 맨 좌표 괄호 「(40,13)」 를 걷는다 — 도구 결과의 좌표(문·접근칸·엘리베이터)를 조수가 그대로 대사에 옮겨
 * 「북쪽 가운데 엘리베이터(8,4)를 타시면 됩니다」 처럼 플레이어에게 엔진 좌표가 보였다(2026-10-17 r4-rom-d).
 */
export function stripRawCoordinates(body: string): string {
  const cleaned = body.replace(/[ \t]*[(（]\s*\d{1,3}\s*,\s*\d{1,3}\s*[)）]/gu, "");
  return cleaned.trim() ? cleaned : body;
}

// 대사 한 줄을 text 커맨드로.
function textCommand(speaker: string | undefined, body: string): Command {
  const cleaned = stripRawCoordinates(stripSpeakerEcho(body, speaker));
  return speaker ? { kind: "text", speaker, body: cleaned } : { kind: "text", body: cleaned };
}

// SimplePage의 대사 소스 — lines 외에 LLM이 자주 쓰는 별칭(showText/messages/text)도 수용한다.
function pageLines(page: SimplePage): readonly string[] {
  if (page.lines && page.lines.length > 0) return page.lines;
  if (page.showText && page.showText.length > 0) return page.showText;
  if (page.messages && page.messages.length > 0) return page.messages;
  if (typeof page.text === "string" && page.text.length > 0) return [page.text];
  return [];
}

function isRecord(value: unknown): value is RecordValue {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function describeValue(value: unknown): string {
  if (value === undefined) return "undefined";
  if (value === null) return "null";
  if (Array.isArray(value)) return `array(length:${value.length})`;
  switch (typeof value) {
    case "object": {
      const keys = Object.keys(value as RecordValue).slice(0, 4);
      return keys.length > 0 ? `object(keys:${keys.join(",")})` : "object";
    }
    case "string": {
      const compact = value.length > 40 ? `${value.slice(0, 40)}…` : value;
      return `string(${JSON.stringify(compact)})`;
    }
    case "number":
      return Number.isFinite(value) ? `number(${value})` : "number(non-finite)";
    case "boolean":
      return `boolean(${value})`;
    case "bigint":
      return "bigint";
    case "function":
      return "function";
    case "symbol":
      return "symbol";
    case "undefined":
      return "undefined";
  }
  return "unknown";
}

function simplePageFieldError(path: string, expected: string, actual: unknown): ToolError {
  const conditionHint = path.includes(".conditions") ? ' 페이지 조건 예: {kind:"selfSwitch",key:"A",value:true} 또는 {kind:"switch",switchId:"조회한 ID",value:true}. 첫 페이지 conditions:[], 다음 페이지에 위 조건을 사용하세요.' : "";
  return new ToolError(
    `SimplePage 인자 오류: 필드: ${path}; 기대 타입: ${expected}; 실제 타입: ${describeValue(actual)}; 최소 예시: ${SIMPLE_PAGE_EXAMPLE}${conditionHint}`,
    { code: "invalid-args" }
  );
}

function simplePageShapeError(path: string, expected: string, actual: unknown, detail: string): ToolError {
  return new ToolError(
    `SimplePage 인자 오류: 필드: ${path}; 기대 타입: ${expected}; 실제 타입: ${describeValue(actual)}; 세부: ${detail}; 최소 예시: ${SIMPLE_PAGE_EXAMPLE}`,
    { code: "invalid-args" }
  );
}

function normalizeObjectList(
  raw: unknown,
  path: string,
  expected: string,
  singleObjectWarning: string,
  nullWarning: string,
  warnings: string[] | undefined
): unknown[] {
  if (raw === undefined) return [];
  if (raw === null) {
    warnings?.push(nullWarning);
    return [];
  }
  if (Array.isArray(raw)) return raw;
  if (isRecord(raw)) {
    warnings?.push(singleObjectWarning);
    return [raw];
  }
  throw simplePageFieldError(path, expected, raw);
}

function recoverCommandKind(command: RecordValue, path: string, warnings: string[] | undefined): string | null {
  const commandAlias = command.command;
  if (typeof commandAlias === "string") {
    delete command.command;
    warnings?.push(`SimplePage 정규화: ${path}.command 문자열을 kind로 사용했습니다.`);
    return commandAlias;
  }

  const kind = command.kind;
  if (!isRecord(kind)) return null;
  if (typeof kind.command === "string") {
    warnings?.push(`SimplePage 정규화: ${path}.kind.command 문자열을 kind로 사용했습니다.`);
    return kind.command;
  }
  if (typeof kind.kind === "string") {
    warnings?.push(`SimplePage 정규화: ${path}.kind.kind 문자열을 kind로 사용했습니다.`);
    return kind.kind;
  }
  return null;
}

function normalizeCommand(raw: unknown, path: string, warnings: string[] | undefined): Command {
  if (!isRecord(raw)) throw simplePageFieldError(path, "Command object", raw);
  const command: RecordValue = { ...raw };
  const rawKind = command.kind;
  const requestedKind = typeof rawKind === "string" ? rawKind : recoverCommandKind(command, path, warnings);
  if (!requestedKind) {
    const error = simplePageFieldError(`${path}.kind`, "string", rawKind);
    // The audited 101 ID is not a catalog alias. Reject it and suggest native text,
    // only when the entire payload unambiguously describes the supplied lines.
    const fields = command.fields;
    if (Object.keys(command).every(key => key === "commandId" || key === "fields")
      && (command.commandId === "m2-001-show-text" || command.commandId === "m2-101-show-text")
      && isRecord(fields) && Object.keys(fields).length === 1
      && Array.isArray(fields.lines) && fields.lines.length > 0 && fields.lines.every(line => typeof line === "string")) {
      const example = { kind: "text", body: fields.lines.join("\n") } satisfies Command;
      throw new ToolError(`${error.message}\nrepair: ${JSON.stringify({ path, example })}`, { code: error.code });
    }
    throw error;
  }
  const kind = resolveCommandKind(requestedKind);
  if (!kind) {
    const error = simplePageFieldError(`${path}.kind`, "known command kind string", requestedKind);
    // 교정 예시일 뿐 alias가 아니다: 조건 item을 실행 명령으로 자동 변환하지 않는다.
    if (requestedKind === "item" || requestedKind === "changeItems" || requestedKind === "gainItem") {
      const example = {
        kind: "changeItem",
        itemId: typeof command.itemId === "string" ? command.itemId : "ITEM_ID_FROM_get_database_records",
        op: "+=",
        amount: typeof command.amount === "number" && Number.isFinite(command.amount) ? command.amount : 1,
      } satisfies Command;
      throw new ToolError(
        `${error.message}\nrepair: ${JSON.stringify({ path, example })}\nitemId는 get_database_records로 조회한 실제 ID를 사용하세요.`,
        { code: error.code },
      );
    }
    throw error;
  }
  if (kind !== requestedKind) {
    warnings?.push(`SimplePage 정규화: ${path}.kind "${requestedKind}" 를 "${kind}" 로 해석했습니다.`);
  }
  command.kind = kind;
  const aliasFix = canonicalizeCommandFieldAlias(command);
  if (aliasFix) warnings?.push(`SimplePage 정규화: ${path}: ${aliasFix}`);
  if (kind === "text" && command.body === undefined && typeof command.text === "string") {
    command.body = command.text;
    delete command.text;
    warnings?.push(`SimplePage 정규화: ${path}.text를 text.body로 변환했습니다.`);
  }
  if (kind === "text" && command.body === undefined && Array.isArray(command.lines) && command.lines.every(line => typeof line === "string")) {
    command.body = command.lines.join("\n");
    delete command.lines;
    warnings?.push(`SimplePage 정규화: ${path}.lines를 text.body로 변환했습니다.`);
  }
  if (kind === "text" && typeof command.body === "string" && typeof command.speaker === "string") {
    command.body = stripSpeakerEcho(command.body, command.speaker);
  }
  if (kind === "text" && typeof command.body === "string") {
    const bare = stripRawCoordinates(command.body);
    if (bare !== command.body) {
      command.body = bare;
      warnings?.push(`SimplePage 정규화: ${path}.body 의 좌표 괄호 (x,y) 를 지웠습니다 — 대사에는 장소 이름(「북쪽 엘리베이터」)을 씁니다.`);
    }
  }
  if (kind === "setSelfSwitch" && typeof command.key !== "string" && typeof command.id === "string") {
    command.key = command.id;
    delete command.id;
    warnings?.push(`SimplePage 정규화: ${path}.id를 setSelfSwitch.key로 사용했습니다.`);
  }
  if (kind === "setSwitch" && typeof command.switchId !== "string" && typeof command.id === "string") {
    command.switchId = command.id;
    delete command.id;
    warnings?.push(`SimplePage 정규화: ${path}.id를 setSwitch.switchId로 사용했습니다.`);
  }
  if ((kind === "setSelfSwitch" || kind === "setSwitch") && (command.value === "true" || command.value === "false")) {
    command.value = command.value === "true";
    warnings?.push(`SimplePage 정규화: ${path}.value 문자열을 boolean으로 변환했습니다.`);
  }
  if (
    (kind === "changeGold" || kind === "changeItem" || kind === "changeExp" || kind === "changeLevel"
      || kind === "changeActorHp" || kind === "changeActorMp" || kind === "changeLifeSkillExp")
    && typeof command.op !== "string"
  ) {
    command.op = "+=";
    warnings?.push(`SimplePage 정규화: ${path}.op 가 없어 += 로 채웠습니다.`);
  }
  if (kind === "setVariable" && typeof command.op !== "string") {
    command.op = "=";
    warnings?.push(`SimplePage 정규화: ${path}.op 가 없어 = 로 채웠습니다.`);
  }
  if (kind === "changeFace") {
    if (typeof command.resourceId === "string" && command.resourceId.trim() && typeof command.appearanceId === "string" && typeof command.expression !== "string") {
      const shadowed = command.appearanceId;
      delete command.appearanceId;
      warnings?.push(`SimplePage 정규화: ${path} 에 명시 resourceId("${command.resourceId.trim()}")가 있어 충돌하는 appearanceId("${shadowed}")를 제거했습니다.`);
    }
    if (command.flipHorizontally === undefined) {
      command.flipHorizontally = false;
    }
  }
  return command as Command;
}

function normalizeCommands(raw: unknown, path: string, warnings: string[] | undefined): Command[] {
  const values = normalizeObjectList(
    raw,
    path,
    "array<Command> 또는 Command object",
    `SimplePage 정규화: ${path} 단수 객체를 배열로 감쌌습니다.`,
    `SimplePage 정규화: ${path} null을 빈 배열로 처리했습니다.`,
    warnings
  );
  const out: Command[] = [];
  values.forEach((value, index) => {
    const cmd = normalizeCommand(value, `${path}[${index}]`, warnings) as RecordValue;
    if (cmd.kind === "text") {
      const inlineFace = [cmd.faceResourceId, cmd.portraitResourceId, cmd.face]
        .find((v): v is string => typeof v === "string" && v.trim().length > 0)?.trim();
      if (inlineFace) {
        out.push({ kind: "changeFace", resourceId: inlineFace, position: "left", flipHorizontally: false } as Command);
      }
      for (const stray of ["faceResourceId", "portraitResourceId", "face", "portraitMode", "actorId"]) {
        if (stray in cmd) delete cmd[stray];
      }
    }
    out.push(cmd as Command);
  });
  return out;
}

function normalizeCondition(raw: unknown, path: string, warnings: string[] | undefined): EventPageCondition {
  if (!isRecord(raw)) throw simplePageFieldError(path, "EventPageCondition object", raw);
  const condition: RecordValue = { ...raw };
  if (typeof condition.kind !== "string") throw simplePageFieldError(`${path}.kind`, "string", condition.kind);
  if (condition.kind === "var" && fixVarConditions(condition)) warnings?.push(`SimplePage 정규화: ${path} 의 {kind:"var",id} 를 {kind:"variable",variableId} 로 고쳤습니다.`);
  if (fixActorPartyConditions(condition)) warnings?.push(`SimplePage 정규화: ${path} 의 「파티에 있다」 조건을 {kind:"actor",actorId,present} 로 고쳤습니다.`);
  if (!CONDITION_KIND_SET.has(condition.kind)) {
    throw simplePageFieldError(`${path}.kind`, "known condition kind string", condition.kind);
  }
  if (condition.kind === "selfSwitch" && typeof condition.key !== "string" && typeof condition.id === "string") {
    condition.key = condition.id;
    delete condition.id;
    warnings?.push(`SimplePage 정규화: ${path}.id를 selfSwitch.key로 사용했습니다.`);
  }
  if (condition.kind === "switch" && typeof condition.switchId !== "string" && typeof condition.id === "string") {
    condition.switchId = condition.id;
    delete condition.id;
    warnings?.push(`SimplePage 정규화: ${path}.id를 switch.switchId로 사용했습니다.`);
  }
  // 2026-10-24 v2 스위트: 골드 조건에 amount 대신 value 를 주거나 숫자를 문자열로 줘서 「amount가 숫자가 아닙니다」로 거절됐다(g2-skill-teacher·g3-donation).
  if (condition.kind === "gold" && condition.amount === undefined && condition.value !== undefined) {
    condition.amount = condition.value;
    delete condition.value;
    warnings?.push(`SimplePage 정규화: ${path}.value를 gold.amount로 사용했습니다.`);
  }
  for (const key of ["amount", "value", "seconds"] as const) {
    const v = condition[key];
    if (typeof v === "string" && /^\s*-?\d+(\.\d+)?\s*$/u.test(v) && !(condition.kind === "selfSwitch" || condition.kind === "switch" || condition.kind === "stringVariable")) {
      condition[key] = Number(v);
      warnings?.push(`SimplePage 정규화: ${path}.${key} 숫자 문자열을 숫자로 바꿨습니다.`);
    }
  }
  if ((condition.kind === "selfSwitch" || condition.kind === "switch") && (condition.value === "true" || condition.value === "false")) {
    condition.value = condition.value === "true";
    warnings?.push(`SimplePage 정규화: ${path}.value 문자열을 boolean으로 변환했습니다.`);
  }
  try {
    validateConditionShape(path, condition);
  } catch (cause) {
    const detail = cause instanceof Error ? cause.message : String(cause);
    throw simplePageShapeError(path, "valid EventPageCondition object", condition, detail);
  }
  return condition as EventPageCondition;
}

function normalizeConditions(raw: unknown, path: string, warnings: string[] | undefined): EventPageCondition[] {
  const values = normalizeObjectList(
    raw,
    path,
    "array<EventPageCondition> 또는 EventPageCondition object",
    `SimplePage 정규화: ${path} 단수 객체를 배열로 감쌌습니다.`,
    `SimplePage 정규화: ${path} null을 빈 배열로 처리했습니다.`,
    warnings
  );
  return values.flatMap((value, index) => {
    if (isRecord(value) && (Object.keys(value).length === 0 || (value.kind === "none" && Object.keys(value).length === 1))) {
      warnings?.push(`SimplePage 정규화: ${path}[${index}] 빈/없음 조건을 제외했습니다.`);
      return [];
    }
    if (isRecord(value) && Object.keys(value).every(key => key === "selfSwitch" || key === "value")
      && (value.selfSwitch === "A" || value.selfSwitch === "B" || value.selfSwitch === "C" || value.selfSwitch === "D")
      && (value.value === undefined || typeof value.value === "boolean")) {
      // Same default as make_villager dialogue.when; guidance, not an acceptance alias.
      const condition = { kind: "selfSwitch", key: value.selfSwitch, value: value.value ?? true } satisfies EventPageCondition;
      const repair = Array.isArray(raw)
        ? { path: `${path}[${index}]`, example: condition }
        : { path, example: [condition] };
      const error = simplePageFieldError(`${path}[${index}].kind`, "string", value.kind);
      throw new ToolError(`${error.message}\nrepair: ${JSON.stringify(repair)}`, { code: error.code });
    }
    return [normalizeCondition(value, `${path}[${index}]`, warnings)];
  });
}

// SimplePage[] → EventPage[]. 각 페이지는 lines(대사) → choices → commands(원시) 순으로 합성한다.
export function compileSimplePages(
  idPrefix: string,
  name: string,
  pages: readonly SimplePage[],
  graphic: EventPageGraphic,
  options: EventCompileOptions = {}
): EventPage[] {
  const compiled = pages.map((page, index) =>
    compileSimplePage(
      `${idPrefix}_p${index}`,
      name,
      page,
      resolvePageGraphic(page, graphic),
      { ...options, path: `pages[${index}]` },
    )
  );
  // 죽은 페이지 판정은 여기서 하지 않는다. place_npc·make_villager 는 둘 다 뒤에서
  // assertEventShape(event, warnings) 로 끝나는데, 그쪽이 **나중에 덧붙는 페이지**
  // (friendshipUnlock·상점)까지 본다. 양쪽에서 내면 같은 결함이 두 번 보고돼 하나가 둘로 보인다.
  return compiled;
}

export function compileSimplePage(
  id: string,
  name: string,
  page: SimplePage,
  graphic: EventPageGraphic,
  options: EventCompileOptions = {}
): EventPage {
  const path = options.path ?? "page";
  const commands: Command[] = [];
  const lines = pageLines(page);
  const hasText = lines.length > 0
    || (page.choices && page.choices.length > 0)
    || (page.commands && page.commands.length > 0);
  // 명시 face 우선. 자동 얼굴은 공용 검토 자료만 사용하며 얼굴 없는 상태도 보존한다.
  const injectFace = options.injectFace !== false;
  let faceCommand: Extract<Command, { kind: "changeFace" }> | undefined;
  if (injectFace && hasText) {
    const requested = options.face !== undefined ? options.face
      : page.face !== undefined ? faceFromSimplePage(page)
      : undefined;
    if (requested === undefined && graphic.appearanceId) {
      faceCommand = {
        kind: "changeFace",
        appearanceId: graphic.appearanceId,
        resourceId: "",
        position: "left",
        flipHorizontally: false,
      };
    } else {
      const appearanceProject = options.project ?? scopedGraphicResolveProject;
      const matchedAppearance = requested === undefined && !graphic.transparent && graphic.sprite?.id && appearanceProject
        ? findAppearanceForCharset(appearanceProject, graphic.sprite.id, decodeCharsetFrameIndex(typeof graphic.pattern === "number" ? graphic.pattern : 0).characterIndex)
        : undefined;
      if (matchedAppearance && appearancePrimaryPortrait(matchedAppearance)) {
        faceCommand = {
          kind: "changeFace",
          appearanceId: matchedAppearance.id,
          resourceId: "",
          position: "left",
          flipHorizontally: false,
        };
      } else {
        const face = requested === undefined ? sharedFaceFromEventGraphic(graphic)
          : requested === null ? null
          : explicitFaceForGraphic(requested, graphic, name, options.warnings);
        if (face) {
          faceCommand = {
            kind: "changeFace",
            resourceId: face.resourceId,
            position: face.position ?? "left",
            flipHorizontally: face.flipHorizontally ?? false,
          };
        } else if (requested === undefined) {
          options.warnings?.push(
            `NPC '${name}' 공용 얼굴 매핑 없음(미검토·얼굴 없음 포함) — 얼굴을 자동 추정하지 않습니다.`,
          );
        }
      }
    }
  }
  for (const line of lines) commands.push(textCommand(name, line));
  if (page.choices && page.choices.length > 0) {
    commands.push({
      kind: "choices",
      options: page.choices.map((choice, choiceIndex) => ({
        text: choice.text,
        branch: normalizeCommands(
          simpleChoiceCommands(choice, `${path}.choices[${choiceIndex}]`, options.warnings),
          `${path}.choices[${choiceIndex}].commands`,
          options.warnings,
        ),
        ...(choice.showWhen !== undefined ? { showWhen: normalizeCondition(choice.showWhen, `${path}.choices[${choiceIndex}].showWhen`, options.warnings) } : {}),
        ...(choice.enableWhen !== undefined ? { enableWhen: normalizeCondition(choice.enableWhen, `${path}.choices[${choiceIndex}].enableWhen`, options.warnings) } : {}),
        ...(typeof choice.disabledText === "string" && choice.disabledText.trim() ? { disabledText: choice.disabledText.trim() } : {}),
      })),
      cancelBehavior: "choice2",
    });
  }
  const authored = normalizeCommands(page.commands, `${path}.commands`, options.warnings);
  // 모양은 얼굴·대사 줄을 끼우기 전에 본다 — 뒤의 이벤트 검사는 끼운 changeFace 만큼 밀린 번호(commands[2])를 말해
  // 모델이 자기가 보낸 commands[1] 을 찾지 못했다(2026-11-30 상점 NPC). 아직 컴파일 안 한 스크립트는 뒤 검사가 컴파일한 뒤 본다.
  // 갈래 안 명령의 별칭(shop.stock → itemIds 등)도 먼저 고친다 — 뒤의 이벤트 검사 경로(normalizeEventCommandArrays)가 하던 재귀 보정을
  // 이른 모양 검사가 앞질러 갈래 안 상점을 반려하지 않게. 정본 명령은 그대로다.
  canonicalizeCommandFieldAliases(authored);
  if (!hasScriptCommand(authored)) validateLowLevelCommandArray(`${path}.commands`, authored);
  commands.push(...authored);
  // 얼굴은 맨 앞 한 번이 아니라 이 인물이 말하는 줄 바로 앞에만 — 내레이션·다른 화자 줄에 이 인물 얼굴이 남지 않게 한다
  // (2026-10-29 마법학교 천문탑: 「망원경 곁에 파란 모자의 여인이…」 내레이션에 교수 흉상이 떴다). 저자가 직접 넣은 changeFace 가 있으면 그 자리를 따른다.
  const placed = faceCommand && !containsCommandKind(commands, "changeFace") ? placeSpeakerFace(commands, name, faceCommand) : commands;
  const priority = options.priority ?? "same";
  const pageName = typeof page.name === "string" && page.name.trim() ? page.name.trim() : name;
  const giantBoss = !graphic.transparent ? findGiantBossCharsetAsset(graphic.sprite?.id) : undefined;
  const compiledGraphic: EventPageGraphic = giantBoss
    ? { ...graphic, scale: graphic.scale ?? 1, scaleMode: graphic.scaleMode ?? "auto" }
    : graphic;
  return {
    id,
    name: pageName,
    conditions: normalizeConditions(page.conditions, `${path}.conditions`, options.warnings),
    graphic: compiledGraphic,
    ...(giantBoss ? { footprint: giantBoss.footprint, passRows: giantBoss.passRows } : {}),
    trigger: { kind: "action" },
    priority,
    overlapForbidden: priority === "same",
    movement: options.movement ?? DEFAULT_NPC_MOVEMENT,
    commands: placed,
  };
}

/** 아직 검사 전 명령이라 갈래 칸이 깨져 있을 수 있다(`choices.options:null`·`loop` 의 body 없음) — 그때는 없다고 보고 모양 검사가 그 칸을 짚게 둔다. */
function hasScriptCommand(commands: readonly unknown[]): boolean {
  return commands.some((command) => {
    if (!command || typeof command !== "object") return false;
    if ((command as { kind?: unknown }).kind === "script") return true;
    let branches: readonly unknown[] = [];
    try { branches = nestedCommandLists(command as Command); } catch { branches = []; }
    return branches.some((branch) => Array.isArray(branch) && hasScriptCommand(branch));
  });
}

function containsCommandKind(commands: readonly Command[], kind: Command["kind"]): boolean {
  return commands.some((command) => command.kind === kind
    || (command.kind === "choices" && (command.options.some((option) => containsCommandKind(option.branch, kind)) || containsCommandKind(command.cancelBranch ?? [], kind))));
}

function speakerFaceIdentity(face: Pick<Extract<Command, { kind: "changeFace" }>, "resourceId" | "appearanceId">): string {
  return face.appearanceId ? `appearance:${face.appearanceId}` : face.resourceId;
}

/**
 * 얼굴을 `speaker` 가 말하는 줄 바로 앞에만 둔다. 내레이션(화자 없음)·다른 화자 줄 앞에서는 얼굴을 지운다(resourceId "").
 * 바뀔 때만 넣는다. 선택지 갈래는 갈래마다 따로 따지고, 갈래 뒤 첫 줄은 다시 정한다.
 */
export function placeSpeakerFace(commands: readonly Command[], speaker: string, face: Extract<Command, { kind: "changeFace" }>, start: string | undefined = ""): Command[] {
  const out: Command[] = [];
  let current: string | undefined = start;
  const targetSpeaker = speaker.trim();
  const targetKey = speakerFaceIdentity(face);
  const { appearanceId: _omitAppearance, ...clearBase } = face;
  for (const command of commands) {
    if (command.kind === "text") {
      const want = targetSpeaker && command.speaker?.trim() === targetSpeaker ? targetKey : "";
      if (want !== current) {
        out.push(want ? { ...face } : { ...clearBase, resourceId: "" });
        current = want;
      }
      out.push(command);
    } else if (command.kind === "choices") {
      // 앞 선택지 뒤에는 걸린 얼굴을 모른다 — 모르는 채로 넘겨 갈래의 첫 줄이 다시 정하게 한다.
      const from = current;
      out.push({
        ...command,
        options: command.options.map((option) => ({ ...option, branch: placeSpeakerFace(option.branch, speaker, face, from) })),
        ...(command.cancelBranch ? { cancelBranch: placeSpeakerFace(command.cancelBranch, speaker, face, from) } : {}),
      });
      current = undefined;
    } else out.push(command);
  }
  return out;
}

/**
 * 이미 지은 NPC 쪽 하나를 고친다: 맨 앞 changeFace 하나뿐이고 이 인물(이름 = speaker)이 화자로 말하는 줄이 있으면,
 * 그 얼굴을 그 인물 줄 바로 앞에만 다시 둔다(내레이션·주인공 줄 앞에서는 지운다). 바뀌지 않으면 undefined.
 * 화자 이름 줄이 하나도 없으면 손대지 않는다 — 화자 없이 쓴 줄이 그 인물 말일 수 있다.
 */
export function relocateLeadingFace(commands: readonly Command[], speaker: string): Command[] | undefined {
  const first = commands[0];
  const targetSpeaker = speaker.trim();
  if (!targetSpeaker || first?.kind !== "changeFace" || (!first.resourceId && !first.appearanceId)) return undefined;
  const rest = commands.slice(1);
  if (containsCommandKind(rest, "changeFace")) return undefined;
  const speaks = (list: readonly Command[]): boolean => list.some((c) => (c.kind === "text" && c.speaker?.trim() === targetSpeaker)
    || (c.kind === "choices" && (c.options.some((o) => speaks(o.branch)) || speaks(c.cancelBranch ?? []))));
  if (!speaks(rest)) return undefined;
  const placed = placeSpeakerFace(rest, targetSpeaker, first);
  return JSON.stringify(placed) === JSON.stringify(commands) ? undefined : placed;
}

/**
 * SimplePage 선택지의 실행 명령. 정본 키는 `commands` 지만, 네이티브 choices 명령은 같은 자리를
 * `branch` 라고 부른다(upsert_event 예시·COMMAND_SCHEMA). 모델이 두 계약을 섞어 `branch` 로 보내면
 * 예전에는 경고 없이 버려져 선택지가 빈 분기가 됐다(2026-09-23 등대지기 재시험: 동료 합류·보스전
 * 분기 둘 다 `branch:[]`). 뜻이 하나로 정해지는 별칭만 옮기고 무엇을 옮겼는지 경고로 남긴다.
 */
const SIMPLE_CHOICE_COMMAND_ALIASES = ["branch", "then", "actions"] as const;

function simpleChoiceCommands(choice: SimplePageChoice, path: string, warnings: string[] | undefined): unknown {
  const record = choice as unknown as Record<string, unknown>;
  const aliased = SIMPLE_CHOICE_COMMAND_ALIASES.filter(key => record[key] !== undefined && record[key] !== null);
  if (aliased.length === 0) return choice.commands;
  const lists = [choice.commands, ...aliased.map(key => record[key])].filter(value => value !== undefined && value !== null);
  const flattened = lists.flatMap(value => Array.isArray(value) ? value : [value]);
  if (flattened.length > 0) {
    warnings?.push(`SimplePage 정규화: ${path}.${aliased.join("/")}를 선택지 commands로 읽었습니다(SimplePage 선택지의 정본 키는 commands).`);
  }
  return flattened;
}

function resolvePageGraphic(page: SimplePage, fallback: EventPageGraphic): EventPageGraphic {
  const spec = graphicSpecFromPage(page);
  return spec ? resolveGraphic(spec) : fallback;
}

function graphicSpecFromPage(page: SimplePage): GraphicSpec | undefined {
  const spec = page.graphic;
  if (!spec || typeof spec !== "object") return undefined;
  if (spec.transparent === true) return { transparent: true };
  if (typeof spec.query === "string" && spec.query.trim()) return { query: spec.query.trim() };
  if (typeof spec.textureKey === "string" && spec.textureKey.trim()) {
    return {
      textureKey: spec.textureKey.trim(),
      ...(typeof spec.characterIndex === "number" ? { characterIndex: spec.characterIndex } : {}),
    };
  }
  return undefined;
}

function faceFromSimplePage(page: SimplePage): FaceGraphic | null {
  return faceFromArg(page.face);
}

/** 명시 얼굴을 이 페이지의 걷기 그림과 대조한다(reconcileFaceWithCharset). 투명·업로드 그림은 그대로 둔다. */
function explicitFaceForGraphic(face: FaceGraphic, graphic: EventPageGraphic, name: string, warnings: string[] | undefined): FaceGraphic | null {
  const sprite = graphic.transparent ? undefined : graphic.sprite;
  if (!sprite || sprite.type !== "bundled" || !sprite.id) return face;
  const characterIndex = decodeCharsetFrameIndex(graphic.pattern ?? 0).characterIndex;
  const reconciled = reconcileFaceWithCharset(face.resourceId, sprite.id, characterIndex);
  if (reconciled.warning) warnings?.push(`NPC '${name}': ${reconciled.warning}`);
  return reconciled.faceResourceId === null ? null : { ...face, resourceId: reconciled.faceResourceId };
}

function faceFromArg(raw: unknown): FaceGraphic | null {
  if (!raw || typeof raw !== "object") return null;
  const rec = raw as Record<string, unknown>;
  if (typeof rec.resourceId === "string" && rec.resourceId.trim()) {
    // 얼굴은 낱장 리소스 id 한 개로 지정한다(시트 id+칸 번호 계약은 폐기).
    return {
      resourceId: rec.resourceId.trim(),
      position: rec.position === "right" ? "right" : "left",
      flipHorizontally: rec.flipHorizontally === true,
    };
  }
  if (typeof rec.textureKey === "string") {
    return sharedFaceForCharset(
      rec.textureKey,
      typeof rec.characterIndex === "number" ? rec.characterIndex : 0,
    );
  }
  return null;
}

export { PASSIVE_MOVEMENT, DEFAULT_NPC_MOVEMENT };
