#!/usr/bin/env python3

#
#::                                      RTD User Backup GTK Frontend
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::://  RTD Management Tool   //::::::::::::::::::::::::::::::::::// Linux //::::::::
#::
#::  Author(s): RTD team
#::  Version: 2.2
#::  Value: Review sources, destination and encryption before writing an archive.
#::  Examples: rtd-oem-backup-linux-config --gui; select Documents and Estimate.
#::  Interactive only; KVM requests elevation. Secrets travel over stdin.
#::
#::  Purpose:
#::    Provide a GTK 3 interface for previewing and running user backups.
#::  Usage: Start rtd-oem-backup-linux-config --gui as the desktop user.
#::  Dependencies: Python 3, PyGObject, GTK 3 and the Bash backup backend.
#::
#::  Notes:
#::    This helper is intentionally not named rtd-* so it is not exposed as a
#::    separate command. The Bash backend may launch it from the module folder
#::    or download it into the RTD cache for direct GitHub execution.
#::
#::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::


from __future__ import annotations

#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Imports
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

import os
from pathlib import Path
import shlex
import shutil
import subprocess
import sys
import signal
import threading
from typing import Dict, List

try:
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    from gi.repository import Gdk, GLib, Gtk, Pango
except (ImportError, ValueError) as error:
    raise SystemExit(f"RTD User Backup GUI requires GTK 3 Python bindings: {error}")


#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Settings
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

APP_DIR = Path(__file__).resolve().parent
BACKEND = Path(os.environ.get("RTD_USER_BACKUP_BACKEND", APP_DIR / "rtd-oem-backup-linux-config"))


#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Utility Functions
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

def human_size(size: int) -> str:
    """Format the estimated archive size."""
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    value = float(max(0, size))
    idx = 0

    while value >= 1024 and idx < len(units) - 1:
        value /= 1024
        idx += 1

    return f"{value:.1f} {units[idx]}" if idx else f"{int(value)} {units[idx]}"


def run_text(args: List[str]) -> str:
    """Capture textual output from the backup backend."""
    result = subprocess.run(args, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return result.stdout


#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Main Window
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

class BackupWindow(Gtk.Window):
    def __init__(self) -> None:
        """Initialize backup selection and process state."""
        GLib.set_prgname("rtd-oem-backup-linux-config")
        super().__init__(title="RTD User Backup")
        self.set_default_size(1120, 760)
        Gtk.IconTheme.get_default().prepend_search_path(str(APP_DIR / "Media_files"))
        self.set_icon_name(GLib.get_prgname())
        self.set_position(Gtk.WindowPosition.CENTER)
        self.connect("destroy", self.on_destroy)
        self.process = None
        self.profiles: List[Dict[str, str]] = []
        self.profile_checks: Dict[str, Gtk.CheckButton] = {}
        self.estimating = False
        self.cancelled = False
        self.connect("delete-event", self.on_close)

        self.build_css()
        self.add(self.build_window())

        for entry in (self.destination_entry, self.passphrase, self.passphrase_confirm):
            entry.connect("changed", lambda *_: self.update_summary())

        self.load_profiles()
        self.update_summary()
        self.show_all()

    def build_css(self) -> None:
        """Load the window styles."""
        provider = Gtk.CssProvider()
        provider.load_from_data(
            b"""
            .header { padding: 14px 18px; background: linear-gradient(110deg, #12334c, #175664); }
            .title { color: white; font-size: 23px; font-weight: bold; }
            .subtitle { color: #dcf4ff; }
            .section-title { font-size: 15px; font-weight: bold; }
            .danger { color: @warning_color; }
            .muted { opacity: .76; }
            .panel { border: 1px solid alpha(currentColor,.16); border-radius: 12px; padding: 14px; }
            .profile { padding: 6px; border-radius: 6px; }
            .profile:checked { background-color: alpha(@theme_selected_bg_color,.14); }
            textview { font-family: monospace; font-size: 10pt; }
            """
        )
        screen = Gdk.Screen.get_default()
        if screen:
            Gtk.StyleContext.add_provider_for_screen(screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

    def build_window(self) -> Gtk.Widget:
        """Assemble the backup window."""
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        outer.pack_start(self.header(), False, False, 0)
        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)
        body.set_border_width(18)
        outer.pack_start(body, True, True, 0)

        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        left.set_size_request(360, -1)
        self.options = left
        left.get_style_context().add_class("panel")
        body.pack_start(left, False, False, 0)
        left.pack_start(self.profile_section(), True, True, 0)
        left.pack_start(self.destination_section(), False, False, 0)
        left.pack_start(self.encryption_section(), False, False, 0)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        right.get_style_context().add_class("panel")
        body.pack_start(right, True, True, 0)
        right.pack_start(self.summary_section(), False, False, 0)
        right.pack_start(self.output_section(), True, True, 0)
        right.pack_start(self.actions(), False, False, 0)
        return outer

    def header(self) -> Gtk.Widget:
        """Build the application heading."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
        box.get_style_context().add_class("header")
        title = Gtk.Label(label="User Backup   ·   RunTime Data")
        title.set_halign(Gtk.Align.START)
        title.get_style_context().add_class("title")
        subtitle = Gtk.Label(label="Choose what to keep, then save an encrypted archive to a separate drive or folder.")
        subtitle.set_halign(Gtk.Align.START)
        subtitle.get_style_context().add_class("subtitle")
        box.pack_start(title, False, False, 0)
        box.pack_start(subtitle, False, False, 0)
        return box

    def section_title(self, text: str) -> Gtk.Label:
        """Create a label for a group of backup options."""
        label = Gtk.Label(label=text)
        label.set_halign(Gtk.Align.START)
        label.get_style_context().add_class("section-title")
        return label

    def profile_section(self) -> Gtk.Widget:
        """Build the source profile picker."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(self.section_title("1   What to back up"), False, False, 0)
        self.profile_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroller.add(self.profile_box)
        box.pack_start(scroller, True, True, 0)
        return box

    def destination_section(self) -> Gtk.Widget:
        """Collect the archive destination."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(self.section_title("2   Destination"), False, False, 0)
        row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.destination_entry = Gtk.Entry()
        self.destination_entry.set_placeholder_text("External drive or mounted network folder")
        row.pack_start(self.destination_entry, True, True, 0)
        browse = Gtk.Button(label="Browse")
        browse.connect("clicked", self.on_browse_destination)
        row.pack_start(browse, False, False, 0)
        box.pack_start(row, False, False, 0)
        return box

    def encryption_section(self) -> Gtk.Widget:
        """Collect encryption preferences separately from command arguments."""
        grid = Gtk.Grid(column_spacing=10, row_spacing=8)
        grid.attach(self.section_title("3   Encryption"), 0, 0, 2, 1)
        self.passphrase = Gtk.Entry()
        self.passphrase.set_visibility(False)
        self.passphrase.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        self.passphrase_confirm = Gtk.Entry()
        self.passphrase_confirm.set_visibility(False)
        self.passphrase_confirm.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        self.compression = Gtk.SpinButton(adjustment=Gtk.Adjustment(value=10, lower=1, upper=19, step_increment=1), digits=0)
        self.compression.set_numeric(True)
        self.add_row(grid, 1, "Passphrase", self.passphrase)
        self.add_row(grid, 2, "Confirm", self.passphrase_confirm)
        self.add_row(grid, 3, "Compression", self.compression)
        warning = Gtk.Label(label="Keep the passphrase. Lost passphrases cannot be recovered.")
        warning.set_halign(Gtk.Align.START)
        warning.get_style_context().add_class("danger")
        grid.attach(warning, 0, 4, 2, 1)
        return grid

    def add_row(self, grid: Gtk.Grid, row: int, label: str, widget: Gtk.Widget) -> None:
        """Pair an option with its label."""
        text = Gtk.Label(label=label)
        text.set_halign(Gtk.Align.START)
        grid.attach(text, 0, row, 1, 1)
        grid.attach(widget, 1, row, 1, 1)

    def summary_section(self) -> Gtk.Widget:
        """Display the selected sources and size estimate."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(self.section_title("Backup plan"), False, False, 0)
        self.summary = Gtk.Label(label="Select profiles and destination.")
        self.summary.set_halign(Gtk.Align.START)
        self.summary.set_line_wrap(True)
        self.summary.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.summary.set_max_width_chars(44)
        self.summary.set_xalign(0)
        box.pack_start(self.summary, False, False, 0)
        estimate = Gtk.Button(label="Estimate Size")
        self.estimate = estimate
        estimate.connect("clicked", self.on_estimate)
        box.pack_start(estimate, False, False, 0)
        return box

    def output_section(self) -> Gtk.Widget:
        """Build the scrolling backup log."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.status = Gtk.Label(label="Ready")
        self.status.set_halign(Gtk.Align.START)
        box.pack_start(self.status, False, False, 0)
        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(True)
        box.pack_start(self.progress, False, False, 0)
        self.output = Gtk.TextView()
        self.output.set_editable(False)
        self.output.set_cursor_visible(False)
        self.output.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.output.modify_font(Pango.FontDescription("monospace 10"))
        scroller = Gtk.ScrolledWindow()
        scroller.add(self.output)
        box.pack_start(scroller, True, True, 0)
        return box

    def actions(self) -> Gtk.Widget:
        """Connect estimate, backup and cancel controls."""
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.run_button = Gtk.Button(label="Start Backup")
        self.run_button.get_style_context().add_class("suggested-action")
        self.run_button.connect("clicked", self.on_start_backup)
        self.cancel_button = Gtk.Button(label="Cancel")
        self.cancel_button.set_sensitive(False)
        self.cancel_button.connect("clicked", self.on_cancel)
        box.pack_end(self.run_button, False, False, 0)
        box.pack_end(self.cancel_button, False, False, 0)
        return box

    def load_profiles(self) -> None:
        """Read the available profiles from the backend."""
        try:
            output = run_text([str(BACKEND), "--no-gui", "--list-profiles"])
        except Exception as error:
            self.status.set_text(f"Unable to load profiles: {error}")
            return

        for line in output.splitlines():
            parts = line.split("\t")
            if len(parts) != 4:
                continue
            profile = {"id": parts[0], "label": parts[1], "summary": parts[2], "root": parts[3]}
            self.profiles.append(profile)
            check = Gtk.CheckButton()
            check.get_style_context().add_class("profile")
            labels = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
            labels.add(Gtk.Label(label=profile['label'], xalign=0))
            detail = profile['summary'] + (' · Administrator' if profile['root'] == 'true' else '')
            description = Gtk.Label(label=detail, xalign=0)
            description.get_style_context().add_class('muted')
            labels.add(description)
            check.add(labels)
            check.connect("toggled", self.profile_changed)
            self.profile_checks[profile["id"]] = check
            self.profile_box.pack_start(check, False, False, 0)

        self.update_summary()

    def profile_changed(self, _button):
        """Refresh the summary when a profile changes."""
        if self.process is None:
            self.progress.set_fraction(0)
            self.progress.set_text("Ready")
            self.status.set_text("Selection changed · estimate again for the new size")
        self.update_summary()

    def selected_profiles(self) -> List[str]:
        """Collect the enabled profile identifiers."""
        return [pid for pid, check in self.profile_checks.items() if check.get_active()]

    def update_summary(self) -> None:
        """Reflect the current backup plan in the summary."""
        profiles = self.selected_profiles()
        destination = self.destination_entry.get_text().strip()
        password = self.passphrase.get_text()
        hint = ""
        if not profiles:
            hint = "Select at least one profile."
        elif not destination:
            hint = "Choose a destination outside the selected folders."
        elif len(password) < 8:
            hint = "Enter at least 8 characters."
        elif password != self.passphrase_confirm.get_text():
            hint = "Passphrases do not match."
        self.run_button.set_sensitive(not hint and self.process is None)
        self.estimate.set_sensitive(bool(profiles) and self.process is None)
        summary = [f"{len(profiles)} profiles   ·   Zstandard + AES256", destination or "No destination selected"]
        if "kvm" in profiles:
            summary.append("Administrator authorization required for KVM.")
        if hint:
            summary.append(hint)
        self.summary.set_text("\n".join(summary))

    def on_browse_destination(self, _button: Gtk.Button) -> None:
        """Open a folder chooser for the destination."""
        dialog = Gtk.FileChooserDialog(title="Select Backup Destination", transient_for=self, action=Gtk.FileChooserAction.SELECT_FOLDER)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        try:
            if dialog.run() == Gtk.ResponseType.OK:
                self.destination_entry.set_text(dialog.get_filename() or "")
                self.update_summary()
        finally:
            dialog.destroy()

    def base_backend_args(self) -> List[str]:
        """Build arguments shared by estimation and backup."""
        profiles = ",".join(self.selected_profiles())
        return [
            str(BACKEND),
            "--no-gui",
            "--profiles",
            profiles,
            "--user-home",
            str(Path.home()),
            "--backup-user",
            os.environ.get("USER", ""),
        ]

    def on_estimate(self, _button):
        """Request a size estimate without creating an archive."""
        self.start(True)

    def on_start_backup(self, _button):
        """Validate the selection before starting a backup."""
        self.start(False)

    def start(self, estimate):
        """Start a backend operation and monitor its output."""
        if self.process is not None:
            return
        cmd = self.base_backend_args()
        if estimate:
            cmd.append("--estimate")
        else:
            cmd.extend(["--backup", "--destination", os.path.expanduser(self.destination_entry.get_text().strip()),
                        "--passphrase-file", "-", "--compression-level", str(self.compression.get_value_as_int())])
        if "kvm" in self.selected_profiles() and os.geteuid() != 0:
            if shutil.which("pkexec"):
                cmd = ["pkexec", "--disable-internal-agent", *cmd]
            elif shutil.which("sudo"):
                cmd = ["sudo", "-n", *cmd]
            else:
                self.status.set_text("KVM requires pkexec or sudo.")
                return
        self.output.get_buffer().set_text("")
        self.cancelled = False
        self.estimating = estimate
        self.progress.set_fraction(0)
        self.progress.set_text("Estimating…" if estimate else "Preparing…")
        self.status.set_text("Reading source sizes…" if estimate else "Starting backup…")
        try:
            self.process = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                            stderr=subprocess.STDOUT, text=True, errors="replace",
                                            start_new_session=True)
        except OSError as error:
            self.status.set_text("Unable to start backend")
            self.append_output(str(error))
            self.progress.set_text("Not started")
            return
        self.pulse_id = GLib.timeout_add(150, self.pulse)
        self.options.set_sensitive(False)
        self.cancel_button.set_sensitive(True)
        self.update_summary()
        secret = "" if estimate else self.passphrase.get_text() + "\n"
        threading.Thread(target=self.reader, args=(secret,), daemon=True).start()

    def pulse(self):
        """Advance the activity indicator during unmeasured work."""
        self.progress.pulse()
        return True

    def append_output(self, text: str) -> None:
        """Append a diagnostic to the backup log."""
        buffer = self.output.get_buffer()
        buffer.insert(buffer.get_end_iter(), text)
        mark = buffer.create_mark(None, buffer.get_end_iter(), False)
        self.output.scroll_mark_onscreen(mark)
        buffer.delete_mark(mark)

    def handle_progress(self, line: str) -> bool:
        """Translate progress markers into interface updates."""
        if not line.startswith("RTD_PROGRESS "):
            return False
        fields = {}
        try:
            parts = shlex.split(line)
        except ValueError:
            return False

        for part in parts[1:]:
            if "=" in part:
                key, value = part.split("=", 1)
                fields[key] = value

        try:
            pct = max(0, min(100, int(fields.get("percent", "0"))))
        except ValueError:
            return True
        # These are phase markers, not measured byte percentages.
        self.progress.set_text("Finalizing…" if pct >= 90 else "Encrypting…")
        self.status.set_text(fields.get("current", f"Backup {pct}%"))
        return True

    def reader(self, secret):
        """Read backend output off the GTK thread."""
        process = self.process
        try:
            with process.stdin:
                process.stdin.write(secret)
        except BrokenPipeError:
            pass  # Authorization declined or validation failed.
        del secret
        size = None
        with process.stdout:

            for line in process.stdout:
                if self.estimating and line.strip().isdecimal():
                    size = int(line)
                else:
                    GLib.idle_add(self.on_line, line)

        GLib.idle_add(self.on_complete, process.wait(), size)

    def on_line(self, line):
        """Handle one line from the worker."""
        if not self.handle_progress(line.strip()):
            self.append_output(line)
        return False

    def on_complete(self, rc, size):
        """Restore controls and display the result."""
        GLib.source_remove(self.pulse_id)
        if rc == 0 and not self.estimating:
            status = "Backup complete"
            self.passphrase.set_text("")
            self.passphrase_confirm.set_text("")
        elif rc == 0 and size is not None:
            status = f"Estimated source size: {human_size(size)}"
        elif self.cancelled or rc in (126, 130):
            status = "Cancelled"
        else:
            status = "Unable to estimate" if self.estimating else "Backup failed"
            self.append_output(f"Backend exited with status {rc}\n")
        self.status.set_text(status)
        self.progress.set_fraction(1 if rc == 0 and (not self.estimating or size is not None) else 0)
        self.progress.set_text(status)
        self.process = None
        self.options.set_sensitive(True)
        self.cancel_button.set_sensitive(False)
        self.update_summary()
        return False

    def on_cancel(self, _button):
        """Request cancellation of the running backup."""
        if self.process and self.process.poll() is None:
            try:
                os.killpg(self.process.pid, signal.SIGTERM)
            except ProcessLookupError:
                return
            except PermissionError:
                self.status.set_text("Waiting for administrator process to finish")
                return
            self.cancelled = True
            self.cancel_button.set_sensitive(False)
            self.status.set_text("Cancelling…")

    def on_close(self, *_):
        """Handle a close request while work is active."""
        if self.process:
            self.status.set_text("Cancel or wait for completion before closing.")
            return True
        return False

    def on_destroy(self, *_):
        """Release the window and end the GTK loop."""
        Gtk.main_quit()


#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:: Executive
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

def main() -> int:
    """Launch the user backup interface."""
    BackupWindow()
    Gtk.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
