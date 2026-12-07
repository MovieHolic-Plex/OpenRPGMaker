import type { CharacterAppearanceRecord, Project } from "@/project/types";
import { imageGenerationHandoffRefusedError } from "@/editor/imageGenerationNotice";
import { genId } from "@/util/id";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

export const APPEARANCE_GENERATION_TOOL = "generate_character_appearance";
export const APPEARANCE_UPSERT_TOOL = "upsert_character_appearance";

const MIN_NAME = 1;
const MAX_EXPRESSIONS = 8;

type Chip = { resourceId: string; characterIndex: number };

function stringList(value: unknown, label: string): string[] {
  if (value === undefined) return [];
  if (!Array.isArray(value) || value.some((entry) => typeof entry !== "string" || !entry.trim())) {
    throw new ToolError(`${label} 는 id 문자열 배열이어야 합니다.`, { code: "invalid-args" });
  }
  return value as string[];
}

function trimmed(value: unknown, max: number): string {
  return typeof value === "string" ? value.replace(/\s+/gu, " ").trim().slice(0, max) : "";
}

function charsetOf(args: Record<string, unknown>): Chip | undefined {
  const raw = args.charset;
  if (raw && typeof raw === "object" && !Array.isArray(raw)) {
    const resourceId = trimmed((raw as { resourceId?: unknown }).resourceId, 200);
    if (!resourceId) return undefined;
    const index = (raw as { characterIndex?: unknown }).characterIndex;
    const characterIndex = typeof index === "number" && Number.isFinite(index) ? Math.max(0, Math.min(7, Math.trunc(index))) : 0;
    return { resourceId, characterIndex };
  }
  const resourceId = trimmed(args.charsetResourceId, 200);
  if (!resourceId) return undefined;
  const index = args.characterIndex;
  const characterIndex = typeof index === "number" && Number.isFinite(index) ? Math.max(0, Math.min(7, Math.trunc(index))) : 0;
  return { resourceId, characterIndex };
}

export function parseAppearanceExpressions(value: unknown): string[] {
  if (value === undefined) return [];
  if (!Array.isArray(value) || value.some((entry) => typeof entry !== "string" || !entry.trim())) {
    throw new ToolError("expressions 는 표정 이름 문자열 배열이어야 합니다.", { code: "invalid-args" });
  }
  const seen = new Set<string>();
  const names: string[] = [];
  for (const entry of value) {
    const name = String(entry).trim().slice(0, 40);
    const key = name.toLowerCase();
    if (!name || seen.has(key)) continue;
    seen.add(key);
    names.push(name);
    if (names.length >= MAX_EXPRESSIONS) break;
  }
  return names;
}

/** 배우를 외형에 잇는다. 얼굴은 외형의 얼굴 칸을 따르고, 흉상은 배우 필드가 아니라 외형.bust 에만 있다. */
export function linkActorsToAppearance(draft: Project, appearanceId: string, actorIds: readonly string[]): number {
  const record = draft.database.characterAppearances?.find((entry) => entry.id === appearanceId);
  if (!record) throw new ToolError("외형을 찾을 수 없습니다. upsert_character_appearance 로 먼저 외형을 만드세요.", { code: "not-found" });
  let count = 0;
  for (const id of actorIds) {
    const actor = draft.database.actors.find((entry) => entry.id === id);
    if (!actor) throw new ToolError(`배우를 찾을 수 없습니다: ${id}`, { code: "actor-not-found" });
    actor.appearanceId = record.id;
    const syncedPortrait = record.face?.resourceId ?? record.bust?.resourceId;
    if (syncedPortrait) actor.faceResourceId = syncedPortrait;
    if (record.charset) {
      actor.characterResourceId = record.charset.resourceId;
      actor.characterIndex = record.charset.characterIndex;
    }
    count += 1;
  }
  return count;
}

/**
 * 걷기 칩 없이 외형 레코드를 만들거나 고른다. 그림 칸은 채우지 않는다.
 * 이미 있는 레코드의 이름·채워진 그림은 덮지 않고, 빈 설명·빈 칩 칸만 채운다.
 */
export function upsertCharacterAppearance(draft: Project, args: Record<string, unknown>): {
  readonly record: CharacterAppearanceRecord;
  readonly created: boolean;
  readonly actors: number;
} {
  const appearances = draft.database.characterAppearances ?? (draft.database.characterAppearances = []);
  const name = trimmed(args.name, 40);
  const description = trimmed(args.description, 600);
  const charset = charsetOf(args);
  const actorIds = stringList(args.actorIds, "actorIds");
  const requestedId = trimmed(args.appearanceId, 120);
  let record = requestedId ? appearances.find((entry) => entry.id === requestedId) : undefined;
  let created = false;
  if (!record) {
    if (name.length < MIN_NAME) {
      throw new ToolError("새 외형에는 name(인물 이름)이 필요합니다. 이미 있는 외형이면 appearanceId 를 주세요.", { code: "invalid-args" });
    }
    const id = requestedId && !appearances.some((entry) => entry.id === requestedId) ? requestedId : genId("appearance");
    record = { id, name, description, ...(charset ? { charset } : {}) };
    appearances.push(record);
    created = true;
  } else {
    if (name && !record.name.trim()) record.name = name;
    if (description && !record.description.trim()) record.description = description;
    if (charset && !record.charset) record.charset = charset;
  }
  const actors = linkActorsToAppearance(draft, record.id, actorIds);
  return { record, created, actors };
}

export function prepareAppearanceGeneration(project: Project, args: Record<string, unknown>): {
  readonly record: CharacterAppearanceRecord;
  readonly slot: "face" | "bust";
  readonly expressions: readonly string[];
  readonly replace: boolean;
  readonly portraitStyle: "pixel-hd" | "smooth";
} {
  const slot = args.slot ?? "face";
  if (slot !== "face" && slot !== "bust") throw new ToolError("얼굴 또는 상반신만 생성할 수 있습니다.", { code: "invalid-args" });
  const expressions = parseAppearanceExpressions(args.expressions);
  const replace = args.replace === true;
  const rawStyle = args.portraitStyle;
  if (rawStyle !== undefined && rawStyle !== "pixel-hd" && rawStyle !== "smooth") {
    throw new ToolError("portraitStyle 은 'pixel-hd'(144px 고밀도 도트·기본) 또는 'smooth'(256px 일러스트)만 허용됩니다.", { code: "invalid-args" });
  }
  const portraitStyle: "pixel-hd" | "smooth" = rawStyle === "smooth"
    ? "smooth"
    : rawStyle === "pixel-hd"
      ? "pixel-hd"
      : (project.system.portraitStyle === "smooth" ? "smooth" : "pixel-hd");
  const record = project.database.characterAppearances?.find((entry) => entry.id === args.appearanceId);
  if (!record) {
    throw new ToolError("외형을 찾을 수 없습니다. upsert_character_appearance 로 외형을 만들거나, name 을 함께 넣어 generate_character_appearance 를 부르세요.", { code: "not-found" });
  }
  const fillingExpressions = expressions.length > 0;
  if (record[slot] && !fillingExpressions && !replace) {
    throw new ToolError("이미 그림이 있는 칸입니다. 새 그림으로 교체하려면 replace: true 를 함께 넘기세요.", { code: "appearance-slot-occupied" });
  }
  return { record, slot, expressions, replace, portraitStyle };
}

/** 쓰기 경로: 외형이 없으면 name 으로 만든 뒤 생성 칸을 준비한다. */
export function prepareOrCreateAppearanceGeneration(draft: Project, args: Record<string, unknown>): {
  readonly record: CharacterAppearanceRecord;
  readonly slot: "face" | "bust";
  readonly expressions: readonly string[];
  readonly replace: boolean;
  readonly portraitStyle: "pixel-hd" | "smooth";
  readonly created: boolean;
} {
  const appearances = draft.database.characterAppearances ?? [];
  const exists = typeof args.appearanceId === "string" && appearances.some((entry) => entry.id === args.appearanceId);
  let created = false;
  if (!exists) {
    const upserted = upsertCharacterAppearance(draft, args);
    created = upserted.created;
    args = { ...args, appearanceId: upserted.record.id };
  } else if (stringList(args.actorIds, "actorIds").length || charsetOf(args) || trimmed(args.description, 600)) {
    upsertCharacterAppearance(draft, args);
  }
  const prepared = prepareAppearanceGeneration(draft, { ...args, appearanceId: args.appearanceId });
  return { ...prepared, created };
}

const APPEARANCE_ID_PARAM = { type: "string", minLength: 1, description: "이미 있는 캐릭터 외형 id. 없으면 생략하고 name 으로 새로 만든다" } as const;
const APPEARANCE_SHARED_PROPS = {
  appearanceId: APPEARANCE_ID_PARAM,
  name: { type: "string", maxLength: 40, description: "새 외형(인물) 이름" },
  description: { type: "string", maxLength: 600, description: "겉모습: 성별·나이·머리·옷과 색. 비우면 외형 설명을 쓴다" },
  charset: {
    type: "object",
    description: "이미 있는 걷기 칩을 이 외형에 잇고 초상 참조로 쓴다. 새 걷기 칩은 generate_walk_chip",
    properties: {
      resourceId: { type: "string", minLength: 1 },
      characterIndex: { type: "integer", minimum: 0, maximum: 7 },
    },
    required: ["resourceId"],
    additionalProperties: false,
  },
  actorIds: {
    type: "array",
    items: { type: "string" },
    description: "이 외형에 이을 배우 id. 흉상은 배우 칸이 아니라 외형.bust 에 남고, 배우는 appearanceId 로 잇는다",
  },
} as const;

export const CHARACTER_APPEARANCE_TOOLS: readonly ToolDefinition[] = [
  {
    name: APPEARANCE_UPSERT_TOOL,
    description: "캐릭터 외형 레코드를 걷기 칩 없이 만들거나 고른다. 얼굴·흉상 그림은 그리지 않는다. 그린 뒤에는 배우를 appearanceId 로 잇는다(배우에 bustResourceId 칸은 없다). 빈 얼굴·흉상 칸은 generate_character_appearance.",
    mode: "write",
    parameters: {
      type: "object",
      properties: APPEARANCE_SHARED_PROPS,
      additionalProperties: false,
    },
    invalidArgsExample: { name: "아리아", description: "짧은 갈색 머리의 젊은 여자 기사, 청록 망토와 은색 갑옷" },
    run(draft, args): ToolExecResult {
      const { record, created, actors } = upsertCharacterAppearance(draft, args);
      return {
        summary: created
          ? `외형 ${record.name}(${record.id})을 만들었습니다. 얼굴·흉상 칸은 비어 있습니다. generate_character_appearance 로 그리세요.`
          : `외형 ${record.name}(${record.id})을 골랐습니다.`,
        data: { appearanceId: record.id, name: record.name, created, actors, face: record.face?.resourceId ?? null, bust: record.bust?.resourceId ?? null },
      };
    },
  },
  {
    name: APPEARANCE_GENERATION_TOOL,
    description: "캐릭터의 맞춤 흉상(bust: 기본 144px 고밀도 도트 'pixel-hd', 선택 시 256px 매끈 일러스트 'smooth') 또는 얼굴(face)을 그려 외형에 바로 채운다(face-gen 스킬 참고). 외형이 없으면 name 으로 자동 생성하고, actorIds 로 배우까지 한 번에 잇는다. 이미 그림이 있는 칸을 새로 그리려면 replace: true. 어설픈 번들 대역 대신 주요 인물·특정 외형 요청에 적극 사용한다. 여러 표정은 expressions 로 일관되게 생성한다.",
    mode: "read",
    parameters: {
      type: "object",
      properties: {
        ...APPEARANCE_SHARED_PROPS,
        slot: { type: "string", enum: ["face", "bust"], description: "생성할 칸. 대화용 흉상은 bust(기본 144px 고밀도 도트, smooth 선택 시 256px), 얼굴칸은 face. 기본 face" },
        portraitStyle: {
          type: "string",
          enum: ["pixel-hd", "smooth"],
          description: "흉상 출력 스타일. 'pixel-hd'(기본·추천: 144px 고밀도 도트, 도트 맵과 조화) 또는 'smooth'(256px 매끈한 일러스트).",
        },
        expressions: {
          type: "array",
          items: { type: "string" },
          description: "같은 인물의 표정 이름들(예: neutral, happy, sad, angry, surprised). 있으면 일관된 표정 세트를 각각 그리고 외형의 표정 칸에 잇는다",
        },
        replace: {
          type: "boolean",
          description: "true 면 이미 그림이 있는 칸·표정도 새로 그려 교체한다. 기본 false",
        },
      },
      additionalProperties: false,
    },
    invalidArgsExample: { name: "아리아", slot: "bust", portraitStyle: "pixel-hd", description: "짧은 갈색 머리의 젊은 여자 기사, 청록 망토와 은색 갑옷" },
    run(project, args) {
      // 레코드 생성은 upsert_character_appearance 또는 그림 생성 실행기(Pi·편집기 핸드오프)가 한다.
      // 이 레지스트리 run 은 생성기가 없는 경로에서 빈 외형만 남기지 않도록 기존 레코드만 검사한다.
      const { record, slot } = prepareAppearanceGeneration(project, args);
      throw imageGenerationHandoffRefusedError("generate_character_appearance",
        `외형 ${record.id} 의 ${slot} 칸은 지금 환경에서 그릴 수 없습니다. 그림이 없으면 없다고 보고하세요. 임시 그림을 upsert_resource 로 등록하지 마세요.`);
    },
  },
];
