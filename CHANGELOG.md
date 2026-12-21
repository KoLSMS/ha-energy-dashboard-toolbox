# Changelog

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
