"""Compose verified RTD checkouts, activate one tree and reconcile its public entries."""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

RECEIPT = ".rtd-install.json"
PROFILES = ("headless", "desktop", "vdi")
LEGACY = {"rtd", "rtd-user-bakup", "rtd-minercraft-server", "rtd-software-bundle-manager", "rtd-oem-bundle-manager-legacy",
          "rtd-hardware-information", "rtd-app-runner", "rtd-steam-world-of-tanks-utility",
          "rtd-steam-world-of-warships-utility", "rtd-theme-studio", "rtd-macos-kvm-gui", "rtd-oem-tweaks"}


# XDG menus consume the merge file; GNOME Shell uses per-user app folders.
MENU_PATH = "etc/xdg/menus/applications-merged/rtd.menu"
DIRECTORY_PATH = "usr/share/desktop-directories/rtd.directory"
AUTOSTART_PATH = "etc/xdg/autostart/rtd-app-folder.desktop"
BACKGROUND_XML = "usr/share/gnome-background-properties/rtd-themes.xml"
BACKGROUND_LINK = "usr/share/backgrounds/RTD"
MENU_FILES = {MENU_PATH, DIRECTORY_PATH, AUTOSTART_PATH, BACKGROUND_XML, BACKGROUND_LINK}


def menu_entries(live):
    return {
        MENU_PATH: ("file", """<!DOCTYPE Menu PUBLIC "-//freedesktop//DTD Menu 1.0//EN"
 "http://www.freedesktop.org/standards/menu-spec/1.0/menu.dtd">
<!-- X-RTD-Managed=true -->
<Menu>
  <Name>Applications</Name>
  <Menu>
    <Name>RTD</Name>
    <Directory>rtd.directory</Directory>
    <Include><Category>X-RTD</Category></Include>
  </Menu>
</Menu>
"""),
        DIRECTORY_PATH: ("file", """[Desktop Entry]
Type=Directory
Name=RTD
Icon=applications-other
X-RTD-Managed=true
"""),
        AUTOSTART_PATH: ("file", f"""[Desktop Entry]
Type=Application
Name=RTD application folder
Exec=/usr/bin/python3 -I "{live}/core/rtd-app-folder.py"
OnlyShowIn=GNOME;
NoDisplay=true
Terminal=false
X-RTD-Managed=true
"""),
    }


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    if path.is_symlink():
        return "link:" + os.readlink(path)
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def write_json(path, data):
    temporary = path.with_suffix(".tmp")
    with temporary.open("x") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def inside(tree, relative):
    path = tree / relative
    require(not Path(relative).is_absolute() and ".." not in Path(relative).parts, relative)
    require(path.parent.resolve() == path.parent, f"Unexpected symlink in {path.parent}")
    return path


def wallpaper_entries(tree, live, files):
    """Prepare reversible XDG entries before publishing a managed Themes tree.

    Only shipped images participate. The XML renderer is verified against the
    checkout or installed receipt before use, not discovered on PATH.
    """
    folder = Path("themes/wallpaper")
    names = [Path(name).name for name in files if Path(name).parent == folder
             and Path(name).suffix.lower() in (".jpg", ".jpeg", ".png")]
    require(names, "Theme Studio has no bundled wallpapers")
    renderer = "modules/Theme-Studio/wallpaper_catalog.py"
    require(renderer in files and digest(inside(tree, renderer)) == files[renderer],
            "Missing or modified Theme Studio wallpaper catalog helper")
    root = live.parent.parent
    catalog = inside(root, BACKGROUND_XML)
    xml = subprocess.check_output(
        [sys.executable, "-I", "-B", tree / renderer, live / folder, catalog.parent],
        input=json.dumps(names).encode()).decode("utf-8")
    require("<!-- RTD Themes -->" in xml, "Invalid wallpaper catalog")
    return {BACKGROUND_XML: ("file", xml), BACKGROUND_LINK: ("link", str(live / folder))}


def registry(tree, live, profile, files=None):
    """The same discovery rules serve initial installation and later registration."""
    # SUSE menus may ignore a custom-only category without the XDG merge.
    # Preserve the RTD folder and provide a standard fallback for those menus.
    release = live.parent.parent / "etc/os-release"
    suse = release.is_file() and re.search(r'^(?:ID|ID_LIKE)=.*(?:suse|sles)', release.read_text(), re.M | re.I)
    categories = "X-RTD;System;" if suse else "X-RTD;"
    entries = {}
    seen = set()
    for descriptor in sorted(tree.glob("modules/*/*tools.json")):
        folder = descriptor.parent
        for cmd, gui in json.loads(descriptor.read_text()).items():
            require(re.fullmatch(r"rtd-[\w.-]+", cmd) and cmd not in seen, f"Invalid or duplicate command: {cmd}")
            seen.add(cmd)
            source = inside(tree, (folder / cmd).relative_to(tree))
            require(source.is_file() and not source.is_symlink() and os.access(source, os.X_OK), f"Invalid executable: {source}")
            target = live / source.relative_to(tree)
            entries["usr/local/bin/" + cmd] = ("link", str(target))
            if not gui or profile == "headless":
                continue
            if gui.get("requires"):
                companion = inside(tree, folder.relative_to(tree) / gui["requires"])
                require(companion.is_file(), f"Missing GUI: {companion}")
            args = gui.get("args", [])
            require(all(re.fullmatch(r"--[a-z-]+", arg) for arg in args), cmd)
            lines = ["[Desktop Entry]", "Type=Application", "Name=" + gui["name"],
                     "Exec=" + " ".join([f'"{target}"'] + args), "TryExec=" + str(target),
                     "Path=" + str(target.parent), "Icon=" + gui["icon"], "Terminal=false",
                     "Categories=" + categories, "X-RTD-Managed=true"]
            if gui.get("only"):
                lines.append("OnlyShowIn=" + gui["only"])
            require(all("\n" not in line for line in lines), cmd)
            entries["usr/share/applications/" + cmd + ".desktop"] = ("file", "\n".join(lines) + "\n")
    require("rtd-self-update" in seen and "rtd-simple-support-tool" in seen, "Incomplete Core registry")
    if profile in ("desktop", "vdi"):
        require((tree / "core/rtd-app-folder.py").is_file(), "Missing GNOME app-folder helper")
        entries.update(menu_entries(live))
        if files and "modules/Theme-Studio/rtd-theme-studio" in files:
            entries.update(wallpaper_entries(tree, live, files))
    return entries


def snapshot(path):
    if path.is_symlink():
        return ["link", os.readlink(path)]
    if not path.exists():
        return None
    require(path.is_file() and path.suffix in (".desktop", ".menu", ".directory", ".xml"), f"Refusing to overwrite {path}")
    return ["file", path.read_text()]


def apply(root, entries):
    for relative, value in entries.items():
        path = inside(root, relative)
        if not value:
            path.unlink(missing_ok=True)
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            new = Path(temp) / path.name
            kind, content = value
            if kind == "link":
                new.symlink_to(content)
            else:
                new.write_text(content, encoding="utf-8")
                new.chmod(0o644)
            new.replace(path)


def changes(root, live, desired, old):
    """Never adopt unrelated commands, local overrides or arbitrary filesystem paths."""
    desired = dict(desired)
    for rel in old:
        require(rel in MENU_FILES or re.fullmatch(r"usr/(local/bin/rtd-[\w.-]+|share/applications/rtd[\w.-]*\.desktop)", rel), rel)
        desired.setdefault(rel, None)
    for name in LEGACY:
        rel = f"usr/share/applications/{name}.desktop"
        path = root / rel
        if path.is_file() and not path.is_symlink() and (
                f"Exec={live}/modules/" in path.read_text() or "X-RTD-Managed=true" in path.read_text()):
            desired.setdefault(rel, None)
    for path in (root / "usr/local/bin").glob("rtd-*"):
        if path.is_symlink() and os.readlink(path).startswith(f"{live}/modules/"):
            desired.setdefault(str(path.relative_to(root)), None)
    undo = {}
    for rel, value in list(desired.items()):
        path = inside(root, rel)
        before = snapshot(path)
        if before and rel == BACKGROUND_LINK:
            owned = before == ["link", str(live / "themes/wallpaper")]
        elif before and rel == BACKGROUND_XML:
            owned = before[0] == "file" and "<!-- RTD Themes -->" in before[1]
        elif before and before[0] == "link":
            owned = before[1].startswith(f"{live}/modules/")
        elif before:
            owned = "X-RTD-Managed=true" in before[1] or f"Exec={live}/modules/" in before[1]
        else:
            owned = True
        if not owned and value is None:
            del desired[rel]
            continue
        require(owned, f"Local entry conflicts with RTD: {path}")
        undo[rel] = before
    return desired, undo


def assemble(stage, candidate, installer, revisions, previous, repair):
    managed = {}
    for component in revisions:
        directory = stage / component
        if component == "themes":
            require((directory / "plus-themes.sh").is_file(), "Missing theme payload")
        for relative in subprocess.check_output(["git", "-C", directory, "ls-files", "-z"]).decode().split("\0"):
            if not relative:
                continue
            name = Path(relative)
            if set(name.parts) & {"tests", "__pycache__", ".gitignore", ".git"}:
                continue
            if component == "core" and relative in ("docs/REPOSITORY_INDEX.md", "docs/RTD_LIBRARY_USAGE.csv"):
                continue
            # Theme applications share the public module layout and registry.
            # Theme assets and the legacy installer stay under /opt/rtd/themes.
            if component == "themes" and not (name.parts[0] == "modules" and len(name.parts) > 2):
                name = Path("themes") / name
            elif component == "desktop" and (len(name.parts) == 1 or relative == "modules/README.md"):
                name = Path("docs/desktop") / name
            elif component == "desktop" and name.parts[0] == "docs":
                name = Path("docs/desktop") / name.relative_to("docs")
            require(str(name) not in managed, f"Component collision: {name}")
            managed[str(name)] = directory / relative
    managed["rtd-me.sh.cmd"] = installer
    hashes = {}
    for relative, src in managed.items():
        dest = inside(candidate, relative)
        require(not src.is_symlink(), f"Unexpected source symlink: {src}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() or dest.is_symlink():
            require(not dest.is_symlink() and dest.is_file(), f"Unsafe destination: {dest}")
            if relative in previous and not repair:
                require(digest(dest) in (previous[relative], digest(src)),
                        f"Local change to {relative}; back it up and use --repair")
            dest.unlink()
        shutil.copy2(src, dest)
        if relative.startswith("docs/desktop/") and dest.suffix == ".md":
            dest.write_text(dest.read_text().replace("](../modules/", "](../../modules/"))
        hashes[relative] = digest(dest)
    for relative in previous.keys() - managed.keys():
        dest = inside(candidate, relative)
        if dest.is_file() or dest.is_symlink():
            require(digest(dest) == previous[relative] or repair, f"Modified obsolete file: {relative}")
            dest.unlink()
    for name in ("_rtd_library", "_branding.info", "_locations.info", "_rtd_recipies.info",
                 "rtd-oem-enable-config.sh", "rtd-oem-linux-config.sh"):
        require("core/" + name in managed, f"Missing Core file {name}")
    # Verify both generated consumers before activating or backing up anything.
    # No PyYAML or compiler is required on a minimal target. This checks for a
    # mixed build, not publisher identity (that is the checkout's responsibility).
    catalog = json.loads((candidate / "core/software/catalog.json").read_text())
    require(catalog.get("version") == 1 and catalog.get("bash") == hashes["core/_rtd_recipies.info"],
            "Mismatched RTD recipe artifacts. Rebuild core/software/build.py in the source checkout.")
    for name in ("packages.yaml", "recipes.yaml", "handlers.sh"):
        require(catalog.get("inputs", {}).get(name) == hashes["core/software/" + name],
                f"Stale software catalog: {name}. Run python3 core/software/build.py in the source checkout.")
    if "desktop" in revisions:
        require("modules/rtd-oem-tweaks.mod/rtd-oem-tweaks" in managed, "Incomplete Desktop checkout")
        require("modules/rtd-oem-tweaks.mod/tools.json" in managed, "Missing Desktop registry")
    if "themes" in revisions:
        for name in ("rtd-theme-studio", "studio.py", "theme_archives.py", "tools.json", "packs.json",
                     "terminal_fonts.json", "catalog.json"):
            required = "modules/Theme-Studio/" + name
            require(required in managed, f"Incomplete Themes checkout: {required}")
    subprocess.run(["bash", "-n", candidate / "core/_rtd_library"], check=True)
    subprocess.run(["bash", "-c", 'source "$1/core/_rtd_library" "" && library::is_ready "" oem::register_all_tools',
                    "verify", candidate], env=dict(os.environ, _OEM_DIR=str(candidate)), check=True, stdout=subprocess.DEVNULL)
    return hashes


def restore(root, live, backup, manual=False):
    journal = json.loads((backup / "undo.json").read_text())
    saved = backup / "tree"
    if saved.exists() or not journal["had_tree"]:
        if live.exists():
            live.rename(backup / "failed-tree")
        if saved.exists():
            saved.rename(live)
    apply(root, journal["entries"])
    if manual and (backup / "failed-tree").exists():
        # A manual rollback might otherwise discard newly created user data.
        recovery = Path(tempfile.mkdtemp(prefix=".rtd-recovery-", dir=live.parent))
        (backup / "failed-tree").rename(recovery / "tree")
        print(f"Preserved replaced files at {recovery}/tree")
    shutil.rmtree(backup)


def deploy(args):
    root = args.root.resolve()
    live = root / "opt/rtd"
    parent = live.parent
    parent.mkdir(parents=True, exist_ok=True)
    require(not live.is_symlink() and parent.resolve() == parent, "Refusing redirected installation root")
    pending, backup = parent / ".rtd-pending", parent / ".rtd-previous"
    require(not pending.is_symlink() and not backup.is_symlink(), "Invalid RTD transaction directory")
    if (pending / "undo.json").is_file():
        restore(root, live, pending)
    if args.rollback:
        require((backup / "tree").is_dir(), "No earlier installation to restore")
        require((backup / "undo.json").is_file(), "No RTD backup available")
        restore(root, live, backup, manual=True)
        marker = root / "var/lib/rtd/components-ready"
        if (live / ".rtd-profile").is_file():
            marker.write_text((live / ".rtd-profile").read_text())
        else:
            marker.unlink(missing_ok=True)
        print("Restored previous RTD installation")
        return
    receipt = live / RECEIPT
    previous = json.loads(receipt.read_text()) if receipt.is_file() else {}
    if args.register:
        profile = previous.get("profile", args.profile)
        desired = registry(live, live, profile, previous.get("files"))
        actions, undo = changes(root, live, desired, previous.get("entries", []))
        try:
            apply(root, actions)
            if previous:
                write_json(receipt, dict(previous, entries=sorted(desired)))
        except BaseException:
            apply(root, undo)
            raise
        return
    require(args.stage and args.installer and args.profile, "Missing release inputs")
    # Older Setup versions specify just the profile. Never infer a partial
    # installation from a missing checkout: a failed download must be fatal.
    full = "core" if args.profile == "headless" else "core,desktop,themes"
    components = args.components or full
    allowed = {full} if args.profile == "headless" else {full, "core,desktop", "core,themes"}
    require(components in allowed, "Components conflict with the selected profile")
    revisions = {}
    for component in components.split(","):
        revisions[component] = subprocess.check_output(
            ["git", "-C", args.stage / component, "rev-parse", "HEAD"], text=True).strip()
    with tempfile.TemporaryDirectory(prefix=".rtd-build-", dir=parent) as work:
        candidate = Path(work) / "tree"
        if live.exists():
            subprocess.run(["cp", "-a", "--reflink=auto", live, candidate], check=True)
        else:
            candidate.mkdir(mode=0o755)
        hashes = assemble(args.stage, candidate, args.installer, revisions,
                          previous.get("files", {}), args.repair)
        # Setup reads both before Python dependencies are checked. They travel
        # with the receipt during activation, interrupted installs and rollback.
        for name, value in ((".rtd-profile", args.profile), (".rtd-components", components)):
            path = candidate / name
            path.unlink(missing_ok=True)
            path.write_text(value + "\n")
        log = candidate / "log"
        if not log.exists() and not log.is_symlink():
            log.symlink_to(root / "var/log/rtd")
        desired = registry(candidate, live, args.profile, hashes)
        for component, command in (("desktop", "rtd-oem-tweaks"), ("themes", "rtd-theme-studio")):
            if component in revisions:
                require("usr/local/bin/" + command in desired, f"Missing registration: {command}")
        actions, undo = changes(root, live, desired, previous.get("entries", []))
        (candidate / RECEIPT).unlink(missing_ok=True)
        write_json(candidate / RECEIPT, dict(schema=1, profile=args.profile, components=revisions,
                                             files=hashes, entries=sorted(desired)))
        print("RTD_STEP:backup:done", flush=True)
        pending.mkdir(mode=0o700, exist_ok=True)
        write_json(pending / "undo.json", dict(had_tree=live.exists(), entries=undo))
        try:
            if live.exists():
                live.rename(pending / "tree")
            candidate.rename(live)
            print("RTD_STEP:install:done", flush=True)
            apply(root, actions)
            if backup.exists():
                require((backup / "undo.json").is_file(), f"Unexpected path {backup}")
                shutil.rmtree(backup)
            pending.rename(backup)
        except BaseException:
            restore(root, live, pending)
            raise
    print(f"RTD_STEP:register:done  {len(desired)} registrations ({args.profile})")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("/"))
    parser.add_argument("--profile", choices=PROFILES)
    parser.add_argument("--components", choices=("core", "core,desktop", "core,themes", "core,desktop,themes"))
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--installer", type=Path)
    parser.add_argument("--register", action="store_true")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--rollback", action="store_true")
    args = parser.parse_args()
    state = args.root / "var/lib/rtd"
    state.mkdir(parents=True, exist_ok=True)
    with (state / "deploy.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        deploy(args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"RTD installation failed: {error}")
