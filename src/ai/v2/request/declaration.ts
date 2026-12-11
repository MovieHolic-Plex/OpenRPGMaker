// 이 턴의 선언 — 모델이 첫 호출(todo init 의 turn 칸)에 적는 범위·소리·전투·주제·도구 묶음. 요청 의도(intent.ts)는 이 선언과 프로젝트 상태만 읽는다.
// 2026-11-30 하네스 걷기 §10 1번(사용자 결정): 요청 낱말로 범위를 가르던 분류기를 지웠다. 선언이 없으면 옛 낱말 판정으로 돌아가지 않고
// 고정된 결정적 기본(scope=edit, 나머지 false — 작은 공통 도구 + load_tools)을 쓴다. openwiki/assistant-v2.md 「요청 의도」.
import { GAME_TOPICS, type GameTopic } from "./topics";
import { TOOL_KITS, TOOL_KIT_IDS, type ToolKit } from "./toolGroups";

/**
 * 요청의 범위 — 하나만 고른다.
 * question 묻기·조회(프로젝트를 바꾸지 않는다) · audio 소리 일만 · wholeGame 게임 하나를 만들거나 완성 · continue 앞 실행을 이어 하기
 * · place 장소를 짓거나 다시 짓기 · edit 지은 것에 사람·물건·사건·대사·데이터를 넣거나 고치기.
 */
export const TURN_SCOPES = ["question", "audio", "wholeGame", "continue", "place", "edit"] as const;
export type RequestScope = typeof TURN_SCOPES[number];
export const TURN_JOBS = ["people", "logic", "move", "sell"] as const;
export type TurnJob = typeof TURN_JOBS[number];
export const TURN_AUDIO = ["music", "sound", "both"] as const;
/** 게임 장르 — 변주 덱 id(adventure·romance·horror·mystery·recall·warm)와 puzzle·monster. 장르 기본값(genreDefaults)이 읽는다. */
export const TURN_GENRES = ["adventure", "romance", "horror", "mystery", "recall", "warm", "puzzle", "monster"] as const;
export type TurnGenre = typeof TURN_GENRES[number];
export const HERO_GENDERS = ["female", "male"] as const;
export const HERO_AGES = ["child", "young", "old"] as const;
/**
 * 게임 세계(칩셋 한 벌) — 새 게임(scope wholeGame)을 만들 때 모델이 요청 분위기에 맞는 세계를 직접 고른다(정규식·해시 추첨보다 우선).
 * "none" = 현대·학교·병원·단독 건물·맞춤 실내처럼 정해진 세계 구성기에 끼워 맞추면 안 되는 요청. 비우면 열린 요청으로 보고 기존 해시 풀이 고른다.
 */
export const TURN_WORLDS = [
  "beodeul", "wild_frontier", "snow_north", "desert_east", "pirate_isles", "sky_island",
  "steampunk_city", "prehistoric", "sengoku_edo", "sf_station", "cyberpunk_city",
  "wasteland", "wizarding_world", "gothic_manor", "joseon_baram", "murim_wuxia",
  "farm_valley", "hunter_gate", "occult_zombie",
  "none",
] as const;
export type TurnWorld = typeof TURN_WORLDS[number];
/** 주인공 모습 — 요청이 주인공을 말했을 때 모델이 적는다. 장르 기본값이 주인공 칩을 고를 때 읽는다(낱말로 짐작하지 않는다). */
export interface TurnHero { readonly gender?: typeof HERO_GENDERS[number]; readonly age?: typeof HERO_AGES[number] }

export interface TurnDeclaration {
  readonly scope: RequestScope;
  /** 방·맵 하나짜리 일 또는 방 하나짜리 게임. */ readonly oneRoom?: boolean;
  /** 맵 여러 장과 이야기를 한 번에 맡긴다(make_game). */ readonly manyMaps?: boolean;
  /** 음악·효과음 일(scope audio 면 소리 일만). */ readonly audio?: typeof TURN_AUDIO[number];
  /** 무작위 조우를 바랐다(사냥·경험치처럼 조우가 있어야 되는 일 포함). */ readonly encounters?: boolean;
  /** 싸울 적·몬스터를 바랐다. */ readonly foes?: boolean;
  /** 보스전을 바랐다. */ readonly boss?: boolean;
  /** 요청이 말한 게임 주제 — 게임 카드의 그 줄과 그 일의 도구를 싣는다. */ readonly topics?: readonly GameTopic[];
  /** 이 턴에 쓸 도구 묶음. */ readonly kits?: readonly ToolKit[];
  /** 작은 일의 생김새 — 사람 세우기·조건/대사/사건 짜기·옮기기/지우기·사고팔기. */ readonly jobs?: readonly TurnJob[];
  /** 이 게임의 장르(요청이 말했거나 게임 하나를 만들 때 모델이 고른 것). */ readonly genre?: TurnGenre;
  /** 새 게임의 세계(칩셋 한 벌). 모델이 요청의 무대에 맞게 고르며, 해당 없음이면 "none", 무대 없는 열린 요청이면 비운다. */ readonly world?: TurnWorld;
  /** 주인공 모습(소녀 주인공 → {gender:"female", age:"child"}). */ readonly hero?: TurnHero;
}

/** 선언이 없을 때의 고정 기본 — 낱말로 짐작하지 않는다. */
export const DEFAULT_TURN: TurnDeclaration = { scope: "edit" };

/** todo init 의 turn 칸 스키마(모델이 읽는다 — 영어). */
export const TURN_DECLARATION_SCHEMA = {
  type: "object",
  description: "init: declare this turn once — what the request is. Tools, cards and checks follow this declaration (nothing is guessed from the request words). Omitted = scope edit with a small tool set.",
  properties: {
    scope: { type: "string", enum: [...TURN_SCOPES], description: "question = only asks or wants to be shown something · audio = only music/BGM/sound work (incl. setting all game music) · wholeGame = make or finish a whole game · continue = carry on the previous run · place = build or rebuild a place (map) · edit = add or change people, objects, events, dialogue or data in what exists" },
    oneRoom: { type: "boolean", description: "one room or one map only (or a one-room game such as an escape room)" },
    manyMaps: { type: "boolean", description: "several maps plus a story line in one go" },
    audio: { type: "string", enum: [...TURN_AUDIO], description: "REQUIRED whenever the request mentions music/BGM/sound effects/tracks (even with scope edit/place/wholeGame) — loads store_find_music and the music guide" },
    encounters: { type: "boolean", description: "random encounters are wanted (or grinding/levelling that needs them)" },
    foes: { type: "boolean", description: "enemies/monsters to fight are wanted" },
    boss: { type: "boolean", description: "a boss fight is wanted" },
    topics: { type: "array", items: { type: "string", enum: [...GAME_TOPICS] }, description: "game topics the request names (each loads its card line and tools; actionCombat = real-time 2D swing/dodge/parry/poise/F8 feel, fieldCommand = Chrono-style seamless on-map ATB/spatial/combo battle, tacticsBattle = 8x6 SRPG tactical grid battle, monsters/starter/trainer = Gen1 monster capture)" },
    kits: { type: "array", items: { type: "string", enum: [...TOOL_KIT_IDS] }, description: `tool kits this turn needs: ${TOOL_KIT_IDS.map((k) => `${k} = ${TOOL_KITS[k]}`).join("; ")}` },
    genre: { type: "string", enum: [...TURN_GENRES], description: "the game's genre when the request names one or you are making a whole game (adventure = sword-and-quest RPG; recall = flashback story; warm = slice of life)" },
    world: {
      type: "string",
      enum: [...TURN_WORLDS],
      description: "when scope is wholeGame on a new project: pick the world chipset that matches the request's setting — beodeul (medieval countryside/fantasy) · wild_frontier (BoTW-style open-world fantasy kingdom: highlands/plateaus, Sheikah shrines, 4-biome caves, Kakariko/Hateno/Lurelin villages, Zora/Goron/Gerudo/Rito domains, Hyrule Castle, Temple of Time, Korok Forest/Great Deku Tree & live animations) · snow_north (snowy north) · desert_east (Arabian desert/oasis/palace) · pirate_isles (tropical pirate islands) · sky_island (floating sky islands) · steampunk_city (Victorian brass/clocktower/steam/gears) · prehistoric (primeval/dinosaur) · sengoku_edo (Edo Japan) · sf_station (space station/moon) · cyberpunk_city (neon cyberpunk) · wasteland (post-apocalyptic ruins) · wizarding_world (magic school/castle/clocktower/dorm) · gothic_manor (haunted gothic manor/crypt) · joseon_baram (Joseon Korea) · murim_wuxia (wuxia martial world) · farm_valley (pastoral farm/ranch/orchard/festival valley) · hunter_gate (modern dungeon-gate hunter guild/bunker) · occult_zombie (quarantined zombie/occult outbreak district/shrine/hospital) · none (modern Korean/Japanese city, school, hospital, custom interior or unique setting that should NOT be forced into a preset world). Omit ONLY when the request has no specific setting and any world works.",
    },
    hero: { type: "object", properties: { gender: { type: "string", enum: [...HERO_GENDERS] }, age: { type: "string", enum: [...HERO_AGES] } }, description: "the player hero's look when the request says who the hero is (a girl → female child; a heroine → female young; an old man → male old)" },
    jobs: { type: "array", items: { type: "string", enum: [...TURN_JOBS] }, description: "small-job shape: people = place new people · logic = conditions, dialogue or events · move = move or remove existing things · sell = buying and selling" },
  },
  required: ["scope"],
} as const;

const pick = <T extends string>(raw: unknown, allowed: readonly T[]): T[] => Array.isArray(raw) ? [...new Set(raw.filter((v): v is T => typeof v === "string" && (allowed as readonly string[]).includes(v)))] : [];

/** 모델이 적은 turn 칸 → 선언. scope 가 없거나 틀리면 undefined(기본을 쓴다)와 그 까닭. */
export function parseTurnDeclaration(raw: unknown): { readonly turn?: TurnDeclaration; readonly warning?: string } {
  if (raw === undefined || raw === null) return {};
  const o = (typeof raw === "object" ? raw : {}) as Record<string, unknown>;
  const scope = typeof o.scope === "string" && (TURN_SCOPES as readonly string[]).includes(o.scope) ? o.scope as RequestScope : undefined;
  if (!scope) return { warning: `turn.scope must be one of ${TURN_SCOPES.join(", ")} — the default (edit) is used` };
  const bool = (k: string) => o[k] === true ? { [k]: true } : {};
  const audio = typeof o.audio === "string" && (TURN_AUDIO as readonly string[]).includes(o.audio) ? { audio: o.audio as typeof TURN_AUDIO[number] } : {};
  const topics = pick(o.topics, GAME_TOPICS), kits = pick(o.kits, TOOL_KIT_IDS), jobs = pick(o.jobs, TURN_JOBS);
  const genre = typeof o.genre === "string" && (TURN_GENRES as readonly string[]).includes(o.genre) ? { genre: o.genre as TurnGenre } : {};
  const world = typeof o.world === "string" && (TURN_WORLDS as readonly string[]).includes(o.world) ? { world: o.world as TurnWorld } : {};
  const h = o.hero && typeof o.hero === "object" ? o.hero as Record<string, unknown> : {};
  const gender = typeof h.gender === "string" && (HERO_GENDERS as readonly string[]).includes(h.gender) ? { gender: h.gender as typeof HERO_GENDERS[number] } : {};
  const age = typeof h.age === "string" && (HERO_AGES as readonly string[]).includes(h.age) ? { age: h.age as typeof HERO_AGES[number] } : {};
  const hero = gender.gender || age.age ? { hero: { ...gender, ...age } } : {};
  return { turn: { scope, ...bool("oneRoom"), ...bool("manyMaps"), ...audio, ...bool("encounters"), ...bool("foes"), ...bool("boss"), ...(topics.length ? { topics } : {}), ...(kits.length ? { kits } : {}), ...(jobs.length ? { jobs } : {}), ...genre, ...world, ...hero } };
}

// 요청 글(실행 지시문 그대로)마다 그 턴의 선언 — 판정은 task 만 받는 자리가 많아 글을 열쇠로 둔다. 턴이 시작할 때 지우고(clearTurnDeclaration) init 이 적는다.
const DECLARED = new Map<string, TurnDeclaration>();
const DECLARED_MAX = 200;
export function declareTurn(task: string | undefined, turn: TurnDeclaration): void {
  const key = String(task ?? "");
  DECLARED.delete(key);
  if (DECLARED.size >= DECLARED_MAX) DECLARED.delete(DECLARED.keys().next().value!);
  DECLARED.set(key, turn);
}
export function clearTurnDeclaration(task: string | undefined): void { DECLARED.delete(String(task ?? "")); }
/** 이 글의 턴이 적은 선언 — 없으면 undefined(부르는 쪽이 DEFAULT_TURN 을 쓴다). */
export function declaredTurn(task: string | undefined): TurnDeclaration | undefined { return DECLARED.get(String(task ?? "")); }
