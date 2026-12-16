import type { Project } from '../../project/types';
import { resolveAssetResourceUrl } from '../../assets/generatedAssetResourceResolver';
import { animaticResourceIds, animaticCaptionText, sampleAnimaticTrack } from '../../project/openingAnimatic';
import { measureOpeningAnimatic } from '../../project/openingAnimaticMeasure';
import { openingMapViewMapId } from '../../project/openingMapView';
import { declaredTurn } from '../v2/request/declaration';
import { deckFromHeader } from '../variation/pick';
import { assessOpeningQuality, isMovingPictureShot, OPENING_STYLE_GUIDE } from '../../project/openingQuality';

/**
 * Image transport only, never a saveable proposal. Avoid resending every draft PNG per preview.
 * 「게임 속 맵 그대로」 배경(map-view:<mapId>)은 그 맵과 칩셋이 있어야 그려진다 — 둘만 남긴다. 예전에는 맵을 다 비워서
 * 조수의 preview_opening_animatic 과 화면 검수가 이 배경을 매번 「애니메틱 맵 배경 없음」으로 못 찍었다(2026-10-26 hf2-school-claude-j80 2턴).
 */
export function openingImageProject(project: Project, resourceIds: readonly string[]): Project {
  const maps: Project['maps'] = {}, tilesets: Project['tilesets'] = {};
  for (const id of resourceIds) {
    const mapId = openingMapViewMapId(id), map = mapId ? project.maps[mapId] : undefined;
    if (!mapId || !map) continue;
    maps[mapId] = map;
    const tileset = project.tilesets[map.tilesetId];
    // 참고문서(MD·그림)는 그리기에 안 쓰인다 — 전송 사본을 무겁게 하지 않게 뺀다.
    if (tileset) { const { referenceDocuments: _docs, ...drawable } = tileset; tilesets[map.tilesetId] = drawable; }
  }
  return structuredClone({ ...project, maps, tilesets, database: {} as Project['database'], assets: { ...project.assets, sprites: {},
    uploaded: Object.fromEntries(resourceIds.flatMap(id => project.assets.uploaded[id] ? [[id, project.assets.uploaded[id]]] : [])),
  } });
}

/**
 * 장르 프리셋 지시문에는 제작 매뉴얼 전문(AUTHORING_PRESET_BEGIN … END)이 실린다. 매뉴얼의 「제목과 오프닝은 … 제작한다」는
 * 저작 규칙이지 사용자의 오프닝 요청이 아니다 — 판정에서 뺀다.
 * 왜(2026-10-07 실측): 매뉴얼 문장 때문에 첫 제작의 모든 팀원이 오프닝 제작 요청으로 판정됐다. 단계마다 도구가 고정이라
 * plan_opening·review_opening 을 부를 수 없는데도 끝마다 오프닝 재촉을 두 번씩 받았고, 팀 마지막 관문은 기록을 남길 수 없는
 * 오프닝 검토 영수증을 요구해 다 지은 게임을 「오프닝 제작 미완료」로 실패시켰다.
 */
export const OPENING_ANIMATIC_AUTHORING_TOOLS = [
  'recommend_opening_engine', 'compose_3d_opening', 'compose_opening', 'author_opening_stage', 'make_opening_storybook',
  'plan_opening', 'get_opening', 'get_opening_direction', 'get_animatic_capabilities',
  'list_opening_media', 'generate_opening_image', 'show_opening_image', 'generate_title_art', 'generate_art',
  'get_title_screen', 'set_title_screen', 'create_opening_animatic_shot', 'set_opening_pixel_grid',
  'place_opening_background', 'place_opening_charset_actor', 'apply_opening_walk',
  'set_opening_region_loop', 'upsert_opening_light_fx', 'upsert_opening_emote', 'set_opening_caption',
  'upsert_opening_layer', 'remove_opening_layer', 'animate_opening_layer', 'animate_opening_camera',
  'set_opening_transition', 'set_opening', 'edit_opening', 'preview_opening_animatic',
  'inspect_opening_timeline', 'review_opening', 'show_title_opening',
] as const;

const MONSTER_NOTE_HEADERS = [
  '[포획 없는 대회형 몬스터 게임 제작]',
  '[체육관 없는 도감 탐험형 몬스터 게임 제작]',
  '[몬스터 수집 의도 — 몬스터 키트]',
] as const;

export function withoutAuthoringPresetManual(task: string): string {
  const memoIndex = task.indexOf('\n\n[의도 메모');
  let out = memoIndex >= 0 ? task.slice(0, memoIndex) : task;
  while (true) {
    const start = out.indexOf('AUTHORING_PRESET_BEGIN ');
    if (start < 0) break;
    const endMark = out.indexOf('AUTHORING_PRESET_END', start);
    if (endMark < 0) { out = out.slice(0, start); break; }
    const nl = out.indexOf('\n', endMark);
    out = nl < 0 ? out.slice(0, start) : `${out.slice(0, start)}${out.slice(nl)}`;
  }
  for (const header of MONSTER_NOTE_HEADERS) {
    while (true) {
      const start = out.indexOf(header);
      if (start < 0) break;
      const blank = out.indexOf('\n\n', start);
      out = blank < 0 ? out.slice(0, start) : `${out.slice(0, start)}${out.slice(blank)}`;
    }
  }
  return out;
}

const OPENING_EXPLICIT_TOOLS = [
  'recommend_opening_engine',
  'plan_opening',
  'create_opening_animatic_shot',
  'set_opening_pixel_grid',
  'make_opening_storybook',
  'compose_opening',
  'compose_3d_opening',
  'author_opening_stage',
] as const;

/**
 * 전체 게임 첫 제작 요청인가 — 자연어 정규식 추측을 제거하고,
 * 구조화 선언(declare_turn.scope === "wholeGame")과 정본 장르 헤더(선택한 시작 장르 / 장르 프리셋)만 판정한다.
 */
export function requestsFullGameOpeningProduction(rawTask: string): boolean {
  const turn = declaredTurn(rawTask);
  if (turn) return turn.scope === 'wholeGame' && turn.genre !== 'monster';
  const task = withoutAuthoringPresetManual(rawTask).trim();
  if (!task) return false;
  return deckFromHeader(task) !== undefined;
}

export function requestsOpeningProduction(rawTask: string): boolean {
  const turn = declaredTurn(rawTask);
  if (turn?.topics?.includes('opening')) return true;
  const task = withoutAuthoringPresetManual(rawTask);
  return OPENING_EXPLICIT_TOOLS.some((tool) => task.includes(tool));
}

/** 정지 컷 나열이 아니라 실제 맵 위 인게임 컷신 오프닝 요청 — 명시적 도구 호출만 판정한다. */
export function requestsInGameOpening(rawTask: string): boolean {
  const task = withoutAuthoringPresetManual(rawTask);
  return task.includes('script_cutscene_staged');
}
// 평범한 사용자 문장이 「맵에서」에 걸려 인게임 컷신 요청으로 판정됐고, 조수는 애니메틱 대신 시작 맵 이벤트를 만들기 시작했다.
// 맵 낱말은 «그 맵 위에서 벌어지는 장면»을 말할 때만 인게임 신호다.

/** Evidence belongs to the executor, never to a model-supplied completed flag. */
export class PiOpeningProduction {
  private plan = false;
  private composedDeclaratively = false;
  private titleArt = false;
  private plannedShotCount = 0;
  private bible: Record<string, unknown> | null = null;
  private plannedAngles: string[] = [];
  private readonly critics = new Map<string, string>();
  private reviewed = '';
  private readonly viewed = new Map<string, string>();
  private readonly animatics = new Map<string, { fingerprint: string; times: number[] }>();
  readonly inGame: boolean;
  /** Ordinary new-game openings require moving visual direction (3D/2.5D, 2D motion/editorial, or live map stage) unless storybook was chosen. */
  readonly requiresPixelAnimatic: boolean;
  /** 인게임 컷신 객관 측정+독립 판정 결과 — 시작 맵 이벤트 명령 지문에 묶인다(바뀌면 무효). */
  private cutsceneReview?: { readonly fingerprint: string; readonly probeIssues: readonly string[]; readonly judge?: { readonly verdict: string; readonly fix: string; readonly scores: Readonly<Record<string, number>>; readonly judge: string } };
  recordCutsceneReview(fingerprint: string, probeIssues: readonly string[], judge?: { verdict: string; fix: string; scores: Record<string, number>; judge: string }): void { this.cutsceneReview = { fingerprint, probeIssues, ...(judge ? { judge } : {}) }; }
  hasCutsceneReview(fingerprint: string): boolean { return this.cutsceneReview?.fingerprint === fingerprint; }
  cutsceneFingerprint(project: Project): string { return JSON.stringify(project.maps[project.startMapId]?.events ?? []); }
  cutsceneReviewSummary(): string { const r = this.cutsceneReview; return r ? `측정 문제 ${r.probeIssues.length}건, 독립 판정 ${r.judge ? `${r.judge.judge}:${r.judge.verdict}` : '없음'}` : '미실시'; }
  constructor(readonly requested: boolean, private readonly task = '') {
    this.inGame = requested && requestsInGameOpening(task);
    this.requiresPixelAnimatic = requested && !this.inGame && !task.includes('make_opening_storybook');
  }
  record(name: string, ok: boolean, project: Project, args?: unknown): void {
    if (!ok) return;
    if (name === 'plan_opening') { this.plan = true; const shots = (args as { shots?: unknown } | undefined)?.shots; this.plannedShotCount = Array.isArray(shots) ? shots.length : 0;
      const bible = (args as { bible?: unknown } | undefined)?.bible; this.bible = bible && typeof bible === 'object' ? bible as Record<string, unknown> : null;
      this.plannedAngles = (Array.isArray(shots) ? shots : []).map(s => String((s as { angle?: unknown })?.angle ?? '').trim().toLowerCase()).filter(Boolean); }
    if (name === 'compose_3d_opening' || name === 'compose_opening' || name === 'author_opening_stage' || name === 'make_opening_storybook') {
      this.composedDeclaratively = true;
    }
    if (name === 'generate_title_art' || name === 'generate_art') this.titleArt = true;
    if (name === 'review_opening') this.reviewed = this.fingerprint(project);
  }
  /** 바이블의 화풍·팔레트를 컷마다 다시 적게 하지 않는다 — 모델이 직접 준 값이 우선이다. */
  withBible(args: Record<string, unknown>): Record<string, unknown> {
    if (!this.bible) return args;
    const out = { ...args };
    for (const key of ['artStyle', 'palette'] as const) if (out[key] === undefined && typeof this.bible[key] === 'string') out[key] = this.bible[key];
    return out;
  }
  critic(resourceId: string, verdict: string): void { this.critics.set(resourceId, verdict); }
  criticContext(args: Record<string, unknown>) {
    const text = (k: string) => typeof args[k] === 'string' ? args[k] as string : undefined;
    return { prompt: text('prompt') ?? '', focus: text('focus'), cast: text('cast'), angle: text('angle'), light: text('light'), palette: text('palette'), artStyle: text('artStyle'), captionSide: text('captionSide'),
      motifs: Array.isArray(this.bible?.motifs) ? this.bible!.motifs as string[] : [], previousAngles: this.plannedAngles };
  }
  saw(project: Project, resourceId: string): void {
    this.viewed.set(resourceId, this.media(project, resourceId));
  }
  private animaticFingerprint(project: Project, id: string): string {
    const s = project.system.opening?.scenes.find(s => s.id === id);
    return JSON.stringify([s, s?.kind === 'animatic' ? animaticResourceIds(s.composition).map(id => this.media(project, id)) : []]);
  }
  sawAnimatic(project: Project, shotId: string, times: number[]): void {
    const fingerprint = this.animaticFingerprint(project, shotId), previous = this.animatics.get(shotId);
    this.animatics.set(shotId, { fingerprint, times: [...new Set([...(previous?.fingerprint === fingerprint ? previous.times : []), ...times])] });
  }
  private media(project: Project, id: string): string { return JSON.stringify(project.assets.uploaded[id] ?? resolveAssetResourceUrl(id, { project }) ?? null); }
  fingerprint(project: Project): string { return JSON.stringify([project.system.opening ?? null,project.meta.oprnOpeningBook??null]); }
  inspect(project: Project, base: Project): string[] {
    if (!this.requested) return [];
    const issues: string[] = [];
    if (this.inGame) {
      const start = project.maps[project.startMapId], before = base.maps[base.startMapId];
      const startEvents = start?.events ?? [];
      const hasAutoTrigger = (evs: readonly unknown[]): boolean => evs.some((ev) => {
        const e = ev as { trigger?: { kind?: string }; pages?: { trigger?: { kind?: string } }[] };
        return e.trigger?.kind === 'auto' || (e.pages ?? []).some((p) => p.trigger?.kind === 'auto');
      });
      const walkEventNodes = (node: unknown, visit: (obj: Record<string, unknown>) => void): void => {
        if (Array.isArray(node)) { for (const item of node) walkEventNodes(item, visit); return; }
        if (!node || typeof node !== 'object') return;
        const obj = node as Record<string, unknown>;
        visit(obj);
        for (const v of Object.values(obj)) if (v && typeof v === 'object') walkEventNodes(v, visit);
      };
      const MOTION_KINDS = new Set(['move', 'moveRoute', 'setMoveRoute', 'camera', 'moveActor', 'scroll']);
      let hasMotion = false;
      let hasTint = false;
      const transferDests: string[] = [];
      const usedStrings = new Set<string>();
      const collectUsed = (node: unknown): void => {
        if (typeof node === 'string') { usedStrings.add(node); return; }
        if (Array.isArray(node)) { for (const item of node) collectUsed(item); return; }
        if (!node || typeof node !== 'object') return;
        for (const v of Object.values(node as Record<string, unknown>)) collectUsed(v);
      };
      walkEventNodes(startEvents, (obj) => {
        const kind = typeof obj.kind === 'string' ? obj.kind : '';
        const commandId = typeof obj.commandId === 'string' ? obj.commandId.toLowerCase() : '';
        if (MOTION_KINDS.has(kind)) hasMotion = true;
        if (commandId.startsWith('m2-') && (commandId.includes('move') || commandId.includes('scroll') || commandId.includes('camera'))) hasMotion = true;
        if (kind.toLowerCase().includes('tint') || commandId.includes('tint') || typeof obj.tintColor === 'string' || typeof obj.tintPreset === 'string') hasTint = true;
        if (kind === 'transfer' && typeof obj.mapId === 'string') transferDests.push(obj.mapId);
      });
      collectUsed(startEvents);
      const autoStart = hasAutoTrigger(startEvents);
      const unchangedEvents = JSON.stringify(startEvents) === JSON.stringify(before?.events ?? []);
      if (!start || (unchangedEvents && !autoStart)) issues.push('인게임 오프닝을 요청받았지만 시작 맵에 연출 이벤트가 없습니다. 시작 맵을 장면에 맞게 만들고 script_cutscene(또는 script_cutscene_staged)을 trigger:"auto", once:true로 넣으세요(find_tools 로 script_cutscene_staged 를 먼저 불러온 뒤 호출).');
      else {
        if (!autoStart) issues.push('시작 맵의 오프닝 이벤트가 자동 실행(trigger:"auto")이 아닙니다. 새 게임 직후 자동으로 재생되어야 합니다.');
        if (!hasMotion) issues.push('오프닝 이벤트에 인물 이동·카메라 연출이 없습니다. 인물이 걷고 카메라가 따라가거나 훑는 연출을 넣으세요.');
        // 다른 맵으로 옮긴 뒤 도착 맵에 이어지는 자동 연출이 없으면 장면이 거기서 끊긴다(실측: 침실→마을 전환 뒤 아무 일도 없던 오프닝).
        const dest = transferDests.find(id => id !== start.id && project.maps[id]);
        if (dest && !hasAutoTrigger(project.maps[dest]?.events ?? [])) issues.push(`오프닝이 맵 '${dest}' 로 옮겨 가지만 그 맵에 이어지는 자동(trigger:"auto") 연출이 없어 장면이 끊깁니다. 도착 맵의 연출을 script_cutscene_staged 로 이어 쓰거나, 한 맵 안에서 끝내세요.`);
        void hasTint;
      }
      // 객관 검증 — 조수의 보고가 아니라 측정치와 독립 판정자의 판정을 근거로 삼는다(runtime 이 바로 앞에서 실행해 기록한다).
      if (this.cutsceneReview && this.cutsceneReview.fingerprint === this.cutsceneFingerprint(project)) {
        issues.push(...this.cutsceneReview.probeIssues);
        const j = this.cutsceneReview.judge;
        if (j?.verdict === 'regenerate') issues.push(`독립 판정자(${j.judge})가 컷신을 합격시키지 않았습니다(${Object.entries(j.scores).map(([k, v]) => `${k} ${v}`).join(', ')}). 권고: ${j.fix}`);
      } else if (start && autoStart) issues.push('컷신의 객관 검증(측정·독립 판정)이 아직 실행되지 않았습니다.');
      // 만들어 둔 컷신 소품 그림이 있는데 이벤트가 하나도 안 쓰면(기본 Actor1 걷기만 나오는 실측) 병기·소품이 화면에 안 나온다.
      const madeSprites = Object.keys(project.assets.uploaded).filter(id => id.startsWith('cutscene_sprite_'));
      if (madeSprites.length && start && !madeSprites.some(id => usedStrings.has(id))) {
        const names = madeSprites.slice(0, 3);
        const example = JSON.stringify({ mapId: start.id, trigger: 'auto', actors: names.map((id, k) => ({ name: `주체${k + 1}`, resourceId: id, scale: 30 })), steps: [{ do: 'letterbox', show: true }, { do: 'tint', tintColor: '20,30,90,0.45', ms: 600 }, { do: 'weather', weather: 'snow', intensity: 0.7 }, ...names.map((_, k) => ({ do: 'enter', actor: `주체${k + 1}`, from: 'left', to: { fx: 0.7 - k * 0.2, fy: 0.72 }, ms: 7000, anim: 'bob', ...(k ? { withPrevious: true } : {}) })), { do: 'wait', ms: 800 }, ...names.map((_, k) => ({ do: 'exit', actor: `주체${k + 1}`, exitTo: 'right', ms: 5000, anim: 'bob', ...(k ? { withPrevious: true } : {}) })), { do: 'fade', direction: 'out', ms: 900 }, { do: 'fade', direction: 'in', ms: 600 }] });
        issues.push(`컷신 소품 그림 ${madeSprites.join(', ')} 이(가) 시작 맵 이벤트에 하나도 쓰이지 않았습니다. 지금 바로 script_cutscene_staged 를 호출하세요(안 불려 있으면 find_tools 로 먼저 불러온 뒤). 호출 형태 예(값은 이야기에 맞게 바꾸되 배우마다 enter 단계가 반드시 필요하고 배우는 resourceId 로 넘깁니다): ${example}`);
      }
      if (this.task.includes('generate_title_art') && !this.titleArt && !String(project.system.titleScreen?.backgroundResourceId ?? '').startsWith('title_art_')) issues.push('게임을 켜자마자 보이는 타이틀 화면이 기본 그림입니다. generate_title_art로 작품 전용 그림을 만드세요.');
      return issues;
    }
    if (this.fingerprint(project) === this.fingerprint(base)) issues.push('오프닝 설정이 요청 전과 같습니다. 실제 변경 또는 변경하지 못한 이유를 보고하세요.');
    if (this.task.includes('generate_title_art') && !this.titleArt && !String(project.system.titleScreen?.backgroundResourceId ?? '').startsWith('title_art_')) issues.push('요청에 게임을 켜자마자 보이는 첫 화면(타이틀)이 포함됩니다. 기본 이미지를 두지 말고 오프닝과 같은 화풍·모티프로 generate_title_art(artStyle·light·palette·candidates 지정)를 실행하고 set_title_screen으로 음악·효과를 구성하세요.');
    for (const sc of project.system.opening?.scenes ?? []) if ((sc.presentation?.text?.size ?? 0) > 16) issues.push(`${sc.id}: presentation.text.size ${sc.presentation!.text!.size}는 너무 큽니다. 무대는 320×240 논리 픽셀이라 화면에서 3배로 보입니다. 자막은 10~13, 장 제목은 최대 16으로 줄이세요.`);
    if (!this.plan && !this.composedDeclaratively) issues.push('recommend_opening_engine → compose_3d_opening / compose_opening / author_opening_stage / make_opening_storybook 으로 연출하거나, 저수준 애니메틱을 쓸 때는 plan_opening으로 사건·구도·연속성·플레이 진입을 설계하세요.');
    else if (this.plan && !this.bible) issues.push('plan_opening의 bible(전제·질문·모티프·팔레트·화풍·글 목소리)이 없습니다. 작품 고유 연출 기준을 먼저 세우세요.');
    if (this.plannedAngles.length >= 3) {
      const counts = new Map<string, number>(); for (const a of this.plannedAngles) counts.set(a, (counts.get(a) ?? 0) + 1);
      if (Math.max(...counts.values()) > Math.ceil(this.plannedAngles.length / 2)) issues.push('계획한 카메라 앵글이 절반 넘게 같습니다. 컷마다 위치·거리를 달리해 같은 엽서 구도를 반복하지 마세요.');
    }
    const opening = project.system.opening;
    if (!opening?.enabled || (!opening.scenes?.length && !opening.stage)) issues.push('지정한 위치에서 재생할 오프닝이 활성화되지 않았습니다.');
    const has3dScene = Boolean(opening?.scenes.some(s => s.kind === 'animatic' && Boolean(s.composition.engine3d)));
    if (this.plan && !this.composedDeclaratively && !has3dScene && this.plannedShotCount && opening?.scenes.length !== this.plannedShotCount && !opening?.scenes.some(s => s.kind === 'video')) issues.push(`제출한 계획 ${this.plannedShotCount}샷과 연결된 ${opening?.scenes.length ?? 0}장면이 다릅니다. 계획을 실제 장면으로 연결하거나 변경 이유를 반영해 계획을 수정하세요.`);
    for (const id of new Set((opening?.scenes ?? []).filter(s => s.kind === 'image').map(s => s.resourceId ?? ''))) {
      if (this.critics.get(id) === 'regenerate') issues.push(`독립 판정자가 그림 ${id}에 재생성을 권고했습니다(지시 없는 인물·결함·범용 벽지). 권고한 수정으로 다시 생성해 교체하세요.`);
      if (!id || this.viewed.get(id) !== this.media(project, id)) issues.push(`show_opening_image로 현재 그림 ${id || '(미지정)'}의 실제 이미지를 확인하세요. 이름 조회는 시각 검수가 아닙니다.`);
    }
    const storybookUsed = Boolean(project.meta.oprnOpeningBook) || this.task.includes('make_opening_storybook');
    if (this.requiresPixelAnimatic && !storybookUsed) {
      const quality = assessOpeningQuality(opening);
      if (!quality.ok) issues.push(`새 게임 오프닝을 요청받았습니다. 정지 그림 컷이나 자막 카드가 아니라 실제로 움직이는 장면/무대로 저작하세요 — ${quality.shortfalls.join(', ')}. ${OPENING_STYLE_GUIDE}`);
    }
    if (this.task.includes('set_opening_pixel_grid') && !opening?.scenes.some(s => isMovingPictureShot(s) && (Boolean(s.composition.engine3d) || Boolean(s.composition.pixelGrid) || s.composition.upscale === 'nearest' || s.composition.layers.some(l => l.kind === 'image' && l.role === 'background' && l.sampling === 'nearest')))) {
      issues.push('도트/픽셀 오프닝을 요청받았습니다. 움직이는 도트 그림 샷이 필요합니다 — compose_opening 샷에 도트 그림(nearest)을 쓰거나, 3D 픽셀 엔진(compose_3d_opening) 또는 create_opening_animatic_shot(384×216) → set_opening_pixel_grid 를 쓰세요.');
    }
    for (const scene of opening?.scenes ?? []) if (scene.kind === 'animatic') {
      const preview = this.animatics.get(scene.id);
      if (preview?.fingerprint !== this.animaticFingerprint(project, scene.id) || preview.times.length < 2 || Math.max(...preview.times) - Math.min(...preview.times) < scene.durationMs * 0.25) issues.push(`${scene.id}: 마지막 변경 뒤 preview_opening_animatic으로 충분히 떨어진2개 이상의 실제 시간 표본을 보세요.`);
      if (!scene.composition.layers.length && !scene.composition.engine3d) issues.push(`${scene.id}: 애니메틱 무대가 비어 있습니다.`);
      for (const voice of [scene.narration, ...animaticCaptionText(scene.composition)].filter(Boolean)) {
        const characters = [...voice.trim()].length, estimate = characters ? Math.ceil(1000 + characters / 6 * 1000) : 0;
        if (scene.durationMs > 0 && estimate > scene.durationMs) issues.push(`${scene.id}: 샷 ${scene.durationMs}ms 안에 자막·내레이션 ${characters}자를 읽어야 합니다(추정 ${estimate}ms). 큐 시각을 늘리거나 문장을 줄이세요.`);
      }
      for (const layer of scene.composition.layers) if (layer.walk) {
        const travelled = Math.abs(sampleAnimaticTrack(layer.keys?.x, scene.durationMs, layer.x) - sampleAnimaticTrack(layer.keys?.x, layer.startMs ?? 0, layer.x)) * Math.abs(layer.scaleX ?? 1);
        const steps = travelled / layer.walk.stride, remainder = Math.abs(steps - Math.round(steps));
        if (remainder > 0.25 && remainder < 0.75) issues.push(`${scene.id}/${layer.id}: 걷기가 보폭 ${layer.walk.stride}px의 ${(remainder * 100).toFixed(0)}% 지점에서 끝납니다 — 발이 반걸음에서 멈춥니다. 이동 거리를 보폭의 배수로 맞추거나 stride를 조절하세요.`);
      }
      if (scene.composition.pixelGrid) {
        const fractional = scene.composition.layers.filter(l => (l.kind === 'image' || l.kind === 'shape') && (!Number.isInteger(l.width) || !Number.isInteger(l.height))).map(l => l.id);
        if (fractional.length) issues.push(`${scene.id}: 픽셀 격자 ${scene.composition.pixelGrid.width}×${scene.composition.pixelGrid.height} 인데 레이어 ${fractional.join(', ')}의 width/height가 소수입니다. 정수로 맞춰야 그림이 정확한 격자 픽셀에 앉습니다.`);
        // 글자 크기는 격자 픽셀이다 — 무대가 격자보다 크면 작은 fontSize 가 격자 아래로 내려가 뭉개진다.
        for (const layer of scene.composition.layers) {
          const size = layer.kind === 'caption' ? layer.typography?.fontSize ?? 12 : layer.kind === 'text' ? layer.typography?.fontSize ?? 40 : undefined;
          if (size === undefined) continue;
          const gridPx = size; // 이미 격자 픽셀로 해석된다
          if (gridPx < 7) issues.push(`${scene.id}/${layer.id}: 격자 픽셀 ${gridPx}px 글자는 업스케일 뒤 읽히지 않습니다. 자막은 10~12, 장 제목은 14~20으로 올리세요.`);
          else if (gridPx > 24) issues.push(`${scene.id}/${layer.id}: 격자 픽셀 ${gridPx}px 글자는 무대를 덮습니다. 자막은 10~12로 줄이세요.`);
        }
        // charset 배우는 24×32 격자에 앉아야 한다 — 소수배로 늘리면 배경 픽셀과 크기가 달라진다.
        for (const layer of scene.composition.layers) {
          if (layer.kind !== 'image' || !layer.resourceId) continue;
          const asset = project.assets.uploaded[layer.resourceId];
          const frameWidth = layer.sheet?.frameWidth ?? (asset?.kind === 'charset' ? 24 : undefined);
          if (!frameWidth) continue;
          const ratio = layer.width / frameWidth;
          if (Math.abs(ratio - Math.round(ratio)) > 0.01) issues.push(`${scene.id}/${layer.id}: ${frameWidth}px 캐릭터 칩을 ${layer.width}px 로 그려 픽셀 크기가 배경과 다릅니다. 폭을 ${frameWidth}의 정수배(${Math.max(1, Math.round(ratio))}배 = ${frameWidth * Math.max(1, Math.round(ratio))}px)로 맞추세요.`);
        }
        // 격자 무대인데 아무것도 움직이지 않으면 «정지 그림 + 줄자» 이다.
        const alive = scene.composition.layers.filter(l => l.region || l.walk || l.particles || l.shaft || l.glow || l.emote
          || Object.keys(l.keys ?? {}).some(key => key !== 'opacity') || (l.sheet?.fps ?? 0) > 0);
        if (!alive.length) issues.push(`${scene.id}: 픽셀 격자 샷인데 실제로 움직이는 것이 없습니다. region 루프·shaft/glow pulse·particles·walk·emote 중 최소 하나를 넣으세요(정지 그림 + 카메라 이동뿐이면 미완성).`);
        for (const layer of scene.composition.layers) {
          if (layer.kind === 'image' && layer.region && (layer.region.mode === 'scroll-x' || layer.region.mode === 'scroll-y')) {
            const rW = layer.region.width ?? layer.width;
            const rH = layer.region.height ?? layer.height;
            if (rW >= scene.composition.width * 0.8 && rH >= scene.composition.height * 0.65) {
              issues.push(`${scene.id}/${layer.id}: 전체 배경(${rW}×${rH})에 ${layer.region.mode}를 걸어 지평선·건물이 화면 중앙에서 잘립니다. set_opening_region_loop로 상단 하늘 영역(예: y:0, height:52)에만 scroll-x를 걸거나 작은 영역 palette-cycle로 바꾸고, 전체 이동은 animate_opening_camera로 연출하세요.`);
            }
          }
        }
      }
    }
    const animatics = (opening?.scenes ?? []).filter((sc): sc is Extract<typeof sc, { kind: 'animatic' }> => sc.kind === 'animatic');
    const pixelShots = animatics.filter(sc => Boolean(sc.composition.pixelGrid));
    // 화풍 자물쇠(격자·배율·자막 색·움직임 수·말풍선·전환 호흡)는 저작값에서 바로 세어진다 — 같은 수치를
    // 조수의 완료 검토와 review_opening 이 함께 본다. 여기서는 화면 안 겹침처럼 샷 하나에만 걸리는 것만 더 본다.
    if (pixelShots.length) issues.push(...measureOpeningAnimatic(project).issues);
    if (pixelShots.length >= 4) {
      const lastShot = pixelShots[pixelShots.length - 1]!;
      const textLayers = lastShot.composition.layers.filter(l => l.kind === 'text');
      const propLayers = lastShot.composition.layers.filter(l => l.kind === 'image' && l.role !== 'background' && l.width <= 120 && l.height <= 120);
      for (const prop of propLayers) {
        for (const txt of textLayers) {
          const propBottom = prop.y + prop.height;
          const propRight = prop.x + prop.width;
          const txtBottom = txt.y + (txt.typography?.fontSize ?? 20) + 6;
          const txtRight = txt.x + txt.width;
          if (prop.y < txtBottom && propBottom > txt.y && prop.x < txtRight && propRight > txt.x) {
            issues.push(`${lastShot.id}: 소품/엠블럼 레이어 '${prop.id}'(y:${prop.y}..${propBottom})가 제목 글자 '${txt.id}'(y:${txt.y}..${txtBottom})와 겹칩니다. 엠블럼의 y를 상단(y:14..40)으로 옮겨 글자와 분리하세요.`);
          }
        }
      }
    }
    const stills = (opening?.scenes ?? []).filter(sc => sc.kind === 'image');
    const animaticScenes = (opening?.scenes ?? []).filter(sc => sc.kind === 'animatic');
    if (!storybookUsed && !opening?.stage && !animaticScenes.length && stills.length >= 1) {
      issues.push(`정지 그림 컷만 ${stills.length}장이고 움직이는 시네마틱 샷이나 실제 맵 무대가 없습니다. ${OPENING_STYLE_GUIDE}`);
    }
    if (!storybookUsed && stills.length >= 3 && stills.every(sc => !sc.direction?.layers?.length && !sc.direction?.effects?.length)) issues.push('모든 컷이 정지 그림 한 장 + 줌뿐입니다. compose_3d_opening / compose_opening / author_opening_stage 로 실제로 살아 움직이는 오프닝을 연출하세요.');
    if (this.reviewed !== this.fingerprint(project)) issues.push('마지막 변경 뒤 review_opening으로 연결·시간·읽기 속도를 검토하세요.');
    return issues;
  }
}

export const OPENING_PRODUCTION_PROMPT = `[오프닝 제작 — 6대 연출 패러다임 중 작품에 가장 어울리는 방식을 능동 선택]
단일 고정 템플릿(384×216 격자 한 가지 방식이나 key-cg→title-card 반복)을 모든 게임에 강제하지 마라. 먼저 get_opening · get_title_screen · 시작 맵을 확인하고 recommend_opening_engine({genre, setting, mood, stylePreference?})을 호출해 반환된 approaches(3~4가지 대안 방식)를 비교한 뒤, 아래 6가지 패러다임 중 이 작품의 시대·장르·초반 훅에 가장 어울리는 방식을 고른다:
1) 3D / 2.5D 공간 시네마 (compose_3d_opening 1회 선언형 호출):
   - hd2d-diorama: 정통 중세 판타지·마을/항구 JRPG (실제 OPRN 건물·수면 반사·일출 조명·원형 보케 DoF·배우 산책)
   - depth-mesh-25d: 신화·다크 판타지·시간여행·회화적 서사 (생성 CG 2~3장을 3D 깊이 변위 카메라·챕터 타이포로 연출)
   - ps1-retro-3d: 사이버펑크·SF 느와르·호러·디스토피아 (어파인 UV·버텍스 스냅·네온 안개)
   - pixelated-3d: 해양·군도·등대·비공정·스팀펑크 모험 (320×180 RenderPixelatedPass + 텍셀 스냅)
   - voxel-baked-ao: 동화·부유섬·신사·택틱스 SRPG (8배 마이크로 복셀 + Baked AO + 베벨 조명)
2) 테마형 2D 60기법 모션그래픽 & 백지 자유 합성 (compose_opening 1회 호출):
   - 무림·조선·동양 사극: sumi-ink-scroll · ukiyo-waves · sword-slash-reveal · lantern-festival
   - 고딕·예언·붕괴·회상: stained-glass · tarot-spread · blood-moon-eclipse · before-after
   - 전쟁·원정·연대기: tactical-map · long-march · duotone-clash · split-panels
   - 스팀펑크·기계·추리: clockwork-gears · blueprint-spec · train-window · crt-terminal · evidence-board
   - 또는 template:"custom" + layers[](clip 마스크, path 점진 선화/균열/궤적, paper 질감 9종, Mode-7 ground 7종, particles/glow)로 고유 시각 은유를 자유 작곡.
3) 여백 에디토리얼 · 애니 리릭 OP (compose_opening):
   - 연애·학원·청춘·감성 드라마에 추천. letterbox:0, cameraFocus:{from,to} 피사체 시선 유도, editorialText(세로 명조/세리프 여백 타이포 + 무언의 호흡 컷), titleStyle:"airy-serif" 조합.
4) 인게임 실제 맵 라이브 무대 (author_opening_stage):
   - 방탈출·주점 소동·코미디·현장 급습처럼 사건 한가운데(in medias res)에서 시작할 때 실제 맵 위 인물 이동·이모트·날씨/조명·대사로 연출한 뒤 즉시 조작을 넘긴다. (주의: 애니메틱 그림 레이어 위로 캐릭터 칩을 걷게 하면 opening-picture-walkers 결함이 나므로 걷는 연기는 반드시 author_opening_stage로 연출한다.)
5) 넘김형 삽화 그림책 프롤로그 (make_opening_storybook):
   - 전설·설화·우화·일기·사건 기록을 플레이어가 Enter로 한 장씩 넘기며 읽는 서사 도입(progression:"confirm", 4~7페이지).
6) 매치컷 하이브리드 & 정통 8/16비트 도트 격자:
   - 짧은 2~3샷 시네마(compose_3d_opening 또는 compose_opening map-tour matchCut:true) 직후 author_opening_stage로 실제 맵 배우에게 자연스럽게 연결하거나, 8/16비트 콘솔 감성을 의도할 때 create_opening_animatic_shot(384×216) + set_opening_pixel_grid로 저작한다.
계획·진행·최종 보고는 사용자가 요청한 언어로 작성한다. 한국어 요청이면 한국어로 보고한다. 이미지 모델용 프롬프트는 영어여도 된다.
각 애니메틱 샷의 배경 CG가 필요하면 generate_art(target:"opening") 또는 generate_opening_image(role:"backdrop")로 이 작품의 장르·시대에 맞는 전용 그림을 만들고 첫 샷의 resourceId를 referenceResourceId로 이어 화풍과 팔레트를 통일한다. 이미지 생성이 불가능하거나 실패하면 3D 공간 모듈, 백지 벡터/선화 레이어, map-tour, author_opening_stage로 지체 없이 완결한다.
애니메틱 샷을 이미 create_opening_animatic_shot으로 만들었다면 set_opening으로 다시 빈 composition을 보내지 않는다. set_opening은 각 장면의 composition:{shotId:"기존샷ID"} 별칭으로 현재 애니메틱을 저장하고, 이전 그림책/0ms 장면을 제거해 계획한 샷 수만 남긴다. 기존 샷을 replace해야 하면 clearLayers:true 없이는 교체하지 않는다.
get_opening.generatedStills에는 앞선 제작에서 만든 그림과 미연결 여부가 있다. 이미 생성한 그림을 활용하라는 요청이면 이 ID들을 실제로 보고 계획에 연결한다. list_opening_media는 프로젝트 그림을 공용 샘플보다 먼저 반환한다. 그림을 다시 만들기 전에 제작 중인 소재가 있는지 확인한다.
사용자가 언더테일 같은 서사 도입이나 그림책을 요청하거나 설화형 프롤로그가 어울리면 make_opening_storybook의 기본 progression=confirm으로 Enter까지 문장을 유지한다. 같은 그림은 여러 문장 페이지에 재사용하고 페이지마다 페이드/자동 넘김을 넣지 않는다. 새 음악을 원하면 get_music_composer/compose_music 또는 recommend_bgm으로 정서에 맞는 곡을 연결한다.
설명문을 배경 위에 반복하는 것으로 연출을 대체하지 않는다. 각 샷에서 무엇이 실제로 달라지고 다음 샷을 보고 싶게 하는지 정한다. 먼저 사건을 보여주고 필요한 문구만 붙인다. 동료 선택 전에는 이미 선택·소유한 동료처럼 그리지 않는다.
샷 사이의 시간대·광원·사건 결과를 유지한다. 꺼진 등대가 이유 없이 다시 켜지거나 같은 밤이 갑자기 노을로 바뀌면 생성 그림을 수정한다. 참고 그림의 분위기보다 현재 이야기의 사건 상태를 우선한다.
캐릭터와 장소가 나오면 show_opening_image로 실제 참고 외형을 보고 generate_opening_image의 referenceResourceIds로 전달한다. 새 그림은 실제 생성·등록된 resourceId만 사용한다. 생성 실패를 이름만 있는 리소스로 덮지 않는다.
plan_opening을 쓰는 저수준 경로에서는 bible에 한 줄 전제, 오프닝이 끝날 때의 단 하나의 질문, 반복 모티프 1~4개, 팔레트, 화풍 문장, 글의 목소리를 먼저 쓴다. 첫 컷은 설명이 아니라 질문을 던지는 구체적 이미지로 열고, 마지막 컷은 질문을 풀지 않고 첫 행동으로 넘긴다.
artStyle은 형용사가 아니라 기법으로 쓴다(예: "visible square pixels, 32-colour palette, hand-placed dithering, 1px outlines"). cast에는 나와도 되는 인물·생물을 적고, 사람이 없는 컷은 nobody로 적는다.
첫 컷과 사건이 벌어지는 핵심 컷은 candidates:3으로 뽑을 수 있다. 독립 판정자 권고(fix)가 오면 프롬프트에 반영해 다시 생성한다.
generate_opening_image는 컷마다 focus, angle(컷마다 다른 카메라 위치), light, palette, captionSide를 채우고 모든 컷을 눈높이 정면 엽서 구도로 반복하지 않는다.
구성·편집 후 preview_opening_animatic으로 각 샷의 초반·중반·후반 프레임을 확인하고 review_opening으로 연결·시간·읽기 속도를 검토한다.
get_opening_references에서 관련 게임의 실제 도입/타이틀 소개/홍보 영상과 확인 범위를 구별한다. 기법을 참고해 독자적인 사건과 화면을 저작하며 원작 소재를 게임 리소스로 복사하지 않는다.
에메랄드 교수의 Enter 확인식 소개에 눈깜빡임·말하기·손짓이 필요하면 실제로 그린 가로 포즈 스트립과 정지 초상을 configure_opening_portrait_motion으로 연결한다. 마지막 변경 뒤 실제 native 픽셀 재생과 정본 저장·재로드를 별도로 검증한다.
인게임 오프닝: 요청이 «그림 나열이 아니라 실제 게임 장면/캐릭터가 움직이는 연출/컷신»이면 author_opening_stage 또는 시작 맵 위에서 script_cutscene_staged(또는 script_cutscene)에 trigger:"auto", once:true로 연출한다. ①중심 대상이 화면에 보이고 움직인다 ②크기·간격이 화면과 어울린다 ③색조·날씨가 이야기의 시간·기분과 맞는다 ④글자가 읽힌다 ⑤소리가 시각 사건과 같은 시각에 깔린다 ⑥끝나면 조작이 넘어간다.
오프닝은 플레이어가 게임을 켜자마자 보는 첫 화면(타이틀)까지 포함한다. 기본 타이틀 그림을 그대로 두지 말고 작품 전용 타이틀 그림(generate_art target:"title" 또는 generate_title_art)과 set_title_screen으로 타이틀 음악·로고 스타일·효과를 정한다.
영상·소리·이미지 가공이 필요하면 run_ffmpeg(inputs=리소스 id, args의 {in0}/{out})로 컷 이어붙이기·페이드·색 보정·소리 믹스·PNG→mp4를 직접 수행해 새 리소스로 등록한다.
타이틀 키아트의 prompt에는 주인공이나 작품의 상징 사물을 시선의 중심에 명시한다(빈 풍경 금지). 배경 키아트를 set_title_screen의 titleGraphic(로고 그림 전용)에 넣지 않는다 — 로고 그림이 없으면 mode:text.
타이틀/배경 이미지 생성이 실패하면 이미 업로드된 미사용 opening_still 전용 그림을 먼저 list_opening_media에서 골라 쓰고, 없으면 그림 설명이 이 장면과 가장 가까운 라이브러리 그림을 두고 모션·캡션·전환 작업을 계속한다. 이름만 보고 시대·장소가 다른 그림을 깔지 않는다.
384×216 도트 격자 애니메틱(set_opening_pixel_grid)을 선택했을 때는 모든 레이어 width/height를 정수로 맞추고, 전체 배경에 scroll-x/scroll-y를 걸지 않으며(하늘 띠나 작은 영역 palette-cycle만 허용), 전체 패닝은 animate_opening_camera로 연출한다.
글자 크기: 오프닝 무대는 320×240 논리 픽셀이 3배로 보인다. presentation.text.size는 8~64이고 재생이 그 숫자를 그대로 그린다. 자막은 10~13, 그림 위 장 제목은 보통 16 안쪽. 사용자가 제목 카드를 크게 달라고 하면 16을 넘겨도 된다(예: 28~40). 글자는 그림의 주 피사체를 가리지 않는 자리에 두고 한 컷 1~2줄로 줄인다. 큰 글씨를 기본으로 두지 않는다.
진행 중에는 지금 무엇을 하는지(후보 생성·판정·ffmpeg 등) 사용자에게 한 줄로 알리고 실행기가 띄우는 진행 표시와 모순되지 않게 한다.
시각 전달 증거와 구성 검토는 실행기가 확인한다. 실제 출하 플레이어의 재생·음악·Skip 검증은 별도이며 이 도구만으로 완료했다고 주장하지 않는다. 막힌 단계와 미검증 범위를 정확히 보고한다.`;
