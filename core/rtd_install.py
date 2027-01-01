#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  rtd_install.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Publish verified RTD components as one reversible installation.
#:: Value:        Keep component publication, receipts and rollback in one transaction.
#:: Usage:        Use Setup for live changes; --root redirects publication to a test tree.
#:: Examples:     bash rtd-me.sh.cmd --components core --plan
#:: Dependencies: Python 3, Git, Bash, GNU cp; live deployment requires administrator access.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Publish verified RTD components as one reversible installation.

Graphical registrations use the shared launch guard for dependency repair
and visible errors, keeping the desktop user separate from package elevation.
Setup supplies --stage, --installer and --profile for unattended publication.
Component manifests live in modules/installer/ or at the repository root.
Manifest sources are checkout-relative. A component can keep its tracked
modules and generated assets together under its own installation prefix.
Variant packs stay in staging. A component may emit expanded data files at
stable paths under its prefix; these follow the same receipt and rollback
rules as tracked files, so saved paths survive packaging changes.
For example, --components core,templates publishes the shared document collection
and an XDG login action. The privileged transaction never writes user homes.
Select desktop,tweaks for per-account GNOME defaults and an MOTD, never a prompt theme.
Use bash rtd-me.sh.cmd --update or --rollback to switch installations safely.
Run python3 -I /opt/rtd/core/rtd_install.py --register to reconcile an existing
receipt without fetching or executing component installers. Migration digests
are checked only on upgrade; the journal keeps the prior registration for Undo.
Requires Python 3, Git, Bash and GNU cp. Live deployment needs administrator
access. --root targets a disposable directory without provisioning the host.
A competing deployment exits 75 without modifying the current transaction.
"""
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
import xml.etree.ElementTree as ET

RECEIPT = ".rtd-install.json"
PROFILES = ("headless", "desktop", "vdi")
LEGACY = {"rtd", "rtd-user-bakup", "rtd-minercraft-server", "rtd-software-bundle-manager", "rtd-oem-bundle-manager-legacy",
          "rtd-hardware-information", "rtd-app-runner", "rtd-steam-world-of-tanks-utility",
          "rtd-steam-world-of-warships-utility", "rtd-theme-studio", "rtd-macos-kvm-gui", "rtd-oem-tweaks"}


# XDG menus consume the merge file; GNOME Shell uses per-user app folders.
MENU_PATH = "etc/xdg/menus/applications-merged/rtd.menu"
DIRECTORY_PATH = "usr/share/desktop-directories/rtd.directory"
AUTOSTART_PATH = "etc/xdg/autostart/rtd-app-folder.desktop"
TEMPLATES_LOGIN = "etc/xdg/autostart/rtd-templates.desktop"
TWEAKS_LOGIN = "etc/xdg/autostart/rtd-oem-tweaks.desktop"
MENU_FILES = {TWEAKS_LOGIN, MENU_PATH, DIRECTORY_PATH, AUTOSTART_PATH, TEMPLATES_LOGIN}
SOURCE_ONLY = {"core/generate-repository-index.py", "core/sync-module-bootstraps.py",
               "core/rtd-bootstrap-library.sh", "core/software/build.py",
               "docs/REPOSITORY_INDEX.md", "docs/RTD_LIBRARY_USAGE.csv"}
# Only these shared desktop namespaces can participate in a component plan.
SHARE_DIRS = {"usr/share/icons", "usr/share/wallpapers", "usr/share/backgrounds",
              "usr/share/gnome-background-properties"}


def menu_entries(live, icon):
    """Build desktop menu entries for the live installation."""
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
        DIRECTORY_PATH: ("file", f"""[Desktop Entry]
Type=Directory
Name=RTD
Icon={icon}
X-RTD-Managed=true
"""),
        AUTOSTART_PATH: ("file", f"""[Desktop Entry]
Type=Application
Name=RTD application folder
Exec=/usr/bin/bash "{live}/core/_rtd_library" --app-folder
OnlyShowIn=GNOME;
NoDisplay=true
Terminal=false
X-RTD-Managed=true
"""),
    }


def require(condition, message):
    """Stop publication if a required condition fails."""
    if not condition:
        raise ValueError(message)


def digest(path):
    """Compute a file digest for the receipt."""
    if path.is_symlink():
        return "link:" + os.readlink(path)
    h = hashlib.sha256()
    with path.open("rb") as stream:

        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)

    return h.hexdigest()


def write_json(path, data):
    """Publish JSON through a temporary file."""
    temporary = path.with_suffix(".tmp")
    with temporary.open("x") as stream:
        json.dump(data, stream, indent=2, sort_keys=True)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def inside(tree, relative):
    """Reject paths outside the component tree."""
    path = tree / relative
    require(not Path(relative).is_absolute() and ".." not in Path(relative).parts, relative)
    require(path.parent.resolve() == path.parent, f"Unexpected symlink in {path.parent}")
    return path


def artwork(tree, live, relative, hashes):
    """Validate tracked artwork in staging; launchers must point to the final tree."""
    source = inside(tree, relative)
    require(source.is_file() and not source.is_symlink(), f"Missing or redirected RTD icon: {relative}")
    if hashes is not None:
        require(digest(source) == hashes.get(str(relative)), f"Untracked or changed RTD icon: {relative}")
    try:
        svg = ET.parse(source).getroot()
    except ET.ParseError as error:
        raise ValueError(f"Malformed RTD icon: {relative}") from error
    require(svg.tag == "{http://www.w3.org/2000/svg}svg", f"Not an SVG icon: {relative}")
    return str(live / relative)


def tool_commands(descriptor):
    """Read command records without treating the optional file header as a launcher."""
    commands = json.loads(descriptor.read_text(encoding="utf-8"))
    require(isinstance(commands, dict), f"Invalid tool descriptor: {descriptor}")
    # Reserve exactly one key. Never silently drop misspelled command names.
    notes = commands.pop("_documentation", {})
    require(isinstance(notes, dict) and all(isinstance(v, str) for v in notes.values()),
            f"Invalid documentation in {descriptor}")
    return commands


def registry(tree, live, profile, registrations, hashes=None, tweaks=False, components=()):
    """The same discovery rules serve initial installation and later registration."""
    # SUSE menus may ignore a custom-only category without the XDG merge.
    # Preserve the RTD folder and provide a standard fallback for those menus.
    release = live.parent.parent / "etc/os-release"
    suse = release.is_file() and re.search(r'^(?:ID|ID_LIKE)=.*(?:suse|sles)', release.read_text(), re.M | re.I)
    categories = "X-RTD;System;" if suse else "X-RTD;"
    entries = {}
    seen, provided = set(), set()
    descriptors = list(tree.glob("modules/*/*tools.json"))
    # Nested modules must belong to a selected code component, never a
    # template, generated asset or local directory in the copied tree.

    for name in hashes or ():
        match = re.fullmatch(r"([a-z0-9-]+)/modules/[^/]+/[^/]*tools[.]json", name)
        if match and match[1] in components and match[1] not in ("templates", "core"):
            descriptor = inside(tree, name)
            require(not descriptor.is_symlink() and digest(descriptor) == hashes[name],
                    f"Changed module descriptor: {name}")
            descriptors.append(descriptor)

    for descriptor in sorted(descriptors):
        folder = descriptor.parent

        for cmd, gui in tool_commands(descriptor).items():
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
            icon = gui["icon"]
            # Older component checkouts may still use a desktop theme name.
            if gui.get("provided") and icon.startswith("/opt/rtd/"):
                # Older components declared the final path, not a module-relative path.
                icon = str(Path(icon).relative_to(Path("/opt/rtd") / folder.relative_to(tree)))
            if "/" in icon or icon.endswith(".svg"):
                require(icon == f"Media_files/{cmd}.svg", f"Invalid module icon: {icon}")
                icon = artwork(tree, live, folder.relative_to(tree) / icon, hashes)
            else:
                require(re.fullmatch(r"[a-zA-Z0-9._-]+", icon), f"Invalid theme icon: {icon}")
            if gui.get("provided"):
                provided.add(cmd)
                entry = registrations.get(f"usr/share/applications/{cmd}.desktop")
                require(entry and entry[0] == "file", f"Missing component launcher: {cmd}")
                require([line for line in entry[1].splitlines() if line.startswith("Icon=")] ==
                        ["Icon=" + icon], f"Wrong component icon: {cmd}")
                continue
            args = gui.get("args", [])
            require(all(re.fullmatch(r"--[a-z-]+", arg) for arg in args), cmd)
            needs = gui.get("needs", [])
            require(isinstance(needs, list) and all(re.fullmatch(r"[a-z0-9][a-z0-9.:+-]*", n) for n in needs),
                    f"Invalid desktop prerequisites: {cmd}")
            # A missing application must reach the guard, not disappear via TryExec.
            launch = ["/usr/bin/bash", f'"{live}/core/_rtd_library"', "--launch-gui",
                      f'"{target}"', ",".join(needs) or "-"]
            lines = ["[Desktop Entry]", "Type=Application", "Name=" + gui["name"],
                     "Exec=" + " ".join(launch + args), "TryExec=/usr/bin/bash",
                     "Icon=" + icon, "Terminal=false",
                     "Categories=" + categories, "X-RTD-Managed=true"]
            if gui["icon"].startswith("Media_files/"):
                lines.append("StartupWMClass=" + cmd)
            if gui.get("only"):
                lines.append("OnlyShowIn=" + gui["only"])
            require(all("\n" not in line for line in lines), cmd)
            entries["usr/share/applications/" + cmd + ".desktop"] = ("file", "\n".join(lines) + "\n")

    require("rtd-self-update" in seen and "rtd-simple-support-tool" in seen, "Incomplete Core registry")
    if profile in ("desktop", "vdi"):
        entries.update(menu_entries(live, artwork(tree, live, "core/Media_files/rtd-folder.svg", hashes)))

        for rel, (kind, content) in registrations.items():
            path = Path(rel)
            require(rel not in entries and str(path) == rel, f"Duplicate registration: {rel}")
            if kind == "link":
                target = Path(content).relative_to(live)
                source = inside(tree, target)
                require(str(path.parent) in SHARE_DIRS and not source.is_symlink() and source.exists(),
                        f"Missing or invalid component link: {rel}")
            else:
                launcher = path.parent == Path("usr/share/applications") and path.stem in provided and path.suffix == ".desktop"
                catalog = str(path.parent) == "usr/share/gnome-background-properties" and path.suffix == ".xml"
                require(kind == "file" and (launcher or catalog) and "X-RTD-Managed=true" in content,
                        f"Invalid component registration: {rel}")
            entries[rel] = (kind, content)

    if tweaks and profile != "headless":
        entries[TWEAKS_LOGIN] = ("file", f"""[Desktop Entry]
Type=Application
Name=RTD initial GNOME preferences
OnlyShowIn=GNOME;
Exec=/usr/bin/bash "{live}/core/_rtd_library" --oem-tweaks
NoDisplay=true
Terminal=false
X-RTD-Managed=true
""")
    # Run as the signed-in user, including accounts created after an OEM install.
    # This is not a GUI launcher and is independent of GNOME's app folder.
    if hashes and any(name.startswith("templates/") for name in hashes):
        entries[TEMPLATES_LOGIN] = ("file", f"""[Desktop Entry]
Type=Application
Name=RTD document templates
Exec=/usr/bin/bash "{live}/core/_rtd_library" --sync-templates
NoDisplay=true
Terminal=false
X-RTD-Managed=true
""")
    return entries


def snapshot(path):
    """Capture the current registration for rollback."""
    if path.is_symlink():
        return ["link", os.readlink(path)]
    if not path.exists():
        return None
    require(path.is_file() and path.suffix in (".desktop", ".menu", ".directory", ".xml"), f"Refusing to overwrite {path}")
    return ["file", path.read_text()]


def apply(root, entries):
    """Write the planned registrations under the selected root."""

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


def changes(root, live, desired, previous, migrations=None):
    """Never adopt unrelated commands, local overrides or arbitrary filesystem paths."""
    desired = dict(desired)
    old = previous.get("registrations", {})

    for rel in previous.get("entries", []):
        require(rel in MENU_FILES or str(Path(rel).parent) in SHARE_DIRS or
                re.fullmatch(r"usr/(local/bin/rtd-[\w.-]+|share/applications/rtd[\w.-]*\.desktop)", rel), rel)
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
        if before and rel in old:
            owned = before == old[rel]
        elif before and migrations and rel in migrations:
            # A component recognized its exact older output during staging.
            # Recheck the exact old file digest or link target at publication.
            owned = digest(path) == migrations[rel]
        elif before and str(path.relative_to(root).parent) in SHARE_DIRS:
            # Upgrade an older managed catalog/link only with matching provenance.
            owned = (value is not None and before == list(value)) or (
                rel in previous.get("entries", []) and (
                    before == ["link", str(live / "themes/wallpaper")] or
                    (before[0] == "file" and "<!-- RTD Themes -->" in before[1])))
        elif before and before[0] == "link":
            target = Path(before[1])
            owned = before[1].startswith(f"{live}/modules/") or (
                rel in previous.get("entries", ()) and target.is_relative_to(live)
                and target.name == path.name and str(target.relative_to(live)) in previous.get("files", {}))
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


def tree_digest(directory):
    """Hash generated assets as a unit, including link targets, never following links."""
    require(directory.is_dir() and not directory.is_symlink(), f"Invalid asset directory: {directory}")
    result = hashlib.sha256()

    def fail(error):
        """Propagate traversal failures instead of hashing an incomplete tree."""
        raise error

    for base, dirs, names in os.walk(directory, onerror=fail):
        dirs.sort()

        for name in sorted(dirs + names):
            path = Path(base) / name
            if path.is_symlink():
                value = digest(path)
            elif path.is_dir():
                value = "directory"
            else:
                require(path.is_file(), f"Unsupported asset: {path}")
                value = digest(path)
            result.update(json.dumps([str(path.relative_to(directory)), value]).encode())

    return result.hexdigest()


def overlap(path, other):
    """No tracked file may contain, equal or be inside a generated tree."""
    return path.is_relative_to(other) or Path(other).is_relative_to(path)


def prepare_components(stage, candidate, live, revisions, previous, repair):
    """Read each repository's layout. Optional installers write only to private staging."""
    managed, registrations, trees, commands = {}, {}, {}, []

    for name, expected in previous.get("trees", {}).items():
        nested = re.fullmatch(r"([a-z0-9-]+)/assets", name)
        require(re.fullmatch(r"[a-z0-9-]+-assets", name) or
                (nested and nested[1] in previous.get("components", {}) and nested[1] not in ("core", "templates")),
                f"Invalid saved asset path: {name}")
        dest = inside(candidate, name)
        if dest.exists() or dest.is_symlink():
            require(not dest.is_symlink() and (repair or tree_digest(dest) == expected),
                    f"Modified assets: {name}; back up changes before --repair")
            shutil.rmtree(dest)

    for component, revision in revisions.items():
        directory = stage / component
        tracked = set(subprocess.check_output(
            ["git", "-C", directory, "ls-files", "-z"]).decode().split("\0")) - {""}
        spec = {}
        if component == "templates":
            # The template repository is data only. Treat documents (including
            # example scripts) as files, never as commands or installer code.
            tracked = {name for name in tracked if name.startswith("Templates/")}
            spec = {"mounts": {"Templates": "templates"}}
        elif component != "core":
            manifests = tracked.intersection({"modules/installer/install.json", "install.json"})
            require(len(manifests) == 1, f"Expected exactly one {component} install.json")
            manifest = inside(directory, manifests.pop())
            require(manifest.is_file() and not manifest.is_symlink(), f"Invalid manifest: {manifest}")
            spec = json.loads(manifest.read_text())
            require(spec["version"] == 1 and spec["commands"], f"Unsupported {component} installer")

            for required in spec["required"]:
                source = inside(directory, required)
                require(required in tracked and source.is_file() and not source.is_symlink(),
                        f"Incomplete {component} checkout: {required}")

            commands.extend(spec["commands"])
        mounts = spec.get("mounts", {})

        for relative in sorted(tracked):
            name = Path(relative)
            if set(name.parts) & {"tests", "__pycache__", ".gitignore", ".git", ".github", ".agents",
                                  ".codex", ".aws", "AGENTS.md", "install.json"}:
                continue
            if relative.startswith("modules/installer/payloads/") or (
                    name.parts[0] == "payload" and name.parts[2:3] == ("variants",)):
                continue  # The component installer selects and verifies these optional blobs.
            if relative in SOURCE_ONLY or relative in spec.get("exclude", []) or relative == spec.get("installer"):
                continue
            if relative in mounts:
                name = Path(mounts[relative])
            elif name.parts[0] in mounts:
                name = Path(mounts[name.parts[0]], *name.parts[1:])
            else:
                name = Path(spec.get("prefix", "")) / name
            require(name.parts and not name.is_absolute() and ".." not in name.parts and
                    name.parts[0] not in (RECEIPT, ".rtd-profile", ".rtd-components", "rtd-me.sh.cmd"),
                    f"Invalid component path: {name}")
            require(str(name) not in managed and not any(overlap(name, t) for t in trees),
                    f"Component collision: {name}")
            managed[str(name)] = directory / relative

        if component == "templates":
            require(any(path.startswith("templates/") for path in managed), "Missing document templates")
        if "installer" not in spec:
            continue
        script = inside(directory, spec["installer"])
        require(spec["installer"] in tracked and not script.is_symlink(), f"Invalid installer: {script}")
        assets = spec["assets"]
        require((assets == f"{component}/assets" or re.fullmatch(r"[a-z0-9-]+-assets", assets)) and
                assets not in trees and not any(overlap(Path(assets), path) for path in managed),
                f"Invalid asset path: {assets}")
        dest = inside(candidate, assets)
        require(not dest.is_symlink(), f"Redirected assets at {live / assets}")
        plan = candidate.parent / (component + ".json")
        subprocess.run([sys.executable, "-I", "-B", script, "--managed", live, dest, plan, revision], check=True)
        trees[assets] = tree_digest(dest)
        if spec.get("expanded"):
            # Preserve public file paths when loose resources move into archives.
            # Only regular, non-executable data inside this component may be added.
            expanded = plan.with_suffix(".expanded")
            require(spec.get("prefix") == component and expanded.is_dir() and not expanded.is_symlink(),
                    f"Missing or redirected expanded files: {expanded}")

            for item in expanded.rglob("*"):
                name = Path(component) / item.relative_to(expanded)
                require(not item.is_symlink(), f"Unexpected link in expanded files: {name}")
                if item.is_dir():
                    continue
                require(item.is_file() and not item.stat().st_mode & 0o111 and str(name) not in managed
                        and not any(overlap(name, t) for t in trees), f"Invalid expanded file: {name}")
                existing = inside(candidate, str(name))
                require(not existing.exists() or str(name) in previous.get("files", {})
                        or (existing.is_file() and digest(existing) == digest(item)),
                        f"Move the unmanaged file aside: {live / name}")
                managed[str(name)] = item

        extra = json.loads(plan.read_text())
        require(not registrations.keys() & extra.keys(), "Duplicate component registration")
        registrations.update(extra)

    return managed, registrations, trees, commands


def assemble(stage, candidate, live, installer, revisions, receipt, repair):
    """Assemble components and installer metadata in the candidate tree."""
    previous = receipt.get("files", {})
    managed, registrations, trees, commands = prepare_components(stage, candidate, live, revisions, receipt, repair)
    managed["rtd-me.sh.cmd"] = installer
    hashes = {}

    for relative, src in managed.items():
        dest = inside(candidate, relative)
        require(not src.is_symlink(), f"Unexpected source symlink: {src}")
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists() or dest.is_symlink():
            require(not dest.is_symlink() and dest.is_file(), f"Unsafe destination: {dest}")
            if relative.startswith("templates/"):
                require(relative in previous, f"Move the unmanaged template aside: {live / relative}")
            if relative in previous and not repair:
                require(digest(dest) in (previous[relative], digest(src)),
                        f"Local change to {relative}; back it up and use --repair")
            dest.unlink()
        shutil.copy2(src, dest)
        if relative.startswith("templates/"):
            dest.chmod(0o644)
        # Adjust links in relocated component handbooks, not the source documents.
        if dest.suffix == ".md" and dest.parent.parent == candidate / "docs" and src.parent.name == "docs":
            modules = os.path.relpath(candidate / "modules", dest.parent)
            dest.write_text(dest.read_text().replace("](../modules/", f"]({modules}/"))
        hashes[relative] = digest(dest)

    for relative in previous.keys() - managed.keys():
        dest = inside(candidate, relative)
        if dest.is_file() or dest.is_symlink():
            require(digest(dest) == previous[relative] or repair, f"Modified obsolete file: {relative}")
            dest.unlink()
            # Retire empty module directories on moves, never local files.

            for parent in dest.parents:
                if parent == candidate or any(parent.iterdir()):
                    break
                parent.rmdir()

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

    subprocess.run(["bash", "-n", candidate / "core/_rtd_library"], check=True)
    subprocess.run(["bash", "-c", 'source "$1/core/_rtd_library" "" && library::is_ready "" oem::register_all_tools',
                    "verify", candidate], env=dict(os.environ, _OEM_DIR=str(candidate)), check=True, stdout=subprocess.DEVNULL)
    return hashes, registrations, trees, commands


def restore(root, live, backup, manual=False):
    """Restore the previous deployment and registrations."""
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
    """Coordinate locking, validation, publication and recovery."""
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

        for name, expected in previous.get("trees", {}).items():
            require(tree_digest(inside(live, name)) == expected, f"Changed assets: {name}; use Setup --repair")

        profile = previous.get("profile", args.profile)
        desired = registry(live, live, profile, previous.get("registrations", {}), previous.get("files"),
                           previous.get("tweaks", False), previous.get("components", {}))
        actions, undo = changes(root, live, desired, previous)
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
    allowed = {"core"} if args.profile == "headless" else {full, "core,desktop", "core,themes"}
    allowed.update({name + ",templates" for name in allowed})
    if args.profile != "headless":
        allowed.add("core,templates")
    # Tweaks uses Desktop's extension installer; it is a feature, not a checkout.
    tweaks = components.endswith(",tweaks")
    if tweaks:
        require("desktop" in components.split(","), "GNOME tweaks require Desktop Admin")
        components = components[:-len(",tweaks")]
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
        hashes, registrations, trees, commands = assemble(
            args.stage, candidate, live, args.installer, revisions, previous, args.repair)
        if root == Path("/") and args.profile != "headless" and shutil.which("gnome-shell"):
            subprocess.run(["bash", "-c",
                            'source "$1/core/_rtd_library" "" && gnome::prepare_setup "$2"',
                            "prepare", candidate, "tweaks" if tweaks else "desktop"],
                           env=dict(os.environ, _OEM_DIR=str(candidate), RTD_NONINTERACTIVE="1"), check=True)
        if tweaks:
            components += ",tweaks"
        # Setup reads both before Python dependencies are checked. They travel
        # with the receipt during activation, interrupted installs and rollback.

        for name, value in ((".rtd-profile", args.profile), (".rtd-components", components)):
            path = candidate / name
            path.unlink(missing_ok=True)
            path.write_text(value + "\n")

        log = candidate / "log"
        if not log.exists() and not log.is_symlink():
            log.symlink_to(root / "var/log/rtd")
        # A registration may include a one-time digest of its predecessor. Strip
        # this before registry validation and recording the permanent receipt.
        migrations = {}

        for rel, entry in registrations.items():
            if len(entry) == 3:
                prior = entry[2]
                require(str(Path(rel).parent) in SHARE_DIRS and isinstance(prior, str) and
                        ((entry[0] == "file" and re.fullmatch(r"[a-f0-9]{64}", prior)) or
                         (entry[0] == "link" and prior.startswith(f"link:{live}/") and
                          ".." not in Path(prior[5:]).parts)),
                        f"Invalid registration migration: {rel}")
                migrations[rel] = entry.pop()

        desired = registry(candidate, live, args.profile, registrations, hashes, tweaks, revisions)

        for command in commands:
            require("usr/local/bin/" + command in desired, f"Missing registration: {command}")

        actions, undo = changes(root, live, desired, previous, migrations)
        (candidate / RECEIPT).unlink(missing_ok=True)
        write_json(candidate / RECEIPT, dict(schema=1, profile=args.profile, components=revisions, tweaks=tweaks,
                                             files=hashes, trees=trees, registrations=registrations,
                                             entries=sorted(desired)))
        print("RTD_STEP:backup:done", flush=True)
        pending.mkdir(mode=0o700, exist_ok=True)
        write_json(pending / "undo.json", dict(had_tree=live.exists(), entries=undo))
        try:
            if live.exists():
                live.rename(pending / "tree")
            candidate.rename(live)
            print("RTD_STEP:install:done", flush=True)
            apply(root, actions)

            for rel, value in desired.items():
                path = inside(root, rel)
                require(snapshot(path) == list(value) and path.exists(), f"Failed registration: {rel}")

            if backup.exists():
                require((backup / "undo.json").is_file(), f"Unexpected path {backup}")
                shutil.rmtree(backup)
            pending.rename(backup)
        except BaseException:
            restore(root, live, pending)
            raise
    print(f"RTD_STEP:register:done  {len(desired)} registrations ({args.profile})")


def main():
    """Parse the requested installation or recovery operation."""
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path("/"))
    parser.add_argument("--profile", choices=PROFILES)
    parser.add_argument("--components", help="Ordered selection of core, desktop, themes, templates and tweaks")
    parser.add_argument("--stage", type=Path)
    parser.add_argument("--installer", type=Path)
    parser.add_argument("--register", action="store_true")
    parser.add_argument("--repair", action="store_true")
    parser.add_argument("--rollback", action="store_true")
    args = parser.parse_args()
    state = args.root / "var/lib/rtd"
    state.mkdir(parents=True, exist_ok=True)
    with (state / "deploy.lock").open("a") as lock:
        # Legacy Setup and direct --register calls can bypass the early
        # Setup guard. Never turn errors inside deploy() into lock failures.
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(f"Another RTD installation, update or registration is running for {args.root / 'opt/rtd'}. "
                  "Let it finish, then retry only if still needed. Do not remove the lock file.", file=sys.stderr)
            sys.exit(75)
        deploy(args)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, TypeError, KeyError, OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"RTD installation failed: {error}")
