import { defineHarness } from '../_core/manifest';

export const VIDEO_VQA_HARNESS = defineHarness({
  id: 'video-vqa',
  title: '10초 분할 MP4 직접 시청 게임플레이 VQA',
  summary: '패키지 플레이어에서 실제 플레이를 Chromium으로 녹화해 10초 단위 MP4 클립과 SHA-256 매니페스트를 만들고, 멀티모달 에이전트가 모든 MP4 클립을 직접 시청해 해시 결박 채점표와 HTML 리포트를 남긴다.',
  scope: {},
  triggers: [
    '완성·수정된 게임의 실제 플레이를 10초 단위 동영상(MP4)으로 녹화해 직접 시청하며 적대적 QA·VQA 채점을 수행할 때',
    '여러 게임 라운드(JRPG·연애·공포 등)의 Before/After 동영상 VQA 점수와 시각 리포트를 비교할 때',
  ],
  seed: 'harness-data/video-vqa/seed.json',
  doc: 'openwiki/harnesses/video-vqa.md',
  stages: [
    { id: 'list', title: '규격·채점 기준 조회', summary: '시드 규격(10초 분할 MP4 직접 시청 계약)과 100점 4축 채점 기준을 출력한다.' },
    { id: 'record', title: '10초 MP4 녹화·분할', summary: 'Chromium으로 타이틀→오프닝→맵1→대화→맵2→ESC 메뉴→전투를 녹화하고 10초 MP4 클립과 SHA-256 매니페스트를 생성한다.' },
    { id: 'verdict', title: 'MP4 해시 결박 판정 저장', summary: '모든 10초 MP4 클립을 직접 시청(watchedMode: "direct-mp4")하고 클립별 SHA-256·타임스탬프 소견을 포함한 verdict.json을 검증·저장한다.' },
    { id: 'status', title: '라운드 진행·채점 현황', summary: '라운드 폴더의 게임별 MP4 클립 수, 직접 시청 판정 여부, 점수, 블로커를 표로 출력한다.' },
    { id: 'report', title: '이미지 리치 HTML 리포트', summary: '라운드 결과(또는 Before→After 비교)를 html_render용 자체완결 HTML 카드로 굽는다.' },
  ],
  entrypoints: { cli: true, editorUi: false, assistantTool: false },
});
