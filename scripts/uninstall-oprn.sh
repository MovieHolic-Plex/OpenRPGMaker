#!/usr/bin/env bash
# OPRN Studio macOS / Linux 복구 언인스톨러
#
# 손상된 앱 번들·캐시·업데이터 잔여 파일을 안전하게 정리한다.
# 사용자 게임 프로젝트 폴더(~/Documents/OPRN Games)는 어떤 옵션에서도 절대 삭제하지 않는다.
#
# 사용:
#   bash scripts/uninstall-oprn.sh [--purge] [--yes] [--dry-run] [--appimage /path/to/OPRN.Studio.AppImage]
set -euo pipefail

PURGE=0
YES=0
DRY_RUN=0
APPIMAGE_PATH=""

while (($# > 0)); do
  case "$1" in
    --purge|--delete-app-data) PURGE=1 ;;
    -y|--yes) YES=1 ;;
    --dry-run) DRY_RUN=1 ;;
    --appimage)
      shift
      if (($# == 0)) || [[ -z "${1:-}" ]]; then
        echo "--appimage 옵션에는 AppImage 파일 경로를 지정해야 합니다." >&2
        exit 2
      fi
      APPIMAGE_PATH="$1"
      ;;
    -h|--help)
      sed -n '2,10p' "$0"
      exit 0
      ;;
    *)
      echo "알 수 없는 옵션: $1" >&2
      exit 2
      ;;
  esac
  shift
done

OS="$(uname -s)"
if [[ "$OS" != "Darwin" && "$OS" != "Linux" ]]; then
  echo "이 스크립트는 macOS/Linux 전용입니다. Windows에서는 scripts/uninstall-oprn.ps1 또는 OPRN.Studio-Uninstaller.exe를 사용하세요." >&2
  exit 1
fi

if [[ -n "$APPIMAGE_PATH" ]]; then
  if [[ -d "$APPIMAGE_PATH" ]]; then
    echo "--appimage 경로는 디렉터리가 아니라 AppImage 파일이어야 합니다: $APPIMAGE_PATH" >&2
    exit 2
  fi
  if [[ -e "$APPIMAGE_PATH" && ! -f "$APPIMAGE_PATH" && ! -L "$APPIMAGE_PATH" ]]; then
    echo "--appimage 경로가 일반 파일이 아닙니다: $APPIMAGE_PATH" >&2
    exit 2
  fi
fi

is_protected_path() {
  local raw="${1%/}"
  [[ -z "$raw" || "$raw" == "/" || "$raw" == "$HOME" || "$raw" == "$HOME/Documents" ]] && return 0
  local protected="$HOME/Documents/OPRN Games/"
  local prefix="$raw/"
  if [[ "$protected" == "$prefix"* || "$prefix" == "$protected"* ]]; then
    return 0
  fi
  return 1
}

remove_path() {
  local target="$1"
  if is_protected_path "$target"; then
    return 0
  fi
  if [[ -e "$target" || -L "$target" ]]; then
    if (( DRY_RUN )); then
      echo "  [dry-run] 삭제 예정: $target"
    else
      chmod -R u+w "$target" 2>/dev/null || true
      rm -rf -- "$target"
      echo "  ✓ 삭제 완료: $target"
    fi
  fi
}

stop_matching_processes() {
  local pattern="$1"
  local pid
  # 현재 셸($$)과 부모 셸($PPID)은 절대 종료하지 않는다.
  while IFS= read -r pid; do
    [[ -z "$pid" || "$pid" == "$$" || "$pid" == "$PPID" ]] && continue
    kill "$pid" 2>/dev/null || true
  done < <(pgrep -f "$pattern" 2>/dev/null || true)
}

echo "=== OPRN Studio 복구 언인스톨러 ($OS) ==="
echo "※ $HOME/Documents/OPRN Games 폴더의 게임 프로젝트는 절대 삭제되지 않습니다."

if (( ! YES && ! DRY_RUN )); then
  if (( ! PURGE )); then
    printf "설정·캐시·설치된 AI 에이전트까지 완전 삭제할까요? [y=완전삭제(손상 복구 권장) / n=앱·캐시만 삭제 / c=취소]: "
    read -r ans
    case "$ans" in
      y|Y) PURGE=1 ;;
      n|N) PURGE=0 ;;
      *) echo "제거를 취소했습니다."; exit 0 ;;
    esac
  else
    printf "프로그램과 설정·캐시·에이전트를 모두 삭제합니다. 계속할까요? [y/N]: "
    read -r ans
    case "$ans" in
      y|Y) ;;
      *) echo "제거를 취소했습니다."; exit 0 ;;
    esac
  fi
fi

echo "[1/3] 실행 중인 OPRN Studio 프로세스 종료..."
if (( DRY_RUN )); then
  echo "  [dry-run] 프로세스 종료 생략"
else
  stop_matching_processes "OPRN Studio"
  stop_matching_processes "oprn-agent-mode-mcp.mjs"
  stop_matching_processes "dist-electron/ai-worker.mjs"
  sleep 0.4
fi

echo "[2/3] 앱 본체 및 업데이터 캐시 정리..."
if [[ "$OS" == "Darwin" ]]; then
  remove_path "/Applications/OPRN Studio.app"
  remove_path "$HOME/Applications/OPRN Studio.app"
  remove_path "$HOME/Library/Caches/com.oprn.studio"
  remove_path "$HOME/Library/Caches/com.oprn.studio.ShipIt"
  remove_path "$HOME/Library/Caches/oprn-updater"
  remove_path "$HOME/Library/Saved Application State/com.oprn.studio.savedState"
else
  if [[ -n "$APPIMAGE_PATH" && ! -d "$APPIMAGE_PATH" ]]; then
    if [[ -e "$APPIMAGE_PATH" || -L "$APPIMAGE_PATH" ]]; then
      if (( DRY_RUN )); then
        echo "  [dry-run] 삭제 예정 AppImage: $APPIMAGE_PATH"
      else
        rm -f -- "$APPIMAGE_PATH"
        echo "  ✓ 삭제 완료: $APPIMAGE_PATH"
      fi
    fi
  fi
  remove_path "${XDG_CACHE_HOME:-$HOME/.cache}/oprn-updater"
  shopt -s nullglob
  for desktop_file in "${XDG_DATA_HOME:-$HOME/.local/share}/applications"/*oprn*.desktop; do
    remove_path "$desktop_file"
  done
  for tmp_dir in /tmp/oprn-asset-browser-*; do
    remove_path "$tmp_dir"
  done
fi

echo "[3/3] 앱 데이터 정리..."
if (( PURGE )); then
  if [[ "$OS" == "Darwin" ]]; then
    remove_path "$HOME/Library/Application Support/OPRN Studio"
    remove_path "$HOME/Library/Application Support/oprn"
    remove_path "$HOME/Library/Preferences/com.oprn.studio.plist"
    remove_path "$HOME/Library/Logs/OPRN Studio"
  else
    remove_path "${XDG_CONFIG_HOME:-$HOME/.config}/OPRN Studio"
    remove_path "${XDG_CONFIG_HOME:-$HOME/.config}/oprn"
    remove_path "${XDG_DATA_HOME:-$HOME/.local/share}/OPRN Studio"
  fi
else
  echo "  (설정·캐시 유지 모드 — 완전 초기화가 필요하면 --purge 로 다시 실행하세요)"
fi

if (( DRY_RUN )); then
  echo "dry-run 완료 (실제 파일은 삭제되지 않았습니다)."
else
  echo "OPRN Studio 제거가 완료되었습니다."
fi
