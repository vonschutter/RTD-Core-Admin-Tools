#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  support_menu.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      RTD terminal views. Bash supplies the catalog, widget data and all workers.
#:: Value:        Keep navigation independent of the privileged commands.
#:: Usage:        Start from the support tool in an interactive terminal.
#:: Examples:     rtd-simple-support-tool --manual
#:: Dependencies: Python 3, curses and the Bash support launcher.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""RTD terminal views. Bash supplies the catalog, widget data and all workers."""

import curses
import errno
import fcntl
import os
from pathlib import Path
import pty
import re
import select
import socket
import struct
import sys
import termios
import textwrap
import unicodedata


ENTER = (10, 13, curses.KEY_ENTER)
BACK = (27, curses.KEY_LEFT, curses.KEY_BACKSPACE, 127, 8)
ANSI = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|\\Z[0-9bnrBuUR]")

# Short contextual hints for the focused row, not a second list of actions.
HINTS = {
    "info": "Inspect hardware, storage, network location and operating system details.",
    "monitor": "Launch a live monitor or follow the kernel and system logs.",
    "services": "Inspect status, start or stop services and change their boot settings.",
    "users": "Find a local account, view its groups, change its password or delete it.",
    "groups": "Review explicit and primary group members or delete a local group.",
    "new_user": "Create a local account with a home directory.",
    "new_group": "Create a local group on this host.",
    "packages": "Search the package catalog, inspect details, install or remove software.",
    "update": "Choose which package sources to update and review the results.",
    "update_all": "Watch live package output and answer prompts for native, Snap and Flatpak updates.",
    "terminal": "Choose command-line programs to install.",
    "ppa": "Inspect packages from Ubuntu personal package archives.",
    "cleanup": "Review the cleanup prompt before removing unused repositories.",
    "fonts": "Remove font packages listed in the RTD configuration.",
    "upgrade": "An operating system upgrade can interrupt SSH and restart the host.",
    "sec_overview": "Read local security status without installing tools or changing the machine.",
    "sec_firewall": "Review rules or grant temporary access from a trusted source. No policy resets.",
    "sec_hardening": "Choose a host profile and review local settings and recommendations.",
    "sec_av": "Scan without changing files by default. Quarantine requires separate consent.",
    "sec_patches": "Check cached distribution advisories. Empty results do not prove all fixes are installed.",
    "sec_ssh": "Test a change with automatic rollback. Keep a second connection available.",
    "sec_accounts": "Review local login shells, UID 0 accounts and privileged group members.",
    "sec_logs": "See logins, failed authentication and audit records. Esc stops the live view.",
    "sec_bans": "Review active jails, start Fail2Ban or unban a trusted address.",
    "sec_integrity": "Compare system configuration with an approved local baseline.",
    "sec_disks": "Inspect encrypted mappings and mount points without changing keys.",
    "sec_schedule": "Manage systemd timers and review the last private reports.",
    "sec_export": "Save a private text, JSON or HTML report without host identifiers or raw logs.",
    "sec_history": "Review changes made by the RTD security worker.",
    "password": "Follow the system password prompts. Your input stays hidden.",
    "breach": "Check a proposed password against the online breach database.",
    "disk_key": "Select a LUKS device and change its unlock passphrase.",
    "vms": "Open the RTD VM Tool for deployment, templates and maintenance.",
    "server": "Choose a server operating system for an installation image.",
    "desktop": "Choose a desktop operating system for an installation image.",
    "manual": "Read the offline guide. Press ? on any main menu item to jump to its instructions.",
    "reconnect": "Learn how to rejoin your running session after a disconnect.",
    "about": "View the tool version, startup options and session information.",
}


def clean(text):
    """Normalize terminal text before rendering."""
    return ANSI.sub("", text).replace(r"\n", "\n").expandtabs(4)


def stream_text(data):
    """CR redraws one progress line. CRLF (including PTY output) completes it."""
    text = ANSI.sub("", data.decode(errors="replace"))
    return "\n".join(line.rstrip("\r").rsplit("\r", 1)[-1] for line in text.split("\n")).expandtabs(4)


def size_console(fd, rows, columns):
    """Update the child terminal dimensions."""
    # Give line-oriented tools the dimensions of the output area, not 0x0.
    size = struct.pack("HHHH", max(1, rows - 8), max(1, min(columns, 112) - 4), 0, 0)
    fcntl.ioctl(fd, termios.TIOCSWINSZ, size)


def fit(text, width):
    """Clip by terminal cells, keeping double-width glyphs off the border."""
    result = []

    for char in text:
        if not char.isprintable():
            char = " "
        width -= 2 if unicodedata.east_asian_width(char) in "WF" else 1
        if width < 0:
            break
        result.append(char)

    return "".join(result)


def move(key, index, length, page):
    """Reposition the active selection within its bounds."""
    if key == curses.KEY_HOME:
        return 0
    if key == curses.KEY_END:
        return length - 1
    step = {curses.KEY_UP: -1, curses.KEY_DOWN: 1,
            curses.KEY_PPAGE: -page, curses.KEY_NPAGE: page}.get(key, 0)
    return max(0, min(length - 1, index + step))


def manual_blocks(text):
    """Keep the text usable in less, but reflow its paragraphs for narrow panes."""

    for block in re.split(r"\n\s*\n", text.strip()):
        heading = re.fullmatch(r"(#{1,3}) (.+)", block)
        if heading:
            yield len(heading[1]), heading[2]
        else:
            yield 0, " ".join(block.splitlines())


class ManualSection:
    """One heading, its own paragraphs and the links to its immediate children."""

    def __init__(self, title, parent=None):
        """Initialize the navigation model."""
        self.title = title
        self.parent = parent
        self.depth = parent.depth + 1 if parent else 0
        self.children = []
        self.paragraphs = []
        if parent:
            parent.children.append(self)

    def parents(self):
        """Collect the ancestor entries of a menu item."""
        node = self.parent

        while node:
            yield node
            node = node.parent


def manual_sections(text):
    """Split the support manual into navigable sections."""
    # The introduction goes straight from # to ###, so use the nearest
    # lower-level heading rather than assuming every level is present.
    sections, stack = [], []

    for level, text in manual_blocks(text):
        if not level:
            if stack:
                stack[-1][1].paragraphs.append(text)
            continue

        while stack and stack[-1][0] >= level:
            stack.pop()

        section = ManualSection(text, stack[-1][1] if stack else None)
        stack.append((level, section))
        sections.append(section)

    return sections


class Terminal:
    def __init__(self, screen):
        """Initialize the curses view and its navigation state."""
        self.screen = screen
        self.host = socket.gethostname()
        try:
            curses.curs_set(0)
        except curses.error:
            pass
        self.body, self.dim, self.accent = 0, curses.A_DIM, curses.A_BOLD
        self.active, self.pinned, self.banner = curses.A_REVERSE, curses.A_BOLD, curses.A_REVERSE
        if curses.has_colors() and curses.COLORS >= 8 and curses.COLOR_PAIRS >= 7:
            # Navy background, slate panels, mint focus. Keep a high-contrast
            # palette for the eight colours available in older screen sessions.
            palette = ([(253, 234), (246, 234), (80, 234), (233, 80), (123, 24), (231, 24)]
                       if curses.COLORS >= 256 else
                       [(7, 0), (7, 0), (6, 0), (0, 6), (6, 4), (7, 4)])

            for number, (fg, bg) in enumerate(palette, 1):
                curses.init_pair(number, fg, bg)

            self.body, self.dim, self.accent, self.active, self.pinned, self.banner = (
                curses.color_pair(i) for i in range(1, 7))
        screen.bkgd(" ", self.body)

    def put(self, y, x, text, style=0, width=None):
        """Draw a clipped string at the requested position."""
        h, w = self.screen.getmaxyx()
        if y >= h or x >= w or y < 0:
            return
        size = min(w - x, width if width is not None else w - x)
        if size > 0:
            try:
                self.screen.addstr(y, x, fit(text, size), style)
            except curses.error:
                pass  # The window may have resized between getmaxyx and addstr.

    def bar(self, y, x, width, text, style):
        """Render a highlighted terminal row."""
        self.put(y, x, " " * width, style)
        self.put(y, x, text, style, width)

    def output_line(self, y, line, offset=0):
        """Write one line of command output."""
        if line in ("== Native packages ==", "== Snap applications ==", "== Flatpak applications =="):
            self.put(y, self.left + 2, line[3:-3][offset:], self.accent | curses.A_BOLD, self.width - 4)
        else:
            self.put(y, self.left + 2, line[offset:], self.body, self.width - 4)

    def frame(self, title, hints):
        """Draw the view heading and keyboard hints."""
        screen = self.screen
        self.h, self.w = screen.getmaxyx()
        screen.erase()
        self.left = max(0, (self.w - 112) // 2)
        self.width = min(112, self.w)
        self.bottom = self.h - 3
        self.bar(0, 0, self.w, "", self.banner)
        self.put(0, self.left + 2, "RTD  /  Simple Support", self.banner | curses.A_BOLD)
        host = self.host[:max(0, self.width - 30)]
        self.put(0, self.left + self.width - len(host) - 2, host, self.banner)
        self.put(2, self.left + 2, title, self.accent | curses.A_BOLD, self.width - 4)
        self.put(self.h - 2, self.left + 2, "─" * (self.width - 4), self.dim)
        self.put(self.h - 1, self.left + 2, hints, self.dim, self.width - 4)

    def rows(self, labels, index, left, width, top=4, focus=True):
        """Calculate the available list area."""
        capacity = max(1, self.bottom - top)
        first = max(0, min(index - capacity // 2, len(labels) - capacity))

        for i in range(first, min(first + capacity, len(labels))):
            selected = i == index
            style = (self.active | curses.A_BOLD if focus else self.pinned) if selected else self.body
            mark = " › " if selected and focus else " · " if selected else "   "
            self.bar(top + i - first, left, width, mark + labels[i], style)

        if len(labels) > capacity:
            self.put(self.bottom, left, f"   {index + 1} / {len(labels)}", self.dim)
        return capacity

    def home(self, previous, entries):
        """Display the support categories."""
        categories, actions = [], []
        category = action = 0

        for tag, label in zip(entries[::2], entries[1::2]):
            if tag.startswith("@"):
                categories.append(label)
                actions.append([])
            else:
                if tag == previous:
                    category, action = len(categories) - 1, len(actions[-1])
                actions[-1].append((tag, label))

        focused = bool(previous)

        while True:
            wide = self.screen.getmaxyx()[1] >= 72
            self.frame("CATEGORIES" if wide or not focused else categories[category],
                       "↑↓ Move   ←→ / Tab Switch   Enter Open   ? Manual   Esc Back   Q Quit"
                       if wide else "↑↓ Move  Enter Open  ? Help  Q Quit")
            left = self.left + 2
            if wide:
                self.put(2, left + 27, f"ACTIONS  /  {len(actions[category])}", self.accent | curses.A_BOLD)

                for y in range(2, self.bottom - 2 if self.h >= 18 else self.bottom + 1):
                    self.put(y, left + 24, "│", self.dim)

            if wide or not focused:
                page = self.rows(categories, category, left, 22 if wide else self.width - 4, focus=not focused)
            if wide or focused:
                offset = 27 if wide else 0
                page = self.rows([label for _, label in actions[category]], action,
                                 left + offset, self.width - offset - 4, focus=focused)
                if self.h >= 18:
                    hint = HINTS.get(actions[category][action][0], "")

                    for i, line in enumerate(textwrap.wrap(hint, self.width - 6)[:2]):
                        self.put(self.bottom - 1 + i, left + 1, line, self.accent)

            key = self.screen.getch()
            if key in (ord("?"), curses.KEY_F1):
                label = actions[category][action][1] if focused else categories[category]
                self.manual(Path(__file__).parent / "doc/manual.txt", label.split("  ", 1)[-1])
                continue
            if key in (ord("q"), ord("Q")) or (key == 27 and not focused):
                return ""
            if key in BACK or key == curses.KEY_BTAB:
                focused = False
            elif key == 9:
                focused = not focused
            elif key == curses.KEY_RIGHT:
                focused = True
            elif key in ENTER:
                if focused:
                    return actions[category][action][0]
                focused = True
            elif focused:
                action = move(key, action, len(actions[category]), page)
            else:
                new = move(key, category, len(categories), page)
                if new != category:
                    category, action = new, 0

    def message(self, text, top=4):
        """Show a notice and wait for acknowledgement."""
        lines = []

        for line in text.splitlines():
            lines.extend(textwrap.wrap(line, max(1, self.width - 6), replace_whitespace=False) or [""])

        for line in lines[:max(1, self.bottom - top - 1)]:
            self.put(top, self.left + 3, line)
            top += 1

        return top + 1

    def menu(self, title, prompt, items, default, checklist=False, separate=False):
        """Collect a choice from a scrollable menu."""
        if not items:
            return None
        index = next((i for i, item in enumerate(items) if item[0] == default), 0)
        checked = {i for i, item in enumerate(items) if item[2]}
        browser = items[0][0] == "/filter"
        if browser:
            prompt = ""

        while True:
            hints = "↑↓ Move  Enter Open  Esc Back  PgUp/PgDn Scroll"
            if browser:
                hints = "/ Filter  Enter Open  Esc Back  PgUp/PgDn Scroll"
            if checklist:
                hints = f"Space Toggle  Enter Apply  Esc Back   {len(checked)} selected"
            self.frame(title, hints)
            top = self.message(prompt) if prompt else 4
            labels = [("◆  " if i in checked else "◇  ") + label if checklist else label
                      for i, (_, label, _) in enumerate(items)]
            page = self.rows(labels, index, self.left + 2, self.width - 4, top)
            key = self.screen.getch()
            if key in BACK or key == ord("q"):
                return None
            if browser and key == ord("/"):
                return "/filter"
            if key in ENTER or (key == curses.KEY_RIGHT and not checklist):
                if not checklist:
                    return items[index][0]
                tags = [items[i][0] for i in sorted(checked)]
                return "\n".join(tags) if separate else " ".join(f'"{tag}"' for tag in tags)
            if key == 32 and checklist:
                checked.symmetric_difference_update([index])
            elif 48 <= key <= 57:
                index = next((i for i, item in enumerate(items) if item[0] == chr(key)), index)
            else:
                index = move(key, index, len(items), page)

    def field(self, title, prompt, value="", secret=False):
        """Read a text field with optional secret masking."""
        cursor = len(value)

        while True:
            self.frame(title, "Enter Accept    Esc Cancel    Ctrl-U Clear")
            y = self.message(prompt)
            width = max(1, self.width - 8)
            start = max(0, cursor - width + 1)
            visible = "•" * len(value) if secret else value
            self.bar(y, self.left + 2, self.width - 4, "  " + visible[start:start + width], self.pinned)
            self.put(y, self.left + 4 + cursor - start, (visible + " ")[cursor], self.active)
            key = self.screen.get_wch()
            if key == "\x1b":
                return None
            if key in ("\r", "\n", curses.KEY_ENTER):
                return value
            if key in (curses.KEY_BACKSPACE, "\b", "\x7f") and cursor:
                value = value[:cursor - 1] + value[cursor:]
                cursor -= 1
            elif key == curses.KEY_DC:
                value = value[:cursor] + value[cursor + 1:]
            elif key == "\x15":
                value, cursor = "", 0
            elif key in (curses.KEY_LEFT, curses.KEY_RIGHT):
                cursor = max(0, min(len(value), cursor + (1 if key == curses.KEY_RIGHT else -1)))
            elif key in (curses.KEY_HOME, curses.KEY_END):
                cursor = 0 if key == curses.KEY_HOME else len(value)
            elif isinstance(key, str) and key.isprintable():
                value = value[:cursor] + key + value[cursor:]
                cursor += 1

    def confirm(self, title, prompt, yes, no):
        """Ask for a yes or no decision."""
        accept = False
        top = 0

        while True:
            self.frame(title, "←→ Choose   Enter Confirm   Esc Cancel")
            lines = [part for line in prompt.splitlines()
                     for part in (textwrap.wrap(line, max(1, self.width - 6)) or [""])]
            page = max(1, self.bottom - 5)
            top = min(top, max(0, len(lines) - page))

            for i, line in enumerate(lines[top:top + page]):
                self.put(4 + i, self.left + 3, line)

            y = min(self.bottom, 5 + len(lines))
            if len(lines) > page:
                self.put(3, self.left + 3, f"↑↓ Scroll   {top + 1}–{top + page} / {len(lines)}", self.dim)
            size = max(1, (self.width - 6) // 2)

            for i, label in enumerate((no, yes)):
                selected = i == accept
                caption = f"▶ [ {label} ] ◀" if selected else label
                self.bar(y, self.left + 2 + i * (size + 2), size, caption.center(size),
                         self.active | curses.A_BOLD | curses.A_REVERSE if selected else self.body)

            key = self.screen.getch()
            if key in (27, ord("n"), ord("N")):
                return None
            if key in ENTER:
                return "" if accept else None
            if key in (9, curses.KEY_LEFT, curses.KEY_RIGHT, 32):
                accept = not accept
            else:
                top = move(key, top, max(1, len(lines) - page + 1), page)

    def manual_index(self, visible, index, expanded, reading, nav_width, page):
        """Render the visible table of contents."""
        selected = visible[index]
        first = max(0, min(index - page // 2, len(visible) - page))

        for y, section in enumerate(visible[first:first + page], 4):
            label = "Getting started" if section is visible[0] else section.title
            indent = "  " * section.depth
            arrow = ("▾ " if section in expanded else "▸ ") if section.children else "  "
            line = indent + arrow + label
            if len(line) > nav_width:
                line = line[:nav_width - 1] + "…"
            if section is selected:
                style = self.pinned if reading else self.active | curses.A_BOLD
                self.bar(y, self.left + 2, nav_width, line, style)
            else:
                style = self.body if section.parent else self.accent | curses.A_BOLD
                self.put(y, self.left + 2, line, style, nav_width)

        self.put(self.bottom, self.left + 2, f"{index + 1} / {len(visible)}   C Chapters", self.dim, nav_width)

    def manual_page(self, selected, left, width, page, top, jump, hit, search):
        """Draw the selected manual page and search highlights."""
        trail = [s.title for s in selected.parents()]
        heading = " / ".join(reversed(trail)) or "Overview"
        lines = []

        for i, text in enumerate([selected.title, *selected.paragraphs]):
            style = self.accent | curses.A_BOLD if i == 0 else self.body
            if hit == (selected, i):
                style = self.active
            if jump == i:
                top = len(lines)
            lines.extend((line, style) for line in textwrap.wrap(text, width, break_on_hyphens=False))
            lines.append(("", self.body))

        if selected.children:
            lines.append(("Topics  ·  → Open", self.accent | curses.A_BOLD))

            for child in selected.children:
                lines.extend((line, self.body) for line in textwrap.wrap(
                    child.title, width, initial_indent="• ", subsequent_indent="  "))

        limit = max(0, len(lines) - page)
        top = min(top, limit)
        self.put(2, left, selected.title if top else heading, self.accent | curses.A_BOLD, width)

        for y, (line, style) in enumerate(lines[top:top + page], 4):
            self.put(y, left, line, style, width)

        status = f"{top + 1}–{min(top + page, len(lines))}/{len(lines)}" if limit else ""
        self.put(self.bottom, left, "   ".join(filter(None, (status, search))), self.dim, width)
        return top, limit

    def manual(self, path, topic=""):
        """Browse the local manual without a network connection."""
        try:
            sections = manual_sections(Path(path).read_text(encoding="utf-8"))
        except OSError:
            return self.view("User manual", "Cannot read doc/manual.txt. Run rtd-self-update or restore the module folder.")
        if not sections:
            return self.view("User manual", "The manual has no chapters. Restore doc/manual.txt.")

        selected = next((s for s in sections if s.title == topic), sections[0])
        expanded = set(selected.parents())
        wide = self.screen.getmaxyx()[1] >= 68
        reading = bool(topic) and not wide
        query, hits, match = "", [], 0
        top = 0
        jump = None

        while True:
            was_wide, wide = wide, self.screen.getmaxyx()[1] >= 68
            if was_wide and not wide and (selected.parent or top or hits):
                reading = True
                if hits and hits[match][0] is selected:
                    jump = hits[match][1]
            if reading:
                hints = "↑↓ Scroll   PgUp/Dn Page   ← Sections   / Find   n/N Next/Prev   Q Exit"
            else:
                hints = "↑↓ Browse  → Open  ← Back  Tab Read  PgUp/Dn Page  / Find  Q Exit"
            if not wide:
                hints = "↑↓ Read  ← Index  / Find  Q Exit" if reading else "↑↓ Move  → Open  Tab Read  / Find"
            self.frame("User manual", hints)
            page = max(1, self.bottom - 4)
            nav_width = min(40, self.width * 2 // 5) if wide else self.width - 4
            visible = [s for s in sections if not s.parent or s.parent in expanded]
            index = visible.index(selected)

            if wide or not reading:
                self.manual_index(visible, index, expanded, reading, nav_width, page)
            if wide:

                for y in range(2, self.bottom + 1):
                    self.put(y, self.left + nav_width + 3, "│", self.dim)

            if wide or reading:
                left = self.left + (nav_width + 5 if wide else 2)
                width = max(1, self.left + self.width - 2 - left)
                search = ""
                if query:
                    search = f"n/N {match + 1}/{len(hits)} · {query}" if hits else f"No matches: {query}"
                top, limit = self.manual_page(selected, left, width, page, top, jump,
                                              hits[match] if hits else None, search)
                jump = None

            key = self.screen.getch()
            if key in (27, ord("q"), ord("Q")):
                return ""
            if key in (ord("c"), ord("C")):

                while selected.parent:
                    selected = selected.parent

                expanded.clear()
                reading, top = False, 0
                query, hits = "", []
            elif key in BACK:
                if reading:
                    reading = False
                elif selected in expanded:
                    expanded = set(selected.parents())
                elif selected.parent:
                    selected = selected.parent
                    expanded = set(selected.parents())
                    top = 0
            elif key == 9:
                reading = not reading
            elif key in ENTER or key == curses.KEY_RIGHT:
                if selected.children:
                    selected = selected.children[0]
                    expanded = set(selected.parents())
                    reading, top = not wide and not selected.children, 0
                else:
                    reading = True
            elif key == ord("/"):
                value = self.field("Find in manual", "Words to find (empty clears search):")
                if value is not None:
                    query, match = value.strip(), 0
                    # Prefer the named task over incidental mentions elsewhere.
                    needle = query.casefold()
                    hits = [(s, 0) for s in sections if needle and needle in s.title.casefold()]
                    hits.extend((s, i) for s in sections for i, text in enumerate(s.paragraphs, 1)
                                if needle and needle in text.casefold())
                    if hits:
                        selected, jump = hits[match]
                        expanded = set(selected.parents())
                    reading = not wide
            elif key in (ord("n"), ord("N")) and hits:
                match = (match + (1 if key == ord("n") else -1)) % len(hits)
                selected, jump = hits[match]
                expanded = set(selected.parents())
                reading = not wide
            elif reading or (wide and key in (curses.KEY_PPAGE, curses.KEY_NPAGE)):
                top = move(key, top, limit + 1, page)
            else:
                new = visible[move(key, index, len(visible), page)]
                if new is not selected:
                    selected, top = new, 0

    def view(self, title, text, wrap=True, tail=False):
        """Display scrollable command output."""
        source = text.splitlines() or ["No output."]
        top = len(source) if tail else 0
        offset = 0

        while True:
            self.frame(title, "↑↓ Scroll   PgUp/PgDn Page   ←→ Pan   Enter Back")
            width = max(1, self.width - 4)
            page = max(1, self.bottom - 4)
            lines = ([part for line in source for part in (textwrap.wrap(line, width) or [""])]
                     if wrap else source)
            top = min(top, max(0, len(lines) - page))

            for i, line in enumerate(lines[top:top + page]):
                self.output_line(4 + i, line, offset)

            self.put(self.bottom, self.left + 2, f"{top + 1}–{min(top + page, len(lines))} / {len(lines)}", self.dim)
            key = self.screen.getch()
            if key in ENTER or key in (27, ord("q"), curses.KEY_BACKSPACE):
                return ""
            if key == curses.KEY_RIGHT and any(len(line) > offset + width for line in lines):
                offset += min(12, width)
            elif key == curses.KEY_LEFT:
                offset = max(0, offset - min(12, width))
            else:
                top = move(key, top, max(1, len(lines) - page + 1), page)

    def console(self, title, command):
        """Render a line-oriented native command; its own PTY controls echo."""
        rows, columns = self.screen.getmaxyx()
        pid, master = pty.fork()
        if not pid:
            try:
                size_console(0, rows, columns)
                os.environ.update(TERM="dumb", PAGER="cat", DEBIAN_FRONTEND="readline")
                os.execvp(command[0], command)
            except OSError as error:
                print(error, file=sys.stderr)
                os._exit(127)
        try:
            curses.raw()
            self.stream(title, master, "--console")
        finally:
            curses.noraw()
            os.close(master)
            _, status = os.waitpid(pid, 0)
        code = os.WEXITSTATUS(status) if os.WIFEXITED(status) else 128 + os.WTERMSIG(status)
        self.view(f"{title}  ·  Exit {code}", self.transcript, False, tail=True)
        return code

    def stream(self, title, source, kind):
        """Show streamed Bash output without consuming keyboard input as data."""
        data = bytearray()
        interactive = kind == "--console"
        self.screen.timeout(0)

        while True:
            if interactive:
                columns, rows = os.get_terminal_size(0)
                if (rows, columns) != self.screen.getmaxyx() and rows and columns:
                    curses.resizeterm(rows, columns)
                    size_console(source, rows, columns)
            hints = "Enter Reply    Ctrl-C Interrupt" if interactive else "Working…"
            self.frame(title, "Esc Stop following" if kind == "--follow" else hints)
            lines = stream_text(data[-16384:]).splitlines()
            if interactive:
                # Keep the end of long questions (including [Y/n]) visible.
                width = max(1, self.width - 4)
                lines = [part for line in lines[-max(1, self.bottom - 5):]
                         for part in (textwrap.wrap(line, width, replace_whitespace=False) or [""])]
            if kind == "--gauge":
                numbers = [int(s) for s in lines if s.isdecimal() and len(s) <= 3]
                percent = min(100, numbers[-1]) if numbers else 0
                size = max(1, self.width - 12)
                done = size * percent // 100
                self.put(4, self.left + 2, "━" * done + "─" * (size - done) + f"  {percent}%", self.accent)
                lines = [s for s in lines if s != "XXX" and not s.isdecimal()][-1:]

            for i, line in enumerate(lines[-max(1, self.bottom - 5):]):
                self.output_line(i + 5, line)

            self.screen.refresh()
            if not interactive and self.screen.getch() in (27, ord("q")) and kind == "--follow":
                return ""
            ready = select.select([source, 0] if interactive else [source], [], [], 0.15)[0]
            if source in ready:
                try:
                    chunk = os.read(source, 65536)
                except OSError as error:
                    if interactive and error.errno == errno.EIO:
                        break  # Linux signals PTY closure with EIO.
                    raise
                if not chunk:
                    break
                data.extend(chunk)
                if kind != "--programbox" and len(data) > 262144:
                    del data[:-262144]
            if 0 in ready:
                os.write(source, os.read(0, 4096))

        self.screen.timeout(-1)
        if interactive:
            self.transcript = stream_text(data)
        if kind == "--programbox":
            return self.view(title, stream_text(data), False)
        return ""


# Accept the widget conventions used by the shared RTD Bash library. This is
# a renderer, never a command interpreter. Unknown requests fail closed.
WIDGETS = {"--menu", "--checklist", "--inputbox", "--passwordbox", "--yesno",
           "--msgbox", "--textbox", "--mixedform", "--form", "--progressbox",
           "--programbox", "--gauge", "--follow", "--infobox", "--radiolist",
           "--fselect", "--dselect"}


def widget(ui, args, source):
    """Translate a Bash widget request into a terminal view."""
    pos = next(i for i, arg in enumerate(args) if arg in WIDGETS)
    options = args[:pos]
    kind, text = args[pos:pos + 2]
    rest = args[pos + 4:]  # height/width come from the live terminal

    def option(flag, fallback=""):
        """Read a widget option with a fallback."""
        return options[options.index(flag) + 1] if flag in options else fallback

    title = clean(option("--title")) or "Simple Support"
    if kind == "--textbox":
        with open(text, encoding="utf-8", errors="replace") as report:
            return ui.view(title, ANSI.sub("", report.read()).expandtabs(4), False)
    text = clean(text)
    if kind in ("--progressbox", "--programbox", "--gauge", "--follow"):
        return ui.stream(text or title, source, kind)
    if kind == "--msgbox":
        return ui.view(title, text, "--no-collapse" not in options)
    if kind == "--infobox":
        ui.frame(title, "Working…")
        ui.message(text)
        ui.screen.refresh()
        return ""
    if kind == "--yesno":
        return ui.confirm(title, text, option("--yes-label", option("--yes-button", "Yes")),
                          option("--no-label", option("--no-button", "No")))
    if kind in ("--fselect", "--dselect"):
        return ui.field(title, "File path:" if kind == "--fselect" else "Directory:", text)
    if kind in ("--inputbox", "--passwordbox"):
        initial = rest[0] if rest and not rest[0].startswith("--") else ""
        return ui.field(title, text, initial, kind == "--passwordbox")
    if kind in ("--mixedform", "--form"):
        step = 9 if kind == "--mixedform" else 8
        values = []

        for i in range(1, len(rest), step):
            secret = step == 9 and int(rest[i + 8]) & 1
            value = ui.field(title, text + "\n" + rest[i], rest[i + 3], secret)
            if value is None:
                return None
            values.append(value)

        return "\n".join(values)
    checklist = kind == "--checklist"
    step = 3 if checklist or kind == "--radiolist" else 2
    default = option("--default-item")
    items = []

    for i in range(1, len(rest), step):
        tag, label = rest[i:i + 2]
        if kind == "--radiolist" and rest[i + 2].lower() == "on" and not default:
            default = tag
        prefix = f"{tag:>2}   " if tag.isdecimal() and "--no-tags" not in options else ""
        items.append((tag, prefix + clean(label), checklist and rest[i + 2].lower() == "on"))

    return ui.menu(title, text, items, default, checklist, "--separate-output" in options)


def main(args):
    """Parse the requested terminal view and initialize curses."""
    os.environ.setdefault("ESCDELAY", "100")
    mode, args = args[0], args[1:]
    # Bash captures different descriptors for legacy selectors and may pipe
    # progress into stdin. Reserve those descriptors before attaching curses.
    output = 2
    options = args[:next(i for i, arg in enumerate(args) if arg in WIDGETS)] if mode == "--widget" else []
    if mode == "--home" or "--stdout" in options:
        output = 1
    elif "--output-fd" in options:
        output = int(options[options.index("--output-fd") + 1])
    target = os.dup(output)
    source = os.dup(0)
    tty = os.open("/dev/tty", os.O_RDWR)
    os.dup2(tty, 0)
    os.dup2(tty, 1)
    os.close(tty)
    if mode == "--probe":
        curses.setupterm()
        size = os.get_terminal_size()
        return int(not curses.tigetstr("cup") or size.lines < 10 or size.columns < 36)

    def render(screen):
        """Render the request inside the active curses screen."""
        ui = Terminal(screen)
        if mode == "--home":
            return ui.home(args[0], args[1:])
        if mode == "--manual":
            return ui.manual(args[0])
        if mode == "--console":
            return ui.console(args[0], args[1:])
        return widget(ui, args, source)

    result = curses.wrapper(render)
    if mode == "--console":
        return result
    if result is None:
        return 1
    if result:
        with os.fdopen(target, "wb") as stream:
            stream.write(result.encode())
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(1)
    except (OSError, curses.error, UnicodeError, StopIteration, ValueError, IndexError) as error:
        if sys.argv[1:2] != ["--probe"]:
            print(f"Simple Support: cannot display terminal view: {error}", file=sys.stderr)
        sys.exit(2)
