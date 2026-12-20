// editor/panels/databaseEnemyFieldChipPreview.ts
// 현장 커맨드 전투 모드의 「전투 몬스터」·「적 그룹」용 4방향 필드 보행 칩셋 해석 및 캔버스 미리보기(Phaser 비의존).

import { findCharsetAsset } from "@/assets/charsetCatalog";
import { resolveCharsetSheetCoords, type CharsetSheetGrid } from "@/assets/charsetFrameCrop";
import { CHARSET_FRAME_HEIGHT, CHARSET_FRAME_WIDTH, type CharsetDirection } from "@/assets/easyrpgRtp";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import {
  findGiantBossCharsetAsset,
  GIANT_BOSS_CELL_HEIGHT,
  GIANT_BOSS_CELL_WIDTH,
  GIANT_BOSS_CHARSET_ASSETS,
  matchGiantBossCharset,
} from "@/assets/giantBossCharsets";
import { applyAutoTransparencyKey } from "@/assets/transparentColorKey";
import { currentEnemy } from "@/editor/panels/databaseEnemyRecordSupport";
import { standInOriginalArt } from "@/project/defaults/currentMonsterStandIns";
import { uploadedAssetUrl } from "@/project/persistence/assetAccessors";
import { store } from "@/project/store";
import type { EnemyRecord, Project } from "@/project/types";
import { el } from "@/util/dom";

export interface ResolvedEditorFieldChip {
  readonly kind: "explicit-walk" | "giant-boss" | "native-charset" | "derived-foe";
  readonly textureKey: string;
  readonly characterIndex: number;
  readonly sheetUrl: string | undefined;
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly sheetGrid?: CharsetSheetGrid;
  readonly chipLabel: string;
  readonly sourceBadge: string;
  readonly isGiant: boolean;
}

const EDITOR_SLUG_TO_CHARSET: Readonly<Record<string, { textureKey: string; characterIndex: number; label: string; giant?: boolean }>> = {
  "slime-green": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "초록 슬라임" },
  "slime-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "슬라임" },
  "slime-blue": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "푸른 슬라임" },
  "slime-red": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "붉은 슬라임" },
  "slime-metal": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "금속 슬라임" },
  "slime-king": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 0, label: "슬라임 왕" },
  "skeleton-archer": { textureKey: "tex_oprn_charset_undead2", characterIndex: 3, label: "해골 숲 사수" },
  "mine-skel-archer": { textureKey: "tex_oprn_charset_undead2", characterIndex: 3, label: "해골 숲 사수" },
  "skeleton-bone": { textureKey: "tex_oprn_charset_undead2", characterIndex: 2, label: "해골 보병 전사" },
  "skeleton-01": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 4, label: "해골" },
  "skeleton-knight": { textureKey: "tex_oprn_charset_undead2", characterIndex: 1, label: "타락한 망자 기사" },
  "knight-fallen": { textureKey: "tex_oprn_charset_undead2", characterIndex: 1, label: "타락한 망자 기사" },
  "zombie-rot": { textureKey: "tex_oprn_charset_undead2", characterIndex: 0, label: "역병 좀비" },
  "ghoul-grave": { textureKey: "tex_oprn_charset_undead1", characterIndex: 7, label: "구울" },
  "mummy-bandage": { textureKey: "tex_oprn_charset_undead2", characterIndex: 4, label: "사막 미라" },
  "banshee-wail": { textureKey: "tex_oprn_charset_undead2", characterIndex: 6, label: "밴시 망령" },
  "wraith-dark": { textureKey: "tex_oprn_charset_undead2", characterIndex: 6, label: "밴시 망령" },
  "ghost-pale": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 3, label: "유령" },
  "lich-frost": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 6, label: "스켈레톤 메이지" },
  "golem-stone": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "스톤 골렘" },
  "golem-01": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "스톤 골렘" },
  "golem-iron": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "철 골렘" },
  "golem-crystal": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 4, label: "수정 골렘" },
  "golem-clay": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 5, label: "이끼 골렘" },
  "mimic-chest": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 0, label: "미믹" },
  "armor-living": { textureKey: "tex_easyrpg_charset_monster5", characterIndex: 1, label: "저주 갑옷" },
  "dragon": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤" },
  "dragon-red": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤" },
  "dragon-01": { textureKey: "tex_easyrpg_charset_monster3", characterIndex: 5, label: "붉은 드래곤" },
  "dragon-blue": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 1, label: "청룡" },
  "wyvern-cliff": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 5, label: "드레이크" },
  "dragon-bone": { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 1, label: "고대 해골 드래곤", giant: true },
  "behemoth-horn": { textureKey: "tex_oprn_boss_charset_undead1", characterIndex: 2, label: "거대 누더기 괴수", giant: true },
  "demon-lord": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 7, label: "마왕" },
  "imp-mischief": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 1, label: "붉은 악마" },
  "orc-warrior": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "오크" },
  "goblin-scout": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 2, label: "고블린" },
  "minotaur-maze": { textureKey: "tex_easyrpg_charset_monster1", characterIndex: 7, label: "미노타우르스" },
  "harpy-cliff": { textureKey: "tex_easyrpg_charset_monster2", characterIndex: 0, label: "하피" },
  "treant-ancient": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 0, label: "트렌트" },
  "mushroom-spore": { textureKey: "tex_easyrpg_charset_monster4", characterIndex: 1, label: "버섯 요정" },
  "wolf-grey": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 0, label: "들개" },
  "tiger-saber": { textureKey: "tex_easyrpg_charset_animal", characterIndex: 6, label: "호랑이" },
  "bird-hawk": { textureKey: "tex_oprn_charset_dawning_skybirds", characterIndex: 0, label: "매" },
  "bandit-mask": { textureKey: "tex_easyrpg_charset_actor2", characterIndex: 0, label: "산적" },
};

function resolveSheetGeometry(
  project: Project,
  textureKey: string,
): { sheetUrl: string | undefined; cellWidth: number; cellHeight: number; sheetGrid?: CharsetSheetGrid; sheetName: string; isGiant: boolean } {
  const uploaded = project.assets?.uploaded?.[textureKey];
  if (uploaded?.kind === "charset") {
    return {
      sheetUrl: uploadedAssetUrl(uploaded),
      cellWidth: CHARSET_FRAME_WIDTH,
      cellHeight: CHARSET_FRAME_HEIGHT,
      sheetName: uploaded.name || textureKey,
      isGiant: false,
    };
  }
  const giant = findGiantBossCharsetAsset(textureKey) ?? GIANT_BOSS_CHARSET_ASSETS.find((a) => a.textureKey === textureKey);
  if (giant) {
    return {
      sheetUrl: giant.path.startsWith("/") ? giant.path : `/${giant.path}`,
      cellWidth: giant.cellWidth ?? GIANT_BOSS_CELL_WIDTH,
      cellHeight: giant.cellHeight ?? GIANT_BOSS_CELL_HEIGHT,
      ...(giant.sheetGrid ? { sheetGrid: giant.sheetGrid } : {}),
      sheetName: giant.fileName.replace(/\.png$/i, "") || "UndeadBoss1 (3×3)",
      isGiant: true,
    };
  }
  const cat = findCharsetAsset(textureKey);
  if (cat) {
    return {
      sheetUrl: cat.path.startsWith("/") ? cat.path : `/${cat.path}`,
      cellWidth: CHARSET_FRAME_WIDTH,
      cellHeight: CHARSET_FRAME_HEIGHT,
      sheetName: cat.fileName.replace(/\.png$/i, "") || textureKey.replace(/^tex_(?:easyrpg|oprn)_charset_/, ""),
      isGiant: false,
    };
  }
  const url = resolveAssetResourceUrl(textureKey, { project });
  return {
    sheetUrl: url ?? undefined,
    cellWidth: CHARSET_FRAME_WIDTH,
    cellHeight: CHARSET_FRAME_HEIGHT,
    sheetName: textureKey,
    isGiant: false,
  };
}

export function resolveEditorEnemyFieldChip(project: Project, record: EnemyRecord): ResolvedEditorFieldChip {
  const isBoss = Boolean(record.fieldBoss) || (record.stats?.maxHp ?? 0) >= 450;

  if (record.walkChip?.characterResourceId) {
    const geom = resolveSheetGeometry(project, record.walkChip.characterResourceId);
    const idx = Math.max(0, Math.min(7, record.walkChip.characterIndex ?? 0));
    return {
      kind: geom.isGiant ? "giant-boss" : "explicit-walk",
      textureKey: record.walkChip.characterResourceId,
      characterIndex: idx,
      sheetUrl: geom.sheetUrl,
      cellWidth: geom.cellWidth,
      cellHeight: geom.cellHeight,
      ...(geom.sheetGrid ? { sheetGrid: geom.sheetGrid } : {}),
      chipLabel: `${geom.sheetName} #${idx}`,
      sourceBadge: "직접 지정 걷기 칩",
      isGiant: geom.isGiant,
    };
  }

  const bossMatch = matchGiantBossCharset(`${record.name} ${record.id}`, { bossContext: isBoss });
  if (bossMatch) {
    const geom = resolveSheetGeometry(project, bossMatch.asset.textureKey);
    return {
      kind: "giant-boss",
      textureKey: bossMatch.asset.textureKey,
      characterIndex: bossMatch.characterIndex,
      sheetUrl: geom.sheetUrl,
      cellWidth: geom.cellWidth,
      cellHeight: geom.cellHeight,
      ...(geom.sheetGrid ? { sheetGrid: geom.sheetGrid } : {}),
      chipLabel: `${bossMatch.semantic.label} (${geom.cellWidth}×${geom.cellHeight} 거대칩)`,
      sourceBadge: "자동 매칭 · 거대 보스칩",
      isGiant: true,
    };
  }

  const trueResourceId = standInOriginalArt(record) ?? record.monsterResourceId;
  const trueSlug = /^generated-enemy-(.+)$/.exec(trueResourceId ?? "")?.[1];
  const idSlug = record.id.replace(/^enemy_(?:v2_(?:boss|midBoss|field)_|path_[^_]+_)?/u, "").replace(/_/gu, "-");
  const slug = (idSlug && EDITOR_SLUG_TO_CHARSET[idSlug] ? idSlug : undefined)
    ?? (trueSlug && EDITOR_SLUG_TO_CHARSET[trueSlug] ? trueSlug : undefined);
  if (slug) {
    const entry = EDITOR_SLUG_TO_CHARSET[slug]!;
    const geom = resolveSheetGeometry(project, entry.textureKey);
    return {
      kind: entry.giant ? "giant-boss" : "native-charset",
      textureKey: entry.textureKey,
      characterIndex: entry.characterIndex,
      sheetUrl: geom.sheetUrl,
      cellWidth: geom.cellWidth,
      cellHeight: geom.cellHeight,
      chipLabel: `${entry.label} (${geom.sheetName} #${entry.characterIndex})`,
      sourceBadge: "자동 매칭 · 정규 4방향 필드칩",
      isGiant: Boolean(entry.giant),
    };
  }

  const hay = `${record.id} ${record.name}`.toLowerCase();
  const keywordSlug = /해골\s*(?:궁수|사수)|skeleton[_\s-]*archer/.test(hay) ? "skeleton-archer"
    : /해골\s*기사|망자\s*기사/.test(hay) ? "skeleton-knight"
    : /청룡|푸른\s*드래곤/.test(hay) ? "dragon-blue"
    : /드래곤|화룡|dragon/.test(hay) ? "dragon-red"
    : /드레이크|와이번|비룡/.test(hay) ? "wyvern-cliff"
    : /골렘|석상|golem/.test(hay) ? "golem-stone"
    : /유령|고스트|ghost/.test(hay) ? "ghost-pale"
    : /좀비|zombie/.test(hay) ? "zombie-rot"
    : /해골|skeleton/.test(hay) ? "skeleton-bone"
    : /슬라임|점액|slime/.test(hay) ? "slime-green"
    : /늑대|들개|wolf/.test(hay) ? "wolf-grey"
    : /오크|고블린|orc|goblin/.test(hay) ? "orc-warrior"
    : undefined;

  if (keywordSlug) {
    const entry = EDITOR_SLUG_TO_CHARSET[keywordSlug]!;
    const geom = resolveSheetGeometry(project, entry.textureKey);
    return {
      kind: "native-charset",
      textureKey: entry.textureKey,
      characterIndex: entry.characterIndex,
      sheetUrl: geom.sheetUrl,
      cellWidth: geom.cellWidth,
      cellHeight: geom.cellHeight,
      chipLabel: `${entry.label} (${geom.sheetName} #${entry.characterIndex})`,
      sourceBadge: "이름 추론 · 정규 4방향 필드칩",
      isGiant: false,
    };
  }

  const fallbackUrl = resolveAssetResourceUrl(record.monsterResourceId, { project });
  return {
    kind: "derived-foe",
    textureKey: record.monsterResourceId ?? "tex_easyrpg_charset_monster1",
    characterIndex: 0,
    sheetUrl: fallbackUrl || "/assets/easyrpg/charset/Monster1.png",
    cellWidth: CHARSET_FRAME_WIDTH,
    cellHeight: CHARSET_FRAME_HEIGHT,
    chipLabel: `${record.name || "몬스터"} (3×4 파생 필드칩)`,
    sourceBadge: "런타임 4방향 파생 보행칩",
    isGiant: false,
  };
}

export function extractKeyedCharsetCell(
  img: HTMLImageElement,
  sx: number,
  sy: number,
  cw: number,
  ch: number,
): CanvasImageSource {
  if (typeof document === "undefined" || cw <= 0 || ch <= 0) return img;
  const off = document.createElement("canvas");
  off.width = cw;
  off.height = ch;
  const ctx = off.getContext("2d", { willReadFrequently: true });
  if (!ctx) return img;
  ctx.drawImage(img, sx, sy, cw, ch, 0, 0, cw, ch);
  try {
    const data = ctx.getImageData(0, 0, cw, ch);
    const px = data.data;
    // 이미 투명 픽셀이 있으면 알파 PNG 이므로 그대로 보존하고, 전부 불투명한 RTP 시트(Monster1~6 청록·녹색 배경)는 좌상단 모서리 색을 키아웃한다.
    let hasAlpha = false;
    for (let i = 3; i < px.length; i += 4) {
      if (px[i]! < 250) { hasAlpha = true; break; }
    }
    if (!hasAlpha && px.length >= 4) {
      const kr = px[0]!;
      const kg = px[1]!;
      const kb = px[2]!;
      for (let i = 0; i < px.length; i += 4) {
        if (Math.abs(px[i]! - kr) <= 6 && Math.abs(px[i + 1]! - kg) <= 6 && Math.abs(px[i + 2]! - kb) <= 6) {
          px[i + 3] = 0;
        }
      }
      ctx.putImageData(data, 0, 0);
    } else {
      applyAutoTransparencyKey(px, cw, ch);
      ctx.putImageData(data, 0, 0);
    }
  } catch {
    // ignore
  }
  return off;
}

/**
 * 전투 몬스터 탭 좌측 무대용 4방향 필드 보행 칩셋 프리뷰 카드.
 * 런타임 현장 커맨드 전투에서 실제로 걸어 다니는 남(▼)·서(◀)·동(▶)·북(▲) 4방향 프레임을 한눈에 보여준다.
 */
export function renderEnemyFieldChipStage(record: EnemyRecord): { element: HTMLElement; refresh: () => void } {
  const titleBadge = el("span", { class: "db-enemy-stage-status", text: "" });
  const heading = el("div", {
    class: "db-enemy-stage-heading",
    children: [el("span", { text: "현장 4방향 보행 칩셋" }), titleBadge],
  });
  const canvas = el("canvas", {
    dataset: { testid: "db-enemy-field-chip-canvas" },
    attrs: { width: "288", height: "112", "aria-label": "4방향 필드 보행 칩셋 미리보기" },
  }) as HTMLCanvasElement;
  canvas.style.width = "100%";
  canvas.style.height = "auto";
  canvas.style.display = "block";
  canvas.style.borderRadius = "6px";
  canvas.style.imageRendering = "pixelated";

  const dirLegend = el("div", {
    dataset: { testid: "db-enemy-field-chip-dirs" },
  });
  dirLegend.style.display = "grid";
  dirLegend.style.gridTemplateColumns = "repeat(4, minmax(0, 1fr))";
  dirLegend.style.textAlign = "center";
  dirLegend.style.fontSize = "11px";
  dirLegend.style.fontWeight = "600";
  dirLegend.style.color = "#e2e8f0";
  dirLegend.style.margin = "5px 0 2px";
  dirLegend.style.lineHeight = "1.3";

  const caption = el("p", { class: "db-ws-usage", dataset: { testid: "db-enemy-field-chip-caption" }, text: "" });
  caption.style.color = "#cbd5e1";
  caption.style.margin = "4px 0 0";
  caption.style.padding = "0 6px";
  const testBtn = el("button", {
    class: "db-ws-btn db-ws-btn-primary",
    text: "시험 전투",
    attrs: { type: "button" },
    dataset: { testid: "db-enemy-battle-test" },
    on: {
      click: async () => {
        const { openEnemyBattleTestModal } = await import("@/editor/panels/testPlayModal");
        await openEnemyBattleTestModal(record.id);
      },
    },
  });

  let lastSig = "";
  const drawEmptyGrid = (ctx: CanvasRenderingContext2D): void => {
    for (let y = 0; y < 7; y += 1) {
      for (let x = 0; x < 18; x += 1) {
        ctx.fillStyle = (x + y) % 2 === 0 ? "#1d2f24" : "#22382b";
        ctx.fillRect(x * 16, y * 16, 16, 16);
      }
    }
  };

  const renderDirLegend = (isDerived: boolean): void => {
    dirLegend.replaceChildren();
    if (isDerived) {
      dirLegend.style.gridTemplateColumns = "1fr";
      dirLegend.append(el("span", { text: "개전 시 3×4 필드 보행 칩 자동 파생" }));
      return;
    }
    dirLegend.style.gridTemplateColumns = "repeat(4, minmax(0, 1fr))";
    for (const label of ["▼ 남(정면)", "◀ 서(좌)", "▶ 동(우)", "▲ 북(후면)"]) {
      dirLegend.append(el("span", { text: label }));
    }
  };

  const refresh = (): void => {
    const project = store.getCurrent();
    const live = currentEnemy(record);
    const resolved = resolveEditorEnemyFieldChip(project, live);
    const sig = JSON.stringify([resolved.sheetUrl, resolved.characterIndex, resolved.kind, resolved.chipLabel]);
    if (sig === lastSig) return;
    lastSig = sig;

    titleBadge.textContent = resolved.sourceBadge;
    caption.textContent = `공용 필드 외형: ${resolved.chipLabel} · 현장 커맨드와 실시간 액션(2D 액션 RPG)·심볼 조우에서 모두 이 4방향 칩으로 걸어 다닙니다.`;
    renderDirLegend(resolved.kind === "derived-foe");

    const ctx = canvas.getContext("2d");
    if (!ctx) return;
    ctx.imageSmoothingEnabled = false;
    drawEmptyGrid(ctx);

    if (!resolved.sheetUrl || typeof Image === "undefined") return;
    const img = new Image();
    img.onload = () => {
      if (sig !== lastSig) return;
      ctx.imageSmoothingEnabled = false;
      drawEmptyGrid(ctx);

      if (resolved.kind === "derived-foe") {
        const source = extractKeyedCharsetCell(img, 0, 0, img.naturalWidth, img.naturalHeight);
        // 단일 몬스터 소스는 중앙에 2배율로 표시 (라벨은 하단 벡터 DOM 줄에서 선명하게 표기)
        const scale = Math.min(84 / Math.max(1, img.naturalWidth), 84 / Math.max(1, img.naturalHeight));
        const dw = Math.round(img.naturalWidth * scale);
        const dh = Math.round(img.naturalHeight * scale);
        ctx.drawImage(source, Math.round((288 - dw) / 2), Math.round((108 - dh) / 2), dw, dh);
        return;
      }

      // 정규 12×8 시트 및 단독 $single(3×1·3×2·3×4) 시트 통합 좌표 해석
      const cw = resolved.cellWidth;
      const ch = resolved.cellHeight;
      const dirs: readonly CharsetDirection[] = ["down", "left", "right", "up"];
      const scale = resolved.isGiant ? Math.min(1.5, 68 / Math.max(1, cw), 86 / Math.max(1, ch)) : 2;
      dirs.forEach((direction, i) => {
        const slotCenterX = 36 + i * 72;
        const coords = resolveCharsetSheetCoords({ characterIndex: resolved.characterIndex, direction, pattern: 1 }, resolved.sheetGrid);
        const sx = coords.column * cw;
        const sy = coords.row * ch;
        const dw = Math.round(cw * scale);
        const dh = Math.round(ch * scale);
        // 발밑 그림자 타원
        ctx.beginPath();
        ctx.ellipse(slotCenterX, 96, Math.max(12, dw * 0.36), 5, 0, 0, Math.PI * 2);
        ctx.fillStyle = "rgba(0,0,0,0.38)";
        ctx.fill();
        if (sx + cw <= img.naturalWidth && sy + ch <= img.naturalHeight) {
          const cellSource = extractKeyedCharsetCell(img, sx, sy, cw, ch);
          ctx.drawImage(cellSource, 0, 0, cw, ch, Math.round(slotCenterX - dw / 2), Math.round(96 - dh), dw, dh);
        }
      });
    };
    img.src = resolved.sheetUrl;
  };

  refresh();
  return {
    element: el("section", {
      class: "db-enemy-stage",
      dataset: { testid: "db-enemy-field-chip-stage" },
      attrs: { "aria-label": "몬스터 현장 보행 칩셋 미리보기" },
      children: [heading, canvas, dirLegend, caption, el("div", { class: "db-enemy-stage-toolbar", children: [testBtn] })],
    }),
    refresh,
  };
}
