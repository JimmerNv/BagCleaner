# BagCleaner assets

This directory is reserved for images and game-rendered textures used by **BagCleaner**, the WoW Forever addon in the `BackCleaner` repository. The three subdirectories are intentionally separate so documentation files and in-game assets are not confused.

## Directory purposes

| Directory | Intended contents | Typical format |
| --- | --- | --- |
| `Icons/` | BagCleaner-specific icons for launchers, actions, or status indicators rendered in game | `.blp` or another format confirmed to load in the target client |
| `Images/` | Screenshots and illustrations for GitHub documentation, guides, and release notes | `.png` (preferred), `.jpg` for photographic images |
| `Textures/` | Larger reusable in-game textures, backgrounds, borders, and decorative UI elements | `.blp` or target-client-verified `.tga` |

There are **no production assets in these directories yet**. Each folder contains a `.gitkeep` solely to keep its empty structure in Git. Remove that placeholder when actual files are committed if it is no longer useful.

## File naming conventions

- Use descriptive **lowercase kebab-case** names with ASCII letters and digits, such as `clean-action.blp`, `panel-background.blp`, or `standalone-panel.png`.
- Avoid spaces, locale-specific characters, and ambiguous names such as `final2.png`.
- Prefer stable names for assets referenced in Lua or README files; update those references when renaming.
- Keep screenshots representative of the currently supported WoW Forever interface; do not commit screenshots containing personal chat, player data, or account details unless intentionally reviewed.
- Do not commit editable source files or large duplicates unless they are needed to maintain the asset.

## Choosing formats

**GitHub documentation:** use lossless `.png` for screenshots and UI examples. Use `.jpg` for large photographic material when appropriate. Give images concise, descriptive alt text.

**WoW runtime:** `.blp` is the conventional game texture format; `.tga` may also be usable, depending on the current client. Verify each format in the actual Forever client. A GitHub-friendly `.png` screenshot should **not** be assumed to load as a WoW texture.

## Referring to textures in Lua

Pass a WoW virtual path to `SetTexture`; use double backslashes in Lua string literals:

```lua
local icon = frame:CreateTexture(nil, "ARTWORK")
icon:SetTexture("Interface\\AddOns\\BagCleaner\\Assets\\Icons\\clean-action.blp")
```

```lua
local background = frame:CreateTexture(nil, "BACKGROUND")
background:SetAllPoints(frame)
background:SetTexture("Interface\\AddOns\\BagCleaner\\Assets\\Textures\\panel-background.blp")
```

These are **examples of paths for future files**, not files currently included in the repository. Use exactly the filename and extension of the file you eventually add. Only call texture methods on appropriate WoW frame/texture objects.

## Referencing documentation images

When a screenshot has actually been committed to `Images/`, reference it from the repository root README with a **relative Markdown link**:

```markdown
![BagCleaner standalone panel](BagCleaner/Assets/Images/standalone-panel.png)
```

Do not insert the example into the visible README until that file exists; otherwise GitHub will show a broken image. `Images/` is for documentation, not automatically an install-time asset directory.

## Important: release packaging is selective

The current release builder at [`scripts/build_release.py`](../../scripts/build_release.py) packages the TOC, its explicitly listed source files, and the addon README/changelog. It **does not copy the `Assets/` tree** into the downloadable WoW ZIP.

When you introduce a runtime icon or texture, update and test the release packaging process so that the needed binary files are included at their expected `BagCleaner/Assets/...` paths. Do **not** add an image filename to `BagCleaner.toc` solely to make the builder include it: TOC entries are intended for loadable addon source, not arbitrary assets.

Screenshots used only in GitHub documentation generally do not need to ship inside the installable game addon.
