"""Energy Dashboard health-check helpers."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from .energy_sources import async_get_energy_dashboard_data, extract_source_entries
from .recorder_io import async_list_sum_statistics


async def async_run_health_check(hass: HomeAssistant) -> dict[str, Any]:
    """Inspect Energy Dashboard sources for missing cost sensors and unit hints."""
    data = await async_get_energy_dashboard_data(hass)
    sources = extract_source_entries(data)
    sum_stats = await async_list_sum_statistics(hass)

    issues: list[dict[str, str]] = []
    source_rows: list[dict[str, Any]] = []

    for entry in sources:
        stat_id = entry["statistic_id"]
        category = entry["category"]
        unit = sum_stats.get(stat_id)
        has_cost = bool(
            entry.get("cost_statistic_id")
            or entry.get("entity_energy_price")
            or entry.get("number_energy_price") is not None
        )
        exists_in_recorder = stat_id in sum_stats

        status = "ok"
        if not exists_in_recorder:
            status = "warning"
            issues.append(
                {
                    "severity": "warning",
                    "statistic_id": stat_id,
                    "code": "missing_statistic",
                    "message": f"No long-term sum statistic found for {stat_id}.",
                }
            )
        elif category in ("grid_from", "gas", "water", "heat") and not has_cost:
            status = "info"
            issues.append(
                {
                    "severity": "info",
                    "statistic_id": stat_id,
                    "code": "missing_cost",
                    "message": f"No cost tracking configured for {stat_id}.",
                }
            )

        if unit in ("Wh", "L"):
            issues.append(
                {
                    "severity": "info",
                    "statistic_id": stat_id,
                    "code": "small_unit",
                    "message": f"Uses unit '{unit}' — toolbox normalises units automatically during backfill.",
                }
            )

        source_rows.append(
            {
                "category": category,
                "statistic_id": stat_id,
                "name": entry.get("name"),
                "unit": unit,
                "cost_statistic_id": entry.get("cost_statistic_id"),
                "has_cost_tracking": has_cost,
                "supports_cost": category in ("grid_from", "grid_to", "gas", "water", "heat"),
                "exists_in_recorder": exists_in_recorder,
                "status": status,
            }
        )

    return {
        "source_count": len(source_rows),
        "issue_count": len(issues),
        "sources": source_rows,
        "issues": issues,
    }
