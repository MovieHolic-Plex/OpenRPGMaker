// editor/tools/dbRecordAliases.ts
// DB 레코드 도구(upsert_actor·upsert_enemy …)의 레코드 안쪽 칸 별칭·교정. 순수 함수.
//
// 2026-10-15 FF6 감사 #34(역할극 3판): upsert_actor description 거부 6회 · classId 누락 6회 · upsert_enemy role/maxHp/attack/exp/gold
// 거부 4회. 모델이 흔히 쓰는 모양과 실제 스키마가 어긋난 자리다. 두 갈래로 다룬다.
//   - 옮겨도 뜻이 같은 것(enemy.maxHp → enemy.stats.maxHp, enemy.exp → enemy.rewards.exp, actor.class → actor.classId,
//     enemy.role → 도구 바깥 role)은 옮기고 「X 는 Y 입니다」 경고를 남긴다.
//   - 이 레코드에 둘 칸이 없는 자유 설명(description·memo …)은 저장하지 않았다고 경고하고 버린다 — 조용히 버리지 않는다.
//   - 나머지 모르는 칸은 건드리지 않고 거절한다(dbTools.rejectUnknownFields 가 가장 가까운 칸과 예시를 붙인다).

import type { JsonSchema } from "./types";
import { closestDeclaredKey } from "./argRepair";

type RecordLike = Record<string, unknown>;

interface Move {
  /** 레코드 안 경로(점) — 예: "stats.maxHp". */
  readonly to?: string;
  /** 도구 최상위 인자로 올린다 — 예: upsert_enemy 의 role. */
  readonly outer?: string;
}

/** label → 틀린 칸 → 옮길 곳. 옮겨도 뜻이 같은 것만. */
const MOVES: Readonly<Record<string, Readonly<Record<string, Move>>>> = {
  enemy: {
    maxHp: { to: "stats.maxHp" }, hp: { to: "stats.maxHp" }, HP: { to: "stats.maxHp" },
    maxMp: { to: "stats.maxMp" }, mp: { to: "stats.maxMp" }, MP: { to: "stats.maxMp" },
    attack: { to: "stats.attack" }, atk: { to: "stats.attack" },
    defense: { to: "stats.defense" }, def: { to: "stats.defense" },
    mind: { to: "stats.mind" }, magic: { to: "stats.mind" },
    agility: { to: "stats.agility" }, speed: { to: "stats.agility" }, agi: { to: "stats.agility" },
    exp: { to: "rewards.exp" }, gold: { to: "rewards.gold" }, tp: { to: "rewards.tp" },
    dropItemId: { to: "rewards.dropItemId" }, dropRatePercent: { to: "rewards.dropRatePercent" },
    role: { outer: "role" },
    graphicId: { to: "monsterResourceId" }, monsterId: { to: "monsterResourceId" },
    skills: { to: "skillIds" },
  },
  actor: {
    class: { to: "classId" }, job: { to: "classId" }, jobId: { to: "classId" }, class_id: { to: "classId" },
    level: { to: "initialLevel" }, startLevel: { to: "initialLevel" },
    face: { to: "faceResourceId" }, faceId: { to: "faceResourceId" }, portrait: { to: "faceResourceId" },
    appearance: { to: "appearanceId" },
    charset: { to: "characterResourceId" }, charsetId: { to: "characterResourceId" }, characterId: { to: "characterResourceId" },
    skills: { to: "skillIds" },
  },
  equipment: { type: { to: "slot" }, equipSlot: { to: "slot" }, bonuses: { to: "statBonuses" }, stats: { to: "statBonuses" } },
  skill: { cost: { to: "mpCost" } },
};

/**
 * 레코드 타입에는 있지만 이 도구로는 쓰지 않는 칸 — get_database_records 로 읽은 기존 레코드를 복사해 고쳐 보낼 때
 * 함께 따라온다. 거절하지 않고 기존 값을 그대로 둔 채 버리며, 어디서 바꾸는지 알린다.
 * 왜(2026-10-30 사냥꾼 계약 데모): 익사귀를 기존 구울 적에서 복사해 upsert_enemy 로 보내자 graphicHue 하나로 통째 거절됐다.
 */
const FOREIGN_RECORD_KEYS: Readonly<Record<string, Readonly<Record<string, string>>>> = {
  enemy: {
    graphicHue: "옛 RM 색조 칸이라 전투 그림에 쓰이지 않는다",
    actionProfile: "액션 전투 프로필은 make_action_enemy 가 쓴다",
    factionId: "진영은 make_action_enemy factionId · set_factions 가 쓴다",
  },
};

/** 레코드에 둘 칸이 없는 자유 서술 칸 — 저장하지 않았다고 알리고 버린다. */
const FREE_TEXT_KEYS: ReadonlySet<string> = new Set(["description", "desc", "memo", "note", "notes", "comment", "summary", "bio", "backstory", "flavor", "flavorText", "lore", "tags"]);

/** 거절할 때 붙이는 사정 설명(옮길 곳이 따로 없는 틀린 칸). */
export const DB_FIELD_REJECT_HINTS: Readonly<Record<string, Readonly<Record<string, string>>>> = {
  actor: {
    maxHp: "능력치는 배우가 아니라 직업(classId)의 곡선이나 actor.parameterCurves 로 정한다 — 시작 레벨은 initialLevel",
    hp: "능력치는 직업(classId)의 곡선이나 actor.parameterCurves 로 정한다",
    attack: "능력치는 직업(classId)의 곡선이나 actor.parameterCurves 로 정한다",
  },
};

function setPath(target: RecordLike, path: string, value: unknown): boolean {
  const parts = path.split(".");
  let cursor: RecordLike = target;
  for (const part of parts.slice(0, -1)) {
    const next = cursor[part];
    if (next === undefined) cursor[part] = {};
    else if (typeof next !== "object" || next === null || Array.isArray(next)) return false;
    cursor = cursor[part] as RecordLike;
  }
  const last = parts[parts.length - 1]!;
  if (cursor[last] !== undefined) return false;
  cursor[last] = value;
  return true;
}

export interface RecordRepairResult {
  readonly args: Record<string, unknown>;
  readonly notes: readonly string[];
}

export interface RecordRepairOptions {
  /** 기존 레코드 id 집합 — 신규 레코드 여부 판별용(actor.classId 자동 폴백). */
  readonly existingIds?: ReadonlySet<string>;
  /** upsert_actor 신규 생성 시 classId 누락/미등록일 때 폴백할 프로젝트 기본 직업 id. */
  readonly defaultClassId?: string;
  /** 현재 프로젝트에 등록된 직업 id 집합. */
  readonly knownClassIds?: ReadonlySet<string>;
}

/**
 * args[recordKey] 안의 모르는 칸을 교정한다. 입력 args 는 바꾸지 않는다(필요한 층만 복사).
 * `schema` 는 레코드 스키마(properties 로 알려진 칸 판정), `outerSchema` 는 도구 전체 스키마(role 처럼 바깥으로 올릴 칸).
 */
export function repairRecordArgs(
  label: string,
  recordKey: string,
  args: Record<string, unknown>,
  schema: JsonSchema,
  outerSchema: JsonSchema,
  options?: RecordRepairOptions,
): RecordRepairResult {
  const record = args[recordKey];
  if (typeof record !== "object" || record === null || Array.isArray(record)) return { args, notes: [] };
  const declared = Object.keys(schema.properties ?? {});
  const unknown = Object.keys(record as RecordLike).filter((key) => !declared.includes(key));
  const checkActorClassFallback = label === "actor" && Boolean(options?.defaultClassId);
  if (unknown.length === 0 && !checkActorClassFallback) return { args, notes: [] };
  const nextRecord: RecordLike = structuredClone(record as RecordLike);
  const nextArgs: Record<string, unknown> = { ...args };
  const notes: string[] = [];
  for (const key of unknown) {
    const value = nextRecord[key];
    // upsert_actor 에서 list_npc_graphics 의 selectionId("charset:<sheet>:<slot>")를 그대로 넘긴 경우 자동 분해해 실패 루프를 막는다(JRPG R3).
    if (label === "actor" && (key === "selectionId" || key === "graphic")) {
      const rawSel = typeof value === "string"
        ? value
        : (value && typeof value === "object" && typeof (value as RecordLike).selectionId === "string" ? String((value as RecordLike).selectionId) : "");
      const m = /^(?:charset:)?([^:#\s]+)[:#](\d+)$/u.exec(rawSel.trim());
      if (m) {
        if (nextRecord.characterResourceId === undefined) nextRecord.characterResourceId = m[1]!;
        if (nextRecord.characterIndex === undefined) nextRecord.characterIndex = Number(m[2]);
        delete nextRecord[key];
        notes.push(`actor.${key}("${rawSel}") 를 characterResourceId="${m[1]!}", characterIndex=${m[2]} 로 분해해 실행했습니다.`);
        continue;
      }
      if (nextRecord.characterResourceId !== undefined) {
        delete nextRecord[key];
        notes.push(`actor.${key} 는 characterResourceId 와 중복이라 생략했습니다.`);
        continue;
      }
    }
    const move = MOVES[label]?.[key];
    if (move?.outer && outerSchema.properties?.[move.outer] !== undefined && nextArgs[move.outer] === undefined) {
      nextArgs[move.outer] = value;
      delete nextRecord[key];
      notes.push(`${label}.${key} 는 ${label} 안이 아니라 도구 인자 '${move.outer}' 입니다 — 옮겨서 실행했습니다. 다음부터 {"${recordKey}":{…},"${move.outer}":${JSON.stringify(value)}} 로 보내세요.`);
      continue;
    }
    if (move?.to && declared.includes(move.to.split(".")[0]!)) {
      if (setPath(nextRecord, move.to, value)) {
        delete nextRecord[key];
        notes.push(`${label}.${key} 는 ${label}.${move.to} 입니다 — 옮겨서 실행했습니다. 다음부터 ${label}.${move.to} 로 보내세요.`);
        continue;
      }
    }
    const camelTarget = declared.find((name) => name.toLowerCase() === key.replace(/[_-]+/gu, "").toLowerCase());
    if (camelTarget && nextRecord[camelTarget] === undefined) {
      nextRecord[camelTarget] = value;
      delete nextRecord[key];
      notes.push(`${label}.${key} 는 ${label}.${camelTarget} 입니다 — 옮겨서 실행했습니다.`);
      continue;
    }
    const foreign = FOREIGN_RECORD_KEYS[label]?.[key];
    if (foreign) {
      delete nextRecord[key];
      notes.push(`${label}.${key} 는 이 도구가 쓰지 않는 칸이라 빼고 실행했습니다(기존 값은 그대로) — ${foreign}.`);
      continue;
    }
    if (FREE_TEXT_KEYS.has(key)) {
      delete nextRecord[key];
      const near = closestDeclaredKey(key, declared);
      notes.push(`${label}.${key} 칸은 이 레코드에 없어 저장하지 않았습니다${near ? ` (비슷한 칸: ${label}.${near})` : ""}. 설명 문구가 꼭 필요하면 인물은 upsert_character_profile, 세계 설정은 set_world_canon 에 적으세요.`);
    }
  }
  // JRPG R4(jrpg4-03/04/05): upsert_actor 신규 생성 시 classId 누락 또는 아직 미등록인 classId 로 실패해
  // Turn-1 v2.todo.auto_block 이 걸리는 문제를 막는다 — 프로젝트 기본 직업으로 자동 폴백 + 안내 노트 반환.
  if (checkActorClassFallback && options?.defaultClassId) {
    const id = typeof nextRecord.id === "string" ? nextRecord.id.trim() : "";
    const isExisting = Boolean(id && options.existingIds?.has(id));
    const rawClassId = typeof nextRecord.classId === "string" ? nextRecord.classId.trim() : "";
    if (!isExisting && !rawClassId) {
      nextRecord.classId = options.defaultClassId;
      notes.push(`actor.classId 가 누락되어 프로젝트 기본 직업 '${options.defaultClassId}' 으로 자동 지정했습니다. 전용 직업이 필요하면 upsert_class 로 만든 뒤 actor.classId 를 갱신하세요.`);
    } else if (rawClassId && options.knownClassIds && options.knownClassIds.size > 0 && !options.knownClassIds.has(rawClassId)) {
      nextRecord.classId = options.defaultClassId;
      notes.push(`actor.classId('${rawClassId}')가 아직 등록되지 않아 프로젝트 기본 직업 '${options.defaultClassId}' 으로 임시 지정했습니다 — upsert_class 로 '${rawClassId}' 를 먼저 만든 뒤 actor.classId 를 갱신하세요.`);
    }
  }
  if (notes.length === 0) return { args, notes: [] };
  nextArgs[recordKey] = nextRecord;
  return { args: nextArgs, notes };
}
