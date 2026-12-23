#!/usr/bin/env python3
"""A small, polished terminal countdown launcher."""
from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from datetime import datetime, timedelta

VERSION = "1.0.5"
MAX_TITLE_CHARS = 40
MAX_MINUTES = 24 * 60
DURATION_RE = re.compile(r"^\s*(?:(\d+)\s*h)?\s*(?:(\d+)\s*m)?\s*$", re.I)


def clear() -> None:
    if sys.stdout.isatty():
        print("\033[2J\033[H", end="")


def color(code: str, text: str) -> str:
    return f"\033[{code}m{text}\033[0m" if sys.stdout.isatty() else text


def display_width(text: str) -> int:
    return sum(0 if unicodedata.combining(char) else 2 if unicodedata.east_asian_width(char) in {"W", "F"} else 1 for char in text)


def panel(title: str, lines: list[str], width: int = 58) -> None:
    print(color("38;5;75", "╭" + "─" * (width - 2) + "╮"))
    print(color("38;5;75", "│") + " " + color("1;97", title) + " " * max(0, width - display_width(title) - 3) + color("38;5;75", "│"))
    print(color("38;5;75", "├" + "─" * (width - 2) + "┤"))
    for line in lines:
        plain_len = display_width(re.sub(r"\x1b\[[0-9;]*m", "", line))
        print(color("38;5;75", "│") + " " + line + " " * max(0, width - plain_len - 3) + color("38;5;75", "│"))
    print(color("38;5;75", "╰" + "─" * (width - 2) + "╯"))


def parse_duration(value: str) -> int:
    match = DURATION_RE.fullmatch(value)
    if not match or not any(match.groups()):
        raise ValueError("예: 90m, 2h, 1h 30m 형식으로 입력해주세요.")
    hours, minutes = (int(x or 0) for x in match.groups())
    total = hours * 60 + minutes
    if not 1 <= total <= MAX_MINUTES:
        raise ValueError("설정 가능한 시간은 1분부터 24시간까지입니다.")
    return total


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    return input(f"  {color('38;5;110', prompt)}{suffix}\n  › ").strip() or default


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--countdown":
        from termdown.cli import main as termdown_main
        sys.argv = ["termdown", *sys.argv[2:]]
        return termdown_main()
    if len(sys.argv) > 1 and sys.argv[1] in {"--version", "-V"}:
        print(f"Deadline Timer {VERSION}")
        return 0

    while True:
        clear()
        print()
        panel("DEADLINE TIMER", [
            color("38;5;245", "A focused countdown for your next deadline."),
            "",
            color("38;5;110", "01") + "  Add a short title",
            color("38;5;110", "02") + "  Set a duration from 1 minute to 24 hours",
            color("38;5;110", "03") + "  Start the countdown",
        ])
        print()
        try:
            title = ask("TITLE · max 40 characters")
            if not title:
                raise ValueError("제목을 입력해주세요.")
            if len(title) > MAX_TITLE_CHARS:
                raise ValueError(f"제목은 {MAX_TITLE_CHARS}자 이하여야 합니다. 현재 {len(title)}자입니다.")
            duration = ask("DURATION · e.g. 90m, 2h, 1h 30m")
            minutes = parse_duration(duration)
        except EOFError:
            print("\n입력이 종료되어 타이머를 시작하지 않았습니다.")
            return 1
        except ValueError as exc:
            print("\n" + color("38;5;203", f"  입력 오류: {exc}"))
            input("  Enter를 눌러 다시 입력하세요.")
            continue
        break

    deadline = (datetime.now().astimezone() + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M %z")
    print()
    panel("READY", [
        f"제목       {color('1;97', title)}",
        f"남은 시간   {color('1;97', duration)}",
        f"종료 예정   {deadline}",
        "",
        color("38;5;245", "Q를 누르면 언제든 종료할 수 있습니다."),
    ])
    print()

    if getattr(sys, "frozen", False):
        command = [sys.executable, "--countdown", deadline, "--title", title]
    else:
        command = [sys.executable, "-m", "termdown", "--alt-format", "--no-bell", "--no-window-title", "--title", title, deadline]
    try:
        return subprocess.call(command)
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
