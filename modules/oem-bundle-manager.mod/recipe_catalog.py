"""Read RTD recipe definitions as data. Never source recipes to build the menu.

Simple recipes use literal software:: calls, one per line. A complex recipe
lists its public apps in its header instead, so dependencies, shell branches
and here-documents cannot accidentally turn into selectable software.
"""
import re
import shlex
import sys
from dataclasses import dataclass, field
from pathlib import Path

FUNCTION = re.compile(r'^\s*(?:function\s+)?recipe:_([A-Za-z0-9_:.+-]+)\s*\(\s*\)\s*\{\s*(?:#.*)?$')
SETTING = re.compile(r'^#\s*(TITLE|CATEGORY|ICON|DESCRIPTION|DEFAULT|GROUP|APP|EXTRA|ACTION)\s*=\s*(.*)')
PACKAGE = re.compile(r'[A-Za-z0-9][A-Za-z0-9._+-]*')
SOURCES = {
    "software::from_flathub.org": "flatpak",
    "software::from_snapcraft.io": "snap",
    "software::add_native_package": "native",
    "software::check_native_package_dependency": "native",
}


@dataclass
class Group:
    title: str
    category: str = ""
    icon: str = ""
    description: str = ""
    apps: dict = field(default_factory=dict)


def display_name(package):
    """Use a short fallback when a call has no trailing display name."""
    return package.rsplit(".", 1)[-1].replace("_", " ").replace("-", " ")


def literal_apps(line):
    command, _, label = line.partition("#")
    words = shlex.split(command)
    if not words or words[0] not in SOURCES:
        raise ValueError("use literal software:: calls or declare # APP= entries for a custom recipe")
    source = SOURCES[words[0]]
    packages = words[1:]
    if packages and packages[-1] in ("$1", "$@", "${1:-}", "${1}"):
        packages.pop()
    if not packages or (len(packages) > 1 and (label or source != "native")):
        raise ValueError("use one package per labelled line")
    for package in packages:
        if not PACKAGE.fullmatch(package):
            raise ValueError(f"expected a literal package name, got {package!r}")
        yield f"{source}:{package}", label.strip() or display_name(package), ""


def declared_app(value):
    fields = [part.strip() for part in value.split("|")]
    if len(fields) not in (2, 3):
        raise ValueError("expected # APP=source:package | Display name [| platform]")
    key, label = fields[:2]
    source, _, package = key.partition(":")
    if source not in ("native", "flatpak", "snap", "vendor") or not PACKAGE.fullmatch(package):
        raise ValueError(f"invalid application key: {key}")
    condition = fields[2] if len(fields) == 3 else ""
    if condition and not re.fullmatch(r'(apt|dnf|suse)(,(apt|dnf|suse))*|has:[a-zA-Z0-9._+-]+', condition):
        raise ValueError(f"invalid package filter: {condition}")
    return key, label, condition


def read_recipe(recipe, body, groups):
    """Read one recipe. Only literal package calls are inferred."""
    category, _, name = recipe.rpartition(":_")
    metadata = {}
    entries = []
    explicit = False
    number = 0

    def finish_section():
        if not entries:
            return
        title = metadata.get("TITLE", name.replace("_", " "))
        group = groups.setdefault(title, Group(title))
        for field_name in ("category", "icon", "description"):
            value = metadata.get(field_name.upper())
            if value:
                if getattr(group, field_name) not in ("", value):
                    raise ValueError(f"conflicting {field_name} for {title}")
                setattr(group, field_name, value)
        if not group.category:
            group.category = category.replace("_", " ") or "Other"
        for key, label, condition, owner in entries:
            if not label or "|" in label:
                raise ValueError("invalid application label")
            if group.apps and key.startswith("setup:") != next(iter(group.apps)).startswith("setup:"):
                raise ValueError("one-way actions must be in a separate group")
            if key in group.apps:
                # A shared title such as Blender may satisfy two OEM receipts.
                first_label, first_condition, owners = group.apps[key]
                if (owner in owners.split() or key.startswith("vendor:") or
                        (label, condition) != (first_label, first_condition)):
                    raise ValueError(f"duplicate or inconsistent entry for {key}")
                owner = owners + " " + owner
            group.apps[key] = (label, condition, owner)

    try:
        for number, line in body:
            line = line.strip()
            if not line:
                continue
            if line.startswith("#"):
                match = SETTING.fullmatch(line)
                if not match:
                    continue
                key, value = match.groups()
                value = value.strip()
                if not value:
                    raise ValueError(f"empty {key}")
                if key in ("APP", "EXTRA"):
                    app = declared_app(value)
                    if key == "EXTRA" and app[0].startswith("vendor:"):
                        raise ValueError("a vendor app needs a recipe worker, use APP")
                    entries.append((*app, recipe if key == "APP" else "-"))
                    explicit = explicit or key == "APP"
                elif key == "ACTION":
                    entries.append(("setup:" + recipe, value, "", recipe))
                    explicit = True
                elif key == "DEFAULT":
                    if value not in ("TRUE", "FALSE"):
                        raise ValueError("DEFAULT must be TRUE or FALSE")
                elif "|" in value:
                    raise ValueError(f"invalid | in {key}")
                elif key == "GROUP":
                    finish_section()
                    entries = []
                    metadata = {"TITLE": value}
                else:
                    metadata[key] = value
                continue
            if explicit:
                break  # Only the trusted installer runs the implementation.
            for app in literal_apps(line):
                entries.append((*app, recipe))
        if not entries:
            raise ValueError("no applications; declare # APP= or # ACTION=")
        finish_section()
    except ValueError as error:
        raise ValueError(f"line {number}, {recipe}: {error}") from error


def catalog(path):
    groups = {}
    seen = set()
    vendor_workers = {}
    recipe = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if recipe is None:
            match = FUNCTION.fullmatch(line)
            if not match:
                continue
            recipe = match[1]
            if recipe in seen:
                raise ValueError(f"line {number}: duplicate recipe {recipe}")
            seen.add(recipe)
            body = []
        elif line.rstrip() == "}":
            read_recipe(recipe, body, groups)
            recipe = None
        else:
            body.append((number, line))
    if recipe or not groups:
        raise ValueError("missing recipe or closing } at the start of a line")

    # Group by category, retaining the author's order within each category.
    categories = {}
    for group in groups.values():
        categories.setdefault(group.category or "Other", []).append(group)
    for category, entries in categories.items():
        for group in entries:
            yield "|".join(("@" + category, group.title, group.icon or "application-x-executable",
                            group.description or group.title))
            for key, (label, condition, owner) in group.apps.items():
                if key.startswith("vendor:"):
                    if key in vendor_workers:
                        raise ValueError(f"{key} must have one worker, already declared in {vendor_workers[key]}")
                    vendor_workers[key] = owner
                yield "|".join((key, label, owner, condition))


if __name__ == "__main__":
    try:
        print("\n".join(catalog(Path(sys.argv[1]))))
    except (OSError, ValueError) as error:
        sys.exit(f"{sys.argv[1]}: {error}")
