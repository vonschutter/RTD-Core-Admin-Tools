"""Add the RTD category to one GNOME session, preserving other app folders."""
import ast
import os
import subprocess
import sys
from pathlib import Path

GRID = "org.gnome.desktop.app-folders"
FOLDER = GRID + ".folder:/org/gnome/desktop/app-folders/folders/RTD/"


def setting(action, schema, key, *args):
    return subprocess.check_output(
        ["gsettings", action, schema, key, *args], text=True, timeout=10
    ).strip()


def values(schema, key):
    # gsettings annotates an empty string array as "@as []".
    current = setting("get", schema, key)
    items = [] if current == "@as []" else ast.literal_eval(current)
    if not isinstance(items, list) or not all(isinstance(item, str) for item in items):
        raise ValueError(f"Unexpected GNOME setting: {key}")
    return items


def append_values(schema, key, additions):
    items = values(schema, key)
    updated = list(dict.fromkeys([*items, *additions]))
    # Only retire our old ID in the managed folder. A rollback restores
    # the launcher and the previous login helper can re-add it normally.
    retired = "rtd-oem-bundle-manager-legacy.desktop"
    if schema == FOLDER and key == "apps" and retired in updated and retired not in additions:
        updated.remove(retired)
    if updated != items:
        setting("set", schema, key, repr(updated))


def registered_apps():
    """Back up category matching with the installed launchers' desktop IDs."""
    live = Path(__file__).resolve().parent.parent
    if not (live / ".rtd-profile").is_file():
        return []
    folder = live.parent.parent / "usr/share/applications"
    excluded = values(FOLDER, "excluded-apps")
    apps = []
    for path in sorted(folder.glob("rtd-*.desktop")):
        if path.name in excluded or path.is_symlink() or not path.is_file():
            continue
        lines = path.read_text().splitlines()
        if "X-RTD-Managed=true" in lines and "NoDisplay=true" not in lines:
            if all("GNOME;" in line for line in lines if line.startswith("OnlyShowIn=")):
                apps.append(path.name)
    return apps


def migrate_studio_shortcut():
    # An older user-local Studio launcher takes precedence over the new
    # system entry. Only update the exact old generated layout.
    base = Path(os.environ.get("XDG_DATA_HOME") or Path.home() / ".local/share")
    path = base / "applications/rtd-theme-studio.desktop"
    if not base.is_absolute() or path.is_symlink() or not path.is_file():
        return
    lines = path.read_text().splitlines()
    if (len(lines) == 8 and lines[:4] == [
            "[Desktop Entry]", "Type=Application", "Name=RTD Theme Studio",
            "Comment=Create and manage your GNOME appearance"]
            and lines[4].startswith('Exec="') and lines[4].endswith('/rtd-theme-studio"')
            and lines[5:] == ["Icon=preferences-desktop-theme", "Terminal=false",
                              "Categories=Settings;DesktopSettings;"]):
        lines[-1] = "Categories=X-RTD;"
        path.write_text("\n".join(lines) + "\n")


def main():
    if os.geteuid() == 0 or "gnome" not in os.getenv("XDG_CURRENT_DESKTOP", "").lower():
        return
    if not ast.literal_eval(setting("get", FOLDER, "name")):
        setting("set", FOLDER, "name", "RTD")
    append_values(FOLDER, "categories", ["X-RTD"])
    append_values(FOLDER, "apps", registered_apps())
    append_values(GRID, "folder-children", ["RTD"])
    migrate_studio_shortcut()


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, SyntaxError, subprocess.SubprocessError) as error:
        sys.exit(f"Could not configure the RTD folder: {error}")
