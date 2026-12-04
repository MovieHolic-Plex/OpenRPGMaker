// 변주 뽑기 — 같은 씨앗(프로젝트 열쇠 + 다시 만든 횟수)은 늘 같은 결과, 다른 게임은 다른 결과. 순수 함수(프로젝트·실행기를 모른다).
//
// 규칙:
//  1) 데크 선택은 구조화 필드(deck = declare_turn.genre)와 앱 정본 헤더(선택한 시작 장르 · 장르 프리셋)만 읽는다 — 자연어 정규식 추측 금지.
//  2) 장소 3 · 사건 1 · 분위기 1 · 구조 1. 장소 셋은 종류가 겹치지 않는다. 사용자가 이미 말한 축은 카드 안내("Fill what the user left open (user wins)")에 따라 LLM이 우선 반영한다.
//  3) 한 게임은 세계 하나다(place/world.ts) — 첫 장소가 세계에 묶인 후보면 나머지 둘도 같은 세계의 후보에서 뽑는다. 첫 장소는 바깥이어야 한다(실내는 문에 달린다).
import { deckById, isDeckId, type AxisOption, type Deck, type DeckId, type PlaceCandidate } from "./decks";

export type VariationAxis = "places" | "event" | "mood" | "structure";

export interface VariationInput {
  /** 명시적 데크 id (declare_turn.genre 등 구조화 선언). 있으면 text 보다 우선한다. */
  readonly deck?: DeckId;
  /** 앱 정본 헤더(선택한 시작 장르 · 장르 프리셋) 또는 데크 id 문자열. */
  readonly text?: string;
  /** 프로젝트 열쇠 — 비면 뽑지 않는다(같은 게임을 알아볼 수 없으니 씨앗이 없다). */
  readonly key: string;
  /** 같은 게임을 다시 만든 횟수(기본 0) — 다시 만들면 다른 변주. */
  readonly regen?: number;
  /** 이 프로젝트가 지을 수 있는 세계 id(칩셋이 있고 장르 잠금이 막지 않는 것). 비면 세계에 묶인 후보는 뽑지 않는다. */
  readonly allowedWorlds?: readonly string[];
  /** 세계(칩셋)가 이미 정해졌다 — 장소는 그 세계의 카드가 정하므로 장소 축은 뽑지 않는다. */
  readonly worldFixed?: boolean;
  /** 장소 테마가 이미 정해졌다 — 장소 축은 뽑지 않는다. */
  readonly placeStated?: boolean | ((residual: string) => boolean);
  /** 아무 장르도 안 말한 모험·RPG 요청이다(데크 «모험»은 이때만). */
  readonly adventureOk?: boolean;
  /** 첫 장소로 고정할 장소 id 또는 한국어 이름(구조화 호출용). */
  readonly pinnedPlaces?: readonly string[];
  /** 한 건물/공간에 갇힌 이야기(declare_turn.oneRoom 등) — 나머지 장소는 실내(interior)에서 뽑는다. */
  readonly confined?: boolean;
  /** 뽑지 않고 건너뛸 축(구조화 호출용). */
  readonly skip?: readonly VariationAxis[];
}

export interface Variation {
  readonly deck: DeckId;
  /** 첫 장소부터 순서대로(0~3곳). */
  readonly places: readonly PlaceCandidate[];
  /** 첫 장소로 고정한 장소 이름(places 의 앞). */
  readonly pinned: readonly string[];
  /** 첫 장소가 세계에 묶여 있으면 그 세계 id — v2 세계 고르기가 이 세계를 쓴다. */
  readonly world?: string;
  readonly event?: AxisOption;
  readonly mood?: AxisOption;
  readonly structure?: AxisOption;
  /** 뽑지 않고 건너뛴 축. */
  readonly skipped: readonly VariationAxis[];
}

/** FNV-1a + 섞기(murmur3 fmix) — 글 하나를 32비트 수로. 안정적이고 의존이 없다. */
export function hash32(text: string): number {
  let h = 0x811c9dc5;
  for (let i = 0; i < text.length; i++) { h ^= text.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
  h ^= h >>> 16; h = Math.imul(h, 0x85ebca6b) >>> 0; h ^= h >>> 13; h = Math.imul(h, 0xc2b2ae35) >>> 0; h ^= h >>> 16;
  return h >>> 0;
}

/** 정본 시작 UI 라벨 / 장르 팩 id → 데크 id (완전 일치 표, 정규식 없음). */
const CANONICAL_GENRE_TO_DECK: ReadonlyMap<string, DeckId> = new Map([
  ["recall", "recall"],
  ["mystery", "mystery"],
  ["warm", "warm"],
  ["horror", "horror"],
  ["romance", "romance"],
  ["adventure", "adventure"],
  ["회상", "recall"],
  ["회상 스토리", "recall"],
  ["추리", "mystery"],
  ["감동", "warm"],
  ["감동·일상", "warm"],
  ["농장 생활", "warm"],
  ["공포", "horror"],
  ["호러", "horror"],
  ["갤러리 호러", "horror"],
  ["이브 같은 갤러리 호러", "horror"],
  ["학교 호러", "horror"],
  ["아오오니 같은 학교 호러", "horror"],
  ["horror-chase", "horror"],
  ["연애", "romance"],
  ["로맨스", "romance"],
  ["모험", "adventure"],
  ["모험 jrpg", "adventure"],
  ["adventure-jrpg", "adventure"],
  ["2d 액션 rpg", "adventure"],
  ["action-rpg", "adventure"],
]);

const HEADER_PREFIXES = ["선택한 시작 장르:", "장르 프리셋:"] as const;

/** 앱이 붙인 정본 헤더(«선택한 시작 장르:» · «장르 프리셋:») 또는 정본 장르 라벨에서 데크 id 를 읽는다. */
export function deckFromHeader(text: string | undefined): DeckId | undefined {
  if (!text) return undefined;
  const trimmed = text.trim();
  const direct = CANONICAL_GENRE_TO_DECK.get(trimmed.toLowerCase());
  if (direct) return direct;
  for (const rawLine of trimmed.split("\n")) {
    const line = rawLine.trim();
    const prefix = HEADER_PREFIXES.find((p) => line.startsWith(p));
    if (prefix) {
      const rest = line.slice(prefix.length).trim();
      const dash = rest.indexOf(" —");
      const label = (dash >= 0 ? rest.slice(0, dash) : rest).trim().toLowerCase();
      const hit = CANONICAL_GENRE_TO_DECK.get(label);
      if (hit) return hit;
    }
    const lineHit = CANONICAL_GENRE_TO_DECK.get(line.toLowerCase());
    if (lineHit) return lineHit;
  }
  return undefined;
}

export function deckFor(text: string | undefined, adventureOk = false): Deck | undefined {
  const id = deckFromHeader(text);
  if (id) return deckById(id);
  return adventureOk ? deckById("adventure") : undefined;
}

const pickOption = (options: readonly AxisOption[], seed: string): AxisOption => options[hash32(seed) % options.length]!;

/** 몫(w)을 따라 하나 — 같은 씨앗은 같은 후보. */
function weighted(cands: readonly PlaceCandidate[], seed: string): PlaceCandidate {
  const weight = (p: PlaceCandidate) => p.w ?? 2;
  const total = cands.reduce((sum, p) => sum + weight(p), 0);
  let at = hash32(seed) % total;
  for (const p of cands) { at -= weight(p); if (at < 0) return p; }
  return cands[cands.length - 1]!;
}

export function pickVariation(input: VariationInput): Variation | undefined {
  const key = input.key.trim();
  if (!key) return undefined;
  const deck = (isDeckId(input.deck) ? deckById(input.deck) : undefined) ?? deckFor(input.text, input.adventureOk);
  if (!deck) return undefined;
  const seed = `${key}|${input.regen ?? 0}|${deck.id}`;
  const text = input.text ?? "";
  const explicitSkip = new Set<VariationAxis>(input.skip ?? []);
  const skipped: VariationAxis[] = [];
  const allowed = new Set(input.allowedWorlds ?? []);
  const eligible = (p: PlaceCandidate) => p.build.via !== "world" || allowed.has(p.build.world);

  // ── 장소 ──
  let places: PlaceCandidate[] = [];
  const pinned: PlaceCandidate[] = [];
  if (input.worldFixed || explicitSkip.has("places")) {
    skipped.push("places");
  } else {
    const pinSet = new Set(input.pinnedPlaces ?? []);
    if (pinSet.size) {
      for (const p of deck.places) {
        if (eligible(p) && (pinSet.has(p.id) || pinSet.has(p.ko)) && !pinned.some((q) => q.kind === p.kind)) {
          pinned.push(p);
        }
      }
    }
    const placeStated = typeof input.placeStated === "function" ? input.placeStated(text) : input.placeStated;
    if (!pinned.length && placeStated) {
      skipped.push("places");
    } else {
      const first = pinned.find((p) => !p.indoor) ?? pinned[0] ?? weighted(deck.places.filter((p) => eligible(p) && !p.indoor), `${seed}|first`);
      const world = first.build.via === "world" ? first.build.world : undefined;
      const confined = input.confined === true && first.build.via !== "world" && first.build.via !== "village";
      const rest = deck.places
        .filter((p) => p.id !== first.id && eligible(p) && (world ? p.build.via === "world" && p.build.world === world : p.build.via !== "world") && (!confined || p.build.via === "interior"))
        .sort((a, b) => Number(pinned.includes(b)) - Number(pinned.includes(a)) || hash32(`${seed}|p|${a.id}`) - hash32(`${seed}|p|${b.id}`));
      places = [first];
      for (const p of rest) { if (places.length >= 3) break; if (!places.some((q) => q.kind === p.kind)) places.push(p); }
    }
  }

  // ── 사건·분위기·구조 ──
  const axis = (name: "event" | "mood" | "structure", options: readonly AxisOption[]): AxisOption | undefined => {
    if (explicitSkip.has(name)) { skipped.push(name); return undefined; }
    return pickOption(options, `${seed}|${name}`);
  };
  const event = axis("event", deck.events);
  const mood = axis("mood", deck.moods);
  const structure = axis("structure", deck.structures);

  const first = places[0];
  return {
    deck: deck.id, places, pinned: pinned.map((p) => p.ko), ...(first?.build.via === "world" ? { world: first.build.world } : {}),
    ...(event ? { event } : {}), ...(mood ? { mood } : {}), ...(structure ? { structure } : {}), skipped,
  };
}
