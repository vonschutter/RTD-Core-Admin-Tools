#!/usr/bin/env python3
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::
#::  build.py // Linux
#:: Author(s):    RTD team
#:: Version:      Repository revision
#::
#:: Purpose:      Build the two RTD runtimes from the same reviewed YAML.
#:: Value:        Keep package selection and Bash installation in sync.
#:: Usage:        Run from Core after editing the recipe inputs. Omit --check to rebuild.
#:: Examples:     python3 core/software/build.py --check
#:: Dependencies: Python 3, PyYAML and Bash.
#:::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::::

"""Build the two RTD runtimes from the same reviewed YAML.

Run python3 core/software/build.py from a checkout to replace generated
files, or append --check for unattended verification. No elevation is needed.
PyYAML is a build dependency only. The desktop reads JSON without sourcing any shell code. The
standalone library downloads just its historical .info dependency and can
therefore resolve packages even on a host without Python. Both outputs are
tracked, deterministic, and checked together before release.

Only identifiers from a restricted vocabulary become command arguments.
Display strings never become shell statements. Custom execution is confined
to the reviewed functions in handlers.sh; a YAML value cannot supply code.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shlex
import subprocess
import tempfile

try:
    import yaml
except ModuleNotFoundError:
    raise SystemExit("Author builds need PyYAML. From the Core checkout run: "
                     "source core/_rtd_library '' && software::ensure_capability python-yaml; "
                     "then rerun the build. Installed RTD tools do not require PyYAML.")

HERE = Path(__file__).resolve().parent
NAME = r"[A-Za-z0-9][A-Za-z0-9_.+-]*"
RECIPE = r"[A-Za-z0-9_][A-Za-z0-9_:.+-]*"
SELECTOR = r"[a-z0-9_-]+(?:@[a-zA-Z0-9_.-]+)?(?:/[a-zA-Z0-9_-]+)?"
CHECK = r"(?:command|any-command|desktop|python|gi|library|pkgconfig|service|font|theme|plugin|extension):[A-Za-z0-9][A-Za-z0-9_+@.,: -]*"
SOURCES = ("recipes.yaml", "packages.yaml", "handlers.sh")


def require(ok, message):
    """Reject invalid catalog data with a contextual diagnostic."""
    if not ok:
        raise ValueError(message)


class UniqueLoader(yaml.SafeLoader):
    """Reject duplicate keys and aliases instead of silently replacing a choice."""

    def compose_node(self, parent, index):
        """Reject YAML aliases before constructing values."""
        if self.check_event(yaml.AliasEvent):
            raise ValueError("YAML aliases are not supported")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        """Reject duplicate keys instead of silently replacing a recipe."""
        result = {}

        for key, value in node.value:
            name = self.construct_object(key, deep=True)
            require(isinstance(name, str) and name not in result,
                    f"{key.start_mark}: invalid or duplicate key {name!r}")
            result[name] = self.construct_object(value, deep=True)

        return result


def fields(obj, allowed, where):
    """Check the allowed keys for this part of the catalog."""
    require(isinstance(obj, dict) and obj and not set(obj).difference(allowed.split()),
            f"{where}: expected a mapping with fields from {allowed}")


def text(value, where):
    """Require a nonempty string at the indicated location."""
    require(isinstance(value, str) and value.strip() and value.isprintable() and "|" not in value,
            f"{where}: expected one nonempty line without '|'")
    return value


def load(path, key):
    """Load a versioned YAML collection using the strict loader."""
    doc = yaml.load(path.read_text(encoding="utf-8"), Loader=UniqueLoader)
    fields(doc, "version " + key, path)
    require(type(doc.get("version")) is int and doc["version"] == 1, f"{path}: expected version 1")
    require(isinstance(doc.get(key), dict) and doc[key], f"{path}: empty {key}")
    return doc[key]


# ---------- Translation and probe definitions ----------
def packages(items):
    """Compile capability mappings and probes into Bash lookup tables."""
    tables = {k: {} for k in ("ALIAS", "PROVIDER", "ALTERNATIVE", "CHECK", "COMMAND", "FALLBACK")}

    for cap, spec in items.items():
        fields(spec, "aliases providers alternatives checks fallback menu", cap)
        require(isinstance(spec.get("providers"), dict) and spec["providers"], f"{cap}: missing providers")

        for field in ("aliases", "checks"):
            require(isinstance(spec.get(field, []), list), f"{cap}: {field} must be a list")

        for alias in [cap, *spec.get("aliases", [])]:
            require(re.fullmatch(NAME, text(alias, cap)) and alias not in tables["ALIAS"],
                    f"{cap}: invalid or duplicate alias {alias}")
            tables["ALIAS"][alias] = cap

        for field, table in (("providers", "PROVIDER"), ("alternatives", "ALTERNATIVE")):
            by_system = spec.get(field, {})
            require(isinstance(by_system, dict), f"{cap}: expected system mapping")

            for selector, value in by_system.items():
                names = [value] if isinstance(value, str) else value
                require(re.fullmatch(SELECTOR, selector) and isinstance(names, list) and names and
                        all(re.fullmatch(NAME, text(name, cap)) for name in names),
                        f"{cap}: invalid {field} for {selector}")
                tables[table][cap + ":" + selector] = " ".join(names)

        for check in spec.get("checks", []):
            require(re.fullmatch(CHECK, text(check, cap)), f"{cap}: invalid probe {check}")
            kind, value = check.split(":", 1)
            if kind in ("command", "any-command"):

                for cmd in value.split(","):
                    require(re.fullmatch(NAME, cmd) and cmd not in tables["COMMAND"],
                            f"{cap}: invalid or duplicate command {cmd}")
                    tables["COMMAND"][cmd] = cap

            if kind == "gi":
                require(re.fullmatch(r"\w+:[0-9.]+", value), f"{cap}: expected GI namespace:version")

        tables["CHECK"][cap] = "|".join(spec.get("checks", []))
        if "menu" in spec:
            require(isinstance(spec["menu"], dict) and spec.get("fallback") and
                    all(re.fullmatch(SELECTOR, k) and v == spec["fallback"] for k, v in spec["menu"].items()),
                    f"{cap}: menu must select the declared fallback")
        if "fallback" in spec:
            fallback = text(spec["fallback"], cap)
            require(re.fullmatch(rf"(?:(?:flatpak|snap):{NAME}|extension:615)", fallback),
                    f"{cap}: unsupported fallback")
            tables["FALLBACK"][cap] = fallback

    return tables


def functions(path):
    """Only trusted source supplies executable bodies. Match whole named handlers."""
    body = path.read_text()
    matches = re.findall(rf"^recipe:_({RECIPE}) \(\) \{{\n(.*?)^\}}$", body, re.M | re.S)
    require(len(dict(matches)) == len(matches), "Duplicate handler")
    return dict(matches)


# ---------- Assemble the GUI inventory and preserve the Bash/receipt ABI ----------
def build(root=HERE):
    """Render matching Bash recipes and JSON metadata from the reviewed inputs."""
    recipes = load(root / "recipes.yaml", "recipes")
    specs = load(root / "packages.yaml", "capabilities")
    tables = packages(specs)
    handlers = functions(root / "handlers.sh")
    groups, vendors, defaults = {}, set(), {}
    shell = [
        "#!/usr/bin/env bash",
        "#::                    RTD Generated Software Recipes // Linux",
        "#:: Author(s): RTD team",
        "#:: Version: 1.0",
        "#:: Purpose: Provide reviewed package recipes and OEM actions without PyYAML.",
        "#:: Value: One source for interactive bundles and unattended provisioning.",
        "#:: Usage: Source via _rtd_library, never execute directly. Installs require admin.",
        "#:: Examples: source /opt/rtd/core/_rtd_library \"\"; software::ensure_capability seven-zip",
        "#::           python3 core/software/build.py --check (author validation, no installs)",
        "#:: Dependencies: Bash, RTD library and native package manager.",
        "# GENERATED by core/software/build.py. Edit recipes.yaml, packages.yaml or handlers.sh.",
        'GIT_Profile=${GIT_Profile:-vonschutter}', 'bundle_prefix="recipe:_"',
        'available_bundles_list="${BASH_SOURCE[0]}"', "",
        "# Package aliases, ordered providers and capability probes. No package queries on load.",
    ]
    # Defaults also travel with a standalone library whose downloaded
    # dependency file disappears as soon as the bootstrap has sourced it.
    tables["DEFAULT"] = {name: str(recipe.get("default")).lower() for name, recipe in recipes.items()
                         if isinstance(recipe, dict)}

    for kind, entries in tables.items():
        shell.append(f"declare -gA __RTD_{kind}=(")
        shell.extend(f"        [{shlex.quote(key)}]={shlex.quote(value)}" for key, value in entries.items())
        shell.append(")")

    for rid, recipe in recipes.items():
        require(re.fullmatch(RECIPE, rid), f"Invalid recipe ID: {rid}")
        fields(recipe, "default handler groups", rid)
        custom = recipe.get("handler", False)
        require(type(recipe.get("default")) is bool and type(custom) is bool, f"{rid}: expected booleans")
        require(isinstance(recipe.get("groups"), list) and recipe["groups"], f"{rid}: missing groups")
        defaults[rid] = recipe["default"]
        commands = []

        for section in recipe["groups"]:
            fields(section, "title category icon description apps action", rid)
            title = text(section.get("title"), rid)
            group = groups.setdefault(title, {"apps": {}})

            for field in ("category", "icon", "description"):
                if field in section:
                    val = text(section[field], title)
                    require(group.setdefault(field, val) == val, f"{title}: conflicting {field}")

            group.setdefault("category", rid.rpartition(":_")[0].replace("_", " ") or "Other")
            action = "action" in section
            require(action != ("apps" in section), f"{title}: specify apps or one action")
            require(group.setdefault("action", action) == action, f"{title}: cannot mix apps and actions")
            apps = {"setup:" + rid: section["action"]} if action else section["apps"]
            require(isinstance(apps, dict) and apps, f"{title}: empty app list")

            for key, entry in apps.items():
                kind, _, package = key.partition(":")
                if not action:
                    require(kind in ("native", "capability", "flatpak", "snap", "vendor") and re.fullmatch(NAME, package),
                            f"{title}: expected literal package name, got {key}")
                if kind == "capability":
                    require(package in specs, f"{title}: unknown capability {package}")
                if isinstance(entry, str):
                    entry = {"name": entry}
                fields(entry, "name when extra", key)
                label = text(entry.get("name"), key)
                when = entry.get("when", "")
                extra = entry.get("extra", False)
                require(type(extra) is bool and isinstance(when, str) and
                        re.fullmatch(r"(?:has:[\w.+-]+|(?:apt|dnf|suse)(?:,(?:apt|dnf|suse))*)?", when),
                        f"{key}: invalid filter or extra flag")
                if kind in ("setup", "vendor"):
                    require(custom and not extra and key not in vendors, f"{key}: must have one trusted handler")
                    vendors.add(key)
                owner = "-" if extra else rid
                row = group["apps"].setdefault(key, [label, when, []])
                require(row[:2] == [label, when] and owner not in row[2], f"{title}: conflicting item {key}")
                row[2].append(owner)
                if custom or extra:
                    continue
                require(not when, f"{rid}: conditional OEM execution requires a handler")
                if kind == "native":
                    # Adjacent native entries share one manager transaction.
                    if commands and commands[-1].startswith("software::add_native_package "):
                        commands[-1] += " " + package
                    else:
                        commands.append("software::add_native_package " + package)
                elif kind == "capability":
                    commands.append("software::ensure_capability " + package)
                else:
                    method = "from_flathub.org" if kind == "flatpak" else "from_snapcraft.io"
                    commands.append(f'software::{method} {package} "$@"')

        first = recipe["groups"][0]
        shell.extend(["", f"recipe:_{rid} () {{", "        # TITLE=" + first["title"],
                      "        # DEFAULT=" + str(defaults[rid]).upper()])
        if first.get("description"):
            shell.append("        # DESCRIPTION=" + first["description"])
        if custom:
            require(rid in handlers, f"{rid}: missing handler")
            shell.append(handlers.pop(rid).rstrip())
        else:
            require(commands, f"{rid}: no installable members")
            # Preserve a single installer's exit status and all positional arguments.
            if len(commands) == 1:
                shell.append("        " + commands[0])
            else:
                shell.append("        local failed=0")
                shell.extend("        " + command + " || failed=1" for command in commands)
                shell.append('        return "$failed"')
        shell.append("}")

    require(not handlers, f"Unreferenced handlers: {list(handlers)}")
    bash = "\n".join(shell) + "\n"
    subprocess.run(["bash", "-n"], input=bash, text=True, check=True)
    by_category = {}

    for title, group in groups.items():
        by_category.setdefault(group["category"], []).append(dict(title=title, **group))

    # Generate the documentation with the catalog so a rebuild cannot erase it.
    notes = {
        "purpose": "Let RTD list software and resolve package choices without parsing YAML on the target.",
        "used_by": "recipe_catalog.py supplies the bundle picker and rtd-software. core/rtd_install.py checks this file before publication.",
        "how_it_works": "The picker reads groups for its pages and defaults for OEM selections. The capabilities table maps requests to package providers.",
        "integrity": "The inputs table holds SHA-256 digests of the three sources. The bash field holds the digest of core/_rtd_recipies.info.",
        "example": "rtd-software plan archive-reader --json",
        "maintenance": "Generated file. Edit recipes.yaml, packages.yaml or handlers.sh in core/software/. Run python3 core/software/build.py from Core."
    }
    data = {"_documentation": notes, "version": 1, "defaults": defaults, "capabilities": specs,
            "groups": [g for category in by_category.values() for g in category],
            "inputs": {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in SOURCES},
            "bash": hashlib.sha256(bash.encode()).hexdigest()}
    return {root.parent / "_rtd_recipies.info": bash,
            root / "catalog.json": json.dumps(data, ensure_ascii=False, indent=2) + "\n"}


def main():
    """Check for stale outputs or replace them with the current build."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="compare both outputs without modifying files")
    args = parser.parse_args()
    try:

        for path, content in build().items():
            if path.exists() and path.read_bytes() == content.encode():
                continue
            if args.check:
                parser.error(f"{path.name} is stale; run python3 core/software/build.py")
            with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
                candidate = Path(tmp) / path.name
                candidate.write_bytes(content.encode())
                candidate.chmod(0o644)
                candidate.replace(path)
            print("Updated", path.name)

    except (ValueError, yaml.YAMLError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
