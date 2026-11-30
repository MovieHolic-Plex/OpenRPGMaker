<#
.SYNOPSIS
  OPRN Studio Windows 복구 언인스톨러 (무설치·단독 PowerShell 스크립트)

.DESCRIPTION
  설치 폴더(%LOCALAPPDATA%\Programs\oprn)나 기본 Uninstall OPRN Studio.exe 가
  손상·유실·잠김 상태여도 OPRN Studio 를 안전하고 깨끗하게 제거합니다.
  사용자 게임 프로젝트 폴더(문서\OPRN Games)와 그 상위 경로는 절대 건드리지 않습니다.

.PARAMETER Purge
  앱 설정·캐시·IndexedDB·설치된 AI 에이전트(%APPDATA%\OPRN Studio, %LOCALAPPDATA%\OPRN Studio)까지 완전 삭제합니다.

.PARAMETER Yes
  확인 프롬프트 없이 바로 실행합니다.

.PARAMETER DryRun
  실제로 삭제하지 않고 삭제 대상 목록만 출력합니다.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\uninstall-oprn.ps1
  powershell -ExecutionPolicy Bypass -File scripts\uninstall-oprn.ps1 -Purge -Yes
#>
[CmdletBinding()]
param(
  [switch]$Purge,
  [switch]$Yes,
  [switch]$DryRun
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ProductName = 'OPRN Studio'
$AppPackageName = 'oprn'
$AppGuid = '0690da08-7a03-5d61-ad46-df8703f64cc8'

$InstallRegPath = "HKCU:\Software\$AppGuid"
$UninstallRegPath = "HKCU:\Software\Microsoft\Windows\CurrentVersion\Uninstall\$AppGuid"
$ProtocolRegPath = 'HKCU:\Software\Classes\oprn'

$NeedsReboot = $false
$CleanupIncomplete = $false
$RemainingPaths = New-Object System.Collections.Generic.List[string]

$DocumentsDir = [Environment]::GetFolderPath('MyDocuments')
$ProtectedProjectsDir = if ($DocumentsDir) { (Join-Path $DocumentsDir 'OPRN Games').TrimEnd('\') + '\' } else { '' }
$ProtectedRoots = @(
  $env:USERPROFILE,
  $DocumentsDir,
  $env:APPDATA,
  $env:LOCALAPPDATA,
  ([Environment]::GetFolderPath('Desktop')),
  $env:TEMP,
  (Join-Path $env:LOCALAPPDATA 'Programs')
) | Where-Object { $_ } | ForEach-Object { $_.TrimEnd('\') }

# MoveFileEx(MOVEFILE_DELAY_UNTIL_REBOOT = 4) — 잠긴 파일의 재부팅 후 자동 삭제 예약 (관리자 권한 필요)
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class OprnNativeMove {
  [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
  public static extern bool MoveFileEx(string lpExistingFileName, string lpNewFileName, int dwFlags);
}
"@ -ErrorAction SilentlyContinue

function Invoke-NativeQuiet {
  param([Parameter(Mandatory)][scriptblock]$Command)
  # Windows PowerShell 5.1 에서 $ErrorActionPreference = 'Stop' + 2>$null 조합이
  # 네이티브 명령의 stderr 를 종료 오류로 승격시키는 문제를 막는다.
  $prev = $ErrorActionPreference
  $ErrorActionPreference = 'Continue'
  try {
    & $Command
  } finally {
    $ErrorActionPreference = $prev
  }
}

function Test-IsProtectedPath {
  param([Parameter(Mandatory)][string]$Candidate)
  try {
    $full = [System.IO.Path]::GetFullPath($Candidate).TrimEnd('\')
  } catch {
    return $true
  }
  if ($full.Length -le 4) { return $true }
  foreach ($root in $ProtectedRoots) {
    if ($full.Equals($root, [System.StringComparison]::OrdinalIgnoreCase)) { return $true }
  }
  if ($ProtectedProjectsDir) {
    $candidatePrefix = $full + '\'
    if (
      $ProtectedProjectsDir.StartsWith($candidatePrefix, [System.StringComparison]::OrdinalIgnoreCase) -or
      $candidatePrefix.StartsWith($ProtectedProjectsDir, [System.StringComparison]::OrdinalIgnoreCase)
    ) {
      return $true
    }
  }
  return $false
}

function Schedule-DeleteOnReboot {
  param([Parameter(Mandatory)][string]$TargetPath)
  if (-not (Test-Path -LiteralPath $TargetPath)) { return $true }
  $allOk = $true
  $lastWin32Error = 0
  Get-ChildItem -LiteralPath $TargetPath -Recurse -Force -ErrorAction SilentlyContinue |
    Sort-Object { $_.FullName.Length } -Descending |
    ForEach-Object {
      if (-not [OprnNativeMove]::MoveFileEx($_.FullName, $null, 4)) {
        $allOk = $false
        $lastWin32Error = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
      }
    }
  if (-not [OprnNativeMove]::MoveFileEx($TargetPath, $null, 4)) {
    $allOk = $false
    $lastWin32Error = [System.Runtime.InteropServices.Marshal]::GetLastWin32Error()
  }
  if ($allOk) {
    $script:NeedsReboot = $true
    return $true
  }
  $script:CleanupIncomplete = $true
  $script:RemainingPaths.Add($TargetPath)
  Write-Host "  ✗ 재부팅 삭제 예약 실패 (Win32 error $lastWin32Error — 관리자 권한 필요): $TargetPath" -ForegroundColor Red
  return $false
}

function Stop-OprnProcesses {
  param([string[]]$Roots)
  Write-Host '[1/5] 실행 중인 OPRN Studio 및 관련 워커 프로세스 종료...' -ForegroundColor Cyan
  if ($DryRun) {
    Write-Host '  (DryRun) taskkill 및 경로 기반 프로세스 종료 생략'
    return
  }

  Invoke-NativeQuiet { $null = & "$env:SystemRoot\System32\taskkill.exe" /F /T /IM "$ProductName.exe" 2>$null }
  $validRoots = @(
    $Roots |
      Where-Object { $_ -and $_.Length -gt 4 } |
      ForEach-Object { $_.TrimEnd('\') + '\' } |
      Select-Object -Unique
  )
  $myPid = $PID
  Get-CimInstance Win32_Process -ErrorAction SilentlyContinue |
    Where-Object { $_.ProcessId -ne $myPid -and $_.ExecutablePath } |
    ForEach-Object {
      $exePath = $_.ExecutablePath
      foreach ($root in $validRoots) {
        if ($exePath.StartsWith($root, [System.StringComparison]::OrdinalIgnoreCase)) {
          Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue
          break
        }
      }
    }
  Start-Sleep -Milliseconds 400
}

function Remove-DirReliably {
  param([Parameter(Mandatory)][string]$Path, [string[]]$ProcessRoots)
  if (-not $Path -or (Test-IsProtectedPath -Candidate $Path)) {
    if ($Path) {
      Write-Host "  ⊘ 보호된 경로는 건너뜀: $Path" -ForegroundColor DarkYellow
    }
    return
  }
  if (-not (Test-Path -LiteralPath $Path)) { return }

  if ($DryRun) {
    Write-Host "  [DryRun] 삭제 예정 폴더: $Path" -ForegroundColor Yellow
    return
  }

  for ($attempt = 1; $attempt -le 5; $attempt++) {
    try {
      Invoke-NativeQuiet { $null = & "$env:SystemRoot\System32\attrib.exe" -R -H -S "$Path\*.*" /S /D 2>$null }
      Remove-Item -LiteralPath $Path -Recurse -Force -ErrorAction Stop
      if (-not (Test-Path -LiteralPath $Path)) {
        Write-Host "  ✓ 삭제 완료: $Path" -ForegroundColor Green
        return
      }
    } catch {
      if ($attempt -lt 5) {
        Write-Host "  … 잠긴 파일 해제 재시도 ($attempt/5): $Path" -ForegroundColor DarkYellow
        Stop-OprnProcesses -Roots $ProcessRoots
        Start-Sleep -Milliseconds 500
      }
    }
  }

  if (Test-Path -LiteralPath $Path) {
    $pendingDir = Join-Path $env:TEMP ("oprn-uninstall-pending-" + [Environment]::TickCount)
    try {
      Move-Item -LiteralPath $Path -Destination $pendingDir -Force -ErrorAction Stop
      if (Schedule-DeleteOnReboot -TargetPath $pendingDir) {
        Write-Host "  ⚠ 잠긴 폴더를 임시 경로로 격리하고 재부팅 시 삭제 예약함: $Path" -ForegroundColor Yellow
      } else {
        Write-Host "  ⚠ 잠긴 폴더를 임시 경로로 격리했습니다(수동 삭제 또는 관리자 재실행 필요): $pendingDir" -ForegroundColor Yellow
      }
    } catch {
      if (Schedule-DeleteOnReboot -TargetPath $Path) {
        Write-Host "  ⚠ 잠긴 폴더의 재부팅 시 삭제를 예약함: $Path" -ForegroundColor Yellow
      }
    }
  }
}

# 레지스트리에서 설치 정보 읽기 (손상·누락이어도 진행)
$RegInstallLocation = ''
$RegShortcutName = ''
$RegMenuDirectory = ''
if (Test-Path -LiteralPath $InstallRegPath) {
  $regProps = Get-ItemProperty -LiteralPath $InstallRegPath -ErrorAction SilentlyContinue
  if ($regProps) {
    if ($regProps.PSObject.Properties['InstallLocation']) { $RegInstallLocation = [string]$regProps.InstallLocation }
    if ($regProps.PSObject.Properties['ShortcutName']) { $RegShortcutName = [string]$regProps.ShortcutName }
    if ($regProps.PSObject.Properties['MenuDirectory']) { $RegMenuDirectory = [string]$regProps.MenuDirectory }
  }
}

$InstallDirs = @(
  $RegInstallLocation,
  (Join-Path $env:LOCALAPPDATA "Programs\$AppPackageName"),
  (Join-Path $env:LOCALAPPDATA "Programs\$ProductName")
) | Where-Object { $_ -and -not (Test-IsProtectedPath -Candidate $_) } | Select-Object -Unique

$ProcessRoots = @($InstallDirs) + @(
  (Join-Path $env:LOCALAPPDATA "$ProductName\agents")
)

Write-Host ''
Write-Host "=== $ProductName 복구 언인스톨러 ===" -ForegroundColor Cyan
Write-Host '※ 문서\OPRN Games 폴더의 사용자 프로젝트는 절대 삭제되지 않습니다.' -ForegroundColor Gray

if (-not $Yes -and -not $DryRun) {
  if (-not $Purge) {
    $answer = Read-Host '설정·캐시·설치된 AI 에이전트까지 완전 삭제할까요? [Y=완전삭제(손상 복구 권장) / N=앱만 삭제 / C=취소]'
    switch -Regex ($answer.Trim()) {
      '^[Yy]$' { $Purge = $true }
      '^[Nn]$' { $Purge = $false }
      default {
        Write-Host '제거를 취소했습니다.' -ForegroundColor Yellow
        exit 0
      }
    }
  } else {
    $confirm = Read-Host '프로그램과 앱 설정·캐시·에이전트를 모두 삭제합니다. 계속할까요? [Y/N]'
    if ($confirm.Trim() -notmatch '^[Yy]$') {
      Write-Host '제거를 취소했습니다.' -ForegroundColor Yellow
      exit 0
    }
  }
}

# 1. 프로세스 종료
Stop-OprnProcesses -Roots $ProcessRoots

# 2. 설치 폴더 정리
Write-Host '[2/5] 설치 폴더 정리...' -ForegroundColor Cyan
foreach ($dir in $InstallDirs) {
  Remove-DirReliably -Path $dir -ProcessRoots $ProcessRoots
}

# 3. 업데이터 캐시·임시 폴더 및 선택 앱 데이터 정리
Write-Host '[3/5] 업데이터 캐시 및 임시 파일 정리...' -ForegroundColor Cyan
Remove-DirReliably -Path (Join-Path $env:LOCALAPPDATA "$AppPackageName-updater") -ProcessRoots $ProcessRoots
Get-ChildItem -LiteralPath $env:TEMP -Directory -Filter 'oprn-asset-browser-*' -ErrorAction SilentlyContinue |
  ForEach-Object { Remove-DirReliably -Path $_.FullName -ProcessRoots $ProcessRoots }

if ($Purge) {
  Write-Host '  (완전 삭제) 설정·캐시·에이전트 폴더 정리 중...' -ForegroundColor Cyan
  Remove-DirReliably -Path (Join-Path $env:APPDATA $ProductName) -ProcessRoots $ProcessRoots
  Remove-DirReliably -Path (Join-Path $env:APPDATA $AppPackageName) -ProcessRoots $ProcessRoots
  Remove-DirReliably -Path (Join-Path $env:LOCALAPPDATA $ProductName) -ProcessRoots $ProcessRoots
}

# 4. 바로 가기 정리
Write-Host '[4/5] 바탕화면·시작 메뉴 바로 가기 정리...' -ForegroundColor Cyan
$DesktopDir = [Environment]::GetFolderPath('Desktop')
$StartMenuPrograms = [Environment]::GetFolderPath('Programs')
$ShortcutNames = @($ProductName, $RegShortcutName) | Where-Object { $_ } | Select-Object -Unique
foreach ($name in $ShortcutNames) {
  $candidates = @(
    (Join-Path $DesktopDir "$name.lnk"),
    (Join-Path $StartMenuPrograms "$name.lnk"),
    (Join-Path $StartMenuPrograms "$name\$name.lnk")
  )
  if ($RegMenuDirectory) {
    $candidates += (Join-Path $StartMenuPrograms "$RegMenuDirectory\$name.lnk")
  }
  foreach ($lnk in ($candidates | Select-Object -Unique)) {
    if (Test-Path -LiteralPath $lnk) {
      if ($DryRun) {
        Write-Host "  [DryRun] 삭제 예정 바로 가기: $lnk" -ForegroundColor Yellow
      } else {
        Remove-Item -LiteralPath $lnk -Force -ErrorAction SilentlyContinue
        Write-Host "  ✓ 바로 가기 삭제: $lnk" -ForegroundColor Green
      }
    }
  }
}

# 5. 레지스트리 및 oprn:// 프로토콜 정리
Write-Host '[5/5] 레지스트리 및 oprn:// 프로토콜 정리...' -ForegroundColor Cyan
foreach ($regPath in @($UninstallRegPath, $InstallRegPath, $ProtocolRegPath)) {
  if (Test-Path -LiteralPath $regPath) {
    if ($DryRun) {
      Write-Host "  [DryRun] 삭제 예정 레지스트리: $regPath" -ForegroundColor Yellow
    } else {
      Remove-Item -LiteralPath $regPath -Recurse -Force -ErrorAction SilentlyContinue
      Write-Host "  ✓ 레지스트리 삭제: $regPath" -ForegroundColor Green
    }
  }
}

Write-Host ''
if ($DryRun) {
  Write-Host 'DryRun 완료 (실제 파일은 삭제되지 않았습니다).' -ForegroundColor Yellow
} elseif ($CleanupIncomplete) {
  Write-Host "$ProductName 등록 정보는 제거되었지만 잠긴 파일 일부가 남았습니다:" -ForegroundColor Red
  foreach ($p in $RemainingPaths) { Write-Host "  - $p" -ForegroundColor Red }
  Write-Host '관리자 권한 PowerShell 에서 이 스크립트를 다시 실행하거나 Windows 재부팅 후 위 경로를 삭제해 주세요.' -ForegroundColor Yellow
  Write-Host '(문서\OPRN Games 폴더의 사용자 프로젝트는 그대로 보존되었습니다.)' -ForegroundColor Gray
  exit 1
} elseif ($NeedsReboot) {
  Write-Host "$ProductName 복구 제거가 거의 완료되었습니다." -ForegroundColor Yellow
  Write-Host '사용 중이던 일부 파일은 Windows 재부팅 시 자동으로 삭제됩니다.' -ForegroundColor Yellow
} else {
  Write-Host "$ProductName가 깔끔하게 제거되었습니다." -ForegroundColor Green
}
Write-Host '(문서\OPRN Games 폴더의 사용자 프로젝트는 그대로 보존되었습니다.)' -ForegroundColor Gray
