# Changelog

## v0.1.0-alpha.1 (2026-12-21)

Initial alpha preview of **Energy Dashboard Toolbox** combining the foundation of:
- `ha-energy-spike-cleaner`
- `ha-energy-cost-backfill`
- `ha-energy-base-fee`

### Added
- Modular architecture with shared `core/` (`backup.py`, `energy_sources.py`, `recorder_io.py`, `health.py`, `models.py`).
- Zero-build native Web Component sidebar panel (`Energy Toolbox`) with Dark/Light mode and automatic DE/EN localization.
- Live WebSocket API (`overview`, `spike_scan`, `spike_fix`, `backups_list`, `backup_undo`, `settings_update`) restricted to admins.
- Full Spike Cleaner scan, checkbox selection, repair (with atomic backup), and unified Undo history in the panel.
- Energy Dashboard Health Check and module/retention settings directly in the panel.
- Pure calculation engines for Cost Backfill (`PricePeriod` with HT/NT) and Base Fee (`FeePeriod`, DST/leap-year-aware).
- Unit tests and GitHub Actions (`validate.yml` + `release.yml`).
