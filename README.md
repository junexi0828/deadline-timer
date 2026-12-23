<div align="center">

# Deadline Timer

<img src="assets/deadline-timer.svg" alt="Deadline Timer 로고" width="96">

**마감까지, 차분하게.**<br>
A focused countdown for your next deadline.

[Download](https://github.com/junexi0828/deadline-timer/releases/latest) · [Source](https://github.com/junexi0828/deadline-timer) · [GPL-3.0-only](LICENSE)

</div>

> **Open-source licenses · 오픈소스 라이선스**<br>
> **Project · [GPL-3.0-only](LICENSE)** — applies to Deadline Timer and bundled [termdown](https://github.com/trehn/termdown).<br>
> **Runtime** — [art](https://github.com/sepandhaghighi/art) · MIT; [Pillow](https://github.com/python-pillow/Pillow) · MIT-CMU; [python-dateutil](https://github.com/dateutil/dateutil) · Apache-2.0 / BSD-3-Clause; [windows-curses](https://pypi.org/project/windows-curses/) · PSF-2.0 (Windows only).<br>
> **Build tools** — [Hatchling](https://pypi.org/project/hatchling/) · MIT; [PyInstaller](https://www.pyinstaller.org/en/stable/license.html) · GPL-2.0-or-later with bootloader exception.

<details open>
<summary><strong>한국어</strong></summary>

## 빠른 시작

[최신 릴리스](https://github.com/junexi0828/deadline-timer/releases/latest)에서 운영체제에 맞는 파일을 받으세요.

| 시스템 | 파일 |
| --- | --- |
| Windows x64 | `deadline-timer-windows-x64.exe` |
| macOS Apple Silicon | `deadline-timer-macos-arm64` |
| macOS Intel | `deadline-timer-macos-x64` |
| Linux x64 | `deadline-timer-linux-x64` |

macOS에서는 `deadline-timer-macos-install.command` 설치 도우미도 함께 받으세요. Terminal을 열고 `bash `를 입력한 다음 설치 도우미 파일을 Terminal 창으로 끌어 놓고 Return을 누르면 안내 창이 열립니다. 도우미 자체가 Finder에서 차단되더라도 이 방법으로 실행할 수 있습니다. 안내 창에서 계속을 선택하고, 같은 릴리스에서 받은 Mac용 타이머 파일을 고르면 됩니다. 도우미는 선택한 파일에만 실행 권한을 주고 다운로드 격리 표시를 지운 뒤 실행합니다. 관리자 암호와 시스템 전체 보안 설정 변경은 필요하지 않습니다. 시작 화면에서 한국어 또는 English를 선택할 수 있습니다.

실행하면 제목과 시간을 입력합니다. 시간은 `90m`, `2h`, `1h 30m`처럼 입력할 수 있고, 범위는 1분부터 24시간입니다. 카운트다운 중 `q`를 누르면 종료합니다.

## 소스에서 실행

Python 3.10 이상이 필요합니다.

macOS · Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e . pyinstaller
python launcher.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e . pyinstaller
python launcher.py
```

macOS에서는 초기 설정 후 `run.command`로 실행할 수도 있습니다.

## 실행파일 빌드

대상 운영체제에서 빌드해야 합니다. PyInstaller는 다른 운영체제용 실행파일을 교차 빌드하지 않습니다.

macOS · Linux:

```sh
./build.sh
```

Windows PowerShell:

```powershell
python -m PyInstaller --clean --noconfirm --onefile --console --icon assets/deadline-timer.ico --version-file assets/windows-version.txt --name deadline-timer launcher.py
```

빌드 결과는 `dist/`에 생성됩니다.

</details>

<details>
<summary><strong>English</strong></summary>

## Get started

Download the file for your platform from [the latest release](https://github.com/junexi0828/deadline-timer/releases/latest).

| Platform | File |
| --- | --- |
| Windows x64 | `deadline-timer-windows-x64.exe` |
| macOS Apple Silicon | `deadline-timer-macos-arm64` |
| macOS Intel | `deadline-timer-macos-x64` |
| Linux x64 | `deadline-timer-linux-x64` |

On macOS, download `deadline-timer-macos-install.command` too. Open Terminal, type `bash `, drag the helper into the Terminal window, and press Return to open its guided dialog. This also works if Finder blocks the helper. Choose Continue, then select the Mac timer binary from the same release. The helper changes only the selected file: it grants execute permission, removes its download quarantine flag, and launches it. No administrator password or system-wide security change is required. Choose Korean or English on the startup screen.

Choose Korean or English on the startup screen, then enter a title and duration. Use `90m`, `2h`, or `1h 30m`; the supported range is 1 minute to 24 hours. Press `q` to quit the countdown.

## Run from source

Requires Python 3.10 or newer.

macOS · Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e . pyinstaller
python launcher.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e . pyinstaller
python launcher.py
```

On macOS, you can also launch `run.command` after setup.

## Build a standalone executable

Build on the target operating system. PyInstaller does not cross-compile for another OS.

macOS · Linux:

```sh
./build.sh
```

Windows PowerShell:

```powershell
python -m PyInstaller --clean --noconfirm --onefile --console --icon assets/deadline-timer.ico --version-file assets/windows-version.txt --name deadline-timer launcher.py
```

The executable is created in `dist/`.

</details>

<p align="center"><sub>Offline by design · No account · No configuration</sub></p>
