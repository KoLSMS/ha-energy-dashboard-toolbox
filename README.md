<p align="center">
  <img src="custom_components/energy_dashboard_toolbox/brand/icon.png" alt="Energy Dashboard Toolbox" width="128" />
</p>

<h1 align="center">Energy Dashboard Toolbox for Home Assistant</h1>

<p align="center">
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5.svg" alt="Home Assistant" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/actions/workflows/validate.yml"><img src="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/actions/workflows/validate.yml/badge.svg" alt="Validate" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/releases"><img src="https://img.shields.io/github/v/release/KoLSMS/ha-energy-dashboard-toolbox?include_prereleases" alt="Release" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/releases"><img src="https://img.shields.io/github/downloads/KoLSMS/ha-energy-dashboard-toolbox/total.svg" alt="Downloads" /></a>
  <a href="https://ko-fi.com/kolsms"><img src="https://img.shields.io/badge/Buy%20me%20a%20coffee-Ko--fi-FF5E5B.svg?logo=ko-fi&logoColor=white" alt="Buy me a coffee" /></a>
</p>

<p align="center">
  An extensible all-in-one toolkit for the Home Assistant <strong>Energy Dashboard</strong> with its own built-in <strong>sidebar panel</strong>.
</p>

> [!NOTE]
> **Inspiration & Special Thanks:**  
> Just like my earlier focused integrations — [Energy Cost Backfill & Fix](https://github.com/KoLSMS/ha-energy-cost-backfill), [Energy Base Fee](https://github.com/KoLSMS/ha-energy-base-fee), and [Energy Spike & Anomaly Cleaner](https://github.com/KoLSMS/ha-energy-spike-cleaner) — this project was inspired by [simon42](https://www.youtube.com/@simon42). Watching his Home Assistant videos over the years sparked the motivation to build clean, UI-based tools for the Energy Dashboard, and **Energy Dashboard Toolbox** takes that idea a step further as an extensible all-in-one solution with its own sidebar panel. Thank you for all the incredible Home Assistant content!

> [!WARNING]
> **Alpha Release (`v0.1.0-alpha.10`)**  
> This is an early public alpha of **Energy Dashboard Toolbox**.  
> Always create a Home Assistant backup before modifying recorder statistics.

## Built-in Tools

- **Overview & Health Check** — live KPI summary, configured Energy Dashboard sources, cost-tracking status, and unit checks (`Wh` / `L`).
- **Statistics Cleanup** — detect, select, preview, and safely repair spikes, zero-drops, negative jumps, and outliers in Long-Term Statistics (with optional `state` smoothing).
- **Historic Costs** — foundation for recalculating and backfilling historic energy costs, including date-range tariff history and HT/NT off-peak windows.
- **Base Fees** — DST- and leap-year-aware engine for fixed daily, monthly, or yearly base fees (pro-rata or lump sum) across electricity, gas, and water.
- **Backups & Undo** — unified atomic JSON backup history across all write operations with 1-click Undo.
- **Settings** — enable or disable individual tools and configure backup retention directly from the panel.

## Interface

- Built-in **Energy Toolbox** sidebar panel (zero build step, fast load).
- Native Home Assistant theme support (Light & Dark mode).
- Automatic **English & German** UI based on your Home Assistant language.

## Planned Additions

- Interactive **Historic Costs** period editor and monthly breakdown chart directly in the panel.
- Interactive **Base Fees** manager with live Energy Dashboard linkage checks.
- Additional Energy Dashboard utilities such as meter replacement assistance, CSV import, bill reconciliation, and tariff simulation.

## Installation (HACS / Marketplace Custom Repository)

[![Open your Home Assistant instance and open a repository in the Marketplace.](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=KoLSMS&repository=ha-energy-dashboard-toolbox&category=integration)

1. Click the button above (or open *Settings → Marketplace / HACS → Custom repositories* and add `https://github.com/KoLSMS/ha-energy-dashboard-toolbox` as **Integration**).
2. Install **Energy Dashboard Toolbox** (enable pre-releases to see alpha builds).
3. Restart Home Assistant.
4. Add the integration using the button below (or via *Settings → Devices & services → Add integration → Energy Dashboard Toolbox*):

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=energy_dashboard_toolbox)

5. Open **Energy Toolbox** in your sidebar.

## Support

If this integration helps you manage your Energy Dashboard and you'd like to buy me a coffee:

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/kolsms)

## License

[MIT](LICENSE)
