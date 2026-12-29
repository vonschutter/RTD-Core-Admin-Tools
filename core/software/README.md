# RTD software catalog

The source of truth is [recipes.yaml](recipes.yaml) for **what belongs together** and [packages.yaml](packages.yaml) for **how each system provides it**. For operations that are not simple installations, [handlers.sh](handlers.sh) contains the reviewed implementation. No YAML field is an executable shell fragment.

Use the [Bundle Manager](../../modules/oem-bundle-manager.mod/README.md) for individual applications. Use [the library](../_rtd_library) or the headless [rtd-software](../../modules/oem-bundle-manager.mod/rtd-software) command for scripts. The CLI works in an installed Core profile without a desktop, Ansible or a Python YAML parser.

## Try it without changing the machine

Installed commands:

```bash
rtd-software list
rtd-software bundles
rtd-software resolve archive-reader glib-resource-compiler --json
rtd-software check gtk3-python
rtd-software plan archive-reader gtk3-python --json
rtd-software plan-bundle SEC:_Secure_Storage --json
```

From a checkout, use `modules/oem-bundle-manager.mod/rtd-software` instead. A successful **resolve** lists the preferred native names even when installed. **Check** tests actual functionality and exits nonzero when missing. **Plan** lists packages not yet installed, not their complete dependency tree or download size. A broken installation can have an empty package plan but still fail its probe.

After reviewing the names and sources:

```bash
sudo rtd-software ensure archive-reader gtk3-python
sudo rtd-software install-bundle SEC:_Secure_Storage --json
```

**Ensure** verifies the result. It can try declared native alternatives. It does not silently authorize another store: use `--allow-store` on an ensure request only after reviewing the fallback. **Install-bundle** applies the missing, applicable members of a stable recipe ID through the same validated worker as the GTK application. The selected recipe may explicitly include Flatpak, Snap or vendor titles. It does not run extra choices or one-way OEM actions. An install can partially succeed; check stderr, the JSON result and the exit code. Repeating the request rechecks installed state.

## Call from Bash

```bash
source /opt/rtd/core/_rtd_library "" || exit 1
software::resolve_package archive-reader
software::plan_install archive-reader gtk3-python
software::check_capability archive-reader ||
    software::ensure_capability archive-reader || exit 1
```

| Call | Contract |
|---|---|
| `software::resolve_package NAME...` | Print concrete providers once, in order, without package-manager calls. |
| `software::plan_install NAME...` | Check locally and list missing native packages without escalation. |
| `software::check_capability NAME...` | Return success only if all required probes pass. |
| `software::ensure_capability [--allow-store] NAME...` | Resolve, install, verify and report unresolved capabilities. |
| `software::is_native_package_installed NAME` | Query the native database; all named providers must be present. |
| `software::is_native_package_available NAME` | Query the configured native repositories. This can refresh metadata. |
| `software::add_native_package NAME...` | Best effort, as before. Warn on unavailable or failed titles. Do not infer success from the exit status alone. |
| `software::check_native_package_dependency NAME...` | Strict native installation with an installed-state check. A Flatpak does not replace a native dependency. |
| `software::determine_package_name_from_cmd CMD` | Use a known command mapping first. Preserve the existing DNF and command-not-found discovery path for unknown executables. The latter can install discovery tools. |

When the package name is already known, unlisted names pass through. Bash also accepts existing groups and patterns. A capability ID is not a removal request: never automatically remove all of its providers. Removals use the explicitly reviewed concrete package. Templates, guest drivers, shared runtimes and other applications may rely on the same components.

## Add a recipe

1. Edit [recipes.yaml](recipes.yaml) in the **Core checkout**, not under the managed installation. Add an entry under `recipes:`. The key after the historical `recipe:_` prefix is the stable ID. Keep old spellings, including typos, for existing receipts.
2. Use a short title, a category, an icon name and an explanation. Matching **titles** merge pages. A recipe can contribute to multiple pages. Shared packages are installed once and count toward each owning recipe.
3. Keep `default: false` unless this is part of every applicable unattended OEM build. Defaults never silently select items in the GUI.
4. Rebuild and test both outputs below. Use the same checkout to preview the menu.

```yaml
  Media:_Photography:
    default: false
    groups:
      - title: Photography
        category: Creative applications
        icon: camera-photo
        description: Organize, edit and export photos.
        apps:
          flatpak:org.gimp.GIMP: GIMP
          flatpak:org.darktable.Darktable: darktable
          capability:archive-reader: Read archived projects
          native:imagemagick:
            name: ImageMagick
            extra: true
            when: apt,dnf
```

Each key uses a fixed source: `native:`, `capability:`, `flatpak:`, `snap:` or `vendor:`. A capability must exist in the table. The GUI shows the concrete package names for review, including individual members of multi-package capabilities. Simple OEM functions forward arguments to store helpers, batch adjacent native requests, and verify explicit capability requests. An optional `extra: true` item is not installed by the default recipe or counted in its receipt.

Use `when: apt,dnf`, `when: suse` or `when: has:nautilus` for platform or host-app visibility. For conditional full OEM behavior, provide a handler; hiding a row alone must not change an unattended installation.

## Add a translation

Edit [packages.yaml](packages.yaml) under `capabilities:`. A stable capability describes a result, not a package manager. Example:

```yaml
  archive-reader:
    aliases: [bsdtar, libarchive-tools]
    providers: {apt: libarchive-tools, dnf: bsdtar, suse: bsdtar}
    checks: [command:bsdtar]
```

- **aliases** accepts existing unambiguous calls. Do not map a broad package to an unrelated feature just because it contains one useful file.
- **providers** is ordered by specificity: ID@version/architecture, ID@version, ID/architecture, ID, family/architecture, family, default. For example, `ubuntu@26.04`, `opensuse-leap`, `apt/x86_64`. A list means **all** listed packages. Unsupported combinations fail rather than choosing an arbitrary family.
- **alternatives** uses the same selector order, but names are tried one at a time after the primary plan. Prefer a functional probe so an alternative can be verified independently.
- **checks** are combined with AND. Supported probes: `command`, `any-command` (quote comma-separated names), `desktop` (desktop ID including suffix), `library` (soname), `pkgconfig`, `python`, `gi` (namespace:version), `service` (unit exists, not necessarily running), `extension` (UUID), `theme` (GTK 3 directory name), `font` (family) and `plugin` (Remmina library). No checks means native installed state. A desktop file or an extension on disk does not imply it is enabled in the current session.
- **fallback** may name a Flatpak, Snap or the supported AppIndicator extension. **menu** can expose that fallback as the concrete option for specific targets so the user sees the source before applying. Do not silently add an untrusted repository.
- Keep equivalent alternatives distinct from replacements with reduced functionality. For example, Unarchiver extracts RAR archives but does not create them. Fedora's FFmpeg build differs in codec coverage. Native package availability can depend on release, architecture, optional repositories and licensing.

## Custom handlers and safe automation

A recipe with `handler: true` must have one matching function in [handlers.sh](handlers.sh). The opening line is `recipe:_ID () {`; close the outer function with a brace in column one. Indent nested braces. Keep shell arguments quoted. The recipe receives no arguments for a full default install; a vendor selection passes `--product NAME`. Handle only that product, check dependencies, propagate failures and verify outcomes. A custom handler owns the full OEM install logic, so update it alongside membership changes. See the MEGA and Proton examples.

An `action:` group replaces `apps:` for irreversible operations. **OEM setup** reviews one such action separately. Neither uninstall nor package batching invokes these actions. Use the existing default-install command only for an intentional OEM build: it can run system configuration, not just package installation.

### Optional Ansible use

No Ansible dependency is added. A controller can call the installed CLI after Core is provisioned. Preview with `plan-bundle` first. The example uses explicit argument boundaries, skips mutation in check mode and uses the reported change status.

```yaml
- name: Ensure the reviewed secure-storage bundle
  become: true
  ansible.builtin.command:
    argv:
      - /usr/local/bin/rtd-software
      - "{{ ansible_check_mode | ternary('plan-bundle', 'install-bundle') }}"
      - SEC:_Secure_Storage
      - --noninteractive
      - --json
  check_mode: false
  register: rtd
  changed_when: rtd.rc == 0 and (rtd.stdout | from_json).changed
```

## Build, validate and deploy

Use Python 3 with PyYAML on the authoring machine. Check with `python3 -c 'import yaml'`. If missing, use the existing RTD native installer with the correct Python YAML provider, or the `python-yaml` capability in a current checkout. No compiler runs at login.

```bash
python3 core/software/build.py
python3 core/software/build.py --check
bash -n core/_rtd_recipies.info
modules/oem-bundle-manager.mod/rtd-oem-bundle-manager --catalog
python3 -m unittest discover -s core/tests
```

The [builder](build.py) rejects malformed data, duplicate keys, unsafe package tokens, conflicting rows and unpaired handlers. It generates [catalog.json](catalog.json) for the read-only menu and [the historical Bash dependency](../_rtd_recipies.info) for scripts and minimal machines. Both are release artifacts, not independent sources. Commit both with the YAML and handlers. The installer checks consistency before activation; it preserves existing software receipts and the previous installation for rollback. Integrity checks detect mixed builds, not a malicious publisher.

Deploy through RTD Setup or `rtd-self-update`. An upgrade removes the **managed** legacy manager and its launcher. Personal launchers and unrelated files are not cleanup targets. Use the current `rtd-oem-bundle-manager` command for both desktop and unattended operation.
