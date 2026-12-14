; OPRN Studio custom NSIS hooks (electron-builder `nsis.include`).
;
; 목표:
;   1. 자동 업데이트·재설치 중 멈춤(행)의 주원인을 원천 제거한다:
;      - `taskkill /F /T` 트리 강제 종료로 설치기 본인(부모 앱의 자식 프로세스)을 자살시키지 않는다.
;      - 타임아웃 없는 `nsExec::Exec` 및 WMI(`Get-CimInstance Win32_Process`) 무한 대기를 제거한다.
;      - 설치기가 구버전 `Uninstall OPRN Studio.exe` 를 타임아웃 없는 `ExecWait` 로 띄우다
;        잠긴 파일·구버전 WMI 행·`SpiderBanner` 뒤 숨은 모달 `MessageBox` 에 걸리는 경로를 우회하고,
;        설치기 자체에서 안전하게 기존 폴더를 O(1) 원자 이름 변경·정리한다.
;      - 단계별 `SpiderBanner` 진행 문구 갱신과 진단 로그(`%LOCALAPPDATA%\oprn-updater\install.log`),
;        사전 디스크 여유 공간 점검으로 원인을 즉시 파악할 수 있게 한다.
;   2. 손상된 설치(Uninstall exe 누락·손상·비정상 종료, 잠긴 파일, 읽기 전용 속성)에서도
;      재설치·복구·제거가 막히지 않게 한다.
;   3. 앱 본체 외의 잔여 프로세스(ELECTRON_RUN_AS_NODE AI 워커·MCP 서버·에이전트 CLI)까지 정리한다.
;   4. 제거 시 `oprn://` 프로토콜 핸들러와 대용량 업데이터 캐시(`%LOCALAPPDATA%\oprn-updater`)를
;      깔끔하게 비우고, 사용자가 원하면 설정·캐시·에이전트까지 완전 삭제할 수 있게 한다.
;      (단, 자동 업데이트 `--updated` 경로는 기존처럼 데이터 유지로 동작한다.)
;   5. `OPRN.Studio-Setup.exe --uninstall` (완전 삭제: `--uninstall --purge` / `/UNINSTALL --purge`) 로
;      설치기 자체에서 복구 제거를 수행할 수 있어, 설치 폴더 안의 `Uninstall OPRN Studio.exe` 가 깨져도 바로 삭제된다.
;   6. 사용자 프로젝트 폴더(`문서\OPRN Games`) 및 그 상위 폴더는 어떤 경우에도 절대 건드리지 않는다.

!macro OPRN_LOG _MSG
  Push $0
  Push $1
  CreateDirectory "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater"
  ClearErrors
  FileOpen $0 "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\install.log" a
  ${IfNot} ${Errors}
    FileSeek $0 0 END
    System::Call 'kernel32::GetTickCount()i.r1'
    FileWrite $0 "[$1] ${_MSG}$\r$\n"
    FileClose $0
  ${EndIf}
  ClearErrors
  Pop $1
  Pop $0
!macroend

!macro OPRN_SET_BANNER_TEXT _TEXT
  !ifndef BUILD_UNINSTALLER
    ${IfNot} ${Silent}
      Push $0
      FindWindow $0 "#32770" "" $hwndparent
      FindWindow $0 "#32770" "" $hwndparent $0
      ${If} $0 != 0
        GetDlgItem $0 $0 1000
        ${If} $0 != 0
          SendMessage $0 ${WM_SETTEXT} 0 "STR:${_TEXT}"
        ${EndIf}
      ${EndIf}
      Pop $0
    ${EndIf}
  !endif
!macroend

; 기존 OPRN Studio.exe 가 스스로 저장·종료할 시간을 짧게(최대 ~3초) 기다린다.
; 이미 내려갔으면 0ms 만에 즉시 통과한다(네이티브 Win32 스냅숏, 서브프로세스·WMI 없음).
!macro OPRN_WAIT_APP_EXIT _MAX_STEPS
  Push $0
  Push $1
  StrCpy $1 0
  ${Do}
    nsProcess::_FindProcess /NOUNLOAD "${APP_EXECUTABLE_FILENAME}"
    Pop $0
    ${If} $0 != 0
      ${Break}
    ${EndIf}
    IntOp $1 $1 + 1
    ${If} $1 > ${_MAX_STEPS}
      ${Break}
    ${EndIf}
    Sleep 250
  ${Loop}
  nsProcess::_Unload
  Pop $1
  Pop $0
!macroend

; 프로세스 강제 종료:
; - 절대로 `taskkill /T`(프로세스 트리 종료)를 쓰지 않는다: 자동 업데이트 시 설치기 자신이
;   `OPRN Studio.exe` 의 자식 프로세스이므로 `/T` 를 쓰면 설치기 본인까지 사살된다.
; - 절대로 WMI(`Get-CimInstance Win32_Process`)를 쓰지 않는다: Windows 에서 WMI 는 자주 수십 초~무한 행이 걸린다.
; - 모든 `nsExec::Exec` 에 `/TIMEOUT=5000` 을 강제해 어떤 상황에서도 영구 멈춤을 차단한다.
; - 64비트 Windows 에서는 32비트 NSIS(WoW64)의 `MainModule` 접근 제한을 피하기 위해
;   `Sysnative\WindowsPowerShell` (네이티브 64비트 PowerShell)을 우선 사용한다.
!macro OPRN_FORCE_STOP_PROCESSES
  Push $0
  Push $1
  Push $2
  Push $9
  System::Call 'kernel32::GetCurrentProcessId()i.r9'
  ; 1) 같은 사용자 세션의 OPRN Studio.exe 가 실제로 실행 중일 때만 일괄 종료(`/T` 금지, `/TIMEOUT=5000`)
  nsProcess::_FindProcess /NOUNLOAD "${APP_EXECUTABLE_FILENAME}"
  Pop $0
  nsProcess::_Unload
  ${If} $0 == 0
    ReadEnvStr $1 "USERNAME"
    ${If} $1 != ""
      nsExec::Exec /TIMEOUT=5000 `"$SYSDIR\taskkill.exe" /F /IM "${APP_EXECUTABLE_FILENAME}" /FI "USERNAME eq $1"`
    ${Else}
      nsExec::Exec /TIMEOUT=5000 `"$SYSDIR\taskkill.exe" /F /IM "${APP_EXECUTABLE_FILENAME}"`
    ${EndIf}
    Pop $0
  ${EndIf}
  ; 2) 설치 폴더 또는 에이전트 폴더가 실제로 있을 때만 잔여 프로세스(node/claude/codex/opencode 등)를 WMI 없이 종료
  StrCpy $1 "0"
  ${If} ${FileExists} "$INSTDIR\*.*"
  ${OrIf} ${FileExists} "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}\*.*"
  ${OrIf} ${FileExists} "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}\*.*"
  ${OrIf} ${FileExists} "$LOCALAPPDATA\${PRODUCT_FILENAME}\agents\*.*"
    StrCpy $1 "1"
  ${EndIf}
  ${If} $1 == "1"
    StrCpy $2 ""
    ${If} ${RunningX64}
      ${If} ${FileExists} "$WINDIR\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
        StrCpy $2 "$WINDIR\Sysnative\WindowsPowerShell\v1.0\powershell.exe"
      ${EndIf}
    ${EndIf}
    ${If} $2 == ""
      ${If} ${FileExists} "$SYSDIR\WindowsPowerShell\v1.0\powershell.exe"
        StrCpy $2 "$SYSDIR\WindowsPowerShell\v1.0\powershell.exe"
      ${EndIf}
    ${EndIf}
    ${If} $2 != ""
      System::Call 'kernel32::SetEnvironmentVariable(t "OPRN_UNINST_DIR", t "$INSTDIR")'
      System::Call 'kernel32::SetEnvironmentVariable(t "OPRN_UNINST_SELF_PID", t "$9")'
      nsExec::Exec /TIMEOUT=5000 `"$2" -NoProfile -NonInteractive -ExecutionPolicy Bypass -Command "$$me=[int]$$env:OPRN_UNINST_SELF_PID; $$la=$$env:LOCALAPPDATA; $$roots=@($$env:OPRN_UNINST_DIR,(Join-Path $$la 'Programs\${APP_PACKAGE_NAME}'),(Join-Path $$la 'Programs\${PRODUCT_FILENAME}'),(Join-Path $$la '${PRODUCT_FILENAME}\agents')) | Where-Object { $$_ -and $$_.Length -gt 4 } | ForEach-Object { $$_.TrimEnd('\') + '\' }; foreach($$p in [System.Diagnostics.Process]::GetProcesses()){ if($$p.Id -eq $$me){ continue }; $$f=$$null; try{ $$f=$$p.MainModule.FileName }catch{}; if(-not $$f){ continue }; foreach($$r in $$roots){ if($$f.StartsWith($$r,[System.StringComparison]::OrdinalIgnoreCase)){ try{ $$p.Kill() }catch{}; break } } }"`
      Pop $0
    ${EndIf}
    Sleep 250
  ${EndIf}
  Pop $9
  Pop $2
  Pop $1
  Pop $0
!macroend

; 경로가 보호 대상(`문서\OPRN Games` 또는 그 상위 폴더, 사용자 홈·AppData 루트 등)인지 검사한다.
; 결과는 _OUTVAR 에 "1"(보호/삭제금지) 또는 "0"(안전) 으로 반환한다.
!macro OPRN_CHECK_PROTECTED_DIR _DIR _OUTVAR
  Push $3
  Push $4
  Push $5
  Push $6
  StrCpy ${_OUTVAR} "1"
  StrCpy $3 "${_DIR}"
  ; 끝 역슬래시 제거 정규화
  ${Do}
    StrCpy $4 $3 1 -1
    ${If} $4 == "\"
      StrCpy $3 $3 -1
    ${Else}
      ${Break}
    ${EndIf}
  ${Loop}

  StrLen $4 $3
  ${If} $4 > 4
    ; 주요 시스템/사용자 루트 자체 삭제 금지
    ${If} $3 != "$PROFILE"
    ${AndIf} $3 != "$DOCUMENTS"
    ${AndIf} $3 != "$APPDATA"
    ${AndIf} $3 != "$LOCALAPPDATA"
    ${AndIf} $3 != "$DESKTOP"
    ${AndIf} $3 != "$TEMP"
    ${AndIf} $3 != "$LOCALAPPDATA\Programs"
      ; 보호 폴더(`$DOCUMENTS\OPRN Games`) 자체, 상위 폴더, 또는 하위 프로젝트 폴더인지 양방향 경계 비교
      StrCpy $5 "$DOCUMENTS\OPRN Games\"
      StrCpy $6 "$3\"
      StrLen $4 $6
      StrCpy $5 $5 $4
      ${If} $5 != $6
        StrCpy $5 "$DOCUMENTS\OPRN Games\"
        StrLen $4 $5
        StrCpy $6 $6 $4
        ${If} $6 != $5
          StrCpy ${_OUTVAR} "0"
        ${EndIf}
      ${EndIf}
    ${EndIf}
  ${EndIf}
  Pop $6
  Pop $5
  Pop $4
  Pop $3
!macroend

!macro OPRN_FORCE_REMOVE_DIR _DIR
  Push $0
  Push $1
  Push $2
  Push $8
  StrCpy $0 "${_DIR}"
  !insertmacro OPRN_CHECK_PROTECTED_DIR "$0" $1
  ${If} $1 == "0"
  ${AndIf} ${FileExists} "$0\*.*"
    ; 1차 고속 경로: 외부 프로세스(`attrib`/PowerShell)를 띄우지 않고 즉시 삭제 시도
    SetOutPath $TEMP
    ClearErrors
    RMDir /r "$0"

    ; 파일이 남아 있을 때만 제한된 재시도(최대 3회, 타임아웃 강제) 수행
    ${If} ${FileExists} "$0\*.*"
      StrCpy $2 0
      ${Do}
        IntOp $2 $2 + 1
        ${If} $2 == 1
          !insertmacro OPRN_FORCE_STOP_PROCESSES
          ${If} ${FileExists} "$SYSDIR\attrib.exe"
            nsExec::Exec /TIMEOUT=10000 `"$SYSDIR\attrib.exe" -R -H -S "$0\*.*" /S /D`
            Pop $8
          ${EndIf}
        ${EndIf}
        SetOutPath $TEMP
        ClearErrors
        RMDir /r "$0"
        ${IfNot} ${FileExists} "$0\*.*"
          ${Break}
        ${EndIf}
        Sleep 400
      ${LoopUntil} $2 >= 3
    ${EndIf}

    ; 재시도 후에도 잠긴 파일이 남으면 이름 변경으로 원래 경로를 즉시 비우고 재부팅 시 삭제 예약 시도.
    ; 비관리자 권한에서는 /REBOOTOK 등록이 실패할 수 있으므로 Errors 플래그를 검사해 성공/미완료 상태를 정확히 구분한다.
    ${If} ${FileExists} "$0\*.*"
      System::Call 'kernel32::GetTickCount()i.r8'
      ClearErrors
      Rename "$0" "$TEMP\oprn-uninstall-pending-$8"
      ${IfNot} ${Errors}
        ClearErrors
        RMDir /r /REBOOTOK "$TEMP\oprn-uninstall-pending-$8"
        ${If} ${Errors}
          StrCpy $oprnCleanupIncomplete "1"
        ${Else}
          StrCpy $oprnNeedsReboot "1"
        ${EndIf}
      ${Else}
        ClearErrors
        RMDir /r /REBOOTOK "$0"
        ${If} ${Errors}
          StrCpy $oprnCleanupIncomplete "1"
        ${Else}
          StrCpy $oprnNeedsReboot "1"
        ${EndIf}
      ${EndIf}
      ClearErrors
    ${EndIf}
  ${EndIf}
  Pop $8
  Pop $2
  Pop $1
  Pop $0
!macroend

; 업그레이드·재설치 시 기존 설치 폴더를 O(1) 동일 볼륨 이름 변경으로 즉시 비우고 정리한다.
; - 정상 자동 업데이트에서 앱이 이미 종료된 경우 느린 PowerShell 프로세스 스캔을 건너뛰고 곧바로 O(1) Rename 을 시도한다.
; - Rename 이 잠금으로 실패할 때만 OPRN_FORCE_STOP_PROCESSES 로 잔여 워커를 정리하고 1회 재시도한다.
; - Rename 성공 후 설치 드라이브 여유 공간이 충분(>= 4,500 MB)하면 2,200+개 파일 동기 삭제(5~15초)를 건너뛰고
;   새 앱 부팅 후 백그라운드 비동기 정리(scheduleCleanupStagedOldInstallDirs)에 맡겨 체감 설치 시간을 단축한다.
!macro OPRN_STAGE_AND_CLEAN_DIR _DIR
  Push $0
  Push $1
  Push $8
  StrCpy $0 "${_DIR}"
  !insertmacro OPRN_CHECK_PROTECTED_DIR "$0" $1
  ${If} $1 == "0"
  ${AndIf} ${FileExists} "$0\*.*"
    SetOutPath $TEMP
    System::Call 'kernel32::GetTickCount()i.r8'
    ClearErrors
    Rename "$0" "$0.old-$8"
    ${If} ${Errors}
      !insertmacro OPRN_LOG "staging rename busy on first try for $0, stopping residual processes and retrying"
      !insertmacro OPRN_FORCE_STOP_PROCESSES
      Sleep 200
      ClearErrors
      Rename "$0" "$0.old-$8"
    ${EndIf}
    ${IfNot} ${Errors}
      !insertmacro OPRN_LOG "staged old dir: $0 -> $0.old-$8"
      ${If} $oprnDeferOldDirCleanup == "1"
        !insertmacro OPRN_LOG "deferred old dir cleanup to app background ($0.old-$8)"
      ${Else}
        ClearErrors
        RMDir /r "$0.old-$8"
        ${If} ${FileExists} "$0.old-$8\*.*"
          ClearErrors
          RMDir /r /REBOOTOK "$0.old-$8"
          !insertmacro OPRN_LOG "scheduled leftover old dir cleanup on reboot: $0.old-$8"
        ${EndIf}
        ClearErrors
      ${EndIf}
    ${Else}
      !insertmacro OPRN_LOG "staging rename still busy for $0, falling back to force remove"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$0"
    ${EndIf}
  ${EndIf}
  Pop $8
  Pop $1
  Pop $0
!macroend

; 이전 설치에서 남은 `$INSTDIR.old-*` 형제 폴더를 조용히 정리한다.
!macro OPRN_SWEEP_STAGED_OLD_DIRS _DIR
  !ifndef BUILD_UNINSTALLER
    Push $0
    Push $1
    Push $2
    Push $7
    ${GetParent} "${_DIR}" $2
    ${If} $2 != ""
      FindFirst $0 $1 "${_DIR}.old-*"
      ${DoWhile} $1 != ""
        ${If} $1 != "."
        ${AndIf} $1 != ".."
          !insertmacro OPRN_CHECK_PROTECTED_DIR "$2\$1" $7
          ${If} $7 == "0"
            RMDir /r "$2\$1"
          ${EndIf}
        ${EndIf}
        FindNext $0 $1
      ${Loop}
      FindClose $0
    ${EndIf}
    Pop $7
    Pop $2
    Pop $1
    Pop $0
  !endif
!macroend

!macro OPRN_CLEAN_TEMP_DIRS
  Push $0
  Push $1
  FindFirst $0 $1 "$TEMP\oprn-asset-browser-*"
  ${DoWhile} $1 != ""
    ${If} $1 != "."
    ${AndIf} $1 != ".."
      RMDir /r "$TEMP\$1"
    ${EndIf}
    FindNext $0 $1
  ${Loop}
  FindClose $0
  Pop $1
  Pop $0
!macroend

!macro OPRN_CLEAN_REGISTRY
  DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}"
  !ifdef UNINSTALL_REGISTRY_KEY_2
    DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY_2}"
  !endif
  DeleteRegKey SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}"
  ; 런타임에 app.setAsDefaultProtocolClient("oprn") 가 등록한 URI 스킴 제거
  DeleteRegKey HKCU "Software\Classes\oprn"
!macroend

!macro OPRN_CLEAN_ARTIFACTS _PURGE_DATA
  ; 레지스트리가 손상돼 ShortcutName 이 비어 있어도 알려진 바로 가기 정리
  Delete "$DESKTOP\${PRODUCT_FILENAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_FILENAME}.lnk"
  Delete "$SMPROGRAMS\${PRODUCT_FILENAME}\${PRODUCT_FILENAME}.lnk"
  RMDir "$SMPROGRAMS\${PRODUCT_FILENAME}"

  ; 대용량 자동 업데이트 캐시(installer.exe·pending·blockmap, 700MB~1.4GB) 정리
  !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater"
  !insertmacro OPRN_CLEAN_TEMP_DIRS

  ${If} "${_PURGE_DATA}" == "1"
    ; 앱 설정·캐시·IndexedDB·설치된 에이전트 CLI 완전 제거 (문서\OPRN Games 는 절대 유지)
    !insertmacro OPRN_FORCE_REMOVE_DIR "$APPDATA\${PRODUCT_FILENAME}"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$APPDATA\${APP_PACKAGE_NAME}"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\${PRODUCT_FILENAME}"
  ${EndIf}

  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, i 0, i 0)'
!macroend

!macro customHeader
  Var /GLOBAL oprnNeedsReboot
  Var /GLOBAL oprnCleanupIncomplete
  Var /GLOBAL oprnPurgeData
  !ifdef BUILD_UNINSTALLER
    Var /GLOBAL oprnInteractiveUninstall
    Var /GLOBAL oprnProcessesStopped
  !else
    Var /GLOBAL oprnBypassedOldUninstaller
    Var /GLOBAL oprnDeferOldDirCleanup
  !endif
!macroend

!macro customCheckAppRunning
  !ifdef BUILD_UNINSTALLER
    !insertmacro OPRN_FORCE_STOP_PROCESSES
    StrCpy $oprnProcessesStopped "1"
  !else
    !insertmacro OPRN_LOG "phase: check_app_running (instdir=$INSTDIR)"
    !insertmacro OPRN_SET_BANNER_TEXT "OPRN Studio v${VERSION} 업데이트 준비 중 (1/3)..."
    ${If} ${isUpdated}
      ; 자동 업데이트 시 기존 앱이 스스로 저장·종료할 시간을 최대 3초까지 대기(이미 종료됐으면 0ms 통과)
      !insertmacro OPRN_WAIT_APP_EXIT 12
      ; 기존 OPRN Studio.exe 가 이미 정상 종료됐으면 느린 PowerShell 스캔(2~5초)을 생략한다.
      ; 혹시 잔여 워커가 파일을 잡고 있으면 아래 OPRN_STAGE_AND_CLEAN_DIR 의 Rename 재시도에서 즉시 정리한다.
      Push $0
      nsProcess::_FindProcess /NOUNLOAD "${APP_EXECUTABLE_FILENAME}"
      Pop $0
      nsProcess::_Unload
      ${If} $0 == 0
        !insertmacro OPRN_LOG "app still running after wait, stopping residual processes"
        !insertmacro OPRN_FORCE_STOP_PROCESSES
      ${EndIf}
      Pop $0
    ${Else}
      !insertmacro OPRN_FORCE_STOP_PROCESSES
    ${EndIf}

    ; 파괴적 정리(레지스트리 변경·기존 폴더 삭제) 전에 디스크 여유 공간을 먼저 점검한다.
    ; 기존 설치 폴더가 있으면 정리 후 회수될 크기를 합산해 판정하고, 부족하면 기존 설치를 건드리지 않은 채 종료한다.
    StrCpy $oprnDeferOldDirCleanup "0"
    Push $0
    Push $1
    Push $2
    Push $3
    Push $4
    Push $5
    Push $6
    Push $7
    StrCpy $4 0
    ${If} ${FileExists} "$INSTDIR\*.*"
      ${GetSize} "$INSTDIR" "/S=0M" $4 $5 $6
      ${If} $4 == ""
        StrCpy $4 0
      ${EndIf}
    ${EndIf}
    StrCpy $0 "$INSTDIR" 3
    ${DriveSpace} "$0" "/D=F /S=M" $1
    StrCpy $2 "$TEMP" 3
    ${DriveSpace} "$2" "/D=F /S=M" $3
    ; 설치 드라이브 여유가 4,500 MB 이상이면 기존 .old-* 폴더 동기 삭제를 새 앱 부팅 후 백그라운드로 미룬다.
    ${If} $1 != ""
    ${AndIf} $1 >= 4500
      StrCpy $oprnDeferOldDirCleanup "1"
    ${EndIf}
    !insertmacro OPRN_LOG "disk_free_mb_pre: inst($0)=$1 temp($2)=$3 existing_mb=$4 defer_cleanup=$oprnDeferOldDirCleanup"
    ${IfNot} ${Silent}
      ${If} $1 != ""
        IntOp $7 $1 + $4
        ${If} $7 < 2200
          !insertmacro OPRN_LOG "abort: low disk space on $0 (free=$1 MB + existing=$4 MB = $7 MB < 2200 MB)"
          MessageBox MB_OK|MB_ICONSTOP|MB_TOPMOST|MB_SETFOREGROUND \
            "OPRN Studio 설치 공간이 부족합니다.$\r$\n$\r$\n설치 드라이브($0) 여유 공간: $1 MB (기존 버전 정리 시 약 $7 MB)$\r$\n최소 필요 공간: 2,200 MB 이상$\r$\n$\r$\n기존 설치는 그대로 유지되었습니다. 디스크 공간을 확보한 뒤 다시 시도해 주세요."
          SetErrorLevel 3
          Quit
        ${EndIf}
      ${EndIf}
      ${If} $3 != ""
        ${If} $2 == $0
          IntOp $7 $3 + $4
        ${Else}
          StrCpy $7 $3
        ${EndIf}
        ${If} $7 < 2200
          !insertmacro OPRN_LOG "abort: low temp disk space on $2 (free=$3 MB, effective=$7 MB < 2200 MB)"
          MessageBox MB_OK|MB_ICONSTOP|MB_TOPMOST|MB_SETFOREGROUND \
            "OPRN Studio 임시 압축 해제 공간이 부족합니다.$\r$\n$\r$\n임시 드라이브($2) 여유 공간: $3 MB$\r$\n최소 필요 공간: 2,200 MB 이상$\r$\n$\r$\n기존 설치는 그대로 유지되었습니다. 디스크 공간을 확보한 뒤 다시 시도해 주세요."
          SetErrorLevel 3
          Quit
        ${EndIf}
      ${EndIf}
    ${EndIf}
    Pop $7
    Pop $6
    Pop $5
    Pop $4
    Pop $3
    Pop $2
    Pop $1
    Pop $0

    ; 구버전 `Uninstall OPRN Studio.exe` 를 타임아웃 없는 `ExecWait` 로 띄우면
    ; 구버전의 WMI(`Get-CimInstance`) 행이나 `SpiderBanner` 뒤에 숨는 `MessageBox` 로 설치가 영구 멈춤에 빠진다.
    ; 여기서는 `UninstallString` 값만 비워 `uninstallOldVersion` 루프를 안전하게 건너뛰고,
    ; `keepShortcuts` 판정 직후 실행되는 `customUnInstallCheck` 에서 기존 폴더를 O(1) 원자 이름 변경으로 직접 정리한다.
    StrCpy $oprnBypassedOldUninstaller "0"
    Push $R8
    ReadRegStr $R8 SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}" UninstallString
    ${If} $R8 != ""
      DeleteRegValue SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}" UninstallString
      StrCpy $oprnBypassedOldUninstaller "1"
    ${EndIf}
    !ifdef UNINSTALL_REGISTRY_KEY_2
      ReadRegStr $R8 SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY_2}" UninstallString
      ${If} $R8 != ""
        DeleteRegValue SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY_2}" UninstallString
        StrCpy $oprnBypassedOldUninstaller "1"
      ${EndIf}
    !endif
    ${If} ${FileExists} "$INSTDIR\*.*"
      StrCpy $oprnBypassedOldUninstaller "1"
    ${EndIf}
    Pop $R8
    !insertmacro OPRN_LOG "phase: check_app_running done (bypassed_old_uninstaller=$oprnBypassedOldUninstaller)"
  !endif
!macroend

!macro customInit
  StrCpy $oprnNeedsReboot "0"
  StrCpy $oprnCleanupIncomplete "0"
  StrCpy $oprnPurgeData "0"
  StrCpy $oprnBypassedOldUninstaller "0"
  StrCpy $oprnDeferOldDirCleanup "0"

  ; 설치기 자체 복구 제거 모드: `OPRN.Studio-Setup.exe --uninstall` 또는 `/UNINSTALL`
  ; (완전 삭제: `--uninstall --purge` 또는 `/UNINSTALL --purge`)
  ; 설치 폴더나 Uninstall exe 가 완전히 손상·유실됐을 때도 설치기만으로 깨끗하게 삭제한다.
  Push $R5
  Push $R6
  Push $R7
  Push $R8
  StrCpy $R5 "0"
  StrCpy $R6 "0"
  ${GetParameters} $R7
  ClearErrors
  ${GetOptions} $R7 "--uninstall" $R8
  ${IfNot} ${Errors}
    StrCpy $R5 "1"
  ${EndIf}
  ClearErrors
  ${GetOptions} $R7 "/UNINSTALL" $R8
  ${IfNot} ${Errors}
    StrCpy $R5 "1"
  ${EndIf}

  ${If} $R5 == "1"
    ClearErrors
    ${GetOptions} $R7 "/S" $R8
    ${IfNot} ${Errors}
      StrCpy $R6 "1"
    ${EndIf}
    ClearErrors
    ${GetOptions} $R7 "--purge" $R8
    ${IfNot} ${Errors}
      StrCpy $oprnPurgeData "1"
    ${EndIf}
    ClearErrors
    ${GetOptions} $R7 "--delete-app-data" $R8
    ${IfNot} ${Errors}
      StrCpy $oprnPurgeData "1"
    ${EndIf}

    ${If} $R6 == "0"
    ${AndIf} $oprnPurgeData != "1"
      ; /S 가 아님을 이미 확인했으므로 /SD 를 두지 않아 대화상자가 항상 표시된다.
      MessageBox MB_YESNOCANCEL|MB_ICONQUESTION|MB_TOPMOST|MB_SETFOREGROUND \
        "OPRN Studio 복구 제거를 실행합니다.$\r$\n$\r$\n설정·캐시·설치된 AI 에이전트까지 모두 삭제할까요?$\r$\n$\r$\n• 예(Y): 완전 삭제 (손상·실행 오류 복구 권장)$\r$\n• 아니요(N): 프로그램만 삭제 (설정·캐시 유지)$\r$\n• 취소: 제거 중단$\r$\n$\r$\n※ 문서\OPRN Games 폴더의 게임 프로젝트는 삭제되지 않습니다." \
        IDYES oprn_setup_uninst_purge IDNO oprn_setup_uninst_keep
      Quit
      oprn_setup_uninst_purge:
        StrCpy $oprnPurgeData "1"
      oprn_setup_uninst_keep:
    ${EndIf}

    !insertmacro OPRN_FORCE_STOP_PROCESSES
    ReadRegStr $R8 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" InstallLocation
    ${If} $R8 != ""
      !insertmacro OPRN_FORCE_REMOVE_DIR "$R8"
    ${EndIf}
    !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
    !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}"
    !insertmacro OPRN_CLEAN_ARTIFACTS "$oprnPurgeData"
    !insertmacro OPRN_CLEAN_REGISTRY

    ${If} $R6 == "0"
      ${If} $oprnCleanupIncomplete == "1"
        MessageBox MB_OK|MB_ICONEXCLAMATION|MB_TOPMOST|MB_SETFOREGROUND \
          "OPRN Studio 등록 정보는 제거되었지만 사용 중이던 일부 파일이 남아 있습니다.$\r$\n$\r$\nWindows를 다시 시작하거나 관리자 권한으로 복구 제거를 다시 실행해 주세요.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${ElseIf} $oprnNeedsReboot == "1"
        MessageBox MB_OK|MB_ICONINFORMATION|MB_TOPMOST|MB_SETFOREGROUND \
          "OPRN Studio 복구 제거가 거의 완료되었습니다.$\r$\n$\r$\n사용 중이던 일부 파일은 Windows를 다시 시작하면 자동으로 정리됩니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${Else}
        MessageBox MB_OK|MB_ICONINFORMATION|MB_TOPMOST|MB_SETFOREGROUND \
          "OPRN Studio가 깔끔하게 제거되었습니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${EndIf}
    ${EndIf}

    Pop $R8
    Pop $R7
    Pop $R6
    Pop $R5
    ${If} $oprnCleanupIncomplete == "1"
      SetErrorLevel 1
    ${Else}
      SetErrorLevel 0
    ${EndIf}
    Quit
  ${EndIf}

  ; 일반 설치/업데이트 시작: 이전 로그를 1세대만 백업하고 새 진단 로그를 시작한다.
  Delete "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\install.log.prev"
  Rename "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\install.log" "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\install.log.prev"
  ClearErrors
  !insertmacro OPRN_LOG "=== OPRN Studio Setup ${VERSION} start (instdir=$INSTDIR, params=$R7) ==="

  Pop $R8
  Pop $R7
  Pop $R6
  Pop $R5
!macroend

; 기존 설치 정리 및 실패 복구 + 추출 전 디스크 여유 공간 점검.
; `customCheckAppRunning` 에서 구버전 언인스톨러를 우회했거나, 기존 언인스톨러가 실패/손상됐을 때
; 여기서 안전하게 기존 폴더를 비우고 새 파일 추출 단계로 바로 진행한다.
!macro OPRN_RECOVER_FAILED_OLD_UNINSTALL _ALLOW_BYPASS
  Push $R9
  StrCpy $R9 "0"
  IfErrors 0 +2
    StrCpy $R9 "1"
  ${If} $R0 != 0
    StrCpy $R9 "1"
  ${EndIf}

  ${If} $R9 == "1"
  ${OrIf} "${_ALLOW_BYPASS}" == "1"
    ClearErrors
    ${If} $R9 == "1"
      DetailPrint "Previous uninstaller is missing or damaged (exit $R0). Running recovery cleanup..."
      !insertmacro OPRN_LOG "phase: recover_failed_old_uninstall (exit=$R0)"
      !insertmacro OPRN_FORCE_STOP_PROCESSES
    ${ElseIf} $oprnBypassedOldUninstaller == "1"
      !insertmacro OPRN_LOG "phase: direct_cleanup_old_install"
    ${EndIf}

    ${If} $R9 == "1"
    ${OrIf} $oprnBypassedOldUninstaller == "1"
      !insertmacro OPRN_SET_BANNER_TEXT "OPRN Studio v${VERSION} 업데이트 준비 중 (1/3)..."
      Push $R8
      ReadRegStr $R8 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" InstallLocation
      ${If} $R8 != ""
      ${AndIf} $R8 != $INSTDIR
        !insertmacro OPRN_STAGE_AND_CLEAN_DIR "$R8"
      ${EndIf}
      ${If} $INSTDIR != ""
        !insertmacro OPRN_STAGE_AND_CLEAN_DIR "$INSTDIR"
        ${If} $oprnDeferOldDirCleanup != "1"
          !insertmacro OPRN_SWEEP_STAGED_OLD_DIRS "$INSTDIR"
        ${EndIf}
      ${EndIf}
      Pop $R8

      ${If} $R9 == "1"
        ; 실제 구버전 언인스톨러 오류 복구 시에만 꼬인 blockmap 정리 (실행 중인 pending\Setup.exe 는 건드리지 않는다)
        Delete "$LOCALAPPDATA\${APP_PACKAGE_NAME}-updater\current.blockmap"
        DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}"
        !ifdef UNINSTALL_REGISTRY_KEY_2
          DeleteRegKey SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY_2}"
        !endif
        DeleteRegKey SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}"
      ${EndIf}
    ${EndIf}

    StrCpy $R0 0
    ClearErrors
  ${EndIf}

  ; 메인 설치 경로(SHELL_CONTEXT)에서 압축 해제 직전 배너 문구·로그를 갱신한다.
  ; (디스크 여유 공간 부족 여부는 파괴적 정리 전 `customCheckAppRunning` 에서 이미 검증했다.)
  ${If} "${_ALLOW_BYPASS}" == "1"
    !ifndef BUILD_UNINSTALLER
      !insertmacro OPRN_SET_BANNER_TEXT "OPRN Studio v${VERSION} 새 버전 파일 적용 중 (2/3)..."
      !insertmacro OPRN_LOG "phase: extract_app_package"
    !endif
  ${EndIf}

  Pop $R9
!macroend

!macro customUnInstallCheck
  !insertmacro OPRN_RECOVER_FAILED_OLD_UNINSTALL "1"
!macroend

!macro customUnInstallCheckCurrentUser
  !insertmacro OPRN_RECOVER_FAILED_OLD_UNINSTALL "0"
!macroend

!macro customInstall
  !insertmacro OPRN_SET_BANNER_TEXT "OPRN Studio v${VERSION} 설치 마무리 중 (3/3)..."
  ${If} $oprnDeferOldDirCleanup != "1"
    !insertmacro OPRN_SWEEP_STAGED_OLD_DIRS "$INSTDIR"
  ${EndIf}
  !insertmacro OPRN_LOG "phase: install_complete"
!macroend

!macro customUnInit
  StrCpy $oprnNeedsReboot "0"
  StrCpy $oprnCleanupIncomplete "0"
  StrCpy $oprnPurgeData "0"
  StrCpy $oprnInteractiveUninstall "0"
  StrCpy $oprnProcessesStopped "0"

  Push $R5
  Push $R6
  Push $R7
  ${GetParameters} $R5
  ClearErrors
  ${GetOptions} $R5 "--delete-app-data" $R6
  ${IfNot} ${Errors}
    StrCpy $oprnPurgeData "1"
  ${EndIf}
  ClearErrors
  ${GetOptions} $R5 "--purge" $R6
  ${IfNot} ${Errors}
    StrCpy $oprnPurgeData "1"
  ${EndIf}

  ; un.onInit 은 ONE_CLICK 에서 SetSilent silent 를 미리 부르므로, 실제 /S 인자와 --updated 로 대화형 여부를 판별한다.
  StrCpy $R7 "0"
  ClearErrors
  ${GetOptions} $R5 "/S" $R6
  ${IfNot} ${Errors}
    StrCpy $R7 "1"
  ${EndIf}

  ${If} $R7 == "0"
  ${AndIfNot} ${isUpdated}
    StrCpy $oprnInteractiveUninstall "1"
    ${If} $oprnPurgeData != "1"
      ; ONE_CLICK 의 un.onInit 이 SetSilent silent 를 이미 호출했으므로, /SD 를 빼야 대화형 프롬프트가 실제로 표시된다.
      ; (/S 와 --updated 경로는 바깥 If 에서 이미 차단되므로 무음 실행을 방해하지 않는다.)
      MessageBox MB_YESNOCANCEL|MB_ICONQUESTION|MB_TOPMOST|MB_SETFOREGROUND \
        "설정·캐시·설치된 AI 에이전트까지 모두 삭제할까요?$\r$\n$\r$\n• 예(Y): 완전 삭제 (앱 손상·실행 오류 복구 권장)$\r$\n• 아니요(N): 프로그램만 삭제 (설정·로그인·캐시 유지)$\r$\n• 취소: 제거 중단$\r$\n$\r$\n※ 문서\OPRN Games 폴더의 게임 프로젝트는 삭제되지 않습니다." \
        IDYES oprn_uninst_purge IDNO oprn_uninst_keep
      Quit
      oprn_uninst_purge:
        StrCpy $oprnPurgeData "1"
      oprn_uninst_keep:
    ${EndIf}
  ${EndIf}
  Pop $R7
  Pop $R6
  Pop $R5
!macroend

!macro customUnInstall
  ${If} $oprnProcessesStopped != "1"
    !insertmacro OPRN_FORCE_STOP_PROCESSES
    StrCpy $oprnProcessesStopped "1"
  ${EndIf}
!macroend

!macro customRemoveFiles
  ${If} ${isUpdated}
    ; 자동 업데이트 중 교체: 일시적 백신/핸들 잠금을 견디도록 최대 2회 원자적 재시도 후 즉시 격리 폴백
    Push $R4
    Push $R1
    StrCpy $R4 0
    ${Do}
      IntOp $R4 $R4 + 1
      RMDir /r "$PLUGINSDIR\old-install"
      CreateDirectory "$PLUGINSDIR\old-install"
      Push ""
      Call un.atomicRMDir
      Pop $R0
      ${If} $R0 == 0
        ${Break}
      ${EndIf}
      DetailPrint "File busy during update ($R0), retry $R4/2..."
      Push ""
      Call un.restoreFiles
      ; un.restoreFiles 반환값(0)은 별도 레지스터($R1)로 받아 $R0(잠긴 파일 상태)를 덮어쓰지 않는다.
      Pop $R1
      !insertmacro OPRN_FORCE_STOP_PROCESSES
      Sleep 400
    ${LoopUntil} $R4 >= 2
    Pop $R1
    Pop $R4

    ${If} $R0 != 0
      ; 재시도 후에도 잠긴 파일이 있으면 업데이트를 깨뜨리지 않고 강제 격리 제거로 폴백
      DetailPrint "Fallback recovery cleanup for busy path: $R0"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    ${Else}
      SetOutPath $TEMP
      RMDir /r "$INSTDIR"
    ${EndIf}
  ${Else}
    ; 일반 제거 / 손상 복구 제거
    !insertmacro OPRN_FORCE_REMOVE_DIR "$INSTDIR"
    ${If} "$INSTDIR" != "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${APP_PACKAGE_NAME}"
    ${EndIf}
    ${If} "$INSTDIR" != "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}"
      !insertmacro OPRN_FORCE_REMOVE_DIR "$LOCALAPPDATA\Programs\${PRODUCT_FILENAME}"
    ${EndIf}

    !insertmacro OPRN_CLEAN_ARTIFACTS "$oprnPurgeData"
    !insertmacro OPRN_CLEAN_REGISTRY

    ${If} $oprnInteractiveUninstall == "1"
      ${If} $oprnCleanupIncomplete == "1"
        MessageBox MB_OK|MB_ICONEXCLAMATION|MB_TOPMOST|MB_SETFOREGROUND \
          "OPRN Studio 등록 정보는 제거되었지만 사용 중이던 일부 파일이 남아 있습니다.$\r$\n$\r$\nWindows를 다시 시작하거나 관리자 권한으로 복구 제거를 다시 실행해 주세요.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${ElseIf} $oprnNeedsReboot == "1"
        MessageBox MB_OK|MB_ICONINFORMATION|MB_TOPMOST|MB_SETFOREGROUND \
          "OPRN Studio 제거가 거의 완료되었습니다.$\r$\n$\r$\n사용 중이던 일부 파일은 Windows를 다시 시작하면 자동으로 정리됩니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${Else}
        MessageBox MB_OK|MB_ICONINFORMATION|MB_TOPMOST|MB_SETFOREGROUND \
          "OPRN Studio가 깔끔하게 제거되었습니다.$\r$\n(문서\OPRN Games 폴더의 게임 프로젝트는 그대로 보존되었습니다.)"
      ${EndIf}
    ${EndIf}
  ${EndIf}
!macroend
