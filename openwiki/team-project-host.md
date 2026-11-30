> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# 팀 프로젝트 호스트 (2026-09-18)

## 사람 팀 협업은 접었다 — 저장 호스트는 그대로 (2026-10-21)

**여러 사람이 여러 컴퓨터에서 한 프로젝트를 같이 편집하는 「팀 협업」은 아직 지원하지 않는다(@deprecated).**
코드는 지우지 않고 스위치 하나 뒤에 숨겼다: `electron/shared/teamCollab.ts` 의 `TEAM_COLLAB_ENABLED = false`.
되살릴 때는 이 값만 `true` 로 바꾼다. 아래 이 문서의 「팀 협업 시작」·「팀에 참여」·초대·권한 절은 그 스위치를 켰을 때의 기록이다.

| 구분 | 무엇 | 지금 |
|---|---|---|
| 숨김 | 파일 메뉴 「팀 협업 시작 / 관리」·「팀에 참여…」·「팀 호스트 중지」(`electron/main/main.ts`) | 메뉴에 없음 |
| 숨김 | 시작 화면 위 막대 「팀에 참여」, 참여 칸·「최근 참여한 팀」(`src/start/startScreen.ts`, `#join` 은 홈으로) | 단추 없음 |
| 숨김 | 편집기 팀 연결 막대(`.oprn-team-session-bar`, 팀 이름·팀원 이름·「팀 관리 ↗」, `src/editor/teamSession.ts`) | 호스트 연결이 끊겼을 때만 「호스트 연결 끊김 · 편집은 계속됩니다. 다시 연결되면 자동 저장합니다」로 뜬다(막지 않는 안내) |
| 숨김 | 호스트 페이지 `/__oprn/team` 의 팀원 초대·팀 이름 바꾸기(`electron/serve/teamPage.ts`), 로그인 페이지의 「팀에 참여하기」 문구 | 초대 칸 숨김, 로그인은 「호스트에 접속하기」 |
| 막힘 | IPC `oprn:start.joinTeam`·`oprn:start.recentTeams` | 「팀 협업은 아직 지원하지 않습니다」·빈 목록 |
| @deprecated 표시만 | `teamWindow.ts`, `normalizeTeamUrl`, `listRecentTeams`·`rememberRecentTeam`, `JoinTeamResult`·`RecentTeamEntry`, 채널 `teamInvite`·`teamRevoke`·`teamRename`, `teamAccess.ts` 역할, `teamReadOnlyUi.ts`, QA `scripts/qa/electronTeamJoin*.mjs`·`team-*-shots.mjs` | 동작 그대로(스위치를 켜면 바로 쓴다) |
| 유지 | 저장 호스트: Electron IPC·`npm run host`/`npm start` HTTP 의 `project.sqlite` + `assets/`, 공통 서비스 `createStoreHandlers` | 그대로 |
| 유지 | 리비전 폴링·`refreshFromHost`, 3-way 저장 병합 `core/teamMerge.ts`, 접속 코드(소유자 로그인)·백업 | 그대로 |
| 꺼짐 | 맵 lease(`mapEditLocks.ts` `checkoutMapForEditing`·`canEditMap`, 호스트 `oprn:team.lock`, 저장 때 임대 충돌 검사) | 임대를 잡지 않고 편집·저장을 막지 않는다. 동시 저장은 기준 sha·3-way 병합이 맡는다 |
| 꺼짐 | 역할 게이트 `canWriteTeamProject`(store·도구·자료집·스토어 넣기), 호스트의 「보기 전용」 쓰기 거절 | 언제나 쓸 수 있다. 호스트는 옛 viewer 를 editor 로 본다(`sessions.ts` `member`) |
| 유지(범위 밖) | AI 조수 팀(팀장·팀원 에이전트, `/team`, teamBoardState, 맵 묶음 병합), 전투 파티, 팀·학교 스토어 주소 | 그대로 |

예전에 팀 모드로 열었던 프로젝트도 평소처럼 열린다. 1인 팀의 owner 는 지금도 owner 라 아무것도 막히지 않는다.
**팀 관련 무엇도 편집을 막지 않는다(2026-10-21, 사용자 신고).** 예전엔 호스트가 재시작되거나 연결이 끊기면 역할 읽기가 실패해
`role=null` → `canWriteTeamProject()` 가 false → store 의 모든 쓰기가 조용히 거절됐고, 맵은 임대를 못 잡아 「호스트 연결을 확인하세요」·
「편집 권한을 확인하고 있습니다」로 칠하기가 막혔다. 남은 다른 탭의 90초 임대도 「호스트님이 편집 중입니다」로 막았다.
스위치가 꺼져 있으면 `canWriteTeamProject`·`canEditMap` 은 언제나 true, 맵 임대는 잡지 않고, 호스트도 임대 충돌·보기 전용 거절을 하지 않는다.
연결이 끊긴 동안의 편집은 메모리에 남고 자동 저장 재시도(10s→120s 백오프)가 다시 연결되면 저장한다.
맵 하나에 조수 한 명 규칙(맵별 AI 대기열)은 이것과 별개라 그대로다. 잠든 팀 코드의 테스트는 `vi.mock` 으로 스위치를 켜고 검사한다.

## 소유와 실행 위치

`export-player/` 아래 SDK 파일은 HTML도 디스크 바이트 그대로 제공한다(2026-10-03).
플레이어 매니페스트가 HTML의 SHA-256도 확인하므로 편집기 브리지나 nonce를 주입하면
실제 ZIP 내보내기가 `bundle-integrity-mismatch`로 실패한다. 편집기 HTML의 브리지 계약은 유지한다.

팀은 소유·권한 단위, 프로젝트는 게임 문서, 호스트는 정본을 쓰는 프로세스다.
1인도 자동 생성된 팀의 owner다. 호스트는 기본 프로젝트와 그 아래 `.oprn-projects/<uuid>`에 만든 추가 프로젝트를 연다.
추가 프로젝트는 기본 프로젝트의 팀 권한을 공유한다. 프로젝트 목록 대시보드/계정 서버는 아직 없다.
SQLite 파일 위치와 브라우저 UI 위치는 독립적이다. 원격 접속자는 DB 파일을 직접 열지 않는다.

- 공통 서비스: `electron/main/dispatch.ts`의 `createStoreHandlers`. IPC와 HTTP가 같은
  검증·권한·잠금·저장 처리를 호출한다. 같은 session registry에서는 작업 큐도 공유한다.
- Electron: renderer → preload IPC → 공통 서비스 → SQLite.
- 브라우저: renderer → browser bridge HTTP → 공통 서비스 → SQLite.
- 편집 창이 포커스를 잃거나 최소화되어도 적용·저장은 진행한다(2026-10-04).
  로컬 창과 팀 참여 창은 `backgroundThrottling:false`를 쓴다. 저장 패치 비교의
  양보는 `src/util/yieldToTask.ts`의 메시지 태스크이며 프레임·짧은 타이머를 기다리지 않는다.
  앱 종료·브라우저 freeze/discard·기기 절전 뒤 실행 보장은 별도 작업 큐의 범위다.
- `electron/local-store/team.ts`: `workspace_team`, `workspace_members` 보조 테이블을 기존
  프로젝트 DB에 추가한다. 프로젝트 JSON/내보내기 게임 스키마와 분리된다.
  기존 폴더는 최초 오픈에 1인 팀이 만들어진다. 토큰은 SHA-256 해시만 저장한다.
- 에셋: 기존 `assets/<sha256>.<extension>`. 프로젝트 참조는 해시이며, 서버 디스크 경로를
  클라이언트가 선택하지 않는다. 객체 저장소 구현은 아직 없고 향후 저장소 어댑터의 몫이다.

## 실행

브라우저 팀 연결 상태는 `teamSession.ts`의 `.oprn-team-session-bar`다(2026-10-21 부터 `TEAM_COLLAB_ENABLED=false` 이면 연결이 끊겼을 때만 보인다).
높이/지형 도구 막대는 이 배지가 있으면 아래에서 64px 띄운다(2026-10-03).
배지가 표면 모드의 높이 버튼을 가리던 실제 호스트 겹침을 막으며 팀 관리 링크는 유지한다.

(@deprecated 2026-10-21 — 데스크톱 앱의 「팀 협업 시작 / 관리」·「팀에 참여…」·초대·권한 UI 는 `TEAM_COLLAB_ENABLED` 를 켜야 보인다. 과거 Tailscale/HTTP 다중 참여 실측 기록은 아카이브됨.)

서버 운영자가 쓰는 SQLite 호스트 실행 경로:

```bash
npm run build:packaged
npm run build:electron
npm run serve:project -- --project-dir /srv/oprn/game --host 0.0.0.0 --port 9840 --public-origin https://studio.example.com
```

리버스 프록시는 외부 Host 헤더를 그대로 전달한다. TLS는 프록시에서 종료한다.
LAN은 `--public-origin http://192.168.1.10:9840` 같은 실제 주소를 쓴다.
소유자 코드 파일은 프로젝트 폴더의 `.oprn-host-access`(0600)에 쓰며, 재시작해도 같은 값을 유지한다.
공유/커밋하지 않는다. 루프백 전용 실행에는 public-origin을 생략하면 기존 개인용 흐름이다.
public-origin은 Host/Origin 검증용이며 로그인 강제 여부와 독립적이다.

## 기존 mdc-server 시작 명령의 SQLite 연결 (2026-09-18)

`npm start`와 systemd가 직접 호출하는 `scripts/start-preview.mjs`는 이제
`oprn-serve.mjs`를 실행한다. 예전 Vite preview는 `window.oprn`을 주입하지 않아
SQLite 전환 후 저장 대상이 없는 메모리 어댑터로 열렸다.

- `OPRN_PROJECT_DIR` 또는 `npm start -- --project-dir /path/to/project`로 **기존**
  `project.sqlite` 폴더를 지정한다. 미설정/없는 폴더는 실행을 거절한다. 임의 프로젝트
  선택·빈 프로젝트 생성·LegacyDb 자동 이관은 하지 않는다.
- 폴더와 public origin 설정 우선순위는 CLI > 프로세스 env > `.env.local` > `.env`.
  상대 폴더는 저장소 루트 기준이다. 기본 주소는 기존 `http://mdc-server:9888`이며
  `--host`, `--port`, `--public-origin`, `--dist`, `--bridge`도 전달한다.
- 처음 전환할 때 `npm run build:packaged`와 `npm run build:electron`이 필요하다.
  서비스에 `OPRN_PROJECT_DIR`을 설정하고 재시작한다. 팀 로그인과 소유자 코드 파일은
  위 `serve:project`와 같은 계약이다. 공유 호스트의 AI 제한도 그대로 적용된다.
- `npm run preview`는 저장 브리지 없는 정적 번들 확인용으로 남는다.
- 회귀 계약은 `test/startProjectHost.test.mjs`. 실행 여부는 완료 보고에서 구분한다.

## 저장·협업 계약

- 전체 저장: 클라이언트가 읽은 `expectedSha`와 DB 정본을 트랜잭션 안에서 비교한다.
  null은 빈 프로젝트 최초 저장이며 기존 내용을 강제로 덮어쓰라는 뜻이 아니다.
- 부분 저장: `core/teamMerge.ts`의 3-way merge. 맵 하나·DB 레코드 하나를 원자적으로 취급한다.
  서로 다른 맵/레코드 변경은 병합하고, 같은 항목의 변경·삭제 충돌은 거절한다.
  순서 변경·맵 트리·기타 루트는 보수적으로 충돌한다. changedMapIds는 신뢰하지 않는다.
- 실제로 팀 병합이 일어난 부분 저장만 병합한 전체 저장본을 응답으로 돌려준다. renderer는 submit
  이후 로컬 편집을 보존하면서 서버가 수락한 baseline과 팀 변경을 반영한다. 예전 로컬 문서를
  응답이라고 꾸미지 않는다. 클라이언트 기준 sha 이후 아무도 쓰지 않았으면(`baseSha` 일치)
  응답에 `serialized` 를 싣지 않고, 전체 저장(`saveSerialized`)은 보낸 문자열을 되돌려 보내지 않는다
  (2026-09-25, 아래 「웹 편집기 저장 경로 경량화」).
- 맵 선택 시 호스트가 90초 lease를 부여하고 20초마다 갱신한다. 다른 세션의 살아 있는
  lease가 있으면 UI와 저장 서비스가 편집을 막는다. 명시적인 「편집 권한 가져오기」는
  같은 팀원의 다른 탭 또는 팀 owner에게만 허용한다. 갱신/재시도는 권한을 강제로 가져오지 않는다.
  DB 레코드는 optimistic conflict 검사를 사용한다. `database` 전체 lease도 서비스에서
  제공하지만 DB 모달이 자동 획득하는 형태는 아니다.
- 팀 상태/정본 revision을 3초마다 조회한다. `PRAGMA data_version`은 같은 연결의 쓰기에
  바뀌지 않으므로 변경 알림 기준으로 쓰지 않는다.
  이 편집기가 방금 저장해 만든 revision(`SaveResult.revision` → `store.isOwnSavedHostRevision`)은
  재로드하지 않는다. 그 내용은 이미 메모리에 있다.
- 깨끗한 편집기만 팀 변경을 재로드한다. I/O 중 mutation/lineage 변화도 검사한다.
  외부 변경을 채택하면 프로젝트 스냅샷 기반 undo를 초기화하고 기존 편집 창은 projectSwitch
  계약에 따라 닫힌다. 동료의 작업을 과거 로컬 스냅샷으로 되돌리는 것을 막는다.
- 접속 코드를 켠 호스트는 로그인 전에 HTML 설정·에셋·RPC를 노출하지 않는다. 쿠키는 HttpOnly,
  SameSite=Strict, HTTPS에서는 Secure. 매 요청에서 회원 취소를 확인한다.
  owner만 초대/취소/이름/백업/미디어 분리를 할 수 있으며 viewer는 쓰기가 거절된다.
- 공유 호스트의 AI는 기본 비활성이다. `OPRN_HOST_OWNER_AI=1`을 명시하면 owner만
  동반 서비스를 사용할 수 있다. 다른 팀원과 진단 미러에는 호스트 AI 자격을 노출하지 않는다.
- 하나의 프로젝트 폴더는 하나의 실행 중인 호스트가 관리한다. 여러 독립 서버 프로세스를
  같은 폴더에 붙이는 다중 호스트 구성은 지원하지 않는다(lease는 호스트 메모리 소유).

## 큰 프로젝트의 HTTP 저장 전송 (2026-09-24)

브라우저 HTTP 브리지의 압축은 프로젝트 문서/CAS 계약을 바꾸지 않는 전송 계층이다.
`electron/browser/bridge.ts`는 호스트 설정 `requestBodyEncoding: "gzip"`이 있을 때만,
UTF-8 JSON 요청이 1MiB를 초과하고 `CompressionStream`이 있으면 gzip을 사용한다.
더 작아지지 않거나 압축 결과가 64MiB를 넘으면 비압축을 사용한다. 압축 기능이 없거나
전송 전 압축이 실패해도 비압축 경로가 있다. HTTP 오류 뒤 저장을 자동 재전송하지 않는다.
구버전 호스트가 capability를 광고하지 않으면 기존 JSON 전송을 유지한다.

새 호스트의 `electron/serve/bridgeRequestBody.ts`는 Origin/회원/브리지 토큰 인증 **이후**,
프로젝트 세션을 열거나 저장 핸들러를 실행하기 **이전**에 요청을 검증한다.
브라우저가 보내는 `x-oprn-channel`과 JSON의 `channel`은 반드시 일치해야 한다.
헤더 없는 기존 소규모 요청은 허용하지만, 확대된 한도를 얻지는 않는다.

| 요청 | 전송 바이트 상한 | 압축 해제 후 상한 |
|---|---:|---:|
| gzip + 문서 채널(`project.save` · `project.saveMapPatch` · `start.createProject`) 명시 헤더 | 256MiB | 256MiB |
| 비압축 + 문서 채널 명시 헤더 | 256MiB | 256MiB |
| 나머지 브리지 RPC | 64MiB | 64MiB |

### 큰 문서 저장 봉투 (2026-09-28)

실측: Firefox 로 빈 새 프로젝트를 열면 첫 자동 저장(`project.save`, 전체 글)이 **조수를 켜기 전부터** 매번 실패했다.
전체 글이 1억 8,700만 자(타일셋 368개 101MB + 공용 업로드 dataURL 414개 85MB)였고 두 곳에서 막혔다.

1. `electron/browser/requestBody.ts` 가 봉투 `{ channel, payload }` 를 `JSON.stringify` 한 번으로 만들었다. 그 긴 문자열 하나를
   따옴표 처리하다 Firefox 가 `InternalError: allocation size overflow` 를 던졌다(같은 브라우저에서 1.5억 자 통과, 1.8억 자 실패).
   이제 `bridgeJsonParts` 가 가지마다 따로 직렬화하고 긴 문자열은 8Mi 자씩 끊어 Blob 조각으로 잇는다. 이은 결과는
   `JSON.stringify` 와 바이트까지 같다(`test/browserBridgeRequestEncoding.test.ts`). 받는 쪽·CAS·해시는 그대로다.
2. 고친 뒤 gzip 본문이 69MB 라 문서 채널의 gzip 전송 상한 64MiB 에서 413 이 났다. 해제량은 스트리밍 중 256MiB 로 따로 자르므로
   문서 채널은 gzip 전송량도 256MiB 까지 받는다(`electron/serve/bridgeRequestBody.ts`, 회귀 `test/bridgeRequestBody.test.ts`).

두 수정 뒤 같은 재현에서 `project.save` 200, SQLite `project` 행 revision 2 가 생겼다. 팀 실행 결과(맵 15개)가 저장되지 않던
`team-village-live` 실측의 원인도 이것이다 — 맵 패치는 기준본(`persistedBaseline`)이 있어야 쓰는데 첫 전체 저장이 한 번도 성공하지 않아
매 저장이 전체 글 경로로 떨어졌다.

3. 첫 저장이 성공하자 새 문제가 드러났다. 호스트의 저장 뒤 미디어 분리(`dispatch.ts` `separateMediaAfterSave`)가 방금 받은 문서의
   공용 그림 414장을 파일로 떼어 **행을 한 번 더 썼다**(revision 1 → 2). 저장 응답은 1 이라 팀 폴링(`teamSession.ts`)이 2 를 남의 변경으로 보고
   `refreshFromHost` 로 편집기 프로젝트를 통째로 바꿨다(자산 `dataUrl` → `ref`). 그 사이 시작된 조수 실행의 적용 기준(`captureApplyAuthority`)이
   달라져 시공 적용이 매번 `stale-base` 로 거부됐다 — 시공 7번 모두 실패, 맵 0개. 이제 로드 정규화가 파일 저장이 있는 저장소
   (`supportsAssetRefs`)면 인라인 업로드 자산을 먼저 `assets.put` 으로 옮기고 문서에는 `ref` 만 둔다
   (`src/project/persistence/inlineMediaRefs.ts`). 호스트가 다시 쓸 것이 없어 첫 저장이 곧 최종 행이고,
   첫 저장 본문도 85MB 줄었다. 호스트 쪽 저장 뒤 분리는 옛 클라이언트용 안전망으로 남긴다.

세 수정 뒤 `scripts/qa/team-village-live.mjs`(빈 새 SQLite 호스트 + Firefox + 팀 「마을을 만들어줘」): 첫 저장 revision 1 뒤 다시 받기 없음,
시공 적용마다 `saveMapPatch` 가 revision 을 올렸다.

새 프로젝트의 `oprn:start.createProject`도 전체 `seed` 안에 공용 자산·AI 문서를 담으므로
`project.save`와 같은 상한을 적용한다(2026-09-24). 음식 자료 추가 뒤 실제 신규 생성에서
64MiB 해제 상한의 413이 발생했다. 생성 채널만 추가 허용하며 헤더/본문 일치 검사와
기존 팀 owner 확인, seed 검증, 폴더 생성·실패 정리는 그대로 유지한다.

`Content-Length`와 실제 수신량을 모두 제한하며 gzip 출력도 스트리밍 중 제한한다.
과대 요청은413, 지원하지 않는 인코딩은415, 잘못된 gzip/JSON/채널 불일치는400이다.
실패한 본문은 핸들러로 전달하지 않는다. gzip 해제는 브리지 POST 전용이며 로그인
본문은 기존4096바이트 그대로다. 브리지 토큰/회원 인증·쓰기 권한·expectedSha 비교·
3-way merge·SQLite 저장은 기존 서비스가 담당한다. `serialized` 원문 문자열을
재직렬화하거나 expectedSha를 변경하지 않는다. 존재하지 않는 저장 채널은 추가하지 않는다.

브라우저 브리지와 호스트를 함께 다시 빌드해야 capability와 해제기가 연결된다.
외부 프록시가 있으면 압축 전송 크기 한도도 별도로 적용된다.
격리 HTTP sink 관찰은 실제 브리지/본문 해제기의 바이트 보존과 거절 동작만 확인하며,
정본 저장·재로드 증거를 대신하지 않는다.

### 헤드리스 대용량 콘텐츠 설치 (2026-09-25)

`scripts/lib/hostBridgeClient.mjs`는 작은 `/__oprn/team` 페이지에서 실제 브리지 설정과
회원 쿠키를 메모리로 얻은 뒤 Chromium을 닫는다. 같은 origin의 공식 HTTP dispatcher를
Node에서 호출하며 토큰/쿠키를 로그나 파일에 기록하지 않는다. 협상된 gzip/채널별 한도와
`expectedSha` CAS를 유지하고 실패한 저장을 자동 재시도하지 않는다. DB 직접 쓰기는 없다.

## 백업과 이전

`store.backup()`은 `backups/<시간-uuid>/project.sqlite`와 `assets/`를 함께 만든다.
DB 스냅샷의 에셋 목록으로 파일을 복사하며 크기·SHA를 검사한다. 실패 시 불완전 백업 폴더를 제거한다.
소재는 임시 파일에 write+fsync한 뒤 rename으로 게시하고 DB 참조를 등록한다. 같은 SHA 파일도 재사용 전 검사하고 손상되었으면 정상 입력 바이트로 교체한다. 읽기에서도 크기·SHA를 확인한다.
첫 시작 장르 시드는 renderer의 `prepareProjectMedia`가 소재를 먼저 파일로 저장한 후 ref 문서로 채택한다. 공용 라이브러리가 부팅 뒤 주입한 inline 이미지도 같은 경로를 탄다. 파일 준비 실패는 열린 문서 교체 전에 전파한다. 중단 시 이미 등록한 미사용 파일은 남을 수 있으나 정본 문서를 바꾸지 않는다.
저장소의 선택적 `saveSnapshot`은 store가 이미 분리한 committed 사본을 바로 직렬화한다. Electron의 일반 `save`는 기존처럼 먼저 복제하며, store의 첫 full-save만 중복 복제를 생략한다. 사본은 요청 완료까지 변경하지 않는 계약이다. CAS와 서버 반환 병합·저장 영수증 처리는 유지한다.

`project.listBackups`/`project.restoreBackup`는 기존 백업과 같은 owner 범위를 쓴다. 프로젝트 메뉴의 **백업에서 복구...**로 사본을 복구해 열 수 있다. 호스트를 끄지 않아도 원본이 아닌 새 폴더에만 쓴다.
`electron/local-store/recovery.ts`는 백업을 read-only로 열어 DB quick_check, 펼친 문서 SHA, 소재 참조와 모든 등록 파일의 크기·SHA를 검사한다. 형식 2의 접힌 문서는 백업 자체의 `tileset_blobs`를 직접 읽어 각 본문 SHA를 검사하고 펼친다(살아 있는 저장소의 본문 캐시는 쓰지 않는다). 형식 1도 지원한다. DB/소재를 임시 폴더에 복사하고 재검사한 뒤 새 폴더로 게시한다. 이미 존재하는 대상은 거절한다. 활성 WAL이 있는 프로젝트 DB는 백업 원본으로 받지 않는다.
복구 사본은 **새 storage projectId**를 갖는다(meta와 project/maps/commits/AI 기록의 project_id를 함께 변경). 저장 문서와 SHA는 유지한다. 같은 원본·사본을 열었을 때 Electron asset URL 식별자가 겹치지 않게 한다.
HTTP dispatch는 요청별 내부 context로 `.oprn-projects` 복구 루트를 전달하고 결과를 폴더 ID로 돌려준다. IPC/HTTP가 공유하는 핸들러 캐시에 루트를 저장하지 않는다. 데스크톱은 원본의 형제 폴더에 복구한다.
편집기 부팅이 실패한 경우: `node scripts/oprn-store.mjs restore <백업폴더> --out <새폴더>`. 기존 프로젝트/백업을 직접 수정하지 않는다. UI는 현재 작업 저장에 실패하면 사본을 열지 않고 내보내기를 안내한다.
팀 정보와 멤버 토큰 해시도 DB에 포함된다. 호스트 소유자 코드는 `.oprn-host-access`가 없거나 DB의 코드 해시와 다를 때만 새로 발급된다.
원격 팀 관리 버튼은 서버 디스크에 백업을 만든다. 브라우저 다운로드는 기존 프로젝트
내보내기를 사용한다. 팀원이 2명 이상이면 보류 중인 에셋 참조 보호를 위해 서비스의 prune을
막는다. 오프라인 공동 편집 후 병합, 실시간 동일 맵 공동 칠하기, S3는 이번 범위가 아니다.

## 호스트 페이지 CSP (2026-09-22)

팀 호스트가 주는 HTML 은 응답마다 nonce 를 붙인 `script-src` 를 가진다. 로그인 실패(401)도
같은 경로다. 인라인 스크립트는 그 nonce 가 있을 때만 실행된다. 에셋 응답의 Content-Type 은
이미지·음성·영상·폰트·SVG 만 허용하고, 그 밖은 `application/octet-stream` 이다. 허용된 타입의
`oprn-asset` 응답은 `public, max-age=31536000, immutable` 이고, 불투명 바이트는 `private, no-cache`
다. 에셋 응답에는 `sandbox` CSP 를 붙인다.
루프백이든 `0.0.0.0` 이든 접속 코드는 기동 때 켜지 않는다. 팀 관리에서 켠 값만 유지된다.

### 웹 새 프로젝트 생성 및 공용 기본 자료 보장 (2026-09-18~24)

- 파일 → 새 프로젝트에서 이름과 장르를 고르면 HTTP `startCreateProject`가 새 UUID 폴더에 SQLite 문서를 저장하고 `?hostProject=<uuid>`로 이동한다. 기본 프로젝트는 쿼리 없는 `/`이며, 추가 프로젝트는 기본 폴더의 `.oprn-projects/` 아래에 놓인다.
- `createProjectWithMaps`는 이미 설치된 `projectDefaults` 자료를 `ensureSharedContent`로 적용한다. 동기 factory는 네트워크를 하지 않으므로 headless 호출자는 먼저 `installSharedContent`를 해야 한다.
- `createProjectFolderWithSeed`는 저장 직전에 공용 catalog를 다시 로드하고 seed에 적용한다(읽기 제한 60초, HTTP 오류 시 생성 중단).
- 배포 Electron의 `app://`도 `/__oprn/shared-content` 를 내부 응답으로 준다(`electron/main/protocols.ts`, 2026-09-26 이후).
- 예약 `shared_` ID의 자료와 그림을 함께 적용한다. SQLite 생성/재로드는 기존 호스트 경로가 담당한다.

## 운영 systemd가 Vite preview에 고정된 경우 (2026-09-18)

코드 머지만으로 서비스의 `ExecStart=...vite...preview`는 바뀌지 않는다. 이 상태는 HTTP 200이어도
`window.oprn`이 없고 새 프로젝트/저장이 동작하지 않는다. 실제 운영 주소에서 브리지 존재와
생성→저장→재로드를 확인해야 한다.

기존 사용자 `rpg-zzu.service`를 저장 호스트로 전환하는 명시적 설치 명령:

```bash
npm run build:packaged
npm run build:electron
node scripts/install-project-host-service.mjs --project-dir /home/main/.local/share/oprn/web-workspace --public-origin http://mdc-server:9888 --init-new
```

`--init-new`는 기존 디렉터리를 거절하고 빈 SQLite 작업실만 초기화한다. 기존 프로젝트를
연결하거나 재설치할 때는 이 옵션을 빼라. 설치기는 systemd drop-in으로 실행 명령을
`start-preview.mjs`로 교체하고 서비스를 재시작한다. 기존 unit과 프로젝트는 덮어쓰지 않는다.
기존 drop-in은 타임스탬프 사본으로 남긴다. 로그인 코드는 작업실의 `.oprn-host-access`에서
확인하며 채팅·Git·증거 파일에 복사하지 않는다. 첫 로그인에는 쿼리 없는 운영 주소를 사용한다.

## 운영 AI와 로그인 유지 (2026-09-18)

설치기의 `--enable-owner-ai`는 서비스에 `OPRN_HOST_OWNER_AI=1`을 설정한다. 인증된 owner의
동일 출처 AI 요청만 companion에 전달하고, 서버 내부에서 companion 토큰을 붙인다. viewer/editor는
403, 설정이 꺼진 owner는 설명을 담은 503을 받는다. 예전에는 POST가 405로 빠졌다.
`oprn-serve.mjs`가 워커 파일의 절대 경로를 지정하고 Bun은 설치된 `~/.bun/bin/bun`도 찾는다.
임시 번들 디렉터리에서 잘못된 워커 경로를 계산하거나 systemd PATH에 Bun이 없어 실패하지 않는다.

소유자 코드는 기존 파일과 DB 해시가 일치하면 재사용한다. 로그인 쿠키의 토큰 해시는
`workspace_sessions`에 12시간 만료와 함께 저장해 재시작 후에도 로그인 상태를 유지한다.
로그아웃은 해당 세션을 삭제하며 매 요청에서 회원 취소 여부를 확인한다. 기존 메모리 세션은
이번 전환 때 한 번 재로그인이 필요하다. 접속 코드·쿠키 원문은 로그/증거/커밋에 남기지 않는다.

### 서버 재시작 뒤 열린 페이지의 옛 토큰 (2026-10-21)

로컬 서버는 실행마다 브리지 토큰(`x-oprn-bridge-token`)과 동반 서비스 토큰(`x-oprn-companion-token`)을 새로 만든다.
예전에는 서버가 다시 시작되면 이미 열린 페이지가 HTML 에 박힌 옛 토큰을 계속 실어 저장(`/__oprn/bridge`)과
AI(`/auth/*`·`/v1/*`)가 새로고침 전까지 전부 403 이었다(사용자 신고 「한 번 오류 뒤 ChatGPT 연결이 계속 실패」).

- 서버: `GET /__oprn/handshake` → `{ token, companionToken }`(호스트·출처 검사·팀 로그인 뒤, `no-store`). 노출 범위는 같은 값을 싣는 페이지 HTML 과 같다. 공유 호스트는 `companionToken: null`(서버가 붙인다).
- 브리지(`electron/browser/bridge.ts`): 403 이면 `refreshConnection()` 으로 한 번 다시 받아 같은 요청을 한 번 다시 보낸다(`keepalive` 제외). `window.oprn.refreshConnection` 으로도 내보낸다.
- 조수 쪽 한 입구: `src/ai/companionConnection.ts` 의 `fetchCompanion`. 동반 서비스 호출(조수·Pi 실행·체크포인트·그림·월드맵·연결 시험·로그인 상태)은 모두 여기를 지난다 — 요청마다 지금 토큰을 싣고, 401/403 이면 한 번 다시 맺어 토큰이 바뀌었을 때만 다시 보낸다. 그래도 실패하거나 경로가 404 면 한국어 알림(토스트 키 하나)에 「다시 연결」(`companion-reconnect`) 단추를 띄우고, 다음 성공 응답에서 걷는다. 남는 상태는 진행 중인 다시 맺기 약속 하나뿐이다.
- 재현·확인: `node scripts/qa/chatgpt-connection-repro.mjs --restart-serve`(서버를 직접 두 번 띄워 옛 토큰 403 → handshake → 200, 모델 호출 없음).

## 내부 웹 기본 접속 (2026-09-18)

`workspace_settings.access_code_required`는 누락 시 false다. 기존 코드 파일이 있어도
자동 활성화하지 않는다. 꺼져 있으면 접속자는 owner로 작업하며 초대와 로그아웃 UI를 숨긴다.
코드를 켜면 회원/역할 검증이 적용된다. 설정은 기본 프로젝트 DB에 저장되어 추가 프로젝트와
재시작에도 공유된다. `oprn:host.access`는 owner만 호출할 수 있고, 활성화 전에 현재 브라우저의
owner 쿠키를 발급해 설정 변경 직후 접속이 끊기지 않게 한다. 활성화 결과의 소유자 코드는
설정 화면에서만 표시한다. 원문을 로그나 증거에 기록하지 않는다. Host/Origin과 RPC 토큰 검증은
기본 모드에서도 유지한다. AI 운영 허용 설정 `OPRN_HOST_OWNER_AI=1`은 별도로 유지한다.


## Large bridge save requests (2026-09-24)

Browser bridge requests of at least1MiB use gzip when CompressionStream exists. Small/keepalive/unsupported-browser requests remain plain JSON. The host accepts identity or gzip after the existing origin/token/session checks, caps wire bytes at128MiB and decoded bytes at256MiB, and rejects unsupported encodings, truncated/corrupt gzip and aborted requests. Login form limits are unchanged. Compression changes no project/merge semantics; stale-base retries still contain the exact base document. Helpers: `electron/browser/requestBody.ts`, `electron/serve/requestBody.ts`.

Manual wire check used the actual109MB canonical document plus its asset patch: JSON141,499,825bytes → gzip57,205,286bytes, exact parsed object equality across loopback HTTP. Five negative cases cover wire/decoded limits, corrupt/truncated gzip and unsupported encoding; small/keepalive/no-CompressionStream fallbacks also checked. This checks transport, not successful canonical save/reload. No full test suite was run.

## 웹 편집기 저장 경로 경량화 (2026-09-25)

웹(HTTP 브리지)에서 편집 중 몇 초마다 멈추던 원인은 저장 한 번이 전체 문서를 여러 번 오가게 한 것이었다.
참고문서 dataURL 때문에 문서가 수십 MB라 한 번 오갈 때마다 메인 스레드가 멈춘다.

- 자동저장 → revision 증가 → 3초 폴링이 **자기 저장**을 팀 변경으로 보고 `refreshFromHost` 로
  전체 다운로드 + `serializeForComparison` 두 번. 이제 저장 응답의 revision 을 기억해 건너뛴다.
- `saveSerialized` 가 받은 문자열을 응답에 그대로 되돌려 보냈다(웹 저장 바이트 두 배). 제거.
- 병합이 없는 `saveMapPatch` 도 전체 `serialized` 를 돌려줬고, renderer 는 그걸 역직렬화한 뒤
  팀 변경 여부를 보려고 `serializeForComparison` 을 두 번 더 했다. 이제 서버는 `baseSha` 가 그대로면
  문서를 싣지 않고, renderer 는 돌려받은 문서가 없으면(`savedProject === submittedProject`) 비교를 건너뛴다.

남은 비용: 참고문서 이미지가 여전히 프로젝트 문서 안에 있다(`tilesets[].referenceDocuments`).
문서를 가볍게 하려면 에셋으로 분리해야 한다 — 스키마 변경이라 별도 작업이다.

### 저장 경로의 전체 복제·직렬화 제거 (2026-09-26~27)

82MB 문서(타일셋 354칸, 새 폴더 빈 프로젝트는 81MB — 공용 번들 계약으로 복사)에서 자동저장 한 번을 재며 걷어낸 것.

- 저장 영수증 `contentIdentity` 는 처음 읽힐 때 `acceptedBaseline` 으로 계산한다(읽는 곳은 조수 실행의
  저장 증명·체크포인트뿐). 값은 `jsonContentDigest`(저장 보기) — 재로드 검증도 같은 함수를 쓴다.
  정규화에 실패하면 `unavailable:` 표식을 돌려주고 `verifyPersistedRevision` 이 `failed` 로 끝난다.
- 로컬 어댑터(`electronRepository`, `returnsSubmittedCopy`)에는 스토어가 **복제 없는 보기**를 넘긴다.
  어댑터는 옛 기준본 + 와이어 패치 값으로 제출 내용의 사적 사본(`submitted`)을 만든다 — 비용이 변경량에
  비례하고 `serialize` 결과는 호스트 행과 같다. 스토어는 가지를 **교체**만 하므로 보기가 가리키는 내용은
  제출 때 그대로다(세대 없는 제자리 편집도 값 비교라 다음 저장에 잡힌다).
- 맵 패치 비교는 `diffProjectDocumentsSliced` 로 12ms 조각씩 돈다(한 번에 약 1.1s 정지였다). 동기 판과 같은 코드다.
- `projectWireView` 는 버려진 키가 없는 타일셋을 같은 객체로 둔다 — 같은-객체 단축이 살아 비교가 거의 공짜다.
- 호스트: `store.saveMapPatch` 는 `baseSha` 가 저장 행과 같으면 3자 병합을 건너뛴다. 메타만 읽는 쿼리와
  문서 문자열 캐시로 `info()` 가 81MB 를 끌어오지 않는다. 패치 로컬 문서는 저장 행을 새로 파싱해 제자리 복구한다.

실측(새 폴더 · oprn-serve · Playwright, 박스 load 22~35): 칠하기 획의 최장 메인 스레드 정지 12~13s → 0.1~0.46s.
「자동 저장됨」까지는 7~11s 이고 대부분 호스트 쓰기(81MB 직렬화·해시·SQLite)다 — 남은 바닥은 문서 분리다.
두 경로 모두 웹(HTTP 브리지)과 Electron(IPC)이 같은 `electronRepository`·`store` 코드를 탄다.

### Headless bridge readiness (2026-10-04)

`hostBridgeClient.mjs` waits only for authenticated inline `__OPRN_BRIDGE__` endpoint/token and closes Chromium. It does not wait for editor mount or `window.oprn.project`: those require large catalog downloads and may trigger unrelated normalization saves. The same official dispatcher, cookie, Origin, negotiated compression and CAS checks remain mandatory. A failed save is reloaded before deciding whether to issue a new CAS.



### 공용 라이브러리 게시 후 재로드 (2026-10-04)

`scripts/lib/sharedContentSqlite.ts`의 `publishSharedContent`는 CAS 트랜잭션 커밋 뒤
게시한 라이브러리 행만 새 연결로 다시 읽고 판본 해시를 비교한다.
공용 DB 전체(수 GB)를 매번 `readSharedContent`로 역직렬화하지 않는다.
서버 소품 하네스는 이 API로 사용자 확정을 모든 프로젝트용 기본 팩에 자동 등록한다.
대기열·실패 재시도·칸 번호 보존: [interior-props](harnesses/interior-props.md).
