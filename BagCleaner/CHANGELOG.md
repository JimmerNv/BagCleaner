## 1.4.12 – WoW Forever

- Publish complete release notes to GitHub Releases and CurseForge: include all commits (including merges), their types and full descriptions since the preceding tag.
- Include the current version entry from `BagCleaner/CHANGELOG.md` in the published release notes.
- Allow safe changelog-only updates for already uploaded CurseForge files without creating duplicate release archives.
- Add automated release-note regression tests to regular CI and tag-triggered releases.
- No changes to BagCleaner gameplay, item deletion, protection rules, or saved variables.

## 1.4.11 – WoW Forever

- Fix BagCleaner options reopening automatically when the ElvUI bag-holder menu is shown after the user has opened settings once.
- Decouple ElvUI bag-holder `OnShow`/`OnHide` callbacks from the BagCleaner settings window; only the small Clean launcher follows the holder's visibility.
- Keep settings accessible exclusively through explicit actions, including right-click on a Clean launcher, the Options button, and `/clean settings`.
- Respect the existing "automatically open with bags" preference only for the cleanup list, not the options dialog.
- Add UI regression tests covering first open, repeated bag-holder toggles, user-opened settings, bag reopen, and holder frames that are already visible during initialization.
- Preserve deletion behavior, existing white-item defaults, protection rules, ElvUI, Titan Panel, and standalone integration.

## 1.4.10 – WoW Forever

- Fix cleanup occasionally leaving an item on the cursor when `DeleteCursorItem()` was silently blocked by the WoW Forever client.
- Prefer the native GUID-based `C_Item.DeleteItem()` path when available to avoid picking up items at all; retain a guarded legacy cursor fallback.
- Treat a successful Lua API invocation as a *request*, not as proof that the item was removed; verify inventory changes before advancing the cleanup queue.
- Keep requested cleanup selections paused during combat instead of silently abandoning them; a new click is required after combat.
- Make BagCleaner's additional confirmation opt-in by default and migrate the old default once to reduce unnecessary dialogs. Client-native confirmations, if required, are not suppressed.
- Preserve the required one-real-click-per-stack limit on Forever 1.60.1. No timers or simulated input attempt to bypass protected deletion APIs.
- Preserve manually protected and hidden items, quest exclusions, and ascending total-stack vendor-value prioritization.

## 1.4.9 – WoW Forever

- Fix the headless UI test suite to match BagCleaner 1.4.5–1.4.8 behavior.
- Verify that white-quality items are not protected by default, while manual opt-in protection remains available.
- Verify the Delete button never protects items and right-click remains the only Hide/Protect action.
- Verify that the options window opens centered and above BagCleaner.
- Remove outdated tests for the retired quick-blacklist shortcut.
- No changes to gameplay behavior, protected-item handling, or the release pipeline.

## 1.4.8 – WoW Forever

- Fix the Forever API regression test to match the new default: white-quality items are not automatically protected.
- Explicitly verify that enabling global white-item protection still excludes white items from queued deletion.
- No change to player-facing deletion behavior or existing saved settings.

## 1.4.7 – WoW Forever

- Fix: White-quality items are **not automatically protected**. Global white-item protection is disabled by default and remains an explicit opt-in.
- Migrate the previously persisted default `protectWhite=true` to `false` once, without touching the saved Hide/Protect item lists. After migration a manually enabled global protection setting persists.
- If the client has no quest-item API, white items are omitted from cleanup for safety rather than automatically listed as protected.
- Preserve the per-row Delete button, right-click Hide/Protect controls, centered options dialog, confirmation and deletion safeguards.

## 1.4.6

- Open the options window centered on screen, above BagCleaner and ElvUI bag frames.
- Keep the Delete button bound exclusively to deletion; right-click opens Hide/Protect.
- Preserve default protection for white-quality items. Protected items cannot be deleted until the relevant protection is explicitly changed.

## 1.4.5 – WoW Forever

- Fix: The per-item Delete button performs a delete action rather than checking the old quick-blacklist modifier.
- Hide, Protect, and Hide + Protect are accessible only through the item right-click context menu.
- A left-click on the item row itself does not delete or protect an item; only the visible Delete button initiates per-item deletion.
- Remove the misleading shortcut configuration UI; retain stored legacy settings without affecting behavior.
- Preserve protected-item safeguards, explicit confirmation, batch queue, and Blizzard taint isolation.

## 1.4.4 – WoW Forever

- Fixed the cleanup queue dropping a fast second hardware click while waiting for the next UI tick.
- The next user click recognizes completed deletions immediately and advances to the next selected stack.
- Item-row action is always labeled "Löschen"; protection and hiding are managed through the context menu.
- Protected items remain non-deletable even when the delete label is visible.
- Improved progress and next-click feedback in the cleanup panel.
- Added regression tests for rapid queue continuation and protected item button labels.
- Each deleted stack still requires a real user click due to WoW Forever client restrictions.

# Änderungen

## 1.4.2 – WoW Forever

- **Fix:** Eigene Löschbestätigung ersetzt die globale Blizzard-`StaticPopupDialogs`-Registrierung, die geschützte Funktionen (z. B. Gildenbank-Käufe, Inventaraktionen und Logout) durch UI-Taint beeinträchtigen konnte.
- Abbrechen bzw. Schließen des Bestätigungsfensters verwirft die vorbereitete Auswahl ohne Löschung.
- Prüfung des Gegenstands vor jeder Löschung sowie echte Nutzerklicks für jeden Stapel bleiben bestehen.
- Regressionstests zur vollständigen Entkopplung von der Blizzard-Popup-Tabelle.

## 1.4.1 – WoW Forever

- Eigenständiger dunkler, fast undurchsichtiger Hintergrund mit Rahmen für das Hauptfenster (auch ohne ElvUI oder SetBackdrop).
- Fallback-Hintergrund für Optionen und Kontextmenüs bei fehlender Skin-API.
- Anzeige und automatische Auswahl immer strikt nach **Händler-Gesamtwert je Stapel aufsteigend**.
- Alte Einzelwert-Sortiereinstellung wird migriert; der Sortierknopf aktualisiert nur noch und springt zum billigsten Eintrag.
- Bei einer neuen Inventar-Aktualisierung beginnt die Liste wieder am Anfang; bestehende Schutz- und Blacklistregeln bleiben unverändert.


## 1.4.0 – WoW Forever

- **Löschen-Button pro Gegenstand:** Statuszeichen `X`/`[S]`/`[BL]` durch eine sichtbare und tatsächlich anklickbare Schaltfläche **Löschen** bzw. **Schutz** ersetzt.
- Stapelanzahl und Gesamt-Händlerwert werden getrennt angezeigt; keine rätselhafte Zahl mehr ganz rechts.
- **Einstellbare Blacklist-Tastenkombination** unter BagCleaner-Optionen (Standard Strg+Umschalt+Linksklick). Wählbar: Alt+Umschalt, Strg+Alt, Strg, Alt, Umschalt, Aus.
- Schnellklick auf eine BagCleaner-Zeile oder deren Löschen-Button schützt den entsprechenden Item-Typ; kein automatisches Entsperren durch wiederholtes Klicken.
- Sicherheitsregel: Einzelitem-Klick darf während einer laufenden Massenlösch-Warteschlange nicht den nächsten fremden Stapel löschen.
- ElvUI-/Blizzard-Inventar-Klickhandler bleiben unberührt.
- Beibehaltung der Forever-Interfacekennung `16001` und Kategorie `Taschen`.
- Neue Mock-Tests für den Button, Preisformatierung, Schnellklick, Einstellungsmenü und Tastenkombinationen.

# Changelog

## 1.3.0 – 16.11.2026 (WoW Forever)

- Verbindlich WoW Forever: Interface 16001, Kategorie Taschen.
- Aus der Aufräumliste ausschließen: Ruhesteine, herbeigezauberte Gegenstände mit Tooltip-Marker und Gegenstände ohne positiven Händlerwert.
- Rechtsklick auf BagCleaner-Zeile zeigt kleines Menü mit **Hide**, **Protect (Blacklist)** und **Hide + Protect**.
- Hide blendet einen Item-Typ aus der BagCleaner-Liste aus und verhindert eine automatische Auswahl; Protect verhindert das Löschen bei weiterhin sichtbarer Zeile.
- Item-ID-basierte persistente `hidden`-Datenbank ergänzt, alte SavedVariables bleiben kompatibel.
- Blacklist umfasst jetzt auch graue Gegenstände, nicht nur weiße.
- Gemeinsame Verwaltung mit einzelnem Entfernen von Hide/Protect über Optionen oder `/clean rules`; `/clean blacklist` bleibt erhalten.
- Zusätzliche Forever-Mocktests für Conjured, Händlerpreis 0, Hide, Protect, kombinierte Regeln und Clean All.

## 1.2.0 – 16.11.2026

- Interface auf Forever 16001 umgestellt; `C_Container` und `C_Item` integriert.
- Addon-Kategorie Taschen, eigenständiger Minikarten-Zugriff und ElvUI-Integration.
- Auswahl mit Löschbestätigung und pro Stapel einer echten Benutzeraktion.
