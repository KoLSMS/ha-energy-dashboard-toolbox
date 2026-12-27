# Changelog

## v1.5.3 (2026-12-27)

### Improved
- **Consistent Display settings toggle / Einheitliche Checkbox unter Darstellung:** Replaced the standalone conditional **`Show Getting Started again`** button with a permanent matching checkbox (**`Show “Getting Started” checklist on Overview`**) right beneath **Show technical sensor IDs**. Saves immediately cross-device.

## v1.5.2 (2026-12-27)

### Improved
- **Restore Getting Started checklist:** Added a **`Show Getting Started again` / `Erste Schritte wieder anzeigen`** button under **Settings → Display** whenever the checklist was previously hidden.
- **Energy Report (PDF) layout polish:**
  - Replaced duplicate inline `Prior year incomplete` strings (which pushed the table past the A4 right edge) with clean `—` cells and a single calm footnote below the table.
  - Localized dates in the header and footnote (e.g. `01.01.2026 – 27.12.2026`, `25.04.2025`) and kept `8 Backups` together without awkward line breaks.
- **Updated header subtitle (DE/EN & README):** Now highlights **Statistics, Repairs, Costs & Tariffs**.

## v1.5.1 (2026-12-27)

### Fixed
- **Fresh-install popup fix:** New installations (`whats_new_seen_id === ""`) no longer get a blocking **What's New** popup covering the **Getting Started** checklist — they land calmly on **Overview** (with the unread dot under `System → What's new`).
- **Updated What's New dialog (`v1.5.1`):** Replaced stale `v1.2.0` text (*Daten-Werkzeuge*, *Nachhol-Balken*, `÷1000`) with current wording.
- **Hints KPI card spacing:** Added slightly more breathing room and line-height under hint links.

## v1.5.0 (2026-12-27)

### Added
- **First-install onboarding & empty state on Overview / „Erste Schritte“-Checkliste:**
  - When no Energy Dashboard sources exist yet, Overview shows a calm card with a direct shortcut to Home Assistant's Energy Dashboard settings.
  - Otherwise, shows an optional, auto-checked **Getting Started (`X / 4`)** checklist (Energy Dashboard connected, first Statistics Cleanup check, base fee, prepayment/current tariff). Automatically hides when completed, and can be dismissed cross-device via **`Hide checklist` / `Checkliste ausblenden`** (`ui_state_save`).

## v1.4.0 (2026-12-27)

### Added
- **Cross-device persisted UI state / Geräteübergreifend gespeicherte Klappzustände:** Both **sidebar groups** (`Repair`, `Costs`, `System`) and **Overview category rows** (`Strombezug`, `Einzelgeräte`, etc.) now persist server-side in Home Assistant options (`ui_state_save`) with instant `localStorage` caching — so desktop, tablet, and mobile app always open exactly how you left them.

## v1.3.1 (2026-12-27)

### Improved
- **Smart default sidebar state:** Desktop sidebar groups now start **collapsed by default**, automatically expanding only groups with active issues (`Repair` when anomalies/over-tracking exist, `Costs` when unlinked base fees exist). Manual toggles continue to persist in `localStorage`.

## v1.3.0 (2026-12-27)

### Improved
- **Collapsible desktop sidebar groups:** **Repair**, **Costs**, and **System** can now be expanded/collapsed with state persisted in `localStorage`. Aggregated issue badges and the unread *What's New* dot stay visible even when collapsed; switching to a tab inside a collapsed group opens it automatically.
- **Grouped mobile navigation dropdown:** Replaced the long horizontal scroll bar on mobile (`≤ 820px`) with a clean native grouped `<select>` (`<optgroup>`) showing every view and badge count at a glance.

## v1.2.6 (2026-12-27)

### Improved
- **Plain everyday wording in Gap Smooth & Factor Scale:**
  - Replaced awkward German *„Nachhol-Balken“* / *„Nachhol-Wert“* (EN: *catch-up bar*) with natural **„aufgelaufener Verbrauch“ / „Aufgelaufener Wert“ / „nächster Messwert“** (EN: *accumulated reading / accumulated value*).
  - Replaced tiny, hard-to-read `÷` / `×` symbols in Factor Scale with clear localized text: **„durch 1.000“ / „mal 1.000“** (EN: **“divide by 1,000” / “multiply by 1,000”**).

## v1.2.5 (2026-12-27)

### Improved
- **Time Shift preview wording & safety / Zeitversatz Vorschau-Text & Sicherheitsabfrage:** Replaced misleading `Hours adjusted` / `Geändert` in the preview with **`Preview: … Would shift: …` / `Vorschau: … Würde … Std. verschieben`**, added sensor name & date range, and required a confirmation checkbox before enabling **Apply shift**.

## v1.2.4 (2026-12-27)

### Improved
- **Factor Scale safety guard / Faktor-Korrektur Sicherheitsabfrage:** Added a clear inline preview box (showing sensor name, date range, and old → new totals), a large-change warning banner, and a mandatory confirmation checkbox before enabling **Apply scaling** — matching Meter Replacement's safety pattern. Also localized numbers in the final confirm dialog.

## v1.2.3 (2026-12-27)

### Improved
- **Factor Scale clarity & safety / Faktor-Korrektur verständlicher & sicherer:** Defaulted the factor dropdown to an empty **`Select factor…` / `Faktor wählen…`** placeholder (disabling Preview until chosen) and added a clear one-line example (`3,077 kWh` instead of `3.077 kWh` → `÷ 1,000`).

## v1.2.2 (2026-12-27)

### Removed
- Cleaned up unused legacy `data_repair` sub-tab string keys (`drTitle`, `drSubtitle`, `drTab*`, `drFactorCustomLabel`) and unused `[data-dr-mode]` listener; pointed **What's New** CTA directly to `dr_gaps`.

## v1.2.1 (2026-12-27)

### Improved
- **Direct Repair menu items / Einzelne Menüpunkte unter REPARATUR:** Replaced the generic **Data Tools (`Daten-Werkzeuge`)** wrapper with three clear standalone entries directly under **Repair (`REPARATUR`)**: **Gap Smooth (`Lücken glätten`)**, **Factor Scale (`Faktor-Korrektur`)**, and **Time Shift (`Zeitversatz`)** — each with its own focused heading and description.

## v1.2.0 (2026-12-27)

### Added
- **Data Tools / Daten-Werkzeuge (Repair — 3 safe repair utilities in one compact tab):**
  - **Gap Smooth (`Lücken glätten`):** Detects missing-hour gaps followed by catch-up spikes and fills the missing hours with evenly interpolated sums — 100 % lossless, with selectable gap table and audit backup record.
  - **Factor Scale (`Faktor-Korrektur`):** Scales hourly deltas across a chosen date range (`÷1000`, `÷100`, `÷10`, `×10`, `×100`, `×1000`) to fix unit or decimal errors, with dry-run preview and full **1-click Undo** backup.
  - **Time Shift (`Zeitversatz`):** Losslessly shifts hourly deltas inside a date range by `±1` or `±2` hours (fixes cloud/DST offsets) while keeping total cumulative consumption unchanged, with full **1-click Undo** backup.
  - New `modules/data_repair/tools.py`, 6 WebSocket commands, unit test `test_data_repair_gaps_scale_and_shift`, updated **What's New** (`v1.2.0`), `.github/ISSUE_TEMPLATE/02_bug_report.yml`, and **README.md**.

## v1.1.3 (2026-12-26)

### Fixed
- **Sidebar placement / Amortisierung unter KOSTEN:** Placed **Payback (`Amortisierung`)** directly inside the **Costs (`KOSTEN`)** group below **Base Fees (`Grundgebühren`)** without an extra divider line, keeping the aligned `13px` / `22px` indentation.

## v1.1.2 (2026-12-26)

### Fixed
- **Sidebar alignment & Payback placement / Menüleiste sauber ausgerichtet:** Moved **Payback (`Amortisierung`)** next to **Overview (`Übersicht`)** in the top-level group (no longer orphaned between two dividers) and aligned group headers exactly with the `13px` left edge of top-level items (clean `22px` indent for sub-items).

## v1.1.1 (2026-12-26)

### Fixed
- **Hotfix `SyntaxError` in `websocket_api.py` (line 4179):** Fixed `e.get("statistic_id"])` → `e["statistic_id"]` in `_build_payback_payload()`.

## v1.1.0 (2026-12-26)

### Added
- **Payback & Amortization / Amortisierung (own top-level sidebar item):**
  - **Device Replacement calculator:** Works immediately for every household — pick any measured device (auto-fills real yearly kWh & electricity price), enter purchase price & new yearly usage (with quick `−30 % / −50 % / −70 %` buttons), save/edit/delete multiple scenarios, and inspect annual savings, payback duration, verdict badge, and 5/10-year net balance.
  - **PV & Battery payback:** Activates automatically once solar/battery sources exist in the Energy Dashboard — shows self-consumption, autarky, saved grid cost + feed-in revenue, **battery efficiency & losses (kWh & EUR)**, amortized `%`, and estimated remaining payback time.
  - New `modules/payback/calculator.py`, WebSocket commands (`payback_overview`, `payback_save_pv`, `payback_save_scenario`, `payback_delete_scenario`), unit test `test_payback_device_and_pv_battery`, updated **What's New** (`v1.1.0`), `.github/ISSUE_TEMPLATE/02_bug_report.yml`, and **README.md**.

## v1.0.3 (2026-12-26)

### Improved
- **YoY trend arrows for Top 10 devices & Top 5 areas in Energy Report (PDF):** Shows directional trend arrows (`↗` / `→` / `↘` + `%`) and muted prior-year kWh values per device and per area (only when ≥ 90 % day coverage exists in the prior year).
- **PDF table polish:** Consistent 1-decimal percentage formatting (`13,0 %` instead of `13 %`) in the **Share** column plus a subtle note clarifying that share percentages are relative to measured device usage.

## v1.0.2 (2026-12-26)

### Improved
- **Direct PDF report from Cost Analysis / Direkt-PDF ohne Doppelabfrage:** Clicking **`Report / PDF` (`Bericht / PDF`)** in **Cost Analysis** now directly generates the report for the already selected period (`this_month`, `last_month`, `last_30_days`, `this_year`, `last_year`) without asking for the period a second time. (The period picker modal stays on **Overview**, which has no period selector.)

## v1.0.1 (2026-12-26)

### Fixed
- **Energy Report YoY comparison guard / Vorjahresvergleich-Schutz:** Only shows a year-over-year percentage (`%`) when the prior-year window has at least **90 %** day coverage compared to the current period. Incomplete prior years now calmly show **`Prior year incomplete (X d, from YYYY-MM-DD)` / `Vorjahr unvollständig (X T., ab YYYY-MM-DD)`** instead of a misleading spike (e.g. `+59.7 %`).
- **Transparent prior-year values:** When coverage is complete, the exact prior-year usage and total cost now appear directly beneath each `%` figure in the printable report.

## v1.0.0 (2026-12-26)

First stable release of **Energy Dashboard Toolbox** — all core modules complete and ready for everyday use. Future updates follow SemVer (`v1.0.x` fixes, `v1.1.0+` optional additions).

### Added
- **Silent Sensor & Price Watchdog / Stiller Sensor- & Preis-Wächter:** Detects `unavailable` / `unknown` Energy Dashboard sources, stale statistics (configurable via Settings, default **`48 h`**, `0 = off`), and broken `entity_energy_price` sensors (`unavailable` / `0`). Shown calmly in the **Hints** card and a collapsible detail table on **Overview**.
- **Seasonal Forecast in Prepayments & Bills / Saisonale Prognose in „Abschlag & Rechnung“:** Automatically weights the remaining billing period using your own prior-year monthly profile when ≥ 6 months of prior-year data exist (`Basis: seasonal (prior year)` vs. `Basis: linear`). Added unit test `test_compute_bill_check_seasonal_vs_linear`.

### Changed
- **Milestone `v1.0.0`:** Removed the `BETA` prefix from the panel header badge, updated **What's New** to **`v1.0.0`**, and switched **README.md** from beta warning to a stable release tip.

## v0.15.0-beta.1 (2026-12-26)

### Added
- **Printable Energy Report / PDF (`Energiebilanz`):**
  - Clean A4 light-mode print/PDF summary covering **electricity, gas, and water together** with **year-over-year (YoY) comparison**, electricity breakdown (`untracked`), **Top 10 devices**, **Top 5 areas**, **current contracts & prepayments**, and **data quality snapshot**.
  - Accessible directly via **`Report / PDF` (`Bericht / PDF`)** on both **Overview** and **Cost Analysis** — opens a standalone print view (`Save as PDF / Print`) with automatic HTML download fallback if popups are blocked.
  - New WebSocket command `energy_report` and updated **What's New** dialog to **`v0.15.0`**.

## v0.14.0-beta.2 (2026-12-26)

### Fixed
- **Tariff Simulator monthly spike bug (`2026-07`):** Stopped discarding negative cost correction deltas in `simulate_tariff()` and `websocket_api.py`, so spike + correction pairs cancel out cleanly instead of showing inflated monthly costs. Added unit test `test_simulate_tariff_cancels_negative_cost_corrections`.
- **Tariff Simulator monthly baseline:** When a tariff is marked as **current tariff**, the expandable **Monthly comparison** now compares each month directly against that current tariff instead of raw HA cost statistics.
- **Tariff Simulator self-comparison:** When only the current tariff is selected (no comparison offer added yet), cards 2 & 3 now show neutral `—` instead of duplicating the current cost and `0,00 EUR`.

### Improved
- **Overview balance link & sign polish:** Made the projected credit/due line clickable (opens **Prepayments & Bills**), added a **`Compare tariffs →`** link when a payment is due, and removed the double negative (`vorauss. 250 EUR Nachzahlung` instead of `-250 EUR Nachzahlung`).
- **Tariff Simulator savings card wording:** Renamed to **Savings if switching (simulated)** / **Ersparnis bei Wechsel (simuliert)** with `approx. X/year cheaper` (no contradictory minus sign).
- **Renamed Bill Check → Prepayments & Bills (`Abschlag & Rechnung`)** across sidebar and headers, and rewrote invoice mismatch hints in plain consumer language (mentioning typos, gross/net VAT, bonuses, extra fees, and Meter Reading).

## v0.14.0-beta.1 (2026-12-26)

### Added
- **Contract expiry reminders on Overview / Vertragsablauf-Hinweis:** When a saved tariff marked as **current tariff** has a `valid until` date within the next 90 days (or already expired), the **Hints** card shows a calm direct link to **Tariff Simulator** (`expiring_tariffs` in `ws_overview`).
- **CSV Export in Cost Analysis / CSV-Export in der Kostenauswertung:** One-click Excel-friendly UTF-8 BOM CSV download (semicolon-separated for DE, comma-separated for EN) for either **Devices** or **Areas** view.
- Updated **What's New** splash dialog to **`v0.14.0`**.
- Updated **README.md** to cover Meter Reading, Tariff Simulator (current tariff, term, bonus, validity dates, contract expiry reminders), CSV Export, and the improved sidebar navigation.

## v0.13.0-beta.5 (2026-12-26)

### Improved
- **Clearer sidebar navigation hierarchy / Menüleiste optisch klarer gegliedert:** Added subtle dividers between navigation groups, bolder uppercase section headers (**Repair**, **Costs**, **System**), and gentle indentation for sub-items (desktop) plus subtle vertical separators on mobile.

## v0.13.0-beta.4 (2026-12-26)

### Fixed
- **Meter Reading layout / Zählerstands-Abgleich Optik:** Switched the form and KPI cards from mismatched class names (`grid-form` / `kpi-grid` / `kpi-card`) to the panel's native `form-grid` and `grid` / `kpi` classes so all labels, inputs, dropdowns, and KPI cards align cleanly with the rest of the toolbox.

## v0.13.0-beta.3 (2026-12-26)

### Improved
- **Clearer wording & form layout in Tariff Simulator / Tarif-Simulator:**
  - Renamed **New unit price / New base fee** to neutral **Unit price / Base fee** (`Arbeitspreis` / `Grundgebühr`) so labels stay accurate for both current contracts and new offers.
  - Moved the **This is my current tariff** checkbox to the **top** of the form; toggling it immediately switches the heading and name placeholder between **Current tariff** (`Aktueller Tarif`) and **New offer / comparison tariff** (`Neues Vergleichsangebot`).

## v0.13.0-beta.2 (2026-12-26)

### Added
- **Current tariff baseline, contract term & bonus in Tariff Simulator / Tarif-Simulator:**
  - Mark any saved tariff as **This is my current tariff / Das ist mein aktueller Tarif** (per energy type) so all competing offers are compared fairly against it on your exact HA usage — even without separate base fee configuration.
  - Added optional **contract term (`months`)**, **one-time bonus**, and **validity dates (`valid from` / `valid until`)** per offer.
  - Table now shows **Eff. / mo** (effective monthly cost incl. prorated bonus), **`Current` / `Aktuell`** badge, and sorts cheapest effective tariff first with the **`Best` / `Günstigster`** badge.
  - Added unit test `test_simulate_tariff_term_and_bonus`.

## v0.13.0-beta.1 (2026-12-26)

### Added
- **Meter Reading Reconciliation & Correction / Zählerstands-Abgleich & Korrektur (new tool under Repair):**
  - Enter a real reading from your physical electricity, gas, or water meter along with the reading date/hour and compare it directly against Home Assistant (`state` with automatic fallback to `sum`, or explicit `sum` mode).
  - Choose between a **single adjustment** at the matched hour or **spreading the difference evenly** across a period from a chosen start date.
  - Shows 3 live KPI cards (**Physical reading**, **Home Assistant**, **Difference**), full dry-run preview before applying, automatic statistics backup with **1-click Undo**, and a direct shortcut to **Backups & Undo**.
  - New `modules/meter_reading/reconciler.py`, WebSocket commands `meter_reading_preview` & `meter_reading_apply`, and unit test `test_plan_meter_reading_single_and_spread`.
- Updated the **What's New** splash dialog to **`v0.13.0`** with a direct shortcut to **Meter Reading**.
- Added **Meter Reading** to `.github/ISSUE_TEMPLATE/02_bug_report.yml`.

## v0.12.0-beta.2 (2026-12-26)

### Improved
- **Saved comparison tariffs list in Tariff Simulator / Tarif-Simulator:**
  - Save, edit, and delete multiple named tariffs (e.g. *Provider A*, *Provider B*, electricity/gas/water, flat or HT/NT) and compare them side by side — automatically sorted cheapest first with a **`Best` / `Günstigster`** badge.
  - Clearly labels whether **Current cost (HA)** includes a base fee (`incl. base fee` / `excl. base fee`) so comparisons are always transparent.
  - New WebSocket commands: `tariff_sim_list`, `tariff_sim_save`, `tariff_sim_delete`.

## v0.12.0-beta.1 (2026-12-26)

### Added
- **Tariff Simulator / Tarif-Simulator (new full feature under Costs):**
  - Simulates your **real hourly usage** from Home Assistant (electricity, gas, or water) against an alternative flat or **day/night (HT/NT)** tariff (`unit price` + `monthly base fee`).
  - Shows 3 live KPI cards: **Current cost (HA)**, **Simulated tariff**, and **Savings / Extra cost** (projected per year!).
  - Expandable **Monthly comparison** table comparing real vs. simulated cost month by month.
  - New `modules/tariff_sim/calculator.py`, WebSocket command `tariff_simulate`, and unit test `test_simulate_tariff_flat_and_ht_nt`.
- Updated the **What's New** splash dialog to **`v0.12.0`** with a direct shortcut to **Tariff Simulator**.

## v0.11.0-beta.2 (2026-12-26)

### Added
- **Directional trend arrows (`↗` / `→` / `↘`)** across both **Devices** and **Areas** views (and expanded devices inside each room): `↗` for increases (`≥ +15 %`, amber at `≥ +25 %`), `↘` for decreases (`≤ −15 %`, green), and `→` for steady usage.
- **Room-level trends & pattern counts in Areas view:**
  - Each room aggregates baseline usage for exact trend comparisons (`Sort: Trend %` works on rooms too).
  - Shows compact **`X Always-on` / `X Dauerläufer`** and **`X Night standby` / `X Nacht-Standby`** badges directly on each room row and inside expanded device lists.
  - **Filter** dropdown and **Insights & Saving Tips** adapt automatically when viewing **Areas**.

## v0.11.0-beta.1 (2026-12-26)

### Added
- **Areas / Bereiche breakdown in Cost Analysis:**
  - Switch Cost Analysis between **`Devices` / `Geräte`** and **`Areas` / `Bereiche`** — automatically grouped by your existing Home Assistant areas (`Entity → Device → Area`) with zero manual labeling required.
  - Expand any room to view every device inside it with usage, cost, and share; devices without an assigned area appear cleanly under **`No area` / `Ohne Bereich`**.
- Updated the **What's New** splash dialog to **`v0.11.0`**.

## v0.10.0-beta.9 (2026-12-26)

### Improved
- **German wording polish:** Replaced remaining `Stunde(n)` / `Eintrag/Einträge` phrases with natural wording and unified `Sicherung` → `Backup` / `Statistik-Backup`.
- **Documentation:** Updated `README.md` with all improvements from `v0.10.0-beta.3` through `v0.10.0-beta.9`.

## v0.10.0-beta.8 (2026-12-26)

### Improved
- **Direct GitHub Bug Report prefill in Feedback & Bugs:**
  - Automatically prefills **`integration_version`**, **`ha_version`**, and the currently open **`area`** tab in the GitHub issue form.
  - Added `Meter Replacement`, `Cost Analysis`, and `Bill Check` to `02_bug_report.yml`.
  - Removed the now-redundant **Copy system info** button for a cleaner modal.

## v0.10.0-beta.7 (2026-12-26)

### Added
- **Feedback & Bugs / Feedback & Fehler entry in the left sidebar under SYSTEM:**
  - Opens a clean dialog with direct links to the GitHub **Bug Report** template (`02_bug_report.yml`), **Feature Request** template (`03_feature_request.yml`), and the matching community forum (**`simon42`** in DE / **Home Assistant Community** in EN).
  - Includes a **Copy system info** button copying only versions, language, and sensor count (no private names or sensor IDs).

## v0.10.0-beta.6 (2026-12-26)

### Added
- **Saved entries list in Bill Check / Rechnungsabgleich:**
  - Dedicated **Saved entries** table showing each billing period (`Energy type`, `Period`, `Prepayment`, `Invoice`) with **Edit** and **Delete** buttons plus **`+ Add period` / `+ Zeitraum anlegen`**.
  - Supports multiple years/periods and energy types side by side; existing saved values are auto-migrated cleanly with zero data loss.
- **4th KPI card on Overview (`Power cost (this month)` / `Stromkosten (dieser Monat)`):**
  - Displays current month electricity cost (plus prepayment balance hint if configured) and links directly to **Cost Analysis**.

## v0.10.0-beta.5 (2026-12-26)

### Improved
- **Persistent cross-device „Was ist neu“ / What's New dialog:**
  - Disabled accidental closing when clicking on the dark backdrop — the dialog now stays open until you explicitly click **Got it / Verstanden** or the feature shortcut button.
  - Saved acknowledgement server-side in Home Assistant options (`whats_new_ack` / `whats_new_seen_id`), so dismissing it once on desktop marks it read on mobile and all other browsers as well.

## v0.10.0-beta.4 (2026-12-26)

### Improved
- **Clearer period, base-fee basis, and estimate note in Bill Check / Rechnungsabgleich:**
  - Cost forecast KPI now dynamically shows **`(incl. base fee)` / `(excl. base fee)`**, the exact date range, and projected usage (`kWh` / `m³`).
  - Recommended monthly prepayment now explicitly states its basis (e.g. `Basis: 12 months (excl. base fee)`).
  - Prepayment input starts empty with a friendly placeholder (`e.g. 85.00` / `z. B. 85,00`) instead of `0`.
  - Added a calm non-binding estimate note reminding users to verify against their utility provider's official meter readings and bill.

## v0.10.0-beta.3 (2026-12-26)

### Improved
- **Calmer first-time experience in Bill Check / Rechnungsabgleich:**
  - When no monthly prepayment is set yet, KPI cards now show **Not set yet / Noch nicht hinterlegt** and **`—`** instead of a scary red payment-due amount (while keeping the helpful **Recommended: ~XX EUR/month** line).
  - Added a gentle blue hint box explaining what to enter first.
  - Collapsed the 4 optional invoice verification fields under **`▸ Check actual utility bill (optional)`** / **`▸ Echte Rechnung gegenprüfen (optional)`** (auto-expands if invoice values are already saved).

## v0.10.0-beta.2 (2026-12-26)

### Added
- **Invoice math plausibility check in Bill Check / Rechnungsabgleich:**
  - Optional **Contract unit price** (`EUR/kWh` or `EUR/m³`) and **Contract base fee** (`EUR/month`) fields let the toolbox verify the supplier's own bill math (`usage × unit price + base fee × months` vs. invoice total) and flag mismatches clearly.
  - Extended unit test `test_compute_bill_check_prognosis_and_invoice`.

## v0.10.0-beta.1 (2026-12-26)

### Added
- **Bill Check / Rechnungsabgleich (new full feature under Costs):**
  - Supports **Electricity (`kWh`)**, **Gas (`m³`)**, and **Water (`m³`)** (defaults to Electricity).
  - Persistent **billing period** (`From`–`Until`), **monthly prepayment** (`EUR/month`), and optional **actual invoice** values (`usage` + `total incl. base fee`) stored per energy type.
  - Shows 3 live KPI cards: **Cost Forecast (HA)** (incl. base fee), **Prepayments in Period**, and **Credit / Additional Payment** with **recommended monthly prepayment**.
  - Optional **Invoice vs. Home Assistant** comparison table with usage/cost differences, effective average price, and plain-language hints (incl. link to Base Fees when missing).
  - New `modules/bill_check/calculator.py`, WebSocket commands (`bill_check_get`, `bill_check_save`), and unit test `test_compute_bill_check_prognosis_and_invoice`.
- Updated the **What's New** splash dialog to **`v0.10.0`** with a direct shortcut to **Bill Check**.

## v0.9.0-beta.5 (2026-12-26)

### Improved
- **Meter Replacement (`⇄` swap button placement):** Moved the compact swap button directly between the **Old sensor** and **New sensor** dropdowns (stacks vertically rotated on mobile).
- **Cost Analysis (`Untracked` visibility):** Increased the `untracked` / `nicht erfasst` sub-line on the Device Usage and Device Cost KPI cards to `14px` with stronger contrast so it stands out immediately.
- **Cost Analysis (`Insights & Saving Tips` placement):** Moved the insights box from the bottom of the page up **above** the device table so key findings are visible without scrolling.

## v0.9.0-beta.4 (2026-12-25)

### Fixed
- Clean singular/plural wording in the Cost Analysis **Insights & Saving Tips** box (`1 device` / `6 devices` and `1 Gerät` / `6 Geräte` instead of `device(s)` / `Gerät(e)`).

## v0.9.0-beta.3 (2026-12-25)

### Added
- **Filter & Sort dropdowns in Cost Analysis:**
  - **Filter:** `All`, `Always-on / Dauerläufer`, `Night standby / Nacht-Standby`, `Notable trend / Auffälliger Trend` — each with live counts (hides the `Untracked consumption` summary row when filtered to a specific pattern).
  - **Sort:** `Cost`, `Usage`, `Trend %`, `Name`.

### Fixed
- Removed the duplicate `hacs-post-release` job from `release.yml` to avoid spurious intermittent GitHub API errors (`hacs/action` already validates on `main` in `validate.yml`).

## v0.9.0-beta.2 (2026-12-25)

### Added
- **Selectable comparison period (`Compare` / `Vergleich`) in Cost Analysis:**
  - Dropdown right next to **Period** (`30 days`, `90 days`, `180 days`, `1 year` — default `90 days`) so seasonal devices can be compared over longer baselines without leaving the screen.

## v0.9.0-beta.1 (2026-12-25)

### Added
- **Smart trends & behavior-based saving tips in Cost Analysis (no manual device labels required):**
  - **Level 1 — Self-comparison trend:** Compares each device's daily average against its own previous 90-day baseline (shows subtle `+X %` / `-X %` badges and projected yearly cost `~XX EUR/yr`).
  - **Level 2 — Hourly pattern detection:** Automatically identifies **Always-on / Dauerläufer** base-load devices (≥ 90 % active hours) and **Night standby / Nacht-Standby** load (02:00–05:00) purely from hourly statistics — never guessing from device names.
  - Replaced the placeholder text below the Cost Analysis table with a live **Insights & Saving Tips** box summarizing base-load yearly cost, significant trend increases (`≥ +25 %` and `≥ +1 EUR/month`), and night-time standby devices.
  - Added unit test `test_compute_device_costs_insights_and_trends`.
- Updated the **What's New** splash dialog to **`v0.9.0`** with a direct shortcut to **Cost Analysis**.

## v0.8.0-beta.11 (2026-12-25)

### Fixed
- **Mobile CSS polish after iPhone test:**
  - Moved mobile `@media` rules to the end of the stylesheet so `.alpha`, `.overview-table`, `.num-col`, and `.status-col` properly override desktop fixed widths (fixes `KategorieSensoren` overlap and clipped `Status` pills).
  - Removed extra `env(safe-area-inset-top)` padding inside the mobile header so there is no double gap above the title bar on iOS.
  - Made the 3rd KPI card (`Hints` / `Hinweise`) span full width on mobile so action links stay on one clean line.

## v0.8.0-beta.10 (2026-12-25)

### Improved
- **Native-style mobile header & scroll container:**
  - Replaced `:host { min-height: 100vh; }` with a proper flex scroll container (`height: 100%; overflow-y: auto; overflow-x: hidden;`) matching native Home Assistant panels so the iOS sidebar footer (`Settings`, `Notifications`, profile) isn't affected.
  - Added a compact 52px sticky mobile header bar (borderless `☰` menu button, Toolbox icon, title, and subtle version line; hides the long desktop subtitle on narrow screens).
  - Switched the Overview table to `table-layout: auto` with compact column padding on mobile so all 4 columns stay cleanly readable.

## v0.8.0-beta.9 (2026-12-25)

### Fixed
- **Mobile Home Assistant sidebar navigation:**
  - Added the standard Home Assistant menu button (`☰`) to the panel header on narrow/mobile viewports (and wired `set narrow` + `hass-toggle-menu`), so users can always open the Home Assistant sidebar and navigate back in the companion app or on phones.

## v0.8.0-beta.8 (2026-12-25)

### Added
- **Affected sensors column (`Betroffen` / `Affected`) in Overview table:**
  - Clearly distinguishes configured sensors (`Sensoren`) from distinct sensors with open issues (`Betroffen`) across every Energy Dashboard category and the **Over-tracking** balance row.
  - Added `affected_sensors` to `overtracking_summary` in `websocket_api.py`.

## v0.8.0-beta.7 (2026-12-25)

### Improved
- **Moved „Was ist neu“ / What's New into the left sidebar under SYSTEM:**
  - Removed the button from the header for a cleaner top bar.
  - Added a calm blue unread dot (`•`) next to the sidebar entry while unread — opening or dismissing the dialog marks it as read and removes the dot immediately until the next major update.

## v0.8.0-beta.6 (2026-12-25)

### Added
- **„Was ist neu“ / What's New splash dialog after major updates:**
  - Shows a calm, one-time modal summarizing major changes (bilingual EN/DE) on the first visit after a feature update — stored via `localStorage` so small bugfix releases never spam users.
  - Includes a direct shortcut button (`Open Meter Replacement →` / `Zählerwechsel öffnen →`) and a subtle header button (`✨ What's new` / `✨ Was ist neu`) to reopen it anytime.
  - Activated for **`v0.8.0`** so it can be tested immediately after updating.

## v0.8.0-beta.5 (2026-12-25)

### Fixed
- **Statistics Cleanup immediate refresh & filter-safe selection:**
  - Fixed rows now disappear from the table **immediately** after `spike_fix` succeeds while the background rescan updates the sidebar badge and final state (no more frozen-looking screen).
  - Localized the fix confirmation toast in EN/DE (`fixAppliedToast`).
  - `_runScan()`, `_ignoreSelected()`, `_unignoreSelected()`, and `_applyFix()` now respect the active **Type** filter via `_selectVisibleScanItems()` so hidden items from other categories are never accidentally selected or modified.

## v0.8.0-beta.4 (2026-12-25)

### Improved
- **Meter Replacement / Zählerwechsel inline errors & swap button:**
  - Preview and merge errors now appear in a persistent **inline error box** directly below the action buttons instead of a tiny disappearing toast in the bottom-right corner.
  - Translated all backend merge error messages cleanly into plain EN/DE (e.g. *„Der alte Sensor hat keine Daten vor dem Start des neuen Sensors. Vielleicht sind Quelle und Ziel vertauscht?“*).
  - Added a **Swap sensors / Sensoren tauschen (`⇄`)** button in the toolbar (and right inside the error box when old/new appear reversed).

## v0.8.0-beta.3 (2026-12-25)

### Fixed
- **Cost Analysis total cost inflation on cost statistics with resets/corrections:**
  - `ws_device_costs_report` previously summed only positive hourly deltas (`if v > 0`) for recorded grid and base-fee cost statistics. Any brief dip to 0 or downward correction caused totals to jump far above the real Home Assistant Energy Dashboard figure (e.g. `7.586 EUR` instead of `~836 EUR`).
  - Replaced with `sum_net_deltas()` so negative corrections and resets cancel out cleanly, matching Home Assistant's own `last_sum - first_sum` calculation.
  - Added unit test `test_sum_net_deltas_handles_drop_and_correction`.

## v0.8.0-beta.2 (2026-12-25)

### Improved
- **Meter Replacement / Zählerwechsel safety & clarity:**
  - Both sensor dropdowns now start empty (`— Please select —` / `— Bitte auswählen —`) instead of pre-selecting two unrelated live sensors; **Check & preview** stays disabled until two different sensors are chosen.
  - Added a confirmation checkbox guard whenever overlap exceeds **24 hours**, preventing accidental merges of two parallel devices.
  - Disambiguated duplicate or generic sensor names (such as `Energie` / `Energy`) by appending the `statistic_id` in the dropdown and preview summary.
  - Formatted all hour counts with locale thousands separators (`10.544`, `6.071`, `6.068`) and clarified the offset hint as `(for X h of the new sensor)` / `(bei X Std. des neuen Sensors)`.
  - Calmer visual hierarchy: neutral summary box for preview stats, single amber box only for actual warnings (overlap and/or Energy Dashboard link reminder).

## v0.8.0-beta.1 (2026-12-25)

### Added
- **Meter Replacement / Zählerwechsel (new full feature under Repair):**
  - Lists **all** energy and volume statistics from Home Assistant's recorder (including unavailable/replaced meters and smart plugs).
  - Dry-run preview showing old/new date ranges, hours to copy, seamless offset, and gap/overlap detection.
  - Automatic unit conversion (`Wh ↔ kWh ↔ MWh`, `L ↔ m³`), lossless history copy + offset shift, automatic backup (`Backups & Undo`, 1-click Undo), and reminder + button if the old sensor is still linked in the Energy Dashboard.
  - New `modules/meter_replace/merger.py`, WebSocket commands (`meter_replace_sources`, `meter_replace_preview`, `meter_replace_execute`), and unit test `test_plan_meter_merge_gap_and_unit_conversion`.
- Updated `README.md` moving Meter Replacement from *Planned Additions* into *Built-in Tools*.

## v0.7.0-beta.1 (2026-12-25)

### First Beta Release!
All core tools are now complete, polished, and grouped in the new sidebar navigation.

### Fixed & Added
- **External `Energy Base Fee` compatibility:**
  - **Cost Analysis** and **Fix Over-tracking** now automatically separate virtual `0-consumption` base fee sensors from real grid meters (never misreporting `0.00 kWh` as untracked consumption again).
  - External base fee costs recorded in the Energy Dashboard are summed directly into **`base_fee_cost`** (so total cost and untracked consumption are 100% exact).
  - **Base Fees** tab now shows a clear note when an externally managed base fee (e.g. from `Energy Base Fee`) is already linked in the Energy Dashboard.
- **Multi-meter grid support:** Sums multiple real `grid_from` meters cleanly in Cost Analysis.
- Switched header badge and status from **ALPHA** to **BETA**.

## v0.6.0-alpha.4 (2026-12-25)

### Changed
- **Clearer excluded-sensors toggle in Settings:** Reworded to active **`Exclude sensors from checks` / `Sensoren von der Prüfung ausschließen`** inside a bordered clickable row with a clear status badge (`none selected` / `X excluded`).
- **Over-tracking default set to `0` (`0 = all`):** Matches the `0 = unlimited/all` convention across all Settings fields (safe since `v0.5.0-alpha.5` float-noise filtering).
- **Fixed mood icon thresholds:** Removed the manual **`Turn hint icon red at`** input from Settings; icon now uses clean built-in thresholds (**green** at `0`, **amber** at `1–10`, **red** at `11+`).

## v0.6.0-alpha.3 (2026-12-25)

### Added
- **Filter dropdown in Fix Over-tracking:** Filter results by note type (*All*, *Likely timing offset*, *Check duplicate plug* — with live counts), automatically selecting only matching rows so harmless timing offsets can be balanced without accidentally modifying suspected duplicate-plug entries.

## v0.6.0-alpha.2 (2026-12-25)

### Added
- **Issue-type filter dropdown in Statistics Cleanup:** Filter scan results by issue type (*All*, *Dropped backwards*, *Brief drop to 0*, *Unusually high value* — with live counts). Selecting a type filters the table and automatically selects **only** those matching rows so different fix strategies can be applied cleanly without manually unchecking rows.
- Split action buttons onto their own clean row below the filter/strategy toolbar for better readability alongside the new left sidebar.

## v0.6.0-alpha.1 (2026-12-25)

### Changed
- **Grouped sidebar navigation (Option B):** Replaced the horizontal tab strip with a clean, sticky left sidebar grouped into **Overview**, **Repair** (*Statistics Cleanup*, *Fix Over-tracking*), **Costs** (*Cost Analysis*, *Historic Costs*, *Base Fees*), and **System** (*Backups & Undo*, *Settings*).
- **Live issue badges** directly in the sidebar for Statistics Cleanup, Fix Over-tracking, and unlinked Base Fees.
- **Responsive mobile layout:** Automatically switches to a horizontally scrollable top bar on narrow screens (`<= 820px`).

## v0.5.0-alpha.9 (2026-12-23)

### Fixed & Improved
- **Cost Analysis exclusive end boundary:** Strictly filters `ts < end_dt` so the first hour of the next month/year never leaks into *Last month* or *Last year*.
- **Smart expand toggle:** Expand arrow (`▸`) now only appears when a device has more than 1 month in the selected range.
- **Untracked consumption row in table:** Adds **`Untracked consumption` / `Nicht erfasster Verbrauch`** directly into the ranked Cost Analysis table (sorted by cost, neutral grey bar matching Home Assistant's Energy Dashboard).
- **Manual price hint:** Correctly displays *"Using your manually entered unit price."* when overriding the price manually.

## v0.5.0-alpha.8 (2026-12-23)

### Added
- **Cost Analysis untracked difference:** Shows subtle **`untracked: X kWh`** and **`untracked: X EUR`** sub-labels directly on the Device Consumption and Device Costs KPI cards so the difference to Total Cost is immediately clear.

## v0.5.0-alpha.7 (2026-12-23)

### Added
- **Cost Analysis base fee shortcut:** When no base fee is included in the total cost KPI card, shows a subtle clickable **`Add base fee →` / `Grundgebühr anlegen →`** link jumping straight to the **Base Fees** tab.

## v0.5.0-alpha.6 (2026-12-23)

### Fixed
- **Cost Analysis boundary accuracy:** Fetches a 1-hour baseline point before the selected period so the very first hour of the month/year is no longer dropped from consumption or cost totals.
- **Dynamic base-fee KPI label:** Shows **`Total cost (excl. base fee)`** / **`Gesamtkosten (ohne Grundgebühr)`** when no base fee is included (`0.00 EUR`), and `(incl. base fee)` only when a base fee actually applies.

## v0.5.0-alpha.5 (2026-12-23)

### Fixed
- **Over-tracking floating-point ghost rows:** When `overtracking_min_kwh` is set to `0`, tiny IEEE-754 floating-point noise (`< 0.00005 kWh`, rounded to `0.0000`) is no longer reported as an unfixable `-0.000 kWh` error that reappears after fixing.

## v0.5.0-alpha.4 (2026-12-23)

### Changed
- **Renamed `Device Costs / Gerätekosten` → `Cost Analysis / Kostenauswertung`** to reflect that it shows both total costs (incl. base fee) and per-device breakdowns.
- **Energy Dashboard as true source of truth:**
  - Total electricity cost now reads Home Assistant's real recorded `<grid>_cost` statistic directly whenever available.
  - Broken or `0.00 EUR` Historic Costs profiles are ignored automatically; unit price falls back cleanly to your Energy Dashboard fixed/entity price or the average recorded price (`cost ÷ kWh`).

## v0.5.0-alpha.3 (2026-12-23)

### Fixed
- **Historic Costs wizard bugs & clarity:**
  - Prevented saving an empty unit price as `0.00 EUR` — now shows a clear validation message.
  - **Correction** mode no longer prefills `From` and `Until` with the same date (`Until` defaults to empty = up to today).
  - Step 3 status banner now honestly differentiates *missing unit price*, *date gaps*, and *all dates covered*.
  - Hid the redundant *"No price profiles yet"* placeholder while the wizard is open.

## v0.5.0-alpha.2 (2026-12-23)

### Fixed
- **Orphaned Base Fee devices:** Deleting a base fee now also removes its device from Home Assistant's Device Registry (not only its two entities).
- **Automatic cleanup on startup:** Leftover ghost `base_fee_*` devices from earlier deletions are removed automatically when Home Assistant starts.

## v0.5.0-alpha.1 (2026-12-23)

### Added
- **Device Costs / Gerätekosten (new read-only tab):**
  - Top KPI cards show **total electricity cost (incl. base fee)** (with base fee sub-label), **device consumption (kWh)**, and **device costs (excl. base fee)**.
  - Ranked table of individual devices with friendly names, inline cost bars, period selector (*This month, Last month, Last 30 days, This year, Last year, All history*), *hide 0 kWh devices* toggle, and expandable **monthly breakdown** per device.
  - Automatically reuses your electricity price periods from **Historic Costs** (incl. HT/NT), with an optional flat `EUR/kWh` fallback input.
  - New `modules/device_costs/calculator.py`, `device_costs_report` WebSocket command, and unit test `test_compute_device_costs_with_base_fee`.

## v0.4.0-alpha.6 (2026-12-23)

### Changed
- **Cleaned up Historic Costs scope (matching `energy_cost_backfill`):**
  - Source dropdown now lists **only Energy Dashboard sources with cost support** (`grid_from`, `grid_to`, `gas`, `water`) — no individual device plugs cluttering the list and no risk of double-counting.
  - Keeps the full guided 3-step wizard, automatic start/cutoff detection, live gap hints, optional HT/NT tariff, `Valid until (empty = ongoing)`, dynamic `EUR/kWh` / `EUR/m³` labels, `Delete profile` button, bill check, and automatic backups.

## v0.4.0-alpha.5 (2026-12-23)

### Changed
- **Guided 3-step Historic Costs wizard (matching `energy_cost_backfill`):**
  - **Step 1 — Source & cost sensor:** Pick any energy/volume statistic and cost sensor, with live guidance if no current unit price is configured yet.
  - **Step 2 — Mode & date range:** Automatically detects **first consumption data** and **first cost value**, recommends **Backfill missing costs** vs. **Fix existing period**, and lets you adjust the exact start/cutoff range.
  - **Step 3 — Price periods:** Shows live **Still without a price** date gaps while editing periods (incl. optional HT/NT off-peak tariff, `Valid until (empty = ongoing)`, and dynamic `EUR/kWh` / `EUR/m³` labels).
- Added mode badges (`Backfill` / `Correction`) on saved profiles and backend support for `cost_backfill_detect`, `start_bound`, and `find_uncovered_ranges` (with unit tests).

## v0.4.0-alpha.4 (2026-12-23)

### Improved
- **Historic Costs UX & flexibility:**
  - Dropdown now lists **all** energy and volume statistics from Home Assistant's recorder (Energy Dashboard sources + devices + other meters), paired with a dedicated **Cost sensor** selector (auto-prefilled when available).
  - Shows a clear hint + **`Open Energy Dashboard settings`** button when the selected source does not yet have a current unit price configured in the Energy Dashboard.
  - Clearly distinguishes **unit price (`EUR/kWh` / `EUR/m³`)** from base fees — dynamic unit label, no duplicate parentheses, and concise subtitle note.
  - **`Valid until (empty = ongoing)`** label directly on the input field (plus the existing hint).
  - **`Off-peak tariff (HT/NT)`** checkbox aligned cleanly on a single line.
  - Renamed per-profile **`Delete`** button to **`Delete profile` / `Eintrag löschen`** (with subtle red border/text) and clarified in the confirmation dialog that existing Home Assistant energy data remains untouched.

## v0.4.0-alpha.3 (2026-12-23)

### Added
- **Smart link between Historic Costs & Base Fees (Option A):**
  - 1-click **`Copy dates from base fee`** button in the Historic Costs editor and **`Copy dates from price profile`** button in the Base Fees editor (matches energy type automatically).
  - Informative **Bill check** line inside the Historic Costs preview showing *consumption cost + matching base fee = approx. total* for the selected months without mixing recorder statistics.

## v0.4.0-alpha.2 (2026-12-23)

### Fixed
- **Historic Costs source detection:** Now also detects Energy Dashboard sources configured with a **fixed price** (`number_energy_price`) or a **price entity** (`entity_energy_price`) — not only explicit `stat_cost` entities — automatically resolving Home Assistant's `<sensor>_cost` / `<sensor>_compensation` statistic ID.

## v0.4.0-alpha.1 (2026-12-23)

### Added
- **Historic Costs (full tab implementation):**
  - New `modules/cost_backfill/calculator.py` with date-range price validation, optional HT/NT off-peak tariff support, continuous sum propagation past cutoff, and monthly breakdown.
  - WebSocket API: `cost_backfill_list`, `cost_backfill_save`, `cost_backfill_delete`, and `cost_backfill_run` (dry-run preview & live write with automatic statistics backup).
  - Full bilingual (EN & DE) UI with friendly Energy Dashboard source names, clean price-period editor (1st-of-month default, ongoing empty end date, collapsible HT/NT checkbox per period, comma decimal support, auto-refresh preview on save).
  - Expandable **Monthly Breakdown** with multi-select checkboxes, select-all header, and **`Apply selected (with backup)`** button outside the scroll box.
  - Unit test `test_compute_cost_backfill_ht_nt_and_selected_months`.

## v0.3.0-alpha.8 (2026-12-22)

### Changed
- **Language & plain-wording polish (EN & DE):**
  - Localized remaining hardcoded strings (base fee name placeholder and select-all checkbox tooltips).
  - Simplified English phrasing (`unusually high values (sensor unit/h)`, `(with backup)`, `Turn hint icon red at (hints)`).
  - Dynamic stale-check hint now displays your configured `{days}` value instead of a hardcoded `7`.
  - Unified German wording (`Statistik-Backups`, `Statistik-Bereinigung`, `Prüfung` instead of `Scan`, `Rotes Symbol ab`).

## v0.3.0-alpha.7 (2026-12-22)

### Added
- **Subtitle in Base Fees:** Added a concise one-line description under the **Base Fees / Grundgebühren** heading for a consistent layout across all tool tabs.

## v0.3.0-alpha.6 (2026-12-22)

### Added
- **Live check-scope line in Fix Over-tracking:** Both before and after checking, shows clearly that each hour compares your main grid meter against the sum of all individual devices, including your configured minimum kWh threshold from Settings.

## v0.3.0-alpha.5 (2026-12-22)

### Added
- **Live check-scope line in Statistics Cleanup:** Both before and after scanning, shows exactly what is being checked according to your active Settings (*Dropped backwards · Brief drop to 0 · Unusually high value (from 1/h)*, plus count of excluded sensors if any).

## v0.3.0-alpha.4 (2026-12-22)

### Changed
- Added a clear plain-language subtitle in **Statistics Cleanup** explaining exactly which sensors are checked (*grid, solar, battery, gas, water & individual devices* from your Energy Dashboard).
- Unified German button wording to **`(mit Backup)`** matching the **Backups & Undo** tab.

## v0.3.0-alpha.3 (2026-12-22)

### Added
- **Expanded Settings tab** grouped into 5 clear cards — all wired live to backend & UI:
  - **Statistics Cleanup:** check range, stale scan warning days (`0 = off`), minimum threshold for unusually high values, toggles for backwards drops / zero drops / unusually high values, and collapsible excluded-sensors list with friendly names.
  - **Fix Over-tracking:** configurable minimum kWh threshold (default `0.005 kWh`).
  - **Hints & Notifications:** toggle startup reminder for unlinked base fees and customize red mood-icon threshold.
  - **Statistics Backups:** retention count/days (`0 = unlimited`) plus live storage usage (`B` / `KB` / `MB`).
  - **Display & Reset:** optional toggle to show technical sensor IDs underneath friendly names, plus **Restore defaults** button.

## v0.3.0-alpha.2 (2026-12-22)

### Added
- **Expandable Over-tracking row in Overview:** Added **Over-tracking (balance) / Übererfassung (Abgleich)** to the bottom of the **Overview** table with a `▸` / `▾` disclosure triangle, clickable badge jumping to **Fix Over-tracking**, and full inline detail table — so the category counts add up visually 1:1 with the **Hints** KPI card (`20 + 10 + 11 = 41`).

## v0.3.0-alpha.1 (2026-12-22)

### Added
- **New tab: Fix Over-tracking / Übererfassung beheben** — detects hourly intervals where total individual device consumption exceeds the main grid meter (grey negative bar in Home Assistant's Energy Dashboard).
  - Clean 2-step flow (**Check over-tracking** → review results with **friendly sensor names**, localized timestamps, largest device, and timing-offset vs. duplicate-plug hint).
  - Lossless hour-boundary balance fix: shifts the difference between hour `t` and hour `t+1` on the primary grid meter so **no kWh is lost** and total daily/monthly/yearly consumption stays 100% exact.
  - Full atomic backup support in **Backups & Undo** (`shift_next_hour`), persistent scan storage, select-all checkbox, and direct integration into the **Overview Hints** card.
- Unit test for `find_overtracking_hours` (including `Wh` → `kWh` normalization and timing-shift detection).

## v0.2.0-alpha.26 (2026-12-22)

### Changed
- **Consistent `0 = unlimited` across all Settings fields:** Allowed `0` for **Max statistics backups** (`0 = unlimited`) and **Keep statistics backups (days)** (`0 = forever`) in both UI and backend (`prune_backups` already supported `0`).
- Unified Settings terminology to **Statistik-Backups** / **statistics backups** matching the **Backups & Undo** tab.

## v0.2.0-alpha.25 (2026-12-22)

### Added
- **7-day stale scan hint:** If the last **Statistics Cleanup** scan is older than 7 days, an amber note appears beside **Last checked / Zuletzt geprüft**, and the fix confirmation dialog reassures the user that only entries still affected right now will be changed.

## v0.2.0-alpha.24 (2026-12-22)

### Fixed
- **Auto-refresh list after restoring ignored items:** After clicking **Show selected again / Ausgewählte wieder anzeigen**, **Statistics Cleanup** now automatically re-runs the scan and updates **Overview** hints immediately — so restored items reappear right away instead of showing a misleading green *"No problems found"* message.

## v0.2.0-alpha.23 (2026-12-22)

### Changed
- **Ignored items multi-select:** Replaced per-row *Show again* buttons with checkboxes, a select-all header checkbox (with indeterminate state), and a single **Show selected again (X)** / **Ausgewählte wieder anzeigen (X)** button positioned above and outside the scroll box — matching the main **Statistics Cleanup** table.
- Extended `energy_dashboard_toolbox/spike_unignore` to accept a batch `targets` list.

## v0.2.0-alpha.22 (2026-12-22)

### Changed
- **Friendly names everywhere:** Added reusable `_sensorName` / `_sensorCell` helpers in `panel.js` that show your **Energy Dashboard name** (falling back to Home Assistant's `friendly_name`, then the raw ID) across **Overview**, **Statistics Cleanup** (including **Ignored items**), and **Backups & Undo**. The technical `statistic_id` remains available on hover as a tooltip.
- Unified localized timestamp formatting (`_fmtTs`) across **Statistics Cleanup** and **Ignored items**.

## v0.2.0-alpha.21 (2026-12-22)

### Added
- **Ignore / exclude anomalies:** Added **Ignore selected / Ausgewählte ignorieren** in **Statistics Cleanup** (`energy_dashboard_toolbox/spike_ignore` & `spike_unignore`). Ignored entries are persisted under `/config/.storage/energy_dashboard_toolbox/ignored_anomalies.json`, excluded from future scans and the Overview **Hints** counter/mood icon, and can be restored anytime from the collapsible **Ignored items / Ignorierte Einträge** list underneath.

## v0.2.0-alpha.20 (2026-12-22)

### Changed
- **Unified Overview Hints card:** Removed the separate top banner for unlinked base fees. The **Hints / Hinweise** KPI card now counts all open items together (statistics issues + unlinked base fees + health hints) and displays individual clickable links directly underneath that jump straight to **Statistics Cleanup** or **Base Fees**.

## v0.2.0-alpha.19 (2026-12-22)

### Changed
- **Unified expandable box styling:** **Backups & Undo** details now use the same rounded, inset, bordered box style as **Overview**, with fixed aligned columns and localized timestamps (`22.12.2026, 08:00`).
- **Minimalist line-art mood icon on Hints KPI card:** Green smile (`0`), orange straight mouth (`1–10`), red frown (`11+`).

## v0.2.0-alpha.18 (2026-12-22)

### Fixed
- **Auto-refresh Base Fee preview on save:** After editing and saving a base fee, any visible preview box automatically recalculates (dry-run) with the updated values.

### Changed
- Renamed **Aktuellen Stand merken** → **Aktuellen Stand sichern** (and *Stand gemerkt* → *Stand gesichert*) in **Backups & Undo**.

## v0.2.0-alpha.17 (2026-12-22)

### Changed
- Clarified recurring Base Fee booking mode label (*Am Anfang jedes Zyklus buchen (z. B. jeden 1. des Monats)* / *Book at the start of each cycle (e.g. every 1st of the month)*) and tip text.

## v0.2.0-alpha.16 (2026-12-22)

### Changed
- **Smart Base Fee preview formatting:** Shows the date range plus the unit matching your selected mode (**months / days / years** for lump-sum bookings, **hours** for hourly pro-rata bookings), uses localized money formatting (`214,80 EUR`), and only displays the difference if previous values existed.
- Fixed hint copy (*above* / *oben* instead of *below* / *unten* when pointing to the sensor IDs).

## v0.2.0-alpha.15 (2026-12-22)

### Changed
- Made the Base Fees **booking mode / Verteilung** dropdown clearer for everyday users (*Auf einmal am Anfang buchen (z. B. 1. des Monats)* / *All at once at the start (e.g. 1st of month)*) and added a concise helper tip directly underneath.

## v0.2.0-alpha.14 (2026-12-22)

### Added
- **In-panel Base Fee linkage guidance:** Unlinked base fees now show a clear hint box inside **Base Fees** (with both sensor names, short instructions, and a direct **Open Energy Dashboard settings** button to `/config/energy`) — without spamming notifications while saving.
- **Overview start-page banner:** Shows unlinked base fees right at the top of **Overview** with quick buttons to **Go to Base Fees** and **Open Energy Dashboard settings**.
- **Startup reminder notification:** Checks all configured base fees once after Home Assistant starts and shows a persistent notification (EN/DE) only if any base fee is still not linked in the Energy Dashboard.

## v0.2.0-alpha.13 (2026-12-22)

### Fixed
- **Critical Base Fees fix:** Renamed the WebSocket field `"id"` to `"fee_id"` in `base_fee_save`, `base_fee_delete`, and `base_fee_backfill` so it no longer collides with Home Assistant's reserved WebSocket message sequence `"id"` (`expected str at 'id'. Got 215`).

## v0.2.0-alpha.12 (2026-12-21)

### Fixed
- Fixed double punctuation (`Wie korrigieren?:` → `Korrektur:`) in the **Statistics Cleanup** toolbar.
- Replaced English em-dash with German en-dash in `Historische Kosten – Demnächst`.

## v0.2.0-alpha.11 (2026-12-21)

### Changed
- Moved **Check again / Erneut prüfen** out of the far-right corner and placed it directly in the left-aligned action toolbar right beside the summary and fix controls.

## v0.2.0-alpha.10 (2026-12-21)

### Added
- Select-all / deselect-all checkbox in the **Statistics Cleanup** table header (with indeterminate state when partially selected).

## v0.2.0-alpha.9 (2026-12-21)

### Added
- **Overview Hints linked to last scan:** The **Hints / Hinweise** KPI card now includes all open anomalies from the persisted scan (`energy_dashboard_toolbox/overview` returns `last_scan_summary`).
- Clicking the **Hints** card or any amber anomaly badge on a category or sensor jumps straight to **Statistics Cleanup** to review and fix them.

## v0.2.0-alpha.8 (2026-12-21)

### Changed
- Added `"single_config_entry": true` to `manifest.json` and removed the empty `OptionsFlow` so the integration page no longer shows a redundant **Add service** button or empty gear dialog.
- Made `brand/icon.png` (256×256) and `brand/icon@2x.png` (512×512) transparent around the rounded-square badge.

## v0.2.0-alpha.7 (2026-12-21)

### Changed
- **Plain-language UI overhaul (EN & DE):** Replaced technical jargon across the entire panel with everyday, easy-to-understand wording (*Meter reading* / *Zählerstand*, *Total* / *Gesamtverbrauch*, *Change* / *Sprung*, *Saved state* / *Zwischenstand*, *Undone* / *Rückgängig gemacht*, *Dropped backwards* / *Rückwärtssprung*, *Brief drop to 0* / *Kurz auf 0 gefallen*, *Unusually high value* / *Ungewöhnlich hoher Wert*, *Spread evenly across hours* / *Gleichmäßig auf jede Stunde verteilt*, *Check range* / *Prüfzeitraum*, etc.).

## v0.2.0-alpha.6 (2026-12-21)

### Added
- **Persistent last scan:** The most recent Statistics Cleanup scan result (including exact `scanned_at` timestamp and each anomaly's occurrence time) is now saved atomically to `/config/.storage/energy_dashboard_toolbox/last_scan.json` and restored automatically across page reloads and Home Assistant restarts.
- Displays **Last scanned / Zuletzt untersucht** timestamp right in the summary line of **Statistics Cleanup**.
- Automatically removes repaired items from the persisted scan list after applying fixes.

## v0.2.0-alpha.5 (2026-12-21)

### Changed
- Replaced the English term *Spikes* in the German UI with **plötzliche Sprünge** / **Sprung**.

## v0.2.0-alpha.4 (2026-12-21)

### Changed
- **Statistics Cleanup** now uses a clean 2-step flow: starts with a clear read-only scan screen (**Scan statistics** / **Statistiken untersuchen**), and only shows repair strategy, `state` smoothing, and fix actions after anomalies are actually found.
- Localized anomaly type badges (*Negative jump* / *Negativer Sprung*, *Zero drop* / *0-Einbruch*, *Threshold exceeded* / *Limit überschritten*, *Outlier* / *Ausreißer*).

## v0.2.0-alpha.3 (2026-12-21)

### Changed
- **Base Fees form:** Default **Valid from** date is now the 1st of the current month (instead of January 1st).
- Added visible column headers (**Valid from**, **Valid until**, **Amount**, **Cycle**) above period rows and a clear hint that leaving **Valid until** empty means ongoing validity.

## v0.2.0-alpha.2 (2026-12-21)

### Changed
- Renamed **Energiedashboard-Prüfung** to **Energiedashboard-Übersicht**.
- Polished the collapsible Overview table layout: fixed aligned columns across categories and subtables, inset rounded detail boxes, hidden Cost Tracking column for individual devices, alphabetical device sorting, and subtler styling for unconfigured categories.

## v0.2.0-alpha.1 (2026-12-21)

### Added
- **Full Base Fees tool directly in the sidebar panel:**
  - Create, edit, and delete base fee entries for **electricity** (`kWh`), **gas** (`m³`), and **water** (`m³`).
  - Dynamic multi-period tariff editor (**daily**, **monthly**, **yearly**; **pro-rata hourly** or **lump sum**) with overlap validation.
  - Automatic virtual `0.0` energy/gas/water sensor and cumulative monetary cost sensor (`sensor.py`, hourly update at `:00:05`, restart-safe via `RestoreSensor`).
  - Live Energy Dashboard linkage badge (`Linked` / `Not yet linked`).
  - Dry-run preview and retroactive backfill write with gap protection, live sensor sync, and automatic entry in **Backups & Undo**.
  - Transparent info banner noting Home Assistant's upcoming native fixed costs (starting January) and when this tool adds extra value.

## v0.1.0-alpha.14 (2026-12-21)

### Added
- **Overview** now lists all Energy Dashboard categories (**Grid consumption**, **Return to grid**, **Solar**, **Battery**, **Gas**, **Water**, **Individual devices (electricity)**, **Individual devices (water)**) as clean collapsible rows with `▸` / `▾` disclosure triangles showing each sensor's unit, cost tracking, and status.
- Included individual electricity and water devices in `core/energy_sources.py` and `core/health.py` (without false missing-cost hints).

## v0.1.0-alpha.13 (2026-12-21)

### Changed
- Full German & English UI copy review and cleanup:
  - Replaced technical jargon (*Atomic Backups*, *DST*, *Health-Hinweise*) with clear user-facing labels (*Statistics Backups* / *Statistik-Sicherungen*, *sommer-/winterzeit*, *Hints* / *Hinweise*).
  - Localized raw internal values (`grid_from` → *Strombezug* / *Grid consumption*, `ok` → *OK*, repair strategy dropdown labels, backup module/action labels, and Statistics Cleanup table headers).
  - Removed unused legacy string keys (`kpiModules`, `enabledModules`).

## v0.1.0-alpha.12 (2026-12-21)

### Changed
- Removed redundant **Enabled modules** toggles from Settings, backend options, and the Overview KPI card — all tools in the toolbox are always available.
- Fixed Settings form input sizing (`box-sizing: border-box`) so fields align cleanly inside the card.

## v0.1.0-alpha.11 (2026-12-21)

### Added
- Expandable disclosure triangle (`▸` / `▾`) at the start of each row in **Statistics Backups & Undo** to inspect all stored sensors (`statistic_id`, timestamp, state / old → new, cumulative `sum`, and adjustment) on demand via `energy_dashboard_toolbox/backup_details`.

## v0.1.0-alpha.10 (2026-12-21)

### Fixed
- Read Home Assistant backup size from `agents[*].size` (HA 2025.1+ backup API schema) so the **Size / Größe** column displays exact `GB` / `MB` / `KB` values instead of `—`.

## v0.1.0-alpha.9 (2026-12-21)

### Added
- **Existing Home Assistant Backups** list directly in the **Backups & Undo** tab (via Home Assistant's `backup/info` API), clearly marking each entry as **Energy Toolbox** or **Home Assistant** alongside date and size.

## v0.1.0-alpha.8 (2026-12-21)

### Changed
- Clarified the **Backups & Undo** tab (`Statistics Backups & Undo`) with an honest note explaining that undo snapshots do not replace a full Home Assistant backup.
- Renamed the manual snapshot button to **Save current snapshot** / **Aktuellen Stand sichern**.

### Added
- Added **Open Home Assistant backups** / **Home-Assistant-Backup öffnen** button linking directly to `/config/backup`.

## v0.1.0-alpha.7 (2026-12-21)

### Fixed
- Improved empty-state backup copy in German and English for clarity and grammar.

## v0.1.0-alpha.6 (2026-12-21)

### Added
- **Create backup now** button directly in the **Backups & Undo** tab (`energy_dashboard_toolbox/backup_create`) — creates an immediate atomic JSON snapshot of the latest state and cumulative `sum` for all Energy Dashboard statistics.
- **Delete backup** button (`energy_dashboard_toolbox/backup_delete`) and localized creation timestamps in the backup table.
- Visual `Snapshot` badge to distinguish manual snapshots from undoable adjustment backups.

## v0.1.0-alpha.5 (2026-12-21)

### Added
- Custom success message (`create_entry.default`) pointing users directly to the **Energy Toolbox** sidebar panel after setup (EN & DE).

## v0.1.0-alpha.4 (2026-12-21)

### Changed
- **Instant setup:** Adding **Energy Dashboard Toolbox** now creates the integration entry immediately with no empty confirmation dialog in between.

## v0.1.0-alpha.3 (2026-12-21)

### Changed
- **One-click setup:** Removed module checkboxes, lookback limit, and strategy selection from the initial setup dialog — all tools are active automatically and all settings live inside the **Energy Toolbox** sidebar panel.
- **Full-history scan by default:** Changed default `lookback_days` from `90` to `0` (`0` = scan entire available Energy Dashboard history).

## v0.1.0-alpha.2 (2026-12-21)

### Changed
- Fully standalone **Energy Dashboard Toolbox** identity across docs, UI, and config flow.
- Unified tool naming in English & German (*Overview*, *Statistics Cleanup*, *Historic Costs*, *Base Fees*, *Backups & Undo*, *Settings*).

### Added
- Brand assets (`icon.png` 256×256 and `icon@2x.png` 512×512) and GitHub repository topics.
- GitHub Downloads badge in `README.md`.
- All CI checks passing (`Hassfest`, `HACS / Marketplace`, `ruff`, `pytest`).

## v0.1.0-alpha.1 (2026-12-21)

Initial alpha release of **Energy Dashboard Toolbox** — an extensible all-in-one toolkit for the Home Assistant Energy Dashboard.

### Added
- Built-in **Energy Toolbox** sidebar panel with Light/Dark theme support and automatic English & German UI.
- Shared core layer (`backup.py`, `energy_sources.py`, `recorder_io.py`, `health.py`, `models.py`).
- Live admin-only WebSocket API (`overview`, `spike_scan`, `spike_fix`, `backups_list`, `backup_undo`, `settings_update`).
- Overview & Energy Dashboard Health Check view.
- Statistics Cleanup tool with live scan, strategy selection, checkbox filtering, atomic backups, and optional `state` smoothing.
- Unified Backup & Undo history view.
- In-panel Settings to toggle tools and configure backup retention.
- Core calculation engines for Historic Costs (HT/NT date-range periods) and Base Fees (DST- and leap-year-aware daily/monthly/yearly periods).
- Unit tests and GitHub Actions (`validate.yml` + `release.yml`).
