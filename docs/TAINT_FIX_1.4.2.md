# BagCleaner 1.4.2 – UI taint investigation

**Target:** WoW Forever, interface 16001 (not WoW 3.3.5a or retail).

## Report and evidence

The user reports an `ADDON_ACTION_BLOCKED`-style warning naming BagCleaner while attempting to purchase a guild bank tab, and failures to use/convert bag essences with a right click after closing the Auction House.

The supplied `taint.log` contains ten `Execution tainted by BagCleaner while reading global StaticPopupDialogs` entries. They arise from Blizzard's `StaticPopup.lua`, `GameDialog.lua`, the game-menu ESC path, and player logout/quit handling. The supplied excerpt does **not** contain the actual `PurchaseGuildBankTab`, `UseContainerItem`, split, or Auction House blocked-function call, so the exact cause of those two user actions is not proven solely by the log.

Review of version 1.4.1 found that `Core.lua` used both a module-scope `StaticPopupDialogs.BAGCLEANER_CONFIRM` assignment and `StaticPopup_Show`. Blizzard's global popup registry is read by secure UI code for unrelated actions, and addon-attributed writes can taint the registry.

The log separately contains taint attributed to `Omen`, `Gatherer`, `AckisRecipeList`, `RareScanner`, `WIM`, `PallyBuffs` and `TitanUI` during game-menu/UI panel operations. These are **separate** leads; this patch does not claim to fix or assign blame for their code.

## Change

- Delete all runtime references to `StaticPopupDialogs` and `StaticPopup_Show`.
- Use `BagCleanerDeleteConfirmation`, an addon-owned dialog with explicit `Abbrechen` and `Jetzt löschen` buttons.
- Only the confirmation button's real click can initiate the first deletion; existing per-stack click requirements and live-slot revalidation remain unchanged.
- On cancel, hide or failed dialog construction, discard `BC.pending` without deleting anything.
- Add regression tests asserting that no runtime Lua module touches the Blizzard popup registry and verifying success, cancel and failure paths.
- No changes to ElvUI, Titan Panel or native Blizzard bag item click handlers.

## Local validation

Run from the repository root:

```sh
cd BagCleaner
for test in ../tests/*.lua; do lua5.1 "$test"; done
cd ..
python3 scripts/build_release.py --tag v1.4.2
```

The mocked Lua tests run successfully in the local `texlua --luaonly` environment. This is **not** a live WoW Forever client test.

## Live-client verification (important)

1. Fully restart WoW or run `/reload` **after installing v1.4.2**. Existing taint from previously loaded code does not vanish until UI code is reloaded.
2. Enable BagCleaner and verify `/clean status` says `1.4.2`.
3. Open the guild bank and **open the buy-tab confirmation only**; do not spend gold merely for testing. Verify that UI controls remain responsive and that the popup is not blocked.
4. Open and close the Auction House, then use/right-click an essence in your bags, including after an inventory update and without running BagCleaner cleanup.
5. Run `/clean 1`, confirm in BagCleaner's new private dialog and verify that one real click deletes only the selected, unprotected gray/eligible item. Also test cancellation and inventory-change abort.
6. Verify ElvUI bag `Clean` launchers, settings, standalone view, minimap/Titan integration, and logout.
7. If either reported bug remains, test with BagCleaner disabled and `/reload`, then with BagCleaner alone. Capture a fresh `taint.log` and `ADDON_ACTION_BLOCKED`/`ADDON_ACTION_FORBIDDEN` function name at the instant of the failure; other addons may be independently responsible.

**Limitations:** Taint may arise from multiple addons; the provided log primarily shows logout/game-menu execution. Auction House item-use taint may have a separate cause.
