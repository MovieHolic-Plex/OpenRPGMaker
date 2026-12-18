// 고수준 오프닝 연출 도구(compose_opening) — 폴른 스타급 480×270 풀스크린 멀티레이어 오프닝을 1회 호출로 조립한다.
//
// 왜 필요한가(2026-11-27 실측 진단):
// 1) 저수준 도구 15~20회로 픽셀 좌표·앵커·키프레임을 손으로 맞추면 모델이 좌표/경고에 매달려 연출이 망가진다.
// 2) 384×216 pixelGrid 는 960×540 화면에서 정수 2배(768×432)로 줄어들어 사방 36%가 검은 테두리가 되고,
//    64색 RGB 양자화가 생성 CG·파노라마의 색감을 뭉개 버린다.
// 3) fallenStarOpening.ts 의 검증된 공식 — 480×270 + upscale:"nearest"(960×540 정확 2배 꽉 채움, 원색 보존),
//    4겹 시차 파노라마(tiled), 부드러운 Ken Burns 카메라, 박자(BPM) 기준 자막·효과음·전환 — 를
//    단일 선언형 도구로 제공해 고성능·중간 모델 모두 1회 호출로 완성도 높은 오프닝을 뽑게 한다.
import { STARTER_TITLE_BGM_ID } from "@/assets/bgmStarterTracks";
import { keepOpeningStage, type CinematicScene, type CinematicSequence } from "@/project/cinematicSettings";
import {
  shouldUseVerticalWriting,
  validateOpeningAnimatic,
  type AnimaticAudioCue,
  type AnimaticCamera,
  type AnimaticClip,
  type AnimaticFontPreset,
  type AnimaticGround,
  type AnimaticKey,
  type AnimaticLayer,
  type AnimaticPaper,
  type AnimaticParticlePreset,
  type AnimaticRegionLoop,
  type AnimaticScanlines,
  type AnimaticTextBackdrop,
  type AnimaticTextReveal,
  type AnimaticWritingMode,
  type OpeningAnimatic,
} from "@/project/openingAnimatic";
import {
  buildExtendedDirectorTemplate,
  EXTENDED_DIRECTOR_TEMPLATES,
  type CreditLineInput,
  type ExtendedDirectorTemplate,
  type TacticalRouteInput,
} from "./openingExtendedTemplates";
import {
  buildLibraryDirectorTemplate,
  isLibraryDirectorTemplate,
  LIBRARY_DIRECTOR_TEMPLATES,
} from "./openingLibraryTemplates";
import { adaptAnimaticStage, normalizeCustomLayer, resolveOpeningStageSize } from "./openingStageAdapt";
import { openingMapViewCrop, openingMapViewResourceId } from "@/project/openingMapView";
import type { GameMap, Project } from "@/project/types";
import { catalogLookup, hasOpeningImage } from "./cinematicTools";
import { ToolError, type JsonSchema, type ToolDefinition, type ToolExecResult } from "./types";

const STAGE_W = 480;
const STAGE_H = 270;
const CX = STAGE_W / 2;
const CY = STAGE_H / 2;
const DEFAULT_LETTERBOX = 0.12;
const DEFAULT_CAPTION_COLOR = "#fff0dc";

export const DIRECTOR_TEMPLATES = [
  "custom",
  "key-cg",
  "diorama",
  "before-after",
  "living-still",
  "split-panels",
  "kinetic-beat",
  ...EXTENDED_DIRECTOR_TEMPLATES,
  ...LIBRARY_DIRECTOR_TEMPLATES,
  "map-tour",
  "title-card",
  "day-sky",
  "sunset-sky",
  "night-sky",
  "cloud-sea",
  "mountains",
  "sea",
] as const;
export type DirectorTemplate = (typeof DIRECTOR_TEMPLATES)[number];

export const DIRECTOR_MOODS = ["dark", "noir", "warm", "dusk", "bright"] as const;
export type DirectorMood = (typeof DIRECTOR_MOODS)[number];

export const DIRECTOR_MOTIONS = [
  "pan-right",
  "pan-left",
  "tilt-down",
  "tilt-up",
  "zoom-in",
  "zoom-out",
  "drift",
  "still",
] as const;
export type DirectorMotion = (typeof DIRECTOR_MOTIONS)[number];

export const DIRECTOR_FX = [
  "stars",
  "meteors",
  "petals",
  "snow",
  "rain",
  "sparks",
  "dust",
  "shaft",
  "glow",
  "flash-hit",
  "shake",
  "night-tint",
  "dawn-tint",
  "sepia-tint",
] as const;
export type DirectorFx = (typeof DIRECTOR_FX)[number];

export const DIRECTOR_SFX = ["none", "bell", "gong", "impact", "magic", "sword", "hit"] as const;
export type DirectorSfx = (typeof DIRECTOR_SFX)[number];

const SFX_RESOURCE: Record<Exclude<DirectorSfx, "none">, { id: string; dur: number; vol: number }> = {
  bell: { id: "cc0-se-osx-bell-01", dur: 2200, vol: 0.72 },
  gong: { id: "cc0-se-osx-gong-01", dur: 2600, vol: 0.75 },
  impact: { id: "cc0-se-osx-explosion", dur: 1800, vol: 0.78 },
  magic: { id: "cc0-se-ors-spell-01", dur: 1600, vol: 0.68 },
  sword: { id: "cc0-se-orp-battle-sword-unsheathe", dur: 1400, vol: 0.72 },
  hit: { id: "cc0-se-osx-hit-01", dur: 1100, vol: 0.72 },
};

const TRANSITION_KINDS = ["fade", "dither", "flash", "cut", "wipe-left", "wipe-right", "iris"] as const;
type DirectorTransition = (typeof TRANSITION_KINDS)[number];

export interface DirectorSplitPanelInput {
  readonly resourceId?: string;
  readonly label?: string;
  readonly accentColor?: string;
  readonly tintColor?: string;
  readonly slideFrom?: "left" | "right" | "top" | "bottom";
  readonly sampling?: "linear" | "nearest";
}

export interface DirectorLivingRegionInput {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
  readonly mode: "palette-cycle" | "scroll-x" | "scroll-y";
  readonly colors?: readonly string[];
  readonly pixels?: number;
  readonly everyTicks?: number;
}

export interface DirectorGlowSpotInput {
  readonly x: number;
  readonly y: number;
  readonly width?: number;
  readonly height?: number;
  readonly color?: string;
  readonly pattern?: "pulse" | "flicker";
}

export type DirectorCameraFocusPoint = {
  /** Normalized horizontal focus target 0..1 (0 = left edge, 0.5 = center, 1 = right edge). */
  readonly x: number;
  /** Normalized vertical focus target 0..1 (0 = top edge, 0.5 = center, 1 = bottom edge). */
  readonly y: number;
  /** Zoom level 1.01..2.0 (border-safe clamping guarantees 0px black edges). */
  readonly zoom: number;
};

export type DirectorCameraFocusInput = {
  readonly from: DirectorCameraFocusPoint;
  readonly to: DirectorCameraFocusPoint;
  readonly ease?: "linear" | "ease-in" | "ease-out" | "ease-in-out";
};

export type DirectorEditorialTextInput = {
  /** 1-4 concise poetic/editorial lines. For vertical CJK each line becomes an RTL column. */
  readonly lines: readonly string[];
  /** 'auto' (default) = vertical RTL for CJK, horizontal editorial serif for Latin/European/other scripts. */
  readonly writingMode?: AnimaticWritingMode;
  readonly font?: AnimaticFontPreset;
  /** Normalized 0..1 anchor point inside the frame negative space. */
  readonly anchor?: { readonly x: number; readonly y: number };
  readonly align?: "left" | "center" | "right";
  /** 'ink' = dark espresso ink + warm cream halo (bright skies); 'ivory' = warm ivory + dark ink halo (dusk/night). */
  readonly tone?: "ink" | "ivory";
  readonly reveal?: AnimaticTextReveal;
  readonly stepMs?: number;
  /** Font size in 480×270 reference units (auto-scaled to stage width×height). */
  readonly fontSize?: number;
  readonly accentRule?: boolean;
  readonly accentColor?: string;
  readonly appearAtMs?: number;
  /** Optional readability backing behind text when the background art is busy ('none' default, 'wash' soft watercolor mist, 'paper-strip' feathered translucent washi ribbon, 'frosted-pill' rounded veil). Leave 'none' on calm open skies. */
  readonly backdrop?: AnimaticTextBackdrop;
  readonly backdropColor?: string;
  readonly backdropOpacity?: number;
  /** Optional explicit backdrop unroll/bloom duration in ms (80..6000; default auto-tracks glyph reveal). */
  readonly backdropRevealMs?: number;
  /** Optional edge feather softness 0..1 (0 = crisp edge, 0.5 = default washi feather, 1 = wide airy mist). */
  readonly backdropFeather?: number;
  /** Optional backdrop margin/size scale 0.4..2.0 (default 1.0). */
  readonly backdropPadding?: number;
};

export type DirectorTitleStyle = "scrim" | "airy-serif";

export interface DirectorShotInput {
  readonly id?: string;
  /** Optional when layers[] is provided (defaults to "custom"). */
  readonly template?: DirectorTemplate;
  readonly mood?: DirectorMood;
  readonly durationMs?: number;
  readonly resourceId?: string;
  /** Story-specific headlines, camera names, card labels, or glitch text for templates. */
  readonly labels?: readonly string[];
  /** Custom stage background #RRGGBB override (for custom shots or remixing templates). */
  readonly background?: string;
  /** Full freeform AnimaticLayer[] for template:"custom" in native stage width×height coordinates. */
  readonly layers?: readonly Partial<AnimaticLayer>[];
  /** Hybrid remix layers appended on top of ANY template in native stage width×height coordinates. */
  readonly extraLayers?: readonly Partial<AnimaticLayer>[];
  /** Optional custom camera track/shake override in native stage coordinates. */
  readonly camera?: AnimaticCamera;
  /** Optional paper/substrate overlay override (parchment|notebook|woodcut|halftone|blueprint|film-sprocket|newspaper|hanji|radar). */
  readonly paper?: AnimaticPaper;
  /** Optional Mode-7 scrolling perspective ground override (snow|desert|grid|water|road|ocean|starfield). */
  readonly ground?: AnimaticGround;
  /** Optional CRT/VHS scanlines override. */
  readonly scanlines?: AnimaticScanlines;
  /** diorama: transparent foreground layer moving faster in parallax. */
  readonly foregroundResourceId?: string;
  /** diorama: midground silhouette layer (tinted or raw). */
  readonly silhouetteResourceId?: string;
  /** before-after: target image revealed over resourceId. */
  readonly afterResourceId?: string;
  /** before-after: normalized reveal moment 0.2..0.8 (default 0.48). */
  readonly revealAt?: number;
  /** living-still: optional animated sub-region (palette-cycle / scroll). */
  readonly livingRegion?: DirectorLivingRegionInput;
  /** living-still: optional localized flicker/pulse light glow. */
  readonly glowSpot?: DirectorGlowSpotInput;
  /** living-still: multiple independent flicker/pulse light spots (windows, lanterns). */
  readonly glowSpots?: readonly DirectorGlowSpotInput[];
  /** split-panels: 2..4 sequential manga/comic panels. */
  readonly panels?: readonly DirectorSplitPanelInput[];
  /** split-panels: diagonal panel slant in stage pixels (default 18). */
  readonly slant?: number;
  /** kinetic-beat / diorama: primary accent hex color. */
  readonly accentColor?: string;
  /** map-tour: seamless zoom-in match-cut into author_opening_stage. */
  readonly matchCut?: boolean;
  /** tactical-map: character bust pinned beside the campaign routes. */
  readonly portraitResourceId?: string;
  /** tactical-map: marching routes with progressive arrows. */
  readonly routes?: readonly TacticalRouteInput[];
  /** crt-terminal: sequential terminal log lines. */
  readonly logLines?: readonly string[];
  /** crt-terminal: impact stamp text (default CLASSIFIED). */
  readonly stampText?: string;
  /** long-march: film-style opening credit cards in negative space. */
  readonly credits?: readonly CreditLineInput[];
  /** poem-drop: 1-2 poetic lines over silence before the vertical drop. */
  readonly poemLines?: readonly string[];
  readonly mapId?: string;
  readonly focus?: { readonly x: number; readonly y: number };
  readonly motion?: DirectorMotion;
  /** Subject-focused normalized 0..1 camera glide with mathematically guaranteed 0px black border clamping. */
  readonly cameraFocus?: DirectorCameraFocusInput;
  /** Restrained negative-space multilingual editorial text (auto vertical CJK / horizontal Latin + per-glyph fade). */
  readonly editorialText?: DirectorEditorialTextInput;
  readonly fx?: readonly DirectorFx[];
  readonly sfx?: DirectorSfx;
  readonly transition?: DirectorTransition;
  readonly captions?: readonly string[];
  readonly captionColor?: string;
  readonly title?: string;
  readonly subtitle?: string;
  /** 'scrim' (default dark band) or 'airy-serif' (no dark box; serif + delicate gold hairline & diamond for watercolor skies). */
  readonly titleStyle?: DirectorTitleStyle;
  /** Optional spaced secondary/English/romaji title under the hairline in 'airy-serif' mode. */
  readonly titleEn?: string;
  /** Ink tone for 'airy-serif' title: 'ink' (bright sky, default) or 'ivory' (dark/dusk sky). */
  readonly titleTone?: "ink" | "ivory";
  /** Optional normalized 0..1 vertical center for 'airy-serif' title block (default 0.30). */
  readonly titleY?: number;
  /** Optional readability backing behind 'airy-serif' title heading when sky/art behind it is visually busy ('none' default, 'wash', 'paper-strip', 'frosted-pill'). */
  readonly titleBackdrop?: AnimaticTextBackdrop;
  readonly titleBackdropColor?: string;
  readonly titleBackdropOpacity?: number;
  readonly titleBackdropRevealMs?: number;
  readonly titleBackdropFeather?: number;
  readonly titleBackdropPadding?: number;
}

type CamSpec = {
  readonly camera: AnimaticCamera;
  readonly minX: number;
  readonly maxX: number;
  readonly minY: number;
  readonly maxY: number;
};

function snapToBeats(ms: number, beatMs: number): number {
  const beats = Math.max(4, Math.min(16, Math.round(ms / beatMs)));
  return Math.max(3000, Math.min(15000, Math.round(beats * beatMs)));
}

function defaultDurationMs(shot: DirectorShotInput, beatMs: number): number {
  const minMs = shot.template === "kinetic-beat" ? 800 : 1200;
  const captionChars = (shot.captions ?? []).reduce((n, line) => n + Array.from(line.trim()).length, 0);
  // 명시 durationMs 가 있어도 자막이 타자기 도중 잘리지 않도록 최소 읽기 시간 바닥을 보장한다(JRPG R6 01·06 P1).
  const readingFloorMs = captionChars > 0 ? Math.min(18000, captionChars * 75 + 1400) : 0;
  if (typeof shot.durationMs === "number" && Number.isFinite(shot.durationMs)) {
    return Math.max(minMs, readingFloorMs, Math.min(20000, Math.round(shot.durationMs)));
  }
  if (shot.template === "kinetic-beat") {
    return Math.max(1200, readingFloorMs, Math.min(2600, Math.round(beatMs * 3)));
  }
  const readingMs = captionChars > 0 ? captionChars * 115 + 2400 : 0;
  const baseMs = shot.template === "split-panels" ? beatMs * 6 : beatMs * 7;
  return snapToBeats(Math.max(baseMs, readingMs), beatMs);
}

/** 카메라 궤적 계산 — 파노라마는 넓게 이동, 단일 그림/맵뷰는 줌 마진 안에서 가장자리 노출 0% 보장. */
function buildCamera(motion: DirectorMotion, durationMs: number, wideTravel: boolean, shake: boolean, beatMs: number): CamSpec {
  const ease = "ease-in-out" as const;
  let xKeys: AnimaticKey[] | undefined;
  let yKeys: AnimaticKey[] | undefined;
  let zoomKeys: AnimaticKey[] | undefined;
  let zoom = 1;
  let x = CX;
  let y = CY;

  if (wideTravel) {
    // 타일링 파노라마 — 줌 1 유지, 넉넉한 시차 이동(세계 좌표: 0ms 에서 ±25% 밖이 아니므로 중심 기준 오프셋으로 동작)
    switch (motion) {
      case "pan-right":
        xKeys = [{ atMs: 0, value: -36 }, { atMs: durationMs, value: 36, ease }];
        x = -36; y = 0;
        break;
      case "pan-left":
        xKeys = [{ atMs: 0, value: 36 }, { atMs: durationMs, value: -36, ease }];
        x = 36; y = 0;
        break;
      case "tilt-down":
        yKeys = [{ atMs: 0, value: -26 }, { atMs: durationMs, value: 26, ease }];
        x = 0; y = -26;
        break;
      case "tilt-up":
        yKeys = [{ atMs: 0, value: 26 }, { atMs: durationMs, value: -26, ease }];
        x = 0; y = 26;
        break;
      case "zoom-in":
        zoom = 1.02;
        zoomKeys = [{ atMs: 0, value: 1.02 }, { atMs: durationMs, value: 1.14, ease }];
        x = 0; y = 0;
        break;
      case "zoom-out":
        zoom = 1.14;
        zoomKeys = [{ atMs: 0, value: 1.14 }, { atMs: durationMs, value: 1.02, ease }];
        x = 0; y = 0;
        break;
      case "drift":
        xKeys = [{ atMs: 0, value: -22 }, { atMs: durationMs, value: 22, ease }];
        yKeys = [{ atMs: 0, value: -10 }, { atMs: durationMs, value: 10, ease }];
        x = -22; y = -10;
        break;
      case "still":
        x = 0; y = 0;
        break;
    }
  } else {
    // 단일 CG / 맵뷰 — 줌 여유(>=1.10)를 확보해 팬/틸트 중 검은 틈이 절대 보이지 않게 한다.
    switch (motion) {
      case "pan-right":
        zoom = 1.12; x = -14; y = 0;
        xKeys = [{ atMs: 0, value: -14 }, { atMs: durationMs, value: 14, ease }];
        zoomKeys = [{ atMs: 0, value: 1.11 }, { atMs: durationMs, value: 1.14, ease }];
        break;
      case "pan-left":
        zoom = 1.12; x = 14; y = 0;
        xKeys = [{ atMs: 0, value: 14 }, { atMs: durationMs, value: -14, ease }];
        zoomKeys = [{ atMs: 0, value: 1.11 }, { atMs: durationMs, value: 1.14, ease }];
        break;
      case "tilt-down":
        zoom = 1.12; x = 0; y = -8;
        yKeys = [{ atMs: 0, value: -8 }, { atMs: durationMs, value: 8, ease }];
        break;
      case "tilt-up":
        zoom = 1.12; x = 0; y = 8;
        yKeys = [{ atMs: 0, value: 8 }, { atMs: durationMs, value: -8, ease }];
        break;
      case "zoom-in":
        zoom = 1.03; x = 0; y = 0;
        zoomKeys = [{ atMs: 0, value: 1.03 }, { atMs: durationMs, value: 1.15, ease }];
        break;
      case "zoom-out":
        zoom = 1.15; x = 0; y = 0;
        zoomKeys = [{ atMs: 0, value: 1.15 }, { atMs: durationMs, value: 1.03, ease }];
        break;
      case "drift":
        zoom = 1.08; x = -8; y = -4;
        xKeys = [{ atMs: 0, value: -8 }, { atMs: durationMs, value: 8, ease }];
        yKeys = [{ atMs: 0, value: -4 }, { atMs: durationMs, value: 4, ease }];
        zoomKeys = [{ atMs: 0, value: 1.07 }, { atMs: durationMs, value: 1.13, ease }];
        break;
      case "still":
        zoom = 1.01; x = 0; y = 0;
        break;
    }
  }

  const keys: NonNullable<AnimaticCamera["keys"]> = {
    ...(xKeys ? { x: xKeys } : {}),
    ...(yKeys ? { y: yKeys } : {}),
    ...(zoomKeys ? { zoom: zoomKeys } : {}),
  };
  const shakeAt = Math.min(durationMs - 400, Math.round(beatMs * 1.5));
  const camera: AnimaticCamera = {
    x,
    y,
    zoom,
    ...(Object.keys(keys).length ? { keys } : {}),
    ...(shake && durationMs >= 800 ? { shake: { atMs: Math.max(0, shakeAt), durationMs: Math.min(480, durationMs - Math.max(0, shakeAt)), amplitude: 4.5, frequency: 24, seed: 17 } } : {}),
  };
  const xs = (xKeys ?? [{ atMs: 0, value: x }]).map((k) => CX + k.value);
  const ys = (yKeys ?? [{ atMs: 0, value: y }]).map((k) => CY + k.value);
  return { camera, minX: Math.min(...xs), maxX: Math.max(...xs), minY: Math.min(...ys), maxY: Math.max(...ys) };
}

/** 이음매 없는 파노라마를 카메라 이동 범위 전체에 바둑판 배치(fallenStarOpening.ts 의 tiled 공식). */
function tiled(
  prefix: string,
  resourceId: string,
  tile: { w: number; h: number },
  scale: number,
  parallax: number,
  cam: CamSpec,
  extra: Partial<AnimaticLayer> = {},
): AnimaticLayer[] {
  const margin = 16;
  const x0 = (cam.minX - CX) * parallax - margin;
  const x1 = STAGE_W + (cam.maxX - CX) * parallax + margin;
  const y0 = (cam.minY - CY) * parallax - margin;
  const y1 = STAGE_H + (cam.maxY - CY) * parallax + margin;
  const w = Math.round(tile.w * scale);
  const h = Math.round(tile.h * scale);
  const out: AnimaticLayer[] = [];
  for (let x = Math.floor(x0); x < x1; x += w) {
    for (let y = Math.floor(y0); y < y1; y += h) {
      out.push({
        id: `${prefix}-${out.length}`,
        kind: "image",
        role: "background",
        resourceId,
        sampling: "nearest",
        anchorX: 0,
        anchorY: 0,
        x,
        y,
        width: w,
        height: h,
        parallax,
        ...extra,
      });
    }
  }
  return out;
}

/** 수평(지평선형) 파노라마 한 줄을 카메라 이동 폭 전체에 배치. */
function horizonStrip(
  prefix: string,
  resourceId: string,
  parallax: number,
  cam: CamSpec,
  extra: Partial<AnimaticLayer> = {},
): AnimaticLayer[] {
  const w = STAGE_W;
  const h = STAGE_H;
  const margin = 16;
  const x0 = (cam.minX - CX) * parallax - margin;
  const x1 = STAGE_W + (cam.maxX - CX) * parallax + margin;
  const start = Math.floor(x0 / w) * w;
  const out: AnimaticLayer[] = [];
  for (let x = start; x < x1; x += w) {
    out.push({
      id: `${prefix}-${out.length}`,
      kind: "image",
      role: "background",
      resourceId,
      sampling: "nearest",
      anchorX: 0,
      anchorY: 0,
      x,
      y: 0,
      width: w,
      height: h,
      parallax,
      ...extra,
    });
  }
  return out;
}

function buildPanoramaLayers(template: DirectorTemplate, cam: CamSpec): { layers: AnimaticLayer[]; background: string; defaultFx: DirectorFx[] } {
  switch (template) {
    case "night-sky":
      return {
        background: "#03050d",
        defaultFx: ["stars"],
        layers: [
          ...tiled("sky-nebula", "oprn-pano-night", { w: 320, h: 256 }, 1.5, 0.15, cam),
          ...tiled("sky-stars-far", "oprn-pano-night-stars-far", { w: 320, h: 256 }, 1, 0.35, cam),
          ...tiled("sky-stars-near", "oprn-pano-night-stars-near", { w: 320, h: 256 }, 1.5, 0.65, cam, { opacity: 0.92 }),
        ],
      };
    case "sunset-sky":
      return {
        background: "#1a0d16",
        defaultFx: ["dust"],
        layers: [
          ...horizonStrip("sunset-base", "oprn-pano-sunset", 0.12, cam),
          ...horizonStrip("sunset-clouds", "oprn-pano-sunset-clouds", 0.35, cam),
          ...horizonStrip("sunset-skyline", "oprn-pano-sunset-skyline", 0.6, cam, { opacity: 0.92 }),
        ],
      };
    case "day-sky":
      return {
        background: "#1c4a78",
        defaultFx: ["shaft"],
        layers: [
          ...horizonStrip("day-base", "oprn-pano-sky-day", 0.1, cam),
          ...horizonStrip("day-clouds-far", "oprn-pano-sky-day-clouds-far", 0.3, cam),
          ...horizonStrip("day-clouds-near", "oprn-pano-sky-day-clouds-near", 0.6, cam),
        ],
      };
    case "cloud-sea":
      return {
        background: "#122238",
        defaultFx: ["glow"],
        layers: [
          ...horizonStrip("csea-base", "oprn-pano-cloud-sea", 0.15, cam),
          ...horizonStrip("csea-mid", "oprn-pano-cloud-sea-mid", 0.4, cam),
          ...horizonStrip("csea-near", "oprn-pano-cloud-sea-near", 0.7, cam),
        ],
      };
    case "mountains":
      return {
        background: "#0d1a24",
        defaultFx: ["dust"],
        layers: [
          ...horizonStrip("mnt-sky", "oprn-pano-far-mountains", 0.12, cam),
          ...horizonStrip("mnt-ridges", "oprn-pano-far-mountains-ridges", 0.35, cam),
          ...horizonStrip("mnt-forest", "oprn-pano-far-mountains-forest", 0.65, cam),
        ],
      };
    case "sea":
      return {
        background: "#081b2e",
        defaultFx: ["glow"],
        layers: [
          ...tiled("sea-base", "oprn-pano-sea", { w: 256, h: 256 }, 1.25, 0.35, cam),
          ...tiled("sea-waves", "oprn-pano-sea-waves", { w: 256, h: 256 }, 1.25, 0.7, cam, { opacity: 0.75 }),
        ],
      };
    default:
      return { background: "#05070e", defaultFx: [], layers: [] };
  }
}

function buildFxLayers(fxList: readonly DirectorFx[], durationMs: number, beatMs: number, seed: number): AnimaticLayer[] {
  const layers: AnimaticLayer[] = [];
  const seen = new Set<DirectorFx>();
  const addParticles = (id: string, preset: AnimaticParticlePreset, color: string, count: number, speed: number, size: number, extra: Partial<AnimaticLayer> = {}) => {
    layers.push({
      id,
      kind: "particles",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color,
      blend: "lighter",
      opacity: preset === "rain" ? 0.55 : 0.8,
      particles: { preset, count, seed: seed + layers.length * 13, speed, size },
      ...extra,
    });
  };
  for (const fx of fxList) {
    if (seen.has(fx)) continue;
    seen.add(fx);
    switch (fx) {
      case "stars":
        addParticles("fx-stars", "stars", "#e8f2ff", 48, 5, 1.2, { opacity: 0.72 });
        break;
      case "meteors":
        addParticles("fx-meteors", "meteors", "#a8e0ff", 9, 280, 2, { opacity: 0.95, rotation: 28 });
        break;
      case "petals":
        addParticles("fx-petals", "petals", "#ffd6e6", 34, 24, 2.2, { blend: "source-over", opacity: 0.85 });
        break;
      case "snow":
        addParticles("fx-snow", "snow", "#eef6ff", 56, 22, 1.8, { blend: "source-over", opacity: 0.78 });
        break;
      case "rain":
        addParticles("fx-rain", "rain", "#b8d6f0", 72, 260, 1.2, { blend: "source-over", opacity: 0.5 });
        break;
      case "sparks":
        addParticles("fx-sparks", "sparks", "#ffbe6b", 38, 36, 1.8, { opacity: 0.88 });
        break;
      case "dust":
        addParticles("fx-dust", "dust", "#ffe9be", 32, 12, 1.6, { opacity: 0.65 });
        break;
      case "shaft":
        layers.push({
          id: "fx-shaft",
          kind: "shaft",
          role: "effect",
          space: "screen",
          anchorX: 0,
          anchorY: 0,
          x: 280,
          y: -16,
          width: 150,
          height: 310,
          rotation: -18,
          color: "#ffe8b4",
          blend: "lighter",
          opacity: 0.42,
          shaft: { spread: 0.58, softness: 0.75, dust: { count: 22, seed: seed + 31, speed: 10, size: 1.5 }, pulse: { hz: 0.35, amount: 0.18, pattern: "pulse", seed: seed + 5 } },
        });
        break;
      case "glow":
        layers.push({
          id: "fx-glow",
          kind: "glow",
          role: "effect",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: CX,
          y: Math.round(STAGE_H * 0.44),
          width: 320,
          height: 220,
          color: "#9fd8ff",
          blend: "lighter",
          opacity: 0.2,
          glow: { inner: 0.08, pulse: { hz: 0.55, amount: 0.2, pattern: "pulse", seed: seed + 9 } },
        });
        break;
      case "flash-hit": {
        const hitAt = Math.min(Math.max(120, durationMs - 520), Math.round(beatMs * 1.5));
        const t0 = Math.max(0, hitAt);
        const tPeak = Math.min(durationMs - 100, t0 + 90);
        const tEnd = Math.min(durationMs, tPeak + 360);
        layers.push({
          id: "fx-flash",
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0,
          anchorY: 0,
          x: 0,
          y: 0,
          width: STAGE_W,
          height: STAGE_H,
          color: "#fff8e8",
          blend: "lighter",
          opacity: 0,
          keys: {
            opacity: [
              { atMs: 0, value: 0 },
              ...(t0 > 0 ? [{ atMs: t0, value: 0 }] : []),
              { atMs: tPeak, value: 0.72, ease: "ease-out" },
              { atMs: tEnd, value: 0, ease: "ease-in" },
            ],
          },
        });
        break;
      }
      case "night-tint":
        layers.push({
          id: "fx-tint-night",
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0,
          anchorY: 0,
          x: 0,
          y: 0,
          width: STAGE_W,
          height: STAGE_H,
          color: "#0b1533",
          blend: "multiply",
          opacity: 0.42,
        });
        break;
      case "dawn-tint":
        layers.push({
          id: "fx-tint-dawn",
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0,
          anchorY: 0,
          x: 0,
          y: 0,
          width: STAGE_W,
          height: STAGE_H,
          color: "#ff9a5c",
          blend: "screen",
          opacity: 0.16,
        });
        break;
      case "sepia-tint":
        layers.push({
          id: "fx-tint-sepia",
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0,
          anchorY: 0,
          x: 0,
          y: 0,
          width: STAGE_W,
          height: STAGE_H,
          color: "#7a5832",
          blend: "multiply",
          opacity: 0.34,
        });
        break;
      case "shake":
        // 카메라 shake 로 처리됨
        break;
    }
  }
  return layers;
}

function buildCaptionLayer(lines: readonly string[], durationMs: number, beatMs: number, color: string): AnimaticLayer | undefined {
  const clean = lines.map((line) => line.replace(/\s+/gu, " ").trim()).filter(Boolean).slice(0, 4);
  if (!clean.length) return undefined;
  const startAt = Math.min(Math.round(beatMs * 0.35), 400, Math.max(120, durationMs - 1400));
  const fadeOutMs = Math.min(420, Math.max(180, Math.round(durationMs * 0.08)));
  const span = Math.max(800, durationMs - startAt - fadeOutMs - 160);
  const step = Math.floor(span / clean.length);
  const cues = clean.map((text, index) => ({
    atMs: startAt + index * step,
    text: text.slice(0, 200),
    color,
    typewriterMs: Math.min(Math.max(240, Array.from(text).length * 28), Math.max(240, Math.floor(step * 0.55))),
  }));
  return {
    id: "caption",
    kind: "caption",
    anchorX: 0,
    anchorY: 0,
    x: 0,
    y: 0,
    width: STAGE_W,
    height: 36,
    color,
    typography: { fontSize: 15, align: "center", weight: 700 },
    startMs: startAt,
    endMs: Math.max(startAt + 400, durationMs - 120),
    caption: { cues, fadeOutMs },
  };
}

function clampFocusAxisOffset(norm: number, zoom: number, span: number): number {
  const n = Math.max(0, Math.min(1, Number.isFinite(norm) ? norm : 0.5));
  const halfView = span / (2 * zoom);
  const pad = Math.min(2, Math.max(0, span / 2 - halfView));
  const minCenter = halfView + pad;
  const maxCenter = span - halfView - pad;
  const clampedCenter = minCenter <= maxCenter ? Math.max(minCenter, Math.min(maxCenter, n * span)) : span / 2;
  // Because zoom <= 2.0, |offset| is guaranteed <= span * 0.25 - pad, so resolveAnimaticCameraAxis always treats it unambiguously as center-relative.
  return Math.round((clampedCenter - span / 2) * 100) / 100;
}

/**
 * Builds a focal-point camera in native stage dimensions (stageW×stageH) from normalized 0..1 focus points.
 * Mathematically clamps every endpoint inside the zoomed image so 0px black borders can ever appear.
 */
export function buildFocusedCamera(
  focus: DirectorCameraFocusInput,
  stageW: number,
  stageH: number,
  durationMs: number,
  shake: boolean,
  beatMs: number,
): AnimaticCamera {
  const ease = focus.ease ?? "ease-in-out";
  const z0 = Math.max(1.01, Math.min(2.0, Number.isFinite(focus.from.zoom) ? focus.from.zoom : 1.08));
  const z1 = Math.max(1.01, Math.min(2.0, Number.isFinite(focus.to.zoom) ? focus.to.zoom : 1.18));
  const x0 = clampFocusAxisOffset(focus.from.x, z0, stageW);
  const y0 = clampFocusAxisOffset(focus.from.y, z0, stageH);
  const x1 = clampFocusAxisOffset(focus.to.x, z1, stageW);
  const y1 = clampFocusAxisOffset(focus.to.y, z1, stageH);
  const shakeAt = Math.min(durationMs - 400, Math.round(beatMs * 1.5));
  return {
    x: x0,
    y: y0,
    zoom: z0,
    keys: {
      x: [{ atMs: 0, value: x0 }, { atMs: durationMs, value: x1, ease }],
      y: [{ atMs: 0, value: y0 }, { atMs: durationMs, value: y1, ease }],
      zoom: [{ atMs: 0, value: z0 }, { atMs: durationMs, value: z1, ease }],
    },
    ...(shake && durationMs >= 800
      ? { shake: { atMs: Math.max(0, shakeAt), durationMs: Math.min(480, durationMs - Math.max(0, shakeAt)), amplitude: 4.5, frequency: 24, seed: 17 } }
      : {}),
  };
}

/**
 * Builds restrained, negative-space multilingual editorial text layers directly in native stage coordinates.
 * Automatically picks RTL vertical columns for CJK text and clean tracked horizontal serif for Latin/European scripts.
 */
export function buildEditorialTextLayers(
  ed: DirectorEditorialTextInput,
  durationMs: number,
  stageW: number,
  stageH: number,
): AnimaticLayer[] {
  const cleanLines = ed.lines.map(line => line.trim()).filter(Boolean).slice(0, 4);
  if (!cleanLines.length) return [];
  const joined = cleanLines.join("\n");
  const vertical = shouldUseVerticalWriting(joined, ed.writingMode ?? "auto");
  const scale = Math.min(stageW / STAGE_W, stageH / STAGE_H);
  const font: AnimaticFontPreset = ed.font ?? "serif";
  const tone = ed.tone ?? "ink";
  const textColor = tone === "ivory" ? "#f6f0e4" : "#26201a";
  const haloColor = tone === "ivory" ? "#19140f" : "#f7f3eb";
  const accentColor = ed.accentColor && /^#[0-9a-f]{6}$/iu.test(ed.accentColor)
    ? ed.accentColor
    : (tone === "ivory" ? "#d9c292" : "#9c7e4e");
  const reveal: AnimaticTextReveal = ed.reveal ?? "glyph-fade";
  const backdrop: AnimaticTextBackdrop | undefined = ed.backdrop && ed.backdrop !== "none" ? ed.backdrop : undefined;
  const backdropColor = ed.backdropColor && /^#[0-9a-f]{6}$/iu.test(ed.backdropColor)
    ? ed.backdropColor
    : (backdrop ? (tone === "ivory" ? "#161210" : "#faf6ee") : undefined);
  const backdropOpacity = typeof ed.backdropOpacity === "number" && Number.isFinite(ed.backdropOpacity)
    ? Math.max(0, Math.min(1, ed.backdropOpacity))
    : undefined;
  const backdropRevealMs = typeof ed.backdropRevealMs === "number" && Number.isFinite(ed.backdropRevealMs)
    ? Math.max(80, Math.min(6000, Math.round(ed.backdropRevealMs)))
    : undefined;
  const backdropFeather = typeof ed.backdropFeather === "number" && Number.isFinite(ed.backdropFeather)
    ? Math.max(0, Math.min(1, ed.backdropFeather))
    : undefined;
  const backdropPadding = typeof ed.backdropPadding === "number" && Number.isFinite(ed.backdropPadding)
    ? Math.max(0.4, Math.min(2.0, ed.backdropPadding))
    : undefined;
  const backdropProps = backdrop
    ? {
        backdrop,
        ...(backdropColor ? { backdropColor } : {}),
        ...(backdropOpacity !== undefined ? { backdropOpacity } : {}),
        ...(backdropRevealMs !== undefined ? { backdropRevealMs } : {}),
        ...(backdropFeather !== undefined ? { backdropFeather } : {}),
        ...(backdropPadding !== undefined ? { backdropPadding } : {}),
      }
    : {};
  // Paper-strip / frosted-pill already carry a subtle hairline frame; omit redundant external rule unless explicitly asked.
  const showRule = ed.accentRule === true || (ed.accentRule !== false && backdrop !== "paper-strip" && backdrop !== "frosted-pill");

  const baseFontRef = typeof ed.fontSize === "number" && Number.isFinite(ed.fontSize)
    ? Math.max(9, Math.min(36, ed.fontSize))
    : (vertical ? 13.5 : 12.5);
  const fontSize = Math.max(10, Math.min(180, Math.round(baseFontRef * scale * 10) / 10));
  const stepMs = typeof ed.stepMs === "number" && Number.isFinite(ed.stepMs)
    ? Math.max(25, Math.min(600, Math.round(ed.stepMs)))
    : (vertical ? 135 : 46);
  const glyphFadeMs = vertical ? 280 : 220;
  const glyphDriftPx = Math.max(2, Math.min(18, Math.round(3.5 * scale * 10) / 10));
  const appearAt = Math.max(80, Math.min(durationMs - 900, Math.round(ed.appearAtMs ?? 420)));
  const fadeOutStart = Math.max(appearAt + 400, durationMs - 520);
  const layers: AnimaticLayer[] = [];

  const fadeKeys: AnimaticKey[] = [
    { atMs: 0, value: 0 },
    { atMs: appearAt, value: 1, ease: "step" },
    ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 1 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
  ];

  if (vertical) {
    const ax = Math.max(0.12, Math.min(0.95, ed.anchor?.x ?? 0.90));
    const ay = Math.max(0.06, Math.min(0.75, ed.anchor?.y ?? 0.14));
    const columnGap = Math.max(16, Math.min(200, Math.round(fontSize * 1.62)));
    const letterSpacing = Math.max(0, Math.min(24, Math.round(fontSize * 0.16 * 10) / 10));
    const align = ed.align ?? (ax >= 0.5 ? "right" : "left");
    const maxChars = Math.max(1, ...cleanLines.map(ln => Array.from(ln).length));
    const boxW = Math.max(fontSize * 1.8, Math.min(stageW * 0.44, fontSize + (cleanLines.length - 1) * columnGap + fontSize * 0.8));
    const boxH = Math.max(fontSize * 2.5, Math.min(stageH * (0.92 - ay), maxChars * (fontSize + letterSpacing) + fontSize));
    const x = align === "right"
      ? Math.max(12, Math.min(stageW - boxW - 12, Math.round(ax * stageW - boxW)))
      : align === "center"
        ? Math.max(12, Math.min(stageW - boxW - 12, Math.round(ax * stageW - boxW / 2)))
        : Math.max(12, Math.min(stageW - boxW - 12, Math.round(ax * stageW)));
    const y = Math.max(12, Math.min(stageH - boxH - 12, Math.round(ay * stageH)));

    if (showRule) {
      const ruleX = align === "left" ? Math.max(8, x - Math.round(10 * scale)) : Math.min(stageW - 8, x + boxW + Math.round(8 * scale));
      const ruleH = Math.max(24, Math.min(boxH * 0.88, Math.round(maxChars * (fontSize + letterSpacing) * 0.82)));
      const ruleRevealEnd = Math.min(fadeOutStart - 100, appearAt + 520);
      layers.push({
        id: "editorial-rule",
        kind: "shape",
        shape: "rect",
        role: "credit",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0,
        x: ruleX,
        y: y + Math.round(fontSize * 0.2),
        width: Math.max(1, Math.round(1.1 * scale)),
        height: ruleH,
        color: accentColor,
        opacity: 0,
        startMs: appearAt,
        keys: {
          opacity: [
            { atMs: 0, value: 0 },
            { atMs: appearAt, value: 0 },
            { atMs: ruleRevealEnd, value: 0.68, ease: "ease-out" },
            ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 0.68 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
          ],
        },
      });
    }

    layers.push({
      id: "editorial-text",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x,
      y,
      width: Math.round(boxW),
      height: Math.round(boxH),
      text: joined,
      color: textColor,
      opacity: 1,
      startMs: appearAt,
      typography: {
        fontSize,
        weight: 500,
        align,
        style: "ink",
        font,
        writingMode: "vertical",
        reveal,
        glyphStepMs: stepMs,
        glyphFadeMs,
        glyphDriftPx,
        letterSpacing,
        columnGap,
        haloColor,
        ...backdropProps,
      },
      keys: { opacity: fadeKeys },
    });
    return layers;
  }

  // Horizontal multilingual editorial layout (English, French, Spanish, German, Cyrillic, Arabic, or explicit horizontal CJK)
  const ax = Math.max(0.08, Math.min(0.92, ed.anchor?.x ?? 0.5));
  const ay = Math.max(0.08, Math.min(0.84, ed.anchor?.y ?? 0.16));
  const align = ed.align ?? (ax < 0.35 ? "left" : ax > 0.65 ? "right" : "center");
  const boxW = Math.round(stageW * (align === "center" ? 0.78 : 0.52));
  const boxH = Math.round(Math.max(fontSize * 1.6, cleanLines.length * fontSize * 1.48 + fontSize * 0.4));
  const x = align === "center"
    ? Math.max(16, Math.min(stageW - boxW - 16, Math.round(ax * stageW - boxW / 2)))
    : align === "right"
      ? Math.max(16, Math.min(stageW - boxW - 16, Math.round(ax * stageW - boxW)))
      : Math.max(16, Math.min(stageW - boxW - 16, Math.round(ax * stageW)));
  const y = Math.max(14, Math.min(stageH - boxH - 14, Math.round(ay * stageH - boxH / 2)));
  const letterSpacing = Math.max(0, Math.min(18, Math.round(1.4 * scale * 10) / 10));

  if (showRule) {
    const ruleW = Math.round(Math.min(boxW * 0.42, 110 * scale));
    const ruleX = align === "center"
      ? Math.round(x + boxW / 2)
      : align === "right"
        ? Math.round(x + boxW - ruleW / 2)
        : Math.round(x + ruleW / 2);
    const ruleRevealEnd = Math.min(fadeOutStart - 100, appearAt + 520);
    layers.push({
      id: "editorial-rule",
      kind: "shape",
      shape: "rect",
      role: "credit",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: ruleX,
      y: Math.max(10, y - Math.round(7 * scale)),
      width: ruleW,
      height: Math.max(1, Math.round(1.1 * scale)),
      color: accentColor,
      opacity: 0,
      startMs: appearAt,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: appearAt, value: 0 },
          { atMs: ruleRevealEnd, value: 0.68, ease: "ease-out" },
          ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 0.68 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
        ],
      },
    });
  }

  layers.push({
    id: "editorial-text",
    kind: "text",
    role: "credit",
    space: "screen",
    anchorX: 0,
    anchorY: 0,
    x,
    y,
    width: boxW,
    height: boxH,
    text: joined,
    color: textColor,
    opacity: 1,
    startMs: appearAt,
    typography: {
      fontSize,
      weight: 500,
      align,
      style: "ink",
      font,
      writingMode: "horizontal",
      reveal,
      glyphStepMs: stepMs,
      glyphFadeMs,
      glyphDriftPx,
      letterSpacing,
      haloColor,
      ...backdropProps,
    },
    keys: { opacity: fadeKeys },
  });
  return layers;
}

function buildTitleOverlayLayers(
  title: string,
  subtitle: string | undefined,
  durationMs: number,
  beatMs: number,
  isTitleCard: boolean,
  options?: {
    readonly style?: DirectorTitleStyle;
    readonly titleEn?: string;
    readonly tone?: "ink" | "ivory";
    readonly titleY?: number;
    readonly titleBackdrop?: AnimaticTextBackdrop;
    readonly titleBackdropColor?: string;
    readonly titleBackdropOpacity?: number;
    readonly titleBackdropRevealMs?: number;
    readonly titleBackdropFeather?: number;
    readonly titleBackdropPadding?: number;
  },
): AnimaticLayer[] {
  if (options?.style === "airy-serif") {
    const layers: AnimaticLayer[] = [];
    const appearAt = Math.max(160, Math.min(isTitleCard ? Math.round(beatMs * 0.7) : Math.round(durationMs * 0.24), durationMs - 1600));
    const settleAt = Math.min(durationMs - 900, appearAt + 720);
    const fadeOutStart = Math.max(settleAt + 350, durationMs - 480);
    const tone = options.tone ?? "ink";
    const mainColor = tone === "ivory" ? "#f7f1e3" : "#272019";
    const subColor = tone === "ivory" ? "#dfd2b9" : "#4b3f32";
    const haloColor = tone === "ivory" ? "#19140f" : "#f8f4ec";
    const ruleColor = tone === "ivory" ? "#d5be8f" : "#a18554";
    const centerY = Math.round(STAGE_H * Math.max(0.18, Math.min(0.74, options.titleY ?? 0.30)));
    const titleChars = Array.from(title).length;
    const titleFont = titleChars > 18 ? 19 : titleChars > 11 ? 22 : 26;
    const stepMs = titleChars > 14 ? 58 : 115;

    const fadeKeys: AnimaticKey[] = [
      { atMs: 0, value: 0 },
      { atMs: appearAt, value: 1, ease: "step" },
      ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 1 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
    ];

    layers.push({
      id: "title-heading",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0.5,
      x: 24,
      y: centerY,
      width: STAGE_W - 48,
      height: 44,
      text: title,
      color: mainColor,
      opacity: 1,
      startMs: appearAt,
      typography: {
        fontSize: titleFont,
        align: "center",
        weight: 600,
        style: "ink",
        font: "serif",
        reveal: "glyph-fade",
        glyphStepMs: stepMs,
        glyphFadeMs: 320,
        glyphDriftPx: 4,
        letterSpacing: titleChars > 14 ? 1.5 : 3.2,
        haloColor,
        ...(options.titleBackdrop && options.titleBackdrop !== "none"
          ? {
              backdrop: options.titleBackdrop,
              backdropColor: options.titleBackdropColor && /^#[0-9a-f]{6}$/iu.test(options.titleBackdropColor)
                ? options.titleBackdropColor
                : (tone === "ivory" ? "#161210" : "#faf6ee"),
              ...(typeof options.titleBackdropOpacity === "number" && Number.isFinite(options.titleBackdropOpacity)
                ? { backdropOpacity: Math.max(0, Math.min(1, options.titleBackdropOpacity)) }
                : {}),
              ...(typeof options.titleBackdropRevealMs === "number" && Number.isFinite(options.titleBackdropRevealMs)
                ? { backdropRevealMs: Math.max(80, Math.min(6000, Math.round(options.titleBackdropRevealMs))) }
                : {}),
              ...(typeof options.titleBackdropFeather === "number" && Number.isFinite(options.titleBackdropFeather)
                ? { backdropFeather: Math.max(0, Math.min(1, options.titleBackdropFeather)) }
                : {}),
              ...(typeof options.titleBackdropPadding === "number" && Number.isFinite(options.titleBackdropPadding)
                ? { backdropPadding: Math.max(0.4, Math.min(2.0, options.titleBackdropPadding)) }
                : {}),
            }
          : {}),
      },
      keys: { opacity: fadeKeys },
    });

    const ruleY = centerY + Math.round(titleFont * 0.72) + 5;
    const ruleAppear = Math.round(Math.min(fadeOutStart - 300, appearAt + Math.min(720, Math.round(titleChars * stepMs * 0.6))));
    const ruleSettle = Math.round(Math.min(fadeOutStart - 120, ruleAppear + 480));
    const ruleOpacity: AnimaticKey[] = [
      { atMs: 0, value: 0 },
      { atMs: ruleAppear, value: 0 },
      { atMs: ruleSettle, value: 0.85, ease: "ease-out" },
      ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 0.85 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
    ];
    layers.push(
      {
        id: "title-rule",
        kind: "shape",
        shape: "rect",
        role: "credit",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0.5,
        x: CX,
        y: ruleY,
        width: 148,
        height: 1,
        color: ruleColor,
        opacity: 0,
        keys: { opacity: ruleOpacity },
      },
      {
        id: "title-diamond",
        kind: "shape",
        shape: "diamond",
        role: "credit",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0.5,
        x: CX,
        y: ruleY,
        width: 5,
        height: 5,
        color: ruleColor,
        opacity: 0,
        keys: { opacity: ruleOpacity },
      },
    );

    let nextY = ruleY + 12;
    if (options.titleEn?.trim()) {
      const enAt = Math.min(fadeOutStart - 260, ruleAppear + 160);
      const enSettle = Math.min(fadeOutStart - 80, enAt + 420);
      layers.push({
        id: "title-en",
        kind: "text",
        role: "credit",
        space: "screen",
        anchorX: 0,
        anchorY: 0.5,
        x: 32,
        y: nextY,
        width: STAGE_W - 64,
        height: 18,
        text: options.titleEn.trim(),
        color: subColor,
        opacity: 0,
        typography: {
          fontSize: 8.5,
          align: "center",
          weight: 500,
          style: "ink",
          font: "serif",
          letterSpacing: 3.4,
          haloColor,
        },
        keys: {
          opacity: [
            { atMs: 0, value: 0 },
            { atMs: enAt, value: 0 },
            { atMs: enSettle, value: 0.92, ease: "ease-out" },
            ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 0.92 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
          ],
        },
      });
      nextY += 16;
    }

    if (subtitle?.trim()) {
      const subAt = Math.min(fadeOutStart - 220, ruleSettle + 120);
      const subSettle = Math.min(fadeOutStart - 60, subAt + 420);
      layers.push({
        id: "title-subtitle",
        kind: "text",
        role: "credit",
        space: "screen",
        anchorX: 0,
        anchorY: 0.5,
        x: 32,
        y: nextY + 2,
        width: STAGE_W - 64,
        height: 22,
        text: subtitle.trim(),
        color: subColor,
        opacity: 0,
        typography: {
          fontSize: 10.5,
          align: "center",
          weight: 400,
          style: "ink",
          font: "serif",
          letterSpacing: 1.2,
          haloColor,
        },
        keys: {
          opacity: [
            { atMs: 0, value: 0 },
            { atMs: subAt, value: 0 },
            { atMs: subSettle, value: 0.9, ease: "ease-out" },
            ...(fadeOutStart < durationMs ? [{ atMs: fadeOutStart, value: 0.9 }, { atMs: durationMs, value: 0, ease: "ease-in" as const }] : []),
          ],
        },
      });
    }
    return layers;
  }

  const layers: AnimaticLayer[] = [];
  const appearAt = Math.max(120, Math.min(isTitleCard ? Math.round(beatMs * 0.75) : Math.round(durationMs * 0.35), durationMs - 1400));
  const settleAt = Math.min(durationMs - 700, appearAt + 620);
  const fadeOutStart = Math.max(settleAt + 250, durationMs - 450);

  // 가독성을 위한 은은한 뒤 어둠 띠 (글자가 밝은 구름/바다 위에서도 선명하게 읽히도록)
  const scrimOpacity: AnimaticKey[] = [
    { atMs: 0, value: 0 },
    { atMs: appearAt, value: 0 },
    { atMs: settleAt, value: isTitleCard ? 0.48 : 0.36, ease: "ease-out" },
  ];
  if (fadeOutStart < durationMs) {
    scrimOpacity.push({ atMs: fadeOutStart, value: isTitleCard ? 0.48 : 0.36 }, { atMs: durationMs, value: 0, ease: "ease-in" });
  }
  layers.push({
    id: "title-scrim",
    kind: "shape",
    shape: "rect",
    role: "effect",
    space: "screen",
    anchorX: 0,
    anchorY: 0.5,
    x: 0,
    y: Math.round(STAGE_H * 0.45),
    width: STAGE_W,
    height: subtitle ? 86 : 62,
    color: "#050914",
    opacity: 0,
    keys: { opacity: scrimOpacity },
  });

  // 메인 타이틀 텍스트
  const titleFont = Array.from(title).length > 14 ? 22 : 26;
  const headingOpacity: AnimaticKey[] = [
    { atMs: 0, value: 0 },
    { atMs: appearAt, value: 0 },
    { atMs: settleAt, value: 1, ease: "ease-out" },
  ];
  if (fadeOutStart < durationMs) {
    headingOpacity.push({ atMs: fadeOutStart, value: 1 }, { atMs: durationMs, value: 0, ease: "ease-in" });
  }
  layers.push({
    id: "title-heading",
    kind: "text",
    role: "credit",
    space: "screen",
    anchorX: 0,
    anchorY: 0.5,
    x: 24,
    y: Math.round(STAGE_H * (subtitle ? 0.41 : 0.45)),
    width: STAGE_W - 48,
    height: 44,
    text: title,
    color: "#f5f8ff",
    typography: { fontSize: titleFont, align: "center", weight: 700 },
    opacity: 0,
    keys: {
      opacity: headingOpacity,
      y: [
        { atMs: appearAt, value: Math.round(STAGE_H * (subtitle ? 0.44 : 0.48)) },
        { atMs: settleAt, value: Math.round(STAGE_H * (subtitle ? 0.41 : 0.45)), ease: "ease-out" },
      ],
    },
  });

  if (subtitle?.trim()) {
    const subAt = Math.min(fadeOutStart - 320, settleAt + 200);
    const subSettle = Math.min(fadeOutStart - 60, subAt + 420);
    const subOpacity: AnimaticKey[] = [{ atMs: 0, value: 0 }];
    if (subAt > 0) subOpacity.push({ atMs: subAt, value: 0 });
    if (subSettle > subAt) subOpacity.push({ atMs: subSettle, value: 0.92, ease: "ease-out" });
    if (fadeOutStart < durationMs && fadeOutStart > subSettle) {
      subOpacity.push({ atMs: fadeOutStart, value: 0.92 }, { atMs: durationMs, value: 0, ease: "ease-in" });
    }
    layers.push({
      id: "title-subtitle",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0.5,
      x: 36,
      y: Math.round(STAGE_H * 0.53),
      width: STAGE_W - 72,
      height: 26,
      text: subtitle.trim(),
      color: "#d4e3ff",
      typography: { fontSize: 12, align: "center", weight: 500 },
      opacity: 0,
      keys: { opacity: subOpacity },
    });
  }
  return layers;
}

function buildSfxCue(project: Project, sfx: DirectorSfx | undefined, durationMs: number, beatMs: number, isTitleCard: boolean): AnimaticAudioCue[] {
  if (!sfx || sfx === "none") return [];
  const spec = SFX_RESOURCE[sfx];
  if (!spec || !catalogLookup(project)("sound", spec.id)) return [];
  const atMs = Math.min(durationMs - 200, Math.max(0, Math.round(isTitleCard ? beatMs * 0.75 : beatMs * 1.5)));
  const dur = Math.min(spec.dur, Math.max(1, durationMs - atMs));
  return [{ id: `sfx-${sfx}`, resourceId: spec.id, atMs, durationMs: dur, volume: spec.vol, fadeOutMs: Math.min(260, dur) }];
}

function buildMapTourBackground(project: Project, shot: DirectorShotInput): AnimaticLayer {
  const mapId = shot.mapId?.trim() || project.startMapId;
  const map: GameMap | undefined = project.maps[mapId];
  if (!map) throw new ToolError(`map-tour 대상 맵을 찾을 수 없습니다: ${mapId}`, { code: "map-not-found" });
  const focus = shot.focus ?? (mapId === project.startMapId ? project.startPos : { x: Math.floor(map.width / 2), y: Math.floor(map.height / 2) });
  const crop = openingMapViewCrop(map, { width: STAGE_W, height: STAGE_H }, focus, 1.5);
  return {
    id: "map-bg",
    kind: "image",
    role: "background",
    resourceId: openingMapViewResourceId(mapId),
    anchorX: 0,
    anchorY: 0,
    x: 0,
    y: 0,
    width: STAGE_W,
    height: STAGE_H,
    sampling: "nearest",
    crop,
  };
}

function defaultMotionFor(template: DirectorTemplate, index: number): DirectorMotion {
  switch (template) {
    case "night-sky": return "tilt-down";
    case "sunset-sky":
    case "day-sky":
    case "cloud-sea":
    case "mountains":
    case "sea": return index % 2 === 0 ? "pan-right" : "drift";
    case "key-cg": return index % 2 === 0 ? "zoom-in" : "drift";
    case "diorama": return "pan-right";
    case "before-after": return "zoom-in";
    case "living-still": return "zoom-in";
    case "split-panels": return "still";
    case "kinetic-beat": return "still";
    case "tactical-map": return "pan-right";
    case "stained-glass": return "still";
    case "crt-terminal": return "still";
    case "long-march": return "still";
    case "shadow-puppet": return "still";
    case "sketchbook": return "still";
    case "popup-collage": return "still";
    case "poem-drop": return "still";
    case "map-tour": return "pan-right";
    case "title-card": return "zoom-out";
    default: return "still";
  }
}

function defaultTransitionFor(template: DirectorTemplate, index: number): DirectorTransition {
  if (index === 0) return "fade";
  if (template === "title-card" || template === "kinetic-beat" || template === "popup-collage") return "flash";
  if (template === "split-panels" || template === "crt-terminal") return "wipe-left";
  if (template === "poem-drop") return "fade";
  return index % 2 === 1 ? "dither" : "fade";
}

function safeHexColor(value: string | undefined, fallback: string): string {
  return value && /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/iu.test(value.trim()) ? value.trim() : fallback;
}

/** 1. 2.5D 깊이 분리 디오라마 — 원경(0.22x) · 대기안개(0.42x) · 중경 실루엣(0.68x) · 전경(1.32x) 4겹 입체 패럴랙스. */
function buildDioramaLayers(project: Project, input: DirectorShotInput, index: number, seed: number): { layers: AnimaticLayer[]; defaultFx: DirectorFx[] } {
  const resourceId = input.resourceId?.trim();
  if (!resourceId || !hasOpeningImage(project, resourceId)) {
    throw new ToolError(`shots[${index}] (diorama) 에는 배경 그림 resourceId 가 필요합니다.`, { code: "resource-not-found" });
  }
  const accent = safeHexColor(input.accentColor, "#0c1424");
  const layers: AnimaticLayer[] = [
    {
      id: "diorama-bg",
      kind: "image",
      role: "background",
      resourceId,
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: CY,
      width: Math.round(STAGE_W * 1.2),
      height: Math.round(STAGE_H * 1.2),
      parallax: 0.22,
      sampling: "linear",
    },
    // 원경과 중경을 입체적으로 분리하는 대기 원근 안개광
    {
      id: "diorama-haze-band",
      kind: "glow",
      role: "effect",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: Math.round(STAGE_H * 0.56),
      width: 520,
      height: 150,
      parallax: 0.42,
      color: "#cce6ff",
      blend: "screen",
      opacity: 0.24,
      glow: { inner: 0.12, pulse: { hz: 0.35, amount: 0.16, pattern: "pulse", seed: seed + 3 } },
    },
  ];
  const silId = input.silhouetteResourceId?.trim();
  if (silId && hasOpeningImage(project, silId)) {
    layers.push({
      id: "diorama-mid-silhouette",
      kind: "image",
      role: "foreground",
      resourceId: silId,
      anchorX: 0.5,
      anchorY: 1,
      x: Math.round(STAGE_W * 0.64),
      y: STAGE_H - 22,
      width: 152,
      height: 152,
      parallax: 0.68,
      sampling: "nearest",
      opacity: 0.82,
      tint: { color: accent, amount: 0.85 },
    });
  } else {
    layers.push({
      id: "diorama-mid-ridge",
      kind: "shape",
      shape: "ellipse",
      role: "foreground",
      anchorX: 0.5,
      anchorY: 0.5,
      x: Math.round(STAGE_W * 0.26),
      y: STAGE_H + 18,
      width: 420,
      height: 112,
      parallax: 0.68,
      color: accent,
      opacity: 0.55,
    });
  }
  const fgId = input.foregroundResourceId?.trim();
  if (fgId && hasOpeningImage(project, fgId)) {
    layers.push({
      id: "diorama-fg",
      kind: "image",
      role: "foreground",
      resourceId: fgId,
      anchorX: 0.5,
      anchorY: 1,
      x: Math.round(STAGE_W * 0.5),
      y: STAGE_H + 10,
      width: Math.round(STAGE_W * 1.24),
      height: Math.round(STAGE_H * 0.96),
      parallax: 1.32,
      sampling: "linear",
    });
  } else {
    layers.push({
      id: "diorama-fg-frame",
      kind: "shape",
      shape: "ellipse",
      role: "foreground",
      anchorX: 0.5,
      anchorY: 0.5,
      x: Math.round(STAGE_W * 0.8),
      y: STAGE_H + 26,
      width: 360,
      height: 130,
      parallax: 1.32,
      color: "#050811",
      opacity: 0.76,
    });
  }
  return { layers, defaultFx: ["dust"] };
}

/** 2. 동일 구도 사건 전·후 디졸브 — 평온→사건 순간 크로스모프 + 전환 직후 폭발 잔불·임팩트 플래시. */
function buildBeforeAfterLayers(
  project: Project,
  input: DirectorShotInput,
  index: number,
  durationMs: number,
): { layers: AnimaticLayer[]; revealMs: number; defaultFx: DirectorFx[] } {
  const beforeId = input.resourceId?.trim();
  const afterId = input.afterResourceId?.trim();
  if (!beforeId || !hasOpeningImage(project, beforeId)) {
    throw new ToolError(`shots[${index}] (before-after) 에는 Before 그림 resourceId 가 필요합니다.`, { code: "resource-not-found" });
  }
  if (!afterId || !hasOpeningImage(project, afterId)) {
    throw new ToolError(`shots[${index}] (before-after) 에는 After 그림 afterResourceId 가 필요합니다.`, { code: "resource-not-found" });
  }
  const ratio = typeof input.revealAt === "number" && Number.isFinite(input.revealAt)
    ? Math.max(0.22, Math.min(0.78, input.revealAt))
    : 0.48;
  const revealMs = Math.round(durationMs * ratio);
  const fadeStart = Math.max(120, revealMs - Math.round(durationMs * 0.06));
  const fadeEnd = Math.min(durationMs - 160, revealMs + Math.round(durationMs * 0.09));
  const flashPeak = Math.min(durationMs - 80, revealMs + 50);
  const flashEnd = Math.min(durationMs, flashPeak + 380);
  const layers: AnimaticLayer[] = [
    {
      id: "ba-before",
      kind: "image",
      role: "background",
      resourceId: beforeId,
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      sampling: "linear",
    },
    {
      id: "ba-after",
      kind: "image",
      role: "background",
      resourceId: afterId,
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      sampling: "linear",
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: fadeStart, value: 0 },
          { atMs: fadeEnd, value: 1, ease: "ease-in-out" },
        ],
      },
    },
    // 사건 직후부터 터져 나오는 잔불 입자 (평온한 Before 구간엔 보이지 않아 대비 극대화)
    {
      id: "ba-after-sparks",
      kind: "particles",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#ffb65c",
      blend: "lighter",
      startMs: revealMs,
      opacity: 0,
      particles: { preset: "sparks", count: 44, seed: 89 + index * 17, speed: 44, size: 1.9 },
      keys: {
        opacity: [
          { atMs: revealMs, value: 0 },
          { atMs: Math.min(durationMs, revealMs + 280), value: 0.92, ease: "ease-out" },
        ],
      },
    },
    // 사건 직후 붉은/어두운 대기 비네트 글로우
    {
      id: "ba-crisis-glow",
      kind: "glow",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: Math.round(STAGE_H * 0.55),
      width: 360,
      height: 220,
      color: "#ff6b35",
      blend: "lighter",
      startMs: revealMs,
      opacity: 0,
      glow: { inner: 0.1, pulse: { hz: 1.4, amount: 0.25, pattern: "flicker", seed: 47 } },
      keys: {
        opacity: [{ atMs: revealMs, value: 0 }, { atMs: Math.min(durationMs, revealMs + 420), value: 0.24, ease: "ease-out" }],
      },
    },
    {
      id: "ba-flash",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#fff4d6",
      blend: "lighter",
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: Math.max(1, revealMs - 30), value: 0 },
          { atMs: flashPeak, value: 0.88, ease: "ease-out" },
          { atMs: flashEnd, value: 0, ease: "ease-in" },
        ],
      },
    },
  ];
  return { layers, revealMs, defaultFx: [] };
}

/** 3. 부분 생동 일러스트 (시네마그래프) — 정지 CG + 멀티 독립 광원(창문/등불 flicker) + 원근 2겹 입자. */
function buildLivingStillLayers(project: Project, input: DirectorShotInput, index: number, seed: number): { layers: AnimaticLayer[]; defaultFx: DirectorFx[] } {
  const resourceId = input.resourceId?.trim();
  if (!resourceId || !hasOpeningImage(project, resourceId)) {
    throw new ToolError(`shots[${index}] (living-still) 에는 그림 resourceId 가 필요합니다.`, { code: "resource-not-found" });
  }
  let region: AnimaticRegionLoop | undefined;
  if (input.livingRegion) {
    const r = input.livingRegion;
    if (r.mode === "palette-cycle") {
      const colors = (r.colors?.length ? r.colors.slice(0, 8) : ["#6ec6ff", "#c7ebff", "#ffffff"]).map((c) => safeHexColor(c, "#ffffff"));
      region = {
        x: Math.max(0, Math.round(r.x)),
        y: Math.max(0, Math.round(r.y)),
        width: Math.max(8, Math.round(r.width)),
        height: Math.max(8, Math.round(r.height)),
        mode: "palette-cycle",
        colors,
        everyTicks: Math.max(1, Math.round(r.everyTicks ?? 10)),
        tickMs: 16,
      };
    } else {
      region = {
        x: Math.max(0, Math.round(r.x)),
        y: Math.max(0, Math.round(r.y)),
        width: Math.max(8, Math.round(r.width)),
        height: Math.max(8, Math.round(r.height)),
        mode: r.mode,
        pixels: Math.max(1, Math.min(16, Math.round(r.pixels ?? 1))),
        everyTicks: Math.max(1, Math.round(r.everyTicks ?? 4)),
        tickMs: 16,
        wrap: true,
      };
    }
  }
  const spots: readonly DirectorGlowSpotInput[] = input.glowSpots?.length
    ? input.glowSpots.slice(0, 4)
    : input.glowSpot
      ? [input.glowSpot]
      : [
        { x: Math.round(STAGE_W * 0.69), y: Math.round(STAGE_H * 0.64), width: 120, height: 105, color: "#ffd27d", pattern: "flicker" },
        { x: Math.round(STAGE_W * 0.36), y: Math.round(STAGE_H * 0.6), width: 96, height: 86, color: "#ffbe6b", pattern: "flicker" },
        { x: Math.round(STAGE_W * 0.16), y: Math.round(STAGE_H * 0.65), width: 72, height: 72, color: "#ffe3a3", pattern: "pulse" },
      ];
  const layers: AnimaticLayer[] = [
    {
      id: "living-bg",
      kind: "image",
      role: "background",
      resourceId,
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      sampling: "linear",
      ...(region ? { region } : {}),
    },
    // 상단 은은한 대기 달빛/하늘 글로우
    {
      id: "living-sky-glow",
      kind: "glow",
      role: "effect",
      anchorX: 0.5,
      anchorY: 0.5,
      x: Math.round(STAGE_W * 0.62),
      y: Math.round(STAGE_H * 0.2),
      width: 280,
      height: 150,
      color: "#b8dcff",
      blend: "screen",
      opacity: 0.18,
      glow: { inner: 0.1, pulse: { hz: 0.28, amount: 0.16, pattern: "pulse", seed: seed + 3 } },
    },
    ...spots.map((spot, si): AnimaticLayer => ({
      id: `living-glow-${si + 1}`,
      kind: "glow",
      role: "effect",
      anchorX: 0.5,
      anchorY: 0.5,
      x: Math.round(spot.x),
      y: Math.round(spot.y),
      width: Math.max(24, Math.round(spot.width ?? 120)),
      height: Math.max(24, Math.round(spot.height ?? 110)),
      color: safeHexColor(spot.color, "#ffd27d"),
      blend: "lighter",
      opacity: 0.34,
      glow: {
        inner: 0.16,
        pulse: {
          hz: spot.pattern === "flicker" ? 2.2 + si * 0.5 : 0.55 + si * 0.15,
          amount: spot.pattern === "flicker" ? 0.34 : 0.24,
          pattern: spot.pattern ?? "flicker",
          seed: seed + 17 + si * 29,
        },
      },
    })),
  ];
  return { layers, defaultFx: ["dust"] };
}

/** 4. 만화 컷 분할 · 스플릿 패널 — BPM 탄성(back-out) 슬라이드 + 등장 플래시 + 리본 배지 라벨. */
function buildSplitPanelLayers(
  project: Project,
  input: DirectorShotInput,
  durationMs: number,
  beatMs: number,
  letterbox: number,
): { layers: AnimaticLayer[]; background: string; defaultFx: DirectorFx[] } {
  const rawPanels = Array.isArray(input.panels) && input.panels.length >= 2
    ? input.panels.slice(0, 4)
    : [
      { resourceId: input.resourceId, label: "ACT I", accentColor: "#38bdf8", slideFrom: "left" as const },
      { resourceId: input.afterResourceId ?? input.resourceId, label: "ACT II", accentColor: "#fbbf24", slideFrom: "top" as const },
      { resourceId: input.foregroundResourceId ?? input.resourceId, label: "ACT III", accentColor: "#fb7185", slideFrom: "right" as const },
    ];
  const n = rawPanels.length;
  const bar = Math.round(STAGE_H * letterbox);
  const topY = Math.max(12, bar + 10);
  const botY = Math.min(STAGE_H - 12, STAGE_H - bar - 10);
  const panelH = botY - topY;
  const padX = 14;
  const gap = 8;
  const slant = typeof input.slant === "number" && Number.isFinite(input.slant) ? Math.max(-28, Math.min(28, Math.round(input.slant))) : 16;
  const usableW = STAGE_W - padX * 2 - gap * (n - 1);
  const panelW = usableW / n;
  const stagger = Math.min(Math.round(beatMs * 0.72), Math.floor((durationMs - 900) / Math.max(1, n)));
  const defaultAccents = ["#38bdf8", "#fbbf24", "#fb7185", "#a78bfa"];
  const defaultBgs = ["#162235", "#261d36", "#331724", "#152b29"];

  const layers: AnimaticLayer[] = [];
  for (let i = 0; i < n; i += 1) {
    const panel = rawPanels[i]!;
    const x0 = padX + i * (panelW + gap);
    const x1 = x0 + panelW;
    const tlX = i === 0 ? x0 : x0 + slant / 2;
    const trX = i === n - 1 ? x1 : x1 + slant / 2;
    const brX = i === n - 1 ? x1 : x1 - slant / 2;
    const blX = i === 0 ? x0 : x0 - slant / 2;
    const points: [number, number][] = [
      [Math.round(tlX), topY],
      [Math.round(trX), topY],
      [Math.round(brX), botY],
      [Math.round(blX), botY],
    ];
    const borderColor = safeHexColor(panel.accentColor, defaultAccents[i % defaultAccents.length]!);
    const clip: AnimaticClip = { kind: "polygon", points, borderColor, borderWidth: 2.8 };
    const startMs = Math.min(durationMs - 400, i * Math.max(180, stagger));
    const popEnd = Math.min(durationMs - 100, startMs + 260);
    const panelCx = Math.round((tlX + trX + brX + blX) / 4);
    const panelCy = Math.round((topY + botY) / 2);

    layers.push({
      id: `panel-${i + 1}-bg`,
      kind: "shape",
      shape: "rect",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: defaultBgs[i % defaultBgs.length],
      startMs,
      opacity: 0,
      clip,
      keys: {
        opacity: [
          { atMs: startMs, value: 0 },
          { atMs: popEnd, value: 1, ease: "ease-out" },
        ],
      },
    });

    const rid = panel.resourceId?.trim();
    if (rid && hasOpeningImage(project, rid)) {
      const slide = panel.slideFrom ?? (i === 0 ? "left" : i === n - 1 ? "right" : "top");
      const dx = slide === "left" ? -46 : slide === "right" ? 46 : 0;
      const dy = slide === "top" ? -40 : slide === "bottom" ? 40 : 0;
      const imgH = Math.round(panelH * 1.18);
      const imgW = Math.round(Math.max(panelW + Math.abs(slant) + 36, imgH * 1.35));
      const slideEnd = Math.min(durationMs - 100, startMs + 420);
      layers.push({
        id: `panel-${i + 1}-img`,
        kind: "image",
        role: "foreground",
        space: "screen",
        resourceId: rid,
        anchorX: 0.5,
        anchorY: 0.5,
        x: panelCx,
        y: panelCy,
        width: imgW,
        height: imgH,
        sampling: panel.sampling ?? "linear",
        ...(panel.tintColor ? { tint: { color: safeHexColor(panel.tintColor, borderColor), amount: 0.55 } } : {}),
        startMs,
        opacity: 0,
        clip: { kind: "polygon", points },
        keys: {
          opacity: [
            { atMs: startMs, value: 0 },
            { atMs: popEnd, value: 1, ease: "ease-out" },
          ],
          ...(dx !== 0 ? { x: [{ atMs: startMs, value: panelCx + dx }, { atMs: slideEnd, value: panelCx, ease: "back-out" }] } : {}),
          ...(dy !== 0 ? { y: [{ atMs: startMs, value: panelCy + dy }, { atMs: slideEnd, value: panelCy, ease: "back-out" }] } : {}),
          scaleX: [{ atMs: startMs, value: 1.02 }, { atMs: durationMs, value: 1.12, ease: "ease-in-out" }],
          scaleY: [{ atMs: startMs, value: 1.02 }, { atMs: durationMs, value: 1.12, ease: "ease-in-out" }],
        },
      });
    }

    // 패널 등장 순간 짧은 백색 플래시 엣지
    layers.push({
      id: `panel-${i + 1}-flash`,
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#ffffff",
      blend: "lighter",
      startMs,
      endMs: Math.min(durationMs, startMs + 220),
      opacity: 0,
      clip: { kind: "polygon", points },
      keys: {
        opacity: [
          { atMs: startMs, value: 0.52 },
          { atMs: Math.min(durationMs, startMs + 220), value: 0, ease: "ease-out" },
        ],
      },
    });

    if (panel.label?.trim()) {
      const labelY = botY - 22;
      const labelW = Math.max(64, Math.round(panelW - 10));
      layers.push(
        {
          id: `panel-${i + 1}-ribbon`,
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: panelCx,
          y: labelY,
          width: Math.round(panelW + Math.abs(slant) + 16),
          height: 24,
          color: "rgba(6, 9, 16, 0.78)",
          startMs,
          opacity: 0,
          clip: { kind: "polygon", points },
          keys: { opacity: [{ atMs: startMs, value: 0 }, { atMs: popEnd, value: 1, ease: "ease-out" }] },
        },
        {
          id: `panel-${i + 1}-label`,
          kind: "text",
          role: "credit",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: panelCx,
          y: labelY,
          width: labelW,
          height: 20,
          text: panel.label.trim(),
          color: "#f8fafc",
          typography: { fontSize: 11, align: "center", weight: 700 },
          startMs,
          opacity: 0,
          clip: { kind: "polygon", points },
          keys: { opacity: [{ atMs: startMs, value: 0 }, { atMs: popEnd, value: 1, ease: "ease-out" }] },
        },
      );
    }
  }
  return { layers, background: "#080b12", defaultFx: ["dust"] };
}

/** 5. 키네틱 타이포 + 실루엣 몽타주 — 이중 오프셋 그림자 실루엣 + back-out 펀치 + 배경 비트 워터마크. */
function buildKineticBeatLayers(
  project: Project,
  input: DirectorShotInput,
  index: number,
  durationMs: number,
): { layers: AnimaticLayer[]; background: string; defaultFx: DirectorFx[] } {
  const accent = safeHexColor(input.accentColor, "#f43f5e");
  const moodBg: Record<DirectorMood, string> = {
    dark: "#0a0c14",
    noir: "#07090e",
    warm: "#1a100c",
    dusk: "#170e1c",
    bright: "#102033",
  };
  const background = moodBg[input.mood ?? "dark"] ?? "#0a0c14";
  const punchMs = Math.min(Math.round(durationMs * 0.25), 260);
  const hasSil = !!(input.resourceId?.trim() && hasOpeningImage(project, input.resourceId.trim()));
  const titleText = input.title?.trim() || project.system.titleScreen?.title || project.meta.title || "THE BEGINNING";
  const layers: AnimaticLayer[] = [
    // 배경 대형 반투명 비트 넘버 워터마크 (01, 02...)
    {
      id: "kb-watermark",
      kind: "text",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0.5,
      x: 16,
      y: CY - 46,
      width: 180,
      height: 92,
      text: String(index + 1).padStart(2, "0"),
      color: accent,
      typography: { fontSize: 78, align: "left", weight: 900, style: "ink" },
      opacity: 0.14,
    },
    {
      id: "kb-band",
      kind: "shape",
      shape: "rect",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0.5,
      x: 0,
      y: CY,
      width: STAGE_W,
      height: 86,
      color: accent,
      opacity: 0.24,
      keys: {
        scaleX: [
          { atMs: 0, value: 0.02 },
          { atMs: punchMs, value: 1, ease: "ease-out" },
        ],
      },
    },
    {
      id: "kb-line-top",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: CY - 44,
      width: STAGE_W,
      height: 2.2,
      color: accent,
      opacity: 0.95,
      keys: { scaleX: [{ atMs: 0, value: 0.05 }, { atMs: punchMs, value: 1, ease: "ease-out" }] },
    },
    {
      id: "kb-line-bot",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 1,
      anchorY: 0,
      x: STAGE_W,
      y: CY + 42,
      width: STAGE_W,
      height: 2.2,
      color: accent,
      opacity: 0.95,
      keys: { scaleX: [{ atMs: 0, value: 0.05 }, { atMs: punchMs, value: 1, ease: "ease-out" }] },
    },
  ];
  if (hasSil) {
    // 페르소나/애니 OP 스타일 이중 오프셋 그림자 실루엣 (8px 뒤로 살짝 어긋난 다크 고스트)
    layers.push(
      {
        id: "kb-sil-ghost",
        kind: "image",
        role: "foreground",
        space: "screen",
        resourceId: input.resourceId!.trim(),
        anchorX: 0.5,
        anchorY: 0.5,
        x: Math.round(STAGE_W * 0.79),
        y: CY + 6,
        width: 192,
        height: 192,
        sampling: "nearest",
        opacity: 0.42,
        tint: { color: "#000000", amount: 1 },
        keys: {
          x: [
            { atMs: 0, value: STAGE_W + 90 },
            { atMs: Math.min(durationMs, punchMs + 120), value: Math.round(STAGE_W * 0.79), ease: "back-out" },
            { atMs: durationMs, value: Math.round(STAGE_W * 0.76), ease: "linear" },
          ],
        },
      },
      {
        id: "kb-silhouette",
        kind: "image",
        role: "foreground",
        space: "screen",
        resourceId: input.resourceId!.trim(),
        anchorX: 0.5,
        anchorY: 0.5,
        x: Math.round(STAGE_W * 0.77),
        y: CY,
        width: 192,
        height: 192,
        sampling: "nearest",
        opacity: 0.95,
        tint: { color: accent, amount: 0.88 },
        outline: { color: "#ffffff", width: 2 },
        keys: {
          x: [
            { atMs: 0, value: STAGE_W + 70 },
            { atMs: Math.min(durationMs, punchMs + 90), value: Math.round(STAGE_W * 0.77), ease: "back-out" },
            { atMs: durationMs, value: Math.round(STAGE_W * 0.74), ease: "linear" },
          ],
        },
      },
    );
  }
  const headingSize = Array.from(titleText).length > 12 ? 24 : 30;
  layers.push({
    id: "kb-heading",
    kind: "text",
    role: "credit",
    space: "screen",
    anchorX: hasSil ? 0 : 0.5,
    anchorY: 0.5,
    x: hasSil ? 28 : CX,
    y: input.subtitle?.trim() ? CY - 10 : CY,
    width: hasSil ? 286 : STAGE_W - 48,
    height: 46,
    text: titleText,
    color: "#f8fafc",
    typography: { fontSize: headingSize, align: hasSil ? "left" : "center", weight: 800 },
    opacity: 0,
    keys: {
      opacity: [{ atMs: 0, value: 0 }, { atMs: Math.max(80, Math.round(punchMs * 0.65)), value: 1, ease: "ease-out" }],
      scaleX: [{ atMs: 0, value: 1.28 }, { atMs: punchMs, value: 1, ease: "back-out" }],
      scaleY: [{ atMs: 0, value: 1.28 }, { atMs: punchMs, value: 1, ease: "back-out" }],
    },
  });
  if (input.subtitle?.trim()) {
    layers.push({
      id: "kb-sub",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: hasSil ? 0 : 0.5,
      anchorY: 0.5,
      x: hasSil ? 30 : CX,
      y: CY + 21,
      width: hasSil ? 286 : STAGE_W - 64,
      height: 24,
      text: input.subtitle.trim(),
      color: accent,
      typography: { fontSize: 12, align: hasSil ? "left" : "center", weight: 700, typewriterMs: Math.min(440, Math.round(durationMs * 0.42)) },
      startMs: Math.min(durationMs - 200, Math.round(punchMs * 0.55)),
    });
  }
  return { layers, background, defaultFx: ["sparks"] };
}

interface DirectorStageConfig {
  readonly width: number;
  readonly height: number;
  readonly pixelGrid?: { readonly width: number; readonly height: number };
  readonly upscale: "smooth" | "nearest";
}

function appendUniqueLayers(target: AnimaticLayer[], extras: readonly AnimaticLayer[]): void {
  const seen = new Set(target.map((l) => l.id));
  for (const raw of extras) {
    let id = raw.id;
    let n = 2;
    while (seen.has(id)) {
      id = `${raw.id}_${n++}`;
    }
    seen.add(id);
    target.push(id === raw.id ? raw : { ...raw, id });
  }
}

const SPEAKER_ONLY_CAPTION_RE = /^[^:：]{1,16}[:：]\s*$/u;

function sanitizeCaptionLines(rawLines: readonly string[]): string[] {
  const trimmed = rawLines.map((line) => line.replace(/\s+/gu, " ").trim()).filter(Boolean);
  const out: string[] = [];
  for (let i = 0; i < trimmed.length; i += 1) {
    const line = trimmed[i]!;
    if (SPEAKER_ONLY_CAPTION_RE.test(line)) {
      // 본문 없이 '레오:' 만 단독 줄로 들어온 경우 다음 줄과 합치고, 다음 줄이 없으면 빈 화자 라벨만 4초 멈추지 않게 버린다(JRPG R6 01 P1).
      const next = trimmed[i + 1];
      if (next && !SPEAKER_ONLY_CAPTION_RE.test(next)) {
        out.push(`${line} ${next}`);
        i += 1;
      }
      continue;
    }
    out.push(line);
  }
  return out;
}

function resolveShotCaptions(input: DirectorShotInput): string[] {
  if (Array.isArray(input.captions) && input.captions.length > 0) return sanitizeCaptionLines(input.captions);
  const extra = input as unknown as { narration?: unknown; text?: unknown };
  const fallback = typeof extra.narration === "string" && extra.narration.trim()
    ? extra.narration.trim()
    : typeof extra.text === "string" && extra.text.trim()
      ? extra.text.trim()
      : "";
  if (!fallback) return [];
  const lines = sanitizeCaptionLines(fallback.split(/\r?\n/u));
  if (lines.length <= 4) return lines;
  return [...lines.slice(0, 3), lines.slice(3).join(" ")];
}

function buildDirectorShot(
  project: Project,
  input: DirectorShotInput,
  index: number,
  beatMs: number,
  letterbox: number,
  stage: DirectorStageConfig,
  globalVignette?: number,
  globalGrain?: number,
): CinematicScene {
  const template: DirectorTemplate = input.template ?? (Array.isArray(input.layers) && input.layers.length > 0 ? "custom" : ("key-cg" as DirectorTemplate));
  if (!(DIRECTOR_TEMPLATES as readonly string[]).includes(template)) {
    throw new ToolError(`shots[${index}].template 은 ${DIRECTOR_TEMPLATES.join("/")} 중 하나여야 합니다.`, { code: "invalid-args" });
  }
  const id = (input.id?.trim() || `op_shot_${index + 1}`).slice(0, 100);
  const resolvedCaptions = resolveShotCaptions(input);
  const durationMs = defaultDurationMs({ ...input, template, captions: resolvedCaptions }, beatMs);
  const motion: DirectorMotion = input.motion && (DIRECTOR_MOTIONS as readonly string[]).includes(input.motion)
    ? input.motion
    : defaultMotionFor(template, index);
  const fxInput = Array.isArray(input.fx) ? input.fx : [];
  const isParallax = template === "night-sky" || template === "sunset-sky" || template === "day-sky" || template === "cloud-sea" || template === "mountains" || template === "sea";
  const cam = buildCamera(motion, durationMs, isParallax || template === "diorama", fxInput.includes("shake"), beatMs);

  let background = typeof input.background === "string" && /^#[0-9a-f]{6}$/iu.test(input.background.trim()) ? input.background.trim() : "#04060e";
  const layers: AnimaticLayer[] = [];
  let autoFx: DirectorFx[] = [];
  let customSfxAtMs: number | undefined;
  let autoVignette: number | undefined;
  let autoGrain: number | undefined;
  let paper: AnimaticPaper | undefined = input.paper;
  let scanlines: AnimaticScanlines | undefined = input.scanlines;
  let ground: AnimaticGround | undefined = input.ground;
  let suppressTitleOverlay = template === "kinetic-beat";

  if (template === "custom") {
    const rawCustom = [
      ...(Array.isArray(input.layers) ? input.layers : []),
      ...(Array.isArray(input.extraLayers) ? input.extraLayers : []),
    ];
    const normalized = rawCustom.map((l, li) => normalizeCustomLayer(l, li, stage.width, stage.height, "cl"));
    const bgRes = input.resourceId?.trim();
    const hasBgImage = normalized.some((l) => l.kind === "image" && l.role === "background");
    if (bgRes && hasOpeningImage(project, bgRes) && !hasBgImage) {
      layers.push({
        id: "custom-bg",
        kind: "image",
        role: "background",
        resourceId: bgRes,
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: stage.width,
        height: stage.height,
        sampling: stage.pixelGrid ? "nearest" : "linear",
      });
    }
    appendUniqueLayers(layers, normalized);
    if (layers.length === 0 && !ground) {
      throw new ToolError(`shots[${index}] (custom) 에는 layers[], ground, 또는 resourceId 중 하나 이상이 필요합니다.`, { code: "invalid-args" });
    }
    // Scale optional director FX/title/caption helpers to native stage size without touching AI's custom coordinates.
    const helperLayers: AnimaticLayer[] = [];
    if (fxInput.length > 0) helperLayers.push(...buildFxLayers(fxInput, durationMs, beatMs, (index + 1) * 53));
    if (input.title?.trim()) helperLayers.push(...buildTitleOverlayLayers(input.title.trim(), input.subtitle, durationMs, beatMs, false));
    const captionColor = input.captionColor && /^#[0-9a-f]{6}$/iu.test(input.captionColor) ? input.captionColor : DEFAULT_CAPTION_COLOR;
    const captionLayer = buildCaptionLayer(resolvedCaptions, durationMs, beatMs, captionColor);
    if (captionLayer) helperLayers.push(captionLayer);
    if (helperLayers.length > 0) {
      const adaptedHelpers = adaptAnimaticStage(
        { width: STAGE_W, height: STAGE_H, background, layers: helperLayers },
        stage.width,
        stage.height,
      );
      appendUniqueLayers(layers, adaptedHelpers.layers);
    }
    const transKind = input.transition && (TRANSITION_KINDS as readonly string[]).includes(input.transition)
      ? input.transition
      : defaultTransitionFor(template, index);
    const transition: OpeningAnimatic["transition"] = transKind === "cut"
      ? { kind: "cut", durationMs: 0 }
      : {
        kind: transKind,
        durationMs: Math.min(durationMs, transKind === "flash" ? 260 : transKind === "dither" ? 600 : 550),
        color: transKind === "flash" ? "#fff6de" : "#04060e",
      };
    const audioCues = buildSfxCue(project, input.sfx, durationMs, beatMs, false);
    const defaultCam = adaptAnimaticStage(
      { width: STAGE_W, height: STAGE_H, background, layers: [], camera: cam.camera },
      stage.width,
      stage.height,
    ).camera;
    const effectiveCamera = input.camera ?? defaultCam;
    const effectiveVignette = globalVignette !== undefined ? globalVignette : autoVignette;
    const effectiveGrain = globalGrain !== undefined ? globalGrain : autoGrain;
    const composition: OpeningAnimatic = {
      width: stage.width,
      height: stage.height,
      background,
      letterbox,
      upscale: stage.upscale,
      ...(stage.pixelGrid ? { pixelGrid: stage.pixelGrid } : {}),
      layers,
      ...(effectiveCamera ? { camera: effectiveCamera } : {}),
      transition,
      ...(audioCues.length ? { audioCues } : {}),
      ...(effectiveVignette !== undefined && effectiveVignette > 0 ? { vignette: { strength: Math.min(1, effectiveVignette), color: "#000000" } } : {}),
      ...(effectiveGrain !== undefined && effectiveGrain > 0 ? { grain: { strength: Math.min(0.35, effectiveGrain), seed: (index + 1) * 31 } } : {}),
      ...(paper ? { paper } : {}),
      ...(scanlines ? { scanlines } : {}),
      ...(ground ? { ground } : {}),
    };
    validateOpeningAnimatic(composition, durationMs, `shots[${index}]`);
    return {
      id,
      kind: "animatic",
      narration: resolvedCaptions.join(" ").trim(),
      durationMs,
      composition,
    };
  }

  if ((EXTENDED_DIRECTOR_TEMPLATES as readonly string[]).includes(template) || isLibraryDirectorTemplate(template)) {
    const ext = isLibraryDirectorTemplate(template)
      ? buildLibraryDirectorTemplate(project, { ...input, template }, durationMs, beatMs)
      : buildExtendedDirectorTemplate(project, { ...input, template: template as ExtendedDirectorTemplate }, durationMs, beatMs);
    if (!input.background) background = ext.background;
    layers.push(...ext.layers);
    autoFx = ext.defaultFx as DirectorFx[];
    autoVignette = ext.vignette;
    autoGrain = ext.grain;
    paper = input.paper ?? ext.paper;
    scanlines = input.scanlines ?? ext.scanlines;
    ground = input.ground ?? ext.ground;
    if (ext.suppressTitleOverlay) suppressTitleOverlay = true;
    if (ext.shakeAtMs !== undefined && !cam.camera.shake && durationMs >= 800) {
      const at = Math.max(0, Math.min(durationMs - 240, ext.shakeAtMs));
      cam.camera.shake = { atMs: at, durationMs: Math.min(340, durationMs - at), amplitude: 4, frequency: 24, seed: 41 + index };
    }
  } else if (isParallax) {
    const pano = buildPanoramaLayers(template, cam);
    background = pano.background;
    layers.push(...pano.layers);
    autoFx = pano.defaultFx;
  } else if (template === "key-cg") {
    const resourceId = input.resourceId?.trim();
    if (!resourceId || !hasOpeningImage(project, resourceId)) {
      throw new ToolError(`shots[${index}] (key-cg) 에는 실제 그림 resourceId 가 필요합니다(generate_art{target:'opening'} 또는 list_opening_media).`, { code: "resource-not-found" });
    }
    layers.push({
      id: "cg-bg",
      kind: "image",
      role: "background",
      resourceId,
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      // 생성 CG / 스틸은 부드러운 축소(linear)로 480×270 원색을 온전히 유지한다(pixelGrid 64색 뭉개기 없음).
      sampling: "linear",
    });
  } else if (template === "diorama") {
    const dio = buildDioramaLayers(project, input, index, (index + 1) * 73);
    layers.push(...dio.layers);
    autoFx = dio.defaultFx;
    autoVignette = 0.34;
  } else if (template === "before-after") {
    const ba = buildBeforeAfterLayers(project, input, index, durationMs);
    layers.push(...ba.layers);
    autoFx = ba.defaultFx;
    customSfxAtMs = ba.revealMs;
    autoVignette = 0.3;
    if (!cam.camera.shake && durationMs >= 1000) {
      cam.camera.shake = {
        atMs: Math.max(0, Math.min(durationMs - 300, ba.revealMs - 30)),
        durationMs: Math.min(420, durationMs - Math.max(0, ba.revealMs - 30)),
        amplitude: 4.2,
        frequency: 24,
        seed: 29 + index,
      };
    }
  } else if (template === "living-still") {
    const ls = buildLivingStillLayers(project, input, index, (index + 1) * 61);
    layers.push(...ls.layers);
    autoFx = ls.defaultFx;
    autoVignette = 0.42;
    if (!input.motion) {
      cam.camera.zoom = 1.01;
      cam.camera.keys = {
        ...(cam.camera.keys ?? {}),
        zoom: [{ atMs: 0, value: 1.01 }, { atMs: durationMs, value: 1.07, ease: "ease-in-out" }],
      };
    }
  } else if (template === "split-panels") {
    const sp = buildSplitPanelLayers(project, input, durationMs, beatMs, letterbox);
    background = sp.background;
    layers.push(...sp.layers);
    autoFx = sp.defaultFx;
  } else if (template === "kinetic-beat") {
    const kb = buildKineticBeatLayers(project, input, index, durationMs);
    background = kb.background;
    layers.push(...kb.layers);
    autoFx = kb.defaultFx;
    autoVignette = 0.25;
  } else if (template === "map-tour") {
    layers.push(buildMapTourBackground(project, input));
    if (input.matchCut) {
      autoVignette = 0.38;
      cam.camera.zoom = 1.02;
      cam.camera.keys = {
        ...(cam.camera.keys ?? {}),
        zoom: [
          { atMs: 0, value: 1.02 },
          { atMs: Math.round(durationMs * 0.62), value: 1.1, ease: "ease-in-out" },
          { atMs: durationMs, value: 1.28, ease: "ease-in" },
        ],
      };
    }
  } else if (template === "title-card") {
    const resourceId = input.resourceId?.trim();
    if (resourceId && hasOpeningImage(project, resourceId)) {
      layers.push({
        id: "title-bg",
        kind: "image",
        role: "background",
        resourceId,
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: STAGE_W,
        height: STAGE_H,
        sampling: "linear",
      });
    } else {
      // 장르 중립 타이틀 배경(밤하늘·별 강제 없음) — mood 에 따라 어두운 톤·느와르·따뜻한 톤·노을·밝은 톤 단색+은은한 빛으로 구성.
      const mood: DirectorMood = input.mood && (DIRECTOR_MOODS as readonly string[]).includes(input.mood) ? input.mood : "dark";
      const moodPalette: Record<DirectorMood, { bg: string; band: string; glow: string; fx: DirectorFx[] }> = {
        dark: { bg: "#090c14", band: "#151c2e", glow: "#7aa6d6", fx: ["dust"] },
        noir: { bg: "#07090d", band: "#181d26", glow: "#68c4e8", fx: ["rain"] },
        warm: { bg: "#1c120d", band: "#332017", glow: "#f2b872", fx: ["dust"] },
        dusk: { bg: "#1a1019", band: "#331c2c", glow: "#e88d67", fx: ["dust"] },
        bright: { bg: "#162638", band: "#25405c", glow: "#cfe8ff", fx: ["shaft"] },
      };
      const pal = moodPalette[mood];
      background = pal.bg;
      layers.push(
        {
          id: "title-mood-band",
          kind: "shape",
          shape: "rect",
          role: "background",
          space: "screen",
          anchorX: 0,
          anchorY: 0.5,
          x: 0,
          y: CY,
          width: STAGE_W,
          height: Math.round(STAGE_H * 0.62),
          color: pal.band,
          opacity: 0.55,
        },
        {
          id: "title-mood-glow",
          kind: "glow",
          role: "effect",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: CX,
          y: Math.round(STAGE_H * 0.46),
          width: 340,
          height: 200,
          color: pal.glow,
          blend: "lighter",
          opacity: 0.22,
          glow: { inner: 0.08, pulse: { hz: 0.45, amount: 0.18, pattern: "pulse", seed: 71 } },
        },
      );
      autoFx = pal.fx;
    }
  }

  const combinedFx = fxInput.length > 0 ? fxInput : autoFx;
  layers.push(...buildFxLayers(combinedFx, durationMs, beatMs, (index + 1) * 53));

  const titleText = suppressTitleOverlay
    ? undefined
    : (input.title?.trim() || (template === "title-card" ? (project.system.titleScreen?.title || project.meta.title || "제목 없는 이야기") : undefined));
  if (titleText) {
    layers.push(...buildTitleOverlayLayers(titleText, input.subtitle, durationMs, beatMs, template === "title-card", {
      style: input.titleStyle,
      titleEn: input.titleEn,
      tone: input.titleTone,
      titleY: input.titleY,
      titleBackdrop: input.titleBackdrop,
      titleBackdropColor: input.titleBackdropColor,
      titleBackdropOpacity: input.titleBackdropOpacity,
      titleBackdropRevealMs: input.titleBackdropRevealMs,
      titleBackdropFeather: input.titleBackdropFeather,
      titleBackdropPadding: input.titleBackdropPadding,
    }));
  }

  const captionColor = input.captionColor && /^#[0-9a-f]{6}$/iu.test(input.captionColor) ? input.captionColor : DEFAULT_CAPTION_COLOR;
  const captionLayer = buildCaptionLayer(resolvedCaptions, durationMs, beatMs, captionColor);
  if (captionLayer) layers.push(captionLayer);

  const transKind = input.transition && (TRANSITION_KINDS as readonly string[]).includes(input.transition)
    ? input.transition
    : defaultTransitionFor(template, index);
  const transition: OpeningAnimatic["transition"] = transKind === "cut"
    ? { kind: "cut", durationMs: 0 }
    : {
      kind: transKind,
      durationMs: Math.min(durationMs, transKind === "flash" ? 260 : transKind === "dither" ? 600 : template === "kinetic-beat" ? 240 : 550),
      color: transKind === "flash" ? "#fff6de" : "#04060e",
    };

  const audioCues = buildSfxCue(project, input.sfx, durationMs, beatMs, template === "title-card");
  if (customSfxAtMs !== undefined && audioCues.length > 0) {
    const cue = audioCues[0]!;
    cue.atMs = Math.max(0, Math.min(durationMs - 100, customSfxAtMs));
    cue.durationMs = Math.min(cue.durationMs, Math.max(1, durationMs - cue.atMs));
  }
  const effectiveVignette = globalVignette !== undefined ? globalVignette : autoVignette;
  const effectiveGrain = globalGrain !== undefined ? globalGrain : autoGrain;
  const baseComposition: OpeningAnimatic = {
    width: STAGE_W,
    height: STAGE_H,
    background,
    letterbox,
    upscale: stage.upscale,
    ...(stage.pixelGrid ? { pixelGrid: stage.pixelGrid } : {}),
    layers,
    camera: cam.camera,
    transition,
    ...(audioCues.length ? { audioCues } : {}),
    ...(effectiveVignette !== undefined && effectiveVignette > 0 ? { vignette: { strength: Math.min(1, effectiveVignette), color: "#000000" } } : {}),
    ...(effectiveGrain !== undefined && effectiveGrain > 0 ? { grain: { strength: Math.min(0.35, effectiveGrain), seed: (index + 1) * 31 } } : {}),
    ...(paper ? { paper } : {}),
    ...(scanlines ? { scanlines } : {}),
    ...(ground ? { ground } : {}),
  };
  const adapted = adaptAnimaticStage(baseComposition, stage.width, stage.height);
  const finalLayers = [...adapted.layers];
  if (input.editorialText && Array.isArray(input.editorialText.lines) && input.editorialText.lines.length > 0) {
    const editorialLayers = buildEditorialTextLayers(input.editorialText, durationMs, stage.width, stage.height);
    appendUniqueLayers(finalLayers, editorialLayers);
  }
  if (Array.isArray(input.extraLayers) && input.extraLayers.length > 0) {
    const normalizedExtras = input.extraLayers.map((l, li) => normalizeCustomLayer(l, li, stage.width, stage.height, "xl"));
    appendUniqueLayers(finalLayers, normalizedExtras);
  }
  const resolvedCamera = input.camera
    ?? (input.cameraFocus
      ? buildFocusedCamera(input.cameraFocus, stage.width, stage.height, durationMs, fxInput.includes("shake"), beatMs)
      : adapted.camera);
  const composition: OpeningAnimatic = {
    ...adapted,
    layers: finalLayers,
    camera: resolvedCamera,
  };
  validateOpeningAnimatic(composition, durationMs, `shots[${index}]`);
  return {
    id,
    kind: "animatic",
    // Only bottom-bar captions populate scene.narration; editorialText renders natively on canvas
    // and must not trigger the player's fallback bottom dark subtitle overlay.
    narration: resolvedCaptions.join(" ").trim(),
    durationMs,
    composition,
  };
}

const CUSTOM_LAYER_SCHEMA: JsonSchema = {
  type: "object",
  additionalProperties: true,
  properties: {
    id: { type: "string" },
    kind: { type: "string", enum: ["image", "text", "shape", "path", "particles", "shaft", "glow", "emote", "caption"] },
    role: { type: "string", enum: ["background", "actor", "foreground", "prop", "effect", "credit"] },
    resourceId: { type: "string" },
    shape: { type: "string", enum: ["rect", "ellipse", "line", "ring", "diamond"] },
    text: { type: "string" },
    color: { type: "string" },
    x: { type: "number" },
    y: { type: "number" },
    width: { type: "number" },
    height: { type: "number" },
    anchorX: { type: "number" },
    anchorY: { type: "number" },
    rotation: { type: "number" },
    opacity: { type: "number" },
    startMs: { type: "integer" },
    endMs: { type: "integer" },
    space: { type: "string", enum: ["world", "screen"] },
    parallax: { type: "number" },
    blend: { type: "string", enum: ["source-over", "lighter", "screen", "multiply"] },
    sampling: { type: "string", enum: ["linear", "nearest"] },
  },
  description: "Full AnimaticLayer (also accepts keys, clip, path, boil, outline, typography, particles, glow, shaft, tint, region, sheet, crop, walk — see get_animatic_capabilities). Coordinates are in native stage width×height px.",
};

const SHOT_SCHEMA: JsonSchema = {
  type: "object",
  additionalProperties: false,
  properties: {
    id: { type: "string", description: "Optional unique shot id (default op_shot_1…)." },
    template: {
      type: "string",
      enum: [...DIRECTOR_TEMPLATES],
      description: "Use 'custom' (or omit when layers[] is given) to invent any original bespoke shot from scratch using generated CGs + clip/path/boil/outline/paper/ground/scanlines/keys! Or pick any of the 60 catalog inspirations as a fast starting block (key-cg, diorama, before-after, living-still, split-panels, kinetic-beat, map-tour, title-card, etc.) and remix freely with extraLayers[], labels[], paper, ground, scanlines, background, camera.",
    },
    mood: {
      type: "string",
      enum: [...DIRECTOR_MOODS],
      description: "Optional backdrop mood for title-card/kinetic-beat: dark | noir | warm | dusk | bright.",
    },
    durationMs: { type: "integer", description: "Optional shot duration in ms (800..20000 for kinetic-beat, 1200..20000 otherwise)." },
    resourceId: { type: "string", description: "Primary image resourceId (key-cg/diorama/before-after/living-still/cctv-quad/evidence-board/polaroid-memory/custom backdrop; optional silhouette for kinetic-beat or backdrop for title-card)." },
    labels: {
      type: "array",
      items: { type: "string" },
      description: "Story-specific headlines, camera names, card captions, alert/glitch text, or blueprint specs injected into templates (replaces any default placeholder text).",
    },
    background: { type: "string", description: "Custom #RRGGBB stage background color override." },
    layers: {
      type: "array",
      items: CUSTOM_LAYER_SCHEMA,
      description: "For template:'custom' — build any original multi-layer scene directly in stage width×height px (image/shape/path/text/particles/glow/shaft + clip/boil/outline/keys).",
    },
    extraLayers: {
      type: "array",
      items: CUSTOM_LAYER_SCHEMA,
      description: "Hybrid remix: append custom AnimaticLayer[] on top of ANY template in native stage width×height px.",
    },
    camera: {
      type: "object",
      additionalProperties: true,
      properties: {
        x: { type: "number" },
        y: { type: "number" },
        zoom: { type: "number" },
        rotation: { type: "number" },
      },
      description: "Optional custom camera override (also accepts keys:{x,y,zoom,rotation} and shake:{atMs,durationMs,amplitude,frequency,seed}).",
    },
    paper: {
      type: "object",
      additionalProperties: false,
      properties: {
        kind: { type: "string", enum: ["parchment", "notebook", "woodcut", "halftone", "blueprint", "film-sprocket", "newspaper", "hanji", "radar"] },
        opacity: { type: "number" },
      },
      required: ["kind"],
      description: "Optional substrate/paper overlay for custom shots or template remixing.",
    },
    ground: {
      type: "object",
      additionalProperties: false,
      properties: {
        horizonY: { type: "number" },
        colorA: { type: "string" },
        colorB: { type: "string" },
        fogColor: { type: "string" },
        speed: { type: "number" },
        style: { type: "string", enum: ["snow", "desert", "grid", "water", "road", "ocean", "starfield"] },
      },
      required: ["horizonY", "colorA", "colorB"],
      description: "Optional Mode-7 scrolling perspective ground plane for custom shots or template remixing.",
    },
    scanlines: {
      type: "object",
      additionalProperties: false,
      properties: {
        opacity: { type: "number" },
        step: { type: "integer" },
        glitch: { type: "number" },
        tint: { type: "string" },
      },
      description: "Optional CRT/VHS scanlines & glitch overlay.",
    },
    foregroundResourceId: { type: "string", description: "Optional transparent foreground PNG for diorama (moves at 1.24x parallax)." },
    silhouetteResourceId: { type: "string", description: "Optional midground silhouette image for diorama (moves at 0.72x parallax)." },
    afterResourceId: { type: "string", description: "Required for before-after: the second image revealed over resourceId." },
    revealAt: { type: "number", description: "Normalized morph moment 0.22..0.78 for before-after (default 0.48)." },
    livingRegion: {
      type: "object",
      additionalProperties: false,
      properties: {
        x: { type: "integer" }, y: { type: "integer" }, width: { type: "integer" }, height: { type: "integer" },
        mode: { type: "string", enum: ["palette-cycle", "scroll-x", "scroll-y"] },
        colors: { type: "array", items: { type: "string" } },
        pixels: { type: "integer" },
        everyTicks: { type: "integer" },
      },
      required: ["x", "y", "width", "height", "mode"],
      description: "Optional localized animated region for living-still.",
    },
    glowSpot: {
      type: "object",
      additionalProperties: false,
      properties: {
        x: { type: "integer" }, y: { type: "integer" }, width: { type: "integer" }, height: { type: "integer" },
        color: { type: "string" }, pattern: { type: "string", enum: ["pulse", "flicker"] },
      },
      required: ["x", "y"],
      description: "Optional localized pulse/flicker glow for living-still.",
    },
    glowSpots: {
      type: "array",
      items: {
        type: "object",
        additionalProperties: false,
        properties: {
          x: { type: "integer" }, y: { type: "integer" }, width: { type: "integer" }, height: { type: "integer" },
          color: { type: "string" }, pattern: { type: "string", enum: ["pulse", "flicker"] },
        },
        required: ["x", "y"],
      },
      description: "Optional 1–4 independent flicker/pulse light spots for living-still.",
    },
    panels: {
      type: "array",
      items: {
        type: "object",
        additionalProperties: false,
        properties: {
          resourceId: { type: "string" },
          label: { type: "string" },
          accentColor: { type: "string" },
          tintColor: { type: "string" },
          slideFrom: { type: "string", enum: ["left", "right", "top", "bottom"] },
          sampling: { type: "string", enum: ["linear", "nearest"] },
        },
      },
      description: "2–4 sequential comic/manga panels for split-panels.",
    },
    slant: { type: "integer", description: "Diagonal panel slant in stage px for split-panels (default 16)." },
    accentColor: { type: "string", description: "Accent #RRGGBB color for kinetic-beat, diorama, crt-terminal, shadow-puppet, sketchbook, or popup-collage." },
    matchCut: { type: "boolean", description: "For map-tour: zoom smoothly into focus at the end to hand off into author_opening_stage." },
    portraitResourceId: { type: "string", description: "Optional character bust pinned beside routes in tactical-map." },
    routes: {
      type: "array",
      items: {
        type: "object",
        additionalProperties: false,
        properties: {
          points: { type: "array", items: { type: "array", items: { type: "number" } } },
          color: { type: "string" },
          label: { type: "string" },
        },
        required: ["points"],
      },
      description: "Marching arrow routes for tactical-map.",
    },
    logLines: { type: "array", items: { type: "string" }, description: "Terminal boot lines for crt-terminal." },
    stampText: { type: "string", description: "Impact stamp text for crt-terminal (default CLASSIFIED)." },
    credits: {
      type: "array",
      items: {
        type: "object",
        additionalProperties: false,
        properties: { role: { type: "string" }, name: { type: "string" } },
        required: ["role", "name"],
      },
      description: "Film-style opening credit cards for long-march.",
    },
    poemLines: { type: "array", items: { type: "string" }, description: "1–2 poetic lines over silence before the vertical drop in poem-drop." },
    mapId: { type: "string", description: "For map-tour (defaults to project startMapId)." },
    focus: {
      type: "object",
      additionalProperties: false,
      properties: { x: { type: "integer" }, y: { type: "integer" } },
      required: ["x", "y"],
      description: "Map cell to center on for map-tour.",
    },
    motion: { type: "string", enum: [...DIRECTOR_MOTIONS], description: "Camera movement (pan-right, pan-left, tilt-down, tilt-up, zoom-in, zoom-out, drift, still)." },
    cameraFocus: {
      type: "object",
      additionalProperties: false,
      required: ["from", "to"],
      properties: {
        from: {
          type: "object",
          additionalProperties: false,
          required: ["x", "y", "zoom"],
          properties: {
            x: { type: "number", description: "Normalized 0..1 focal X (0=left, 0.5=center, 1=right)." },
            y: { type: "number", description: "Normalized 0..1 focal Y (0=top, 0.5=center, 1=bottom)." },
            zoom: { type: "number", description: "Zoom 1.01..2.0 (auto-clamped for 0px black edges)." },
          },
        },
        to: {
          type: "object",
          additionalProperties: false,
          required: ["x", "y", "zoom"],
          properties: {
            x: { type: "number" },
            y: { type: "number" },
            zoom: { type: "number" },
          },
        },
        ease: { type: "string", enum: ["linear", "ease-in", "ease-out", "ease-in-out"] },
      },
      description: "Subject-focused camera glide from focal point A to B (normalized 0..1 coordinates, mathematically clamped to guarantee 0px black borders). Prefer over generic 'motion' when directing eyes onto specific objects/characters.",
    },
    editorialText: {
      type: "object",
      additionalProperties: false,
      required: ["lines"],
      properties: {
        lines: { type: "array", items: { type: "string" }, minItems: 1, maxItems: 4, description: "1–4 concise poetic/editorial lines placed in negative space instead of a bottom letterbox bar." },
        writingMode: { type: "string", enum: ["auto", "vertical", "horizontal"], description: "'auto' (default): RTL vertical columns for CJK (ko/ja/zh), clean tracked horizontal serif for Latin/European/other languages." },
        font: { type: "string", enum: ["serif", "sans", "mono"], description: "Font preset (default 'serif' for restrained anime/editorial mood)." },
        anchor: {
          type: "object",
          additionalProperties: false,
          required: ["x", "y"],
          properties: { x: { type: "number" }, y: { type: "number" } },
          description: "Normalized 0..1 placement in open negative space (sky, quiet wall, calm water).",
        },
        align: { type: "string", enum: ["left", "center", "right"] },
        tone: { type: "string", enum: ["ink", "ivory"], description: "'ink' (dark ink + soft cream halo for bright/watercolor skies) or 'ivory' (warm ivory + dark halo for dusk/night)." },
        reveal: { type: "string", enum: ["glyph-fade", "typewriter", "none"], description: "Default 'glyph-fade' reveals one grapheme at a time with gentle opacity + drift." },
        stepMs: { type: "integer", description: "Delay between graphemes in ms (default 135 for CJK vertical, 46 for Latin horizontal)." },
        fontSize: { type: "number", description: "Font size in 480×270 reference units (auto-scaled to stage resolution; default 13)." },
        accentRule: { type: "boolean", description: "Draw a delicate 1px hairline accent bar beside/above the text (default true for 'none'/'wash', false for 'paper-strip'/'frosted-pill')." },
        accentColor: { type: "string", description: "Optional #RRGGBB hairline color." },
        appearAtMs: { type: "integer", description: "Start time in ms (default 420)." },
        backdrop: {
          type: "string",
          enum: ["none", "wash", "paper-strip", "frosted-pill"],
          description: "Optional contrast backing when text sits over busy art (windows, foliage, crowd, walls). Leave 'none' (default) on calm open sky; consider 'wash' (feathered watercolor mist blooming along text flow), 'paper-strip' (feathered translucent washi ribbon unrolling with tapered side hairlines), or 'frosted-pill' (soft rounded plate) ONLY if preview shows weak contrast.",
        },
        backdropColor: { type: "string", description: "Optional #RRGGBB backdrop color (defaults to warm paper #faf6ee for 'ink' or #161210 for 'ivory')." },
        backdropOpacity: { type: "number", description: "Optional 0..1 backdrop opacity (default ~0.78–0.84)." },
        backdropRevealMs: { type: "integer", description: "Optional 80..6000 ms duration for backdrop unroll/bloom speed (omit to auto-track glyph reveal speed)." },
        backdropFeather: { type: "number", description: "Optional 0..1 edge feather softness (0 = crisp edge, 0.5 = default washi feather, 1 = wide airy mist)." },
        backdropPadding: { type: "number", description: "Optional 0.4..2.0 backdrop margin/width scale multiplier (default 1.0)." },
      },
      description: "Restrained negative-space multilingual editorial typography (replaces chunky bottom-bar captions for anime/lyrical openings with letterbox:0).",
    },
    fx: {
      type: "array",
      items: { type: "string", enum: [...DIRECTOR_FX] },
      description: "Optional atmosphere/impact FX layers (stars, meteors, petals, snow, rain, sparks, dust, shaft, glow, flash-hit, shake, night-tint, dawn-tint, sepia-tint).",
    },
    sfx: { type: "string", enum: [...DIRECTOR_SFX], description: "Optional beat-synced bundled SFX (bell, gong, impact, magic, sword, hit) with automatic BGM ducking." },
    transition: { type: "string", enum: [...TRANSITION_KINDS], description: "Shot entry reveal (fade, dither, flash, cut, wipe-left, wipe-right, iris)." },
    captions: { type: "array", items: { type: "string" }, description: "1–3 concise bottom-bar narration lines, automatically timed to beats." },
    captionColor: { type: "string", description: "Optional #RRGGBB caption color (default #fff0dc)." },
    title: { type: "string", description: "Heading text for title-card (or overlay title on key-cg)." },
    subtitle: { type: "string", description: "Optional subtitle under title." },
    titleStyle: { type: "string", enum: ["scrim", "airy-serif"], description: "'scrim' (default dark band) or 'airy-serif' (no dark box; serif glyph-fade + hairline & diamond floating in open sky)." },
    titleEn: { type: "string", description: "Optional spaced secondary/English/romaji title beneath the hairline in 'airy-serif' mode." },
    titleTone: { type: "string", enum: ["ink", "ivory"], description: "'ink' (dark espresso on bright sky) or 'ivory' (warm ivory on dusk/night sky) for 'airy-serif'." },
    titleY: { type: "number", description: "Normalized 0..1 vertical center for 'airy-serif' title block (default 0.30, upper sky)." },
    titleBackdrop: { type: "string", enum: ["none", "wash", "paper-strip", "frosted-pill"], description: "Optional soft contrast backing behind 'airy-serif' title if the sky/art behind it is busy (default 'none')." },
    titleBackdropColor: { type: "string", description: "Optional #RRGGBB color for titleBackdrop." },
    titleBackdropOpacity: { type: "number", description: "Optional 0..1 opacity for titleBackdrop." },
    titleBackdropRevealMs: { type: "integer", description: "Optional 80..6000 ms unroll/bloom duration for titleBackdrop." },
    titleBackdropFeather: { type: "number", description: "Optional 0..1 edge feather softness for titleBackdrop." },
    titleBackdropPadding: { type: "number", description: "Optional 0.4..2.0 margin/size scale for titleBackdrop." },
  },
};

export const DIRECTOR_SHOT_SCHEMA: JsonSchema = SHOT_SCHEMA;

export interface CompiledDirectorSequence {
  readonly scenes: CinematicScene[];
  readonly stage: DirectorStageConfig;
  readonly pixelGrid?: { readonly width: number; readonly height: number };
  readonly bpm: number;
  readonly totalDurationMs: number;
}

/**
 * Shared compiler for `compose_opening` and `compose_ending` — compiles 1..10 high-level director shots
 * (all 60 motion templates, editorial/lyric negative-space typography, live map-tour, living-still, or custom layers)
 * at any playResolution or pixelGrid.
 */
export function compileDirectorShots(
  draft: Project,
  rawShots: readonly DirectorShotInput[],
  args: Record<string, unknown>,
  options?: { readonly defaultLetterbox?: number },
): CompiledDirectorSequence {
  if (!Array.isArray(rawShots) || rawShots.length === 0) {
    throw new ToolError("shots 배열에 최소 1개 이상의 샷을 넣으세요.", { code: "invalid-args" });
  }
  const stageSize = resolveOpeningStageSize(draft, { width: args.width, height: args.height });
  const rawGrid = args.pixelGrid as { width?: unknown; height?: unknown } | undefined;
  const pixelGrid = rawGrid && typeof rawGrid.width === "number" && typeof rawGrid.height === "number"
    ? {
      width: Math.max(16, Math.min(stageSize.width, Math.round(rawGrid.width))),
      height: Math.max(16, Math.min(stageSize.height, Math.round(rawGrid.height))),
    }
    : undefined;
  const upscale: "smooth" | "nearest" = args.upscale === "nearest" || args.upscale === "smooth"
    ? args.upscale
    : (pixelGrid ? "nearest" : "smooth");
  const stage: DirectorStageConfig = { width: stageSize.width, height: stageSize.height, ...(pixelGrid ? { pixelGrid } : {}), upscale };

  const bpm = typeof args.bpm === "number" && Number.isFinite(args.bpm) ? Math.max(50, Math.min(180, Math.round(args.bpm))) : 80;
  const beatMs = Math.round(60_000 / bpm);
  const letterbox = typeof args.letterbox === "number" && Number.isFinite(args.letterbox)
    ? Math.max(0, Math.min(0.2, args.letterbox))
    : (options?.defaultLetterbox ?? DEFAULT_LETTERBOX);
  const vignette = typeof args.vignette === "number" && Number.isFinite(args.vignette)
    ? Math.max(0, Math.min(1, args.vignette))
    : undefined;
  const grain = typeof args.grain === "number" && Number.isFinite(args.grain)
    ? Math.max(0, Math.min(0.35, args.grain))
    : undefined;

  const scenes: CinematicScene[] = rawShots.map((shot, idx) => buildDirectorShot(draft, shot, idx, beatMs, letterbox, stage, vignette, grain));
  const totalDurationMs = scenes.reduce((sum, s) => sum + s.durationMs, 0);
  return { scenes, stage, ...(pixelGrid ? { pixelGrid } : {}), bpm, totalDurationMs };
}

const composeOpening: ToolDefinition = {
  name: "compose_opening",
  description:
    "Compose a complete, cinema-grade opening sequence in ONE call at ANY resolution (auto-matches the project's playResolution — 4:3 320×240/640×480/1024×768, 16:9 480×270/1280×720/1920×1080, portrait, square, or explicit width×height & optional pixelGrid). " +
    "You are NEVER locked into preset templates: mix original template:'custom' shots (direct layers[] with generated CGs, polygon clip masks, draw-on path curves, boil, outline, Mode-7 ground, 9 paper textures, scanlines, back-out keys) freely with any of the 60 catalog inspirations (and remix templates with extraLayers[] and story-specific labels[]). Preserves any authored author_opening_stage.",
  mode: "write",
  parameters: {
    type: "object",
    additionalProperties: false,
    properties: {
      shots: { type: "array", items: SHOT_SCHEMA, minItems: 1, maxItems: 10, description: "Ordered list of 2–8 cinematic shots (mix custom bespoke shots, generated CGs, and remixed inspirations freely)." },
      width: { type: "integer", description: "Optional stage width 64..1920 (defaults to project playResolution if set, otherwise 480)." },
      height: { type: "integer", description: "Optional stage height 64..1920 (defaults to project playResolution if set, otherwise 270)." },
      pixelGrid: {
        type: "object",
        additionalProperties: false,
        properties: { width: { type: "integer" }, height: { type: "integer" } },
        required: ["width", "height"],
        description: "Optional retro integer pixel-art raster (e.g. {width:320,height:240} or {width:384,height:216}); omit for full-color smooth CGs.",
      },
      upscale: { type: "string", enum: ["smooth", "nearest"], description: "Stage scaling mode (defaults to 'nearest' when pixelGrid is set, else 'smooth')." },
      bpm: { type: "integer", description: "Optional music tempo for beat-aligned timing (default 80 BPM = 750ms/beat)." },
      musicResourceId: { type: "string", description: "Looping BGM resource id across the whole opening (omit to keep current or use starter track)." },
      entry: { type: "string", enum: ["new-game", "before-title", "attract"], description: "Playback entry timing (default new-game)." },
      letterbox: { type: "number", description: "Top/bottom cinematic bar ratio 0..0.2 (default 0.12; use 0 for full 4:3/portrait framing)." },
      vignette: { type: "number", description: "Optional cinema vignette strength 0..1 applied across shots." },
      grain: { type: "number", description: "Optional subtle film grain strength 0..0.35 applied across shots." },
    },
    required: ["shots"],
  },
  run(draft, args): ToolExecResult {
    const rawShots = args.shots as DirectorShotInput[];
    if (!Array.isArray(rawShots) || rawShots.length === 0) {
      throw new ToolError("shots 배열에 최소 1개 이상의 샷을 넣으세요.", { code: "invalid-args" });
    }
    const stageSize = resolveOpeningStageSize(draft, { width: args.width, height: args.height });
    const rawGrid = args.pixelGrid as { width?: unknown; height?: unknown } | undefined;
    const pixelGrid = rawGrid && typeof rawGrid.width === "number" && typeof rawGrid.height === "number"
      ? {
        width: Math.max(16, Math.min(stageSize.width, Math.round(rawGrid.width))),
        height: Math.max(16, Math.min(stageSize.height, Math.round(rawGrid.height))),
      }
      : undefined;
    const upscale: "smooth" | "nearest" = args.upscale === "nearest" || args.upscale === "smooth"
      ? args.upscale
      : (pixelGrid ? "nearest" : "smooth");
    const stage: DirectorStageConfig = { width: stageSize.width, height: stageSize.height, ...(pixelGrid ? { pixelGrid } : {}), upscale };

    const bpm = typeof args.bpm === "number" && Number.isFinite(args.bpm) ? Math.max(50, Math.min(180, Math.round(args.bpm))) : 80;
    const beatMs = Math.round(60_000 / bpm);
    const letterbox = typeof args.letterbox === "number" && Number.isFinite(args.letterbox)
      ? Math.max(0, Math.min(0.2, args.letterbox))
      : DEFAULT_LETTERBOX;
    const vignette = typeof args.vignette === "number" && Number.isFinite(args.vignette)
      ? Math.max(0, Math.min(1, args.vignette))
      : undefined;
    const grain = typeof args.grain === "number" && Number.isFinite(args.grain)
      ? Math.max(0, Math.min(0.35, args.grain))
      : undefined;

    const scenes: CinematicScene[] = rawShots.map((shot, idx) => buildDirectorShot(draft, shot, idx, beatMs, letterbox, stage, vignette, grain));

    let musicResourceId = draft.system.opening?.musicResourceId;
    if (typeof args.musicResourceId === "string" && args.musicResourceId.trim()) {
      const m = args.musicResourceId.trim();
      if (!catalogLookup(draft)("music", m)) {
        throw new ToolError(`음악 ${m} 을 찾을 수 없습니다. recommend_bgm 또는 list_opening_media(kind:'music') 에서 고르세요.`, { code: "resource-not-found" });
      }
      musicResourceId = m;
    } else if (!musicResourceId && catalogLookup(draft)("music", STARTER_TITLE_BGM_ID)) {
      musicResourceId = STARTER_TITLE_BGM_ID;
    }

    const prevEntry = draft.system.opening?.entry;
    let nextEntry: CinematicSequence["entry"] | undefined;
    if (args.entry === "new-game") {
      nextEntry = undefined;
    } else if (args.entry === "before-title") {
      nextEntry = { mode: "before-title" };
    } else if (args.entry === "attract") {
      nextEntry = prevEntry?.mode === "attract" ? structuredClone(prevEntry) : { mode: "attract" };
    } else if (prevEntry && prevEntry.mode !== "new-game") {
      nextEntry = structuredClone(prevEntry);
    }
    const next: CinematicSequence = keepOpeningStage(draft.system.opening, {
      enabled: true,
      skippable: true,
      ...(musicResourceId ? { musicResourceId } : {}),
      ...(nextEntry ? { entry: nextEntry } : {}),
      scenes,
    });
    draft.system.opening = next;
    delete draft.meta.oprnOpeningBook;

    const totalSec = (scenes.reduce((sum, s) => sum + s.durationMs, 0) / 1000).toFixed(1);
    return {
      summary: `시네마틱 오프닝 ${scenes.length}샷(${totalSec}초 · ${stage.width}×${stage.height}${pixelGrid ? ` · 도트격자 ${pixelGrid.width}×${pixelGrid.height}` : ""} · ${bpm} BPM)을 조립했습니다.${next.stage ? ` 뒤에 엔진 무대(${next.stage.mapId})가 이어집니다.` : ""}`,
      data: {
        stageSize: { width: stage.width, height: stage.height },
        ...(pixelGrid ? { pixelGrid } : {}),
        shots: scenes.map((s) => ({ id: s.id, durationMs: s.durationMs })),
        totalDurationMs: scenes.reduce((sum, s) => sum + s.durationMs, 0),
        musicResourceId: next.musicResourceId ?? null,
        stage: next.stage ?? null,
      },
    };
  },
};

export const OPENING_DIRECTOR_TOOLS: readonly ToolDefinition[] = [composeOpening];
