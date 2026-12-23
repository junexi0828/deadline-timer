#!/usr/bin/env python3
"""A small, polished terminal countdown launcher."""
from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from datetime import datetime, timedelta

if sys.platform != "win32":
    try:
        import readline  # noqa: F401 - enables Unicode-aware terminal line editing
    except ImportError:
        pass

VERSION = "1.0.7"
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


def parse_duration(value: str, language: str) -> int:
    match = DURATION_RE.fullmatch(value)
    if not match or not any(match.groups()):
        message = "예: 90m, 2h, 1h 30m 형식으로 입력해주세요." if language == "ko" else "Use a format such as 90m, 2h, or 1h 30m."
        raise ValueError(message)
    hours, minutes = (int(x or 0) for x in match.groups())
    total = hours * 60 + minutes
    if not 1 <= total <= MAX_MINUTES:
        message = "설정 가능한 시간은 1분부터 24시간까지입니다." if language == "ko" else "Duration must be between 1 minute and 24 hours."
        raise ValueError(message)
    return total


def ask(prompt: str, default: str = "") -> str:
    suffix = f" [{default}]" if default else ""
    return input(f"  {color('38;5;110', prompt)}{suffix}\n  › ").strip() or default


def choose_language() -> str:
    while True:
        clear()
        print()
        panel("◷  마감 타이머 · DEADLINE TIMER", [
            "언어를 선택하세요 · Choose your language",
            "",
            color("38;5;110", "1") + "  한국어",
            color("38;5;110", "2") + "  English",
        ])
        choice = input("\n  언어 / Language [1/2] · Enter › ").strip()
        if choice in {"", "1"}:
            return "ko"
        if choice == "2":
            return "en"
        print("\n  1 또는 2를 입력해 주세요 · Please enter 1 or 2.")


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "--countdown":
        from termdown.cli import main as termdown_main
        sys.argv = ["termdown", *sys.argv[2:]]
        return termdown_main()
    if len(sys.argv) > 1 and sys.argv[1] in {"--version", "-V"}:
        print(f"Deadline Timer {VERSION}")
        return 0

    language = "ko"
    try:
        language = choose_language()
        while True:
            clear()
            print()
            if language == "ko":
                panel("◷  마감 타이머 · DEADLINE TIMER", [
                    color("38;5;245", "마감까지, 차분하게."),
                    "",
                    color("38;5;110", "01") + "  타이머 이름을 입력합니다",
                    color("38;5;110", "02") + "  1분부터 24시간까지 설정합니다",
                    color("38;5;110", "03") + "  카운트다운을 시작합니다",
                ])
                title_prompt, duration_prompt = "제목 · 최대 40자", "시간 · 예: 90m, 2h, 1h 30m"
            else:
                panel("◷  DEADLINE TIMER", [
                    color("38;5;245", "A calm countdown for your next deadline."),
                    "",
                    color("38;5;110", "01") + "  Enter a short timer title",
                    color("38;5;110", "02") + "  Set 1 minute to 24 hours",
                    color("38;5;110", "03") + "  Start the countdown",
                ])
                title_prompt, duration_prompt = "Title · up to 40 characters", "Duration · e.g. 90m, 2h, 1h 30m"
            print()
            try:
                title = ask(title_prompt)
                if not title:
                    raise ValueError("제목을 입력해주세요." if language == "ko" else "Enter a title.")
                if len(title) > MAX_TITLE_CHARS:
                    message = (f"제목은 {MAX_TITLE_CHARS}자 이하여야 합니다. 현재 {len(title)}자입니다."
                               if language == "ko" else f"Title must be {MAX_TITLE_CHARS} characters or fewer. Current length: {len(title)}.")
                    raise ValueError(message)
                duration = ask(duration_prompt)
                minutes = parse_duration(duration, language)
            except ValueError as exc:
                label = "입력 오류" if language == "ko" else "Input error"
                retry = "Enter를 눌러 다시 입력하세요." if language == "ko" else "Press Enter to try again."
                print("\n" + color("38;5;203", f"  {label}: {exc}"))
                input(f"  {retry}")
                continue
            break
    except EOFError:
        message = "입력이 종료되어 타이머를 시작하지 않았습니다." if language == "ko" else "Input ended; the timer was not started."
        print("\n" + message)
        return 1
    except KeyboardInterrupt:
        message = "입력을 취소했습니다." if language == "ko" else "Input cancelled."
        print("\n\n" + message)
        return 130

    deadline = (datetime.now().astimezone() + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M %z")
    print()
    if language == "ko":
        ready_title = "타이머 시작"
        ready_lines = [
            f"제목       {color('1;97', title)}",
            f"남은 시간   {color('1;97', duration)}",
            f"종료 예정   {deadline}",
            "",
            color("38;5;245", "q를 누르면 언제든 종료할 수 있습니다."),
        ]
    else:
        ready_title = "TIMER STARTING"
        ready_lines = [
            f"Title       {color('1;97', title)}",
            f"Duration    {color('1;97', duration)}",
            f"Ends at     {deadline}",
            "",
            color("38;5;245", "Press q to quit at any time."),
        ]
    panel(ready_title, ready_lines)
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
