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
> **Stable Release (`v1.6.0` — Home Assistant `2025.1` to `2027.1+`)**  
> All core tools are stable, verified with real Home Assistant Recorder SQLite tests across **HA `2026.12.4`** and **HA `2027.1.0b0`**, and fully support the new **HA 2027.1** Energy Dashboard schema v2 (including directional battery stats, flat grid export prices, and native `fixed_costs`) while staying backward-compatible down to **HA `2025.1`**.  
> Always create a Home Assistant backup before modifying recorder statistics.

## Built-in Tools

The panel organizes all tools into the same clear groups you see in the sidebar:

### Overview & Reports

- **Overview** — Live KPI cards (monitored sensors, statistics backups, unified **Hints** card with direct jump links — incl. smooth scroll & highlight to the watchdog card — and **Power cost this month** with clickable prepayment balance and **`Compare tariffs →`** link). Includes **contract expiry reminders** (within 90 days), a **Silent Sensor & Price Watchdog** (showing durations > 24 h in readable **days & hours**), a friendly **empty-state card** when no Energy Dashboard sources are configured yet, an optional **Getting Started** checklist (`X / 4`, auto-checked & cross-device dismissible), and collapsible categories showing separate **Sensors** and **Affected** columns.
- **Printable Energy Report (PDF)** — One-click color-coded A4 light-mode energy report (from **Overview** & **Cost Analysis**, directly using the active period) covering **electricity, gas, and water** together, with **YoY comparison** (guarded at ≥ 90 % prior-year coverage, colored `↗` / `→` / `↘` trend indicators preserved via `print-color-adjust: exact`), colored KPI accents, electricity breakdown, **Top 10 devices & Top 5 areas** with trend arrows, **contracts & prepayments**, **data quality summary**, and a **centered popup-blocked dialog** when the browser falls back to HTML download.

### Repair

- **Statistics Cleanup** — 2-step read-only scan across your full history with persistent last check, configurable stale-check warning, **Type** filter, multi-select checkboxes, localized decimal formatting, persistent **Ignore / Show again** workflow, and safe fixes with automatic backups.
- **Fix Over-tracking** — Finds hours where combined individual devices exceed your grid meter (grey negative bar in the Energy Dashboard), separates external `0-consumption` base fee sensors automatically, filters timing offsets vs. possible duplicate plugs, and balances the difference cleanly with the next hour so **no kWh is lost**.
- **Meter Replacement** — Copies the full history of an old or broken sensor (even if unavailable) into its replacement, converts compatible units automatically (`Wh ↔ kWh ↔ MWh`, `L ↔ m³`), handles gaps & overlaps (with confirmation guard for > 24 h), includes a **`⇄` Swap sensors** button, shifts the new series with zero jump, and creates an automatic Undo backup.
- **Meter Reading** — Compares a physical electricity, gas, or water meter reading (date & hour) directly against Home Assistant (`state` with automatic fallback to `sum`, or explicit `sum`), previews the difference in 3 KPI cards, and books the adjustment at one date or spread evenly across a period — strictly in long-term statistics (`sum`) with an automatic Undo backup.
- **Gap Smooth** — Finds missing-hour gaps followed by accumulated readings and distributes consumption evenly across the gap without losing kWh.
- **Factor Scale** — Fixes unit or decimal mistakes (e.g., `divide by 1,000`, `multiply by 1,000`) for a chosen range with inline preview, large-change warning, mandatory confirmation checkbox, and 1-click Undo.
- **Time Shift (`±1 h` / `±2 h`)** — Losslessly shifts hourly deltas to fix cloud or DST offsets with preview (`checked` / `would shift`), confirmation checkbox, and 1-click Undo.

### Costs & Tariffs

- **Cost Analysis** — Read-only view backed directly by your Energy Dashboard costs (net deltas matching Home Assistant exactly). Shows total electricity cost (incl. base fee & external Energy Base Fee sensors) plus a ranked **per-device** or **per-area** breakdown with **Filter & Sort**, selectable comparison period (`30 d` / `90 d` / `180 d` / `1 yr`), **trend arrows** (`↗` / `→` / `↘`), yearly projections, automatic **Always-on / Night standby** detection, live **Insights & Saving Tips**, untracked consumption row, **Excel-friendly CSV export**, and expandable monthly details.
- **Prepayments & Bills** — Read-only prepayment forecast (automatically switching to **seasonal prior-year weighting** once ≥ 6 months of prior-year data exist) and optional invoice reconciliation for **electricity (`kWh`), gas (`m³`), and water (`m³`)** with multiple saved billing periods (**Add / Edit / Delete**) and plain-language mismatch hints.
- **Tariff Simulator** — Read-only comparison of flat or **Time-of-Use (peak / off-peak)** tariffs against your actual hourly history. Mark your **current tariff** as a baseline (with optional **contract term**, **one-time bonus**, and **validity dates**), save/edit/delete **multiple offers**, compare **effective monthly cost (`Eff. / mo`)** sorted cheapest first with `Current` / `Best` badges, and inspect an expandable **Monthly comparison**. *(Always verify billing against your calibrated utility meter reading.)*
- **Historic Costs** — Guided 3-step wizard to backfill missing costs or fix past unit prices (`EUR/kWh` / `EUR/m³`, separate from base fees) for **grid consumption, return to grid, gas, and water** — with automatic start/cutoff detection, live gap hints, optional Time-of-Use (peak / off-peak) tariffs, expandable monthly breakdown, 1-click date-period copy from Base Fees, and automatic backups.
- **Base Fees** — In-panel manager for fixed daily, monthly, or yearly base fees (electricity, gas, water), hourly even distribution or recurring cycle-start booking, dynamic virtual sensors, 1-click date-period copy from Historic Costs, dry-run preview, and linkage reminders (incl. external Energy Base Fee detection and **HA 2027.1 native `fixed_costs`** integration via real Recorder statistics with hybrid fallback &amp; double-counting warnings).
- **Payback & Amortization** — **Device Replacement calculator** (auto-fills real yearly kWh & unit price, quick `−30 % / −50 % / −70 %` buttons, saved scenarios, payback time & 5/10-year net balance) plus **PV & Battery payback** (auto-activated when solar/battery is configured: shows actual recorded **data range**, self-consumption, autarky, battery efficiency & losses, and remaining payback time).

### System

- **Backups & Undo** — Unified statistics backup history with write-ahead status lifecycle (`pending` → `applied` / `failed` → `reverted`), SQLite readback verification, strict conflict detection (including `NULL` transitions and missing rows), `statistics_short_term` sum-only shifts that preserve `state`, safe partial-failure recovery (`sum` and `state` tracked independently), manual snapshots, 1-click Undo, and a live list of existing Home Assistant backups (with exact sizes).
- **Settings** — Structured sections for check range & stale-check warning, individual cleanup checks & excluded sensors, over-tracking threshold (`0 = all`), **Silent sensor alert (`hours, 0 = off`)**, startup reminder, backup retention (`0 = unlimited`) with live storage usage, optional technical sensor ID display, **Show “Getting Started” checklist on Overview** toggle, and one-click restore defaults.
- **What's New & Feedback** — Non-blocking release highlights (suppressed on fresh installs so **Getting Started** stays front and center) with a blue unread dot until opened, plus a **Feedback & Bugs** dialog linking directly to prefilled GitHub issue templates and community forums.

## Interface

- Built-in **Energy Toolbox** sidebar panel with the custom **toolbox vector icon** in both desktop and mobile headers and **collapsible left sidebar groups** (collapsed by default except groups with open issues, **cross-device synced** via Home Assistant options together with expanded **Overview** categories).
- **Grouped mobile dropdown** (`≤ 820 px`) with live badges, non-wrapping hint arrows, and a native-style **mobile header** (`☰`) so you can always open the Home Assistant sidebar on phones and in the companion app.
- Native Home Assistant theme support (Light & Dark mode) and responsive layout for desktop, tablet, and mobile.
- Automatic **English & German** UI based on your Home Assistant language.

## Planned Additions

- Heat / district heating (`resource: "heat"`) support once validated on live Home Assistant 2027.1 setups.
- Optional future utilities such as CSV import, dynamic tariff simulation (e.g., Tibber / aWATTar / EPEX), and orphaned recorder statistics cleanup.

## Installation (HACS / Marketplace Custom Repository)

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=KoLSMS&repository=ha-energy-dashboard-toolbox&category=integration)

1. Click the button above (or open *Settings → Marketplace / HACS → Custom repositories* and add `https://github.com/KoLSMS/ha-energy-dashboard-toolbox` as **Integration**).
2. Install **Energy Dashboard Toolbox**.
3. Restart Home Assistant.
4. Add the integration using the button below (or via *Settings → Devices & services → Add integration → Energy Dashboard Toolbox*):

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=energy_dashboard_toolbox)

5. Open **Energy Toolbox** in your sidebar.

## Video Walkthrough (German)

<p align="center">
  <a href="https://youtu.be/3_0YYlNZH7E">
    <img src="docs/screenshots/video_thumbnail.jpg" alt="Watch the Energy Dashboard Toolbox walkthrough on YouTube" width="720" />
  </a>
</p>

<p align="center">
  <em>Quick 2-minute tour covering Overview, Repair tools, Cost Analysis, Tariff Simulator, Payback &amp; PDF Report (German voiceover — the UI switches automatically between English and German).</em>
</p>

## Screenshots

> **Note:** Screenshots show the **German UI** as of **`v1.5.3`** (updates in `v1.5.4–v1.6.0` include the new header logo, color-coded PDF report, days & hours in the watchdog, non-wrapping mobile hint arrows, localized decimals, HA 2027.1 native `fixed_costs` labels & overlap warnings, and the hardened Backup & Undo flow). The UI switches automatically between English and German based on your Home Assistant language.

### Overview
![Overview](docs/screenshots/overview.jpg)

### Cost Analysis
![Cost Analysis](docs/screenshots/cost_analysis.jpg)

### Printable Energy Report (PDF)
![Printable Energy Report](docs/screenshots/energy_report_pdf.jpg)

### Tariff Simulator
![Tariff Simulator](docs/screenshots/tariff_sim.jpg)

### Payback & Amortization
![Payback & Amortization](docs/screenshots/payback.jpg)

### Prepayments & Bills
![Prepayments & Bills](docs/screenshots/bill_check.jpg)

### Statistics Cleanup
![Statistics Cleanup](docs/screenshots/statistics_cleanup.jpg)

### Mobile View
<p align="center">
  <img src="docs/screenshots/mobile_view.jpg" alt="Mobile View" width="360" />
</p>

## Support

If this integration helps you manage your Energy Dashboard and you'd like to buy me a coffee:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/kolsms)

## License

[MIT](LICENSE)
