import { changeActorClass, effectiveActorClassId, promoteActor, promotionRequirementBlocker, type ClassOverrideSession } from '@/project/sessionClass';
import { nodeRequirementControls, promotionRequirementControls } from './requirementControls';
import { store } from '@/project/store';
import { classGrowthArt, nodeGrowthArt, treeGrowthArt } from '@/assets/growthTreeArt';
import { resolveAssetResourceUrl } from '@/assets/generatedAssetResourceResolver';
import { growthArt } from './art';
import type { GrowthPresetApplication } from '@/project/growth/presets';
import { skillPrerequisiteGraph } from './skillGraph';
import { presetBrowser, newPresetBrowserState, type PresetBrowserState } from './presetBrowser';
import type { Project, ClassPromotionRequirement } from '@/project/types';
import { emptyGrowth, GROWTH_PARAMETERS, GROWTH_PARAMETER_LABELS, type SkillTree, type SkillTreeNode } from '@/project/growth/types';
import { arrangeTree, promotionEdges, wouldCreateCycle } from '@/project/growth/graph';
import { growthIssues } from '@/project/growth/validation';
import { growthPoints, investSkillNode, nodeRank, resetSkillTree, skillNodeBlocker } from '@/project/growth/runtime';
import { genId } from '@/util/id';
import { el } from '@/util/dom';
import { button, checkInput, note, numberInput, section, selectInput, textInput } from './controls';
import { connectPromotion, connectSkillNodes, deleteSkillNode, deleteSkillTree, duplicateSkillTree, skillTreeDeletionBlocker, setSkillNodeRequirements, editGrowth, editNode, editTree, moveClass } from './actions';
import { renderGrowthCanvas, type GraphNode } from './canvas';

type Mode = 'promotion' | 'skill';
export type GrowthNavigationTarget = Mode | 'actors';
interface StudioState { preset: PresetBrowserState; bundle?: GrowthPresetApplication; reveal?: boolean; treeId?: string; selected?: string; connecting?: string; zoom: number; search: string; preview: boolean; previewActor?: string; previewLevel: number; simulation: ClassOverrideSession; message?: string; canvasX?: number; canvasY?: number }
const states = new WeakMap<HTMLElement, Record<Mode, StudioState>>();
export function renderGrowthTreeTab(host: HTMLElement, mode: Mode, onNavigateToSkills?: () => void, onNavigate?: (target: GrowthNavigationTarget) => void): void {
  const simulation: ClassOverrideSession = { variables: {}, switches: {}, inventory: {}, actorVitals: {}, actorLevels: {}, growthProgress: {} };
  const init = (): StudioState => ({ preset: newPresetBrowserState(), zoom: .8, search: '', preview: false, previewLevel: 10, simulation });
  let both = states.get(host);
  if (!both) { both = { promotion: init(), skill: init() }; states.set(host, both); }
  const studioStates = both;
  const state = studioStates[mode];
  const root = el('div', { class: `growth-studio growth-${mode}`, dataset: { testid: `growth-studio-${mode}` } });
  host.append(root);
  let browsing = false;
  const closePresets = (): void => { browsing = false; draw(); root.querySelector<HTMLElement>('[data-testid="growth-presets-open"]')?.focus(); };
  const commit = (label: string, mutate: (p: Project) => void): void => { editGrowth(label, mutate); state.message = undefined; draw(); };
  const message = (text: string): void => { state.message = text; draw(); };
  const navigate = (target: GrowthNavigationTarget): void => {
    if (target !== 'actors') studioStates[target].reveal = true;
    if (target === 'skill' && onNavigateToSkills) onNavigateToSkills();
    else if (onNavigate) onNavigate(target);
    else if (target !== 'actors') { host.replaceChildren(); renderGrowthTreeTab(host, target, onNavigateToSkills, onNavigate); }
    else message('자료집의 주인공 → 기본 → 시작 직업에서 직접 지정하세요.');
  };
  const revealSelection = (): void => {
    const selected = root.querySelector<HTMLElement>('.growth-body .growth-node.is-selected');
    const viewport = root.querySelector<HTMLElement>('.growth-body .growth-viewport');
    if (selected && viewport) {
      viewport.scrollLeft = Math.max(0, parseFloat(selected.style.left) * state.zoom - viewport.clientWidth / 2 + 90 * state.zoom);
      viewport.scrollTop = Math.max(0, parseFloat(selected.style.top) * state.zoom - viewport.clientHeight / 2 + 49 * state.zoom);
      state.canvasX = viewport.scrollLeft; state.canvasY = viewport.scrollTop;
      selected.focus({ preventScroll: true });
    }
  };
  const addedPreset = (result: GrowthPresetApplication): void => {
    browsing = false;
    const tree = store.getCurrent().growth?.skillTrees.find(t => t.id === result.addedTreeIds[0]);
    if (result.addedClassIds.length) studioStates.promotion.selected = result.addedClassIds[0];
    if (tree) { studioStates.skill.treeId = tree.id; studioStates.skill.selected = tree.nodes[0]?.id; }
    for (const target of Object.values(studioStates)) {
      target.search = ''; target.connecting = undefined; target.canvasX = undefined; target.canvasY = undefined;
      if (result.kind === 'bundle') target.bundle = result;
    }
    draw(); revealSelection();
  };
  const mutateTree = (label: string, fn: (t: SkillTree) => void): void => commit(label, p => editTree(p, state.treeId!, fn));
  const mutateNode = (label: string, fn: (n: SkillTreeNode) => void): void => commit(label, p => editNode(p, state.treeId!, state.selected!, fn));
  const selectNode = (id: string): void => {
    if (state.connecting) {
      const p = structuredClone(store.getCurrent());
      const from = state.connecting;
      const tree = p.growth?.skillTrees.find(t => t.id === state.treeId);
      const error = mode === 'promotion' ? connectPromotion(p, from, id) : tree ? connectSkillNodes(tree, from, id, p) : '트리를 선택하세요.';
      if (error) return message(error);
      state.connecting = undefined;
      commit('성장 트리 연결', actual => {
        if (mode === 'promotion') connectPromotion(actual, from, id);
        else editTree(actual, state.treeId!, t => { connectSkillNodes(t, from, id, actual); });
      });
      return;
    }
    state.selected = id; state.message = undefined; draw();
  };
  const draw = (): void => {
    const active = document.activeElement instanceof HTMLElement && root.contains(document.activeElement) ? document.activeElement.dataset.testid : undefined;
    const scroll = root.querySelector<HTMLElement>('.growth-body .growth-viewport');
    const scrollPos = { x: scroll?.scrollLeft ?? state.canvasX ?? 0, y: scroll?.scrollTop ?? state.canvasY ?? 0 };
    const inspectorScroll = root.querySelector<HTMLElement>('.growth-inspector')?.scrollTop ?? 0;
    const p = store.getCurrent(), g = p.growth ?? emptyGrowth();
    if (!g.skillTrees.some(t => t.id === state.treeId)) state.treeId = g.skillTrees[0]?.id;
    const tree = g.skillTrees.find(t => t.id === state.treeId);
    const ids = mode === 'promotion' ? p.database.classes.map(c => c.id) : tree?.nodes.map(n => n.id) ?? [];
    if (!ids.includes(state.selected ?? '')) state.selected = ids[0];
    const dependency = tree ? skillPrerequisiteGraph(p, tree) : { edges: [], portals: [] };
    const edges = mode === 'promotion' ? promotionEdges(p) : dependency.edges;
    const auto = arrangeTree(ids, edges.filter(e => ids.includes(e.from)));
    const portalOffset = mode === 'skill' && dependency.portals.length ? 248 : 0;
    const nodes: GraphNode[] = mode === 'promotion' ? p.database.classes.map(c => ({
      id: c.id, name: c.name, iconUrl: resolveAssetResourceUrl(classGrowthArt(p, c), { project: p }) ?? undefined, subtitle: `${c.learnedSkills.length} 스킬 · 승급 경로 ${c.promotions?.length ?? 0}개`, badge: c.name.slice(0, 1),
      ...(g.classPositions[c.id] ?? auto[c.id]!), invalid: edges.some(e => e.to === c.id && wouldCreateCycle(edges.filter(x => x !== e), e.from, e.to)),
    })) : (tree?.nodes ?? []).map(n => {
      const skill = n.effect.kind === 'skill' ? p.database.skills.find(s => s.id === (n.effect as { skillId: string }).skillId) : undefined;
      const effectText = n.effect.kind === 'skill' ? `스킬 · ${skill?.name ?? '미지정'}` : `${GROWTH_PARAMETER_LABELS[n.effect.parameter]} +${n.effect.amount}/등급`;
      const rankText = n.maxRank > 1 ? ` · 최대 ${n.maxRank}등급` : '';
      return { ...n, x: n.x + portalOffset, iconUrl: resolveAssetResourceUrl(nodeGrowthArt(p, n), { project: p }) ?? undefined, badge: n.effect.kind === 'parameter' ? '+' : '✧', subtitle: state.preview ? `${nodeRank(state.simulation, state.previewActor ?? '', tree!.id, n.id)} / ${n.maxRank} 습득 · 비용 ${n.cost}P` : `${effectText} · 비용 ${n.cost}P · Lv.${n.level}${rankText}`,
        invalid: n.effect.kind === 'skill' && !skill,
      };
    });
    if (mode === 'skill') for (const [index, portal] of dependency.portals.entries()) {
      const n = portal.tree.nodes.find(n => n.id === portal.requirement.nodeId)!;
      nodes.push({ id: portal.id, name: portal.tree.name, x: 56, y: 60 + index * 152, badge: '+', external: true,
        iconUrl: resolveAssetResourceUrl(nodeGrowthArt(p, n), { project: p }) ?? undefined,
        subtitle: `${n.name} · ${portal.requirement.rank}등급 · 열기` });
    }
    const title = mode === 'promotion' ? '직업 승급 트리' : '스킬 트리';
    const header = el('header', { class: 'growth-header', children: [
      el('div', { class: 'growth-heading', children: [el('span', { class: 'growth-eyebrow', text: mode === 'promotion' ? '직업의 다음 장' : '가능성을 연결하다' }), el('h2', { text: title }), note(mode === 'promotion' ? '직업을 연결하고, 새로운 길이 열리는 조건을 설계하세요.' : '스킬과 패시브를 엮어 캐릭터마다 다른 성장의 길을 만드세요.')] }),
      el('div', { class: 'growth-metrics', children: [metric(mode === 'promotion' ? '직업' : '노드', nodes.length), metric('연결', edges.length), metric(mode === 'promotion' ? '연결된 스킬 트리' : '스킬 트리', g.skillTrees.length)] }),
    ] });
    const openPresets = button('프리셋', 'growth-presets-open', () => {
      browsing = true; state.connecting = undefined; draw();
      root.querySelector<HTMLElement>('.growth-preset-card')?.focus();
    }, true);
    openPresets.disabled = state.preview;
    header.append(openPresets);
    const bundle = state.bundle;
    if (bundle && p.database.classes.some(c => c.id === bundle.addedClassIds[0]) && g.skillTrees.some(t => t.id === bundle.addedTreeIds[0])) {
      const route = (target: Mode): void => {
        const targetState = studioStates[target];
        targetState.bundle = bundle; targetState.search = ''; targetState.connecting = undefined;
        if (target === 'promotion') targetState.selected = bundle.addedClassIds[0];
        else if (!bundle.addedTreeIds.includes(targetState.treeId ?? '')) {
          targetState.treeId = bundle.addedTreeIds[0];
          targetState.selected = g.skillTrees.find(t => t.id === targetState.treeId)?.nodes[0]?.id;
        }
        navigate(target);
      };
      header.append(el('div', { class: 'growth-bundle-navigation', children: [
        note(`추가된 묶음 · 시작 직업: ${p.database.classes.find(c => c.id === bundle.addedClassIds[0])!.name}`),
        button(mode === 'promotion' ? '이 묶음의 스킬 트리' : '이 묶음의 승급 계보', mode === 'promotion' ? 'growth-bundle-skills' : 'growth-bundle-promotion', () => route(mode === 'promotion' ? 'skill' : 'promotion')),
        button('주인공 시작 직업 지정', 'growth-bundle-assign-actor', () => navigate('actors')),
      ] }));
    }
    // 예시(프리셋) 띠는 **아직 아무것도 없을 때만** 깐다. 트리가 있는데도 화면 아래 3분의 1을
    // 「미적용」 노드가 차지하면 이미 적용된 것처럼 읽혔다(2026-09-23 파티 UX 검토). 채워진
    // 뒤에는 머리의 「프리셋」 버튼이 같은 브라우저를 연다.
    const empty = mode === 'promotion' ? edges.length === 0 : g.skillTrees.length === 0;
    root.classList.toggle('has-preset-preview', !browsing && empty);
    root.style.gridTemplateRows = !browsing && empty ? 'auto minmax(0, 1fr) 204px' : '';
    if (browsing) {
      root.replaceChildren(header, presetBrowser(mode, closePresets, addedPreset, { state: state.preset }));
      return;
    }
    const tools: HTMLElement[] = [];
    if (mode === 'skill') {
      tools.push(button('스킬 추가', 'growth-add-skill', () => addNode('skill'), true), button('패시브 추가', 'growth-add-parameter', () => addNode('parameter')));
      for (const tool of tools.slice(0, 2)) (tool as HTMLButtonElement).disabled = !tree || state.preview;
    }
    tools.push(button(state.preview ? '편집으로 돌아가기' : '성장 미리보기', 'growth-preview-toggle', () => { state.preview = !state.preview; state.connecting = undefined; draw(); }));
    const connect = button(state.connecting ? '연결 취소' : mode === 'promotion' ? '승급 연결' : '선행 노드 연결', 'growth-connect', () => { state.connecting = state.connecting ? undefined : state.selected; draw(); });
    connect.disabled = !state.selected || state.preview; tools.push(connect);
    const toolbar = el('div', { class: 'growth-toolbar', children: [el('span', { class: 'growth-toolbar-title', text: mode === 'promotion' ? '직업 계보' : tree?.name ?? '새 트리를 만들어 시작하세요' }), ...tools] });
    const needsTreeFirst = mode === 'skill' && !tree;
    const canvas = renderGrowthCanvas({ nodes, edges, selected: state.selected, connecting: state.connecting, zoom: state.zoom, readOnly: state.preview, coordinateOffsetX: portalOffset,
      ...(needsTreeFirst ? {
        emptyTitle: '아직 스킬 트리가 없습니다',
        emptyBody: '왼쪽의 「+ 새 트리」를 먼저 눌러 트리를 만들거나, 아래·상단의 「프리셋」에서 예시를 추가해 시작하세요.',
      } : {}),
      onSelect: id => {
        const portal = mode === 'skill' ? dependency.portals.find(p => p.id === id) : undefined;
        if (portal) { state.treeId = portal.tree.id; state.selected = portal.requirement.nodeId; state.connecting = undefined; state.canvasX = 0; state.canvasY = 0; draw(); revealSelection(); }
        else selectNode(id);
      }, onZoom: z => { state.zoom = z; draw(); },
      onMove: (id, pos) => { if (!state.preview) commit('성장 노드 이동', actual => { if (mode === 'promotion') moveClass(actual, id, pos); else editNode(actual, state.treeId!, id, n => Object.assign(n, { ...pos, x: Math.max(0, pos.x - portalOffset) })); }); },
      onArrange: () => { if (!state.preview) commit('성장 트리 자동 배치', actual => { if (mode === 'promotion') { actual.growth ??= emptyGrowth(); actual.growth.classPositions = auto; } else editTree(actual, state.treeId!, t => t.nodes.forEach(n => Object.assign(n, auto[n.id]))); }); },
    });
    const inspector = el('aside', { class: 'growth-inspector', attrs: { 'aria-label': '선택 항목 설정' }, children: state.preview ? previewInspector(p, tree) : mode === 'promotion' ? promotionInspector(p) : skillInspector(p, tree) });
    const issues = growthIssues(p);
    root.replaceChildren(header, el('div', { class: 'growth-body', children: [catalog(p, tree), el('main', { class: 'growth-workspace', children: [toolbar, canvas,
      el('div', { class: `growth-status${state.message || issues.length ? ' has-issue' : ''}`, attrs: { role: 'status' }, dataset: { testid: 'growth-status' }, text: state.message ?? (state.connecting ? '도착 노드를 선택하세요. 선행 조건으로 연결됩니다.' : issues[0] ?? '드래그로 배치 · Ctrl+휠 확대') }),
    ] }), inspector] }), ...(empty ? [presetBrowser(mode, closePresets, addedPreset, { compact: true, state: state.preset, disabled: state.preview })] : []));
    const nextScroll = root.querySelector<HTMLElement>('.growth-body .growth-viewport'); if (nextScroll) { nextScroll.scrollLeft = scrollPos.x; nextScroll.scrollTop = scrollPos.y; }
    nextScroll?.addEventListener('scroll', () => { state.canvasX = nextScroll.scrollLeft; state.canvasY = nextScroll.scrollTop; });
    const presetScroll = root.querySelector<HTMLElement>('[data-testid="growth-preset-viewport"]');
    if (presetScroll) { presetScroll.scrollLeft = state.preset.x ?? 0; presetScroll.scrollTop = state.preset.y ?? 0; }
    const nextInspector = root.querySelector<HTMLElement>('.growth-inspector'); if (nextInspector) nextInspector.scrollTop = inspectorScroll;
    if (state.preview) root.querySelectorAll<HTMLInputElement | HTMLButtonElement | HTMLSelectElement>('.growth-catalog input, .growth-catalog select, [data-testid="growth-add-tree"]').forEach(control => { control.disabled = true; });
    if (active) Array.from(root.querySelectorAll<HTMLElement>('[data-testid]')).find(e => e.dataset.testid === active)?.focus({ preventScroll: true });
    if (state.reveal) { state.reveal = false; revealSelection(); }
  };
  const addTree = (): void => {
    const id = genId('skill-tree'); state.treeId = id; state.selected = undefined; state.preview = false;
    commit('스킬 트리 추가', p => { p.growth ??= emptyGrowth(); p.growth.skillTrees.push({ id, name: '새 스킬 트리', description: '', classIds: [], inheritOnPromotion: true, allowReset: true, nodes: [] }); });
  };
  const addNode = (kind: 'skill' | 'parameter'): void => {
    const p = store.getCurrent(), tree = p.growth?.skillTrees.find(t => t.id === state.treeId);
    if (!tree) return;
    const skill = p.database.skills[0];
    if (kind === 'skill' && !skill) return message('데이터베이스에서 스킬을 먼저 추가하세요.');
    const id = genId('node'); state.selected = id;
    mutateTree('성장 노드 추가', t => t.nodes.push({ id, name: kind === 'skill' ? skill!.name : '공격력 강화', description: '', cost: 1, maxRank: kind === 'skill' ? 1 : 3, level: 1, prerequisites: [], x: 56 + Math.floor(t.nodes.length / 3) * 248, y: 60 + (t.nodes.length % 3) * 152,
      effect: kind === 'skill' ? { kind, skillId: skill!.id } : { kind, parameter: 'attack', amount: 5 },
    }));
  };
  const catalog = (p: Project, tree?: SkillTree): HTMLElement => {
    const records = mode === 'promotion' ? p.database.classes : p.growth?.skillTrees ?? [];
    const items = records.filter(r => r.name.toLowerCase().includes(state.search.toLowerCase()));
    return el('aside', { class: 'growth-catalog', attrs: { 'aria-label': mode === 'promotion' ? '직업 목록' : '스킬 트리 목록' }, children: [
      el('div', { class: 'growth-catalog-heading', children: [el('h3', { text: mode === 'promotion' ? '직업 목록' : '스킬 트리 목록' }), el('span', { text: String(records.length) })] }),
      textInput('검색', 'growth-search', state.search, v => { state.search = v; draw(); }),
      ...(mode === 'skill' ? [button('+ 새 트리', 'growth-add-tree', addTree, true)] : []),
      el('div', { class: 'growth-catalog-list', children: items.map(r => {
        const b = button('', `growth-list-${r.id}`, () => { if (mode === 'promotion') selectNode(r.id); else { state.treeId = r.id; state.selected = undefined; state.connecting = undefined; draw(); } });
        b.className = `growth-catalog-item${r.id === (mode === 'promotion' ? state.selected : tree?.id) ? ' is-active' : ''}`;
        b.append(growthArt(resolveAssetResourceUrl('nodes' in r ? treeGrowthArt(p, r) : classGrowthArt(p, r), { project: p }), r.name.slice(0, 1), 'growth-catalog-art'), el('span', { children: [el('strong', { text: r.name }), el('small', { text: 'nodes' in r ? `${r.nodes.length} 노드 · ${r.classIds.length ? `${r.classIds.length} 직업` : '공용'}` : '직업 계보 보기' })] }));
        return b;
      }) }),
      ...(mode === 'skill' ? [section('포인트 규칙', [numberInput('시작 포인트', 'growth-initial-points', p.growth?.initialPoints ?? 0, v => commit('시작 성장 포인트 변경', actual => { actual.growth ??= emptyGrowth(); actual.growth.initialPoints = v; })), numberInput('레벨당 포인트', 'growth-level-points', p.growth?.pointsPerLevel ?? 1, v => commit('레벨 성장 포인트 변경', actual => { actual.growth ??= emptyGrowth(); actual.growth.pointsPerLevel = v; }), 0, 1000), selectInput('이벤트 보너스 변수', 'growth-bonus-variable', p.growth?.bonusVariableId ?? '', [{ id: '', name: '사용 안 함' }, ...p.variables], v => commit('성장 보너스 변수 연결', actual => { actual.growth ??= emptyGrowth(); actual.growth.bonusVariableId = v || undefined; })), note('변수 값만큼 각 주인공에게 추가 포인트가 주어집니다.')])] : [note('현재 직업 데이터에서 가져온 계보입니다. 승급 조건은 기존 이벤트에도 바로 적용됩니다.')]),
    ] });
  };
  const promotionInspector = (p: Project): HTMLElement[] => {
    const c = p.database.classes.find(c => c.id === state.selected);
    if (!c) return [note('데이터베이스에서 직업을 추가하세요.')];
    const outgoing = c.promotions ?? [];
    return [inspectorTitle('선택한 직업', c.name, classGrowthArt(p, c)), section('이 직업의 스킬 트리', [
      ...((p.growth?.skillTrees ?? []).filter(t => t.classIds.includes(c.id) || !t.classIds.length).map(t => button(`${t.name} · ${t.inheritOnPromotion ? '승급 계승' : '현재 직업'} · 열기`, `growth-open-tree-${t.id}`, () => {
        const skillState = states.get(host)?.skill;
        if (skillState) { skillState.treeId = t.id; skillState.selected = t.nodes[0]?.id; }
        navigate('skill');
      }))),
      ...(!p.growth?.skillTrees.length ? [note('스킬 트리 탭에서 성장 트리를 만들고 직업을 연결하세요.')] : []),
    ]), section('승급 경로', [
      ...(!outgoing.length ? [note('상단의 연결 버튼을 누르고 도착 직업을 선택하세요.')] : []),
      ...outgoing.map(path => {
        const target = p.database.classes.find(t => t.id === path.toClassId);
        const save = (patch: Partial<ClassPromotionRequirement>): void => commit('직업 승급 조건 변경', actual => {
          const record = actual.database.classes.find(t => t.id === c.id)?.promotions?.find(t => t.toClassId === path.toClassId);
          if (record) record.requires = { ...record.requires, ...patch };
        });
        return section(`→ ${target?.name ?? path.toClassId}`, [
          numberInput('필요 레벨', `growth-promotion-level-${path.toClassId}`, path.requires.level ?? 1, level => save({ level }), 1, 99),
          selectInput('필요 아이템 · 1개 소비', `growth-promotion-item-${path.toClassId}`, path.requires.itemId ?? '', [{ id: '', name: '없음' }, ...p.database.items], itemId => save({ itemId: itemId || undefined })),
          selectInput('필요 스위치 · 켜짐', `growth-promotion-switch-${path.toClassId}`, path.requires.switchId ?? '', [{ id: '', name: '없음' }, ...p.switches], switchId => save({ switchId: switchId || undefined })),
          selectInput('조건 변수', `growth-promotion-variable-${path.toClassId}`, path.requires.variableId ?? '', [{ id: '', name: '없음' }, ...p.variables], variableId => save({ variableId: variableId || undefined })),
          ...(path.requires.variableId ? [numberInput('변수 최솟값', `growth-promotion-value-${path.toClassId}`, path.requires.atLeast ?? 1, atLeast => save({ atLeast }))] : []),
          ...promotionRequirementControls(p, `growth-promotion-${path.toClassId}`, path.requires, save),
          button('연결 삭제', `growth-promotion-remove-${path.toClassId}`, () => commit('직업 승급 연결 삭제', actual => { const source = actual.database.classes.find(t => t.id === c.id); if (source) source.promotions = source.promotions?.filter(t => t.toClassId !== path.toClassId); })),
        ]);
      }),
    ])];
  };
  const skillInspector = (p: Project, tree?: SkillTree): HTMLElement[] => {
    if (!tree) return [inspectorTitle('시작하기', '나만의 성장 설계'), note('새 트리를 만들면 공용 성장 트리로 시작합니다. 직업을 지정하면 해당 직업에서만 활성화됩니다.'), button('+ 새 트리', 'growth-empty-add-tree', addTree, true)];
    const node = tree.nodes.find(n => n.id === state.selected);
    const linkedClasses = tree.classIds.map(id => p.database.classes.find(c => c.id === id)).filter(c => c !== undefined);
    const links = section('연결된 직업과 선행 트리', [
      ...linkedClasses.map(c => button(`${c.name} · 승급 계보`, `growth-open-class-${c.id}`, () => { studioStates.promotion.selected = c.id; navigate('promotion'); })),
      ...skillPrerequisiteGraph(p, tree).portals.map(portal => button(`${portal.tree.name} / ${portal.tree.nodes.find(n => n.id === portal.requirement.nodeId)!.name} ${portal.requirement.rank}등급 · 열기`, `growth-open-required-${portal.id}`, () => { state.treeId = portal.tree.id; state.selected = portal.requirement.nodeId; draw(); revealSelection(); })),
    ]);
    const result = [links, inspectorTitle('트리 설정', tree.name, treeGrowthArt(p, tree)), section('기본 정보', [
      textInput('트리 이름', 'growth-tree-name', tree.name, name => mutateTree('스킬 트리 이름 변경', t => { t.name = name.trim() || '새 스킬 트리'; })),
      textInput('설명', 'growth-tree-description', tree.description, description => mutateTree('스킬 트리 설명 변경', t => { t.description = description; }), true),
      checkInput('실제 승급 경로에서 계승', 'growth-tree-inherit', tree.inheritOnPromotion === true, v => mutateTree('스킬 트리 승급 계승 설정', t => { t.inheritOnPromotion = v; })),
      note('계승을 끄면 현재 직업에서만 활성화됩니다. 공용 트리는 항상 활성화됩니다.'),
      checkInput('포인트 초기화 허용', 'growth-tree-reset', tree.allowReset, v => mutateTree('스킬 초기화 설정', t => { t.allowReset = v; })),
      note('직업을 선택하지 않으면 모든 직업에서 사용하는 공용 트리입니다.'),
      ...p.database.classes.map(c => checkInput(c.name, `growth-tree-class-${c.id}`, tree.classIds.includes(c.id), checked => mutateTree('스킬 트리 직업 연결', t => { t.classIds = checked ? [...new Set([...t.classIds, c.id])] : t.classIds.filter(id => id !== c.id); }))),
    ])];
    if (node) result.unshift(inspectorTitle('선택한 노드', node.name, nodeGrowthArt(p, node)), section('노드 설정', [
      textInput('노드 이름', 'growth-node-name', node.name, name => mutateNode('성장 노드 이름 변경', n => { n.name = name.trim() || '새 노드'; })),
      textInput('노드 설명', 'growth-node-description', node.description, description => mutateNode('성장 노드 설명 변경', n => { n.description = description; }), true),
      ...(node.effect.kind === 'skill' ? [selectInput('습득할 스킬', 'growth-node-skill', node.effect.skillId, p.database.skills, skillId => mutateNode('성장 스킬 연결', n => { n.effect = { kind: 'skill', skillId }; }))] : [
        selectInput('강화할 능력치', 'growth-node-parameter', node.effect.parameter, GROWTH_PARAMETERS.map(id => ({ id, name: GROWTH_PARAMETER_LABELS[id] })), parameter => mutateNode('성장 능력치 변경', n => { if (n.effect.kind === 'parameter') n.effect.parameter = parameter as typeof n.effect.parameter; })),
        numberInput('등급당 증가량', 'growth-node-amount', node.effect.amount, amount => mutateNode('성장 능력치 증가량 변경', n => { if (n.effect.kind === 'parameter') n.effect.amount = amount; }), 1),
        numberInput('최대 등급', 'growth-node-max-rank', node.maxRank, maxRank => mutateNode('성장 최대 등급 변경', n => { n.maxRank = maxRank; }), 1, 99),
      ]),
      numberInput('등급당 포인트', 'growth-node-cost', node.cost, cost => mutateNode('성장 노드 비용 변경', n => { n.cost = cost; }), 1),
      numberInput('필요 레벨', 'growth-node-level', node.level, level => mutateNode('성장 노드 레벨 변경', n => { n.level = level; }), 1, 99),
      ...node.prerequisites.map(id => button(`선행: ${tree.nodes.find(n => n.id === id)?.name ?? id} ×`, `growth-prerequisite-${id}`, () => mutateNode('선행 노드 연결 삭제', n => { n.prerequisites = n.prerequisites.filter(p => p !== id); }))),
      note('로컬 선행 노드는 모두 1등급 이상, 아래 조건도 모두 만족해야 열립니다.'),
      ...nodeRequirementControls(p, 'growth-required', node.requiredNodes ?? [], requirements => {
        const error = setSkillNodeRequirements(structuredClone(p), tree.id, node.id, requirements);
        if (error) return message(error);
        commit('선행 트리·노드 조건 변경', actual => { setSkillNodeRequirements(actual, tree.id, node.id, requirements); });
      }, {treeId:tree.id,nodeId:node.id}),
      button('노드 삭제', 'growth-delete-node', () => {
        const error = skillTreeDeletionBlocker(p, tree.id, node.id);
        if (error) return message(error);
        state.selected = undefined;
        commit('성장 노드 삭제', actual => editTree(actual, tree.id, t => { deleteSkillNode(t, node.id, actual); }));
      }),
    ]));
    result.push(section('트리 관리', [button('트리 복제', 'growth-duplicate-tree', () => { const copy = duplicateSkillTree(tree, genId('skill-tree')); state.treeId = copy.id; commit('스킬 트리 복제', actual => actual.growth!.skillTrees.push(copy)); }), button('트리 삭제', 'growth-delete-tree', () => {
      const targetId = tree.id;
      const error = skillTreeDeletionBlocker(p, targetId);
      if (error) return message(error);
      const confirm = el('div', { class: 'growth-inline-confirm', attrs: { role: 'alert' }, children: [note(`“${tree.name}”과 노드 ${tree.nodes.length}개를 삭제합니다.`), button('삭제 확인', 'growth-confirm-delete-tree', () => { state.selected = undefined; commit('스킬 트리 삭제', actual => { deleteSkillTree(actual, targetId); }); }), button('취소', 'growth-cancel-delete-tree', draw)] });
      root.querySelector('.growth-inspector')?.append(confirm); confirm.scrollIntoView({ block: 'nearest' });
    })]));
    return result;
  };
  const previewInspector = (p: Project, tree?: SkillTree): HTMLElement[] => {
    state.previewActor ??= p.database.actors[0]?.id;
    const actorId = state.previewActor ?? '';
    state.simulation.actorLevels = { [actorId]: state.previewLevel };
    const points = growthPoints(p, state.simulation, actorId), node = mode === 'skill' ? tree?.nodes.find(n => n.id === state.selected) : undefined;
    const children = [inspectorTitle('성장 미리보기', `${points.available} 포인트`), note('저작 데이터와 실제 게임 진행에는 영향을 주지 않습니다.'),
      selectInput('주인공', 'growth-preview-actor', actorId, p.database.actors, id => { state.previewActor = id; draw(); }),
      numberInput('미리보기 레벨', 'growth-preview-level', state.previewLevel, level => { state.previewLevel = level; draw(); }, 1, 99),
      selectInput('임의 전직 · 승급 경로 초기화', 'growth-preview-class', effectiveActorClassId(p, state.simulation, actorId) ?? '', p.database.classes, id => { changeActorClass(state.simulation, p, actorId, id); draw(); }),
      note(`획득 ${points.earned} P · 사용 ${points.spent} P`),
    ];
    const klass = p.database.classes.find(c => c.id === effectiveActorClassId(p, state.simulation, actorId));
    for (const path of klass?.promotions ?? []) {
      const blocker = promotionRequirementBlocker(state.simulation, actorId, path.requires, p);
      const promote = button(`승급: ${p.database.classes.find(c => c.id === path.toClassId)?.name ?? path.toClassId}`, `growth-preview-promote-${path.toClassId}`, () => {
        const result = promoteActor(state.simulation, p, actorId, path.toClassId);
        message(result.ok ? '승급했습니다.' : result.reason);
      });
      promote.disabled = Boolean(blocker);
      children.push(section('실제 승급 시뮬레이션', [note(blocker ?? '조건을 만족합니다. 기존 직업의 계승 트리를 유지합니다.'), promote]));
    }
    if (node && tree) {
      const blocked = skillNodeBlocker(p, state.simulation, actorId, tree, node);
      const learn = button(`습득 · ${node.cost} P`, 'growth-preview-learn', () => { const error = investSkillNode(p, state.simulation, actorId, tree.id, node.id); message(error ?? `${node.name} 습득!`); }, true);
      learn.disabled = Boolean(blocked);
      children.push(section(node.name, [note(`${nodeRank(state.simulation, actorId, tree.id, node.id)} / ${node.maxRank} 등급`), note(blocked ?? '지금 습득할 수 있습니다.'), learn]));
    }
    if (tree && mode === 'skill') children.push(button('이 트리 투자 초기화', 'growth-preview-reset', () => message(resetSkillTree(p, state.simulation, actorId, tree.id) ?? '포인트를 환급했습니다.')));
    return children;
  };
  root.addEventListener('keydown', event => { if (browsing && event.key === 'Escape') { event.preventDefault(); event.stopPropagation(); closePresets(); } });
  draw();
}
function metric(label: string, value: number): HTMLElement { return el('div', { class: 'growth-metric', children: [el('strong', { class: 'growth-metric-value', text: String(value) }), el('span', { text: label })] }); }
function inspectorTitle(label: string, name: string, resourceId?: string): HTMLElement { return el('div', { class: 'growth-inspector-title', children: [...(resourceId ? [growthArt(resolveAssetResourceUrl(resourceId), name.slice(0, 1), 'growth-inspector-art')] : []), el('small', { text: label }), el('h3', { text: name })] }); }
