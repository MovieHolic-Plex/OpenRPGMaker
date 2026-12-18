// 이 요청·프로젝트의 게임 세계 — 지시문(prompt/systemPrompt.ts)과 동사(verbs.ts)가 같은 답을 쓰게 한 곳에서 정한다.
// 청사진이 있으면 청사진이 정한 세계(없음 = 세계 없이 지은 게임, 중간에 새로 고르지 않는다). 청사진이 아직 없으면 게임 하나를 만드는 요청일 때만 고른다.
import type { Project } from "@/project/types";
import { withoutIntentNote } from "@/ai/piAgent/monsterGameRequest";
import { blueprintDesignerFromEnv } from "../shared/env";
import { buildsWholeGame, oneProjectGame } from "./readers";
import { declaredTurn } from "./declaration";
import { WORLDS, pickWorld, worldById, worldOf, type WorldSetting } from "../place/world";
import { isComposedWorld } from "../place/world";
import { isLivedMap } from "@/editor/tools/livedMap";
import { isGenrePresetBriefRequest } from "@/ai/genrePresetBrief";
import { isDeckId, type DeckId } from "@/ai/variation/decks";
import { deckFromHeader, pickVariation, type Variation } from "@/ai/variation/pick";
import { fitsAnyWorld, MONSTER_WORDS } from "./genre";
import { isFreshProject } from "./scope";

/** 모델이 declare_turn.world 로 직접 고른 세계 — "none" 이면 구성기 세계를 씌우지 않는다(해시 추첨·변주 세계 차단). */
function declaredWorldFor(project: Pick<Project, "tilesets">, task: string | undefined): { readonly decided: true; readonly world?: WorldSetting } | { readonly decided: false } {
  const chosen = declaredTurn(task)?.world;
  if (!chosen) return { decided: false };
  if (chosen === "none") return { decided: true };
  const world = worldById(chosen);
  return world && project.tilesets[world.tilesetId] ? { decided: true, world } : { decided: false };
}

/** 구조화 선언(declare_turn.genre) · 앱 정본 헤더 · 프로젝트 시스템 장르에서 변주 데크 id 를 결정한다. */
function resolvedDeckId(project: Project, text: string, presetAllowed: boolean): DeckId | undefined {
  const declaredGenre = declaredTurn(text)?.genre;
  if (isDeckId(declaredGenre)) return declaredGenre;
  const fromHeader = deckFromHeader(text);
  if (fromHeader) return fromHeader;
  const sysGenre = project.system?.genre;
  if (sysGenre === "horror-chase") return "horror";
  if (sysGenre === "adventure-jrpg" && presetAllowed) return "adventure";
  return undefined;
}

/**
 * 이 게임의 변주(장르 데크에서 씨앗으로 뽑은 장소·사건·분위기·구조) — 첫 게임 하나를 짓는 요청에만. 세계(칩셋)는 모델 선언(declare_turn.world) · 명시적 세계 id 가 이기고,
 * 아무것도 정해지지 않았을 때 변주의 첫 장소가 세계에 묶여 있으면 그 세계를 고른다.
 * v1(v1: true) 은 세계 카드가 없으니 명시적 세계 id 만 장소 축을 거둔다. preset: 장르 프리셋 첫 생성 요청도 게임 하나로 본다(팀장 지시문).
 */
export function gameVariation(project: Project, projectKey: string | undefined, task: string | undefined, options: { readonly v1?: boolean; readonly preset?: boolean } = {}): { readonly variation?: Variation; readonly world?: WorldSetting } {
  const text = String(task ?? "");
  if (project.gameBlueprint || !projectKey?.trim() || !isFreshProject(project)) return {};
  const preset = isGenrePresetBriefRequest(text);
  if (preset && !options.preset) return {};
  if (!(buildsWholeGame(project, text) || (options.preset && preset)) || oneProjectGame(project, text) || blueprintDesignerFromEnv()) return {};
  // 몬스터 수집 게임은 정해진 길(몬스터 마을 빌더)이 있다 — 변주를 얹지 않는다.
  if (project.system?.genre === "monster-collect" || MONSTER_WORDS.test(text)) return {};
  const words = worldRequestWords(text);
  const have = WORLDS.filter((w) => Object.prototype.hasOwnProperty.call(project.tilesets, w.tilesetId));
  const lived = Object.values(project.maps).some((m) => isLivedMap(m));
  const declared = options.v1 ? ({ decided: false } as const) : declaredWorldFor(project, task);
  const settled = declared.decided ? declared.world : options.v1 ? have.find((w) => w.named(words)) : pickWorld(project, projectKey, words, text);
  const hasExplicitNonWorldSetting = /(학교|교실|옥상|동아리|편의점|도시|거리|카페|바리스타|커피|북카페|서점|미술관|전시실|저택|무도회|귀족|도서관|병원|사무실|오피스|야근|직장|회사|퇴근|법정|지하철|전철|버스|포장마차|축제|신사|서울|도쿄|일본|한국|폐가|현대|사이버|네온|우주|기지|관측소|조선|궁궐|무림|무협|객잔|농장|목장|소개팅|산장|눈보라|비공정|마법학교)/u.test(words);
  const deck = resolvedDeckId(project, text, options.preset === true);
  const variation = pickVariation({
    ...(deck ? { deck } : {}),
    text: words,
    key: projectKey,
    allowedWorlds: declared.decided || settled || lived || hasExplicitNonWorldSetting ? [] : have.map((w) => w.id),
    worldFixed: !!settled,
    placeStated: hasExplicitNonWorldSetting || have.some((w) => w.named(words)),
    confined: declaredTurn(text)?.oneRoom === true,
    adventureOk: fitsAnyWorld(text),
  });
  const world = !declared.decided && !settled && variation?.world ? have.find((w) => w.id === variation.world) : undefined;
  return { ...(variation ? { variation } : {}), ...(world ? { world } : {}) };
}

export function worldForRequest(project: Project, projectKey: string | undefined, task: string | undefined): WorldSetting | undefined {
  if (project.gameBlueprint) return worldOf(project);
  const text = String(task ?? "");
  // 청사진 설계자(OPRN_V2_BLUEPRINT_DESIGNER)가 쓰는 청사진에는 장소 목록·세계가 없다 — 세계 카드와 build_places 를 내놓으면 지을 것이 없는 반쪽이 된다.
  // 프로젝트를 같이 본 판정을 쓴다 — 지은 것이 있는 프로젝트의 «…게임으로 만들어 줘» 는 고치기라 세계를 고르지 않는다.
  if (!buildsWholeGame(project, text) || oneProjectGame(project, text) || blueprintDesignerFromEnv()) return undefined;
  const declared = declaredWorldFor(project, task);
  if (declared.decided) return declared.world;
  const world = pickWorld(project, projectKey, worldRequestWords(text), text) ?? gameVariation(project, projectKey, text).world;
  return world;
}

/**
 * 세계를 고르는 데 읽는 글 — 사용자가 쓴 말과 고른 시작 장르 이름만. 첫 화면 지시문(welcomeGenrePresets.buildWelcomeFreeTextPrompt ·
 * startScreenPrompt)은 «사용자 의도: …» 뒤에 전투 화면·대화창 안내를 붙이는데, 그 안내의 «veil=SF·미니멀»·«몬스터 대치» 같은 낱말이
 * 요청 글로 읽혀 «용사가 숲 너머 동굴의 마물을…» 판타지 모험이 우주 정거장 세계(네온 거리·달 기지)로 지어졌다(2026-11-23 mvp-map-quality 실측,
 * 후 측정 JRPG·회상 스토리 둘 다 sf_station). 첫 화면 지시문이 아니면 의도 메모만 뗀 글 그대로.
 */
export function worldRequestWords(task: string): string {
  const own = withoutIntentNote(task);
  const lines = own.split("\n");
  const intentIdx = lines.findIndex((l) => l.startsWith("사용자 의도:"));
  if (intentIdx < 0) return own;
  const intentParts: string[] = [lines[intentIdx]!.slice("사용자 의도:".length).trim()];
  for (let i = intentIdx + 1; i < lines.length; i++) {
    if (!lines[i]!.trim()) break;
    intentParts.push(lines[i]!);
  }
  const genreLine = lines.find((l) => l.startsWith("선택한 시작 장르:"));
  const genreRaw = genreLine ? genreLine.slice("선택한 시작 장르:".length).trim() : "";
  const dashIdx = genreRaw.indexOf(" —");
  const genre = (dashIdx >= 0 ? genreRaw.slice(0, dashIdx) : genreRaw).trim();
  return [intentParts.join("\n").trim(), genre].filter(Boolean).join("\n");
}

/** 구성기 세계(world.ts)의 게임이면 장소는 build_places 가 짓는다 — 모델이 칸을 설계하는 장소 카드(실내·마을·던전·거리)와 짓기 동사는 처음부터 싣지 않는다. */
export function composedWorldFor(project: Project, projectKey: string | undefined, task: string | undefined): boolean {
  return isComposedWorld(worldForRequest(project, projectKey, task));
}
