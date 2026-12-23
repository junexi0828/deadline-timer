#!/bin/bash
set -euo pipefail

target="$(osascript <<'APPLESCRIPT'
display dialog "마감 타이머 설치 도우미\n\n이 배포 파일은 Apple 개발자 서명과 공증을 받지 않았습니다. 계속하면 선택한 타이머 파일 하나에만 실행 권한을 부여하고 다운로드 격리 표시를 제거한 뒤 실행합니다. 관리자 암호는 필요하지 않습니다.\n\nGitHub 릴리스에서 받은 deadline-timer-macos 파일만 선택하세요. 이 작업은 macOS의 전역 보안 설정을 바꾸지 않습니다." with title "마감 타이머 설치" buttons {"취소", "계속"} default button "취소" with icon caution
set targetFile to choose file with prompt "GitHub 릴리스에서 받은 deadline-timer-macos 파일을 선택하세요:"
return POSIX path of targetFile
APPLESCRIPT
)"

if [[ ! -f "$target" ]]; then
  osascript -e 'display alert "파일을 찾지 못했습니다." message "다운로드한 deadline-timer-macos 파일을 다시 선택해 주세요."'
  exit 1
fi

arch_info="$(/usr/bin/file "$target")"
case "$(uname -m)" in
  arm64)
    if [[ "$arch_info" != *arm64* ]]; then
      osascript -e 'display alert "이 Mac과 맞지 않는 파일입니다." message "Apple Silicon용 deadline-timer-macos-arm64 파일을 선택해 주세요."'
      exit 1
    fi
    ;;
  x86_64)
    if [[ "$arch_info" != *x86_64* ]]; then
      osascript -e 'display alert "이 Mac과 맞지 않는 파일입니다." message "Intel용 deadline-timer-macos-x64 파일을 선택해 주세요."'
      exit 1
    fi
    ;;
esac

/bin/chmod u+x "$target"
/usr/bin/xattr -d com.apple.quarantine "$target" 2>/dev/null || true
osascript -e 'display notification "선택한 타이머 파일을 실행합니다." with title "마감 타이머"'
exec "$target"
