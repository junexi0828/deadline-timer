# Deadline Timer

A quiet, polished countdown for focused work. Enter a title and a duration, then get a large terminal timer. No account, network, or configuration file.

## Download

Get the ready-to-run build for your system from [Releases](https://github.com/junexi0828/deadline-timer/releases/latest). Choose the matching Windows, macOS, or Linux file.

## Run from source

Requires Python 3.10+.

```sh
python -m venv .venv
. .venv/bin/activate       # Windows: .venv\\Scripts\\activate
python -m pip install -e . pyinstaller
python launcher.py
```

Or run `run.command` on macOS after setup. The launcher asks for a title (up to 40 Unicode characters) and a duration from 1 minute to 24 hours (`90m`, `2h`, `1h 30m`). Press `q` in the countdown to exit.

## Build a standalone executable

Build on the target operating system with Python 3.10+ and PyInstaller:

```sh
python -m pip install -e . pyinstaller
./build.sh                    # macOS/Linux
```

Windows PowerShell:

```powershell
py -m pip install -e . pyinstaller
py -m PyInstaller --clean --noconfirm --onefile --console --name deadline-timer launcher.py
```

The output is `dist/deadline-timer` on macOS/Linux or `dist/deadline-timer.exe` on Windows. PyInstaller does not cross-compile: build and smoke-check each release on its target OS. The source launcher is cross-platform; the binary is platform-specific.

## Design

Minimal monochrome frame, one restrained blue accent, short prompts, clear validation, large readable countdown. The launcher uses Python's standard library; the bundled countdown uses [termdown](https://github.com/trehn/termdown).

## License

This distribution is licensed under GPL-3.0-only. It includes and adapts [termdown](https://github.com/trehn/termdown), copyright Torsten Rehn; see [LICENSE](LICENSE). The complete source is included in this repository.
