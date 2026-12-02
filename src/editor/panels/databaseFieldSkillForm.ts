// editor/panels/databaseFieldSkillForm.ts
// 자료집 › 기술 탭의 「현장 커맨드 기술」 편집 폼 + 실시간 11×7 타일 도형·엄폐·넉백 시뮬레이터 캔버스.

import { numberField, selectLiteral } from "./databaseControls";
import { updateDatabaseRecord } from "@/editor/databaseActions";
import {
  FIELD_SKILL_COMBO_ZONES,
  FIELD_SKILL_DISPLACES,
  FIELD_SKILL_ELEMENTS,
  FIELD_SKILL_LOS,
  FIELD_SKILL_MOVES,
  FIELD_SKILL_SHAPES,
  resolveFieldSkillProfile,
} from "@/project/fieldCommandCombat";
import {
  FIELD_SKILL_CATALOG,
  FIELD_SKILL_CATEGORY_LABELS,
  findFieldSkillTemplate,
} from "@/project/fieldSkillCatalog";
import { store } from "@/project/store";
import type { FieldSkillProfile, SkillRecord } from "@/project/types";
import { el } from "@/util/dom";

const currentSkill = (record: SkillRecord): SkillRecord =>
  store.getCurrent().database.skills.find((s) => s.id === record.id) ?? record;

function drawSkillShapePreview(canvas: HTMLCanvasElement, profile: FieldSkillProfile): void {
  const cols = 11, rows = 7, cell = 24;
  canvas.width = cols * cell;
  canvas.height = rows * cell;
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  ctx.fillStyle = "#161926";
  ctx.fillRect(0, 0, canvas.width, canvas.height);

  // Tile grid
  ctx.strokeStyle = "#262c42";
  ctx.lineWidth = 1;
  for (let x = 0; x <= cols; x += 1) {
    ctx.beginPath(); ctx.moveTo(x * cell, 0); ctx.lineTo(x * cell, canvas.height); ctx.stroke();
  }
  for (let y = 0; y <= rows; y += 1) {
    ctx.beginPath(); ctx.moveTo(0, y * cell); ctx.lineTo(canvas.width, y * cell); ctx.stroke();
  }

  // Sample water puddle & stone pillar to illustrate Option 3 interactions
  if (profile.element === "lightning") {
    ctx.fillStyle = "rgba(46, 148, 244, 0.30)";
    ctx.fillRect(6 * cell, 3 * cell, 3 * cell, 2 * cell);
    ctx.strokeStyle = "rgba(120, 226, 255, 0.75)";
    ctx.strokeRect(6 * cell, 3 * cell, 3 * cell, 2 * cell);
  }
  if (profile.lineOfSight !== "ignoreWalls" || profile.displace === "knockback") {
    ctx.fillStyle = "#4d5370";
    ctx.fillRect(9 * cell + 2, 2 * cell + 2, cell - 4, cell - 4);
    ctx.strokeStyle = "#8a94ba";
    ctx.strokeRect(9 * cell + 2, 2 * cell + 2, cell - 4, cell - 4);
  }

  const cx = 2.5 * cell, cy = 4.5 * cell;
  const tx = 6.5 * cell, ty = 2.5 * cell;

  // AoE Shape Preview
  ctx.save();
  if (profile.comboZone === "triangle") {
    ctx.fillStyle = "rgba(88, 220, 255, 0.24)";
    ctx.strokeStyle = "#8cecff";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(8.5 * cell, 5.5 * cell);
    ctx.lineTo(5.5 * cell, 1.2 * cell);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
  } else if (profile.shape === "ray") {
    const dx = tx - cx, dy = ty - cy;
    const len = Math.max(1, Math.hypot(dx, dy));
    const ex = cx + (dx / len) * Math.min(7.5, profile.rangeTiles) * cell;
    const ey = cy + (dy / len) * Math.min(7.5, profile.rangeTiles) * cell;
    ctx.strokeStyle = "rgba(255, 206, 82, 0.32)";
    ctx.lineWidth = Math.max(10, profile.radiusTiles * cell);
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(ex, ey); ctx.stroke();
    ctx.strokeStyle = "#ffe27a";
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 3]);
    ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(ex, ey); ctx.stroke();
  } else if (profile.shape === "cone") {
    ctx.fillStyle = "rgba(255, 128, 72, 0.26)";
    ctx.strokeStyle = "#ffa872";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(tx + cell * 1.2, ty - cell * 1.3);
    ctx.lineTo(tx + cell * 1.6, ty + cell * 1.3);
    ctx.closePath();
    ctx.fill();
    ctx.stroke();
  } else {
    const center = profile.shape === "selfCircle" ? { x: cx, y: cy } : { x: tx, y: ty };
    const r = (profile.shape === "single" ? 0.65 : Math.min(3.0, profile.radiusTiles)) * cell;
    ctx.fillStyle = "rgba(255, 174, 66, 0.25)";
    ctx.strokeStyle = "#ffd26a";
    ctx.lineWidth = 2;
    ctx.setLineDash([4, 3]);
    ctx.beginPath();
    ctx.ellipse(center.x, center.y, r, r * 0.85, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.stroke();
  }
  ctx.restore();

  // Leap arc or knockback indicator
  if (profile.moveUser === "leapAdjacent" || profile.moveUser === "dashThrough") {
    ctx.strokeStyle = "#79e2ff";
    ctx.lineWidth = 1.8;
    ctx.setLineDash([3, 3]);
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.quadraticCurveTo((cx + tx) * 0.5, Math.min(cy, ty) - 24, tx - cell * 0.9, ty + cell * 0.4);
    ctx.stroke();
    ctx.setLineDash([]);
  }
  if (profile.displace === "knockback") {
    ctx.strokeStyle = "#ff8b72";
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(tx + 8, ty);
    ctx.lineTo(9 * cell, 2.5 * cell);
    ctx.stroke();
  } else if (profile.displace === "pullCenter") {
    ctx.strokeStyle = "#d49eff";
    ctx.lineWidth = 1.8;
    ctx.beginPath();
    ctx.moveTo(8.5 * cell, 4.2 * cell);
    ctx.lineTo(tx + 6, ty + 6);
    ctx.stroke();
  }

  // Caster dot (cyan) & Target dot (crimson)
  ctx.fillStyle = "#58c4ff";
  ctx.beginPath(); ctx.arc(cx, cy, 6, 0, Math.PI * 2); ctx.fill();
  ctx.fillStyle = "#ff6464";
  ctx.beginPath(); ctx.arc(tx, ty, 7, 0, Math.PI * 2); ctx.fill();
}

export function fieldSkillFields(record: SkillRecord, rerender: () => void): HTMLElement[] {
  const skillNow = currentSkill(record);
  const explicit = skillNow.fieldSkill;
  const resolved = resolveFieldSkillProfile(skillNow);

  const patchProfile = (mutate: (draft: FieldSkillProfile) => void): void => {
    const draft: FieldSkillProfile = structuredClone(currentSkill(record).fieldSkill ?? resolved);
    mutate(draft);
    updateDatabaseRecord("skills", record.id, { fieldSkill: draft });
  };

  const previewCanvas = document.createElement("canvas");
  Object.assign(previewCanvas.style, {
    width: "100%",
    maxWidth: "288px",
    height: "auto",
    borderRadius: "6px",
    border: "1px solid var(--border-subtle, rgba(120,130,160,0.35))",
    imageRendering: "pixelated",
    display: "block",
    margin: "4px 0 8px",
  });
  drawSkillShapePreview(previewCanvas, resolved);

  const templateOptions = ["__pick__", ...FIELD_SKILL_CATALOG.map((t) => t.templateId)] as const;
  const catalogPicker = selectLiteral(
    "전술 카탈로그 프리셋",
    "db-field-skill-fc-catalog",
    "__pick__",
    templateOptions,
    (pickedId) => {
      const tpl = findFieldSkillTemplate(pickedId);
      if (!tpl) return;
      const cur = currentSkill(record);
      updateDatabaseRecord("skills", record.id, {
        fieldSkill: structuredClone(tpl.fieldSkill),
        mpCost: { flat: tpl.mpCost, percentMax: 0 },
        power: tpl.power,
        scope: tpl.isHeal ? "allAllies" : "enemy",
        effect: tpl.isHeal
          ? { kind: "healing", statistic: "mind", affects: "hp" }
          : { kind: "damage", statistic: tpl.statistic, affects: "hp" },
        ...(!cur.description?.trim() ? { description: tpl.description } : {}),
      });
      rerender();
    },
  );

  const fields: HTMLElement[] = [
    catalogPicker,
    selectLiteral("모드", "db-field-skill-fc-mode", explicit ? "custom" : "auto", ["auto", "custom"], (value) => {
      if (value === "auto") updateDatabaseRecord("skills", record.id, { fieldSkill: undefined });
      else patchProfile(() => undefined);
      rerender();
    }),
    previewCanvas,
  ];

  if (explicit) {
    fields.push(
      selectLiteral("공간 도형", "db-field-skill-fc-shape", explicit.shape, [...FIELD_SKILL_SHAPES], (shape) => {
        patchProfile((d) => { d.shape = shape; });
        rerender();
      }),
      numberField("사거리(칸)", "db-field-skill-fc-range", explicit.rangeTiles, (v) => {
        patchProfile((d) => { d.rangeTiles = v; drawSkillShapePreview(previewCanvas, d); });
      }, { min: 1, max: 14, step: 0.5 }),
      numberField("폭·반경(칸)", "db-field-skill-fc-radius", explicit.radiusTiles, (v) => {
        patchProfile((d) => { d.radiusTiles = v; drawSkillShapePreview(previewCanvas, d); });
      }, { min: 0.5, max: 6, step: 0.2 }),
      selectLiteral("시전자 이동", "db-field-skill-fc-move", explicit.moveUser ?? "none", [...FIELD_SKILL_MOVES], (moveUser) => {
        patchProfile((d) => { d.moveUser = moveUser === "none" ? undefined : moveUser; });
        rerender();
      }),
      selectLiteral("적 변위(몰이·넉백)", "db-field-skill-fc-displace", explicit.displace ?? "none", [...FIELD_SKILL_DISPLACES], (displace) => {
        patchProfile((d) => {
          d.displace = displace === "none" ? undefined : displace;
          if (d.displace && !d.displaceTiles) d.displaceTiles = 2;
        });
        rerender();
      }),
      selectLiteral("기둥·벽 차폐(옵션 ③)", "db-field-skill-fc-los", explicit.lineOfSight ?? "wallBlocks", [...FIELD_SKILL_LOS], (los) => {
        patchProfile((d) => { d.lineOfSight = los; });
        rerender();
      }),
      selectLiteral("지형 반응 속성", "db-field-skill-fc-elem", explicit.element ?? "physical", [...FIELD_SKILL_ELEMENTS], (elem) => {
        patchProfile((d) => { d.element = elem; });
        rerender();
      }),
      selectLiteral("합체기 결계", "db-field-skill-fc-combo", explicit.comboZone ?? "none", [...FIELD_SKILL_COMBO_ZONES], (zone) => {
        patchProfile((d) => { d.comboZone = zone === "none" ? undefined : zone; });
        rerender();
      }),
    );
    if (explicit.displace && explicit.displace !== "none") {
      fields.push(
        numberField("변위 거리(칸)", "db-field-skill-fc-displace-tiles", explicit.displaceTiles ?? 2, (v) => {
          patchProfile((d) => { d.displaceTiles = v; });
        }, { min: 1, max: 5 }),
      );
    }
  } else {
    fields.push(
      el("p", {
        class: "db-skill-card-note",
        text: `자동 추론 중: 도형=${resolved.shape}, 사거리=${resolved.rangeTiles}칸, 폭/반경=${resolved.radiusTiles}칸. 직접 세밀하게 만지려면 모드를 「직접 지정」으로 바꾸세요.`,
      }),
    );
  }

  const labels: Record<string, string> = {
    __pick__: "— 전술 카탈로그(16종)에서 즉시 불러오기 —",
    ...Object.fromEntries(
      FIELD_SKILL_CATALOG.map((t) => [
        t.templateId,
        `[${FIELD_SKILL_CATEGORY_LABELS[t.category]}] ${t.name} — ${t.tacticalSummary}`,
      ]),
    ),
    auto: "자동 추론 (기본)",
    custom: "직접 지정",
    single: "단일 표적",
    selfCircle: "자신 주변 원형 (회전베기)",
    targetCircle: "대상 중심 원형 폭발",
    ray: "시전자→대상 직선 관통",
    cone: "전방 원뿔 브레스",
    none: "없음",
    leapAdjacent: "대상 옆으로 도약 착지",
    dashThrough: "관통 돌진 이동",
    pullCenter: "중앙으로 끌어모음 (몰이)",
    knockback: "뒤로 밀치기 (벽 격돌·용암)",
    wallBlocks: "기둥·벽에 막힘 (엄폐 가능)",
    ignoreWalls: "지형 무시 (상공 낙하)",
    cross: "2인 X-교차 돌진",
    betweenLine: "2인 사이 직선 사슬",
    triangle: "3인 삼각 결계",
    physical: "물리",
    fire: "화염",
    ice: "빙결 (차징 브레이크)",
    lightning: "번개 (수면 감전 연쇄)",
    arcane: "비전",
  };
  for (const field of fields) {
    for (const option of field.querySelectorAll?.("option") ?? []) {
      if (labels[option.value]) option.textContent = labels[option.value]!;
    }
  }
  return fields;
}
