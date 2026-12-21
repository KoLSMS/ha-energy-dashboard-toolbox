<h1 align="center">Energy Dashboard Toolbox for Home Assistant</h1>

<p align="center">
  <a href="https://www.home-assistant.io/"><img src="https://img.shields.io/badge/Home%20Assistant-2025.1%2B-41BDF5.svg" alt="Home Assistant" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/actions/workflows/validate.yml"><img src="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/actions/workflows/validate.yml/badge.svg" alt="Validate" /></a>
  <a href="https://github.com/KoLSMS/ha-energy-dashboard-toolbox/releases"><img src="https://img.shields.io/github/v/release/KoLSMS/ha-energy-dashboard-toolbox?include_prereleases" alt="Release" /></a>
</p>

<p align="center">
  An all-in-one, modular Home Assistant integration with a built-in <strong>sidebar panel</strong> unifying:
</p>

- **Spike & Anomaly Cleaner** (`ha-energy-spike-cleaner`) — detect, select, repair, and undo spikes, zero-drops, and negative jumps in Long-Term Statistics.
- **Cost Backfill & Fix** (`ha-energy-cost-backfill`) — historic energy cost calculation & HT/NT tariff periods.
- **Energy Base Fee** (`ha-energy-base-fee`) — DST- and leap-year-aware fixed base fees for electricity, gas, and water.

> [!WARNING]
> **Alpha Release (`v0.1.0-alpha.1`)**  
> This is the first public alpha preview of the unified **Energy Dashboard Toolbox**.  
> Always create a Home Assistant backup before modifying recorder statistics.

## What works in `v0.1.0-alpha.1`

- **Built-in Sidebar Panel (`Energy Toolbox`)** — zero build step, native Home Assistant theme (Light & Dark), automatic **English & German** UI.
- **Overview & Energy Dashboard Health Check** — live KPI cards and automatic inspection of configured energy sources, cost tracking, and unit hints (`Wh` / `L`).
- **Spike Cleaner Tab** — live scan across Energy Dashboard statistics, strategy selection (`remove_spike`, `interpolate`, `accept_reset`), checkbox selection, optional `state` smoothing, and automatic atomic backup before writing.
- **Unified Backups & Undo Tab** — chronological list of atomic JSON backups across modules with 1-click Undo.
- **Settings & Modules Tab** — toggle modules and backup retention directly inside the panel.
- **Core engines included** — `core/backup.py`, `core/energy_sources.py`, `core/recorder_io.py`, `core/health.py`, plus pure calculation modules for Spike Cleaner, Cost Backfill (`PricePeriod` incl. HT/NT), and Base Fee (`FeePeriod` DST/leap-year-aware).

## Roadmap for `v0.2.0-alpha.2`

- Interactive **Cost Backfill & Fix** period editor + monthly breakdown chart directly in the panel.
- Interactive **Energy Base Fee** period manager + live sensor status in the panel.
- Migration assistant to import existing configurations from the three standalone integrations.

## Installation (HACS / Marketplace Custom Repository)

1. Open *Settings → Marketplace / HACS → Custom repositories*.
2. Add `https://github.com/KoLSMS/ha-energy-dashboard-toolbox` as **Integration**.
3. Install **Energy Dashboard Toolbox** (enable pre-releases to see `v0.1.0-alpha.1`).
4. Restart Home Assistant and add the integration via *Settings → Devices & services → Add integration → Energy Dashboard Toolbox*.
5. Open **Energy Toolbox** in your sidebar.
