#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  bundle_manager.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Browse and review RTD software choices with GTK 3 and PyGObject.
#:: Value:        Review software changes before authorizing package operations.
#:: Usage:        Open the picker as a desktop user through the bundle manager.
#:: Examples:     rtd-oem-bundle-manager (first login also offers optional RTD components)
#:: Dependencies: Python 3, GTK 3, PyGObject and the bundle worker.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Browse and review RTD software choices with GTK 3 and PyGObject.

Run rtd-oem-bundle-manager --install-menu as a desktop user. The Bash worker
requests permission for changes; use --noninteractive there for OEM defaults.
"""
import codecs
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango

HERE = Path(__file__).resolve().parent
LAUNCHER = str(HERE / "rtd-oem-bundle-manager")
STORES = {"native": "System", "flatpak": "Flathub", "snap": "Snap Store",
          "vendor": "Vendor", "extension": "GNOME Extensions", "setup": "System action"}


@dataclass
class App:
    key: str
    name: str
    state: str

    @property
    def source(self):
        """Identify the package source shown in the picker."""
        kind, package = self.key.split(":", 1)
        return STORES[kind] + ("  ·  " + package if kind != "setup" else "  ·  Cannot be undone")

    def eligible(self, remove):
        """Check whether an item can participate in the current operation."""
        if remove:
            return self.state == "installed" and not self.key.startswith("extension:")
        return self.state in ("missing", "action")


@dataclass
class Bundle:
    category: str
    name: str
    icon: str
    description: str
    apps: list = field(default_factory=list)

    @property
    def action(self):
        """Determine the requested package state transition."""
        return self.apps[0].state == "action"

    def matches(self, query, remove):
        """Match a search query against the catalog entry."""
        whole = query in f"{self.name} {self.category} {self.description}".casefold()
        return [app for app in self.apps if (not remove or app.eligible(True))
                and (whole or query in f"{app.name} {app.key}".casefold())]


def parse_catalog(lines):
    """Decode the worker’s inventory into picker records."""
    bundles = []
    keys = set()

    for line in lines:
        if line.startswith("@"):
            bundles.append(Bundle(*line[1:].split("|")))
            keys.clear()  # A title can also appear in another capability.
        else:
            app = App(*line.split("|"))
            if not bundles or app.key in keys or app.state not in ("missing", "installed", "unknown", "action"):
                raise ValueError(f"Invalid inventory row: {line}")
            keys.add(app.key)
            bundles[-1].apps.append(app)

    if not bundles or any(not item.apps for item in bundles):
        raise ValueError("No complete bundles found.")
    return bundles


class Selection:
    """Search never changes a pending request, including across bundles."""
    def __init__(self, bundles, remove=False):
        """Initialize selection and filtering state."""
        self.bundles = bundles
        self.remove = remove
        self.baskets = {False: set(), True: set()}
        self.oem = False
        self.setup = set()

    @property
    def selected(self):
        """Return the current package selection."""
        return self.setup if self.oem else self.baskets[self.remove]

    def filtered(self, text):
        """List entries matching the active filters."""
        query = text.strip().casefold()
        return [(bundle, matches) for bundle in self.bundles if bundle.action == self.oem
                if (matches := bundle.matches(query, self.remove))]

    def toggle(self, apps):
        """Change the selection of one catalog item."""
        eligible = {app.key for app in apps if app.eligible(self.remove)
                    and (app.state == "action") == self.oem}
        if self.oem:
            # One explicit review per non-reversible action. Software choices
            # remain in their own baskets, including after a failed install.
            if len(eligible) == 1:
                self.setup = set() if eligible == self.setup else eligible
            return
        if eligible and eligible <= self.selected:
            self.selected.difference_update(eligible)
        else:
            self.selected.update(eligible)

    def plan(self):
        """Collect the requested operations for review."""
        # A shared app (for example GIMP in two recipes) is a single change.
        unique = {}

        for bundle in self.bundles:

            for app in bundle.apps:
                if app.key in self.selected and app.eligible(self.remove):
                    unique.setdefault(app.key, app)

        items = list(unique.values())
        # e.g. remove selected plug-ins before their parent application.
        return list(reversed(items)) if self.remove else items


CSS = b"""
window#setup {background: #f5f8fc; color: #122e49; font: 14px sans-serif;}
window#setup.wide {
    background: radial-gradient(ellipse at 108% -12%, transparent 42%, rgba(119,218,255,.13) 42.1%, transparent 56%),
        radial-gradient(ellipse at -8% 115%, transparent 49%, rgba(54,181,245,.16) 49.1%, transparent 63%),
        linear-gradient(125deg, #082947, #005795 56%, #0089b9);
}
#panel {background: #f5f8fc; color: #122e49;}
.wide #panel {border-radius: 16px; box-shadow: 0 14px 40px rgba(0,20,45,.32);}
#mast, #foot {background: white; padding: 12px 24px;}
#mast {border-bottom: 1px solid #dfe7ef;}
#foot {border-top: 1px solid #dfe7ef;}
.wide #mast {border-radius: 16px 16px 0 0;}
.wide #foot {border-radius: 0 0 16px 16px;}
#badge {background: #edf5fd; color: #1763a0; padding: 6px 12px; border-radius: 20px; font-size: 12px; font-weight: bold;}
#body {padding: 20px 24px;}
#title {font-size: 24px; font-weight: bold; color: #102d49;}
#heading {font-size: 18px; font-weight: bold; color: #102d49;}
#hint {color: #50697e; font-size: 13px;}
#name {color: #152f48; font-weight: bold;}
#meta {color: #50697e; font-size: 12px;}
#section {color: #52718d; font-size: 11px; font-weight: bold; letter-spacing: 1px; margin: 8px 0 3px 4px;}
#good {color: #08735d; font-weight: bold;}
#blue {color: #0067bc; font-weight: bold;}
#danger {color: #b13625; font-weight: bold;}
#muted {color: #627d97;}
#detail {background: white; padding: 16px; border: 1px solid #d6e1eb; border-radius: 12px;}
#symbol {color: #176db6; background: #dceeff; border-radius: 10px; padding: 9px;}
#panel button, #panel entry {background: white; color: #334d65; border: 1px solid #ccd9e5; border-radius: 8px;
    padding: 7px 13px; box-shadow: none; text-shadow: none;}
#panel entry {padding: 4px 10px; caret-color: #122e49;}
#panel button:hover {background: #edf5ff; border-color: #6ea7d7;}
#panel button:focus, #panel entry:focus {outline: 2px solid #609ee4; outline-offset: -2px;}
#panel button#go {background: #006ec3; border-color: #006ec3; color: white; font-weight: bold;}
#panel button#go:hover {background: #045a9d;}
#panel button#remove {background: #b13625; border-color: #b13625; color: white; font-weight: bold;}
#panel button:disabled, #panel button#go:disabled {background: #eef2f6; color: #70849a; border-color: #d9e2ec;}
#panel button.small {font-size: 12px; padding: 5px 9px;}
#panel button.nav {padding: 8px 10px; border-color: transparent; background: transparent;}
#panel button.nav:hover {background: #e8f1fb;}
#panel button.item {padding: 11px 12px; border: 1px solid #dce6ef; border-radius: 10px;}
#panel button.item:disabled {background: #f6f9fc;}
#panel button.selected {background: #e5f2ff; border-color: #69a9e3; color: #0060ac; font-weight: bold;}
#panel button.minus {background: #fff1ee; border-color: #e89788; color: #ad3120; font-weight: bold;}
#panel button.item:hover {border-color: #0075ca;}
#panel viewport {background: transparent;}
progressbar trough, progressbar progress {min-height: 10px; border: none; border-radius: 8px;}
progressbar trough {background: #dce7f1;}
progressbar progress {background: linear-gradient(to right,#0069c1,#00a6d9);}
#output, #output text {background: #12283d; color: #e4f3ff; font: 12px monospace;}
.compact #body, .compact #detail {padding: 10px;}
.compact #mast, .compact #foot {padding: 6px 14px;}
"""


def box(parent, name="", gap=0, row=False, expand=False):
    """Create a layout container with consistent spacing."""
    widget = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL if row else Gtk.Orientation.VERTICAL, spacing=gap)
    widget.set_name(name)
    parent.pack_start(widget, expand, True, 0)
    return widget


def label(parent, text, name="hint", expand=False, wrap=False):
    """Create a label with the requested text alignment."""
    widget = Gtk.Label(label=text, xalign=0)
    widget.set_name(name)
    if wrap:
        widget.set_line_wrap(True)
        widget.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
    else:
        widget.set_ellipsize(Pango.EllipsizeMode.END)
    parent.pack_start(widget, expand, True, 0)
    return widget


def icon(parent, name, style="muted", large=False):
    """Resolve a catalog icon for display."""
    theme = Gtk.IconTheme.get_default()
    symbol = next((candidate for candidate in (name + "-symbolic", name, "application-x-executable-symbolic")
                   if theme.has_icon(candidate)), "application-x-executable")
    widget = Gtk.Image.new_from_icon_name(symbol, Gtk.IconSize.LARGE_TOOLBAR if large else Gtk.IconSize.BUTTON)
    widget.set_name(style)
    widget.set_valign(Gtk.Align.CENTER)
    parent.pack_start(widget, False, False, 0)
    return widget


def button(parent, text, callback, style="", small=False):
    """Build a button and connect its handler."""
    widget = Gtk.Button(label=text) if text else Gtk.Button()
    if style:
        widget.set_name(style)
    if small:
        widget.get_style_context().add_class("small")
    widget.set_valign(Gtk.Align.CENTER)
    widget.connect("clicked", lambda *_: callback())
    parent.pack_start(widget, False, False, 0)
    return widget


def clear(parent):
    """Remove the current child widgets."""

    for child in parent.get_children():
        child.destroy()


def scrollbox(parent, gap=6):
    """Wrap long content in a scrolling viewport."""
    scroll = Gtk.ScrolledWindow()
    scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
    parent.pack_start(scroll, True, True, 0)
    content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=gap)
    content.set_margin_end(6)
    scroll.add(content)
    return content


def first_login_command(base, themes, workstation):
    """Add requested apps through Setup without dropping any managed features."""
    command = ["/bin/bash", str(base / "rtd-me.sh.cmd"), "--noninteractive"]
    parts = []
    if themes:
        parts = (base / ".rtd-components").read_text().strip().split(",")
        if "themes" not in parts:
            parts.append("themes")
        command += ["--profile", (base / ".rtd-profile").read_text().strip()]
    if workstation:
        parts.append("workstation")
    return command + ["--components", ",".join(parts)] if parts else []


class Panel(Gtk.Box):
    def do_get_preferred_width(self):
        """Report the widget width needed for the current layout."""
        minimum, _ = Gtk.Box.do_get_preferred_width(self)
        return minimum, max(966, minimum)

    def do_get_preferred_height_for_width(self, width):
        """Measure the content at the available width."""
        minimum, _ = Gtk.Box.do_get_preferred_height_for_width(self, width)
        return minimum, max(724, minimum)


class Manager(Gtk.Window):
    def __init__(self, option):
        """Initialize the application window and inventory controls."""
        GLib.set_prgname("rtd-oem-bundle-manager")
        super().__init__(title="RTD Software Bundles")
        css = Gtk.CssProvider()
        css.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        self.set_name("setup")
        Gtk.IconTheme.get_default().prepend_search_path(str(HERE / "Media_files"))
        self.set_icon_name(GLib.get_prgname())
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_default_size(966, 724)
        self.connect("delete-event", self.close_window)
        self.connect("window-state-event", self.window_state)
        self.connect("key-press-event", self.key)
        self.connect("size-allocate", self.fit)
        self.full = False
        self.running = False
        self.remove = option in ("--remove-menu", "--installed")
        self.active = None
        self.model = None
        self.query = ""
        self.panel = Panel(orientation=Gtk.Orientation.VERTICAL, halign=Gtk.Align.CENTER, valign=Gtk.Align.CENTER)
        self.panel.set_name("panel")
        self.add(self.panel)
        mast = box(self.panel, "mast", 12, row=True)
        try:
            art = GdkPixbuf.Pixbuf.new_from_file_at_scale(str(HERE / "image/runtime-data.png"), 306, 204, True)
            mast.pack_start(Gtk.Image.new_from_pixbuf(art.new_subpixbuf(28, 64, 226, 64)), False, False, 0)
        except (GLib.Error, TypeError):
            label(mast, "RunTime Data", "heading")
        box(mast, expand=True)
        self.badge = label(mast, "RTD   /   Software Bundles", "badge")
        self.badge.set_valign(Gtk.Align.CENTER)
        self.mode = button(mast, "F11", self.toggle_fullscreen, small=True)
        self.mode.set_always_show_image(True)
        self.body = box(self.panel, "body", 14, expand=True)
        self.foot = box(self.panel, "foot", 10, row=True)
        self.fullscreen()
        self.show_all()
        if os.environ.get("RTD_FIRST_LOGIN") == "1" and not os.geteuid():
            self.first_login()
        else:
            self.refresh()
        if option == "--about":
            GLib.idle_add(self.about)

    def first_login(self):
        """Keep OEM apps separate from package removal and irreversible setup actions."""
        base = HERE.parents[1]
        self.page("Choose OEM applications")
        label(self.body, "Install for all users, then choose software bundles. You can also skip this step.", wrap=True)
        missing = os.environ.get("RTD_MISSING_EXTENSIONS")
        if missing:
            label(self.body, "Some GNOME extensions were unavailable. Check /var/log/rtd/setup.log, "
                  f"then retry: sudo rtd-gnome-shell-extension-installer {missing} --yes", "danger", wrap=True)
        choices = []
        for name, installed, default in (
                ("Theme Studio Plus!", (base / "themes/plus-themes.sh").is_file(), True),
                ("Virtualization Workstation", Path("/opt/rtd-virtualization-workstation/.rtd-files").exists(), False)):
            check = Gtk.CheckButton(label=name + ("  ·  Installed" if installed else ""))
            check.set_active(not installed and default)
            check.set_sensitive(not installed)
            self.body.pack_start(check, False, False, 0)
            choices.append(check)
        status = label(self.body, "", "hint", wrap=True)

        def proceed():
            """Run Setup once; on failure leave the choices and retry controls intact."""
            try:
                command = first_login_command(base, *(c.get_active() for c in choices))
            except OSError as error:
                status.set_text(str(error))
                return
            if not command:
                self.refresh()
                return
            self.running = True
            self.panel.set_sensitive(False)
            status.set_text("Preparing RTD applications…")

            def completed(code):
                self.running = False
                self.panel.set_sensitive(True)
                if not self.get_visible():
                    Gtk.main_quit()
                elif code:
                    status.set_text(f"Setup failed (exit {code}). See /var/log/rtd/setup.log. Retry or skip to bundles.")
                else:
                    self.refresh()

            self.run(command, lambda line: status.set_text(line[:240]), completed)

        button(self.foot, "Skip to bundles", self.refresh)
        button(self.foot, "Continue", proceed, "go")
        self.panel.show_all()

    def fit(self, widget, allocation):
        """Fit the window to the available work area."""
        style = self.get_style_context()
        if allocation.height < 705 or allocation.width < 850:
            style.add_class("compact")
        else:
            style.remove_class("compact")
        self.badge.set_visible(allocation.width >= 580)

    def window_state(self, widget, event):
        """Track changes in window presentation."""
        self.full = bool(event.new_window_state & Gdk.WindowState.FULLSCREEN)
        wide = self.full or event.new_window_state & Gdk.WindowState.MAXIMIZED
        style = self.get_style_context()
        if wide:
            style.add_class("wide")
        else:
            style.remove_class("wide")
        self.panel.set_margin_start(18 if wide else 0)
        self.panel.set_margin_end(18 if wide else 0)
        self.panel.set_margin_top(12 if wide else 0)
        self.panel.set_margin_bottom(12 if wide else 0)
        self.mode.set_label("Esc" if self.full else "F11")
        self.mode.set_image(Gtk.Image.new_from_icon_name(
            "view-restore-symbolic" if self.full else "view-fullscreen-symbolic", Gtk.IconSize.BUTTON))
        self.mode.set_tooltip_text("Exit full screen (Esc)" if self.full else "Full screen (F11)")

    def toggle_fullscreen(self):
        """Switch between normal and full-screen browsing."""
        if self.full:
            self.unfullscreen()
        else:
            self.fullscreen()

    def key(self, widget, event):
        """Handle keyboard shortcuts in the picker."""
        if event.keyval == Gdk.KEY_Escape:
            self.unfullscreen()
        elif event.keyval == Gdk.KEY_F11:
            self.toggle_fullscreen()
        elif event.keyval == Gdk.KEY_f and event.state & Gdk.ModifierType.CONTROL_MASK and self.search:
            self.search.grab_focus()
        else:
            return False
        return True

    def close_window(self, *_):
        """Handle a close request without losing active work."""
        if self.running:
            self.hide()
        else:
            Gtk.main_quit()
        return True

    def about(self):
        """Display bundle manager information."""
        dialog = Gtk.MessageDialog(transient_for=self, modal=True, buttons=Gtk.ButtonsType.CLOSE,
                                   text="RTD Software Bundles")
        dialog.format_secondary_text("Choose an entire capability or just the titles you need. "
                                     "Installed counts reflect system packages, not personal Flatpaks. "
                                     "Review changes before authentication. Esc leaves full screen; F11 toggles it.")
        dialog.run()
        dialog.destroy()
        return False

    def page(self, title):
        """Switch to the requested view."""
        self.search = None
        clear(self.body)
        clear(self.foot)
        row = box(self.body, row=True, gap=8)
        label(row, title, "title", True)
        return row

    def refresh(self):
        """Request a fresh catalog from the worker."""
        self.page("Checking installed software")
        label(self.body, "Reading system packages, Flatpaks and Snaps…")
        button(self.foot, "Close", self.close_window)
        self.panel.show_all()
        lines = []
        self.run(["/bin/bash", LAUNCHER, "--catalog"], lines.append, lambda code: self.loaded(code, lines))

    def loaded(self, code, lines):
        """Reconcile worker output with the displayed inventory."""
        try:
            if code:
                raise ValueError("\n".join(lines[-5:]) or "The software inventory could not be read.")
            bundles = parse_catalog(lines)
        except (ValueError, TypeError) as error:
            self.page("Cannot read the software inventory")
            label(self.body, str(error), "danger", True, True)
            button(self.foot, "Close", self.close_window)
            button(self.foot, "Try again", self.refresh, "go")
            self.panel.show_all()
            return
        previous = self.model
        self.model = Selection(bundles, self.remove)
        if previous:
            self.model.oem = previous.oem
            self.model.setup = {a.key for b in bundles if b.action for a in b.apps
                                if a.key in previous.setup}

            for mode, keys in previous.baskets.items():
                self.model.baskets[mode] = {app.key for bundle in bundles for app in bundle.apps
                                            if app.key in keys and app.eligible(mode)}

        self.browse()

    def browse(self):
        """Show the catalog browsing view."""
        row = self.page("Software bundles")
        self.add_tab = button(row, "Add software", lambda: self.change_mode(False))
        self.remove_tab = button(row, "Remove software", lambda: self.change_mode(True))
        self.oem_tab = button(row, "OEM setup", lambda: self.change_mode(False, oem=True))
        button(row, "Refresh", self.refresh, small=True)
        self.search = Gtk.SearchEntry(placeholder_text="Search capabilities or applications  ·  Ctrl+F")
        self.search.set_tooltip_text("Search by capability, application or package name (Ctrl+F)")
        self.search.set_text(self.query)
        self.search.connect("search-changed", self.search_changed)
        self.body.pack_start(self.search, False, False, 0)
        self.split = box(self.body, gap=14, row=True, expand=True)
        self.nav = scrollbox(self.split, 3)
        self.nav.set_size_request(244, -1)
        self.detail = box(self.split, "detail", 10, expand=True)
        self.status = label(self.foot, "", "hint", True)
        self.reset = button(self.foot, "Clear", self.clear_selection)
        button(self.foot, "Close", self.close_window)
        self.review_button = button(self.foot, "Review changes", self.review, "go")
        self.populate()
        self.panel.show_all()
        if self.active in self.nav_rows:
            self.nav_rows[self.active][0].grab_focus()

    def change_mode(self, remove, oem=False):
        """Switch the picker between package operations."""
        if remove == self.remove and self.model.oem == oem:
            return
        self.remove = self.model.remove = remove
        self.model.oem = oem
        self.query = ""
        self.search.set_text("")
        self.populate()

    def search_changed(self, entry):
        """Update filtering from the search field."""
        self.query = entry.get_text()
        self.populate()

    def populate(self):
        """Populate the current category with matching entries."""
        clear(self.nav)
        self.nav_rows = {}
        self.matches = self.model.filtered(self.query)

        for tab in (self.add_tab, self.remove_tab, self.oem_tab):
            tab.get_style_context().remove_class("selected")
            tab.get_style_context().remove_class("minus")

        tab = self.oem_tab if self.model.oem else self.remove_tab if self.remove else self.add_tab
        tab.get_style_context().add_class("minus" if self.remove else "selected")
        category = None

        for bundle, apps in self.matches:
            if category != bundle.category:
                category = bundle.category
                label(self.nav, category.upper(), "section")
            item = button(self.nav, "", lambda b=bundle: self.show_bundle(b.name))
            item.get_style_context().add_class("nav")
            item.get_accessible().set_name(bundle.name)
            content = Gtk.Box(spacing=8)
            item.add(content)
            icon(content, bundle.icon)
            label(content, bundle.name, "name", True)
            count = label(content, "", "meta")
            item.set_tooltip_text(bundle.description + "  ·  Count: installed / total")
            self.nav_rows[bundle.name] = (item, count)

        self.nav.show_all()
        if self.active not in self.nav_rows:
            self.active = next((b.name for b, apps in self.matches if any(a.eligible(self.remove) for a in apps)),
                               self.matches[0][0].name if self.matches else None)
        self.show_bundle(self.active)

    def show_bundle(self, name):
        """Display the applications in a bundle."""
        self.active = name
        clear(self.detail)
        self.app_rows = {}
        if name is None:
            label(self.detail, "No matching software", "heading", True)
        else:
            bundle, apps = next((b, items) for b, items in self.matches if b.name == name)
            header = box(self.detail, row=True, gap=10)
            icon(header, bundle.icon, "symbol", True)
            title = box(header, gap=2, expand=True)
            label(title, name, "heading")
            self.counter = label(title, "", "meta")
            self.bulk = None
            if not bundle.action:
                self.bulk = button(header, "", lambda: self.toggle(apps), small=True)
            label(self.detail, bundle.description, "hint", wrap=True)
            entries = scrollbox(self.detail)

            for app in apps:
                item = button(entries, "", lambda a=app: self.toggle([a]))
                item.get_style_context().add_class("item")
                item.get_accessible().set_name(app.name)
                item.set_tooltip_text(app.name + " · " + app.source)
                content = Gtk.Box(spacing=10)
                item.add(content)
                info = box(content, gap=4, expand=True)
                label(info, app.name, "name", wrap=True)
                label(info, app.source, "meta")
                state = label(content, "", "meta")
                mark = icon(content, "list-add")
                self.app_rows[app.key] = (item, state, mark)

            if any(a.state == "unknown" for a in apps):
                label(self.detail, "Inventory unavailable. Check the package service and refresh.", "danger", wrap=True)
        self.sync()
        self.detail.show_all()

    def clear_selection(self):
        """Discard pending package choices."""
        self.model.selected.clear()
        self.sync()

    def toggle(self, apps):
        """Update one package choice from its control."""
        self.model.toggle(apps)
        self.sync()

    def sync(self):
        """Reflect the selection in counts and action buttons."""
        selected = self.model.selected
        count = len(selected)
        action = "remove" if self.remove else "add"

        for bundle, apps in self.matches:
            item, indicator = self.nav_rows[bundle.name]
            style = item.get_style_context()
            if bundle.name == self.active:
                style.add_class("selected")
            else:
                style.remove_class("selected")
            picked = sum(a.key in selected for a in bundle.apps)
            installed = sum(a.state == "installed" for a in bundle.apps)
            indicator.set_text(f"✓ {picked}" if picked else ("" if bundle.action else f"{installed}/{len(bundle.apps)}"))
            indicator.set_name("blue" if picked else "meta")
            if bundle.name != self.active:
                continue
            eligible = [a for a in apps if a.eligible(self.remove)]
            if self.bulk:
                all_selected = eligible and all(a.key in selected for a in eligible)
                noun = "matches" if self.query and len(eligible) != sum(a.eligible(self.remove) for a in bundle.apps) else "bundle"
                self.bulk.set_label(("Clear" if all_selected else action.capitalize()) + " " + noun)
                self.bulk.set_sensitive(bool(eligible))
            self.counter.set_text("Apply individually" if bundle.action else
                                  f"{installed} of {len(bundle.apps)} installed   ·   {picked} selected")

            for app in apps:
                item, state, mark = self.app_rows[app.key]
                chosen = app.key in selected
                item.set_sensitive(app.eligible(self.remove))
                style = item.get_style_context()
                style.remove_class("selected")
                style.remove_class("minus")
                if chosen:
                    style.add_class("minus" if self.remove else "selected")
                    text, color, symbol = ("Remove", "danger", "list-remove") if self.remove else ("Selected", "blue", "object-select")
                elif app.state == "unknown":
                    text, color, symbol = "Unavailable", "muted", "dialog-warning"
                elif app.state == "installed":
                    text, color, symbol = "Installed", "good", "list-remove" if self.remove else "object-select"
                else:
                    text, color, symbol = "Apply" if bundle.action else "Add", "muted", "list-add"
                state.set_text(text)
                state.set_name(color)
                mark.set_name(color)
                mark.set_from_icon_name(symbol + "-symbolic", Gtk.IconSize.BUTTON)

        self.reset.set_sensitive(bool(count))
        self.review_button.set_sensitive(bool(count))
        if self.model.oem:
            summary = "One action selected." if count else "Select one OEM action to review."
            if self.model.baskets[False] or self.model.baskets[True]:
                summary += " Your software choices are saved."
        elif count:
            summary = f"{count} selected to {action}"
        else:
            summary = "Select installed apps to remove." if self.remove else "Select a bundle or individual applications."
        self.status.set_text(summary)

    def review(self):
        """Present the planned changes before elevation."""
        plan = self.model.plan()
        if not plan:
            return
        action = plan[0].state == "action"
        verb = "Apply" if action else "Remove" if self.remove else "Install"
        self.page("Review changes")
        note = ("This changes system settings. It is not a reversible software installation." if action else
                "These system packages will be removed for all users, even if installed outside RTD. "
                "Check for shared tools and back up your data first." if self.remove else
                "RTD will install these titles for all users and resolve their dependencies automatically.")
        label(self.body, note, "danger" if action or self.remove else "hint", wrap=True)
        if not self.remove:
            stores = {a.key.split(":")[0] for a in plan}
            extras = []
            if "flatpak" in stores:
                extras.append("Flatpak and the Flathub repository")
            if "snap" in stores:
                extras.append("Snap support")
            if "extension" in stores:
                extras.append("GNOME Shell extensions from extensions.gnome.org (sign out to load)")
            if "vendor" in stores:
                extras.append("vendor downloads or repositories")
            if extras:
                label(self.body, "May also set up: " + "; ".join(extras) + ".", "hint", wrap=True)
        listing = scrollbox(self.body)

        for app in plan:
            row = box(listing, "detail", 6, True)
            label(row, app.name, "name", True, True)
            label(row, app.source, "meta")

        label(self.foot, f"{len(plan)} selected", "hint", True)
        button(self.foot, "Back", self.browse)
        button(self.foot, verb, lambda: self.apply(plan), "remove" if self.remove or action else "go")
        self.panel.show_all()

    def apply(self, plan):
        """Submit the reviewed selection to the package worker."""
        self.running = True
        self.page("Removing software" if self.remove else "Applying changes")
        self.current = label(self.body, "Waiting for administrator authorization…", "blue", wrap=True)
        self.bar = Gtk.ProgressBar()
        self.body.add(self.bar)
        self.results = label(self.body, "", "hint", wrap=True)
        label(self.body, "Activity log", "name")
        scroll = Gtk.ScrolledWindow()
        scroll.set_policy(Gtk.PolicyType.EXTERNAL, Gtk.PolicyType.AUTOMATIC)
        self.body.pack_start(scroll, True, True, 0)
        self.log = Gtk.TextView(editable=False, cursor_visible=False, wrap_mode=Gtk.WrapMode.WORD_CHAR,
                                left_margin=12, right_margin=12, top_margin=9, bottom_margin=9)
        self.log.set_name("output")
        scroll.add(self.log)
        scroll.get_vadjustment().connect("changed", lambda a: a.set_value(a.get_upper() - a.get_page_size()))
        self.status = label(self.foot, f"0 of {len(plan)} completed", "hint", True)
        button(self.foot, "Hide", self.close_window)
        self.panel.show_all()
        items = {a.key: a for a in plan}
        finished = set()
        success = set()

        def output(line):
            """Append worker messages to the activity view."""
            event, _, key = line.partition(" ")
            if key in items and event == "RTD_BEGIN":
                self.current.set_text(f"Step {len(finished) + 1} of {len(plan)}   ·   {items[key].name}")
                return
            if key in items and event in ("RTD_OK", "RTD_FAILED"):
                finished.add(key)
                if event == "RTD_OK":
                    success.add(key)
                    self.model.selected.discard(key)
                self.bar.set_fraction(len(finished) / len(plan))
                self.status.set_text(f"{len(finished)} of {len(plan)} completed")
                line = ("✓  " if key in success else "✕  ") + items[key].name
            buf = self.log.get_buffer()
            buf.insert(buf.get_end_iter(), re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", line)[:2000] + "\n")
            if buf.get_line_count() > 600:
                buf.delete(buf.get_start_iter(), buf.get_iter_at_line(100))

        def done(code):
            """Handle the worker result and refresh package state."""
            self.running = False
            if not self.get_visible():
                Gtk.main_quit()
                return
            pending = [a for a in plan if a.key not in success]
            failed = bool(code or pending)
            self.current.set_name("danger" if failed else "good")
            self.current.set_text("Authorization cancelled or denied" if code in (126, 127) and not finished else
                                  "Some changes need attention" if failed else "Changes complete")
            details = ", ".join(a.name for a in pending[:3])
            if len(pending) > 3:
                details += f" and {len(pending) - 3} more"
            self.results.set_text("Not completed: " + details if pending else
                                  "Check the activity log for details." if failed else "All selected changes succeeded.")
            clear(self.foot)
            label(self.foot, f"{len(success)} of {len(plan)} successful", "hint", True)
            button(self.foot, "Close", self.close_window)
            button(self.foot, "Back to bundles", self.refresh, "" if pending else "go")
            if pending:
                button(self.foot, "Retry failed", lambda: self.apply(pending), "go")
            self.foot.show_all()

        elevate = []
        if os.geteuid():
            if shutil.which("pkexec"):
                elevate = ["pkexec"]
            elif shutil.which("sudo") and sys.stdin.isatty():
                self.current.set_text("Press Esc and check the terminal for a password prompt.")
                elevate = ["sudo", "-H"]
            else:
                output("Administrator authorization is unavailable. Run from a terminal with sudo or enable PolicyKit.")
                done(1)
                return
        self.run(elevate + ["/bin/bash", LAUNCHER, "--apply", "remove" if self.remove else "install",
                            *items], output, done)

    def run(self, command, output, done):
        """Keep GTK responsive even during package database and network waits."""
        try:
            child = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                     stdin=subprocess.DEVNULL)
        except OSError as error:
            output(str(error))
            done(1)
            return
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        partial = ""

        def receive(channel, condition):
            """Receive a worker update for the GTK session."""
            nonlocal partial
            data = os.read(channel.fileno(), 16384)
            lines = re.split(r"[\r\n]", partial + decoder.decode(data, final=not data))
            partial = lines.pop()

            for line in lines:
                if line:
                    output(line)

            if data:
                return True
            if partial:
                output(partial)
            child.stdout.close()
            done(child.wait())
            return False

        GLib.io_add_watch(child.stdout, GLib.IO_IN | GLib.IO_ERR | GLib.IO_HUP, receive)


if __name__ == "__main__":
    if not Gtk.init_check()[0]:
        sys.exit("Unable to open the desktop session. Run as the logged-in user.")
    manager = Manager(sys.argv[1] if len(sys.argv) > 1 else "")
    Gtk.main()
