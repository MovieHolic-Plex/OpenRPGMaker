/** @vitest-environment happy-dom */
import { describe, expect, it } from "vitest";
import {
  WELCOME_FEATURED_POSTER_CARDS,
  WELCOME_GENRE_CHECKLIST_LINES,
  WELCOME_GENRE_PRESETS,
  WELCOME_HIDDEN_POSTER_CARDS,
  WELCOME_INSPIRATION_MINIS,
  WELCOME_MORE_WORLDS,
  WELCOME_POSTER_CARDS,
  WELCOME_STARTER_TEMPLATES,
  buildWelcomeFreeTextPrompt,
  buildWelcomeGenrePresetPrompt,
  officialGenrePackIdForWelcomePreset,
  welcomeFreeTextDisplayText,
  welcomeGenrePresetById,
  welcomeGenrePresetDisplayText,
} from "@/editor/welcomeGenrePresets";
import type { GameDesignBrief } from "@/project/gameDesignBrief";
import { flagshipBeatManifestForChoice, formatFlagshipExemplarPrompt } from "@/project/flagship/beats";
import { GENRE_PACK_IDS } from "@/project/genrePackId";

describe("welcomeGenrePresets", () => {
  it("exposes eight genre chips including story-cutscene and action-rpg", () => {
    expect(WELCOME_GENRE_PRESETS).toHaveLength(8);
    expect(welcomeGenrePresetById("monster-collect")?.label).toBe("몬스터 수집");
    expect(WELCOME_GENRE_PRESETS.every((p) => !/포켓몬|디지몬|스타듀/.test(p.label))).toBe(true);
    expect(welcomeGenrePresetById("horror-gallery")?.label).toContain("갤러리");
    expect(welcomeGenrePresetById("school-horror")?.label).toContain("학교");
    expect(welcomeGenrePresetById("story-cutscene")?.label).toContain("회상");
  });

  it("maps UI variants onto the exact persisted packs", () => {
    expect(Object.fromEntries(WELCOME_GENRE_PRESETS.map((preset) => [
      preset.id,
      officialGenrePackIdForWelcomePreset(preset.id),
    ]))).toEqual({
      "action-rpg": "action-rpg",
      "monster-collect": "monster-collect",
      "partner-raise": "monster-collect",
      "farm-life": "farm-life",
      "adventure-jrpg": "adventure-jrpg",
      "story-cutscene": "story-cutscene",
      "horror-gallery": "horror-chase",
      "school-horror": "horror-chase",
    });
  });

  it("horror and story chips force template tools in prompts", () => {
    const gallery = buildWelcomeGenrePresetPrompt(welcomeGenrePresetById("horror-gallery")!);
    expect(gallery).toContain("make_gallery_room");
    expect(gallery).toContain("필수 템플릿 툴");
    // 실내(전시실·화실) 벽 시공 — 2026-09-24 갤러리 r3: 바닥 fill_region 만 반복해 방이 빈 판이었다.
    expect(gallery).toContain("place_concept");
    expect(gallery).toContain("get_concept_facility");
    const school = buildWelcomeGenrePresetPrompt(welcomeGenrePresetById("school-horror")!);
    expect(school).toContain("make_horror_loop");
    expect(school).toContain("make_chase_scene");
    const story = buildWelcomeGenrePresetPrompt(welcomeGenrePresetById("story-cutscene")!);
    expect(story).toContain("script_cutscene_preset");
  });

  it("school-horror 기획 지시가 추격·은신·암호 도구를 첫 요청에 노출한다", async () => {
    const { mentionedToolSchemas } = await import("@/ai/planToolExposure");
    const preset = welcomeGenrePresetById("school-horror")!;
    const answer = (text: string) => ({ question: "q", label: "항목", text, source: "user" as const });
    const prompt = buildWelcomeGenrePresetPrompt(preset, {
      version: 1,
      presetId: "school-horror",
      summary: "폐저택에서 쫓아오는 술래를 피해 열쇠로 탈출",
      answers: {
        experience: answer("직접 쫓아오는 존재"),
        activity: answer("도주하고 숨기"),
        progression: answer("열쇠를 찾아 구역별로 통과"),
        detail: answer("가까운 안전 지점에서 재개"),
        scope: answer("짧은 한 구역과 결말까지"),
      },
    });
    expect(prompt).toContain("hidingSpots");
    expect(prompt).toContain("compile_puzzle");
    expect(prompt).toContain("place_concept");
    expect(prompt).not.toContain("set_life_flower");
    const names = (mentionedToolSchemas(prompt) as { function: { name: string } }[]).map((tool) => tool.function.name);
    expect(names).toEqual(expect.arrayContaining(["make_chase_scene", "compile_puzzle", "place_concept", "place_door"]));
  });

  it("free-text gallery intent injects make_gallery_room", () => {
    const prompt = buildWelcomeFreeTextPrompt("이브 갤러리 조사 호러 맵");
    expect(prompt).toContain("make_gallery_room");
  });

  it("일반 switch·선택지 컷신·엔딩을 장르 프리셋으로 오인하지 않는다", () => {
    const prompt = buildWelcomeFreeTextPrompt("switch ending_flag와 선택지 컷신으로 진엔딩을 만든다");
    expect(prompt).not.toContain("script_cutscene_preset");
    expect(prompt).not.toContain("make_horror_loop");
    expect(prompt).toContain("switch ending_flag");
  });

  it("builds preset prompts with shared checklist and no-commit guard", () => {
    const preset = welcomeGenrePresetById("farm-life");
    expect(preset).toBeTruthy();
    const prompt = buildWelcomeGenrePresetPrompt(preset!);
    expect(prompt).toContain(preset!.label);
    expect(prompt).toContain("지금 열려 있는 프로젝트에 이어서 작업한다");
    for (const line of WELCOME_GENRE_CHECKLIST_LINES) {
      expect(prompt).toContain(line.slice(0, 12));
    }
  });

  it("first-build chips carry only the opening beats of the flagship beat sheet (no finale next to the MVP line)", () => {
    for (const id of ["monster-collect", "partner-raise", "adventure-jrpg", "story-cutscene"] as const) {
      const manifest = flagshipBeatManifestForChoice(id)!;
      const prompt = buildWelcomeGenrePresetPrompt(welcomeGenrePresetById(id)!);
      const beatLines = prompt.split("\n").filter((line) => line.startsWith("  - ["));
      expect(beatLines.length).toBeGreaterThan(0);
      expect(beatLines.length).toBeLessThan(manifest.beats.length);
      expect(beatLines.join("\n")).not.toMatch(/엔딩|결전|최종|챔피언 전당/u);
      expect(formatFlagshipExemplarPrompt(manifest).split("\n").filter((line) => line.startsWith("  - ["))).toHaveLength(manifest.beats.length);
    }
  });

  it("builds free-text prompts with user intent", () => {
    const prompt = buildWelcomeFreeTextPrompt("  고양이 카페 RPG  ");
    expect(prompt).toContain("고양이 카페 RPG");
    expect(prompt).toContain("지금 열려 있는 프로젝트에 이어서 작업한다");
  });

  it("말풍선용 보이는 문장에는 사용자가 고른 것만 담고 내부 지시는 싣지 않는다", () => {
    // Break: 보이는 문장이 프롬프트 전문이면 첫 사용자가 체크리스트·「한국어로 진행하고…」를 자기 말로 본다.
    expect(welcomeFreeTextDisplayText("  숲속 마을에서 고양이 찾기  ")).toBe("숲속 마을에서 고양이 찾기");
    const preset = welcomeGenrePresetById("adventure-jrpg")!;
    const brief: GameDesignBrief = {
      version: 1,
      presetId: "adventure-jrpg",
      summary: "경험: 누군가를 구하기 위해\r\n행동: 탐험\n진행: 레벨\n세부: 세부\n범위: 시작 마을과 첫 의뢰 (추천안)",
      answers: {
        experience: { question: "q", label: "경험", text: "누군가를 구하기 위해", source: "user" },
        activity: { question: "q", label: "행동", text: "탐험", source: "user" },
        progression: { question: "q", label: "진행", text: "레벨", source: "user" },
        detail: { question: "q", label: "세부", text: "세부", source: "user" },
        scope: { question: "q", label: "범위", text: "시작 마을과 첫 의뢰", source: "recommended" },
      },
    };
    // 인터뷰 답이 말풍선에 다 보여야 한다 — 첫 답·범위만 24자로 잘라 보이면 「인터뷰가 안 넘어갔다」로 읽힌다.
    expect(welcomeGenrePresetDisplayText(preset, brief)).toBe(
      `${preset.label} · 확정한 게임 기획\n경험: 누군가를 구하기 위해\n행동: 탐험\n진행: 레벨\n세부: 세부\n범위: 시작 마을과 첫 의뢰 (추천안)`,
    );
    const long = welcomeGenrePresetDisplayText(preset, { ...brief, summary: "가".repeat(2000) });
    expect(long.length).toBeLessThan(700);
    expect(long.endsWith("…")).toBe(true);
    const withoutBrief = welcomeGenrePresetDisplayText(preset);
    expect(withoutBrief.startsWith(preset.label)).toBe(true);
    expect(withoutBrief).not.toContain("\n");
    for (const shown of [withoutBrief, welcomeGenrePresetDisplayText(preset, brief)]) {
      expect(shown).not.toContain("한국어로 진행하고");
      expect(shown).not.toContain("체크리스트");
      expect(shown).not.toContain("장르 프리셋:");
    }
  });

  it("exposes smaller secondary inspiration strip entries", () => {
    expect(WELCOME_INSPIRATION_MINIS.length).toBeGreaterThanOrEqual(6);
    expect(WELCOME_INSPIRATION_MINIS[0]?.thumb).toContain("/assets/generated/welcome/mini-");
    expect(WELCOME_INSPIRATION_MINIS.every((m) => m.intent.trim().length > 0)).toBe(true);
  });

  it("renders every preset as a poster and anchors each pack once", () => {
    expect(WELCOME_POSTER_CARDS.map((card) => card.preset.id))
      .toEqual(expect.arrayContaining(WELCOME_GENRE_PRESETS.map((preset) => preset.id)));
    expect(WELCOME_POSTER_CARDS).toHaveLength(WELCOME_GENRE_PRESETS.length);
    expect(WELCOME_FEATURED_POSTER_CARDS.map((card) => card.preset.id)).toEqual([
      "monster-collect",
      "story-cutscene",
      "adventure-jrpg",
    ]);
    expect(WELCOME_HIDDEN_POSTER_CARDS.map((card) => card.preset.id)).toEqual([
      "horror-gallery",
      "school-horror",
      "farm-life",
      "partner-raise",
      "action-rpg",
    ]);

    const anchors = WELCOME_POSTER_CARDS.map((card) => card.packAnchor).filter((packId) => packId !== null);
    expect([...anchors].sort()).toEqual([...GENRE_PACK_IDS].sort());

    expect(WELCOME_FEATURED_POSTER_CARDS[0]).toMatchObject({ title: "몬스터 수집", featured: true });
    expect(WELCOME_HIDDEN_POSTER_CARDS[0]).toMatchObject({
      reference: "이브 같은",
      title: "갤러리 호러",
      featured: false,
    });
    expect(WELCOME_HIDDEN_POSTER_CARDS[1]).toMatchObject({
      reference: "아오오니 같은",
      title: "학교 호러",
      featured: false,
    });
    for (const card of WELCOME_POSTER_CARDS) {
      expect(card.title.trim().length).toBeGreaterThan(0);
      expect(card.title).not.toContain("같은");
    }
  });

  it("non-flashback story-cutscene brief does not inject /goal, 회상 스토리, 메멘토, or 시타마치", () => {
    const preset = welcomeGenrePresetById("story-cutscene")!;
    const ans = (text: string) => ({ question: "q", label: "항목", text, source: "user" as const });
    const prompt = buildWelcomeGenrePresetPrompt(preset, {
      version: 1,
      presetId: "story-cutscene",
      summary: "컨셉: 한양 골목 점집 개업기 — 조선에 떨어진 서양 마법사의 점집 운영\n타일셋: joseon_baram",
      concept: { slug: "joseon-shop-123456", title: "한양 골목 점집 개업기", hook: "조선에 떨어진 서양 마법사의 점집 운영" },
      answers: {
        experience: ans("조선에 떨어진 서양 마법사의 점집 개업기"),
        activity: ans("손님 점괘 보기와 재료 모으기"),
        progression: ans("손님 세 명의 사연을 해결"),
        detail: ans("한양 저잣거리 점집"),
        scope: ans("첫 하루 개업 구간"),
      },
    });
    expect(prompt.startsWith("장르 프리셋:")).toBe(true);
    expect(prompt).not.toMatch(/^\/goal\s/u);
    expect(prompt).not.toContain("회상 스토리");
    expect(prompt).not.toContain("메멘토");
    expect(prompt).not.toContain("시타마치");
    expect(prompt).not.toContain("기억의 길");
    expect(prompt).not.toContain("뼈대 이벤트 id");

    // 일상적 "기억" 표현("손님 취향을 기억하며")을 회상/메멘토 요청으로 오인하지 않는다.
    const cafePrompt = buildWelcomeGenrePresetPrompt(preset, {
      version: 1,
      presetId: "story-cutscene",
      summary: "사용자 문장: 손님 취향을 기억하며 카페를 운영하는 일상 게임",
      answers: {
        experience: ans("손님 취향을 기억하며 카페를 운영하는 일상 게임"),
        activity: ans("주문 받기와 레시피 기록"),
        progression: ans("단골 손님 세 명과 친해지기"),
        detail: ans("골목 카페"),
        scope: ans("첫 영업일"),
      },
    });
    expect(cafePrompt).not.toContain("회상 스토리");
    expect(cafePrompt).not.toContain("메멘토");
  });

  it("second-tier worlds all carry free-text intent and art", () => {
    expect(WELCOME_MORE_WORLDS.length).toBe(WELCOME_INSPIRATION_MINIS.length + WELCOME_STARTER_TEMPLATES.length);
    expect(new Set(WELCOME_MORE_WORLDS.map((world) => world.id)).size).toBe(WELCOME_MORE_WORLDS.length);
    for (const world of WELCOME_MORE_WORLDS) {
      expect(world.intent.trim().length).toBeGreaterThan(0);
      expect(world.thumb).toContain("/assets/generated/welcome/");
    }
  });
});
