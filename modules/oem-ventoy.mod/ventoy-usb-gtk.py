#!/usr/bin/env python3

#
#::                          RTD Ventoy USB GTK Frontend
#::                     G R A P H I C A L    F R O N T E N D
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::// Linux //::::::::
#:: Module:     oem-ventoy.mod
#:: Script:     ventoy-usb-gtk.py
#:: Author(s):  RTD Team
#:: Version:    1.5
#::
#:: Purpose:    Provides a GTK frontend for the rtd-ventoy-usb backend. The UI
#::             exposes the create, update, and ISO sync workflows, discovers
#::             removable USB devices, streams backend output, and parses
#::             RTD_PROGRESS records for live progress updates.
#::
#:: Value:      Review disk identity, risks and applicable settings before elevation.
#:: Example:    rtd-ventoy-usb --gui (interactive; --auto only prepares requirements)
#:: Usage:      Run rtd-ventoy-usb --gui as a desktop user and review the target.
#:: Examples:     rtd-ventoy-usb --gui
#::
#:: Dependencies: Python 3, PyGObject, GTK 3 and the RTD Ventoy backend.
#:: Appearance: Adwaita and the RTD palette apply only to this GTK process.
#::             High contrast, text scaling and desktop fonts remain available.
#:: Runtime:    This frontend does not perform privileged disk operations itself.
#::             It invokes the sibling rtd-ventoy-usb backend with --no-gui and
#::             requests privilege through pkexec when needed.
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import threading
from typing import Dict, List, Optional

try:
    import gi

    gi.require_version("Gtk", "3.0")
    gi.require_version("Gdk", "3.0")
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango
except (ImportError, ValueError) as error:
    raise SystemExit(f"RTD Ventoy USB GUI requires GTK 3 Python bindings: {error}")


APP_DIR = Path(__file__).resolve().parent
BACKEND = APP_DIR / "rtd-ventoy-usb"
TERMINAL_ESCAPE_RE = re.compile(
    r"\x1b(?:"
    r"\[[0-?]*[A-Za-z@^_`{}~]|"
    r"\][^\x07]*(?:\x07|\x1b\\)|"
    r"[()][A-Za-z0-9]|"
    r"[@-Z\\-_]"
    r")"
)


def sanitize(text: str) -> str:
    """Remove terminal escape sequences from the activity log."""
    return TERMINAL_ESCAPE_RE.sub("", text).replace("\r", "\n")


def human_size(value: object) -> str:
    """Format the disk capacity for comparison."""
    try:
        size = float(value)
    except (TypeError, ValueError):
        return "unknown"
    units = ("B", "KiB", "MiB", "GiB", "TiB")
    idx = 0

    while size >= 1024 and idx < len(units) - 1:
        size /= 1024
        idx += 1

    return f"{size:.1f} {units[idx]}" if idx else f"{int(size)} {units[idx]}"


def enabled(value):
    """Interpret the incoming option as a switch."""
    return str(value).lower() in {"true", "1", "yes"}


def disk_sequence(path):
    """Read the disk sequence used to detect device replacement."""
    try:
        return (Path("/sys/class/block") / Path(path).name / "diskseq").read_text().strip()
    except OSError:
        return ""


def has_system_mount(device):
    """Check whether the device backs a protected system mount."""
    protected = {"/", "/boot", "/boot/efi", "/home", "/usr", "/var", "/opt", "/etc", "/run", "[SWAP]"}
    return device.get("mountpoint") in protected or any(
        has_system_mount(child) for child in device.get("children", []))


def removable_devices() -> List[Dict[str, str]]:
    """Collect candidate media and their identifying attributes."""
    try:
        result = subprocess.run(
            [
                "lsblk",
                "-J",
                "-b",
                "-o",
                "NAME,PATH,SIZE,VENDOR,MODEL,TRAN,RM,HOTPLUG,TYPE,MOUNTPOINT,FSTYPE,LABEL,PARTLABEL,RO,SERIAL",
            ],
            check=True, timeout=5,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        data = json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
        return []

    devices = []

    for item in data.get("blockdevices", []):
        if item.get("type") != "disk":
            continue
        tran = str(item.get("tran") or "")
        rm = enabled(item.get("rm"))
        if tran != "usb" and not rm and not enabled(item.get("hotplug")):
            continue
        if enabled(item.get("ro")) or has_system_mount(item):
            continue
        path = item.get("path") or "/dev/" + item["name"]
        labels = {str(child.get(key) or "").upper()
                  for child in item.get("children", []) for key in ("label", "partlabel")}
        label = " ".join(str(item.get(k) or "").strip() for k in ("vendor", "model")).strip()
        devices.append(
            {
                "path": path,
                "sequence": disk_sequence(path),
                "serial": str(item.get("serial") or ""),
                "ventoy": "VTOYEFI" in labels,
                "label": label or "Unknown USB device",
                "size": human_size(item.get("size")),
                "bytes": int(item.get("size") or 0),
                "transport": tran or ("removable" if rm else "hotplug"),
            }
        )

    return devices


def configure_appearance() -> bool:
    """Use one GTK 3 widget theme without changing the desktop or worker environment."""
    settings = Gtk.Settings.get_default()
    if settings is None:
        raise SystemExit("RTD Ventoy USB Creator needs a graphical desktop. Use --no-gui in a terminal.")
    requested = os.environ.get("GTK_THEME", "")

    for name in (requested, settings.props.gtk_theme_name):
        if "highcontrast" in re.sub(r"[-_ ]", "", name or "").lower():
            return False

    # GTK_THEME takes precedence over GtkSettings. Set the process-local
    # properties before creating widgets, then restore the caller's environment.
    override = os.environ.pop("GTK_THEME", None)
    try:
        settings.props.gtk_application_prefer_dark_theme = False
        settings.props.gtk_theme_name = "Adwaita"
    finally:
        if override is not None:
            os.environ["GTK_THEME"] = override
    return True


class VentoyWindow(Gtk.Window):
    def __init__(self) -> None:
        """Initialize device selection and backend process state."""
        GLib.set_prgname("rtd-ventoy-usb")
        branded = configure_appearance()
        super().__init__(title="RTD Ventoy USB Creator")
        self.set_name("rtd-ventoy-window")
        self.set_default_size(1020, 730)
        Gtk.IconTheme.get_default().prepend_search_path(str(APP_DIR / "Media_files"))
        self.set_icon_name(GLib.get_prgname())
        self.set_position(Gtk.WindowPosition.CENTER)
        self.connect("delete-event", self.on_delete)
        self.connect("destroy", self.on_destroy)

        self.process: Optional[subprocess.Popen[str]] = None
        self.devices: List[Dict[str, str]] = []
        self.sources: List[str] = []

        self.build_css(branded)
        self.add(self.build_window())
        self.show_all()
        self.refresh_devices()
        self.append_output("Select a drive, choose a task and review the plan.\nNothing is written until you confirm.\n")

    def build_css(self, branded: bool) -> None:
        """Load the application styles."""
        # Keep layout and hierarchy in high contrast, but leave all colors,
        # focus rings, and control states to the accessibility theme.
        css = """
            #ventoy .header { padding: 8px 22px; }
            #ventoy .ventoy-heading { font-size: 1.55em; font-weight: 800; }
            #ventoy .badge { font-weight: bold; border-radius: 12px; padding: 7px 12px; }
            #ventoy .panel { border-radius: 12px; padding: 16px; }
            #ventoy .section-title { font-size: 1.16em; font-weight: bold; }
            #ventoy .danger { font-weight: bold; }
            #ventoy .run-button { font-weight: bold; padding: 8px 20px; }
        """
        if branded:
            css += """
                #rtd-ventoy-window headerbar .title, #ventoy label {
                    color: inherit; text-shadow: none;
                }
                #ventoy, #ventoy viewport { background: #edf3fa; color: #163151; }
                #ventoy .header { background: white; border-bottom: 3px solid #087bc3; }
                #ventoy .ventoy-heading { color: #11395c; }
                #ventoy .badge { background: #e8f4ff; color: #065e99; }
                #ventoy .panel { background: white; color: #153250; border: 1px solid #d5e0ec; }
                #ventoy .section-title { color: #0067ac; }
                #ventoy .danger { color: #ab251b; }
                #ventoy .muted { color: #4a627a; }

                #ventoy button, #ventoy entry, #ventoy spinbutton {
                    border-radius: 6px; border-color: #b7c9db; text-shadow: none;
                }
                #ventoy button { background: #f3f7fc; color: #193c5c; box-shadow: none; }
                #ventoy button:hover { background: #e3f1ff; border-color: #3384c5; }
                #ventoy button:active { background: #cde6ff; }
                #ventoy entry, #ventoy spinbutton, #ventoy treeview.view {
                    background: white; color: #153250;
                }
                #ventoy treeview.view:selected, #ventoy selection {
                    background: #076fba; color: white;
                }
                #ventoy treeview header button {
                    background: #edf4fb; color: #345576; border-radius: 0;
                }
                #ventoy button:disabled, #ventoy entry:disabled, #ventoy spinbutton:disabled {
                    background: #f1f4f8; color: #586d80; border-color: #d7e1eb; opacity: 1;
                }
                #ventoy .run-button { background: #076fba; color: white; border: 0; }
                #ventoy .run-button:hover { background: #005b9f; }
                #ventoy .run-button.destructive-action { background: #b5322a; }
                #ventoy .run-button.destructive-action:hover { background: #90221c; }
                #ventoy .run-button:disabled { background: #dfe8f1; color: #455e76; }
                #ventoy textview, #ventoy textview text { background: #122a40; color: #e9f4ff; }
                #ventoy progressbar trough { background: #dfeaf5; border: none; min-height: 7px; }
                #ventoy progressbar progress { background: #007cc5; min-height: 7px; }
            """
        provider = Gtk.CssProvider()
        provider.load_from_data(css.encode())
        # User GTK CSS can include desktop-wide Plus! tints. Only the named
        # Ventoy window takes precedence; dialogs use standard GTK styling.
        priority = Gtk.STYLE_PROVIDER_PRIORITY_USER + 1 if branded else Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        Gtk.StyleContext.add_provider_for_screen(self.get_screen(), provider, priority)

    def build_window(self) -> Gtk.Widget:
        """Assemble the media preparation window."""
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        outer.set_name("ventoy")
        outer.pack_start(self.build_header(), False, False, 0)

        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=18)
        body.set_border_width(18)
        viewport = Gtk.ScrolledWindow()
        viewport.add(body)
        outer.pack_start(viewport, True, True, 0)

        left = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        left.set_size_request(355, -1)
        left.get_style_context().add_class("panel")
        self.controls = left
        body.pack_start(left, False, False, 0)
        left.pack_start(self.build_device_section(), False, False, 0)
        left.pack_start(self.build_workflow_section(), False, False, 0)
        left.pack_start(self.build_options_section(), False, False, 0)

        right = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        right.get_style_context().add_class("panel")
        body.pack_start(right, True, True, 0)
        self.source_panel = self.build_sources_section()
        right.pack_start(self.source_panel, False, False, 0)
        right.pack_start(self.build_progress_section(), True, True, 0)
        right.pack_start(self.build_actions(), False, False, 0)
        return outer

    def build_header(self) -> Gtk.Widget:
        """Build the title and introductory controls."""
        header = Gtk.Box(spacing=16)
        header.get_style_context().add_class("header")
        try:
            path = APP_DIR.parent / "oem-bundle-manager.mod/image/runtime-data.png"
            art = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(path), 306, 204, True)
            header.add(Gtk.Image.new_from_pixbuf(art.new_subpixbuf(28, 64, 226, 64)))
        except (GLib.Error, TypeError):
            header.add(Gtk.Label(label="RunTime Data"))
        title = Gtk.Label(label="Ventoy USB Creator", xalign=0)
        title.get_style_context().add_class("ventoy-heading")
        header.pack_start(title, True, True, 0)
        badge = Gtk.Label(label="RTD  /  Boot media", valign=Gtk.Align.CENTER)
        badge.get_style_context().add_class("badge")
        header.add(badge)
        header.add(Gtk.Image.new_from_icon_name("rtd-ventoy-usb", Gtk.IconSize.DIALOG))
        return header

    def section_title(self, text: str) -> Gtk.Label:
        """Create a consistent heading for a group of options."""
        label = Gtk.Label(label=text)
        label.set_halign(Gtk.Align.START)
        label.get_style_context().add_class("section-title")
        return label

    def build_device_section(self) -> Gtk.Widget:
        """Build the disk picker and identity fields."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        top.pack_start(self.section_title("1   Select a USB drive"), True, True, 0)
        refresh = Gtk.Button(label="Refresh")
        refresh.connect("clicked", lambda _button: self.refresh_devices())
        top.pack_start(refresh, False, False, 0)
        box.pack_start(top, False, False, 0)

        self.device_combo = Gtk.ComboBoxText()
        self.device_combo.connect("changed", lambda _combo: self.refresh_command_preview())
        box.pack_start(self.device_combo, False, False, 0)

        self.device_details = Gtk.Label(max_width_chars=39)
        self.device_details.set_halign(Gtk.Align.START)
        self.device_details.set_line_wrap(True)
        self.device_details.get_style_context().add_class("muted")
        box.pack_start(self.device_details, False, False, 0)
        return box

    def build_workflow_section(self) -> Gtk.Widget:
        """Offer the supported Ventoy operations."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.pack_start(self.section_title("2   Choose an action"), False, False, 0)
        self.action_create = Gtk.RadioButton.new_with_label_from_widget(None, "Create USB")
        self.action_sync = Gtk.RadioButton.new_with_label_from_widget(self.action_create, "Add or refresh ISOs")
        self.action_update = Gtk.RadioButton.new_with_label_from_widget(self.action_create, "Update Ventoy")
        self.action_sync.set_active(True)

        for button in (self.action_sync, self.action_update, self.action_create):
            button.connect("toggled", lambda _button: self.refresh_command_preview())
            box.pack_start(button, False, False, 0)

        warning = self.warning = Gtk.Label(wrap=True, max_width_chars=38)
        warning.set_halign(Gtk.Align.START)
        warning.get_style_context().add_class("danger")
        box.pack_start(warning, False, False, 0)
        return box

    def build_options_section(self) -> Gtk.Widget:
        """Build installation and update options."""
        grid = Gtk.Grid(column_spacing=10, row_spacing=8)
        grid.attach(self.section_title("3   Options"), 0, 0, 2, 1)

        self.version_entry = Gtk.Entry()
        self.version_entry.set_text("latest")
        self.version_entry.connect("changed", lambda _entry: self.refresh_command_preview())
        self.add_row(grid, 1, "Ventoy version", self.version_entry)

        self.partition_combo = Gtk.ComboBoxText()
        self.partition_combo.append("mbr", "MBR")
        self.partition_combo.append("gpt", "GPT")
        self.partition_combo.set_active_id("mbr")
        self.partition_combo.connect("changed", lambda _combo: self.refresh_command_preview())
        self.add_row(grid, 2, "Partition style", self.partition_combo)

        reserve_adjustment = Gtk.Adjustment(value=0, lower=0, upper=4096, step_increment=1)
        self.reserve_spin = Gtk.SpinButton(adjustment=reserve_adjustment, climb_rate=1, digits=0)
        self.reserve_spin.set_numeric(True)
        self.reserve_spin.connect("value-changed", lambda _spin: self.refresh_command_preview())
        self.add_row(grid, 3, "Reserve MiB", self.reserve_spin)

        self.overwrite_switch = Gtk.Switch()
        self.overwrite_switch.set_halign(Gtk.Align.START)
        self.overwrite_switch.connect("notify::active", lambda *_args: self.refresh_command_preview())
        self.add_row(grid, 4, "Recopy identical ISOs", self.overwrite_switch)
        return grid

    def add_row(self, grid: Gtk.Grid, row: int, label: str, control: Gtk.Widget) -> None:
        """Pair a field label with its control."""
        text = Gtk.Label(label=label)
        text.set_halign(Gtk.Align.START)
        grid.attach(text, 0, row, 1, 1)
        grid.attach(control, 1, row, 1, 1)

    def build_sources_section(self) -> Gtk.Widget:
        """Build the list of images to copy."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        top.pack_start(self.section_title("4   ISO folders"), True, True, 0)
        add = Gtk.Button(label="Add Folder")
        add.connect("clicked", self.on_add_source)
        remove = Gtk.Button(label="Remove")
        remove.connect("clicked", self.on_remove_source)
        top.pack_start(add, False, False, 0)
        top.pack_start(remove, False, False, 0)
        box.pack_start(top, False, False, 0)

        self.source_store = Gtk.ListStore(str)
        self.source_view = Gtk.TreeView(model=self.source_store)
        renderer = Gtk.CellRendererText()
        column = Gtk.TreeViewColumn("Folder", renderer, text=0)
        self.source_view.append_column(column)
        self.source_view.set_size_request(-1, 92)
        selection = self.source_view.get_selection()
        selection.connect("changed", lambda current: remove.set_sensitive(current.count_selected_rows() > 0))
        remove.set_sensitive(False)
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroller.set_min_content_height(110)
        scroller.set_shadow_type(Gtk.ShadowType.IN)
        scroller.add(self.source_view)
        box.pack_start(scroller, True, True, 0)
        hint = self.source_hint = Gtk.Label(wrap=True, max_width_chars=52, xalign=0)
        hint.set_halign(Gtk.Align.START)
        hint.get_style_context().add_class("muted")
        box.pack_start(hint, False, False, 0)
        return box

    def build_progress_section(self) -> Gtk.Widget:
        """Show backend progress and diagnostic output."""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        self.status_label = Gtk.Label(label="Activity", xalign=0, ellipsize=Pango.EllipsizeMode.MIDDLE, max_width_chars=58)
        self.status_label.get_style_context().add_class("section-title")
        self.status_label.set_halign(Gtk.Align.START)
        box.pack_start(self.status_label, False, False, 0)
        self.progress = Gtk.ProgressBar()
        box.pack_start(self.progress, False, False, 0)

        self.output = Gtk.TextView()
        self.output.set_editable(False)
        self.output.set_cursor_visible(False)
        self.output.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.output.set_monospace(True)
        self.output.set_left_margin(10)
        self.output.set_top_margin(10)
        self.output.set_right_margin(10)
        self.output.set_bottom_margin(10)
        scroller = Gtk.ScrolledWindow()
        scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        scroller.add(self.output)
        box.pack_start(scroller, True, True, 0)

        self.command_preview = Gtk.Label(max_width_chars=54, xalign=0)
        self.command_preview.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.command_preview.set_halign(Gtk.Align.START)
        self.command_preview.set_line_wrap(True)
        self.command_preview.get_style_context().add_class("muted")
        box.pack_start(self.command_preview, False, False, 0)
        return box

    def build_actions(self) -> Gtk.Widget:
        """Connect run and cancel controls."""
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.run_button = Gtk.Button(label="Run")
        self.run_button.get_style_context().add_class("run-button")
        self.run_button.connect("clicked", self.on_run)
        self.cancel_button = Gtk.Button(label="Cancel")
        self.cancel_button.set_sensitive(False)
        self.cancel_button.connect("clicked", self.on_cancel)
        box.pack_end(self.run_button, False, False, 0)
        box.pack_end(self.cancel_button, False, False, 0)
        return box

    def refresh_devices(self) -> None:
        """Rescan devices and reconcile the current selection."""
        previous = self.selected_device()
        self.devices = removable_devices()
        self.device_combo.remove_all()

        for device in self.devices:
            self.device_combo.append(device["path"], f"{device['path']}  {device['label']}  {device['size']}")

        self.device_combo.set_sensitive(bool(self.devices))
        if not self.devices:
            self.device_combo.append_text("No available USB drive")
            self.device_combo.set_active(0)
        elif previous and previous in self.devices:
            self.device_combo.set_active_id(previous["path"])
        else:
            self.device_combo.set_active(-1)
        self.update_device_details()
        self.refresh_command_preview()

    def selected_device(self) -> Optional[Dict[str, str]]:
        """Resolve the active disk row."""
        active = self.device_combo.get_active_id()

        for device in self.devices:
            if device["path"] == active:
                return device

        return None

    def update_device_details(self) -> None:
        """Show the selected disk identity and capacity."""
        device = self.selected_device()
        if not device:
            self.device_details.set_text("Choose a drive above." if self.devices else "Connect a writable USB drive and click Refresh.")
            return
        layout = "Ventoy detected" if device["ventoy"] else "Ventoy not detected"
        self.device_details.set_text(f"{device['label']}  ·  {device['size']}  ·  {layout}")

    def current_action(self) -> str:
        """Read the operation selected in the form."""
        if self.action_create.get_active():
            return "recreate"
        if self.action_update.get_active():
            return "update"
        return "sync-isos"

    def backend_args(self) -> List[str]:
        """Translate controls into backend arguments."""
        device = self.selected_device()
        if not device:
            return []
        args = [str(BACKEND), "--no-gui", "--device", device["path"]]
        action = self.current_action()
        args.append(f"--{action}")
        version = self.version_entry.get_text().strip() or "latest"
        if action != "sync-isos":
            args.extend(["--version", version])
        if action == "recreate":
            args.append(f"--{self.partition_combo.get_active_id() or 'mbr'}")
            reserve = int(self.reserve_spin.get_value())
            if reserve > 0:
                args.extend(["--reserve-mib", str(reserve)])
        if action in {"recreate", "sync-isos"}:
            if self.overwrite_switch.get_active():
                args.append("--overwrite")

            for source in self.sources:
                args.extend(["--source", source])

        return args

    def command_for_run(self) -> List[str]:
        """Build the invocation for the confirmed operation."""
        args = self.backend_args()
        if not args:
            return []
        sequence = self.selected_device()["sequence"]
        command = ["env", "RTD_VENTOY_CONFIRMED=1", "RTD_VENTOY_GUI=1", f"RTD_VENTOY_DISKSEQ={sequence}", *args]
        if os.geteuid() != 0:
            command.insert(0, "pkexec" if shutil.which("pkexec") else "sudo")
        return command

    def refresh_command_preview(self) -> None:
        """Show the current backend command for review."""
        self.update_device_details()
        device = self.selected_device()
        action = self.current_action()
        create = action == "recreate"
        sync = action == "sync-isos"
        self.partition_combo.set_sensitive(create)
        self.reserve_spin.set_sensitive(create)
        self.version_entry.set_sensitive(not sync)
        self.overwrite_switch.set_sensitive(action != "update")
        self.source_panel.set_sensitive(action != "update" and self.process is None)
        if action == "update":
            self.source_hint.set_text("Updating Ventoy does not copy ISO files.")
        elif self.sources:
            self.source_hint.set_text("Only the folders listed above will be scanned.")
        else:
            self.source_hint.set_text("Using automatic discovery in libvirt and Virtual-DVDs.")
        self.run_button.set_label({"recreate": "Review erase and create", "update": "Review update",
                                   "sync-isos": "Review ISO sync"}[action])
        style = self.run_button.get_style_context()
        (style.add_class if create else style.remove_class)("destructive-action")
        self.warning.set_text("Create USB erases every partition on this drive." if create else
                              "Existing ISO files stay in place." if not sync else
                              "Matching ISO names are refreshed if their contents differ.")
        self.warning.get_style_context().remove_class("muted" if create else "danger")
        self.warning.get_style_context().add_class("danger" if create else "muted")
        reason = ""
        if not device:
            reason = "Select a removable USB drive to continue."
        elif not sync and not re.fullmatch(r"latest|v?[0-9]+\.[0-9]+\.[0-9]+", self.version_entry.get_text().strip() or "latest"):
            reason = "Enter latest or a release number such as 1.1.05."
        elif create and int(self.reserve_spin.get_value()) * 1048576 >= device["bytes"]:
            reason = "Reserved space must be smaller than the drive."
        elif action != "update" and any(not Path(path).is_dir() for path in self.sources):
            reason = "An ISO folder is unavailable. Reconnect it or remove it."
        elif device and not create and not device["ventoy"]:
            reason = "No VTOYEFI partition detected. Check the drive or select Create USB for a blank drive."
        args = self.backend_args()
        self.command_preview.set_text(reason or "Command: " + shlex.join([BACKEND.name, *args[1:]]))
        self.command_preview.set_tooltip_text(shlex.join(args) if args else None)
        self.run_button.set_sensitive(not reason and self.process is None)

    def on_add_source(self, _button: Gtk.Button) -> None:
        """Add selected image paths to the copy list."""
        dialog = Gtk.FileChooserDialog(
            title="Select ISO Source Folder",
            transient_for=self,
            action=Gtk.FileChooserAction.SELECT_FOLDER,
        )
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, Gtk.STOCK_OPEN, Gtk.ResponseType.OK)
        try:
            if dialog.run() == Gtk.ResponseType.OK:
                folder = dialog.get_filename()
                if folder and folder not in self.sources:
                    self.sources.append(folder)
                    self.source_store.append([folder])
                    self.refresh_command_preview()
        finally:
            dialog.destroy()

    def on_remove_source(self, _button: Gtk.Button) -> None:
        """Drop selected image paths from the list."""
        selection = self.source_view.get_selection()
        model, treeiter = selection.get_selected()
        if treeiter is None:
            return
        value = model[treeiter][0]
        self.sources = [source for source in self.sources if source != value]
        model.remove(treeiter)
        self.refresh_command_preview()

    def append_output(self, text: str) -> None:
        """Append a backend message to the log."""
        buffer = self.output.get_buffer()
        end = buffer.get_end_iter()
        buffer.insert(end, text)
        mark = buffer.create_mark(None, buffer.get_end_iter(), False)
        self.output.scroll_mark_onscreen(mark)
        buffer.delete_mark(mark)
        if buffer.get_line_count() > 2000:
            buffer.delete(buffer.get_start_iter(), buffer.get_iter_at_line(500))

    def handle_progress(self, line: str) -> bool:
        """Translate backend progress markers into GTK updates."""
        if not line.startswith("RTD_PROGRESS "):
            return False
        try:
            fields = dict(part.split("=", 1) for part in shlex.split(line)[1:] if "=" in part)
            percent = int(fields.get("percent", "0"))
        except (ValueError, KeyError):
            return True
        percent = max(0, min(100, percent))
        copied = fields.get("copied", "0")
        skipped = fields.get("skipped", "0")
        failed = fields.get("failed", "0")
        total = fields.get("total", "0")
        current = fields.get("current", "")
        self.progress.set_fraction(percent / 100.0)
        self.progress.set_text(f"{percent}%")
        self.status_label.set_text(
            f"ISO copy {percent}%  current: {current}  copied: {copied}  skipped: {skipped}  failed: {failed}  total: {total}"
        )
        return True

    def on_run(self, _button: Gtk.Button) -> None:
        """Validate the selection before requesting confirmation."""
        command = self.command_for_run()
        if not command:
            return
        action = self.current_action()
        if action == "recreate":
            if not self.confirm_destructive():
                return
        elif not self.confirm_operation(action):
            return
        if self.selected_device() not in removable_devices():
            self.refresh_devices()
            self.status_label.set_text("Drive changed · review the target again")
            return
        self.output.get_buffer().set_text("")
        self.append_output("$ " + " ".join(shlex.quote(part) for part in command) + "\n\n")
        self.progress.set_fraction(0.0)
        self.progress.set_show_text(True)
        self.status_label.set_text("Starting backend...")
        self.run_button.set_sensitive(False)
        self.cancel_button.set_sensitive(True)
        try:
            self.process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True, errors="replace",
                bufsize=1,
            )
        except OSError as error:
            self.process = None
            self.append_output(f"Failed to start backend: {error}\n")
            self.status_label.set_text("Failed to start backend")
            self.run_button.set_sensitive(True)
            self.cancel_button.set_sensitive(False)
            return
        self.controls.set_sensitive(False)
        self.source_panel.set_sensitive(False)
        threading.Thread(target=self.read_process_output, daemon=True).start()

    def confirm_destructive(self) -> bool:
        """Require explicit approval before overwriting a disk."""
        device = self.selected_device()
        device_path = device["path"] if device else "the selected USB device"
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.NONE,
            text="Create USB will erase the selected device.",
        )
        dialog.format_secondary_text(f"Target: {device_path}  ·  {device['label']}  ·  {device['size']}\n\nType the device path to continue.")
        entry = Gtk.Entry()
        entry.set_placeholder_text(device_path)
        box = dialog.get_content_area()
        box.pack_end(entry, False, False, 0)
        dialog.add_buttons(Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL, "Erase and Create", Gtk.ResponseType.OK)
        dialog.set_response_sensitive(Gtk.ResponseType.OK, False)
        entry.connect("changed", lambda field: dialog.set_response_sensitive(
            Gtk.ResponseType.OK, field.get_text().strip() == device_path))
        dialog.show_all()
        response = dialog.run()
        typed = entry.get_text().strip()
        dialog.destroy()
        return response == Gtk.ResponseType.OK and typed == device_path

    def confirm_operation(self, action: str) -> bool:
        """Present the selected action and target for review."""
        device = self.selected_device()
        device_path = device["path"] if device else "the selected USB device"
        if action == "update":
            title = "Update Ventoy on the selected USB device?"
            detail = "Existing ISO files are preserved. Ventoy boot files and RTD branding will be refreshed."
        else:
            title = "Add or refresh ISO files on the selected USB device?"
            detail = "The boot installation stays intact. Changed files with matching names will be replaced; other ISO files stay in place."
        dialog = Gtk.MessageDialog(
            transient_for=self,
            flags=0,
            message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.OK_CANCEL,
            text=title,
        )
        dialog.format_secondary_text(f"Target: {device_path}  ·  {device['label']}  ·  {device['size']}\n\n{detail}")
        response = dialog.run()
        dialog.destroy()
        return response == Gtk.ResponseType.OK

    def read_process_output(self) -> None:
        """Read child output outside the UI thread."""
        process = self.process
        if not process or not process.stdout:
            GLib.idle_add(self.on_process_complete, 1)
            return

        for line in process.stdout:
            GLib.idle_add(self.on_process_line, line)

        rc = process.wait()
        GLib.idle_add(self.on_process_complete, rc)

    def on_process_line(self, line: str) -> bool:
        """Process one progress marker or diagnostic line."""
        clean = sanitize(line)
        self.handle_progress(clean.strip())
        if not clean.startswith("RTD_PROGRESS "):
            self.append_output(clean)
        return False

    def on_process_complete(self, rc: int) -> bool:
        """Restore controls after the backend exits."""
        self.append_output(f"\nBackend exited with status {rc}\n")
        self.status_label.set_text("Complete" if rc == 0 else f"Failed with status {rc}")
        if rc == 0:
            self.progress.set_fraction(1.0)
            self.progress.set_text("100%")
        self.process = None
        self.controls.set_sensitive(True)
        self.run_button.set_sensitive(True)
        self.cancel_button.set_sensitive(False)
        self.refresh_devices()
        return False

    def on_cancel(self, _button: Gtk.Button) -> None:
        """Request cancellation of the current operation."""
        if self.process and self.process.poll() is None:
            dialog = Gtk.MessageDialog(transient_for=self, modal=True, message_type=Gtk.MessageType.WARNING,
                                       text="Stop the current operation?")
            dialog.format_secondary_text("Stopping a bootloader write can leave this drive unbootable. "
                                         "Keep the drive connected until the worker has exited.")
            dialog.add_buttons("Continue working", Gtk.ResponseType.CANCEL, "Request stop", Gtk.ResponseType.OK)
            answer = dialog.run()
            dialog.destroy()
            if answer == Gtk.ResponseType.OK and self.process and self.process.poll() is None:
                try:
                    self.process.terminate()
                    self.status_label.set_text("Stop requested · keep the drive connected")
                except PermissionError:
                    self.status_label.set_text("Administrator operation in progress · keep the drive connected")

    def on_delete(self, *_args) -> bool:
        """Handle a window close request during an operation."""
        if self.process is not None:
            self.status_label.set_text("Wait for completion or cancel before closing.")
            return True
        return False

    def on_destroy(self, *_args) -> None:
        """End the GTK session and release process resources."""
        Gtk.main_quit()


def main() -> int:
    """Open the Ventoy device picker."""
    if not BACKEND.exists():
        print(f"Backend not found: {BACKEND}", file=sys.stderr)
        return 1
    VentoyWindow()
    Gtk.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
