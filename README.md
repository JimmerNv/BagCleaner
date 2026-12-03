# BackCleaner

**BagCleaner** is a World of Warcraft bag-cleanup addon developed specifically for **WoW Forever**. It lists low-quality items by their **total vendor value per stack**, helps reclaim bag slots without discarding the more valuable stacks first, and provides item-specific hide and protection rules.

**Name distinction:** `BackCleaner` is the repository name. `BagCleaner` is the actual WoW addon folder, TOC, saved-variable namespace, and release package root. Keep that distinction when cloning, building, or installing the addon.

## Compatibility

| Component | Current implementation |
| --- | --- |
| Target | **WoW Forever only**; current TOC declares interface `16001` (the code identifies the target as Forever 1.60.1) |
| Addon version | `1.4.11`, from [`BagCleaner.toc`](BagCleaner/BagCleaner.toc) |
| Required dependencies | None beyond the WoW client APIs used by the addon |
| Optional integrations | ElvUI bags, Titan Panel (via LibDataBroker where available or a legacy Titan fallback) |
| Alternative UI | Standalone button on the standard bag frame and a minimap launcher |
| Runtime language | WoW Lua; CI uses **Lua 5.1** for headless tests |

Compatibility and deletion behavior **have not been verified in a live WoW Forever client** in this repository snapshot. ElvUI forks, Titan Panel versions, and custom server items can behave differently. The headless tests are not a substitute for in-game testing.

## Features

- **Cheapest complete stacks first:** both the displayed list and the cleanup selection are sorted by `stack quantity × vendor price per item`, ascending. Ties are ordered by bag and slot.
- **Free a chosen number of bag slots:** enter a number (1–128), choose **Platz schaffen**, or run `/clean 4`. The remembered default is three slots.
- **Select every eligible stack:** the **Alle** button or `/clean all` selects all currently deletable stacks, not protected ones.
- **Individual actions:** each visible row has a **Löschen** button; protected rows still show **Löschen** but cannot be deleted. Stack size and total vendor value are shown separately.
- **Hide and protect by item ID:** right-click a BagCleaner list entry for **Hide**, **Protect (Blacklist)**, or **Hide + Protect**. A rule applies to all stacks sharing the item ID.
- **Right-click protection only:** use the item context menu to Hide, Protect (Blacklist), or apply both. Left-clicking the row does not modify protection.
- **Saved account-wide preferences:** confirmation, auto-open, white-item protection, cleanup count, blacklist, and hidden items use `BagCleanerDB`.
- **Standalone UI:** the addon provides a dark panel background without requiring an ElvUI skin or `SetBackdrop`.

### What appears in the cleanup list?

The scanner includes only item qualities **gray (0)** and **white (1)** with a **positive, known vendor sell price**. It excludes items recognized as:

- Quest items, based on item class and available quest-item APIs.
- Hearthstones with known IDs `6948`, `110560`, and `140192`.
- Conjured items identified through `C_TooltipInfo` and supported localized tooltip text.
- Items whose vendor price is zero or unavailable, locked items, and item types outside gray/white quality.
- Item IDs marked **Hide** (these are not displayed or selected for deletion).

These checks depend on information returned by the client. When no usable quest-item API is available, white items are omitted from cleanup for safety instead of being automatically marked protected. An unfamiliar custom item or tooltip may not be recognized; **inspect the list before deleting**.

### Priority and protection rules

| Rule | Visible in BagCleaner? | Eligible for automatic selection? |
| --- | --- | --- |
| Gray, sellable, no explicit rule | Yes | Yes |
| White, sellable, default **Protect white** disabled | Yes | Yes, unless explicitly blacklisted |
| White, sellable, global protection enabled by the user | Yes, but protected | No |
| White item when quest identification is unavailable | No | No |
| Explicit **Protect (Blacklist)** | Yes, marked **Schutz** | No |
| **Hide** | No | No |
| **Hide + Protect** | No | No, including after unhide until protection is separately removed |
| Quest, known hearthstone, recognized conjured, or unsellable | No | No |

The item selection uses the **whole-stack sell value**, not the single-item value. Deleting one complete stack typically frees one occupied slot; it does not split or delete a single item from the stack.

## Using the interface

1. Open your bags and click **Clean**, or click the BagCleaner minimap launcher. When opening from the minimap, the addon tries to open the bags too.
2. The side panel docks **to the left** of the active bag window when there is room, otherwise to the right. Scroll to see additional stacks; the cheapest appears at the top.
3. Click **Löschen** to start deleting one eligible stack. Ordinary left-clicks on the row do nothing. Right-click the row or its delete button for the hide/protect menu.
4. For multiple slots, enter the desired count and click **Platz schaffen**, or click **Alle**. The same order and protection rules apply to slash commands.
5. By default, the first stack is removed on that same button click when allowed; then press **Weiter löschen** once for each remaining stack. In combat, selection can be queued but deletion pauses until combat ends. Because of WoW Forever client restrictions, one click cannot delete three complete stacks.

The **Gesamtwert aufsteigend** control refreshes the list and returns to its first (cheapest) entry; it does **not** switch to single-item-price sorting.

### ElvUI, Titan Panel, and standalone mode

| Integration | Entry point | Behavior |
| --- | --- | --- |
| **ElvUI** (preferred when an ElvUI bag frame is visible) | **Clean** button in the bag header and next to the expandable bag-holder menu | Left-click toggles the list; right-click opens settings. Opening the small bag-holder menu only displays the Clean launcher; it never opens settings automatically. |
| **Titan Panel** (optional) | `BagCleaner` broker/native plugin | Left-click opens/toggles the bag list; right-click opens settings. Presence and category depend on the installed Titan implementation. |
| **Standalone** | **Clean** button beside a visible standard WoW bag | Left-click toggles the list; right-click opens settings. |
| **Minimap** | BagCleaner bag icon | Left-click opens bags and/or the cleaner; right-click opens settings; dragging moves the icon for the current session. |

The addon does not modify ElvUI source files. A particular ElvUI frame name or Titan plugin registration is **not guaranteed** to work in every fork; see [Troubleshooting](#troubleshooting).

### Configuration

The options dialog opens centered above the bag panel **only when explicitly requested**. Open it via the **Optionen** button, right-clicking a Clean launcher, or `/clean settings`. Opening or reopening the ElvUI bag-holder menu never opens it automatically.

| Setting | Default | Effect |
| --- | --- | --- |
| **Automatically open with bags** | Off | Show the side panel when the game detects the bags opening. |
| **Protect white items** | Off | Prevent deletion of otherwise eligible white-quality items; explicit blacklist entries remain protected when disabled. |
| **Confirm before deleting** | Off | Show a BagCleaner confirmation containing the selected count and estimated lost vendor value. Turning it off skips **BagCleaner's** prompt, not client restrictions or Blizzard prompts. |
| **Slots to free** | `3` | Saved number used by `/clean` and the panel; accepted range is 1–128. |
| **Order** | Ascending total stack value | Fixed in v1.4.2; a previously stored single-unit sort option is migrated to stack sorting. |

Use **Hide / Protect verwalten** or `/clean rules` for the rule manager. It supports protecting an item by numeric ID or item link and editing existing entries: **left-click** removes Hide (or Protect if no Hide is present), **right-click** removes Protect. Hidden and protected rules can be cleared separately. They are stored by item ID, not individual bag-slot location.

## Slash commands

The command prefixes **`/clean`** and **`/bagcleaner`** use the same command handler.

| Command | Action |
| --- | --- |
| `/clean` | Select the saved number of cheapest eligible stacks for deletion. |
| `/clean 4` | Select up to four cheapest eligible stacks (also saves `4` as the default count). |
| `/clean all` | Select **all** eligible, unprotected stacks. |
| `/clean show` | Open bags if needed, then toggle the BagCleaner side panel. |
| `/clean panel` | Alias for `show`. |
| `/clean settings` | Toggle settings. |
| `/clean optionen` | Alias for `settings`. |
| `/clean rules` | Toggle the Hide/Protect rule manager. |
| `/clean hidden` | Alias for `rules`. |
| `/clean blacklist` | Also opens the rule manager. |
| `/clean blacklist add 12345` | Protect item ID `12345`; an item link is also accepted. |
| `/clean blacklist remove 12345` | Remove explicit protection from item ID `12345`; an item link is also accepted. |
| `/clean auto` | Toggle auto-open. |
| `/clean protect` | Toggle global protection for white-quality items. |
| `/clean confirm` | Toggle the BagCleaner confirmation prompt. |
| `/clean status` | Print version, detected bag mode, ElvUI state, and Titan status. |
| `/clean debug` | Alias for `status`. |

**Note:** `/clean 4` and `/clean all` start an item **selection**, not a fully unattended deletion process. If there are fewer eligible stacks than requested, the addon selects the available ones and reports the shortfall.

### White-item protection migration in v1.4.7

Earlier versions saved the old default `protectWhite=true`. Version 1.4.7 changes that setting to **off once on upgrade**, so previously installed clients do not remain unintentionally protected. If you manually want to protect all white items, enable the checkbox again; that later choice is preserved. Individual Hide/Protect item rules are not altered.

### Confirmation behavior in v1.4.10

Clicking **Platz schaffen** already authorizes a deletion attempt. BagCleaner now turns off its extra dialog by default (including a one-time migration of the old default). The checkbox remains available for users who explicitly want to confirm every cleanup request. Blizzard-native dialogs cannot be disabled by BagCleaner.

## Deletion safety and limitations

The code checks that the cursor is empty, blocks deletion while in combat, and verifies each candidate again before initiating deletion. It compares slot identity, stack count, item link, unit price, quality, and protection status. Unexpected inventory changes stop the job.

- Confirmation is on by default, but can be disabled in BagCleaner settings.
- On the Forever client path targeted by this code, `DeleteCursorItem()` is treated as requiring a **real user input**. A batch uses a separate in-game click for each additional stack; it does not delete the entire queue from an `OnUpdate` loop.
- On WoW Forever, BagCleaner prefers the native GUID-based deletion API to avoid holding inventory items on the mouse cursor. This protected API still needs one real click per stack, and the addon verifies that the bag slot was actually cleared. The game may show its **own confirmation** or reject a deletion. BagCleaner does not suppress those prompts.
- If the cursor is occupied, combat starts, bags unexpectedly change, or the previously selected stack is no longer the same, processing stops rather than choosing a different item automatically.
- There is **no undo** for successfully deleted items. Start with an expendable gray item when trying a new client or addon version.

## Installation

1. Download the `BagCleaner_vX.Y.Z_Forever.zip` file from the repository's **GitHub Releases** page (the asset created by the release workflow, not GitHub's generic **Source code (zip)**).
2. Exit WoW completely.
3. Extract the archive into the Forever client's `Interface/AddOns/` directory. For an installation with the `_forever_` subfolder, that is typically:

   ```text
   World of Warcraft/_forever_/Interface/AddOns/BagCleaner/BagCleaner.toc
   ```

4. In the character-selection addon list, enable **BagCleaner** (category **Taschen / Bags**).
5. Log in and run `/clean status`. Test a single inexpensive gray item before using batch deletion.

Do not rename the installed addon folder to `BackCleaner`. Existing account-wide saved variables (`BagCleanerDB`) are intended to remain in place across updates; do not delete your `WTF` data just to upgrade the addon.

## Development

The repository contains the game addon in [`BagCleaner/`](BagCleaner/), Lua mocks in [`tests/`](tests/), a Python packaging script in [`scripts/`](scripts/), and GitHub Actions workflows under [`.github/workflows/`](.github/workflows/).

### Repository layout

```text
BackCleaner/                     # Repository root
├── .github/workflows/
│   ├── ci.yml                  # Push / PR validation
│   └── release.yml             # Tag / published release workflow
├── BagCleaner/                # Installed addon name
│   ├── Assets/
│   │   ├── README.md           # Asset conventions
│   │   ├── Icons/              # Future runtime icon assets
│   │   ├── Images/             # Future documentation screenshots
│   │   └── Textures/           # Future runtime textures
│   ├── BagCleaner.toc
│   ├── Core.lua
│   ├── UI.lua
│   ├── Titan.lua
│   ├── README.md
│   └── CHANGELOG.md
├── scripts/build_release.py
├── tests/
│   ├── check_syntax.lua
│   ├── core_mock_test.lua
│   ├── forever_api_mock_test.lua
│   ├── rules_forever_mock_test.lua
│   ├── titan_mock_test.lua
│   └── ui_mock_test.lua
├── .gitignore
└── README.md
```

The three asset subdirectories are currently empty and tracked with `.gitkeep` placeholders. See [asset conventions](BagCleaner/Assets/README.md). There are **no repository screenshots to embed yet**; add real, current screenshots under `BagCleaner/Assets/Images/` before inserting image links into this README.

### Run tests

On Linux (or a suitable development environment) with **Lua 5.1** and **Python 3** installed, run from the repository root:

```bash
cd BagCleaner
for test in ../tests/*.lua; do lua5.1 "$test"; done
cd ..
python3 scripts/build_release.py --tag v1.4.12
```

The test scripts are **headless mocks** of specific game APIs and UI interactions; they are not in-game integration tests. The build script validates the `.toc`, verifies required source files, creates a reproducible ZIP and SHA-256 file, and checks the archive's contents. It does **not** test whether the addon can load in a live WoW Forever instance.

### Release ZIP and asset inclusion

[`scripts/build_release.py`](scripts/build_release.py) packages only:

- `BagCleaner.toc` and the file paths explicitly listed in that TOC;
- `BagCleaner/README.md` and `BagCleaner/CHANGELOG.md`, when present.

It **does not currently package** `BagCleaner/Assets/`, GitHub Actions files, tests, or the repository README. When actual runtime textures are introduced, update and test the build script to include the required asset files; do **not** list images in the TOC merely as a packaging workaround. The installable ZIP is rooted directly at `BagCleaner/`.

## Continuous integration and GitHub Releases

The existing workflows are [`ci.yml`](.github/workflows/ci.yml) and [`release.yml`](.github/workflows/release.yml).

| Trigger | Existing workflow behavior |
| --- | --- |
| Push to a branch | CI installs Lua 5.1, executes all `tests/*.lua`, performs a trial release ZIP build, and validates ZIP contents. |
| Pull request | The same CI validation. |
| Push a `v*` tag | Release workflow checks out the tag, runs Lua tests, builds the ZIP and SHA-256, and creates a GitHub Release or uploads assets to an existing one. |
| Publish a GitHub Release | Attempts the same asset build/upload for the published release tag. |
| Manual `workflow_dispatch` | Accepts an existing tag and runs the release workflow for it. |

The release workflow requests `contents: write` and uses the repository's `GITHUB_TOKEN` through `gh`. It generates **complete English release notes** from every commit since the preceding version tag, including full commit bodies and all Conventional Commit types (`fix`, `feat`, `docs`, `test`, `ci`, `refactor`, etc.). It also embeds the current release section from `BagCleaner/CHANGELOG.md`. Missing version headings fall back to the changelog diff since the prior tag. The **same Markdown file** is sent to GitHub Releases and as the `changelog` field in the CurseForge upload. A previously uploaded CurseForge file is updated with new notes instead of uploaded again.

`python3 scripts/generate_release_notes.py --tag v1.4.12` generates the notes locally; `python3 -m unittest discover -s tests -p 'test_release_notes.py' -v` checks the generator. Complete Git history (`fetch-depth: 0`) is required. Existing published versions are not retroactively modified by pushing a new tag; changes apply to the next release or a deliberate rerun of an existing release with this workflow version.

Uploaded asset names are, for example, `BagCleaner_v1.4.12_Forever.zip` and `BagCleaner_v1.4.12_Forever.zip.sha256`. Uploaded asset names are, for example, `BagCleaner_v1.4.12_Forever.zip` and `BagCleaner_v1.4.12_Forever.zip.sha256`.

### Create a release (recommended: tag push)

1. Update the version in [`BagCleaner/BagCleaner.toc`](BagCleaner/BagCleaner.toc), commit, and push the changes.
2. Create and push the matching Git tag:

   ```bash
   git tag v1.4.12
   git push origin v1.4.12
   ```

3. Check the **Actions** tab for the release workflow; then download the ZIP from **Releases → Assets**.

The tag **must exactly match** `v` + `## Version` from the TOC (`v1.4.12` requires `1.4.11` in the TOC). The build stops if they differ. The release workflow also responds to publishing a release in the GitHub UI, but GitHub's **immutable release** settings can prevent later replacement or upload of assets; tag-push-first avoids that timing issue.

A local tagged build can be generated with `python3 scripts/build_release.py --tag v1.4.12`. The `dist/` output directory is Git-ignored.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `/clean status` is unrecognized | Confirm `BagCleaner/BagCleaner.toc` is one directory below `Interface/AddOns/`, BagCleaner is enabled at character selection, the folder is named `BagCleaner`, and the client accepts interface `16001`. |
| BagCleaner loads but Clean does not appear in ElvUI | Open the bags, run `/clean status`, and use the minimap launcher to isolate a frame-detection problem. Different ElvUI forks may have different frame names. |
| Titan Panel entry is missing | Check that Titan Panel is loaded and whether its LibDataBroker bridge is available; `/clean status` reports the detected Titan registration mode. Use minimap or `/clean show` in the meantime. |
| White items will not delete | **Protect white** is off by default. Check whether you enabled the optional setting, blacklisted the item, or the client lacks reliable quest identification. |
| An item is missing from the list | Check vendor sell price, quality, quest/conjured/hearthstone filtering, and any Hide rule. |
| `/clean all` does not empty the bag immediately | Selection is not unattended deletion: follow **Weiter löschen** with a real click for each remaining stack. |
| Cleanup stops unexpectedly | Cursor occupancy, combat, modified slots, a server/client prompt, or unavailable API may stop the queue for safety. |
| UI issues after an update | Enable Lua error display with `/console scriptErrors 1`, then `/reload`; save the error and `/clean status` output. |

## Further information

- [Addon-specific notes (German)](BagCleaner/README.md)
- [Changelog](BagCleaner/CHANGELOG.md)
- [Asset policy and texture examples](BagCleaner/Assets/README.md)

