import curses
import os
from queue import Empty, Queue
from sys import stdout
from threading import Lock, Thread
from time import sleep

from art import text2art

from .events import (
    INPUT_END,
    INPUT_EXIT,
    INPUT_LAP,
    INPUT_MINUS,
    INPUT_PAUSE,
    INPUT_PLUS,
    INPUT_RESET,
)
from .utils import pad_to_size, trim_block

TITLE_ART_FONTS = (
    "univers", "block2", "standard", "smallcaps", "small", "mini",
    "cybersmall", "minion", "small_fancy",
)
NUMBER_ART_FONTS = (
    "univers", "block2", "standard", "small", "mini", "minion",
    "cybersmall", "small_fancy",
)


def _unit_label_lines(text, width):
    if width <= 0 or text.count(":") != 3:
        return []
    rows = []
    spans = []
    for label, start in (("Day", 0), ("Hours", 3), ("Minutes", 6), ("Seconds", 9)):
        if len(label) > width:
            continue
        center = round(width * (start + 1.5) / len(text))
        left = max(0, min(width - len(label), center - len(label) // 2))
        right = left + len(label)
        row_index = 0
        while row_index < len(rows):
            if all(right < old_left or left > old_right for old_left, old_right in spans[row_index]):
                break
            row_index += 1
        if row_index == len(rows):
            rows.append([" "] * width)
            spans.append([])
        rows[row_index][left:right] = label
        spans[row_index].append((left, right - 1))
    return ["".join(row) for row in rows]


class Ui:
    def __init__(self, stdscr, args):
        self.curses_lock = Lock()
        self.input_queue = Queue()
        self.stdscr = stdscr
        self._args = args
        self._art_layout_cache = {}

        curses.use_default_colors()
        curses.init_pair(1, curses.COLOR_RED, -1)
        curses.init_pair(2, curses.COLOR_RED, curses.COLOR_RED)
        curses.init_pair(3, curses.COLOR_BLUE, -1)
        curses.init_pair(4, -1, curses.COLOR_RED)
        try:
            curses.curs_set(False)
        except curses.error:
            # fails on some terminals
            pass
        stdscr.timeout(0)  # Set timeout for getch/getkey to 0 (non-blocking)
        stdscr.nodelay(True)  # Set nodelay mode (also non-blocking)

    def draw_text(self, text, color=0, end=None):
        """
        Draws text in the given color. Duh.
        """

        title = self._args.title or ""
        end = end or ""

        if self._args.alt_format:
            fields = text.split(":")[-4:]
            fields = [field.zfill(2) for field in fields]
            text = ":".join(["00"] * (4 - len(fields)) + fields)

        # build a list of possible fallbacks in descending order of preference
        variants = [
            (title + "\n\n" + text + "\n\n" + end).strip("\n"),
            (title + "\n\n" + text).strip("\n"),
            text,
            "E",
        ]

        if not self._args.no_art:
            title_lines = title.splitlines()
            title_text = title_lines[0] if title_lines else ""
            subtitle = title_lines[1] if len(title_lines) > 1 else ""
            art_end = trim_block(text2art(end, font=self._args.font)) if end else ""
            y, x = self.stdscr.getmaxyx()
            chosen = None
            cache_key = (x, y, title_text, subtitle, self._args.alt_format, bool(end))
            cached_fonts = self._art_layout_cache.get(cache_key)
            candidates = [cached_fonts] if cached_fonts else [
                (title_font, number_font)
                for title_font in TITLE_ART_FONTS
                for number_font in NUMBER_ART_FONTS
            ]
            for title_font, number_font in candidates:
                art_title = trim_block(text2art(title_text, font=title_font)) if title_text else ""
                art_text = trim_block(text2art(text, font=number_font))
                labels = _unit_label_lines(text, max((len(line) for line in art_text.splitlines()), default=0)) if self._args.alt_format else []
                header = art_title
                if subtitle:
                    header = (header + "\n" if header else "") + subtitle
                parts = [part for part in (header, art_text + ("\n" + "\n".join(labels) if labels else ""), art_end) if part]
                variant = "\n\n".join(parts)
                lines = variant.splitlines()
                if len(lines) <= y and max((len(line) for line in lines), default=0) <= x:
                    chosen = variant
                    self._art_layout_cache[cache_key] = (title_font, number_font)
                    break
            if chosen is not None:
                variants = [chosen] + variants

        y, x = self.stdscr.getmaxyx()
        for variant in variants:
            variant_lines = variant.split("\n")
            if (
                len(variant_lines) > y
                or max(len(line) for line in variant_lines) > x
            ):
                # insstr() silently truncates lines that are too wide,
                # so we have to check ourselves whether this variant fits
                continue
            lines = pad_to_size(variant, x, y).rstrip("\n").split("\n")
            self.stdscr.erase()
            try:
                for i, line in enumerate(lines):
                    self.stdscr.insstr(i, 0, line, curses.color_pair(color))
            except Exception:
                continue
            else:
                break

        self.stdscr.refresh()

    def set_window_title(self, text):
        if not self._args.no_window_title:
            os.write(
                stdout.fileno(),
                "\033]2;{0}\007".format(text).encode(),
            )

    def start_input_thread(self):
        Thread(
            target=self._input_thread_body,
            daemon=True,
        ).start()

    def _input_thread_body(self):
        while True:
            keys = []
            with self.curses_lock:
                # Read every pending key at once so held keys (autorepeat)
                # don't pile up in the terminal's input buffer.
                while True:
                    try:
                        keys.append(self.stdscr.getkey())
                    except Exception:
                        break
            for key in keys:
                self._handle_key(key)
            sleep(0.01)

    def get_input_actions(self):
        """
        Blocks until at least one input action is available, then returns it
        along with all other actions that are already queued. This lets the
        caller apply a burst of events (e.g. from holding down a key) before
        redrawing just once.
        """
        actions = [self.input_queue.get()]
        while True:
            try:
                actions.append(self.input_queue.get_nowait())
            except Empty:
                return actions

    def _handle_key(self, key):
        if key in ("q", "Q"):
            self.input_queue.put(INPUT_EXIT)
        elif key == " ":
            self.input_queue.put(INPUT_PAUSE)
        elif key in ("e", "E"):
            self.input_queue.put(INPUT_END)
        elif key in ("r", "R"):
            self.input_queue.put(INPUT_RESET)
        elif key in ("l", "L"):
            self.input_queue.put(INPUT_LAP)
        elif key == "+":
            self.input_queue.put(INPUT_PLUS)
        elif key == "-":
            self.input_queue.put(INPUT_MINUS)
