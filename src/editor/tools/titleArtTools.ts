// editor/tools/titleArtTools.ts
// 타이틀 키아트 한 번에 만들기: (프리셋 또는 자유 설명) → 그림 생성 → 효과 맞춤 → 등록 → set_title_screen.
// 프리셋이 없으면 자유 모드 — 설명만으로 그림을 만들고, 비전 모델이 그림을 보고 효과 종류와 자리를 고른다.
// 실제 생성은 세션(assistantSession)이 맡는다 — 이 툴은 인자 검사와 ui-required 핸드오프만 한다.
import { findTitleOpeningPreset, TITLE_OPENING_PRESETS, type TitleOpeningPreset } from "@/project/titleEffects";
import { imageGenerationHandoffRefusedError } from "@/editor/imageGenerationNotice";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

export const TITLE_ART_TOOL = "generate_title_art";

const PROMPT_MIN_LENGTH = 4;
export type TitleArtRequest = {
  /** 없으면 자유 모드: 구도 지시 없이 설명대로 그리고, 효과는 그림을 보고 고른다. */
  readonly preset?: TitleOpeningPreset;
  readonly prompt: string;
  readonly name: string;
  readonly title?: string;
  readonly logoSubtitle?: string;
  /** 작품 고유 화풍(기법 문장)·주 광원·팔레트. 있으면 기본 '애니 키아트' 문장을 대체한다. */
  readonly artStyle?: string;
  readonly light?: string;
  readonly palette?: string;
};

function optionalText(args: Record<string, unknown>, key: string, max: number): string | undefined {
  const value = args[key];
  if (value === undefined) return undefined;
  if (typeof value !== "string" || value.length > max) {
    throw new ToolError(`${key}는 ${max}자 이하의 문자열이어야 합니다.`, { code: "invalid-args" });
  }
  return value.trim() || undefined;
}

/** 툴·편집기 버튼이 같은 검사를 쓰게 하는 순수 준비 함수. */
export function prepareTitleArtRequest(args: Record<string, unknown>): TitleArtRequest {
  const presetId = args.preset === undefined || args.preset === "" || args.preset === "free" ? undefined : args.preset;
  const preset = presetId === undefined ? undefined : typeof presetId === "string" ? findTitleOpeningPreset(presetId) : undefined;
  if (presetId !== undefined && !preset) {
    throw new ToolError(`preset은 비우거나(자유 모드) ${TITLE_OPENING_PRESETS.map(entry => entry.id).join("/")} 중 하나여야 합니다.`, { code: "invalid-args" });
  }
  const rawPrompt = args.prompt === undefined ? "" : args.prompt;
  if (typeof rawPrompt !== "string" || rawPrompt.length > 2000) {
    throw new ToolError("prompt는 2000자 이하의 문자열이어야 합니다.", { code: "invalid-args" });
  }
  const prompt = rawPrompt.trim();
  if (!preset && prompt.length < PROMPT_MIN_LENGTH) {
    throw new ToolError(`프리셋 없이 만들려면 prompt에 장면을 ${PROMPT_MIN_LENGTH}자 이상 적어야 합니다.`, { code: "invalid-args" });
  }
  if (prompt.length > 0 && prompt.length < PROMPT_MIN_LENGTH) {
    throw new ToolError(`prompt는 비우거나 ${PROMPT_MIN_LENGTH}자 이상이어야 합니다.`, { code: "invalid-args" });
  }
  const title = optionalText(args, "title", 60);
  const logoSubtitle = optionalText(args, "logoSubtitle", 60);
  const name = optionalText(args, "name", 120) ?? `타이틀 키아트: ${preset ? preset.label : prompt.slice(0, 40)}`;
  const artStyle = optionalText(args, "artStyle", 400), light = optionalText(args, "light", 240), palette = optionalText(args, "palette", 240);
  return { ...(preset ? { preset } : {}), prompt, name, ...(title ? { title } : {}), ...(logoSubtitle ? { logoSubtitle } : {}), ...(artStyle ? { artStyle } : {}), ...(light ? { light } : {}), ...(palette ? { palette } : {}) };
}

/**
 * 키아트 프롬프트. 프리셋이 있으면 효과 좌표(빛 방향·칼날 선·물·안개 띠)에 맞춘 구도를 지시하고,
 * 자유 모드면 작가 설명이 곧 장면이다(효과는 생성 뒤 그림을 보고 고른다).
 * 4:3 무대에 cover 로 깔리므로 중요한 것은 가운데 4:3 안에 둔다.
 */
export function buildTitleArtPrompt(request: Pick<TitleArtRequest, "preset" | "prompt"> & Partial<Pick<TitleArtRequest, "artStyle" | "light" | "palette">>): string {
  const brief = request.prompt.replace(/\s+/gu, " ").trim();
  const preset = request.preset;
  return [
    "Create exactly one 16:9 key-art background for the title screen of a 2D fantasy JRPG.",
    ...(preset
      ? [
        `Scene: ${preset.scene}.`,
        ...(brief ? [`Author's brief (follow it where it does not contradict the layout): ${JSON.stringify(brief)}.`] : []),
        `Layout (percent of the image, measured from the top-left): ${preset.layout}`,
      ]
      : [
        `Scene (the author's own words; follow them faithfully): ${JSON.stringify(brief)}.`,
        "Give the picture at least one clear light source (sun, moon, lamps, crystals or fire) and some atmosphere (haze, water, drifting particles) so it can be animated subtly.",
      ]),
    "The screen is cropped to the central 4:3 area, so keep every important subject away from the outer left and right edges, and let the scenery continue seamlessly to both edges. Keep the left third calmer so a menu stays readable, and keep the top-left quarter free of busy detail for the game logo. Achieve this only with the scene itself (open sky, shadowed foliage, distant haze); never paint a dark box, panel, vignette band or placeholder there.",
    "The layout percentages are composition guidance only: do not draw grid lines, guides, rulers, frames or any overlay on the picture.",
    "The picture must be about THIS story: put the protagonist or the story's emblem (and its signature light source) in the lower-right two thirds as the focal point, not an empty generic landscape of ruins, castles and mist.",
    ...(request.light ? [`Main light: ${request.light}.`] : []),
    ...(request.palette ? [`Palette: ${request.palette}.`] : []),
    request.artStyle
      ? `Rendering technique (follow exactly, this is the game's own look, not generic anime art): ${request.artStyle}. Avoid photographic rendering and 3D-rendered surfaces. Avoid generic fantasy-wallpaper signs: glowing floating particles everywhere, symmetrical hero silhouette on a cliff, teal-and-orange haze.`
      : "Render it as rich modern 16-bit/32-bit pixel art key visual (SNES/GBA/Sea of Stars RPG craft): crisp intentional pixel clusters, atmospheric dithered lighting, coherent foreground and distant haze that harmonizes naturally with pixel-art RPG maps and sprites. Avoid photographic rendering, smooth airbrushed gradients, and 3D-rendered surfaces.",
    "Do not add any text, letters, logos, titles, watermarks, signatures, menus, buttons, borders or letterboxing.",
  ].join("\n\n");
}

const generateTitleArt: ToolDefinition = {
  name: TITLE_ART_TOOL,
  description:
    "타이틀 키아트를 이미지 모델로 만들어 배경으로 걸고, 프리셋의 빛내림·빛 알갱이·칼날 반사광·물결·안개와 로고/메뉴 질감을 한 번에 적용한다. "
    + "preset 이 구도(빛 방향·칼 위치)를 정하고, 생성 뒤 비전 모델이 그림을 보고 효과 좌표(해·칼날·강·안개)를 실제 그림에 맞춘다. "
    + "preset 을 비우면 자유 모드: prompt(필수) 대로 그리고, 비전 모델이 그림을 보고 어울리는 효과 종류와 자리를 고른다. 효과만 바꿀 때는 set_title_screen.",
  mode: "read",
  parameters: {
    type: "object",
    additionalProperties: false,
    properties: {
      preset: { type: "string", enum: TITLE_OPENING_PRESETS.map(entry => entry.id), description: `비우면 자유 모드. ${TITLE_OPENING_PRESETS.map(entry => `${entry.id}=${entry.label}`).join(", ")}` },
      prompt: { type: "string", maxLength: 2000, description: "장면 설명. 프리셋이 있으면 선택(더할 설명), 자유 모드면 필수. 글자는 넣지 않는다." },
      title: { type: "string", maxLength: 60 },
      logoSubtitle: { type: "string", maxLength: 60 },
      name: { type: "string", maxLength: 120 },
      artStyle: { type: "string", maxLength: 400, description: "작품 고유 화풍(기법 문장). 오프닝 컷과 동일하게." },
      light: { type: "string", maxLength: 240 },
      palette: { type: "string", maxLength: 240 },
      candidates: { type: "integer", minimum: 1, maximum: 3, description: "후보 수. 2~3이면 독립 판정자가 고른다." },
    },
  },
  run(_project, args): ToolExecResult {
    // 인자 검증은 그대로 한다 — 잘못된 요청은 그림이 없다는 사실과 다른 이유다.
    prepareTitleArtRequest(args);
    throw imageGenerationHandoffRefusedError(TITLE_ART_TOOL,
      "타이틀 키아트는 지금 환경에서 생성할 수 없습니다. 대신 upsert_resource 로 그림을 등록해 set_title_screen 으로 걸거나, 사용자에게 그림 생성을 요청하세요.");
  },
};

export const TITLE_ART_TOOLS: readonly ToolDefinition[] = [generateTitleArt];
