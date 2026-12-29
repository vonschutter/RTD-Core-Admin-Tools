# RTD Core architecture

[Core home](../README.md) · [Library guide](../core/README.md) · [Installation contract](DEPLOYMENT.md) · [Software catalog](../core/software/README.md)

Core is the shared Linux implementation. [RTD Setup](https://github.com/vonschutter/RTD-Setup/blob/main/docs/ARCHITECTURE.md) selects and fetches components. Core assembles them, publishes their commands and provides the functions those commands use. A headless server can use the library and software CLI without the desktop frontends.

## Installation ownership

```mermaid
flowchart TD
    Setup["Setup selects and fetches main"] --> Engine["Core transaction engine"]
    Engine --> D["Desktop manifest: layout and required commands"]
    Engine --> T["Themes installer: prepare assets and registrations"]
    Solo["Standalone Themes bootstrap"] --> T
    T -->|Standalone| Local["Themes checkout and asset receipt"]
    T -->|Managed| Candidate["Private candidate and validated registrations"]
    D --> Candidate
    Engine -->|Core files| Candidate
    Candidate --> Journal["Snapshot previous files and public entries"]
    Journal --> Activate["Activate, publish and verify"]
    Activate -->|Failure| Restore["Restore previous tree and entries"]
    Activate -->|Success| Receipt["Keep receipt and one rollback"]
    Receipt -->|Local desktop session| Refresh["Core library: refresh launchers as the desktop user"]
```

Setup owns selection and verified downloads. Components decide what they need; Core publishes their combined plan. A component never runs its standalone bootstrap inside a managed transaction. The login and OEM entry points call the shared library, not separate installers. See the [interface and failure contract](DEPLOYMENT.md#component-installation-interface).

### Five-step consolidation record

1. **Audit callers.** The cross-repository scan found 473 top-level Bash functions in Core. A conservative search of non-test sources in Core, Desktop, Themes and Setup plus library calls and initialization traced 398. The other 75 are review candidates, not proven dead code: for example, the [software CLI](../modules/oem-bundle-manager.mod/rtd-software) constructs `software::check_capability` dynamically. The [older inventory](RTD_LIBRARY_REVIEW.md#historical-baseline) predates the split.
2. **Define the boundary.** Use a declarative layout for files and commands, and an existing component installer only when staging needs code.
3. **Transfer ownership.** Desktop declares its payload. Themes checks prerequisites, verifies archives, builds icons and emits its launcher and wallpaper registrations in both modes. Workstation remains independent.
4. **Consolidate runtime code.** The library owns GNOME folder updates and OEM/login operations. Simple Support owns its worker. Tests and build tools stay in the checkout.
5. **Verify lifecycle behavior.** [Integration tests](../core/tests/test_split_install.py) cover component selection, update, conflict refusal, repair, re-registration and rollback. Compare both installation modes in private roots before changing the contract.

## 1. How a command reaches the system

```mermaid
flowchart TD
    Terminal["Terminal: rtd-* command"] --> Link["/usr/local/bin"]
    Menu["GNOME folder or XDG menu"] --> Desktop["Desktop entry"]
    Artwork["Module SVG and tools.json"] --> Desktop
    Artwork --> Window["Application window"]
    Link --> Module["Declared module entry point"]
    Desktop --> Module
    Module --> Read["Read-only inspection and user choices"]
    Read -->|Change requested| Review["Review concrete changes"]
    Review -->|Authorization if needed| Worker["Operation-specific worker"]
    Worker --> Library["Shared Bash library and module helpers"]
    Library --> OS["Native packages, system services and files"]
    Library --> Stores["Flatpak, Snap or approved vendor source"]
    OS --> Verify["Check actual state and report results"]
    Stores --> Verify
    Verify --> Read
```

A module's `tools.json` declares its public commands. The [registration engine](../core/rtd_install.py) creates command links for all profiles and graphical entries for desktop profiles. A script merely existing under `/opt/rtd` does not give it a launcher. GNOME's [library login action](../core/_rtd_library) (`--app-folder`) adds the registered application IDs and respects existing folder exclusions. [Live refresh](DEPLOYMENT.md#refreshing-live-launchers) is a separate, best-effort step after publication, not part of the privileged transaction.

[Application icons](ICON_DESIGN.md) are module assets, separate from the icon themes users can apply to their desktop. The XDG menu uses Core’s folder SVG. GNOME Shell builds its own folder thumbnail.

**Where to make a change:** add a public command to its module's descriptor, put shared Bash behavior in [the library](../core/_rtd_library), and put application-specific presentation in its module. Do not edit the installed symlinks or generated desktop files. Theme Studio's normal UI runs as the desktop user. The separately authorized first-login OEM workflow can launch the bundle picker as an administrator.

## 2. How one catalog serves three entry points

```mermaid
flowchart TD
    R["recipes.yaml: groups, apps and defaults"] --> Build["build.py: validate and compile"]
    P["packages.yaml: providers and probes"] --> Build
    H["handlers.sh: reviewed custom operations"] --> Build
    Build --> J["catalog.json: read-only inventory"]
    Build --> B["_rtd_recipies.info: standalone Bash API"]
    J --> UI["GTK picker and bundle CLI"]
    B --> L["_rtd_library"]
    UI --> Review["Review and validate exact package keys"]
    Review --> Worker["Bundle worker"]
    Worker --> L
    B --> OEM["Unattended OEM defaults"]
    OEM --> L
    CLI["rtd-software: resolve, plan, check, ensure"] --> L
    L --> Test["Resolve providers and verify the result"]
    Test --> Receipt["Update applicable completion records"]
```

The [compiler](../core/software/build.py) needs PyYAML on the authoring computer. Installed readers need no YAML parser. The [menu reader](../modules/oem-bundle-manager.mod/recipe_catalog.py) checks matching inputs without sourcing vendor code. The [worker](../modules/oem-bundle-manager.mod/bundle-actions.sh) checks the selected keys again before making changes. Core rejects inconsistent generated files **before** activation.

A recipe ID is an identity, not its translated label. Keep the ID when renaming a page. An application can contribute to more than one recipe. Only the bundle and OEM paths maintain `/etc/rtd/completed-bundles.info`; a direct capability check never records an entire bundle as installed. [Add a recipe or a package translation](../core/software/README.md#add-a-recipe).

## 3. What happens when a prerequisite is missing?

```mermaid
sequenceDiagram
    participant App as RTD module
    participant API as Library resolver
    participant DB as Local system
    participant PM as Package manager
    App->>API: ensure_capability glib-resource-compiler
    API->>DB: Look for glib-compile-resources
    alt Working command already present
        API-->>App: Ready, no transaction
    else Missing
        API->>API: Resolve OS, version, architecture and family
        API->>PM: Request missing native providers together
        PM-->>API: Transaction result
        API->>DB: Probe the actual command again
        alt Verified
            API-->>App: Continue the original operation
        else Not verified
            API-->>App: Try declared alternatives or report unmet requirement
        end
    end
```

For example, Debian-family hosts use `libglib2.0-dev-bin`; Fedora and SUSE use `glib2-devel`. A successful package-manager exit is not proof the compiler exists. `software::resolve_package` is read-only, `software::check_capability` tests functionality and `software::ensure_capability` can install missing providers. Third-party fallback stores require explicit permission. See the [API contracts](../core/software/README.md#call-from-bash) before switching a best-effort call to a strict one.

## 4. Troubleshooting by layer

| Symptom | Check first |
|---|---|
| A command exists but is absent from the desktop | Verify the profile, the module's GUI declaration and the RTD folder. [Registration and login](DEPLOYMENT.md#rtd-application-category) |
| The picker reports a stale catalog | Rebuild both outputs from the reviewed checkout. Do not patch the JSON or compatibility file by hand. |
| A package name differs between machines | Compare `rtd-software resolve NAME --json`, then `rtd-software plan NAME --json`. A plan is not a repository availability guarantee. |
| A managed update failed | Inspect the install receipt and previous tree. [Activation and rollback](DEPLOYMENT.md) |
| Wallpaper files exist but GNOME does not list them | Inspect `/usr/share/gnome-background-properties/rtd-themes.xml` and the older OEM catalog, then reopen Settings. |
| A layout cannot be selected | Check the current Shell version, extension compatibility and schema, then sign out and back in if the extension was just installed. |

See the [migration audit](RTD_LIBRARY_COMPATIBILITY.md#yaml-catalog-migration-audit) for the function and receipt checks performed when the legacy bundle manager was retired.
