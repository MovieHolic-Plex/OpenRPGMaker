// 리소스 시맨틱 텍스트 검색. Phase 1 `list_resources` 툴(핸드오프 0.4 DoD)이 사용할 조회 함수.
// 부분 문자열 + 태그 매칭, 한국어 질의 기준.

import { listAudioResources } from "@/assets/audioResourceCatalog";
import type { AudioDescriptionSource, AudioResourceProject } from "@/assets/audioResourceCatalog";
import { createSeIntentBoosts, scoreSeCandidate } from "@/assets/seSearch";
import { findNpcGraphicMatches } from "@/assets/charsetQuery";
import { charsetFrameIndex, EASYRPG_BACKDROP_ASSETS } from "@/assets/easyrpgRtp";
import { listMonsterResources, type MonsterResourceProject } from "@/assets/monsterResourceCatalog";
import { SCARLOXY_BACKDROP_ASSETS } from "@/assets/scarloxyPack";
import { OGA_BACKDROP_ASSETS } from "@/assets/ogaBackdropAssets";
import { OGA_CRAFTPIX_BACKDROP_ASSETS } from "@/assets/ogaCraftpixBackgrounds";
import { oprnPanoramaSetOfImage, OPRN_PANORAMA_ASSETS } from "@/assets/oprnPanoramas";
import { moodTagsForAsset } from "@/assets/resourceMoodTags";
import { listOpeningStillMoods } from "@/assets/openingStillMoods";
import { COMBINED_TOWN_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsCombinedTown";
import { DUNGEON_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsDungeon";
import { INTERIOR_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsInterior";
import { RETRO_DUNGEON_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsRetroDungeon";
import { RETRO_EXTERIOR_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsRetroExterior";
import { RETRO_HOUSE_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsRetroHouse";
import { RETRO_WORLD_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsRetroWorld";
import { SHIP_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsShip";
import { WORLD_TILE_SEMANTICS } from "@/project/defaults/tileSemanticsWorld";
import COMBINED_TOWN_SHARED_CELLS from "@/assets/combinedTownSharedCells.json" with { type: "json" };
import { COMBINED_TOWN_RETRO_WORLD_TEXTURE_KEY, COMBINED_TOWN_TILESET_TEXTURE_KEY as COMBINED_TOWN_TEXTURE_KEY } from "@/project/defaults/constants";

/** 파생 시트마다 합본 마을과 픽셀이 같은 칸 번호(2026-09-27 픽셀 동일 비교로 생성). 파생 시트를 다시 구우면 갱신한다. */
const SHARED_CELLS_BY_TEXTURE: ReadonlyMap<string, ReadonlySet<number>> = new Map(
  Object.entries(COMBINED_TOWN_SHARED_CELLS as Record<string, number[]>).map(([key, cells]) => [key, new Set(cells)]),
);
import {
  DUNGEON_TEXTURE_KEY,
  INTERIOR_TEXTURE_KEY,
  RETRO_DUNGEON_TEXTURE_KEY,
  RETRO_EXTERIOR_TEXTURE_KEY,
  RETRO_HOUSE_TEXTURE_KEY,
  RETRO_WORLD_TEXTURE_KEY,
  SHIP_TEXTURE_KEY,
  WORLD_TEXTURE_KEY,
} from "@/project/tilesetHarness";
import type { CharsetLabelOverride, EventPageGraphic, TilesetDef } from "@/project/types";

export type ResourceSearchKind = "backdrop" | "bgm" | "charset" | "monster" | "se" | "tile";

export interface ResourceSearchOptions {
  // 타일 검색 시 프로젝트 타일셋의 사용자 메타데이터(tileMeta/tileGroups)를 번들 시맨틱 위에 겹친다.
  // 맵 인터뷰로 가르친 설명이 번들 기본값보다 우선 검색되게 하는 배선이다.
  readonly tileset?: TilesetDef;
  readonly charsetLabels?: readonly CharsetLabelOverride[];
  readonly audioProject?: AudioResourceProject;
  readonly monsterProject?: MonsterResourceProject;
}

export interface ResourceSearchResult {
  readonly id: string;
  readonly label: string;
  readonly tags: readonly string[];
  readonly score: number;
  readonly nativeGraphic?: EventPageGraphic;
  readonly resourceId?: string;
  readonly description?: string;
  readonly descriptionSource?: AudioDescriptionSource;
}

type ResourceCandidate = Omit<ResourceSearchResult, "score">;

export function searchResources(kind: ResourceSearchKind, query: string, options: ResourceSearchOptions = {}): ResourceSearchResult[] {
  const trimmed = query.trim();
  if (!trimmed) return [];
  if (kind === "charset") {
    // NPC and resource tools expose the same authored traits, aliases and intent
    // filters. A loose partial-word search can turn a different hair colour into
    // a positive match. Keep the full result for the resource tool's pagination.
    return findNpcGraphicMatches(trimmed, options.charsetLabels).map(({entry, score}): ResourceSearchResult => ({
      id: `charset:${entry.textureKey}:${entry.characterIndex}`, label: entry.label,
      tags: entry.tags, score,
      ...(entry.appearance ? { description: entry.appearance } : {}),
      nativeGraphic: { sprite: { type: entry.spriteType ?? "bundled", id: entry.textureKey },
        direction: "down", pattern: charsetFrameIndex({ characterIndex: entry.characterIndex, direction: "down", pattern: 1 }) },
    }));
  }
  const candidates = candidatesForKind(kind, options);
  // A concrete resource ID is an identity lookup, independent of semantic tags.
  const exact = candidates.filter(candidate => candidate.id.toLowerCase() === trimmed.toLowerCase()
    || candidate.resourceId?.toLowerCase() === trimmed.toLowerCase());
  if (exact.length) return exact.map(candidate => ({ ...candidate, score: 1000 }));
  // "*" / "all" / "전체"는 브라우징용 전체 목록 — LLM이 후보를 몰라 훑어볼 때 쓴다.
  if (trimmed === "*" || trimmed.toLowerCase() === "all" || trimmed === "전체") {
    return candidates.map((candidate) => ({ ...candidate, score: 1 }));
  }
  if (kind === "se") {
    const intentBoosts = createSeIntentBoosts(trimmed);
    return candidates
      .map((candidate) => ({
        ...candidate,
        score: scoreSeCandidate(trimmed, candidate, { audioProject: options.audioProject, intentBoosts }),
      }))
      .filter((candidate) => candidate.score > 0)
      .sort((a, b) => b.score - a.score);
  }
  return candidates
    .map((candidate) => ({
      ...candidate,
      score: queryScore(
        trimmed,
        candidate.label,
        candidate.description === undefined
          ? candidate.tags
          : [...candidate.tags, candidate.description],
      ),
    }))
    .filter((candidate) => candidate.score > 0)
    .sort((a, b) => b.score - a.score);
}

// 다어절 질의에서 문장부호·조사·오디오 기능어(「이」·「—」·「루프」)가 점수에 잡음을 넣지 않게 거른다(2026-12-05 실측).
const MULTI_TERM_STOP = new Set([
  "이", "그", "저", "의", "에", "을", "를", "은", "는", "과", "와", "도", "만", "로", "으로", "에서",
  "어울리는", "느낌", "느낌으로", "같은", "처럼", "바꿔", "넣어", "깔아", "해", "줘", "주세요",
  "음악", "배경음악", "배경음", "브금", "bgm", "루프", "반복", "맵",
]);

function escapeRe(text: string): string {
  return text.replace(/[.*+?^${}()|[\]\\]/gu, "\\$&");
}

function hasTerm(haystack: string, q: string, standaloneSingleChar: boolean): boolean {
  if (standaloneSingleChar && q.length === 1) {
    return new RegExp(`(?:^|[\\s,·/—–\\-()\\[\\]])${escapeRe(q)}(?=$|[\\s,·/—–\\-()\\[\\]])`, "u").test(haystack);
  }
  return haystack.includes(q);
}

// 전체 질의 점수. 통째로 0점이면 공백·문장부호 단위로 쪼개 부분 합산한다("마을 사람" → "마을"+"사람").
// 통째 점수가 라벨에 닿지 않고 태그·설명 부분일치뿐이면(50 미만) 낱말 점수와 비교해 큰 쪽을 쓴다 —
// 「붉은 용」이 설명 문장 「…붉은 용이다」의 20점에 걸려 라벨 「붉은 드래곤」+태그 「용」 낱말 점수를 못 받던 결함.
function queryScore(query: string, label: string, tags: readonly string[]): number {
  const whole = matchScore(query, label, tags, false);
  if (whole >= 50) return whole;
  const rawTerms = query.split(/[\s,·/—–()\[\]「」『』"""'':;.!?~]+/u).filter((term) => term.length > 0);
  if (rawTerms.length < 2) return whole;
  const filtered = [...new Set(rawTerms.map((t) => t.toLowerCase()).filter((t) => !MULTI_TERM_STOP.has(t)))];
  const terms = filtered.length > 0 ? filtered : rawTerms;
  const scored = terms.map((term) => matchScore(term, label, tags, terms.length >= 2));
  const sum = scored.reduce((total, s) => total + s, 0);
  const allHit = scored.every((s) => s > 0);
  return Math.max(whole, sum + (allHit ? 20 : 0));
}

function matchScore(query: string, label: string, tags: readonly string[], standaloneSingleChar: boolean): number {
  const q = query.toLowerCase();
  const labelLower = label.toLowerCase();
  let score = 0;
  if (labelLower === q) score += 100;
  else if (hasTerm(labelLower, q, standaloneSingleChar)) score += 50;
  let tagScore = 0;
  for (const tag of tags) {
    const tagLower = tag.toLowerCase();
    if (tagLower === q) tagScore += 40;
    else if (hasTerm(tagLower, q, standaloneSingleChar)) tagScore += 20;
  }
  score += Math.min(40, tagScore);
  return score;
}

function idWords(id: string): string[] {
  return id
    .split(/[^a-zA-Z0-9가-힣]+/u)
    .map((part) => part.trim())
    .filter((part) => part.length > 0);
}

// 타일셋 텍스처에 맞는 번들 시맨틱 테이블 선택.
// 타일 인덱스는 칩셋마다 의미가 다르므로 combined_town 테이블을 다른 칩셋에 적용하면 오답이 된다.
// 이전에는 interior/dungeon 이외의 모든 번들 칩셋이 폴백으로 combined_town 을 받았다 —
// 배·월드맵·레트로 4종이 다른 칩셋의 사실을 인용하는 상태였다. 칩셋별로 갈라 준다.
const BUNDLED_TILE_SEMANTICS: ReadonlyMap<
  string,
  readonly { index: number; label: string; tags: readonly string[] }[]
> = new Map([
  [INTERIOR_TEXTURE_KEY, INTERIOR_TILE_SEMANTICS],
  [DUNGEON_TEXTURE_KEY, DUNGEON_TILE_SEMANTICS],
  [RETRO_DUNGEON_TEXTURE_KEY, RETRO_DUNGEON_TILE_SEMANTICS],
  [RETRO_EXTERIOR_TEXTURE_KEY, RETRO_EXTERIOR_TILE_SEMANTICS],
  [RETRO_HOUSE_TEXTURE_KEY, RETRO_HOUSE_TILE_SEMANTICS],
  [RETRO_WORLD_TEXTURE_KEY, RETRO_WORLD_TILE_SEMANTICS],
  [SHIP_TEXTURE_KEY, SHIP_TILE_SEMANTICS],
  [WORLD_TEXTURE_KEY, WORLD_TILE_SEMANTICS],
]);

export function bundledTileSemantics(
  tileset: TilesetDef | undefined
): readonly { index: number; label: string; tags: readonly string[] }[] {
  // 표가 없는 번들 시트에 합본 마을 표를 통째로 씌우면 칸 번호만 같고 그림은 전혀 다른 라벨이 붙는다 —
  // 성채 266 이 「석상 상단」, 탈것 시트 342 가 「돌바닥」으로 검색됐다(2026-09-27 전수 조사). 합본 마을 칸을
  // 픽셀 그대로 물려받은 칸(combinedTownSharedCells.json, 픽셀 동일 비교로 생성)만 그 라벨을 쓴다.
  if (tileset?.image.type === "bundled") {
    const own = BUNDLED_TILE_SEMANTICS.get(tileset.image.id);
    if (own) return own;
    if (tileset.image.id === COMBINED_TOWN_TEXTURE_KEY || tileset.image.id === COMBINED_TOWN_RETRO_WORLD_TEXTURE_KEY) return COMBINED_TOWN_TILE_SEMANTICS;
    const shared = SHARED_CELLS_BY_TEXTURE.get(tileset.image.id);
    return shared ? COMBINED_TOWN_TILE_SEMANTICS.filter((entry) => shared.has(entry.index)) : [];
  }
  if (!tileset) return COMBINED_TOWN_TILE_SEMANTICS;
  return [];
}

// 번들 시맨틱 + 프로젝트 사용자 메타데이터 병합. 같은 타일이면 사용자 라벨이 이기고 태그는 합친다.
function tileCandidates(tileset: TilesetDef | undefined): ResourceCandidate[] {
  const byTile = new Map<number, { label: string; tags: string[] }>();
  for (const entry of bundledTileSemantics(tileset)) {
    byTile.set(entry.index, { label: entry.label, tags: [...entry.tags] });
  }
  if (tileset) {
    // 그룹 이름/역할/배치 규칙도 소속 타일의 검색 태그가 된다.
    for (const group of tileset.tileGroups ?? []) {
      for (const tile of group.tileIds) {
        const entry = byTile.get(tile) ?? { label: group.name, tags: [] };
        entry.tags.push(group.name, group.role);
        byTile.set(tile, entry);
      }
    }
    (tileset.tileMeta ?? []).forEach((meta, tile) => {
      // 번들 시트의 tileMeta 는 설명 없는 칸·빈 칸이 섞여 있다. 필드를 반드시 있다고 보고 .trim() 하면
      // 숲마을·기후·바이옴 17종에서 타일 검색 전체가 TypeError 로 죽었다(2026-09-27 전수 조사).
      if (!meta) return;
      const label = typeof meta.label === "string" ? meta.label.trim() : "";
      const description = typeof meta.description === "string" ? meta.description.trim() : "";
      if (!label && !description && !(meta.tags?.length)) return;
      const entry = byTile.get(tile) ?? { label: label || `타일 ${tile}`, tags: [] };
      if (label) {
        // 사용자 수기 라벨만 큐레이션(번들 시맨틱)을 이긴다 — 하네스 시드 라벨(bundled-default)은
        // 태그로 강등해 계속 검색되게 한다(구버전은 source 불문 밀어내서 큐레이션이 가려졌음).
        const userAuthored = meta.source === "user" || meta.origin === "user";
        if (userAuthored) {
          if (entry.label !== label) entry.tags.push(entry.label);
          entry.label = label;
        } else if (entry.label !== label) {
          entry.tags.push(label);
        }
      }
      if (description) entry.tags.push(description);
      entry.tags.push(...(meta.tags ?? []));
      if (meta.role) entry.tags.push(meta.role);
      byTile.set(tile, entry);
    });
  }
  return [...byTile.entries()].map(([tile, entry]) => ({
    id: `tile:${tile}`,
    label: entry.label,
    tags: [...new Set(entry.tags)],
  }));
}

function candidatesForKind(kind: Exclude<ResourceSearchKind, "charset">, options: ResourceSearchOptions): ResourceCandidate[] {
  switch (kind) {
    case "tile":
      return tileCandidates(options.tileset);
    case "monster":
      return listMonsterResources(options.monsterProject ?? { resourceProfiles: [], assets: { uploaded: {} } }).map(resource => ({
        id: resource.resourceId,
        resourceId: resource.resourceId,
        label: resource.name,
        tags: resource.tags,
        description: resource.description,
      }));
    case "backdrop":
      return [
        // 그림에 실제로 보이는 것(세트 summary)을 description 으로 — 이름(「노을」)만 보고 현대 고층 도시 노을을 동화 공방 타이틀에 깔았다(2026-10-25 심사 J38).
        ...OPRN_PANORAMA_ASSETS.map((asset) => ({
          id: `backdrop:${asset.id}`,
          resourceId: asset.id,
          label: asset.name,
          tags: ["backdrop", "panorama", "파노라마", "맵 배경", ...(oprnPanoramaSetOfImage(asset.id)?.tags ?? []), ...idWords(asset.id)],
          ...(oprnPanoramaSetOfImage(asset.id) ? { description: `${/city|skyline|도시/u.test(`${asset.id} ${asset.name}`) ? "[현대 도시 빌딩 실루엣 — 판타지·동화·사극에는 맞지 않는다] " : ""}그림: ${oprnPanoramaSetOfImage(asset.id)!.summary}` } : {}),
        })),
        // 전체 화면 장면 그림(오프닝 스틸) — 타이틀·엔딩·오프닝 배경으로 쓸 수 있다. 검수한 그림 설명이 붙는다.
        ...listOpeningStillMoods().filter((mood) => mood.suitableForOpening).map((mood) => ({
          id: `backdrop:${mood.id}`,
          resourceId: mood.id,
          label: mood.name,
          tags: ["backdrop", "still", "장면", "타이틀", "엔딩", ...mood.tags, ...mood.mood, ...mood.useCases],
          description: `그림: ${mood.description}${mood.cautions.length ? ` 주의: ${mood.cautions.join(", ")}` : ""}`,
        })),
        ...EASYRPG_BACKDROP_ASSETS.map((asset) => ({
          id: `backdrop:${asset.id}`,
          resourceId: asset.id,
          label: asset.name,
          tags: moodTagsForAsset(asset),
        })),
        ...SCARLOXY_BACKDROP_ASSETS.map((asset) => ({
          id: `backdrop:${asset.id}`,
          resourceId: asset.id,
          label: asset.name,
          tags: ["backdrop", "battle", "scarloxy", ...asset.tags, ...idWords(asset.id)],
        })),
        ...OGA_BACKDROP_ASSETS.map((asset) => ({
          id: `backdrop:${asset.id}`,
          resourceId: asset.id,
          label: asset.name,
          tags: ["backdrop", "battle", "opengameart", ...asset.tags, ...idWords(asset.id)],
        })),
        ...OGA_CRAFTPIX_BACKDROP_ASSETS.map((asset) => ({
          id: `backdrop:${asset.id}`,
          resourceId: asset.id,
          label: asset.name,
          tags: ["backdrop", "battle", "opengameart", "craftpix", ...idWords(asset.id)],
        })),
      ];
    case "bgm":
    case "se": {
      const audioKinds = { bgm: "music", se: "sound" } as const;
      const project = options.audioProject ?? {
        resourceProfiles: [],
        assets: { uploaded: {} },
      };
      return listAudioResources(audioKinds[kind], project).map(resource => ({
        id: `${kind}:${resource.id}`,
        resourceId: resource.id,
        label: resource.name,
        tags: resource.tags,
        description: resource.description,
        descriptionSource: resource.descriptionSource,
      }));
    }
    default:
      return [];
  }
}
