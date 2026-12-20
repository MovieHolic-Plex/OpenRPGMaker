import type { PlayResolution, Project, SystemRecords } from "@/project/types";

/** 옛 프로젝트(playResolution 생략)의 호환 폴백 해상도(320×240). */
export const DEFAULT_PLAY_RESOLUTION: Readonly<PlayResolution> = Object.freeze({
  width: 320,
  height: 240,
});

/** 새 프로젝트 기본 논리 해상도(1280×720, 16:9 HD)와 기본 카메라 배율(3배 = 26.7×15타일 시야). */
export const NEW_PROJECT_DEFAULT_PLAY_RESOLUTION: Readonly<PlayResolution> = Object.freeze({
  width: 1280,
  height: 720,
});

export const NEW_PROJECT_DEFAULT_CAMERA_ZOOM = 3;

/** 전신 양쪽 스탠딩(dual-fullbody-veil) 대화창 프리셋의 기본 고해상도 논리 화면(1024×768, 4:3)과 카메라 배율(3.2배 = 20×15타일 시야 유지). */
export const HIGH_RES_FULLBODY_PLAY_RESOLUTION: Readonly<PlayResolution> = Object.freeze({
  width: 1024,
  height: 768,
});

export const HIGH_RES_FULLBODY_CAMERA_ZOOM = 3.2;

/** 시네마틱 흉상 베일(cinematic-bust-veil) 대화창 프리셋의 기본 고해상도 16:9 논리 화면(1280×720)과 카메라 배율(3배). */
export const HIGH_RES_CINEMATIC_BUST_PLAY_RESOLUTION: Readonly<PlayResolution> = Object.freeze({
  width: 1280,
  height: 720,
});

export const HIGH_RES_CINEMATIC_BUST_CAMERA_ZOOM = 3;

export function isCrampedFullbodyPlayResolution(
  resolution: Readonly<PlayResolution> | undefined,
): boolean {
  return !resolution || (resolution.width <= 480 && resolution.height <= 320);
}

export function ensureHighResFullbodyPlayResolution(
  system: Pick<SystemRecords, "playResolution" | "cameraZoom">,
): boolean {
  if (!isCrampedFullbodyPlayResolution(system.playResolution)) return false;
  system.playResolution = { ...HIGH_RES_FULLBODY_PLAY_RESOLUTION };
  if (system.cameraZoom === undefined) {
    system.cameraZoom = HIGH_RES_FULLBODY_CAMERA_ZOOM;
  }
  return true;
}

export function ensureHighResCinematicBustPlayResolution(
  system: Pick<SystemRecords, "playResolution" | "cameraZoom" | "portraitStyle">,
): boolean {
  let changed = false;
  if (isCrampedFullbodyPlayResolution(system.playResolution)) {
    system.playResolution = { ...HIGH_RES_CINEMATIC_BUST_PLAY_RESOLUTION };
    if (system.cameraZoom === undefined) {
      system.cameraZoom = HIGH_RES_CINEMATIC_BUST_CAMERA_ZOOM;
    }
    changed = true;
  }
  if (system.portraitStyle !== "smooth") {
    system.portraitStyle = "smooth";
    changed = true;
  }
  return changed;
}
export const PLAY_RESOLUTION_LIMITS = Object.freeze({
  minWidth: 320,
  maxWidth: 1920,
  minHeight: 240,
  maxHeight: 1080,
});

export const PLAY_RESOLUTION_REFERENCE_TILE_SIZE = 16;

export type PlayResolutionAnalysis = {
  readonly aspectWidth: number;
  readonly aspectHeight: number;
  readonly tileColumns: number;
  readonly tileRows: number;
  readonly minMapWidth: number;
  readonly minMapHeight: number;
  readonly partialTileX: boolean;
  readonly partialTileY: boolean;
  readonly incompatibleMaps: readonly {
    readonly id: string;
    readonly name: string;
    readonly width: number;
    readonly height: number;
  }[];
};

/**
 * Normalize an authored logical viewport. The default is stored by omission so
 * legacy projects and explicit 320x240 projects have the same wire shape.
 *
 * `keepDefault`: 양쪽 전신(dual-fullbody-veil) 프로젝트는 「저작 없음」이면 1024×768 로 올라간다
 * (resolvePlayResolution). 그래서 그 프로젝트에서 작가가 320×240 을 직접 고르면 생략이 아니라
 * 값으로 남겨야 한다 — 생략하면 다시 1024×768 로 튀어 「해상도가 안 바뀐다」(2026-10-21 신고).
 */
export function normalizePlayResolution(
  value: unknown,
  options: { readonly keepDefault?: boolean } = {},
): PlayResolution | undefined {
  if (!value || typeof value !== "object" || Array.isArray(value)) return undefined;
  const candidate = value as { readonly width?: unknown; readonly height?: unknown };
  const width = clampDimension(
    candidate.width,
    DEFAULT_PLAY_RESOLUTION.width,
    PLAY_RESOLUTION_LIMITS.minWidth,
    PLAY_RESOLUTION_LIMITS.maxWidth,
  );
  const height = clampDimension(
    candidate.height,
    DEFAULT_PLAY_RESOLUTION.height,
    PLAY_RESOLUTION_LIMITS.minHeight,
    PLAY_RESOLUTION_LIMITS.maxHeight,
  );
  if (!options.keepDefault && width === DEFAULT_PLAY_RESOLUTION.width && height === DEFAULT_PLAY_RESOLUTION.height) return undefined;
  return { width, height };
}

/** 이 시스템에서 기본값(320×240)도 값으로 남겨야 하는가 — 양쪽 전신·시네마틱 흉상 대화창이면 생략이 고해상도를 뜻한다. */
export function keepsExplicitDefaultResolution(
  system: Pick<SystemRecords, "dialogueStyle"> | undefined,
): boolean {
  return system?.dialogueStyle === "dual-fullbody-veil" || system?.dialogueStyle === "cinematic-bust-veil";
}

export function resolvePlayResolution(
  system: Pick<SystemRecords, "playResolution" | "dialogueStyle"> | undefined,
): Readonly<PlayResolution> {
  // 양쪽 전신·시네마틱 흉상 고해상도 승격은 「작가가 아무 값도 안 정한」 프로젝트에만 한다. 작가가 고른 값
  // (480×270·320×240 포함)은 그대로 쓴다 — 예전에는 480×320 이하를 전부 1024×768 로 덮어서
  // 자료집에서 해상도를 골라도 화면·플레이가 그대로였다(2026-10-21 신고 「해상도 변경이 안 됨」).
  if (system?.dialogueStyle === "dual-fullbody-veil" && system.playResolution === undefined) {
    return HIGH_RES_FULLBODY_PLAY_RESOLUTION;
  }
  if (system?.dialogueStyle === "cinematic-bust-veil" && system.playResolution === undefined) {
    return HIGH_RES_CINEMATIC_BUST_PLAY_RESOLUTION;
  }
  return normalizePlayResolution(system?.playResolution, { keepDefault: true }) ?? DEFAULT_PLAY_RESOLUTION;
}

export function analyzePlayResolution(
  resolution: Readonly<PlayResolution>,
  maps: Project["maps"],
  referenceTileSize: number = PLAY_RESOLUTION_REFERENCE_TILE_SIZE,
  cameraZoom = 1,
): PlayResolutionAnalysis {
  const tileSize = Number.isFinite(referenceTileSize) && referenceTileSize > 0
    ? referenceTileSize
    : PLAY_RESOLUTION_REFERENCE_TILE_SIZE;
  const zoom = Number.isFinite(cameraZoom) && cameraZoom > 0 ? cameraZoom : 1;
  const effectiveTileSize = tileSize * zoom;
  const divisor = greatestCommonDivisor(resolution.width, resolution.height);
  const incompatibleMaps = Object.values(maps)
    .filter((map) => {
      const mapTileSize = Number.isFinite(map.tileSize) && map.tileSize > 0 ? map.tileSize : tileSize;
      const mapZoom = Number.isFinite(map.cameraZoom) && (map.cameraZoom ?? 0) > 0 ? (map.cameraZoom as number) : zoom;
      return map.width * mapTileSize * mapZoom < resolution.width || map.height * mapTileSize * mapZoom < resolution.height;
    })
    .map((map) => ({ id: map.id, name: map.name, width: map.width, height: map.height }));

  const tileColumns = resolution.width / effectiveTileSize;
  const tileRows = resolution.height / effectiveTileSize;

  return {
    aspectWidth: resolution.width / divisor,
    aspectHeight: resolution.height / divisor,
    tileColumns,
    tileRows,
    minMapWidth: Math.ceil(tileColumns),
    minMapHeight: Math.ceil(tileRows),
    partialTileX: Math.abs(tileColumns - Math.round(tileColumns)) > 1e-6,
    partialTileY: Math.abs(tileRows - Math.round(tileRows)) > 1e-6,
    incompatibleMaps,
  };
}

function clampDimension(value: unknown, fallback: number, min: number, max: number): number {
  const numeric = typeof value === "number" && Number.isFinite(value) ? Math.trunc(value) : fallback;
  return Math.max(min, Math.min(max, numeric));
}

function greatestCommonDivisor(left: number, right: number): number {
  let a = Math.max(1, Math.trunc(Math.abs(left)));
  let b = Math.max(1, Math.trunc(Math.abs(right)));
  while (b !== 0) {
    const remainder = a % b;
    a = b;
    b = remainder;
  }
  return a;
}
