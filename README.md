<p align="center">
  <img src="custom_components/energy_dashboard_toolbox/brand/icon.png" alt="Energy Dashboard Toolbox" width="128" />
</p>

<h1 align="center">Energy Dashboard Toolbox for Home Assistant</h1>

<p align="center">
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5.svg" alt="Home Assistant" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/actions/workflows/validate.yml"><img src="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/actions/workflows/validate.yml/badge.svg" alt="Validate" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/releases"><img src="https://img.shields.io/github/downloads/KoLSMS/ha-energy-dashboard-toolbox/total.svg" alt="Downloads" /></a>
  <a href="https://ko-fi.com/kolsms"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-Ko--fi-FF5E5B.svg?logo=ko-fi&logoColor=white" alt="Buy me a coffee" /></a>
</p>

<p align="center">
  An extensible all-in-one toolkit for the Home Assistant <strong>Energy Dashboard</strong> — Statistics, Repairs, Costs &amp; Tariffs — with its own built-in <strong>sidebar panel</strong>.
</p>

> [!NOTE]
> **Inspiration & Special Thanks:**  
> Just like my earlier focused integrations — [Energy Cost Backfill & Fix](https://github.com/KoLSMS/ha-energy-cost-backfill), [Energy Base Fee](https://github.com/KoLSMS/ha-energy-base-fee), and [Energy Spike & Anomaly Cleaner](https://github.com/KoLSMS/ha-energy-spike-cleaner) — this project was inspired by [simon42](https://www.youtube.com/@simon42). Watching his Home Assistant videos over the years sparked the motivation to build clean, UI-based tools for the Energy Dashboard, and **Energy Dashboard Toolbox** takes that idea a step further as an extensible all-in-one solution with its own sidebar panel. Thank you for all the incredible Home Assistant content!

> [!TIP]
> **Stable Release (`v1.5.3`)**  
> All core tools are stable and tested across different Home Assistant setups.  
> Always create a Home Assistant backup before modifying recorder statistics.

## Built-in Tools

- **Overview** — live KPI cards (monitored sensors, statistics backups, unified **Hints** card with mood icon and direct links — incl. **contract expiry reminders** when a current tariff ends within 90 days and a **Silent Sensor & Price Watchdog** for unavailable/stale sensors or broken price sensors — plus a **Power cost (this month)** card with clickable prepayment balance & **`Compare tariffs →`** link), a welcoming **empty-state card** when no Energy Dashboard sources exist yet, an optional **Getting Started** checklist (`X / 4`, auto-checked & cross-device dismissible), plus collapsible categories for every Energy Dashboard source and individual device using your friendly names — with separate **Sensors** and **Affected** columns across all categories and the over-tracking balance row.
- **Statistics Cleanup** — clean 2-step read-only check across your full history, persistent last check with configurable stale-check hint, **Type** filter dropdown, multi-select checkboxes (incl. select-all), persistent **Ignore / Show again** workflow, immediate table refresh after fixing, and safe fixes with automatic backups.
- **Fix Over-tracking** — detects hours where total individual device consumption exceeds your main grid meter (grey negative bar in the Energy Dashboard), separates external `0-consumption` base fee sensors automatically, filters by timing offsets vs. possible duplicate plugs, and balances the difference cleanly with the next hour so **no kWh is lost**.
- **Meter Replacement** — seamlessly copies the full history of an old or broken meter/plug (even if unavailable) into its replacement sensor, converts compatible units automatically (`Wh ↔ kWh ↔ MWh`, `L ↔ m³`), handles gaps & overlaps (with confirmation guard for > 24 h overlap), disambiguates generic sensor names, shows localized inline errors with a **`⇄` Swap sensors** button right between the dropdowns, shifts the new series with zero jump, creates an automatic backup (1-click Undo), and reminds you to swap the sensor in the Energy Dashboard.
- **Meter Reading** — compares a real reading from your physical electricity, gas, or water meter (date & hour) directly against Home Assistant (`state` with automatic fallback to `sum`, or explicit `sum`), previews the exact difference in 3 KPI cards, and books the adjustment either at one date or spread evenly across a period — strictly modifying long-term statistics (`sum`) with an automatic backup and 1-click Undo.
- **Gap Smooth / Factor Scale / Time Shift (Repair)** — three dedicated utilities directly in the Repair menu: **Gap Smooth** (detects missing-hour gaps followed by catch-up bars and distributes them evenly without losing kWh), **Factor Scale** (fixes `Wh↔kWh` / `×10` / `÷1000` errors with preview & 1-click Undo), and **Time Shift (`±1 h`)** (losslessly shifts hourly deltas to fix cloud/DST offsets with 1-click Undo).
- **Historic Costs** — guided 3-step wizard (matching `energy_cost_backfill`) to backfill missing costs or fix past unit prices (`EUR/kWh` / `EUR/m³`, clearly separated from base fees) for **grid consumption, return to grid, gas, and water** — with automatic start/cutoff detection, live uncovered-gap hints, optional HT/NT day/night tariffs, expandable monthly breakdown with multi-select checkboxes, **bill check** (incl. matching base fee), 1-click date-period copy from Base Fees, and automatic backups.
- **Cost Analysis** — read-only overview backed directly by your **Energy Dashboard** costs (using net deltas so resets/corrections match Home Assistant exactly), showing **total electricity cost (incl. base fee, incl. external Energy Base Fee sensors)** at the top and a ranked **per-device** or **per-area** breakdown (via Home Assistant's Area Registry) below — with prominent `untracked` sub-lines, automatic fallback from Historic Costs profiles → Energy Dashboard unit price → average recorded price, period filter, **selectable comparison period** (`30 days` / `90 days` / `180 days` / `1 year`), **Filter & Sort dropdowns** (incl. `Trend %`), automatic **self-comparison trend badges** with directional arrows (`↗` / `→` / `↘`) and **yearly projections**, behavior-based **Always-on / Night standby** detection (both per device and summarized per area, no manual device labels required), a live **Insights & Saving Tips** box positioned right above the table, inline cost bars, untracked consumption row, **Excel-friendly CSV export** (Devices or Areas), and expandable monthly details.
- **Tariff Simulator** — read-only comparison of flat or **day/night (HT/NT)** tariffs against your actual hourly Home Assistant history (electricity, gas, water). Mark your **current tariff** as a fair comparison baseline (with optional **contract term**, **one-time bonus**, and **valid from / valid until** dates), save/edit/delete **multiple offers**, compare **effective monthly cost (`Eff. / mo`)** sorted **cheapest first** with `Current` and `Best` badges, and inspect KPI cards plus an expandable **Monthly comparison**.
- **Bill Check** — renamed to **Prepayments & Bills** (`Abschlag & Rechnung`): read-only prepayment prognosis (automatically switching to **seasonal prior-year weighting** when ≥ 6 months of prior-year history exist) and optional invoice reconciliation for **electricity (`kWh`), gas (`m³`), and water (`m³`)** with multiple saved billing periods (**Add / Edit / Delete**), plain-language mismatch hints, and non-binding estimate notes.
- **Printable Energy Report (PDF)** — one-click clean A4 light-mode report (**Overview** & **Cost Analysis**, opening immediately for the selected period) covering **electricity, gas, and water together** with **YoY comparison** (guarded at ≥ 90 % prior-year day coverage), electricity breakdown, **Top 10 devices & Top 5 areas** with trend arrows, **contracts & prepayments**, and **data quality summary** — print or save straight to PDF.
- **Payback & Amortization** *(own top-level sidebar item)* — **Device Replacement calculator** (auto-fills real yearly kWh & unit price, quick `−30 % / −50 % / −70 %` buttons, saved scenarios, payback duration & 5/10-year net balance) plus **PV & Battery payback** (automatically active once solar/battery is configured: self-consumption, autarky, battery efficiency & losses, and remaining payback time).
- **Base Fees** — full in-panel manager for fixed daily, monthly, or yearly base fees (electricity, gas, water), hourly even distribution or recurring cycle-start booking, dynamic virtual sensors, 1-click date-period copy from Historic Costs, smart dry-run preview, auto-refresh on save, and linkage reminders (incl. notice when an external base fee is already configured). *(Includes a note on Home Assistant's upcoming built-in fixed costs.)*
- **Backups & Undo** — unified statistics backup history with expandable details, manual state snapshots, 1-click Undo, and a live list of existing Home Assistant backups (with exact sizes).
- **Settings** — 5 structured sections: check range & stale-check warning, individual cleanup checks & excluded sensors, over-tracking threshold (`0 = all`), startup reminder, statistics backup retention (`0 = unlimited`) with live storage usage, optional sensor ID display, and one-click restore defaults.

## Interface

- Built-in **Energy Toolbox** sidebar panel with **collapsible left sidebar navigation** (collapsed by default except groups with open issues, **cross-device synced** via Home Assistant options together with expanded **Overview** categories) and a **grouped mobile dropdown** (`≤ 820 px`) with live badges.
- Native-style **mobile header** with Home Assistant menu button (`☰`) so you can always open the sidebar on phones and in the companion app.
- One-time **What's New** splash dialog after major updates — **cross-device synced** via Home Assistant options (no accidental backdrop dismiss), also accessible anytime under **System** with a blue unread dot until viewed.
- **Feedback & Bugs** dialog under **System** with direct links to prefilled GitHub issue templates (`integration_version`, `ha_version`, active `area`) and community forums.
- Native Home Assistant theme support (Light & Dark mode).
- Responsive layout for desktop, tablet, and mobile.
- Automatic **English & German** UI based on your Home Assistant language.

## Planned Additions

- Alignment with Home Assistant's upcoming built-in fixed costs (so retroactive months & even hourly distribution complement native features cleanly without double-counting).
- Additional Energy Dashboard utilities such as CSV import and dynamic tariff simulation.

## Installation (HACS / Marketplace Custom Repository)

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=KoLSMS&repository=ha-energy-dashboard-toolbox&category=integration)

1. Click the button above (or open *Settings → Marketplace / HACS → Custom repositories* and add `https://github.com/KoLSMS/ha-energy-dashboard-toolbox` as **Integration**).
2. Install **Energy Dashboard Toolbox**.
3. Restart Home Assistant.
4. Add the integration using the button below (or via *Settings → Devices & services → Add integration → Energy Dashboard Toolbox*):

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=energy_dashboard_toolbox)

5. Open **Energy Toolbox** in your sidebar.

## Screenshots

> **Note:** Screenshots show the UI as of **`v0.6.0-alpha.1`** — minor wording or layout details may evolve in newer releases.

### Overview
![Overview](docs/screenshots/overview.jpg)

### Statistics Cleanup
![Statistics Cleanup](docs/screenshots/statistics_cleanup.jpg)

### Fix Over-tracking
![Fix Over-tracking](docs/screenshots/fix_overtracking.jpg)

### Cost Analysis
![Cost Analysis](docs/screenshots/cost_analysis.jpg)

### Historic Costs
![Historic Costs](docs/screenshots/historic_costs.jpg)

## Support

If this integration helps you manage your Energy Dashboard and you'd like to buy me a coffee:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/kolsms)

## License

[MIT](LICENSE)
