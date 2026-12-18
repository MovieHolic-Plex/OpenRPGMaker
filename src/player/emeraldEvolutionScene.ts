import { resolveAssetResourceUrl } from '@/assets/generatedAssetResourceResolver';
import { bindEmeraldBattleSurface } from '@/player/emeraldSurfaces';
import { emitBattleJuice, playBattleCue } from '@/player/battleJuice';
import { playMonsterSfx } from '@/player/monsterSfx';
import { monsterSpeciesById } from '@/project/monsterCollection';
import type { Project } from '@/project/types';
import { withJosa } from '@/util/josa';
import '@/styles/runtime/emeraldEvolution.css';

export interface EmeraldEvolutionEntry {
  readonly name: string;
  readonly fromSpeciesId: string;
  readonly toSpeciesId: string;
  /** Optional callback invoked when the player cancels evolution mid-flash (B / X / Escape). */
  readonly onCancel?: () => void;
}

export interface EmeraldEvolutionOptions {
  /** Optional callback invoked whenever an evolution entry is cancelled mid-flash. */
  readonly onCancel?: (entry: EmeraldEvolutionEntry) => void;
}

const TYPE_MS = 28;
/** 「로/으로」: 받침이 없거나 ㄹ 받침이면 로. */
function roJosa(word: string): string {
  const code = word.charCodeAt(word.length - 1) - 0xac00;
  if (code < 0 || code > 11171) return '로';
  const final = code % 28;
  return final === 0 || final === 8 ? '로' : '으로';
}
const sleep = (ms: number, signal?: AbortSignal): Promise<void> => new Promise((resolve) => {
  const timer = window.setTimeout(resolve, ms);
  signal?.addEventListener('abort', () => { window.clearTimeout(timer); resolve(); }, { once: true });
});

function frontUrl(project: Project, speciesId: string): string | undefined {
  const resource = monsterSpeciesById(project, speciesId)?.graphic?.monsterResourceId;
  return resource ? resolveAssetResourceUrl(resource, { project }) ?? undefined : undefined;
}

function preload(url: string): Promise<void> {
  return new Promise((resolve) => { const image = new Image(); image.onload = () => resolve(); image.onerror = () => resolve(); image.src = url; });
}

function spawnStarburst(stage: HTMLElement): HTMLElement {
  const burst = document.createElement('div');
  burst.className = 'emerald-evolution-starburst';
  burst.dataset.testid = 'emerald-evolution-starburst';
  burst.setAttribute('aria-hidden', 'true');
  burst.style.cssText = 'position:absolute;left:240px;top:120px;width:0;height:0;pointer-events:none;z-index:1;';
  const rayCount = 12;
  for (let i = 0; i < rayCount; i += 1) {
    const angle = (360 / rayCount) * i;
    const ray = document.createElement('span');
    ray.className = 'emerald-evolution-starburst-ray';
    const thick = i % 2 === 0 ? 16 : 10;
    const len = i % 2 === 0 ? 170 : 135;
    ray.style.cssText = `position:absolute;left:0;top:${-thick / 2}px;width:${len}px;height:${thick}px;`
      + `transform-origin:0 50%;transform:rotate(${angle}deg);`
      + `background:linear-gradient(90deg, rgba(255,252,216,0.95) 0%, rgba(255,224,96,0.75) 45%, transparent 100%);`
      + `clip-path:polygon(0 35%, 100% 0, 100% 100%, 0 65%);`;
    burst.append(ray);
  }
  stage.prepend(burst);
  if (typeof burst.animate === 'function') {
    burst.animate([
      { transform: 'scale(0.15) rotate(0deg)', opacity: 0 },
      { transform: 'scale(1.1) rotate(32deg)', opacity: 1, offset: 0.25 },
      { transform: 'scale(1.25) rotate(90deg)', opacity: 0.85, offset: 0.72 },
      { transform: 'scale(1.4) rotate(135deg)', opacity: 0 },
    ], { duration: 1500, easing: 'ease-out', fill: 'forwards' });
  }
  return burst;
}

/** 3세대 진화 장면(전투 승리 뒤, 필드로 돌아가기 전). 그림이 없는 종이면 장면 없이 지나간다.
 *  ① 「어라? ○○의 모습이…!」 ② 흰 실루엣 점멸(중간에 B / X / Escape 로 취소 가능) ③ 방사형 빛줄기 + 「축하합니다! ○○는 △△로 진화했다!」. */
export async function playEmeraldEvolutions(
  host: HTMLElement,
  project: Project,
  entries: readonly EmeraldEvolutionEntry[],
  signal?: AbortSignal,
  options?: EmeraldEvolutionOptions,
): Promise<void> {
  for (const entry of entries) {
    if (signal?.aborted) return;
    const fromUrl = frontUrl(project, entry.fromSpeciesId);
    const toUrl = frontUrl(project, entry.toSpeciesId);
    if (!fromUrl || !toUrl) continue;
    await Promise.all([preload(fromUrl), preload(toUrl)]);
    await playOne(host, project, entry, fromUrl, toUrl, signal, options);
  }
}

async function playOne(
  host: HTMLElement,
  project: Project,
  entry: EmeraldEvolutionEntry,
  fromUrl: string,
  toUrl: string,
  signal?: AbortSignal,
  options?: EmeraldEvolutionOptions,
): Promise<void> {
  const root = document.createElement('div');
  root.className = 'battle-scene emerald-evolution';
  root.dataset.battleUiStyle = 'pokemon';
  root.dataset.battleSkin = 'pokemon';
  root.dataset.monsterStyle = 'emerald';
  root.dataset.testid = 'emerald-evolution';
  const stage = document.createElement('div');
  stage.className = 'emerald-evolution-stage';
  const sprite = document.createElement('img');
  sprite.className = 'emerald-evolution-sprite';
  sprite.style.zIndex = '2';
  sprite.alt = '';
  sprite.src = fromUrl;
  const cancelHint = document.createElement('span');
  cancelHint.className = 'emerald-evolution-cancel-hint';
  cancelHint.dataset.testid = 'emerald-evolution-cancel-hint';
  cancelHint.textContent = 'B / X / Esc 취소';
  cancelHint.hidden = true;
  stage.append(sprite, cancelHint);
  const box = document.createElement('div');
  box.className = 'emerald-evolution-message';
  const line = document.createElement('div');
  line.className = 'battle-message-line';
  box.append(line);
  root.append(stage, box);
  host.append(root);
  const surface = bindEmeraldBattleSurface(host, root);
  const controller = new AbortController();
  const stop = (): void => controller.abort();
  signal?.addEventListener('abort', stop, { once: true });
  let skip = false;
  let canCancel = false;
  let cancelled = false;
  const onKey = (event: KeyboardEvent): void => {
    if (canCancel && /^(b|B|x|X|Escape|Backspace)$/u.test(event.key)) {
      event.preventDefault();
      event.stopPropagation();
      cancelled = true;
      return;
    }
    if (!/^(z|Z|Enter| |e|E)$/u.test(event.key)) return;
    event.preventDefault();
    event.stopPropagation();
    skip = true;
  };
  const onClick = (): void => { skip = true; };
  window.addEventListener('keydown', onKey, true);
  root.addEventListener('click', onClick);
  const say = async (text: string, hold: number): Promise<void> => {
    skip = false;
    line.replaceChildren();
    const shown = document.createElement('span');
    const rest = document.createElement('span');
    rest.className = 'battle-message-untyped';
    rest.textContent = text;
    line.append(shown, rest);
    for (let i = 1; i <= text.length && !skip && !controller.signal.aborted; i += 1) {
      shown.textContent = text.slice(0, i);
      rest.textContent = text.slice(i);
      await sleep(TYPE_MS, controller.signal);
    }
    shown.textContent = text;
    rest.textContent = '';
    skip = false;
    const end = performance.now() + hold;
    while (performance.now() < end && !skip && !controller.signal.aborted) await sleep(40, controller.signal);
    skip = false;
  };
  try {
    await sleep(250, controller.signal);
    // 몬스터 장르 소리 세트(원본 칩튠 합성): 시작 → 변신 중 → 완료. 세트가 없는 프로젝트는 예전 승리음 그대로.
    const monsterSet = playMonsterSfx(project, 'evolve-before');
    await say(`어라? ${entry.name}의 모습이…!`, 900);
    // 실루엣 점멸: 간격이 점점 줄어든다(420ms → 60ms). 이 구간 동안 B / X / Escape 로 진화 취소 가능.
    if (!(monsterSet && playMonsterSfx(project, 'evolve-during'))) playBattleCue('victory');
    canCancel = true;
    cancelHint.hidden = false;
    const swaps = [420, 360, 300, 250, 200, 160, 130, 100, 80, 70, 60, 60, 60, 60];
    let showNew = false;
    for (const gap of swaps) {
      if (controller.signal.aborted || cancelled) break;
      sprite.dataset.silhouette = 'true';
      await sleep(gap, controller.signal);
      if (controller.signal.aborted || cancelled) break;
      showNew = !showNew;
      sprite.src = showNew ? toUrl : fromUrl;
      sprite.dataset.silhouette = 'false';
      await sleep(gap, controller.signal);
    }
    canCancel = false;
    cancelHint.hidden = true;
    if (cancelled && !controller.signal.aborted) {
      root.dataset.evolutionCancelled = 'true';
      sprite.src = fromUrl;
      sprite.dataset.silhouette = 'false';
      if (!(monsterSet && playMonsterSfx(project, 'ui-cancel'))) playBattleCue('command-cancel');
      entry.onCancel?.();
      options?.onCancel?.(entry);
      await say(`어라? ${entry.name}의 진화가 멈췄다!`, 1400);
      return;
    }
    sprite.src = toUrl;
    sprite.dataset.silhouette = 'true';
    await sleep(180, controller.signal);
    sprite.dataset.silhouette = 'false';
    // 완료 시 방사형 빛줄기 버스트
    spawnStarburst(stage);
    const toName = monsterSpeciesById(project, entry.toSpeciesId)?.name ?? '새로운 모습';
    if (!(monsterSet && playMonsterSfx(project, 'evolve-after'))) emitBattleJuice('victory', root);
    await say(`축하합니다! ${withJosa(entry.name, '은/는')} ${toName}${roJosa(toName)} 진화했다!`, 1800);
  } finally {
    window.removeEventListener('keydown', onKey, true);
    signal?.removeEventListener('abort', stop);
    surface.cleanup();
    root.remove();
  }
}
