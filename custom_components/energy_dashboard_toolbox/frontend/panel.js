/* Energy Dashboard Toolbox - Sidebar Panel */

const WHATS_NEW_STORAGE_KEY = "energy_dashboard_toolbox_seen_whats_new";
const NAV_GROUPS_STORAGE_KEY = "energy_dashboard_toolbox_nav_groups";
const EXPANDED_CATS_STORAGE_KEY = "energy_dashboard_toolbox_expanded_cats";
// Only bump `id` for major feature updates (not small bugfixes) so users aren't spammed.
const WHATS_NEW = {
  id: "1.6.0",
  en: {
    title: "What's new in v1.6.0",
    subtitle: "Ready for Home Assistant 2027.1, native fixed costs & hardened Undo:",
    items: [
      "Full Home Assistant 2027.1 compatibility — supports the new Energy Dashboard schema v2, directional battery statistics, and flat grid export prices (backward-compatible down to HA 2025.1).",
      "Native HA fixed costs (fixed_costs) are now read from real Recorder statistics with hybrid fallback, explicit 0.00 detection, and double-counting warnings across Cost Analysis, Prepayments & Bills, Tariff Simulator, and PDF Report.",
      "Hardened Backup & Undo safety — write-ahead status lifecycle, strict conflict detection (incl. NULL & missing rows), short-term sum-only shifts preserving state, SQLite commit verification, and independent sum/state recovery after partial failures.",
    ],
    ctaTab: "overview",
    ctaLabel: "Open Overview →",
    closeLabel: "Got it",
    reopenTitle: "What's new",
  },
  de: {
    title: "Was ist neu in v1.6.0",
    subtitle: "Bereit für Home Assistant 2027.1, native Grundgebühren & gehärtetes Undo:",
    items: [
      "Volle Kompatibilität mit Home Assistant 2027.1 – neues Energy-Dashboard-Schema v2, korrekte Batteriespeicher-Laderichtungen und Einspeisetarife (weiterhin abwärtskompatibel ab HA 2025.1).",
      "Native HA-Grundgebühren (fixed_costs) werden aus echten Recorder-Statistiken gelesen – mit Hybrid-Fallback, sauberer 0,00-Erkennung und Doppelzählungswarnung in Kostenanalyse, Abschlag & Rechnung, Tarif-Simulator und PDF-Bericht.",
      "Gehärtetes Backup & Undo – Write-Ahead-Statuslebenszyklus, strenge Konflikterkennung (inkl. NULL & fehlende Zeilen), Kurzzeitstatistik-Verschiebung ohne State-Verlust, SQLite-Commit-Prüfung und getrennte Sum/State-Recovery nach Teilfehlern.",
    ],
    ctaTab: "overview",
    ctaLabel: "Übersicht öffnen →",
    closeLabel: "Verstanden",
    reopenTitle: "Was ist neu",
  },
};

const STRINGS = {
  en: {
    title: "Energy Dashboard Toolbox",
    subtitle: "All-in-one toolkit for the Home Assistant Energy Dashboard — Statistics, Repairs, Costs & Tariffs",
    openHaMenu: "Open Home Assistant menu",
    alphaBadge: "BETA",
    tabs: {
      overview: "Overview",
      spike_cleaner: "Statistics Cleanup",
      overtracking: "Fix Over-tracking",
      meter_replace: "Meter Replacement",
      meter_reading: "Meter Reading",
      data_repair: "Gap Smooth",
      dr_gaps: "Gap Smooth",
      dr_scale: "Factor Scale",
      dr_shift: "Time Shift",
      cost_backfill: "Historic Costs",
      device_costs: "Cost Analysis",
      bill_check: "Prepayments & Bills",
      tariff_sim: "Tariff Simulator",
      base_fee: "Base Fees",
      payback: "Payback",
      backups: "Backups & Undo",
      orphaned_stats: "Orphaned Stats",
      settings: "Settings",
    },
    navGroupRepair: "Repair",
    navGroupCosts: "Costs",
    navGroupSystem: "System",
    kpiSources: "Monitored Sensors",
    kpiBackups: "Statistics Backups",
    kpiIssues: "Hints",
    kpiCostMonth: "Power cost (this month)",
    kpiCostMonthLink: "Cost analysis →",
    kpiCostCreditShort: "est. +{v} credit",
    kpiCostOwedShort: "est. {v} due",
    kpiCostCheckTariffsLink: "Compare tariffs →",
    kpiFixLink: "Review & fix →",
    issuesCountOne: "1 issue",
    issuesCountMany: "{n} issues",
    hintDupBaseFee: "Duplicate base fee detected ({types}) →",
    dcDupBaseFeeWarn: "Duplicate base fee detected: Home Assistant tracks native fixed costs while a Toolbox/external base fee is also active. This view avoids double-counting — please review your base fees so the Energy Dashboard doesn't count them twice.",
    dcKpiBaseSubNative: "incl. {fee} native HA fixed cost",
    dcKpiBaseSubNativeRecorded: "incl. {fee} native HA fixed cost (recorded)",
    dcKpiBaseSubNativePartial: "incl. {fee} native HA fixed cost (partially estimated)",
    dcKpiBaseSubNativeEstimated: "incl. {fee} native HA fixed cost (estimated)",
    nativeModeRecorded: "HA recorded",
    nativeModePartial: "HA partially estimated",
    nativeModeEstimated: "HA estimated",
    hintAnomaliesOne: "1 issue in statistics →",
    hintAnomaliesMany: "{n} issues in statistics →",
    hintFeesOne: "1 base fee not linked →",
    hintFeesMany: "{n} base fees not linked →",
    hintOverOne: "1 over-tracked hour →",
    hintOverMany: "{n} over-tracked hours →",
    healthTitle: "Energy Dashboard Overview",
    colCategory: "Category",
    colCount: "Sensors",
    colAffected: "Affected",
    colStatistic: "Sensor",
    colUnit: "Unit",
    colCost: "Cost Tracking",
    colStatus: "Status",
    yes: "Configured",
    no: "Missing",
    notConfigured: "Not configured",
    statusOk: "OK",
    statusWarning: "Warning",
    statusInfo: "Info",
    categories: {
      grid_from: "Grid consumption",
      grid_to: "Return to grid",
      solar: "Solar",
      battery: "Battery",
      gas: "Gas",
      water: "Water",
      heat: "Heat / District heating",
      device_consumption: "Individual devices (electricity)",
      device_consumption_gas: "Individual devices (gas)",
      device_consumption_water: "Individual devices (water)",
      device_consumption_heat: "Individual devices (heat)",
    },
    strategies: {
      remove_spike: "Remove bad reading (set to 0)",
      interpolate: "Fill with average of nearby hours",
      accept_reset: "Accept meter reset",
    },
    modules: {
      manual: "Manual",
      spike_cleaner: "Statistics Cleanup",
      overtracking: "Fix Over-tracking",
      meter_replace: "Meter Replacement",
      meter_reading: "Meter Reading",
      data_repair: "Gap Smooth",
      dr_gaps: "Gap Smooth",
      dr_scale: "Factor Scale",
      dr_shift: "Time Shift",
      cost_backfill: "Historic Costs",
      device_costs: "Cost Analysis",
      bill_check: "Prepayments & Bills",
      tariff_sim: "Tariff Simulator",
      base_fee: "Base Fees",
    },
    actions: {
      manual_snapshot: "Saved state",
      remove_spike: "Bad reading removed",
      interpolate: "Filled from neighbors",
      accept_reset: "Reset accepted",
      shift_next_hour: "Shifted to balance hour",
      cost_backfill: "Historic costs updated",
      merge_history: "Merged meter history",
    },
    otTitle: "Fix Over-tracking",
    otScope: "Compares your main grid meter with the sum of all individual devices for every hour (differences from {min} kWh).",
    otIntro: "Finds hours where your individual devices together report more energy than your main grid meter (grey negative bar in the Energy Dashboard). Fixing shifts the difference cleanly into the next hour so no kWh is lost and daily/monthly totals stay 100% exact.",
    otScanBtn: "Check over-tracking",
    otFound: "over-tracked hour(s) found across",
    otAllClean: "No over-tracked hours found — everything matches cleanly.",
    otApplyBtn: "Balance selected (with backup)",
    otConfirm: "Balance {n} selected hour(s) by shifting the difference cleanly to the next hour? An undo backup will be saved first.",
    otApplied: "Balanced {n} hour(s). Backup: {id}",
    otColGrid: "Grid meter",
    otColDevices: "Devices sum",
    otColOver: "Over-tracked",
    otColTopDev: "Largest device",
    otColHint: "Note",
    otShiftLikely: "Likely timing offset",
    otCheckDouble: "Check duplicate plug",
    otOverviewRow: "Over-tracking (balance)",
    otNotScanned: "Not checked yet",
    mrTitle: "Meter Replacement",
    mrSubtitle: "Copies the complete history of an old or broken meter/plug seamlessly into its replacement sensor — so your Energy Dashboard keeps a continuous timeline without a gap or jump.",
    mrOldLabel: "Old sensor (source)",
    mrNewLabel: "New sensor (target)",
    mrSelectPlaceholder: "— Please select —",
    mrEnergyTag: "Energy Dashboard",
    mrPreviewBtn: "Check & preview",
    mrApplyBtn: "Merge history (with backup)",
    mrOldRange: "Old sensor",
    mrNewRange: "New sensor",
    mrCopyLabel: "Hours to copy",
    mrShiftLabel: "Seamless offset applied",
    mrShiftHours: "({n} h of the new sensor)",
    mrGapNote: "Gap between old and new sensor: {h} h",
    mrOverlapNote: "Overlap detected: {h} h of the old sensor after the new sensor started will be skipped.",
    mrLargeOverlapWarn: "Warning: Both sensors ran in parallel for {h} h. This usually means they are different devices, not a meter replacement.",
    mrLargeOverlapConfirm: "I have verified both sensors and confirm this is a real meter replacement.",
    mrNoOverlap: "Clean handoff — no overlap detected.",
    mrOldStillLinked: "Note: The old sensor is still configured in your Energy Dashboard. After merging, replace it with the new sensor in your Energy Dashboard settings.",
    mrSameError: "Old and new sensor must be different.",
    mrUnitError: "Incompatible units ({u1} vs. {u2}). Choose two energy or two volume sensors.",
    mrNoOldStats: "No long-term statistics found for the old sensor.",
    mrNoNewStats: "No long-term statistics found for the new sensor.",
    mrNoDataBefore: "The old sensor has no data before the new sensor started. Did you maybe swap old and new sensor?",
    mrSwapBtn: "Swap sensors",
    bcTitle: "Prepayments & Bills",
    bcSubtitle: "Track your monthly prepayments and credit/balance forecast — and optionally compare an actual utility bill against Home Assistant (read-only, no data is changed).",
    bcTypeLabel: "Energy type",
    bcTypes: { electricity: "Electricity", gas: "Gas", water: "Water", heat: "Heat" },
    bcNotConfigured: "No {type} source is configured in your Energy Dashboard yet.",
    bcKpiForecast: "Cost forecast (incl. base fee)",
    bcKpiForecastNoBase: "Cost forecast (excl. base fee)",
    bcKpiActualTotal: "Total cost (incl. base fee)",
    bcKpiActualTotalNoBase: "Total cost (excl. base fee)",
    bcKpiBaseSub: "incl. {fee} base fee",
    bcKpiRangeSub: "{start} – {end} · ~{usage}",
    bcForecastSeasonal: "Basis: seasonal (prior year)",
    bcForecastLinear: "Basis: linear",
    silentTitle: "Silent Sensor & Price Watchdog",
    silentHintOne: "1 sensor / price sensor needs attention →",
    silentHintMany: "{n} sensors / price sensors need attention →",
    silentReasonUnavailable: "Unavailable",
    silentReasonUnknown: "Unknown",
    silentReasonStale: "No new data for {dur}",
    silentReasonPriceUnavail: "Price sensor unavailable",
    silentReasonPriceZero: "Price sensor is 0",
    setStaleSensorHours: "Silent sensor alert after (hours, 0 = off)",
    obTitle: "Getting Started",
    obSubtitle: "Optional quick setup — the toolbox already works right away with your Energy Dashboard data.",
    obDismiss: "Hide checklist",
    obShowToggle: "Show “Getting Started” checklist on Overview (while steps are open)",
    obEmptyTitle: "No energy sources found yet",
    obEmptyText: "Add at least one electricity, gas, water, or solar sensor in Home Assistant's Energy Dashboard first — then everything here fills in automatically.",
    obStepSources: "Connect Home Assistant Energy Dashboard",
    obStepSourcesBtn: "Open Energy settings →",
    obStepScan: "Run your first Statistics Cleanup check",
    obStepScanBtn: "Run check →",
    obStepBaseFee: "Add a base fee (optional, for complete total costs)",
    obStepBaseFeeBtn: "Base Fees →",
    obStepTariff: "Add your monthly prepayment or current tariff (optional)",
    obStepTariffBtn: "Prepayments →",
    obStepTariffBtn2: "Tariffs →",
    bcKpiPrepay: "Prepayments in period",
    bcKpiPrepaySub: "{m} months × {v}",
    bcKpiPrepayNone: "Not set yet",
    bcKpiResultNeutral: "Credit / Payment due",
    bcNoPrepayHint: "Enter your monthly prepayment below so we can calculate your projected credit or payment due.",
    bcInvoiceToggle: "Check actual utility bill (optional)",
    bcKpiCredit: "Projected credit",
    bcKpiOwed: "Projected payment due",
    bcKpiCreditActual: "Credit",
    bcKpiOwedActual: "Payment due",
    bcKpiRecommended: "Recommended: ~{v}/month",
    bcKpiRecBasisWithBase: "Basis: {m} months (incl. base fee)",
    bcKpiRecBasisNoBase: "Basis: {m} months (excl. base fee)",
    bcMonthlyPlaceholder: "e.g. 85.00",
    bcDisclaimer: "Note: All forecasts and recommendations are non-binding estimates based on your Home Assistant statistics — always verify against your utility provider's official meter readings and bill.",
    bcAddBtn: "+ Add period",
    bcSavedTitle: "Saved periods",
    bcEmptyList: "No periods saved yet. Click \"+ Add period\" to store your monthly prepayment or check an actual utility bill.",
    bcColType: "Type",
    bcColPeriod: "Period",
    bcColPrepay: "Prepayment",
    bcColInvoiceShort: "Invoice",
    bcColActions: "Actions",
    bcEditBtn: "Edit",
    bcDeleteBtn: "Delete",
    bcCancelBtn: "Cancel",
    bcConfirmDelete: "Delete this saved period?",
    bcDeletedToast: "Saved period deleted.",
    bcFormTitleNew: "New period",
    bcFormTitleEdit: "Edit period",
    fbMenu: "Feedback & Bugs",
    fbTitle: "Feedback, Ideas & Bug Reports",
    fbSubtitle: "Found a bug or have an idea for the Energy Dashboard Toolbox? Choose how you'd like to share it:",
    fbBugBtn: "Report a bug (GitHub)",
    fbFeatureBtn: "Request a feature (GitHub)",
    fbForumBtn: "Discuss in Home Assistant Forum",
    fbForumUrl: "https://community.home-assistant.io/t/custom-integration-energy-dashboard-toolbox-alpha-clean-statistics-fix-over-tracking-manage-base-fees/1040857",
    fbCloseBtn: "Close",
    tsTitle: "Tariff Simulator",
    tsSubtitle: "Simulate an alternative tariff (flat or Time-of-Use peak / off-peak) on your real hourly Home Assistant usage — read-only, no data is changed.",
    tsRanges: {
      last_12_months: "Last 12 months",
      this_year: "This year",
      last_year: "Last year",
      last_30_days: "Last 30 days",
    },
    tsUnitPriceLabel: "Unit price ({cur}/{unit})",
    tsBaseFeeLabel: "Base fee ({cur}/month)",
    tsHtNtToggle: "Time-of-Use tariff (peak / off-peak, optional)",
    tsOffPeakPriceLabel: "Off-peak price ({cur}/{unit})",
    tsOffPeakStartLabel: "Off-peak starts (hour)",
    tsOffPeakEndLabel: "Off-peak ends (hour)",
    tsCalcBtn: "Simulate tariff",
    tsCalculating: "Simulating...",
    tsKpiCurrent: "Current cost (HA)",
    tsKpiAlt: "Simulated tariff",
    tsKpiSavings: "Savings if switching (simulated)",
    tsKpiExtra: "Extra cost if switching (simulated)",
    tsKpiYearly: "Projected: {v}/year",
    tsKpiYearlyCheaper: "approx. {v}/year cheaper",
    tsKpiYearlyMore: "approx. {v}/year more expensive",
    tsNoOfferTitle: "Comparison offer",
    tsNoOfferSub: "No comparison offer added yet",
    tsNoOfferHint: "Add or select an offer below",
    tsKpiBaseSub: "incl. {fee} base fee",
    tsKpiAvgSub: "avg. {v}/{unit}",
    tsKpiSplitSub: "HT: {ht} · NT: {nt}",
    tsHintEnter: "Enter a unit price above and click \"Simulate tariff\" to compare against your real Home Assistant usage.",
    tsMonthlyToggle: "Monthly comparison",
    tsColCurrent: "Current",
    tsColAlt: "Simulated",
    tsColDiff: "Difference",
    tsDisclaimer: "Note: Simulations are non-binding estimates based on your recorded Home Assistant statistics.",
    tsAddBtn: "+ Add tariff",
    tsSavedTitle: "Saved comparison tariffs",
    tsEmptyList: "No comparison tariffs saved yet. Click \"+ Add tariff\" to compare providers side by side.",
    tsNameLabel: "Provider / Tariff name",
    tsNamePlaceholder: "e.g. Provider A – Eco 12",
    tsNamePlaceholderCurrent: "e.g. Current provider",
    tsFormTitleNew: "New offer / comparison tariff",
    tsFormTitleEdit: "Edit offer / comparison tariff",
    tsFormTitleCurrentNew: "Current tariff",
    tsFormTitleCurrentEdit: "Edit current tariff",
    tsColName: "Tariff",
    tsColTariff: "Rates",
    tsColTotal: "Total",
    tsColYearlyDiff: "Diff. / year",
    tsBestBadge: "Best",
    tsCurrentBadge: "Current",
    tsIsCurrentLabel: "This is my current tariff (use as comparison baseline)",
    tsTermLabel: "Contract term (months, optional)",
    tsBonusLabel: "One-time bonus ({cur}, optional)",
    tsValidFromLabel: "Valid from (optional)",
    tsValidToLabel: "Valid until (optional)",
    tsKpiCurrentRef: "Current tariff: {name}",
    tsKpiEffMonthly: "Effective: {v}/mo",
    tsKpiBonusSub: "incl. −{v} bonus (prorated)",
    tsColEffMonthly: "Eff. / mo",
    tsTermShort: "{n} mo",
    tsNoCurrentHint: "Tip: Mark one saved tariff as “current tariff” for a fair comparison incl. base fee — otherwise recorded Home Assistant costs are used.",
    tsSaveBtn: "Save & compare",
    tsSavedToast: "Tariff saved.",
    tsDeletedToast: "Tariff deleted.",
    tsConfirmDelete: "Delete this saved tariff?",
    tsKpiCurrentWithBase: "Current cost (incl. base fee)",
    tsKpiCurrentNoBase: "Current cost (excl. base fee)",
    bcFrom: "From",
    bcUntil: "Until",
    bcMonthlyLabel: "Monthly prepayment ({cur}/month)",
    bcInvUsageLabel: "Invoice usage ({unit}, optional)",
    bcInvTotalLabel: "Invoice total ({cur} incl. base fee, optional)",
    bcInvUnitPriceLabel: "Contract unit price ({cur}/{unit}, optional)",
    bcInvBaseFeeLabel: "Contract base fee ({cur}/month, optional)",
    bcMathOk: "Invoice math check passed: usage × unit price + base fee = {expected} (diff: {diff}).",
    bcMathDiff: "Total mismatch on the bill entry: usage × unit price + base fee equals {expected}, but {total} is entered (diff: {diff}). Check for typos, gross/net (VAT), bonuses, or extra fees first.",
    bcSaveBtn: "Save & calculate",
    bcSavedToast: "Bill check settings saved.",
    bcCompareTitle: "Invoice vs. Home Assistant",
    bcColMetric: "Metric",
    bcColInvoice: "Invoice",
    bcColHa: "Home Assistant",
    bcColDiff: "Difference",
    bcRowUsage: "Usage ({unit})",
    bcRowCost: "Total cost ({cur})",
    bcRowAvgPrice: "Avg. unit price ({cur}/{unit})",
    bcHints: {
      aligned: "Home Assistant matches your invoice within ±2% — meters and prices look solid.",
      missing_base_fee: "Home Assistant is lower than your invoice and no base fee is tracked for this period.",
      ha_lower: "Home Assistant costs are lower than your invoice. Common reasons: missing usage (check Meter Reading), different unit price, or missing base fee.",
      ha_higher: "Home Assistant is higher than your invoice. Check unit prices or Statistics Cleanup.",
    },
    bcPeriodProgress: "Based on {elapsed} of {total} days (projected to full period).",
    mrConfirm: "Copy {copied} hour(s) from the old sensor into the new sensor and shift {shifted} existing hour(s) by +{offset} {unit}? A statistics backup will be saved first. The old sensor itself stays untouched.",
    mrDone: "Merged {copied} hour(s) and shifted {shifted} hour(s) (+{offset} {unit}). Backup: {id}",
    mrNoSources: "No energy or volume statistics found yet.",
    mrLoading: "Loading sensors...",
    noIssues: "No issues detected.",
    scanTitle: "Statistics Cleanup",
    scanSubtitle: "Checks all sensors configured in your Energy Dashboard (grid, solar, battery, gas, water & individual devices).",
    scanScopeLabel: "Checks",
    scanScopeFrom: "from",
    scanScopeExcluded: "{n} excluded",
    scanScopeNone: "All checks are currently disabled in Settings.",
    scanIntro: "Scans for unusual values such as sudden jumps, brief drops to 0, or backwards drops across your full history. Checking does not change any data.",
    scanBtn: "Check my statistics",
    rescanBtn: "Check again",
    scanning: "Checking...",
    strategyLabel: "How to fix",
    typeFilterLabel: "Type",
    typeFilterAll: "All",
    applySelected: "Fix selected (with backup)",
    ignoreSelected: "Ignore selected",
    ignoredTitle: "Ignored items",
    unignoreSelected: "Show selected again",
    ignoredToast: "Ignored {n} item(s). They will no longer count as issues.",
    unignoredToast: "Restored {n} item(s) — list updated.",
    fixAppliedToast: "{n} item(s) fixed (Backup: {id}) — refreshing list...",
    updateStateLabel: "Also fix the wrong meter reading",
    foundAnomalies: "issues found in",
    selectAllTitle: "Select all / none",
    lastScanned: "Last checked",
    scanStaleHint: "(older than {days} days — consider checking again)",
    confirmFixStale: "The last check is from {date}. Only values that are still affected right now will be changed (with an undo backup created first).\n\nContinue fixing {n} selected items?",
    statsUnit: "sensors",
    allClean: "No problems found — all checked sensors look good.",
    anomalyTypes: {
      negative_jump: "Dropped backwards",
      zero_drop: "Brief drop to 0",
      threshold_exceeded: "Too high per hour",
      outlier: "Unusually high value",
    },
    backupsTitle: "Statistics Backups & Undo",
    backupsNote: "Every change to your energy data is recorded here so you can undo it anytime. This does not replace a full Home Assistant backup.",
    openHaBackupsBtn: "Open Home Assistant backups",
    createBackupBtn: "Save current state",
    creatingBackup: "Saving...",
    backupCreated: "Current state saved: {id} ({n} sensors)",
    noBackups: "No entries yet. Before every change to your energy data, a backup is saved here automatically — or save the current state using the button on the right.",
    haBackupsTitle: "Existing Home Assistant Backups",
    haBackupsEmpty: "No Home Assistant backups found (or backup API unavailable).",
    colName: "Name",
    colSource: "Source",
    colSize: "Size",
    srcToolbox: "Energy Toolbox",
    srcHa: "Home Assistant",
    colCreated: "Created",
    colTime: "Time",
    colState: "Meter reading",
    colSum: "Total",
    colAdjustment: "Fix applied",
    colDelta: "Change",
    loadingDetails: "Loading entries...",
    noDetails: "No entries stored in this saved state.",
    colModule: "Type",
    colStrategy: "Action",
    colEntries: "Items",
    undoBtn: "Undo",
    deleteBtn: "Delete",
    confirmDelete: "Permanently delete entry {id}?",
    snapshotBadge: "Saved state",
    reverted: "Undone",
    active: "Active",
    saveBtn: "Save settings",
    saved: "Settings saved.",
    lookbackDays: "Check range (days, 0 = all history)",
    retentionCount: "Max statistics backups (0 = unlimited)",
    retentionDays: "Keep statistics backups (days, 0 = forever)",
    setSecCleanup: "Statistics Cleanup",
    setSecOvertracking: "Fix Over-tracking",
    setSecHints: "Hints & Notifications",
    setSecBackups: "Statistics Backups",
    setSecDisplay: "Display",
    setStaleDays: "Warn when last check is older than (days, 0 = off)",
    setOutlierMin: "Minimum jump for unusually high values (sensor unit/h)",
    setDetectNeg: "Check for backwards drops",
    setDetectZero: "Check for brief drops to 0",
    setDetectOutlier: "Check for unusually high values",
    setExcluded: "Exclude sensors from checks",
    setExcludedNone: "none selected",
    setExcludedCount: "{n} excluded",
    setOtMin: "Report over-tracking from (kWh, 0 = all)",
    setDriftPct: "Meter drift alert threshold (%, 0 = off)",
    setStartupRem: "Show restart reminder when a base fee is not linked yet",
    setMoodRed: "Turn hint icon red at (hints)",
    setShowIds: "Show technical sensor IDs below friendly names",
    setStorageInfo: "Current backup storage used: {size}",
    setResetBtn: "Restore defaults",
    setResetConfirm: "Reset all settings to their default values?",
    setResetDone: "Default settings restored.",
    costRoadmapTitle: "Historic Costs",
    costSubtitle: "Recalculates past electricity, gas, or water unit prices (consumption price only — no base fee) based on date-range prices.",
    costAddBtn: "Add price profile",
    costEmpty: "No price profiles yet. Click 'Add price profile' to backfill or fix past prices for grid, return to grid, gas, or water.",
    costNoSources: "No energy or volume statistics found yet. Set up a current unit price in your Energy Dashboard settings first so Home Assistant starts tracking costs from today onwards.",
    costNoCostHint: "No current unit price is configured for this source in the Energy Dashboard yet. Add one there first so Home Assistant tracks costs from today — then backfill the past here.",
    costDeleteBtn: "Delete profile",
    costOtherCategory: "Other sensor",
    costNamePlaceholder: "e.g. Grid electricity tariff",
    costSourceLabel: "Energy source",
    costCostSensorLabel: "Cost sensor",
    costPriceLabel: "Unit price",
    costEndLabel: "Valid until (empty = ongoing)",
    costPricePeriods: "Price periods",
    costOffPeakToggle: "Time-of-Use tariff (peak / off-peak)",
    costOffPeakPrice: "Off-peak unit price",
    costOffPeakFrom: "From",
    costOffPeakUntil: "Until",
    costSaveBtn: "Save profile",
    costSaved: "Price profile saved.",
    costConfirmDelete: "Delete only the profile '{name}'? Your existing energy and cost data in Home Assistant will remain untouched.",
    costActivePrice: "Active price",
    costPreviewSummary: "Preview: {hours} h · {energy} · old {old} → new {new} (diff {diff})",
    costMissingHours: "Warning: {n} hour(s) have no price period configured — saving is blocked.",
    costMonthlyTitle: "Monthly breakdown",
    costColMonth: "Month",
    costColEnergy: "Usage",
    costColOld: "Old cost",
    costColNew: "New cost",
    costColDiff: "Difference",
    costApplySelected: "Apply selected (with backup)",
    costConfirmWrite: "Apply {n} selected month(s) ({diff} difference)? A statistics backup will be saved automatically first.",
    costWritten: "Updated {hours} hours ({diff} difference). Backup: {id}",
    costHtNtBadge: "ToU",
    costCopyFromFeeBtn: "Copy dates from base fee",
    feeCopyFromCostBtn: "Copy dates from price profile",
    costCopiedToast: "Copied {n} date period(s).",
    costBillCheck: "Bill check (incl. base fee \"{name}\"): {base} base fee · approx. {total} total",
    costStep1: "1. Source & cost sensor",
    costStep2: "2. Mode & date range",
    costStep3: "3. Price periods",
    costNextBtn: "Next →",
    costBackBtn: "← Back",
    costDetecting: "Checking statistics...",
    costDetectedSource: "First consumption data",
    costDetectedCost: "First cost value",
    costNoneFound: "None yet",
    costRecBackfill: "Recommendation: Costs are missing before your first cost value — choose 'Backfill missing costs'.",
    costRecFix: "Recommendation: Your cost statistic already starts together with your consumption data — choose 'Fix existing period' if you want to correct a wrong price.",
    costModeLabel: "What would you like to do?",
    costModeBackfill: "Backfill missing costs (before first cost value)",
    costModeBackfillDesc: "Calculates all missing costs from the start of your consumption data up to the cutoff date.",
    costModeFix: "Fix existing period (e.g. wrong price / tariff change)",
    costModeFixDesc: "Recalculates only the chosen range. Everything before stays unchanged; everything after is shifted seamlessly.",
    costRangeStart: "From (inclusive)",
    costRangeCutoff: "Until (cutoff, exclusive)",
    costGapsLabel: "Missing dates without price",
    costGapsNone: "All dates in range have a price.",
    costMissingPriceHint: "Please enter a unit price first.",
    costPriceRequired: "Please enter a unit price for every period before saving.",
    costRangeCutoff: "Until (empty = up to today)",
    costExistingSummary: "Currently saved periods",
    costBadgeBackfill: "Backfill",
    costBadgeFix: "Correction",
    dcTitle: "Cost Analysis",
    dcSubtitle: "Shows total electricity costs including base fee from your Energy Dashboard at the top, followed by the read-only consumption cost per individual device (excluding base fee).",
    dcKpiTotal: "Total cost (incl. base fee)",
    dcKpiTotalNoBase: "Total cost (excl. base fee)",
    dcKpiBaseSub: "incl. {fee} base fee",
    dcAddBaseFeeLink: "Add base fee →",
    dcKpiDevKwh: "Device consumption",
    dcKpiDevCost: "Device costs (excl. base fee)",
    dcUntrackedSub: "untracked: {val}",
    dcRangeLabel: "Period",
    dcRanges: {
      this_month: "This month",
      last_month: "Last month",
      last_30_days: "Last 30 days",
      this_year: "This year",
      last_year: "Last year",
      all: "All history",
    },
    dcHideZero: "Hide 0 kWh devices",
    dcFlatPriceLabel: "Unit price ({cur}/kWh)",
    dcRefreshBtn: "Update",
    dcExportCsvBtn: "Export CSV",
    repBtn: "Report / PDF",
    repModalTitle: "Energy Report (Print / PDF)",
    repModalSubtitle: "Generates a clean, light-mode A4 summary covering electricity, gas, and water — ready to print or save as PDF.",
    repRangeLabel: "Period",
    repOpenBtn: "Open print view / PDF",
    pbDevTitle: "Device Replacement Payback",
    pbDevSubtitle: "Check whether replacing an existing device pays off — using its real recorded yearly usage and your electricity price.",
    pbAddBtn: "+ Add calculation",
    pbEmptyList: "No calculations saved yet. Click \"+ Add calculation\" to compare replacing a device (e.g. fridge or dryer).",
    pbKpiSavings: "Annual savings",
    pbKpiPayback: "Payback time",
    pbKpi10y: "Net balance after 10 years",
    pbKpi5ySub: "After 5 years: {v}",
    pbYearsMo: "{y} y {m} mo",
    pbVerdictFast: "Pays off fast",
    pbVerdictReasonable: "Reasonable",
    pbVerdictSlow: "Long payback",
    pbVerdictNone: "No savings",
    pbColName: "Scenario",
    pbColUsage: "Old → New (kWh/y)",
    pbColPrice: "Purchase",
    pbColSavings: "Savings / y",
    pbColPayback: "Payback",
    pbFormTitleNew: "New device replacement",
    pbFormTitleEdit: "Edit device replacement",
    pbNameLabel: "Name",
    pbNamePlaceholder: "e.g. New fridge A",
    pbDeviceLabel: "Existing device",
    pbDevicePlaceholder: "Select device...",
    pbPurchaseLabel: "Purchase price ({cur})",
    pbNewKwhLabel: "New usage (kWh/year)",
    pbQuickLabel: "Quick estimate",
    pbPriceOverrideLabel: "Electricity price ({cur}/kWh, optional)",
    pbSaveBtn: "Save & calculate",
    pbSavedToast: "Calculation saved.",
    pbDeletedToast: "Calculation deleted.",
    pbConfirmDelete: "Delete this calculation?",
    pbPvDataRange: "Data range: {start} – {end} ({days} days)",
    pbPvDataRangeHint: "Enter and save your investment cost below to calculate payback time.",
    pbPvInvPlaceholder: "e.g. 15000",
    pbPvTitle: "Solar & Battery Payback",
    pbPvSubtitle: "Tracks self-consumption, autarky, battery losses, and remaining payback time based on your Energy Dashboard data.",
    pbPvNotConfigured: "No solar or battery source is configured in your Energy Dashboard yet. This section activates automatically once you add one.",
    pbPvSelfCons: "Self-consumption",
    pbPvAutarky: "Autarky",
    pbPvSaved: "Saved so far",
    pbPvAmortized: "Amortized",
    pbPvRemYears: "Est. remaining: ~{y} y",
    pbPvBatteryLoss: "Battery losses: {kwh} ({cost}) · efficiency {eff} %",
    pbPvInvLabel: "Total investment ({cur})",
    pbPvSubsidyLabel: "Subsidy / grant ({cur}, optional)",
    pbPvFitLabel: "Feed-in tariff ({cur}/kWh)",
    pbPvCommLabel: "Commission date (optional)",
    pbPvSaveBtn: "Save PV settings",
    pbPvSavedToast: "PV settings saved.",
    pbDisclaimer: "Note: Payback calculations are non-binding estimates based on your recorded Home Assistant statistics.",
    drTitleGaps: "Gap Smooth",
    drSubGaps: "Detects missing-hour gaps followed by an accumulated reading and distributes the usage evenly across the missing hours — without losing a single kWh.",
    drTitleScale: "Factor Scale",
    drSubScale: "Fixes unit or decimal errors (e.g. Wh ↔ kWh, multiply by 10, divide by 1,000) across a selected date range with preview and 1-click Undo backup.",
    drTitleShift: "Time Shift",
    drSubShift: "Shifts hourly deltas inside a date range by ±1 or ±2 hours losslessly to resolve cloud or daylight-saving offsets — with 1-click Undo backup.",
    drMinMissingLabel: "Min. missing hours",
    drScanGapsBtn: "Scan gaps",
    drApplyGapsBtn: "Smooth selected ({n})",
    drNoGaps: "No missing-hour gaps found for this sensor.",
    drGapNote: "Missing hours are filled with evenly spaced values up to the next reading. Total consumption stays 100% unchanged; an audit backup record is saved (always keep a Home Assistant backup before major edits).",
    drGapDone: "Filled {gaps} gap(s) ({hours} interpolated hour(s)). Record: {id}",
    drColGapPeriod: "Gap period",
    drColMissing: "Missing",
    drColCatchup: "Accumulated value",
    drColSlice: "Per hour",
    drFactorLabel: "Scale factor",
    drFactorPlaceholder: "Select factor…",
    drScaleExample: "Example: If a sensor accidentally logged 3,077 kWh instead of 3.077 kWh, choose “divide by 1,000”. Leave correct sensors untouched.",
    drScalePreviewBtn: "Preview scaling",
    drScaleApplyBtn: "Apply scaling",
    drScaleSummary: "Hours affected: {hours} · Old total: {old} → New total: {new} (diff: {adj})",
    drScaleWarnLarge: "Caution: Very large change ({adj}). Please double-check that this sensor truly logged wrong units or decimals.",
    drScaleAckLabel: "I checked the sensor, date range, and old → new totals and want to apply this change (with automatic Undo backup).",
    drScaleDone: "Scaled {hours} hour(s) ({adj}). Undo backup: {id}",
    drShiftLabel: "Shift hours",
    drShiftPreviewBtn: "Preview shift",
    drShiftApplyBtn: "Apply shift",
    drShiftSummary: "Preview: {win} h checked · Would shift: {hours} h · Net change: {net} (lossless)",
    drShiftAckLabel: "I checked the sensor, date range, and shift direction and want to apply this shift (with automatic Undo backup).",
    drShiftDone: "Shifted {hours} hour(s) (net diff: {net}). Undo backup: {id}",
    drConfirmScale: "Scale {hours} hour(s) from {old} to {new}? An undo backup will be saved automatically first.",
    drConfirmShift: "Shift hourly deltas inside this range by {shift} h ({hours} hours adjusted, lossless)? An undo backup will be saved automatically first.",
    drConfirmGaps: "Smooth {n} selected gap(s) by inserting interpolated hours? Total sum stays unchanged.",
    repGenerating: "Generating report...",
    repDownloadedToast: "Popup blocked — report downloaded as HTML (open & print as PDF).",
    repBlockedTitle: "Popup blocked — report downloaded",
    repBlockedBody: "Your browser blocked opening the report in a new tab, so it was saved to your Downloads folder as {file}. Open that file and choose Print → Save as PDF.",
    repBlockedTip: "Tip: Allow pop-ups for your Home Assistant URL to open reports directly in a new tab.",
    repBlockedOk: "Got it",
    repRanges: {
      this_year: "This year",
      last_year: "Last year",
      this_month: "This month",
      last_month: "Last month",
      last_30_days: "Last 30 days",
      last_12_months: "Last 12 months",
    },
    hintContractExpiringToday: "{type} contract ends today →",
    hintContractExpiringOne: "{type} contract ends in 1 day →",
    hintContractExpiring: "{type} contract ends in {d} days →",
    hintContractExpired: "{type} contract expired ({date}) →",
    dcUsingProfile: "Using your unit prices from Historic Costs.",
    dcUsingEnergyDash: "Using the current unit price from your Energy Dashboard.",
    dcUsingAverage: "Using the average unit price derived from your Energy Dashboard costs.",
    dcUsingManual: "Using your manually entered unit price.",
    dcUntrackedRow: "Untracked consumption",
    dcNoPriceHint: "No unit price found in your Energy Dashboard or Historic Costs — enter one above to estimate device costs.",
    dcTableNote: "Consumption costs per device (excluding base fee). Read-only overview — does not change Home Assistant data.",
    dcColDevice: "Device",
    dcColUsage: "Usage",
    dcColCost: "Cost",
    dcColShare: "Share",
    dcEmpty: "No device consumption data found for the selected period.",
    dcPatternAlwaysOn: "Always-on",
    dcPatternNightStandby: "Night standby",
    dcYearlyEst: "est. {v}/yr",
    dcInsightsTitle: "Insights & Saving Tips",
    dcInsightAlwaysOnOne: "Always-on base load (1 device): projected ~{v}/year.",
    dcInsightAlwaysOnMany: "Always-on base load ({n} devices): projected ~{v}/year.",
    dcInsightTrend: "{name} is {pct}% above its own {days}-day average (~+{delta}/month).",
    dcInsightNight: "Night-time standby detected (02:00–05:00): {list}.",
    dcInsightNone: "No unusual trends or night-time standby load detected for this period.",
    dcCompareLabel: "Compare",
    dcCompareOptions: {
      30: "30 days",
      90: "90 days",
      180: "180 days",
      365: "1 year",
    },
    dcFilterLabel: "Filter",
    dcFilterOptions: {
      all: "All",
      always_on: "Always-on",
      night_standby: "Night standby",
      trend: "Notable trend",
    },
    dcSortLabel: "Sort",
    dcSortOptions: {
      cost: "Cost",
      kwh: "Usage",
      trend: "Trend %",
      name: "Name",
    },
    dcViewLabel: "View",
    dcViewDevices: "Devices",
    dcViewAreas: "Areas",
    dcNoArea: "No area",
    dcColArea: "Area",
    dcAreaDevicesOne: "1 device",
    dcAreaDevicesMany: "{n} devices",
    dcAreaAlwaysOnCount: "{n} always-on",
    dcAreaStandbyCount: "{n} night standby",
    dcLoading: "Calculating device costs...",
    dcTipsSoon: "Planned: helpful saving tips (e.g. standby hogs & high-tariff usage) will appear here in a future update.",
    feeTitle: "Base Fees",
    feeSubtitle: "Creates sensors for fixed base fees so they can be included in your Energy Dashboard.",
    feeNativeNote: "Note: Home Assistant is introducing built-in fixed costs (once per period from setup onwards) in January. Use this tool if you want fees spread evenly across every hour (no spike on the 1st), to add past months/years, or to keep a date-range tariff history.",
    feeExternalNote: "Already detected in your Energy Dashboard (managed externally, e.g. by Energy Base Fee): {names}. You do not need to recreate it here.",
    feeAddBtn: "Add base fee",
    feeEmpty: "No base fees configured yet. Click 'Add base fee' to track fixed daily, monthly, or yearly charges for electricity, gas, water, or heat.",
    feeName: "Name",
    feeNamePlaceholder: "e.g. Electricity base fee",
    feeType: "Energy type",
    feeGasUnit: "Gas unit",
    feeGasUnits: { "m³": "m³ (Volume)", "kWh": "kWh (Energy)" },
    feeGasUnitHint: "Choose kWh if your existing gas meter in the Energy Dashboard measures in kWh. Uses device_class: energy to avoid HA unit warnings.",
    feeAmountRequired: "Please enter a fee amount for every period.",
    feeBookingMode: "How to book",
    feeEnergyTypes: { electricity: "Electricity (kWh)", gas: "Gas (m³)", water: "Water (m³)", heat: "Heat (kWh)" },
    feeBookingModes: { pro_rata: "Spread evenly over every hour", lump_sum: "Book at the start of each cycle (e.g. every 1st of the month)" },
    feeBookingHint: "Tip: Spreading evenly avoids a cost spike on the 1st of every month.",
    feeCycles: { daily: "Daily", monthly: "Monthly", yearly: "Yearly" },
    feePeriods: "Fee periods",
    feeAddPeriod: "Add period",
    feeStart: "Valid from",
    feeEnd: "Valid until",
    feeEndHint: "Leave \"Valid until\" empty for an ongoing fee.",
    feeAmount: "Amount",
    feeCycle: "Cycle",
    feeSaveBtn: "Save base fee",
    feeCancelBtn: "Cancel",
    feeSaved: "Base fee saved.",
    feeEditBtn: "Edit",
    feeLinked: "Linked in Energy Dashboard",
    feeNotLinked: "Not yet linked",
    openEnergySettingsBtn: "Open Energy Dashboard settings",
    goToBaseFeesBtn: "Go to Base Fees",
    feeUnlinkedBannerOne: "1 base fee is not yet linked in your Energy Dashboard: {names}.",
    feeUnlinkedBannerMany: "{n} base fees are not yet linked in your Energy Dashboard: {names}.",
    feeLinkInstruction: "Add both sensors above as a separate consumption entry with 'Use an entity tracking the total costs' in your Energy Dashboard.",
    feePreviewBtn: "Calculate preview",
    feeWriteBtn: "Add past costs",
    feeConfirmWrite: "Save {hours} hourly base fee entries ({cost})? A statistics backup will be saved first.",
    feeConfirmDelete: "Delete base fee '{name}' and remove its two sensors?",
    feePreviewRange: "Preview: {range} ({duration}) · total {cost}",
    feePreviewChange: " · difference to previous: {adj}",
    feeDurHours: "{n} h",
    feeDurDays: "{n} days",
    feeDurDayOne: "1 day",
    feeDurMonths: "{n} months",
    feeDurMonthOne: "1 month",
    feeDurYears: "{n} years",
    feeDurYearOne: "1 year",
    feeMissingHours: "Warning: {n} hours have no fee period configured — saving is blocked.",
    feeWritten: "Saved {hours} hours ({cost}). Backup: {id}",
    feeActiveNow: "Active",
    feeSensorsLabel: "Sensors",
    confirmFix: "Fix {n} selected issues? An undo backup will be saved automatically first.",
    confirmUndo: "Undo entry {id}? The affected energy data will be restored.",
    mrdTitle: "Meter Reading Reconciliation",
    mrdSubtitle: "Compare a real reading from your physical electricity, gas, or water meter against Home Assistant and book any missing or excess consumption cleanly into long-term statistics.",
    mrdSensorLabel: "Sensor",
    mrdDateLabel: "Reading date",
    mrdHourLabel: "Hour",
    mrdValueLabel: "Physical meter reading",
    mrdValuePlaceholder: "e.g. 14520.5",
    mrdRefLabel: "Comparison basis",
    mrdRefState: "Auto (sensor reading / state)",
    mrdRefSum: "Statistics sum (sum)",
    mrdModeLabel: "Correction mode",
    mrdModeSingle: "Single adjustment at this date",
    mrdModeSpread: "Spread evenly over period",
    mrdSpreadStartLabel: "Distribute from date",
    mrdPreviewBtn: "Check & preview",
    mrdApplyBtn: "Apply correction",
    mrdConfirmApply: "Adjust long-term statistics by {diff} {unit} across {hours} hour(s)? An undo backup will be saved automatically first.",
    mrdKpiReal: "Physical reading",
    mrdKpiHa: "Home Assistant",
    mrdKpiDiff: "Difference",
    mrdMissing: "missing in HA",
    mrdExcess: "too much in HA",
    mrdMatch: "Matches Home Assistant",
    mrdBasisState: "Basis: sensor state",
    mrdBasisSum: "Basis: statistics sum",
    mrdPreviewSummary: "Planned adjustment: {diff} {unit} across {hours} hour(s)",
    mrdPreviewPerHour: " ({per}/h)",
    mrdPreviewTarget: "Matched recorded hour: {ts}",
    mrdPreviewBoth: "Recorded at that hour — state: {st} · sum: {sm}",
    mrdNoDiffNote: "No adjustment needed — Home Assistant already matches this reading.",
    mrdNote: "Only long-term statistics (sum) are adjusted; your live sensor state stays untouched. An automatic backup is created before every change. Your calibrated utility meter reading is always authoritative for billing.",
    mrdSaveRefBtn: "Save as reference",
    mrdDriftTitle: "Drift & Calibration Check",
    mrdDriftSub: "Save a physical meter reading above to track long-term drift against Home Assistant. Your calibrated utility meter is always authoritative. Alert threshold: {t} % (0 = off, configurable in Settings).",
    mrdDriftEmpty: "No reference readings saved yet. Enter a meter reading above and click \"Save as reference\".",
    mrdDriftColSensor: "Sensor",
    mrdDriftColRef: "Reference reading",
    mrdDriftColHa: "HA at date",
    mrdDriftColDiff: "Drift",
    mrdDriftColProjected: "Est. meter now",
    mrdDriftColStatus: "Status",
    mrdDriftStatusOk: "OK",
    mrdDriftStatusAlert: "Drift alert",
    mrdDriftStatusMissing: "No data",
    mrdDriftSaved: "Reference reading saved for drift tracking.",
    mrdDriftDeleted: "Reference reading removed.",
    mrdDriftDeleteConfirm: "Remove saved reference reading for {name}?",
    hintDriftOne: "1 sensor exceeds drift threshold →",
    hintDriftMany: "{n} sensors exceed drift threshold →",
    mrdDone: "Adjusted {hours} hour(s) by {diff} {unit}. Backup: {id}",
    mrdGoBackups: "Open Backups & Undo →",
    mrdEnterValue: "Please enter a valid numeric meter reading.",
    orphTitle: "Orphaned Recorder Statistics",
    orphSub: "Find and permanently delete statistics left behind by removed sensors. Sensors still used in the Energy Dashboard, live states, or the Entity Registry are automatically protected.",
    orphWarn: "Warning: Deleting orphaned statistics removes their long-term and short-term rows permanently (no Undo backup). Create a Home Assistant backup first.",
    orphScanBtn: "Scan statistics",
    orphIncludeExt: "Show external statistics (non-recorder)",
    orphKpiCount: "Orphaned IDs",
    orphKpiLtRows: "Long-term rows",
    orphKpiStRows: "Short-term rows",
    orphKpiProtected: "Protected active IDs",
    orphAck: "I have a backup or I am sure these statistics are no longer needed.",
    orphDeleteBtn: "Delete selected ({n})",
    orphEmpty: "No orphaned statistics found.",
    orphNoneYet: "Click \"Scan statistics\" to inspect your Recorder database.",
    orphSelectAll: "Select all",
    orphSelectNone: "Select none",
    orphColId: "Statistic ID",
    orphColSource: "Source",
    orphColUnit: "Unit",
    orphColLt: "Long-term",
    orphColSt: "Short-term",
    orphColRange: "Range",
    orphDeletedToast: "Deleted {n} orphaned statistic(s). Skipped protected: {p}.",
    orphConfirm: "Permanently delete {n} selected statistic(s) from Home Assistant Recorder? This cannot be undone.",
  },
  de: {
    title: "Energy Dashboard Toolbox",
    subtitle: "Zentraler Werkzeugkasten für das Home-Assistant-Energiedashboard – Statistiken, Reparaturen, Kosten & Tarife",
    openHaMenu: "Home-Assistant-Menü öffnen",
    alphaBadge: "BETA",
    tabs: {
      overview: "Übersicht",
      spike_cleaner: "Statistik-Bereinigung",
      overtracking: "Übererfassung beheben",
      meter_replace: "Zählerwechsel",
      meter_reading: "Zählerstands-Abgleich",
      data_repair: "Lücken glätten",
      dr_gaps: "Lücken glätten",
      dr_scale: "Faktor-Korrektur",
      dr_shift: "Zeitversatz",
      cost_backfill: "Historische Kosten",
      device_costs: "Kostenauswertung",
      bill_check: "Abschlag & Rechnung",
      tariff_sim: "Tarif-Simulator",
      base_fee: "Grundgebühren",
      payback: "Amortisierung",
      backups: "Backups & Undo",
      orphaned_stats: "Verwaiste Statistiken",
      settings: "Einstellungen",
    },
    navGroupRepair: "Reparatur",
    navGroupCosts: "Kosten",
    navGroupSystem: "System",
    kpiSources: "Überwachte Sensoren",
    kpiBackups: "Statistik-Backups",
    kpiIssues: "Hinweise",
    kpiCostMonth: "Stromkosten (dieser Monat)",
    kpiCostMonthLink: "Kostenauswertung →",
    kpiCostCreditShort: "vorauss. +{v} Guthaben",
    kpiCostOwedShort: "vorauss. {v} Nachzahlung",
    kpiCostCheckTariffsLink: "Tarife prüfen →",
    kpiFixLink: "Prüfen & beheben →",
    issuesCountOne: "1 Auffälligkeit",
    issuesCountMany: "{n} Auffälligkeiten",
    hintDupBaseFee: "Doppelte Grundgebühr erkannt ({types}) →",
    dcDupBaseFeeWarn: "Doppelte Grundgebühr erkannt: Home Assistant erfasst native Grundgebühren und zusätzlich ist eine Toolbox-/externe Grundgebühr aktiv. In dieser Ansicht wird nichts doppelt gezählt – bitte prüfe deine Grundgebühren, damit im Energiedashboard nichts zweimal berechnet wird.",
    dcKpiBaseSubNative: "inkl. {fee} nativer HA-Grundgebühr",
    dcKpiBaseSubNativeRecorded: "inkl. {fee} nativer HA-Grundgebühr (erfasst)",
    dcKpiBaseSubNativePartial: "inkl. {fee} nativer HA-Grundgebühr (teilw. geschätzt)",
    dcKpiBaseSubNativeEstimated: "inkl. {fee} nativer HA-Grundgebühr (geschätzt)",
    nativeModeRecorded: "HA erfasst",
    nativeModePartial: "HA teilw. geschätzt",
    nativeModeEstimated: "HA geschätzt",
    hintAnomaliesOne: "1 Auffälligkeit in Statistiken →",
    hintAnomaliesMany: "{n} Auffälligkeiten in Statistiken →",
    hintFeesOne: "1 Grundgebühr nicht verknüpft →",
    hintFeesMany: "{n} Grundgebühren nicht verknüpft →",
    hintOverOne: "1 Stunde mit Übererfassung →",
    hintOverMany: "{n} Stunden mit Übererfassung →",
    healthTitle: "Energiedashboard-Übersicht",
    colCategory: "Kategorie",
    colCount: "Sensoren",
    colAffected: "Betroffen",
    colStatistic: "Sensor",
    colUnit: "Einheit",
    colCost: "Kostenerfassung",
    colStatus: "Status",
    yes: "Konfiguriert",
    no: "Fehlt",
    notConfigured: "Nicht konfiguriert",
    statusOk: "OK",
    statusWarning: "Warnung",
    statusInfo: "Hinweis",
    categories: {
      grid_from: "Strombezug",
      grid_to: "Einspeisung",
      solar: "Solar",
      battery: "Batterie",
      gas: "Gas",
      water: "Wasser",
      heat: "Wärme / Fernwärme",
      device_consumption: "Einzelgeräte (Strom)",
      device_consumption_gas: "Einzelgeräte (Gas)",
      device_consumption_water: "Einzelgeräte (Wasser)",
      device_consumption_heat: "Einzelgeräte (Wärme)",
    },
    strategies: {
      remove_spike: "Fehlmessung entfernen (auf 0 setzen)",
      interpolate: "Mit Durchschnitt der Nachbarstunden ersetzen",
      accept_reset: "Zählerwechsel / Neustart akzeptieren",
    },
    modules: {
      manual: "Manuell",
      spike_cleaner: "Statistik-Bereinigung",
      overtracking: "Übererfassung beheben",
      meter_replace: "Zählerwechsel",
      meter_reading: "Zählerstands-Abgleich",
      data_repair: "Lücken glätten",
      dr_gaps: "Lücken glätten",
      dr_scale: "Faktor-Korrektur",
      dr_shift: "Zeitversatz",
      cost_backfill: "Historische Kosten",
      device_costs: "Kostenauswertung",
      bill_check: "Abschlag & Rechnung",
      tariff_sim: "Tarif-Simulator",
      base_fee: "Grundgebühren",
    },
    actions: {
      manual_snapshot: "Stand gesichert",
      remove_spike: "Fehlmessung entfernt",
      interpolate: "Aus Nachbarstunden ersetzt",
      accept_reset: "Reset akzeptiert",
      shift_next_hour: "Mit Folgestunde ausgeglichen",
      cost_backfill: "Historische Kosten aktualisiert",
      merge_history: "Zählerverlauf übernommen",
    },
    otTitle: "Übererfassung beheben",
    otScope: "Vergleicht jede Stunde deinen Hauptzähler (Strombezug) mit der Summe aller Einzelgeräte (Abweichungen ab {min} kWh).",
    otIntro: "Findet Stunden, in denen deine Einzelgeräte zusammen mehr Strom melden als dein Hauptzähler (der graue Balken nach unten im Energiedashboard). Beim Beheben wird die Differenz sauber zwischen der Stunde und der Folgestunde ausgeglichen – es geht keine einzige kWh verloren.",
    otScanBtn: "Übererfassung prüfen",
    otFound: "Stunden mit Übererfassung gefunden in",
    otAllClean: "Keine Übererfassung gefunden – alle Stunden passen sauber zusammen.",
    otApplyBtn: "Ausgewählte ausgleichen (mit Backup)",
    otConfirm: "{n} ausgewählte Stunden sauber mit der Folgestunde ausgleichen? Vorher wird automatisch ein Statistik-Backup abgelegt.",
    otApplied: "{n} Stunden ausgeglichen. Backup: {id}",
    otColGrid: "Hauptzähler",
    otColDevices: "Geräte gesamt",
    otColOver: "Übererfassung",
    otColTopDev: "Größter Verbraucher",
    otColHint: "Einschätzung",
    otShiftLikely: "Wahrscheinlich Zeitversatz",
    otCheckDouble: "Steckdose prüfen",
    otOverviewRow: "Übererfassung (Abgleich)",
    otNotScanned: "Noch nicht geprüft",
    mrTitle: "Zählerwechsel",
    mrSubtitle: "Überträgt den kompletten Verlauf eines alten oder defekten Zählers / einer Steckdose nahtlos in den neuen Sensor – ohne Abriss oder Sprung im Energiedashboard.",
    mrOldLabel: "Alter Sensor (Quelle)",
    mrNewLabel: "Neuer Sensor (Ziel)",
    mrSelectPlaceholder: "— Bitte auswählen —",
    mrEnergyTag: "Energiedashboard",
    mrPreviewBtn: "Prüfen & Vorschau",
    mrApplyBtn: "Verlauf übernehmen (mit Backup)",
    mrOldRange: "Alter Sensor",
    mrNewRange: "Neuer Sensor",
    mrCopyLabel: "Stunden zum Kopieren",
    mrShiftLabel: "Nahtloser Offset",
    mrShiftHours: "(bei {n} Std. des neuen Sensors)",
    mrGapNote: "Lücke zwischen altem und neuem Sensor: {h} Std.",
    mrOverlapNote: "Überschneidung erkannt: {h} Std. des alten Sensors nach dem Start des neuen werden übersprungen.",
    mrLargeOverlapWarn: "Achtung: Beide Sensoren liefen {h} Std. parallel. Das deutet meist auf zwei verschiedene Geräte hin – nicht auf einen Zählerwechsel.",
    mrLargeOverlapConfirm: "Ich habe beide Sensoren geprüft und bestätige, dass es sich um einen echten Zählerwechsel handelt.",
    mrNoOverlap: "Saubere Übergabe – keine Überschneidung.",
    mrOldStillLinked: "Hinweis: Der alte Sensor ist noch im Energiedashboard eingetragen. Ersetze ihn nach der Übernahme in den Energiedashboard-Einstellungen durch den neuen Sensor.",
    mrSameError: "Alter und neuer Sensor müssen unterschiedlich sein.",
    mrUnitError: "Unvereinbare Einheiten ({u1} vs. {u2}). Bitte zwei Energie- oder zwei Volumensensoren wählen.",
    mrNoOldStats: "Für den alten Sensor wurden keine Langzeitstatistiken gefunden.",
    mrNoNewStats: "Für den neuen Sensor wurden keine Langzeitstatistiken gefunden.",
    mrNoDataBefore: "Der alte Sensor hat keine Daten vor dem Start des neuen Sensors. Vielleicht sind Quelle und Ziel vertauscht?",
    mrSwapBtn: "Sensoren tauschen",
    bcTitle: "Abschlag & Rechnung",
    bcSubtitle: "Verfolge deinen monatlichen Abschlag samt Guthaben-/Nachzahlungs-Prognose – und prüfe bei Bedarf optional eine echte Rechnung gegen Home Assistant (rein zur Übersicht, verändert keine Daten).",
    bcTypeLabel: "Energieart",
    bcTypes: { electricity: "Strom", gas: "Gas", water: "Wasser", heat: "Wärme" },
    bcNotConfigured: "Für {type} ist im Energiedashboard noch keine Quelle eingerichtet.",
    bcKpiForecast: "Kosten-Prognose (inkl. Grundgebühr)",
    bcKpiForecastNoBase: "Kosten-Prognose (ohne Grundgebühr)",
    bcKpiActualTotal: "Gesamtkosten (inkl. Grundgebühr)",
    bcKpiActualTotalNoBase: "Gesamtkosten (ohne Grundgebühr)",
    bcKpiBaseSub: "inkl. {fee} Grundgebühr",
    bcKpiRangeSub: "{start} – {end} · ca. {usage}",
    bcForecastSeasonal: "Basis: saisonal (Vorjahr)",
    bcForecastLinear: "Basis: linear",
    silentTitle: "Stiller Sensor- & Preis-Wächter",
    silentHintOne: "1 Sensor / Preis-Sensor auffällig →",
    silentHintMany: "{n} Sensoren / Preis-Sensoren auffällig →",
    silentReasonUnavailable: "Nicht verfügbar",
    silentReasonUnknown: "Unbekannt",
    silentReasonStale: "Seit {dur} keine neuen Daten",
    silentReasonPriceUnavail: "Preis-Sensor nicht verfügbar",
    silentReasonPriceZero: "Preis-Sensor ist 0",
    setStaleSensorHours: "Warnung bei fehlenden Daten nach (Std., 0 = aus)",
    obTitle: "Erste Schritte",
    obSubtitle: "Alles freiwillig – die Toolbox funktioniert sofort mit deinen Energiedashboard-Daten. Diese kurzen Schritte machen die Auswertung komplett:",
    obDismiss: "Checkliste ausblenden",
    obShowToggle: "„Erste Schritte“-Checkliste auf der Übersicht anzeigen (solange Punkte offen sind)",
    obEmptyTitle: "Noch keine Energiequellen gefunden",
    obEmptyText: "Lege zuerst mindestens einen Strom-, Gas-, Wasser- oder Solarsensor im Home-Assistant-Energiedashboard an – danach füllt sich hier alles automatisch.",
    obStepSources: "Home-Assistant-Energiedashboard verbunden",
    obStepSourcesBtn: "Energiedashboard öffnen →",
    obStepScan: "Ersten Statistik-Check ausführen",
    obStepScanBtn: "Jetzt prüfen →",
    obStepBaseFee: "Grundgebühr hinterlegen (optional, für vollständige Gesamtkosten)",
    obStepBaseFeeBtn: "Grundgebühren →",
    obStepTariff: "Monatlichen Abschlag oder aktuellen Tarif eintragen (optional)",
    obStepTariffBtn: "Abschlag →",
    obStepTariffBtn2: "Tarife →",
    bcKpiPrepay: "Abschläge im Zeitraum",
    bcKpiPrepaySub: "{m} Monate × {v}",
    bcKpiPrepayNone: "Noch nicht hinterlegt",
    bcKpiResultNeutral: "Guthaben / Nachzahlung",
    bcNoPrepayHint: "Trage unten deinen monatlichen Abschlag ein, damit wir dein Guthaben oder deine Nachzahlung berechnen können.",
    bcInvoiceToggle: "Echte Rechnung gegenprüfen (optional)",
    bcKpiCredit: "Vorauss. Guthaben",
    bcKpiOwed: "Vorauss. Nachzahlung",
    bcKpiCreditActual: "Guthaben",
    bcKpiOwedActual: "Nachzahlung",
    bcKpiRecommended: "Empfohlen: ~{v}/Monat",
    bcKpiRecBasisWithBase: "Basis: {m} Monate (inkl. Grundgebühr)",
    bcKpiRecBasisNoBase: "Basis: {m} Monate (ohne Grundgebühr)",
    bcMonthlyPlaceholder: "z. B. 85,00",
    bcDisclaimer: "Hinweis: Alle Prognosen und Empfehlungen sind unverbindliche Schätzwerte auf Basis deiner Home-Assistant-Statistiken – maßgeblich sind immer Zählerstände und Abrechnung deines Energieversorgers.",
    bcAddBtn: "+ Zeitraum anlegen",
    bcSavedTitle: "Gespeicherte Zeiträume",
    bcEmptyList: "Noch keine Zeiträume gespeichert. Klicke auf „+ Zeitraum anlegen“, um deinen monatlichen Abschlag einzutragen oder eine Rechnung zu prüfen.",
    bcColType: "Art",
    bcColPeriod: "Zeitraum",
    bcColPrepay: "Abschlag",
    bcColInvoiceShort: "Rechnung",
    bcColActions: "Aktionen",
    bcEditBtn: "Bearbeiten",
    bcDeleteBtn: "Löschen",
    bcCancelBtn: "Abbrechen",
    bcConfirmDelete: "Diesen gespeicherten Zeitraum löschen?",
    bcDeletedToast: "Gespeicherter Zeitraum gelöscht.",
    bcFormTitleNew: "Neuer Zeitraum",
    bcFormTitleEdit: "Zeitraum bearbeiten",
    fbMenu: "Feedback & Fehler",
    fbTitle: "Feedback, Wünsche & Fehlerberichte",
    fbSubtitle: "Einen Fehler entdeckt oder eine Idee für die Energy Dashboard Toolbox? Wähle einfach den passenden Weg:",
    fbBugBtn: "Fehler melden (GitHub)",
    fbFeatureBtn: "Wunsch / Idee vorschlagen (GitHub)",
    fbForumBtn: "Im simon42-Forum diskutieren",
    fbForumUrl: "https://community.simon42.com/t/alpha-tester-gesucht-energy-dashboard-toolbox-alles-rund-ums-energiedashboard-in-einem-panel/98495",
    fbCloseBtn: "Schließen",
    tsTitle: "Tarif-Simulator",
    tsSubtitle: "Simuliert einen Vergleichstarif (Einheitspreis oder Tag-/Nachttarif HT/NT) auf Basis deines echten Stundenverlaufs in Home Assistant – rein zur Übersicht.",
    tsRanges: {
      last_12_months: "Letzte 12 Monate",
      this_year: "Dieses Jahr",
      last_year: "Letztes Jahr",
      last_30_days: "Letzte 30 Tage",
    },
    tsUnitPriceLabel: "Arbeitspreis ({cur}/{unit})",
    tsBaseFeeLabel: "Grundgebühr ({cur}/Monat)",
    tsHtNtToggle: "Tag-/Nachttarif (HT/NT, optional)",
    tsOffPeakPriceLabel: "Nachttarif / NT-Preis ({cur}/{unit})",
    tsOffPeakStartLabel: "NT ab (Uhr)",
    tsOffPeakEndLabel: "NT bis (Uhr)",
    tsCalcBtn: "Tarif simulieren",
    tsCalculating: "Wird simuliert...",
    tsKpiCurrent: "Aktuelle Kosten (HA)",
    tsKpiAlt: "Vergleichstarif",
    tsKpiSavings: "Ersparnis bei Wechsel (simuliert)",
    tsKpiExtra: "Mehrkosten bei Wechsel (simuliert)",
    tsKpiYearly: "Hochgerechnet: {v}/Jahr",
    tsKpiYearlyCheaper: "ca. {v}/Jahr günstiger",
    tsKpiYearlyMore: "ca. {v}/Jahr teurer",
    tsNoOfferTitle: "Vergleichsangebot",
    tsNoOfferSub: "Noch kein Vergleichsangebot angelegt",
    tsNoOfferHint: "Angebot anlegen oder auswählen",
    tsKpiBaseSub: "inkl. {fee} Grundgebühr",
    tsKpiAvgSub: "Ø {v}/{unit}",
    tsKpiSplitSub: "HT: {ht} · NT: {nt}",
    tsHintEnter: "Gib oben einen Vergleichs-Arbeitspreis ein und klicke auf „Tarif simulieren“.",
    tsMonthlyToggle: "Monatsvergleich",
    tsColCurrent: "Aktuell",
    tsColAlt: "Vergleich",
    tsColDiff: "Differenz",
    tsDisclaimer: "Hinweis: Simulationen sind unverbindliche Schätzwerte auf Basis deiner aufgezeichneten Home-Assistant-Statistiken.",
    tsAddBtn: "+ Tarif hinzufügen",
    tsSavedTitle: "Gespeicherte Vergleichstarife",
    tsEmptyList: "Noch keine Vergleichstarife gespeichert. Klicke auf „+ Tarif hinzufügen“, um mehrere Anbieter direkt nebeneinander zu vergleichen.",
    tsNameLabel: "Anbieter / Tarifname",
    tsNamePlaceholder: "z. B. Anbieter A – Ökostrom 12",
    tsNamePlaceholderCurrent: "z. B. Aktueller Anbieter",
    tsFormTitleNew: "Neues Vergleichsangebot",
    tsFormTitleEdit: "Vergleichsangebot bearbeiten",
    tsFormTitleCurrentNew: "Aktueller Tarif",
    tsFormTitleCurrentEdit: "Aktuellen Tarif bearbeiten",
    tsColName: "Tarif",
    tsColTariff: "Konditionen",
    tsColTotal: "Gesamtkosten",
    tsColYearlyDiff: "Diff. / Jahr",
    tsBestBadge: "Günstigster",
    tsCurrentBadge: "Aktuell",
    tsIsCurrentLabel: "Das ist mein aktueller Tarif (als Vergleichsbasis nutzen)",
    tsTermLabel: "Vertragslaufzeit (Monate, optional)",
    tsBonusLabel: "Einmaliger Bonus ({cur}, optional)",
    tsValidFromLabel: "Gültig ab (optional)",
    tsValidToLabel: "Gültig bis (optional)",
    tsKpiCurrentRef: "Aktueller Tarif: {name}",
    tsKpiEffMonthly: "Effektiv: {v}/Mon.",
    tsKpiBonusSub: "inkl. −{v} Bonus (anteilig)",
    tsColEffMonthly: "Eff. / Mon.",
    tsTermShort: "{n} Mon.",
    tsNoCurrentHint: "Tipp: Markiere deinen aktuellen Tarif als „aktueller Tarif“ für einen fairen Vergleich inkl. Grundgebühr – sonst werden die aufgezeichneten HA-Kosten genutzt.",
    tsSaveBtn: "Speichern & vergleichen",
    tsSavedToast: "Vergleichstarif gespeichert.",
    tsDeletedToast: "Vergleichstarif gelöscht.",
    tsConfirmDelete: "Diesen gespeicherten Tarif löschen?",
    tsKpiCurrentWithBase: "Aktuelle Kosten (inkl. Grundgebühr)",
    tsKpiCurrentNoBase: "Aktuelle Kosten (ohne Grundgebühr)",
    bcFrom: "Von",
    bcUntil: "Bis",
    bcMonthlyLabel: "Monatlicher Abschlag ({cur}/Monat)",
    bcInvUsageLabel: "Abgerechneter Verbrauch ({unit}, optional)",
    bcInvTotalLabel: "Rechnungsbetrag ({cur} inkl. Grundgebühr, optional)",
    bcInvUnitPriceLabel: "Vertrags-Arbeitspreis ({cur}/{unit}, optional)",
    bcInvBaseFeeLabel: "Vertrags-Grundgebühr ({cur}/Monat, optional)",
    bcMathOk: "Rechnungs-Plausibilität OK: Verbrauch × Arbeitspreis + Grundgebühr = {expected} (Diff.: {diff}).",
    bcMathDiff: "Unterschied bei der Rechnungssumme: Laut deinen Angaben ergibt Verbrauch × Arbeitspreis + Grundgebühr {expected}, eingetragen sind aber {total} (Unterschied: {diff}). Prüfe am besten zuerst Tippfehler, brutto/netto (MwSt.), Boni oder weitere Gebühren auf der Rechnung.",
    bcSaveBtn: "Speichern & berechnen",
    bcSavedToast: "Rechnungsabgleich gespeichert.",
    bcCompareTitle: "Rechnung vs. Home Assistant",
    bcColMetric: "Kennzahl",
    bcColInvoice: "Rechnung",
    bcColHa: "Home Assistant",
    bcColDiff: "Abweichung",
    bcRowUsage: "Verbrauch ({unit})",
    bcRowCost: "Gesamtkosten ({cur})",
    bcRowAvgPrice: "Ø Preis ({cur}/{unit})",
    bcHints: {
      aligned: "Home Assistant liegt innerhalb von ±2 % an der Rechnung – Zähler und Preis sind stimmig.",
      missing_base_fee: "Home Assistant liegt unter der Rechnung und für diesen Zeitraum ist keine Grundgebühr erfasst.",
      ha_lower: "Die Kosten in Home Assistant liegen unter der Rechnung. Häufige Gründe: fehlender Verbrauch (ggf. Zählerstands-Abgleich prüfen), abweichender Arbeitspreis oder fehlende Grundgebühr.",
      ha_higher: "Home Assistant liegt über der Rechnung. Prüfe Arbeitspreis oder Statistik-Bereinigung.",
    },
    bcPeriodProgress: "Basis: {elapsed} von {total} Tagen (auf den gesamten Zeitraum hochgerechnet).",
    mrConfirm: "{copied} Stunden vom alten in den neuen Sensor kopieren und {shifted} vorhandene Stunden um +{offset} {unit} anheben? Vorher wird automatisch ein Statistik-Backup abgelegt. Der alte Sensor selbst bleibt unverändert.",
    mrDone: "{copied} Stunden übernommen und {shifted} Stunden verschoben (+{offset} {unit}). Backup: {id}",
    mrNoSources: "Noch keine Energie- oder Volumenstatistiken gefunden.",
    mrLoading: "Sensoren werden geladen...",
    noIssues: "Keine Auffälligkeiten gefunden.",
    scanTitle: "Statistik-Bereinigung",
    scanSubtitle: "Geprüft werden alle Sensoren aus deinem Energiedashboard (Strombezug, Einspeisung, Solar, Batterie, Gas, Wasser & Einzelgeräte).",
    scanScopeLabel: "Geprüft wird auf",
    scanScopeFrom: "ab",
    scanScopeExcluded: "{n} ausgeschlossen",
    scanScopeNone: "Alle Prüfungen sind in den Einstellungen deaktiviert.",
    scanIntro: "Sucht in deiner gesamten Vergangenheit nach ungewöhnlichen Werten wie plötzlichen Sprüngen, kurzem Zurückfallen auf 0 oder Rückwärtssprüngen. Beim Prüfen wird noch nichts verändert.",
    scanBtn: "Daten prüfen",
    rescanBtn: "Erneut prüfen",
    scanning: "Wird geprüft...",
    strategyLabel: "Korrektur",
    typeFilterLabel: "Typ",
    typeFilterAll: "Alle",
    applySelected: "Ausgewählte korrigieren (mit Backup)",
    ignoreSelected: "Ausgewählte ignorieren",
    ignoredTitle: "Ignorierte Einträge",
    unignoreSelected: "Ausgewählte wieder anzeigen",
    ignoredToast: "{n} Einträge ignoriert. Sie zählen nicht mehr als Hinweis.",
    unignoredToast: "{n} Einträge wieder freigegeben – Liste wurde aktualisiert.",
    fixAppliedToast: "{n} Einträge korrigiert (Backup: {id}) – Liste wird aktualisiert...",
    updateStateLabel: "Falschen Zählerstand ebenfalls korrigieren",
    foundAnomalies: "Auffälligkeiten gefunden in",
    selectAllTitle: "Alle auswählen / abwählen",
    lastScanned: "Zuletzt geprüft",
    scanStaleHint: "(älter als {days} Tage – am besten kurz erneut prüfen)",
    confirmFixStale: "Die letzte Prüfung stammt vom {date}. Es werden nur Werte korrigiert, die aktuell tatsächlich noch fehlerhaft sind (vorher wird eine Sicherung abgelegt).\n\nTrotzdem {n} ausgewählte Einträge korrigieren?",
    statsUnit: "Sensoren",
    allClean: "Keine Probleme gefunden – alle geprüften Sensoren sehen gut aus.",
    anomalyTypes: {
      negative_jump: "Rückwärtssprung",
      zero_drop: "Kurz auf 0 gefallen",
      threshold_exceeded: "Zu hoher Stundenwert",
      outlier: "Ungewöhnlich hoher Wert",
    },
    backupsTitle: "Statistik-Backups & Undo",
    backupsNote: "Jede Änderung an deinen Energiedaten wird hier festgehalten, damit du sie jederzeit rückgängig machen kannst. Dies ersetzt kein vollständiges Home-Assistant-Backup.",
    openHaBackupsBtn: "Home-Assistant-Backup öffnen",
    createBackupBtn: "Aktuellen Stand sichern",
    creatingBackup: "Wird gespeichert...",
    backupCreated: "Stand gesichert: {id} ({n} Sensoren)",
    noBackups: "Noch keine Einträge vorhanden. Vor jeder Änderung wird hier automatisch eine Sicherung abgelegt – oder sichere den aktuellen Stand über den Button rechts.",
    haBackupsTitle: "Vorhandene Home-Assistant-Backups",
    haBackupsEmpty: "Keine Home-Assistant-Backups gefunden (oder Backup-API nicht verfügbar).",
    colName: "Name",
    colSource: "Quelle",
    colSize: "Größe",
    srcToolbox: "Energy Toolbox",
    srcHa: "Home Assistant",
    colCreated: "Erstellt",
    colTime: "Zeitpunkt",
    colState: "Zählerstand",
    colSum: "Gesamtverbrauch",
    colAdjustment: "Korrektur",
    colDelta: "Sprung",
    loadingDetails: "Einträge werden geladen...",
    noDetails: "Keine Einträge in diesem Zwischenstand vorhanden.",
    colModule: "Typ",
    colStrategy: "Aktion",
    colEntries: "Einträge",
    undoBtn: "Rückgängig",
    deleteBtn: "Löschen",
    confirmDelete: "Eintrag {id} endgültig löschen?",
    snapshotBadge: "Zwischenstand",
    reverted: "Rückgängig gemacht",
    active: "Aktiv",
    saveBtn: "Einstellungen speichern",
    saved: "Einstellungen gespeichert.",
    lookbackDays: "Prüfzeitraum (Tage, 0 = alles)",
    retentionCount: "Max. Statistik-Backups (0 = unbegrenzt)",
    retentionDays: "Statistik-Backups aufheben (Tage, 0 = dauerhaft)",
    setSecCleanup: "Statistik-Bereinigung",
    setSecOvertracking: "Übererfassung beheben",
    setSecHints: "Hinweise & Benachrichtigungen",
    setSecBackups: "Statistik-Backups",
    setSecDisplay: "Darstellung",
    setStaleDays: "Hinweis bei alter Prüfung ab (Tage, 0 = aus)",
    setOutlierMin: "Mindestwert für „Ungewöhnlich hohe Werte“ (Einheit/Std.)",
    setDetectNeg: "Auf Rückwärtssprünge prüfen",
    setDetectZero: "Auf kurzes Zurückfallen auf 0 prüfen",
    setDetectOutlier: "Auf ungewöhnlich hohe Werte prüfen",
    setExcluded: "Sensoren von der Prüfung ausschließen",
    setExcludedNone: "keine ausgewählt",
    setExcludedCount: "{n} ausgeschlossen",
    setOtMin: "Mindestabweichung melden ab (kWh, 0 = alle)",
    setDriftPct: "Zähler-Drift-Warnung ab (%, 0 = aus)",
    setStartupRem: "Beim Neustart erinnern, falls eine Grundgebühr nicht verknüpft ist",
    setMoodRed: "Rotes Symbol ab (Hinweise)",
    setShowIds: "Technische Sensor-IDs klein unter dem Klarnamen anzeigen",
    setStorageInfo: "Aktuell belegter Speicherplatz der Statistik-Backups: {size}",
    setResetBtn: "Standardwerte wiederherstellen",
    setResetConfirm: "Alle Einstellungen auf die Standardwerte zurücksetzen?",
    setResetDone: "Standardwerte wiederhergestellt.",
    costRoadmapTitle: "Historische Kosten",
    costSubtitle: "Berechnet vergangene Strom-, Gas- oder Wasserkosten anhand von Preiszeiträumen neu (nur Arbeitspreis / Verbrauchspreis – keine Grundgebühr).",
    costAddBtn: "Preishistorie anlegen",
    costEmpty: "Noch keine Preishistorie angelegt. Klicke auf „Preishistorie anlegen“, um vergangene Preise für Strombezug, Einspeisung, Gas oder Wasser nachzutragen oder zu korrigieren.",
    costNoSources: "Noch keine Energie- oder Volumenstatistik gefunden. Hinterlege im Energiedashboard zuerst einen aktuellen Arbeitspreis, damit Home Assistant ab heute mitrechnet.",
    costNoCostHint: "Für diese Quelle ist im Energiedashboard noch kein aktueller Arbeitspreis hinterlegt. Richte ihn dort zuerst ein, damit Home Assistant ab heute mitrechnet – danach kannst du hier die Vergangenheit nachtragen.",
    costDeleteBtn: "Eintrag löschen",
    costOtherCategory: "Weiterer Sensor",
    costNamePlaceholder: "z. B. Stromtarif Haushalt",
    costSourceLabel: "Energiequelle",
    costCostSensorLabel: "Kostensensor",
    costPriceLabel: "Arbeitspreis",
    costEndLabel: "Gültig bis (leer = unendlich)",
    costPricePeriods: "Preiszeiträume",
    costOffPeakToggle: "Nachttarif (HT/NT)",
    costOffPeakPrice: "Nachttarif-Preis",
    costOffPeakFrom: "Von",
    costOffPeakUntil: "Bis",
    costSaveBtn: "Speichern",
    costSaved: "Preishistorie gespeichert.",
    costConfirmDelete: "Nur den Eintrag „{name}“ löschen? Deine bereits gespeicherten Energiedaten in Home Assistant bleiben dabei unverändert.",
    costActivePrice: "Aktueller Preis",
    costPreviewSummary: "Vorschau: {hours} Std. · {energy} · alt {old} → neu {new} (Differenz {diff})",
    costMissingHours: "Warnung: {n} Std. sind durch keinen Preiszeitraum abgedeckt – Speichern ist gesperrt.",
    costMonthlyTitle: "Monatsübersicht",
    costColMonth: "Monat",
    costColEnergy: "Verbrauch",
    costColOld: "Alte Kosten",
    costColNew: "Neue Kosten",
    costColDiff: "Differenz",
    costApplySelected: "Ausgewählte übernehmen (mit Backup)",
    costConfirmWrite: "Ausgewählte Monate ({n}) übernehmen (Differenz {diff})? Vorher wird automatisch ein Statistik-Backup abgelegt.",
    costWritten: "{hours} Stunden aktualisiert (Differenz {diff}). Backup: {id}",
    costHtNtBadge: "HT/NT",
    costCopyFromFeeBtn: "Zeiträume von Grundgebühr übernehmen",
    feeCopyFromCostBtn: "Zeiträume von Preishistorie übernehmen",
    costCopiedToast: "{n} Zeitraum/Zeiträume übernommen.",
    costBillCheck: "Rechnungs-Check (inkl. Grundgebühr „{name}“): {base} Grundgebühr · gesamt ca. {total}",
    costStep1: "1. Quelle & Kostensensor",
    costStep2: "2. Modus & Zeitraum",
    costStep3: "3. Preiszeiträume",
    costNextBtn: "Weiter →",
    costBackBtn: "← Zurück",
    costDetecting: "Daten werden geprüft...",
    costDetectedSource: "Erste Verbrauchsdaten",
    costDetectedCost: "Erster Kostenwert",
    costNoneFound: "Noch keine",
    costRecBackfill: "Empfehlung: Zwischen deinen ersten Verbrauchsdaten und deinem ersten Kostenwert fehlen noch Kosten – wähle „Fehlende Kosten nachtragen“.",
    costRecFix: "Empfehlung: Deine Kostenstatistik beginnt bereits zusammen mit deinen Verbrauchsdaten – wähle „Bestehenden Zeitraum korrigieren“, falls du einen falschen Preis ändern willst.",
    costModeLabel: "Was möchtest du tun?",
    costModeBackfill: "Fehlende Kosten nachtragen (vor dem ersten Kostenwert)",
    costModeBackfillDesc: "Berechnet alle fehlenden Kosten ab Beginn deiner Verbrauchsdaten bis zum Stichtag.",
    costModeFix: "Bestehenden Zeitraum korrigieren (z. B. falscher Preis / Tarifwechsel)",
    costModeFixDesc: "Berechnet nur den gewählten Zeitraum neu. Alles davor bleibt unverändert; alles danach wird nahtlos verschoben.",
    costRangeStart: "Von (inklusive)",
    costRangeCutoff: "Bis (Stichtag, exklusive)",
    costGapsLabel: "Tage ohne Preis",
    costGapsNone: "Alle Tage im gewählten Zeitraum haben einen Preis.",
    costMissingPriceHint: "Bitte noch einen Arbeitspreis eintragen.",
    costPriceRequired: "Bitte für jeden Zeitraum einen Arbeitspreis eingeben.",
    costRangeCutoff: "Bis (leer = bis heute)",
    costExistingSummary: "Aktuell gespeicherte Zeiträume",
    costBadgeBackfill: "Nachtragen",
    costBadgeFix: "Korrektur",
    dcTitle: "Kostenauswertung",
    dcSubtitle: "Zeigt oben die Gesamtkosten inklusive Grundgebühr direkt auf Basis deines Energiedashboards und darunter die einzelnen Geräte ohne Grundgebühr – rein zur Übersicht.",
    dcKpiTotal: "Gesamtkosten (inkl. Grundgebühr)",
    dcKpiTotalNoBase: "Gesamtkosten (ohne Grundgebühr)",
    dcKpiBaseSub: "davon {fee} Grundgebühr",
    dcAddBaseFeeLink: "Grundgebühr anlegen →",
    dcKpiDevKwh: "Geräteverbrauch",
    dcKpiDevCost: "Gerätekosten (ohne Grundgebühr)",
    dcUntrackedSub: "nicht erfasst: {val}",
    dcRangeLabel: "Zeitraum",
    dcRanges: {
      this_month: "Dieser Monat",
      last_month: "Letzter Monat",
      last_30_days: "Letzte 30 Tage",
      this_year: "Dieses Jahr",
      last_year: "Letztes Jahr",
      all: "Gesamt",
    },
    dcHideZero: "0-kWh-Geräte ausblenden",
    dcFlatPriceLabel: "Arbeitspreis ({cur}/kWh)",
    dcRefreshBtn: "Aktualisieren",
    dcExportCsvBtn: "CSV-Export",
    repBtn: "Bericht / PDF",
    repModalTitle: "Energiebilanz (Druck / PDF)",
    repModalSubtitle: "Erstellt eine saubere, helle A4-Übersicht über Strom, Gas und Wasser – direkt druckbar oder als PDF speicherbar.",
    repRangeLabel: "Zeitraum",
    repOpenBtn: "Druckansicht / PDF öffnen",
    pbDevTitle: "Geräte-Austausch-Rechner",
    pbDevSubtitle: "Prüfe, ob sich der Austausch eines vorhandenen Geräts wirklich rechnet – direkt auf Basis seines echten Jahresverbrauchs und deines Strompreises.",
    pbAddBtn: "+ Berechnung anlegen",
    pbEmptyList: "Noch keine Berechnungen gespeichert. Klicke auf „+ Berechnung anlegen“, um z. B. einen Kühlschrank- oder Trocknertausch durchzurechnen.",
    pbKpiSavings: "Jährliche Ersparnis",
    pbKpiPayback: "Amortisationszeit",
    pbKpi10y: "Bilanz nach 10 Jahren",
    pbKpi5ySub: "Nach 5 Jahren: {v}",
    pbYearsMo: "{y} J. {m} Mon.",
    pbVerdictFast: "Lohnt sich schnell",
    pbVerdictReasonable: "Überschaubar",
    pbVerdictSlow: "Sehr lang",
    pbVerdictNone: "Keine Ersparnis",
    pbColName: "Szenario",
    pbColUsage: "Alt → Neu (kWh/J.)",
    pbColPrice: "Kaufpreis",
    pbColSavings: "Ersparnis / J.",
    pbColPayback: "Amortisiert",
    pbFormTitleNew: "Neuer Geräte-Austausch",
    pbFormTitleEdit: "Geräte-Austausch bearbeiten",
    pbNameLabel: "Bezeichnung",
    pbNamePlaceholder: "z. B. Neuer Kühlschrank A",
    pbDeviceLabel: "Vorhandenes Gerät",
    pbDevicePlaceholder: "Gerät wählen...",
    pbPurchaseLabel: "Kaufpreis ({cur})",
    pbNewKwhLabel: "Neuer Verbrauch (kWh/Jahr)",
    pbQuickLabel: "Schnellwert",
    pbPriceOverrideLabel: "Strompreis ({cur}/kWh, optional)",
    pbSaveBtn: "Speichern & berechnen",
    pbSavedToast: "Berechnung gespeichert.",
    pbDeletedToast: "Berechnung gelöscht.",
    pbConfirmDelete: "Diese Berechnung löschen?",
    pbPvDataRange: "Datenbasis: {start} – {end} ({days} Tage)",
    pbPvDataRangeHint: "Für die Amortisationszeit unten die Anschaffungskosten eingeben & speichern.",
    pbPvInvPlaceholder: "z. B. 15000",
    pbPvTitle: "PV- & Speicher-Amortisation",
    pbPvSubtitle: "Zeigt Eigenverbrauch, Autarkie, Speicherverluste und geschätzte Restlaufzeit direkt aus deinen Energiedashboard-Daten.",
    pbPvNotConfigured: "Im Energiedashboard ist aktuell noch keine Solar- oder Batteriequelle eingerichtet. Dieser Bereich aktiviert sich automatisch, sobald eine Quelle vorhanden ist.",
    pbPvSelfCons: "Eigenverbrauch",
    pbPvAutarky: "Autarkiegrad",
    pbPvSaved: "Bisher gespart",
    pbPvAmortized: "Amortisiert",
    pbPvRemYears: "Geschätzte Restdauer: ca. {y} Jahre",
    pbPvBatteryLoss: "Speicherverluste: {kwh} ({cost}) · Wirkungsgrad {eff} %",
    pbPvInvLabel: "Anschaffungskosten ({cur})",
    pbPvSubsidyLabel: "Förderung / Zuschuss ({cur}, optional)",
    pbPvFitLabel: "Einspeisevergütung ({cur}/kWh)",
    pbPvCommLabel: "Inbetriebnahme (optional)",
    pbPvSaveBtn: "PV-Daten speichern",
    pbPvSavedToast: "PV-Daten gespeichert.",
    pbDisclaimer: "Hinweis: Alle Amortisationswerte sind unverbindliche Schätzwerte auf Basis deiner aufgezeichneten Home-Assistant-Statistiken.",
    drTitleGaps: "Lücken glätten",
    drSubGaps: "Findet fehlende Stunden mit anschließend aufgelaufenem Verbrauch und verteilt ihn verlustfrei gleichmäßig auf die Lücke.",
    drTitleScale: "Faktor-Korrektur",
    drSubScale: "Behebt Einheiten- und Kommafehler (z. B. Wh ↔ kWh, mal 10, durch 1.000) für einen wählbaren Zeitraum inkl. Vorschau & 1-Klick-Undo.",
    drTitleShift: "Zeitversatz",
    drSubShift: "Verschiebt Stundenwerte eines Sensors im gewählten Zeitraum verlustfrei um ±1 oder ±2 Std. (z. B. bei Cloud-/Sommerzeit-Versatz) inkl. 1-Klick-Undo.",
    drMinMissingLabel: "Min. fehlende Stunden",
    drScanGapsBtn: "Lücken suchen",
    drApplyGapsBtn: "Auswahl glätten ({n})",
    drNoGaps: "Für diesen Sensor wurden keine Datenlücken gefunden.",
    drGapNote: "Fehlende Stunden werden durch gleichmäßige Zwischenwerte bis zum nächsten Messwert aufgefüllt – der Gesamtverbrauch bleibt 100 % unverändert. Ein Protokoll-Backup wird angelegt (vor größeren Eingriffen empfiehlt sich immer ein Home-Assistant-Backup).",
    drGapDone: "{gaps} Lücke(n) geglättet ({hours} Stunden aufgefüllt). Protokoll: {id}",
    drColGapPeriod: "Lücken-Zeitraum",
    drColMissing: "Fehlend",
    drColCatchup: "Aufgelaufener Wert",
    drColSlice: "Pro Std.",
    drFactorLabel: "Faktor",
    drFactorPlaceholder: "Faktor wählen…",
    drScaleExample: "Beispiel: Hat ein Sensor versehentlich 3.077 kWh statt 3,077 kWh gespeichert, wähle „durch 1.000“. Korrekte Sensoren bitte nicht verändern.",
    drScalePreviewBtn: "Vorschau berechnen",
    drScaleApplyBtn: "Faktor anwenden",
    drScaleSummary: "Betroffene Stunden: {hours} · Alt: {old} → Neu: {new} (Diff.: {adj})",
    drScaleWarnLarge: "Achtung: Sehr große Änderung ({adj})! Bitte prüfe genau, ob dieser Sensor wirklich falsche Einheiten oder Kommastellen gespeichert hat.",
    drScaleAckLabel: "Ich habe Sensor, Zeitraum und Alt → Neu geprüft und möchte die Änderung jetzt mit automatischem Undo-Backup anwenden.",
    drScaleDone: "{hours} Stunde(n) skaliert ({adj}). Undo-Backup: {id}",
    drShiftLabel: "Verschiebung (Std.)",
    drShiftPreviewBtn: "Vorschau berechnen",
    drShiftApplyBtn: "Zeitversatz anwenden",
    drShiftSummary: "Vorschau: {win} Std. geprüft · Würde {hours} Std. verschieben · Netto-Differenz: {net} (verlustfrei)",
    drShiftAckLabel: "Ich habe Sensor, Zeitraum und Verschiebung geprüft und möchte den Zeitversatz jetzt mit automatischem Undo-Backup anwenden.",
    drShiftDone: "{hours} Stunde(n) verschoben (Netto-Diff.: {net}). Undo-Backup: {id}",
    drConfirmScale: "{hours} Stunde(n) von {old} auf {new} skalieren? Vorher wird automatisch ein Undo-Backup angelegt.",
    drConfirmShift: "Stundenwerte im Zeitraum um {shift} Std. verschieben ({hours} Stunden angepasst, verlustfrei)? Vorher wird automatisch ein Undo-Backup angelegt.",
    drConfirmGaps: "{n} ausgewählte Lücke(n) durch Zwischenwerte glätten? Die Gesamtsumme bleibt unverändert.",
    repGenerating: "Bericht wird erstellt...",
    repDownloadedToast: "Popup blockiert – Bericht als HTML heruntergeladen (öffnen & als PDF drucken).",
    repBlockedTitle: "Popup blockiert – Bericht heruntergeladen",
    repBlockedBody: "Dein Browser hat das neue Tab blockiert. Deshalb wurde der Bericht als {file} in deinen Downloads gespeichert. Öffne die Datei und wähle Drucken → Als PDF speichern.",
    repBlockedTip: "Tipp: Erlaube Pop-ups für deine Home-Assistant-Adresse, um den Bericht künftig direkt zu öffnen.",
    repBlockedOk: "Verstanden",
    repRanges: {
      this_year: "Dieses Jahr",
      last_year: "Letztes Jahr",
      this_month: "Dieser Monat",
      last_month: "Letzter Monat",
      last_30_days: "Letzte 30 Tage",
      last_12_months: "Letzte 12 Monate",
    },
    hintContractExpiringToday: "{type}-Vertrag läuft heute aus →",
    hintContractExpiringOne: "{type}-Vertrag läuft in 1 Tag aus →",
    hintContractExpiring: "{type}-Vertrag läuft in {d} Tagen aus →",
    hintContractExpired: "{type}-Vertrag abgelaufen ({date}) →",
    dcUsingProfile: "Verwendet automatisch deine Arbeitspreise aus „Historische Kosten“.",
    dcUsingEnergyDash: "Verwendet automatisch deinen aktuellen Arbeitspreis aus dem Energiedashboard.",
    dcUsingAverage: "Verwendet automatisch den Durchschnittspreis aus deinen echten Energiedashboard-Kosten.",
    dcUsingManual: "Verwendet deinen eingegebenen Arbeitspreis.",
    dcUntrackedRow: "Nicht erfasster Verbrauch",
    dcNoPriceHint: "Kein Arbeitspreis im Energiedashboard oder in „Historische Kosten“ gefunden – trage oben kurz einen Preis ein.",
    dcTableNote: "Verbrauchskosten je Gerät (ohne Grundgebühr). Reine Übersicht – verändert keine Daten in Home Assistant.",
    dcColDevice: "Gerät",
    dcColUsage: "Verbrauch",
    dcColCost: "Kosten",
    dcColShare: "Anteil",
    dcEmpty: "Für den gewählten Zeitraum wurden keine Verbrauchsdaten für Einzelgeräte gefunden.",
    dcPatternAlwaysOn: "Dauerläufer",
    dcPatternNightStandby: "Nacht-Standby",
    dcYearlyEst: "ca. {v}/Jahr",
    dcInsightsTitle: "Hinweise & Spar-Tipps",
    dcInsightAlwaysOnOne: "Grundlast durch Dauerläufer (1 Gerät): hochgerechnet ca. {v}/Jahr.",
    dcInsightAlwaysOnMany: "Grundlast durch Dauerläufer ({n} Geräte): hochgerechnet ca. {v}/Jahr.",
    dcInsightTrend: "{name} liegt {pct} % über dem eigenen {days}-Tage-Schnitt (ca. +{delta}/Monat).",
    dcInsightNight: "Nacht-Standby erkannt (02:00–05:00 Uhr): {list}.",
    dcInsightNone: "Für diesen Zeitraum wurden keine auffälligen Trends oder Nacht-Standby-Verbräuche erkannt.",
    dcCompareLabel: "Vergleich",
    dcCompareOptions: {
      30: "30 Tage",
      90: "90 Tage",
      180: "180 Tage",
      365: "1 Jahr",
    },
    dcFilterLabel: "Filter",
    dcFilterOptions: {
      all: "Alle",
      always_on: "Dauerläufer",
      night_standby: "Nacht-Standby",
      trend: "Auffälliger Trend",
    },
    dcSortLabel: "Sortieren",
    dcSortOptions: {
      cost: "Kosten",
      kwh: "Verbrauch",
      trend: "Trend %",
      name: "Name",
    },
    dcViewLabel: "Ansicht",
    dcViewDevices: "Geräte",
    dcViewAreas: "Bereiche",
    dcNoArea: "Ohne Bereich",
    dcColArea: "Bereich",
    dcAreaDevicesOne: "1 Gerät",
    dcAreaDevicesMany: "{n} Geräte",
    dcAreaAlwaysOnCount: "{n} Dauerläufer",
    dcAreaStandbyCount: "{n} Nacht-Standby",
    dcLoading: "Gerätekosten werden berechnet...",
    dcTipsSoon: "Geplant: Hier erscheinen künftig praktische Spar-Tipps (z. B. Dauerverbraucher oder Hochtarif-Nutzung).",
    feeTitle: "Grundgebühren",
    feeSubtitle: "Legt Sensoren für feste Grundgebühren an, damit sie im Energiedashboard mitgerechnet werden können.",
    feeNativeNote: "Hinweis: Home Assistant bringt ab Januar eigene Fixkosten (Einmalbetrag ab Einrichtung) mit. Nutze dieses Werkzeug, wenn du Gebühren gleichmäßig auf jede Stunde verteilen möchtest (keine Spitze am 1. des Monats), vergangene Monate/Jahre nachtragen oder mehrere Tarifzeiträume pflegen willst.",
    feeExternalNote: "Bereits im Energiedashboard erkannt (extern verwaltet, z. B. über Energy Base Fee): {names}. Du musst sie hier nicht noch einmal anlegen.",
    feeAddBtn: "Grundgebühr anlegen",
    feeEmpty: "Noch keine Grundgebühren eingerichtet. Klicke auf „Grundgebühr anlegen“, um feste Tages-, Monats- oder Jahresgebühren für Strom, Gas, Wasser oder Wärme zu erfassen.",
    feeName: "Name",
    feeNamePlaceholder: "z. B. Strom Grundgebühr",
    feeType: "Energieart",
    feeGasUnit: "Gas-Einheit",
    feeGasUnits: { "m³": "m³ (Volumen)", "kWh": "kWh (Energie)" },
    feeGasUnitHint: "Wähle kWh, wenn dein bestehender Gaszähler im Energiedashboard in kWh misst. Verwendet device_class: energy, um HA-Einheitenwarnungen zu vermeiden.",
    feeAmountRequired: "Bitte gib für jeden Zeitraum einen Betrag ein.",
    feeBookingMode: "Verteilung",
    feeEnergyTypes: { electricity: "Strom (kWh)", gas: "Gas (m³)", water: "Wasser (m³)", heat: "Wärme (kWh)" },
    feeBookingModes: { pro_rata: "Gleichmäßig auf jede Stunde verteilen", lump_sum: "Am Anfang jedes Zyklus buchen (z. B. jeden 1. des Monats)" },
    feeBookingHint: "Tipp: Gleichmäßiges Verteilen verhindert eine Kostenspitze an jedem 1. des Monats.",
    feeCycles: { daily: "Täglich", monthly: "Monatlich", yearly: "Jährlich" },
    feePeriods: "Gebührenzeiträume",
    feeAddPeriod: "Zeitraum hinzufügen",
    feeStart: "Gültig ab",
    feeEnd: "Gültig bis",
    feeEndHint: "„Gültig bis“ leer lassen = fortlaufend gültig.",
    feeAmount: "Betrag",
    feeCycle: "Zyklus",
    feeSaveBtn: "Grundgebühr speichern",
    feeCancelBtn: "Abbrechen",
    feeSaved: "Grundgebühr gespeichert.",
    feeEditBtn: "Bearbeiten",
    feeLinked: "Im Energiedashboard verknüpft",
    feeNotLinked: "Noch nicht verknüpft",
    openEnergySettingsBtn: "Energiedashboard-Einstellungen öffnen",
    goToBaseFeesBtn: "Zu Grundgebühren",
    feeUnlinkedBannerOne: "1 Grundgebühr ist noch nicht im Energiedashboard verknüpft: {names}.",
    feeUnlinkedBannerMany: "{n} Grundgebühren sind noch nicht im Energiedashboard verknüpft: {names}.",
    feeLinkInstruction: "Füge beide Sensoren oben im Energiedashboard als eigenen Eintrag mit der Option für Gesamtkosten hinzu.",
    feePreviewBtn: "Vorschau berechnen",
    feeWriteBtn: "Kosten nachtragen",
    feeConfirmWrite: "{hours} stündliche Grundgebühren-Einträge ({cost}) speichern? Vorher wird eine Sicherung abgelegt.",
    feeConfirmDelete: "Grundgebühr „{name}“ inkl. der beiden Sensoren löschen?",
    feePreviewRange: "Vorschau: {range} ({duration}) · gesamt {cost}",
    feePreviewChange: " · Unterschied zu bisher: {adj}",
    feeDurHours: "{n} Std.",
    feeDurDays: "{n} Tage",
    feeDurDayOne: "1 Tag",
    feeDurMonths: "{n} Monate",
    feeDurMonthOne: "1 Monat",
    feeDurYears: "{n} Jahre",
    feeDurYearOne: "1 Jahr",
    feeMissingHours: "Warnung: {n} Stunden sind durch keinen Zeitraum abgedeckt – Speichern ist gesperrt.",
    feeWritten: "{hours} Stunden gespeichert ({cost}). Sicherung: {id}",
    feeActiveNow: "Aktiv",
    feeSensorsLabel: "Sensoren",
    confirmFix: "{n} ausgewählte Auffälligkeiten korrigieren? Vorher wird automatisch eine Sicherung abgelegt.",
    confirmUndo: "Eintrag {id} rückgängig machen? Die betroffenen Energiedaten werden zurückgestellt.",
    mrdTitle: "Zählerstands-Abgleich & Korrektur",
    mrdSubtitle: "Vergleicht den abgelesenen Stand deines echten Strom-, Gas- oder Wasserzählers mit Home Assistant und bucht Abweichungen sauber in die Langzeitstatistiken ein.",
    mrdSensorLabel: "Sensor",
    mrdDateLabel: "Ablesedatum",
    mrdHourLabel: "Uhrzeit",
    mrdValueLabel: "Echter Zählerstand",
    mrdValuePlaceholder: "z. B. 14520,5",
    mrdRefLabel: "Vergleichsbasis",
    mrdRefState: "Automatisch (Zählerstand / state)",
    mrdRefSum: "Statistiksumme (sum)",
    mrdModeLabel: "Korrektur-Modus",
    mrdModeSingle: "Einmalig an diesem Datum buchen",
    mrdModeSpread: "Gleichmäßig über Zeitraum verteilen",
    mrdSpreadStartLabel: "Verteilen ab Datum",
    mrdPreviewBtn: "Prüfen & Vorschau",
    mrdApplyBtn: "Korrektur anwenden",
    mrdConfirmApply: "Langzeitstatistiken um {diff} {unit} über {hours} Stunde(n) anpassen? Vorher wird automatisch ein Backup erstellt.",
    mrdKpiReal: "Echter Zählerstand",
    mrdKpiHa: "Stand in Home Assistant",
    mrdKpiDiff: "Abweichung",
    mrdMissing: "fehlt in HA",
    mrdExcess: "zu viel in HA",
    mrdMatch: "Stimmt überein",
    mrdBasisState: "Basis: Zählerstand (state)",
    mrdBasisSum: "Basis: Statistiksumme (sum)",
    mrdPreviewSummary: "Geplante Korrektur: {diff} {unit} über {hours} Stunde(n)",
    mrdPreviewPerHour: " ({per}/Std.)",
    mrdPreviewTarget: "Zugeordnete Stunde: {ts}",
    mrdPreviewBoth: "Zu diesem Zeitpunkt gespeichert — state: {st} · sum: {sm}",
    mrdNoDiffNote: "Keine Korrektur nötig – Home Assistant stimmt bereits mit dem Zählerstand überein.",
    mrdNote: "Es werden ausschließlich die Langzeitstatistiken (sum) angepasst; der Live-Sensorwert bleibt unverändert. Vor jeder Änderung wird automatisch ein Backup angelegt. Maßgeblich für die Abrechnung ist immer der geeichte Zähler deines Energieversorgers.",
    mrdSaveRefBtn: "Als Referenz speichern",
    mrdDriftTitle: "Drift- & Kalibrierungs-Check",
    mrdDriftSub: "Speichere oben einen abgelesenen Zählerstand, um langfristige Abweichungen gegenüber Home Assistant zu überwachen. Maßgeblich ist immer der geeichte Versorgerzähler. Warnschwelle: {t} % (0 = aus, einstellbar unter Einstellungen).",
    mrdDriftEmpty: "Noch keine Referenz-Ablesungen gespeichert. Gib oben einen Zählerstand ein und klicke auf „Als Referenz speichern“.",
    mrdDriftColSensor: "Sensor",
    mrdDriftColRef: "Referenz-Ablesung",
    mrdDriftColHa: "HA am Stichtag",
    mrdDriftColDiff: "Abweichung",
    mrdDriftColProjected: "Geschätzter Zähler heute",
    mrdDriftColStatus: "Status",
    mrdDriftStatusOk: "OK",
    mrdDriftStatusAlert: "Drift-Warnung",
    mrdDriftStatusMissing: "Keine Daten",
    mrdDriftSaved: "Referenz-Ablesung für Drift-Check gespeichert.",
    mrdDriftDeleted: "Referenz-Ablesung entfernt.",
    mrdDriftDeleteConfirm: "Gespeicherte Referenz-Ablesung für {name} entfernen?",
    hintDriftOne: "1 Sensor über Drift-Schwelle →",
    hintDriftMany: "{n} Sensoren über Drift-Schwelle →",
    mrdDone: "{hours} Stunde(n) um {diff} {unit} korrigiert. Backup: {id}",
    mrdGoBackups: "Zu Backups & Undo →",
    mrdEnterValue: "Bitte einen gültigen Zählerstand eingeben.",
    orphTitle: "Verwaiste Recorder-Statistiken",
    orphSub: "Finde und lösche Statistik-Leichen entfernter Sensoren dauerhaft. Sensoren im Energiedashboard, in Live-Zuständen oder in der Entity-Registry werden automatisch geschützt.",
    orphWarn: "Warnung: Das Löschen entfernt Langzeit- und Kurzzeitdaten endgültig aus Home Assistant (ohne Undo-Backup). Erstelle vorher am besten ein Home-Assistant-Backup.",
    orphScanBtn: "Statistiken scannen",
    orphIncludeExt: "Externe Statistiken anzeigen (nicht Recorder)",
    orphKpiCount: "Verwaiste IDs",
    orphKpiLtRows: "Langzeit-Zeilen",
    orphKpiStRows: "Kurzzeit-Zeilen",
    orphKpiProtected: "Geschützte aktive IDs",
    orphAck: "Ich habe ein Backup oder bin sicher, dass diese Statistiken nicht mehr benötigt werden.",
    orphDeleteBtn: "Ausgewählte löschen ({n})",
    orphEmpty: "Keine verwaisten Statistiken gefunden.",
    orphNoneYet: "Klicke auf „Statistiken scannen“, um deine Recorder-Datenbank zu prüfen.",
    orphSelectAll: "Alle auswählen",
    orphSelectNone: "Keine",
    orphColId: "Statistik-ID",
    orphColSource: "Quelle",
    orphColUnit: "Einheit",
    orphColLt: "Langzeit",
    orphColSt: "Kurzzeit",
    orphColRange: "Zeitraum",
    orphDeletedToast: "{n} verwaiste Statistik(en) gelöscht. Geschützt übersprungen: {p}.",
    orphConfirm: "{n} ausgewählte Statistik(en) endgültig aus der Home-Assistant-Recorder-Datenbank löschen? Das kann nicht rückgängig gemacht werden.",
  },
};

class EnergyDashboardToolboxPanel extends HTMLElement {
  constructor() {
    super();
    this.attachShadow({ mode: "open" });
    this._hass = null;
    this._tab = "overview";
    this._overview = null;
    this._sensorNames = {};
    this._scanResult = null;
    this._scanLoaded = false;
    this._ignored = [];
    this._selectedIgnored = new Set();
    this._showIgnored = false;
    this._selected = new Set();
    this._otScan = null;
    this._otLoaded = false;
    this._otExpandedInOverview = false;
    this._otSelected = new Set();
    this._otFilter = "all";
    this._mrSources = [];
    this._mrLoaded = false;
    this._mrOldId = "";
    this._mrNewId = "";
    this._mrPreview = null;
    this._mrDoneInfo = null;
    this._mrOverlapAck = false;
    this._mrError = null;
    this._mrErrorCanSwap = false;
    this._mrdSensorId = "";
    this._mrdValue = "";
    this._mrdDate = new Date().toISOString().slice(0, 10);
    this._mrdHour = "12";
    this._mrdMode = "single";
    this._mrdSpreadStart = "";
    this._mrdRefMode = "state";
    this._mrdPreview = null;
    this._mrdError = null;
    this._mrdDoneInfo = null;
    this._mrdRefs = [];
    this._mrdRefsLoaded = false;
    this._mrdDriftThreshold = 2.0;
    this._orphScan = null;
    this._orphSelected = new Set();
    this._orphIncludeExt = false;
    this._orphAck = false;
    this._showWhatsNew = false;
    this._showFeedback = false;
    this._showReport = false;
    this._reportBlockedFile = null;
    this._reportRange = "this_year";
    this._reportBusy = false;
    this._pbData = null;
    this._pbLoaded = false;
    this._pbSelectedId = null;
    this._pbFormOpen = false;
    this._pbEditingId = null;
    this._pbForm = { name: "", statistic_id: "", purchase_price: "", new_yearly_kwh: "", unit_price_override: "" };
    this._pbPvForm = { investment_cost: "", subsidy: "", feed_in_tariff: "0.08", commission_date: "" };
    this._drMode = "gaps";
    this._drSensorId = "";
    this._drStartDate = new Date(Date.now() - 30 * 86400000).toISOString().slice(0, 10);
    this._drEndDate = new Date().toISOString().slice(0, 10);
    this._drMinMissing = "2";
    this._drGaps = null;
    this._drGapSelected = new Set();
    this._drFactor = "";
    this._drScalePreview = null;
    this._drScaleAck = false;
    this._drShiftHours = "-1";
    this._drShiftPreview = null;
    this._drShiftAck = false;
    this._drError = null;
    this._drDoneMsg = null;
    this._whatsNewUnread = false;
    this._onboardingDismissed = false;
    this._navCollapsed = {};
    try {
      const savedNav = window.localStorage.getItem(NAV_GROUPS_STORAGE_KEY);
      if (savedNav) this._navCollapsed = JSON.parse(savedNav) || {};
    } catch {
      this._navCollapsed = {};
    }
    try {
      this._whatsNewUnread = window.localStorage.getItem(WHATS_NEW_STORAGE_KEY) !== WHATS_NEW.id;
      this._showWhatsNew = false;
    } catch {
      this._showWhatsNew = false;
      this._whatsNewUnread = false;
    }
    this._backups = [];
    this._expandedBackups = new Set();
    this._expandedCategories = new Set();
    try {
      const savedCats = window.localStorage.getItem(EXPANDED_CATS_STORAGE_KEY);
      if (savedCats) {
        const parsed = JSON.parse(savedCats);
        if (Array.isArray(parsed)) this._expandedCategories = new Set(parsed.map(String));
      }
    } catch {
      this._expandedCategories = new Set();
    }
    this._backupDetails = {};
    this._haBackups = [];
    this._baseFees = [];
    this._externalBaseFees = [];
    this._baseFeeCurrency = "EUR";
    this._feeForm = null;
    this._feePreviews = {};
    this._costProfiles = [];
    this._costSources = [];
    this._costAllSources = [];
    this._costAllCostStats = [];
    this._costCurrency = "EUR";
    this._costForm = null;
    this._costPreviews = {};
    this._costExpandedMonths = new Set();
    this._costSelectedMonths = {};
    this._dcReport = null;
    this._dcRange = "this_month";
    this._dcBaselineDays = 90;
    this._dcFilter = "all";
    this._dcSort = "cost";
    this._dcView = "devices";
    this._dcExpandedAreas = new Set();
    this._dcFlatPrice = "";
    this._dcHideZero = true;
    this._dcExpanded = new Set();
    this._bcType = "electricity";
    this._bcData = null;
    this._bcItems = [];
    this._bcAvail = { electricity: true, gas: false, water: false, heat: false };
    this._bcSelectedId = null;
    this._bcEditingId = null;
    this._bcFormOpen = false;
    this._bcShowInvoice = false;
    this._ovMonthCost = null;
    this._ovElecBill = null;
    this._bcForm = { start: "", end: "", monthly_prepayment: "", invoice_usage: "", invoice_total: "", invoice_unit_price: "", invoice_base_fee_monthly: "" };
    this._tsType = "electricity";
    this._tsRange = "last_12_months";
    this._tsShowHtNt = false;
    this._tsShowMonthly = false;
    this._tsResult = null;
    this._tsItems = [];
    this._tsSelectedId = null;
    this._tsEditingId = null;
    this._tsFormOpen = false;
    this._tsForm = { name: "", unit_price: "", base_fee: "", nt_price: "", nt_start: "22", nt_end: "6" };
    this._busy = false;
    this._toast = null;
    this._strategy = "remove_spike";
    this._scanTypeFilter = "all";
    this._updateState = false;
  }

  set hass(hass) {
    const first = !this._hass;
    this._hass = hass;
    if (first) {
      this._loadOverview();
    }
  }

  set narrow(narrow) {
    const val = Boolean(narrow);
    if (this._narrow !== val) {
      this._narrow = val;
      if (this._hass) this._render();
    }
  }

  _t() {
    const lang = (this._hass && this._hass.language) || "en";
    return lang.toLowerCase().startsWith("de") ? STRINGS.de : STRINGS.en;
  }

  _esc(val) {
    return String(val ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  _showToast(message, isError = false) {
    this._toast = { message, isError };
    this._render();
    setTimeout(() => {
      this._toast = null;
      this._render();
    }, 4500);
  }

  _sensorName(statId) {
    if (!statId) return "—";
    if (this._sensorNames && this._sensorNames[statId]) {
      return this._sensorNames[statId];
    }
    const friendly = this._hass?.states?.[statId]?.attributes?.friendly_name;
    if (friendly) return String(friendly);
    return String(statId);
  }

  _sensorCell(statId) {
    const name = this._sensorName(statId);
    const idStr = String(statId || "");
    const showIds = Boolean(this._overview?.options?.show_sensor_ids);
    if (showIds && name !== idStr) {
      return `<div title="${this._esc(idStr)}"><div>${this._esc(name)}</div><div class="muted mono" style="font-size:11px">${this._esc(idStr)}</div></div>`;
    }
    return `<span title="${this._esc(idStr)}">${this._esc(name)}</span>`;
  }

  _fmtTs(startTs, fallback = "") {
    if (startTs !== null && startTs !== undefined && !Number.isNaN(Number(startTs))) {
      try {
        return new Date(Number(startTs) * 1000).toLocaleString(this._hass?.language || "en", {
          year: "numeric",
          month: "2-digit",
          day: "2-digit",
          hour: "2-digit",
          minute: "2-digit",
        });
      } catch {
        return fallback;
      }
    }
    return fallback;
  }

  async _loadOverview() {
    try {
      this._overview = await this._hass.callWS({
        type: "energy_dashboard_toolbox/overview",
      });
      this._sensorNames = {};
      for (const s of (this._overview?.health?.sources || [])) {
        if (s.statistic_id && s.name) {
          this._sensorNames[s.statistic_id] = String(s.name);
        }
      }
      this._strategy = this._overview.options?.default_strategy || "remove_spike";
      const seenServer = String(this._overview.options?.whats_new_seen_id || "");
      if (seenServer === WHATS_NEW.id) {
        this._whatsNewUnread = false;
        this._showWhatsNew = false;
        try { window.localStorage.setItem(WHATS_NEW_STORAGE_KEY, WHATS_NEW.id); } catch { /* ignore */ }
      } else if (seenServer === "") {
        // Fresh installation: never block the Getting Started checklist with a What's New popup.
        this._whatsNewUnread = true;
        this._showWhatsNew = false;
      } else {
        this._whatsNewUnread = true;
        this._showWhatsNew = true;
      }
      this._loadOverviewCosts();
      const uiState = this._overview.options?.ui_state;
      if (uiState && typeof uiState === "object") {
        if (uiState.nav_collapsed && typeof uiState.nav_collapsed === "object") {
          this._navCollapsed = { ...uiState.nav_collapsed };
          try { window.localStorage.setItem(NAV_GROUPS_STORAGE_KEY, JSON.stringify(this._navCollapsed)); } catch { /* ignore */ }
        }
        if (Array.isArray(uiState.expanded_categories)) {
          this._expandedCategories = new Set(uiState.expanded_categories.map(String));
          try { window.localStorage.setItem(EXPANDED_CATS_STORAGE_KEY, JSON.stringify(Array.from(this._expandedCategories))); } catch { /* ignore */ }
        }
        if (typeof uiState.onboarding_dismissed === "boolean") {
          this._onboardingDismissed = uiState.onboarding_dismissed;
        }
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
    this._render();
  }

  async _loadBackups() {
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/backups_list",
      });
      this._backups = res.backups || [];
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
    try {
      const haRes = await this._hass.callWS({ type: "backup/info" });
      const list = Array.isArray(haRes?.backups) ? haRes.backups : [];
      list.sort((a, b) => String(b.date || "").localeCompare(String(a.date || "")));
      this._haBackups = list;
    } catch {
      this._haBackups = [];
    }
    this._render();
  }

  _selectVisibleScanItems() {
    const allPlan = (this._scanResult && this._scanResult.plan) || [];
    const vis = this._scanTypeFilter === "all"
      ? allPlan
      : allPlan.filter((p) => (p.anomaly_type || "unknown") === this._scanTypeFilter);
    if (this._scanTypeFilter !== "all" && vis.length === 0) {
      this._scanTypeFilter = "all";
      this._selected = new Set(allPlan.map((p) => `${p.statistic_id}|${p.start_ts}`));
      return;
    }
    this._selected = new Set(vis.map((p) => `${p.statistic_id}|${p.start_ts}`));
  }

  async _runScan() {
    this._busy = true;
    this._render();
    try {
      this._scanResult = await this._hass.callWS({
        type: "energy_dashboard_toolbox/spike_scan",
        strategy: this._strategy,
      });
      this._selectVisibleScanItems();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _ignoreSelected() {
    const t = this._t();
    if (!this._selected.size) return;
    const targets = Array.from(this._selected).map((key) => {
      const [statistic_id, start_ts] = key.split("|");
      return { statistic_id, start_ts: Number(start_ts) };
    });
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/spike_ignore",
        targets,
      });
      this._scanResult = res.scan || this._scanResult;
      this._ignored = res.ignored || [];
      this._selectVisibleScanItems();
      this._showToast(t.ignoredToast.replace("{n}", String(res.added ?? targets.length)));
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _unignoreSelected() {
    const t = this._t();
    if (!this._selectedIgnored.size) return;
    const targets = Array.from(this._selectedIgnored).map((key) => {
      const [statistic_id, start_ts] = key.split("|");
      return { statistic_id, start_ts: Number(start_ts) };
    });
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/spike_unignore",
        targets,
      });
      this._ignored = res.ignored || [];
      this._selectedIgnored = new Set();
      this._scanResult = await this._hass.callWS({
        type: "energy_dashboard_toolbox/spike_scan",
        strategy: this._strategy,
      });
      this._selectVisibleScanItems();
      await this._loadOverview();
      this._showToast(t.unignoredToast.replace("{n}", String(targets.length)));
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _applyFix() {
    const t = this._t();
    if (!this._selected.size) return;
    const staleDays = Number(this._overview?.options?.stale_scan_days ?? 7);
    const scannedAtMs = this._scanResult?.scanned_at ? new Date(this._scanResult.scanned_at).getTime() : null;
    const isStale = staleDays > 0 && scannedAtMs !== null && !Number.isNaN(scannedAtMs) && (Date.now() - scannedAtMs) > staleDays * 86400000;
    const msg = isStale
      ? t.confirmFixStale
          .replace("{date}", new Date(scannedAtMs).toLocaleDateString(this._hass?.language || "en"))
          .replace("{n}", String(this._selected.size))
      : t.confirmFix.replace("{n}", String(this._selected.size));
    if (!window.confirm(msg)) return;

    const fixedKeys = new Set(this._selected);
    const targets = Array.from(fixedKeys).map((key) => {
      const [statistic_id, start_ts] = key.split("|");
      return { statistic_id, start_ts: Number(start_ts) };
    });

    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/spike_fix",
        targets,
        strategy: this._strategy,
        update_state: this._updateState,
        dry_run: false,
      });
      if (this._scanResult && Array.isArray(this._scanResult.plan)) {
        const remaining = this._scanResult.plan.filter(
          (p) => !fixedKeys.has(`${p.statistic_id}|${p.start_ts}`)
        );
        this._scanResult = {
          ...this._scanResult,
          plan: remaining,
          anomaly_count: remaining.length,
        };
        this._selectVisibleScanItems();
        this._render();
      }
      this._showToast(
        t.fixAppliedToast.replace("{n}", String(res.applied)).replace("{id}", res.backup_id || "")
      );
      await this._loadOverview();
      await this._runScan();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _createBackup() {
    const t = this._t();
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/backup_create",
      });
      const b = res.backup;
      this._showToast(
        t.backupCreated.replace("{id}", b.backup_id).replace("{n}", String(b.entry_count))
      );
      await this._loadBackups();
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _toggleBackupDetails(backupId) {
    if (this._expandedBackups.has(backupId)) {
      this._expandedBackups.delete(backupId);
      this._render();
      return;
    }
    this._expandedBackups.add(backupId);
    if (!this._backupDetails[backupId]) {
      this._render();
      try {
        const res = await this._hass.callWS({
          type: "energy_dashboard_toolbox/backup_details",
          backup_id: backupId,
        });
        this._backupDetails[backupId] = res.entries || [];
      } catch (err) {
        this._backupDetails[backupId] = [];
        this._showToast(err.message || String(err), true);
      }
    }
    this._render();
  }

  async _deleteBackup(backupId) {
    const t = this._t();
    if (!window.confirm(t.confirmDelete.replace("{id}", backupId))) return;
    this._busy = true;
    this._render();
    try {
      await this._hass.callWS({
        type: "energy_dashboard_toolbox/backup_delete",
        backup_id: backupId,
      });
      await this._loadBackups();
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _undoBackup(backupId) {
    const t = this._t();
    if (!window.confirm(t.confirmUndo.replace("{id}", backupId))) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/backup_undo",
        backup_id: backupId,
        dry_run: false,
      });
      this._showToast(`Reverted ${res.reverted} entry(ies) from ${backupId}`);
      await this._loadBackups();
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _saveSettings(formEl) {
    const t = this._t();
    const excluded_statistics = Array.from(
      formEl.querySelectorAll("input[name=excl_stat]:checked")
    ).map((el) => el.value);
    const payload = {
      type: "energy_dashboard_toolbox/settings_update",
      lookback_days: Number(formEl.querySelector("#opt-lookback").value),
      stale_scan_days: Number(formEl.querySelector("#opt-stale").value),
      stale_sensor_hours: Number(formEl.querySelector("#opt-stale-sensor")?.value ?? 48),
      detect_negative_jumps: Boolean(formEl.querySelector("#opt-det-neg").checked),
      detect_zero_drops: Boolean(formEl.querySelector("#opt-det-zero").checked),
      outlier_enabled: Boolean(formEl.querySelector("#opt-det-out").checked),
      outlier_min_abs_delta: Number(String(formEl.querySelector("#opt-out-min").value).replace(",", ".")),
      excluded_statistics,
      overtracking_min_kwh: Number(String(formEl.querySelector("#opt-ot-min").value).replace(",", ".")),
      meter_drift_threshold_pct: Number(String(formEl.querySelector("#opt-drift-pct")?.value ?? 2).replace(",", ".")),
      startup_reminder_enabled: Boolean(formEl.querySelector("#opt-rem").checked),
      mood_red_threshold: 11,
      backup_retention_count: Number(formEl.querySelector("#opt-ret-count").value),
      backup_retention_days: Number(formEl.querySelector("#opt-ret-days").value),
      show_sensor_ids: Boolean(formEl.querySelector("#opt-show-ids").checked),
    };
    try {
      await this._hass.callWS(payload);
      this._showToast(t.saved);
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
  }

  async _resetSettings() {
    const t = this._t();
    if (!window.confirm(t.setResetConfirm)) return;
    try {
      await this._hass.callWS({
        type: "energy_dashboard_toolbox/settings_update",
        lookback_days: 0,
        stale_scan_days: 7,
        stale_sensor_hours: 48,
        detect_negative_jumps: true,
        detect_zero_drops: true,
        outlier_enabled: true,
        outlier_min_abs_delta: 1.0,
        excluded_statistics: [],
        overtracking_min_kwh: 0,
        meter_drift_threshold_pct: 2.0,
        startup_reminder_enabled: true,
        mood_red_threshold: 11,
        backup_retention_count: 25,
        backup_retention_days: 90,
        show_sensor_ids: false,
      });
      this._showToast(t.setResetDone);
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
  }

  _saveUiState(extra = {}) {
    const cats = Array.from(this._expandedCategories || []);
    try {
      window.localStorage.setItem(NAV_GROUPS_STORAGE_KEY, JSON.stringify(this._navCollapsed || {}));
      window.localStorage.setItem(EXPANDED_CATS_STORAGE_KEY, JSON.stringify(cats));
    } catch { /* ignore */ }
    if (this._hass) {
      this._hass.callWS({
        type: "energy_dashboard_toolbox/ui_state_save",
        nav_collapsed: this._navCollapsed || {},
        expanded_categories: cats,
        onboarding_dismissed: this._onboardingDismissed,
        ...extra,
      }).catch(() => { /* silent best-effort sync */ });
    }
  }

  _switchTab(tab) {
    this._tab = tab;
    const tabGroupMap = {
      spike_cleaner: "repair", overtracking: "repair", meter_replace: "repair", meter_reading: "repair", data_repair: "repair", dr_gaps: "repair", dr_scale: "repair", dr_shift: "repair",
      device_costs: "costs", bill_check: "costs", tariff_sim: "costs", cost_backfill: "costs", base_fee: "costs", payback: "costs",
      backups: "system", orphaned_stats: "system", settings: "system",
    };
    const activeGrp = tabGroupMap[tab];
    if (activeGrp && this._navCollapsed[activeGrp]) {
      this._navCollapsed[activeGrp] = false;
      this._saveUiState();
    }
    if (tab === "backups") this._loadBackups();
    if (tab === "overview") this._loadOverview();
    if (tab === "base_fee") { this._loadBaseFees(); if (!this._costProfiles.length) this._loadCostProfiles(); }
    if (tab === "cost_backfill") { this._loadCostProfiles(); if (!this._baseFees.length) this._loadBaseFees(); }
    if (tab === "device_costs" && !this._dcReport) this._loadDeviceCosts();
    if (tab === "bill_check") this._loadBillCheck(this._bcType);
    if (tab === "tariff_sim") this._loadTariffSimList();
    if (tab === "payback") this._loadPayback();
    if (tab === "spike_cleaner" && !this._scanLoaded) this._loadLastScan();
    if (tab === "overtracking" && !this._otLoaded) this._loadLastOvertracking();
    if (tab === "meter_replace" && !this._mrLoaded) this._loadMeterReplaceSources();
    if (tab === "meter_reading") {
      if (!this._mrLoaded) this._loadMeterReplaceSources();
      this._loadMeterRefs();
    }
    if (tab === "data_repair" || tab === "dr_gaps") { this._drMode = "gaps"; this._drError = null; this._drDoneMsg = null; if (!this._mrLoaded) this._loadMeterReplaceSources(); }
    if (tab === "dr_scale") { this._drMode = "scale"; this._drError = null; this._drDoneMsg = null; if (!this._mrLoaded) this._loadMeterReplaceSources(); }
    if (tab === "dr_shift") { this._drMode = "shift"; this._drError = null; this._drDoneMsg = null; if (!this._mrLoaded) this._loadMeterReplaceSources(); }
    this._render();
  }

  async _loadMeterReplaceSources() {
    this._mrLoaded = true;
    try {
      const res = await this._hass.callWS({ type: "energy_dashboard_toolbox/meter_replace_sources" });
      this._mrSources = res.sources || [];
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
    this._render();
  }

  _formatMeterReplaceError(rawMsg, t) {
    const msg = String(rawMsg || "");
    if (msg.includes("no data before the new sensor started")) {
      return { text: t.mrNoDataBefore, canSwap: true };
    }
    if (msg.includes("must be different")) {
      return { text: t.mrSameError, canSwap: false };
    }
    if (msg.includes("old sensor")) {
      return { text: t.mrNoOldStats, canSwap: false };
    }
    if (msg.includes("new sensor")) {
      return { text: t.mrNoNewStats, canSwap: false };
    }
    return { text: msg, canSwap: false };
  }

  _swapMeterReplaceSensors() {
    const prevOld = this._mrOldId;
    this._mrOldId = this._mrNewId;
    this._mrNewId = prevOld;
    this._mrPreview = null;
    this._mrDoneInfo = null;
    this._mrOverlapAck = false;
    this._mrError = null;
    this._mrErrorCanSwap = false;
    this._render();
  }

  async _runMeterReplacePreview() {
    const t = this._t();
    if (!this._mrOldId || !this._mrNewId) return;
    if (this._mrOldId === this._mrNewId) {
      this._mrPreview = null;
      this._mrError = t.mrSameError;
      this._mrErrorCanSwap = false;
      this._render();
      return;
    }
    const oldMeta = this._mrSources.find((s) => s.statistic_id === this._mrOldId);
    const newMeta = this._mrSources.find((s) => s.statistic_id === this._mrNewId);
    if (oldMeta && newMeta && oldMeta.family !== newMeta.family) {
      this._mrPreview = null;
      this._mrError = t.mrUnitError.replace("{u1}", oldMeta.unit).replace("{u2}", newMeta.unit);
      this._mrErrorCanSwap = false;
      this._render();
      return;
    }
    this._busy = true;
    this._mrDoneInfo = null;
    this._mrOverlapAck = false;
    this._mrError = null;
    this._mrErrorCanSwap = false;
    this._render();
    try {
      this._mrPreview = await this._hass.callWS({
        type: "energy_dashboard_toolbox/meter_replace_preview",
        old_statistic_id: this._mrOldId,
        new_statistic_id: this._mrNewId,
      });
    } catch (err) {
      this._mrPreview = null;
      const mapped = this._formatMeterReplaceError(err?.message || String(err), t);
      this._mrError = mapped.text;
      this._mrErrorCanSwap = mapped.canSwap;
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _executeMeterReplace() {
    const t = this._t();
    const lang = this._hass?.language || "en";
    const p = this._mrPreview;
    if (!p) return;
    if (Number(p.overlap_hours || 0) > 24 && !this._mrOverlapAck) return;
    const msg = t.mrConfirm
      .replace("{copied}", Number(p.copied_count || 0).toLocaleString(lang))
      .replace("{shifted}", Number(p.shifted_count || 0).toLocaleString(lang))
      .replace("{offset}", String(Number(p.offset).toLocaleString(lang, { maximumFractionDigits: 3 })))
      .replace("{unit}", p.new_unit || "");
    if (!window.confirm(msg)) return;
    this._busy = true;
    this._mrError = null;
    this._mrErrorCanSwap = false;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/meter_replace_execute",
        old_statistic_id: p.old_statistic_id,
        new_statistic_id: p.new_statistic_id,
      });
      this._mrDoneInfo = res;
      this._mrPreview = null;
      this._mrOverlapAck = false;
      this._showToast(
        t.mrDone
          .replace("{copied}", Number(res.copied_count || 0).toLocaleString(lang))
          .replace("{shifted}", Number(res.shifted_count || 0).toLocaleString(lang))
          .replace("{offset}", String(Number(res.offset).toLocaleString(lang, { maximumFractionDigits: 3 })))
          .replace("{unit}", res.new_unit || "")
          .replace("{id}", res.backup_id || "")
      );
      await this._loadOverview();
    } catch (err) {
      const mapped = this._formatMeterReplaceError(err?.message || String(err), t);
      this._mrError = mapped.text;
      this._mrErrorCanSwap = mapped.canSwap;
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderMeterReplace(t) {
    const lang = this._hass?.language || "en";
    const fmtVal = (v, unit) => `${Number(v || 0).toLocaleString(lang, { maximumFractionDigits: 3 })}${unit ? " " + unit : ""}`;
    const fmtInt = (v) => Number(v || 0).toLocaleString(lang);
    const p = this._mrPreview;
    const done = this._mrDoneInfo;
    const largeOverlap = Boolean(p && Number(p.overlap_hours || 0) > 24);
    const hasWarn = Boolean(p && (Number(p.overlap_hours || 0) > 0 || p.old_in_energy_dashboard));
    const canPreview = !this._busy && Boolean(this._mrOldId) && Boolean(this._mrNewId) && this._mrOldId !== this._mrNewId;
    const canApply = !this._busy && Boolean(p) && (!largeOverlap || this._mrOverlapAck);

    const genericNames = new Set(["energie", "energy", "strom", "power", "gas", "wasser", "water", "waerme", "wärme", "fernwaerme", "fernwärme", "heat"]);
    const nameCounts = {};
    for (const s of this._mrSources) {
      const n = this._sensorName(s.statistic_id);
      nameCounts[n] = (nameCounts[n] || 0) + 1;
    }
    const optionLabel = (s) => {
      const name = this._sensorName(s.statistic_id);
      const needsId = nameCounts[name] > 1 || genericNames.has(name.trim().toLowerCase());
      const tag = s.in_energy_dashboard ? ` · ${t.mrEnergyTag}` : "";
      const idHint = needsId && name !== s.statistic_id ? ` · ${s.statistic_id}` : "";
      return `${name} (${s.unit}${tag}${idHint})`;
    };

    return `
      <div class="card">
        <h3 style="margin-bottom:4px">${t.mrTitle}</h3>
        <p class="muted" style="margin:0 0 14px;font-size:13px;max-width:760px">${this._esc(t.mrSubtitle)}</p>

        ${!this._mrLoaded ? `<div class="muted">${this._esc(t.mrLoading)}</div>` :
          !this._mrSources.length ? `<div class="preview-box warn">${this._esc(t.mrNoSources)}</div>` : `
            <div class="mr-picker-row">
              <label>${t.mrOldLabel}
                <select id="mr-old">
                  <option value="" ${!this._mrOldId ? "selected" : ""}>${this._esc(t.mrSelectPlaceholder)}</option>
                  ${this._mrSources.map((s) => `<option value="${this._esc(s.statistic_id)}" ${this._mrOldId === s.statistic_id ? "selected" : ""}>${this._esc(optionLabel(s))}</option>`).join("")}
                </select>
              </label>
              <button class="btn mr-swap-btn" id="btn-mr-swap" type="button" title="${this._esc(t.mrSwapBtn)}" aria-label="${this._esc(t.mrSwapBtn)}" ${this._busy || (!this._mrOldId && !this._mrNewId) ? "disabled" : ""}>⇄</button>
              <label>${t.mrNewLabel}
                <select id="mr-new">
                  <option value="" ${!this._mrNewId ? "selected" : ""}>${this._esc(t.mrSelectPlaceholder)}</option>
                  ${this._mrSources.map((s) => `<option value="${this._esc(s.statistic_id)}" ${this._mrNewId === s.statistic_id ? "selected" : ""}>${this._esc(optionLabel(s))}</option>`).join("")}
                </select>
              </label>
            </div>
            <div class="toolbar">
              <button class="btn primary" id="btn-mr-preview" ${canPreview ? "" : "disabled"}>${t.mrPreviewBtn}</button>
              ${p ? `<button class="btn danger" id="btn-mr-apply" ${canApply ? "" : "disabled"}>${t.mrApplyBtn}</button>` : ""}
            </div>

            ${this._mrError ? `
              <div class="preview-box error" style="margin-top:8px">
                <div>${this._esc(this._mrError)}</div>
                ${this._mrErrorCanSwap ? `
                  <div class="header-actions" style="margin-top:8px">
                    <button class="btn" id="btn-mr-swap-err">⇄ ${this._esc(t.mrSwapBtn)}</button>
                  </div>
                ` : ""}
              </div>
            ` : ""}

            ${p ? `
              <div class="preview-box neutral" style="margin-top:8px">
                <div><strong>${this._esc(t.mrOldRange)}:</strong> ${this._esc(this._fmtTs(p.old_first_ts))} – ${this._esc(this._fmtTs(p.old_last_ts))} · ${this._esc(fmtVal(p.old_end_sum, p.new_unit))} <span class="muted mono" style="font-size:11px">(${this._esc(p.old_statistic_id)})</span></div>
                <div style="margin-top:4px"><strong>${this._esc(t.mrNewRange)}:</strong> ${this._esc(this._fmtTs(p.new_first_ts))} – ${this._esc(this._fmtTs(p.new_last_ts))} · ${this._esc(fmtVal(p.new_start_sum, p.new_unit))} <span class="muted mono" style="font-size:11px">(${this._esc(p.new_statistic_id)})</span></div>
                <div style="margin-top:6px">
                  <strong>${this._esc(t.mrCopyLabel)}:</strong> ${this._esc(fmtInt(p.copied_count))} ·
                  <strong>${this._esc(t.mrShiftLabel)}:</strong> +${this._esc(fmtVal(p.offset, p.new_unit))} <span class="muted">${this._esc(t.mrShiftHours.replace("{n}", fmtInt(p.shifted_count)))}</span>
                </div>
                ${Number(p.overlap_hours || 0) === 0 ? `
                  <div style="margin-top:6px" class="muted">${this._esc(
                    Number(p.gap_hours || 0) > 0
                      ? t.mrGapNote.replace("{h}", fmtInt(p.gap_hours))
                      : t.mrNoOverlap
                  )}</div>
                ` : ""}
              </div>
              ${hasWarn ? `
                <div class="preview-box warn" style="margin-top:10px">
                  ${Number(p.overlap_hours || 0) > 0 ? `
                    <div>${this._esc(t.mrOverlapNote.replace("{h}", fmtInt(p.overlap_hours)))}</div>
                    ${largeOverlap ? `
                      <div style="margin-top:6px"><strong>${this._esc(t.mrLargeOverlapWarn.replace("{h}", fmtInt(p.overlap_hours)))}</strong></div>
                      <label class="chk block" style="margin-top:8px">
                        <input type="checkbox" id="chk-mr-overlap-ack" ${this._mrOverlapAck ? "checked" : ""} />
                        <span>${this._esc(t.mrLargeOverlapConfirm)}</span>
                      </label>
                    ` : ""}
                  ` : ""}
                  ${p.old_in_energy_dashboard ? `
                    <div style="${Number(p.overlap_hours || 0) > 0 ? "margin-top:10px;padding-top:10px;border-top:1px solid rgba(0,0,0,0.12)" : ""}">
                      <div>${this._esc(t.mrOldStillLinked)}</div>
                      <div class="header-actions" style="margin-top:8px">
                        <button class="btn" data-open-energy="1">${this._esc(t.openEnergySettingsBtn)}</button>
                      </div>
                    </div>
                  ` : ""}
                </div>
              ` : ""}
            ` : ""}

            ${done ? `
              <div class="preview-box" style="margin-top:10px">
                <div>${this._esc(t.mrDone
                  .replace("{copied}", fmtInt(done.copied_count))
                  .replace("{shifted}", fmtInt(done.shifted_count))
                  .replace("{offset}", String(Number(done.offset).toLocaleString(lang, { maximumFractionDigits: 3 })))
                  .replace("{unit}", done.new_unit || "")
                  .replace("{id}", done.backup_id || "")
                )}</div>
                ${done.old_in_energy_dashboard ? `
                  <div class="header-actions" style="margin-top:8px">
                    <button class="btn" data-open-energy="1">${this._esc(t.openEnergySettingsBtn)}</button>
                  </div>
                ` : ""}
              </div>
            ` : ""}
          `}
      </div>
    `;
  }

  async _runMeterReadingPreview() {
    const t = this._t();
    const rawVal = String(this._mrdValue ?? "").replace(",", ".").trim();
    const numVal = Number(rawVal);
    if (!this._mrdSensorId || !this._mrdDate || rawVal === "" || !Number.isFinite(numVal)) {
      this._mrdError = t.mrdEnterValue;
      this._render();
      return;
    }
    this._busy = true;
    this._mrdError = null;
    this._mrdDoneInfo = null;
    this._mrdPreview = null;
    this._render();
    try {
      this._mrdPreview = await this._hass.callWS({
        type: "energy_dashboard_toolbox/meter_reading_preview",
        statistic_id: this._mrdSensorId,
        reading_value: numVal,
        reading_date: this._mrdDate,
        reading_hour: Number(this._mrdHour || 12),
        mode: this._mrdMode,
        spread_start_date: this._mrdMode === "spread" && this._mrdSpreadStart ? this._mrdSpreadStart : null,
        reference_mode: this._mrdRefMode,
      });
    } catch (err) {
      this._mrdError = err.message || String(err);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _applyMeterReading() {
    const p = this._mrdPreview;
    if (!p || !Number(p.hours_count || 0)) return;
    const t = this._t();
    const lang = this._hass?.language || "en";
    const diffStr = `${Number(p.diff) >= 0 ? "+" : ""}${Number(p.diff).toLocaleString(lang, { maximumFractionDigits: 3 })}`;
    const msg = t.mrdConfirmApply
      .replace("{diff}", diffStr)
      .replace("{unit}", p.unit || "")
      .replace("{hours}", Number(p.hours_count).toLocaleString(lang));
    if (!window.confirm(msg)) return;
    const rawVal = String(this._mrdValue ?? "").replace(",", ".").trim();
    this._busy = true;
    this._mrdError = null;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/meter_reading_apply",
        statistic_id: this._mrdSensorId,
        reading_value: Number(rawVal),
        reading_date: this._mrdDate,
        reading_hour: Number(this._mrdHour || 12),
        mode: this._mrdMode,
        spread_start_date: this._mrdMode === "spread" && this._mrdSpreadStart ? this._mrdSpreadStart : null,
        reference_mode: this._mrdRefMode,
      });
      this._mrdDoneInfo = { ...res, unit: p.unit || "" };
      this._mrdPreview = null;
      this._loadOverview();
    } catch (err) {
      this._mrdError = err.message || String(err);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderDataRepair(t) {
    const lang = this._hass?.language || "en";
    const fmtVal = (v, u) => `${Number(v || 0).toLocaleString(lang, { maximumFractionDigits: 3 })}${u ? " " + u : ""}`;
    const fmtSigned = (v, u) => `${Number(v) > 0 ? "+" : ""}${Number(v || 0).toLocaleString(lang, { maximumFractionDigits: 3 })}${u ? " " + u : ""}`;
    const canAct = !this._busy && Boolean(this._drSensorId);
    const genericNames = new Set(["energie", "energy", "strom", "power", "gas", "wasser", "water", "waerme", "wärme", "fernwaerme", "fernwärme", "heat"]);
    const nameCounts = {};
    for (const s of this._mrSources) {
      const n = this._sensorName(s.statistic_id);
      nameCounts[n] = (nameCounts[n] || 0) + 1;
    }
    const optionLabel = (s) => {
      const name = this._sensorName(s.statistic_id);
      const needsId = nameCounts[name] > 1 || genericNames.has(name.trim().toLowerCase());
      const tag = s.in_energy_dashboard ? ` · ${t.mrEnergyTag}` : "";
      const idHint = needsId && name !== s.statistic_id ? ` · ${s.statistic_id}` : "";
      return `${name} (${s.unit}${tag}${idHint})`;
    };
    const selSrc = this._mrSources.find((s) => s.statistic_id === this._drSensorId);
    const unit = selSrc ? selSrc.unit : "";

    return `
      <div class="card">
        <h3 style="margin-bottom:4px">${this._esc(this._drMode === "scale" ? t.drTitleScale : this._drMode === "shift" ? t.drTitleShift : t.drTitleGaps)}</h3>
        <p class="muted" style="margin:0 0 14px;font-size:13px;max-width:780px">${this._esc(this._drMode === "scale" ? t.drSubScale : this._drMode === "shift" ? t.drSubShift : t.drSubGaps)}</p>

        ${!this._mrLoaded ? `<div class="muted">${this._esc(t.mrLoading)}</div>` :
          !this._mrSources.length ? `<div class="preview-box warn">${this._esc(t.mrNoSources)}</div>` : `
            <div class="form-grid" style="margin-top:0;margin-bottom:12px">
              <label style="grid-column:1 / -1">${this._esc(t.mrdSensorLabel)}
                <select id="dr-sensor">
                  <option value="" ${!this._drSensorId ? "selected" : ""}>${this._esc(t.mrSelectPlaceholder)}</option>
                  ${this._mrSources.map((s) => `<option value="${this._esc(s.statistic_id)}" ${this._drSensorId === s.statistic_id ? "selected" : ""}>${this._esc(optionLabel(s))}</option>`).join("")}
                </select>
              </label>
              <label>${this._esc(t.bcFrom)}
                <input type="date" id="dr-start" value="${this._esc(this._drStartDate)}" />
              </label>
              <label>${this._esc(t.bcUntil)}
                <input type="date" id="dr-end" value="${this._esc(this._drEndDate)}" />
              </label>
              ${this._drMode === "gaps" ? `
                <label>${this._esc(t.drMinMissingLabel)}
                  <input type="number" id="dr-min-missing" min="1" max="720" value="${this._esc(this._drMinMissing)}" />
                </label>
              ` : this._drMode === "scale" ? `
                <label>${this._esc(t.drFactorLabel)}
                  <select id="dr-factor">
                    <option value="" ${!this._drFactor ? "selected" : ""}>${this._esc(t.drFactorPlaceholder)}</option>
                    ${(lang.startsWith("de") ? [
                      ["0.001", "durch 1.000 (Wh → kWh / L → m³)"],
                      ["0.01", "durch 100"],
                      ["0.1", "durch 10"],
                      ["10", "mal 10"],
                      ["100", "mal 100"],
                      ["1000", "mal 1.000 (kWh → Wh / m³ → L)"],
                    ] : [
                      ["0.001", "divide by 1,000 (Wh → kWh / L → m³)"],
                      ["0.01", "divide by 100"],
                      ["0.1", "divide by 10"],
                      ["10", "multiply by 10"],
                      ["100", "multiply by 100"],
                      ["1000", "multiply by 1,000 (kWh → Wh / m³ → L)"],
                    ]).map(([val, lbl]) => `<option value="${val}" ${this._drFactor === val ? "selected" : ""}>${this._esc(lbl)}</option>`).join("")}
                  </select>
                </label>
              ` : `
                <label>${this._esc(t.drShiftLabel)}
                  <select id="dr-shift">
                    ${["-2", "-1", "1", "2"].map((val) => `<option value="${val}" ${String(this._drShiftHours) === val ? "selected" : ""}>${Number(val) > 0 ? "+" : ""}${val} Std.</option>`).join("")}
                  </select>
                </label>
              `}
            </div>

            ${this._drMode === "gaps" ? `
              <div class="toolbar">
                <button class="btn primary" id="btn-dr-gap-scan" type="button" ${canAct ? "" : "disabled"}>${this._esc(t.drScanGapsBtn)}</button>
                ${this._drGaps && this._drGapSelected.size > 0 ? `<button class="btn danger" id="btn-dr-gap-apply" type="button" ${this._busy ? "disabled" : ""}>${this._esc(t.drApplyGapsBtn.replace("{n}", String(this._drGapSelected.size)))}</button>` : ""}
              </div>
              <p class="muted" style="margin:0 0 10px;font-size:12px">${this._esc(t.drGapNote)}</p>
              ${this._drGaps !== null ? (this._drGaps.length === 0 ? `<div class="note-box">${this._esc(t.drNoGaps)}</div>` : `
                <div class="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th style="width:32px"></th>
                        <th>${this._esc(t.drColGapPeriod)}</th>
                        <th class="num-col">${this._esc(t.drColMissing)}</th>
                        <th class="num-col">${this._esc(t.drColCatchup)}</th>
                        <th class="num-col">${this._esc(t.drColSlice)}</th>
                      </tr>
                    </thead>
                    <tbody>
                      ${this._drGaps.map((g) => {
                        const key = String(g.catchup_ts);
                        return `
                          <tr>
                            <td><input type="checkbox" data-dr-gap="${this._esc(key)}" ${this._drGapSelected.has(key) ? "checked" : ""}/></td>
                            <td class="mono" style="font-size:12px">${this._esc(this._fmtTs(g.prev_ts))} → ${this._esc(this._fmtTs(g.catchup_ts))}</td>
                            <td class="mono num-col">${this._esc(g.missing_hours)} h</td>
                            <td class="mono num-col">${this._esc(fmtVal(g.catchup_delta, unit))}</td>
                            <td class="mono num-col">${this._esc(fmtVal(g.per_hour_slice, unit))}</td>
                          </tr>
                        `;
                      }).join("")}
                    </tbody>
                  </table>
                </div>
              `) : ""}
            ` : this._drMode === "scale" ? `
              <div class="toolbar">
                <button class="btn primary" id="btn-dr-scale-preview" type="button" ${canAct && this._drFactor ? "" : "disabled"}>${this._esc(t.drScalePreviewBtn)}</button>
                ${this._drScalePreview && Number(this._drScalePreview.hours_count || 0) > 0 ? `<button class="btn danger" id="btn-dr-scale-apply" type="button" ${this._busy || !this._drScaleAck ? "disabled" : ""}>${this._esc(t.drScaleApplyBtn)}</button>` : ""}
              </div>
              <p class="muted" style="margin:0 0 10px;font-size:12px">${this._esc(t.drScaleExample)}</p>
              ${this._drScalePreview ? (() => {
                const sp = this._drScalePreview;
                const isLarge = Math.abs(Number(sp.total_adjustment || 0)) >= 100 || Number(sp.factor) >= 10 || Number(sp.factor) <= 0.1;
                return `
                  <div class="preview-box ${isLarge ? "warn" : "neutral"}">
                    <div><strong>${this._esc(this._sensorName(sp.statistic_id))}</strong> · ${this._esc(this._drStartDate)} – ${this._esc(this._drEndDate)}</div>
                    <div style="margin-top:4px">${this._esc(t.drScaleSummary
                      .replace("{hours}", String(sp.hours_count))
                      .replace("{old}", fmtVal(sp.old_total, sp.unit))
                      .replace("{new}", fmtVal(sp.new_total, sp.unit))
                      .replace("{adj}", fmtSigned(sp.total_adjustment, sp.unit))
                    )}</div>
                    ${Number(sp.hours_count || 0) > 0 ? `
                      ${isLarge ? `<div style="margin-top:6px"><strong>${this._esc(t.drScaleWarnLarge.replace("{adj}", fmtSigned(sp.total_adjustment, sp.unit)))}</strong></div>` : ""}
                      <label class="chk block" style="margin-top:8px">
                        <input type="checkbox" id="chk-dr-scale-ack" ${this._drScaleAck ? "checked" : ""} />
                        <span>${this._esc(t.drScaleAckLabel)}</span>
                      </label>
                    ` : ""}
                  </div>
                `;
              })() : ""}
            ` : `
              <div class="toolbar">
                <button class="btn primary" id="btn-dr-shift-preview" type="button" ${canAct ? "" : "disabled"}>${this._esc(t.drShiftPreviewBtn)}</button>
                ${this._drShiftPreview && Number(this._drShiftPreview.hours_count || 0) > 0 ? `<button class="btn danger" id="btn-dr-shift-apply" type="button" ${this._busy || !this._drShiftAck ? "disabled" : ""}>${this._esc(t.drShiftApplyBtn)}</button>` : ""}
              </div>
              ${this._drShiftPreview ? `
                <div class="preview-box neutral">
                  <div><strong>${this._esc(this._sensorName(this._drShiftPreview.statistic_id))}</strong> · ${this._esc(this._drStartDate)} – ${this._esc(this._drEndDate)}</div>
                  <div style="margin-top:4px">${this._esc(t.drShiftSummary
                    .replace("{win}", String(this._drShiftPreview.window_hours))
                    .replace("{hours}", String(this._drShiftPreview.hours_count))
                    .replace("{net}", fmtSigned(this._drShiftPreview.net_adjustment, this._drShiftPreview.unit))
                  )}</div>
                  ${Number(this._drShiftPreview.hours_count || 0) > 0 ? `
                    <label class="chk block" style="margin-top:8px">
                      <input type="checkbox" id="chk-dr-shift-ack" ${this._drShiftAck ? "checked" : ""} />
                      <span>${this._esc(t.drShiftAckLabel)}</span>
                    </label>
                  ` : ""}
                </div>
              ` : ""}
            `}

            ${this._drError ? `<div class="preview-box error" style="margin-top:10px">${this._esc(this._drError)}</div>` : ""}
            ${this._drDoneMsg ? `<div class="preview-box" style="margin-top:10px">${this._esc(this._drDoneMsg)}</div>` : ""}
          `}
      </div>
    `;
  }

  async _runDataRepairGapScan() {
    this._busy = true;
    this._drError = null;
    this._drDoneMsg = null;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/data_repair_gaps_scan",
        statistic_id: this._drSensorId,
        min_missing_hours: Number(this._drMinMissing || 2),
        start_date: this._drStartDate || null,
        end_date: this._drEndDate || null,
      });
      this._drGaps = res.gaps || [];
      this._drGapSelected = new Set(this._drGaps.map((g) => String(g.catchup_ts)));
    } catch (err) {
      this._drError = err.message || String(err);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _applyDataRepairGaps() {
    const t = this._t();
    if (!this._drGapSelected.size) return;
    if (!window.confirm(t.drConfirmGaps.replace("{n}", String(this._drGapSelected.size)))) return;
    this._busy = true;
    this._drError = null;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/data_repair_gaps_apply",
        statistic_id: this._drSensorId,
        catchup_timestamps: Array.from(this._drGapSelected).map(Number),
        min_missing_hours: Number(this._drMinMissing || 2),
      });
      this._drDoneMsg = t.drGapDone
        .replace("{gaps}", String(res.filled_gaps))
        .replace("{hours}", String(res.inserted_hours))
        .replace("{id}", res.backup_id || "—");
      this._drGaps = null;
      this._drGapSelected = new Set();
      this._loadOverview();
    } catch (err) {
      this._drError = err.message || String(err);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _runDataRepairScale(apply = false) {
    const t = this._t();
    if (apply) {
      const p = this._drScalePreview;
      if (!p || !this._drScaleAck) return;
      const lang = this._hass?.language || "en";
      const fmtV = (v, u) => `${Number(v || 0).toLocaleString(lang, { maximumFractionDigits: 3 })}${u ? " " + u : ""}`;
      if (!window.confirm(t.drConfirmScale
        .replace("{hours}", String(p.hours_count))
        .replace("{old}", fmtV(p.old_total, p.unit))
        .replace("{new}", fmtV(p.new_total, p.unit)))) return;
    }
    this._busy = true;
    this._drError = null;
    if (!apply) { this._drDoneMsg = null; this._drScaleAck = false; }
    this._render();
    try {
      const res = await this._hass.callWS({
        type: apply ? "energy_dashboard_toolbox/data_repair_scale_apply" : "energy_dashboard_toolbox/data_repair_scale_preview",
        statistic_id: this._drSensorId,
        start_date: this._drStartDate,
        end_date: this._drEndDate,
        factor: Number(this._drFactor),
      });
      if (apply) {
        this._drDoneMsg = t.drScaleDone
          .replace("{hours}", String(res.hours_count))
          .replace("{adj}", `${Number(res.total_adjustment) > 0 ? "+" : ""}${res.total_adjustment}`)
          .replace("{id}", res.backup_id || "—");
        this._drScalePreview = null;
        this._loadOverview();
      } else {
        this._drScalePreview = res;
      }
    } catch (err) {
      this._drError = err.message || String(err);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _runDataRepairShift(apply = false) {
    const t = this._t();
    if (apply) {
      const p = this._drShiftPreview;
      if (!p || !this._drShiftAck) return;
      if (!window.confirm(t.drConfirmShift
        .replace("{shift}", String(this._drShiftHours))
        .replace("{hours}", String(p.hours_count)))) return;
    }
    this._busy = true;
    this._drError = null;
    if (!apply) { this._drDoneMsg = null; this._drShiftAck = false; }
    this._render();
    try {
      const res = await this._hass.callWS({
        type: apply ? "energy_dashboard_toolbox/data_repair_shift_apply" : "energy_dashboard_toolbox/data_repair_shift_preview",
        statistic_id: this._drSensorId,
        start_date: this._drStartDate,
        end_date: this._drEndDate,
        shift_hours: Number(this._drShiftHours),
      });
      if (apply) {
        this._drDoneMsg = t.drShiftDone
          .replace("{hours}", String(res.hours_count))
          .replace("{net}", String(res.net_adjustment))
          .replace("{id}", res.backup_id || "—");
        this._drShiftPreview = null;
        this._loadOverview();
      } else {
        this._drShiftPreview = res;
      }
    } catch (err) {
      this._drError = err.message || String(err);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderMeterReading(t) {
    const lang = this._hass?.language || "en";
    const fmtVal = (v, unit) => `${Number(v || 0).toLocaleString(lang, { maximumFractionDigits: 3 })}${unit ? " " + unit : ""}`;
    const fmtSigned = (v, unit) => `${Number(v) > 0 ? "+" : ""}${Number(v || 0).toLocaleString(lang, { maximumFractionDigits: 3 })}${unit ? " " + unit : ""}`;
    const fmtInt = (v) => Number(v || 0).toLocaleString(lang);
    const p = this._mrdPreview;
    const done = this._mrdDoneInfo;
    const selectedSrc = this._mrSources.find((s) => s.statistic_id === this._mrdSensorId);
    const unitLabel = selectedSrc ? selectedSrc.unit : "";
    const genericNames = new Set(["energie", "energy", "strom", "power", "gas", "wasser", "water", "waerme", "wärme", "fernwaerme", "fernwärme", "heat"]);
    const nameCounts = {};
    for (const s of this._mrSources) {
      const n = this._sensorName(s.statistic_id);
      nameCounts[n] = (nameCounts[n] || 0) + 1;
    }
    const optionLabel = (s) => {
      const name = this._sensorName(s.statistic_id);
      const needsId = nameCounts[name] > 1 || genericNames.has(name.trim().toLowerCase());
      const tag = s.in_energy_dashboard ? ` · ${t.mrEnergyTag}` : "";
      const idHint = needsId && name !== s.statistic_id ? ` · ${s.statistic_id}` : "";
      return `${name} (${s.unit}${tag}${idHint})`;
    };
    const canPreview = !this._busy && Boolean(this._mrdSensorId) && Boolean(this._mrdDate) && String(this._mrdValue ?? "").trim() !== "";
    const canApply = !this._busy && Boolean(p) && Number(p.hours_count || 0) > 0;
    const hoursOptions = Array.from({ length: 24 }, (_, h) => {
      const hs = String(h).padStart(2, "0");
      return `<option value="${h}" ${String(this._mrdHour) === String(h) ? "selected" : ""}>${hs}:00</option>`;
    }).join("");

    const diffColor = !p ? "" : Math.abs(Number(p.diff || 0)) < 0.0001 ? "var(--success-color, #2e7d32)" : Number(p.diff) > 0 ? "var(--warning-color, #ed6c02)" : "var(--error-color, #d32f2f)";

    return `
      ${p ? `
        <div class="grid">
          <div class="kpi">
            <div class="kpi-label">${this._esc(t.mrdKpiReal)}</div>
            <div class="kpi-val">${this._esc(fmtVal(p.reading_value, p.unit))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(this._mrdDate)} · ${this._esc(String(this._mrdHour).padStart(2, "0"))}:00</div>
          </div>
          <div class="kpi">
            <div class="kpi-label">${this._esc(t.mrdKpiHa)}</div>
            <div class="kpi-val">${this._esc(fmtVal(p.ha_value, p.unit))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(p.reference_used === "state" ? t.mrdBasisState : t.mrdBasisSum)}</div>
          </div>
          <div class="kpi">
            <div class="kpi-label">${this._esc(t.mrdKpiDiff)}</div>
            <div class="kpi-val" style="color:${diffColor}">${this._esc(fmtSigned(p.diff, p.unit))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(Math.abs(Number(p.diff || 0)) < 0.0001 ? t.mrdMatch : Number(p.diff) > 0 ? t.mrdMissing : t.mrdExcess)}</div>
          </div>
        </div>
      ` : ""}

      <div class="card">
        <h3 style="margin-bottom:4px">${this._esc(t.mrdTitle)}</h3>
        <p class="muted" style="margin:0 0 14px;font-size:13px;max-width:760px">${this._esc(t.mrdSubtitle)}</p>

        ${!this._mrLoaded ? `<div class="muted">${this._esc(t.mrLoading)}</div>` :
          !this._mrSources.length ? `<div class="preview-box warn">${this._esc(t.mrNoSources)}</div>` : `
            <div class="form-grid" style="margin-top:0;margin-bottom:14px">
              <label style="grid-column:1 / -1">${this._esc(t.mrdSensorLabel)}
                <select id="mrd-sensor">
                  <option value="" ${!this._mrdSensorId ? "selected" : ""}>${this._esc(t.mrSelectPlaceholder)}</option>
                  ${this._mrSources.map((s) => `<option value="${this._esc(s.statistic_id)}" ${this._mrdSensorId === s.statistic_id ? "selected" : ""}>${this._esc(optionLabel(s))}</option>`).join("")}
                </select>
              </label>
              <label>${this._esc(t.mrdDateLabel)}
                <input type="date" id="mrd-date" value="${this._esc(this._mrdDate)}" />
              </label>
              <label>${this._esc(t.mrdHourLabel)}
                <select id="mrd-hour">${hoursOptions}</select>
              </label>
              <label>${this._esc(t.mrdValueLabel)}${unitLabel ? ` (${this._esc(unitLabel)})` : ""}
                <input type="text" inputmode="decimal" id="mrd-value" placeholder="${this._esc(t.mrdValuePlaceholder)}" value="${this._esc(this._mrdValue)}" />
              </label>
              <label>${this._esc(t.mrdRefLabel)}
                <select id="mrd-ref">
                  <option value="state" ${this._mrdRefMode === "state" ? "selected" : ""}>${this._esc(t.mrdRefState)}</option>
                  <option value="sum" ${this._mrdRefMode === "sum" ? "selected" : ""}>${this._esc(t.mrdRefSum)}</option>
                </select>
              </label>
              <label>${this._esc(t.mrdModeLabel)}
                <select id="mrd-mode">
                  <option value="single" ${this._mrdMode === "single" ? "selected" : ""}>${this._esc(t.mrdModeSingle)}</option>
                  <option value="spread" ${this._mrdMode === "spread" ? "selected" : ""}>${this._esc(t.mrdModeSpread)}</option>
                </select>
              </label>
              ${this._mrdMode === "spread" ? `
                <label>${this._esc(t.mrdSpreadStartLabel)}
                  <input type="date" id="mrd-spread-start" value="${this._esc(this._mrdSpreadStart)}" />
                </label>
              ` : ""}
            </div>

            <div class="toolbar">
              <button class="btn primary" id="btn-mrd-preview" ${canPreview ? "" : "disabled"}>${this._esc(t.mrdPreviewBtn)}</button>
              <button class="btn" id="btn-mrd-save-ref" type="button" ${canPreview ? "" : "disabled"}>${this._esc(t.mrdSaveRefBtn)}</button>
              ${p && Number(p.hours_count || 0) > 0 ? `<button class="btn danger" id="btn-mrd-apply" ${canApply ? "" : "disabled"}>${this._esc(t.mrdApplyBtn)}</button>` : ""}
            </div>

            ${this._mrdError ? `<div class="preview-box error" style="margin-top:8px">${this._esc(this._mrdError)}</div>` : ""}

            ${p ? (Number(p.hours_count || 0) === 0 ? `
              <div class="preview-box neutral" style="margin-top:10px">${this._esc(t.mrdNoDiffNote)}</div>
            ` : `
              <div class="preview-box neutral" style="margin-top:10px">
                <div><strong>${this._esc(t.mrdPreviewSummary.replace("{diff}", fmtSigned(p.diff, p.unit)).replace("{unit}", "").replace("  ", " ").replace("{hours}", fmtInt(p.hours_count)))}</strong>${p.hours_count > 1 ? this._esc(t.mrdPreviewPerHour.replace("{per}", fmtSigned(p.per_hour_delta, p.unit))) : ""}</div>
                <div class="muted" style="margin-top:4px;font-size:12px">${this._esc(t.mrdPreviewTarget.replace("{ts}", this._fmtTs(p.target_ts)))}</div>
                <div class="muted" style="margin-top:2px;font-size:12px">${this._esc(t.mrdPreviewBoth.replace("{st}", p.ha_state !== null ? fmtVal(p.ha_state, p.unit) : "—").replace("{sm}", p.ha_sum !== null ? fmtVal(p.ha_sum, p.unit) : "—"))}</div>
              </div>
            `) : ""}

            ${done ? `
              <div class="preview-box" style="margin-top:10px">
                <div>${this._esc(t.mrdDone
                  .replace("{hours}", fmtInt(done.adjusted_hours))
                  .replace("{diff}", fmtSigned(done.diff, ""))
                  .replace("{unit}", done.unit || "")
                  .replace("{id}", done.backup_id || "—")
                )}</div>
                <div class="header-actions" style="margin-top:8px">
                  <button class="btn" id="btn-mrd-backups" type="button">${this._esc(t.mrdGoBackups)}</button>
                </div>
              </div>
            ` : ""}

            <p class="muted" style="margin:12px 0 0;font-size:12px">${this._esc(t.mrdNote)}</p>
          `}
      </div>

      <div class="card" style="margin-top:16px">
        <h3 style="margin-bottom:4px">${this._esc(t.mrdDriftTitle)}</h3>
        <p class="muted" style="margin:0 0 12px;font-size:13px;max-width:780px">${this._esc(
          t.mrdDriftSub.replace("{t}", Number(this._mrdDriftThreshold ?? 2).toLocaleString(lang, { maximumFractionDigits: 2 }))
        )}</p>
        ${!this._mrdRefs.length ? `<div class="muted" style="font-size:13px">${this._esc(t.mrdDriftEmpty)}</div>` : `
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>${this._esc(t.mrdDriftColSensor)}</th>
                  <th class="num-col">${this._esc(t.mrdDriftColRef)}</th>
                  <th class="num-col">${this._esc(t.mrdDriftColHa)}</th>
                  <th class="num-col">${this._esc(t.mrdDriftColDiff)}</th>
                  <th class="num-col">${this._esc(t.mrdDriftColProjected)}</th>
                  <th>${this._esc(t.mrdDriftColStatus)}</th>
                  <th></th>
                </tr>
              </thead>
              <tbody>
                ${this._mrdRefs.map((r) => {
                  const pctStr = r.drift_pct !== null && r.drift_pct !== undefined
                    ? `${Number(r.drift_pct) > 0 ? "+" : ""}${Number(r.drift_pct).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} %`
                    : "—";
                  const badgeCls = r.status === "alert" ? "warn" : r.status === "missing_data" ? "muted-b" : "ok";
                  const badgeTxt = r.status === "alert" ? t.mrdDriftStatusAlert : r.status === "missing_data" ? t.mrdDriftStatusMissing : t.mrdDriftStatusOk;
                  return `
                    <tr>
                      <td>
                        <div><strong>${this._esc(this._sensorName(r.statistic_id))}</strong></div>
                        <div class="muted mono" style="font-size:11px">${this._esc(r.ref_date || "")} ${String(r.ref_hour ?? 0).padStart(2, "0")}:00</div>
                      </td>
                      <td class="mono num-col">${this._esc(fmtVal(r.ref_value, r.unit))}</td>
                      <td class="mono num-col">${r.ref_ha_value !== undefined && r.ref_ha_value !== null ? this._esc(fmtVal(r.ref_ha_value, r.unit)) : "—"}</td>
                      <td class="mono num-col">
                        <div>${r.baseline_diff !== undefined && r.baseline_diff !== null ? this._esc(fmtSigned(r.baseline_diff, r.unit)) : "—"}</div>
                        <div class="muted" style="font-size:11px">${this._esc(pctStr)}</div>
                      </td>
                      <td class="mono num-col">${r.projected_meter_now !== undefined && r.projected_meter_now !== null ? this._esc(fmtVal(r.projected_meter_now, r.unit)) : "—"}</td>
                      <td><span class="badge ${badgeCls}">${this._esc(badgeTxt)}</span></td>
                      <td class="num-col"><button class="btn" type="button" data-mrd-del-ref="${this._esc(r.statistic_id)}">${this._esc(t.deleteBtn)}</button></td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}
      </div>
    `;
  }

  async _loadMeterRefs() {
    this._mrdRefsLoaded = true;
    try {
      const res = await this._hass.callWS({ type: "energy_dashboard_toolbox/meter_ref_list" });
      this._mrdRefs = Array.isArray(res?.items) ? res.items : [];
      if (res && res.threshold_pct !== undefined) {
        this._mrdDriftThreshold = Number(res.threshold_pct);
      }
    } catch {
      // ignore if unavailable
    }
    this._render();
  }

  async _saveMeterRef() {
    const t = this._t();
    if (!this._mrdSensorId || !this._mrdDate) return;
    const rawVal = Number(String(this._mrdValue).replace(",", "."));
    if (!Number.isFinite(rawVal)) {
      this._showToast(t.mrdEnterValue, true);
      return;
    }
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/meter_ref_save",
        statistic_id: this._mrdSensorId,
        ref_value: rawVal,
        ref_date: this._mrdDate,
        ref_hour: Number(this._mrdHour || 12),
        reference_mode: this._mrdRefMode || "state",
      });
      this._mrdRefs = Array.isArray(res?.items) ? res.items : this._mrdRefs;
      this._showToast(t.mrdDriftSaved);
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _deleteMeterRef(statId) {
    const t = this._t();
    const name = this._sensorName(statId);
    if (!window.confirm(t.mrdDriftDeleteConfirm.replace("{name}", name))) return;
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/meter_ref_delete",
        statistic_id: statId,
      });
      this._mrdRefs = Array.isArray(res?.items) ? res.items : [];
      this._showToast(t.mrdDriftDeleted);
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
    this._render();
  }

  async _loadLastOvertracking() {
    this._otLoaded = true;
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/overtracking_last_scan",
      });
      if (res && res.scan) {
        this._otScan = res.scan;
        this._otSelected = new Set((this._otScan.items || []).map((i) => String(i.start_ts)));
      }
    } catch {
      // ignore if unavailable
    }
    this._render();
  }

  async _runOvertrackingScan() {
    this._busy = true;
    this._render();
    try {
      this._otScan = await this._hass.callWS({
        type: "energy_dashboard_toolbox/overtracking_scan",
      });
      this._otSelected = new Set((this._otScan.items || []).map((i) => String(i.start_ts)));
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _applyOvertrackingFix() {
    const t = this._t();
    if (!this._otSelected.size) return;
    if (!window.confirm(t.otConfirm.replace("{n}", String(this._otSelected.size)))) return;
    const start_timestamps = Array.from(this._otSelected).map((v) => Number(v));
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/overtracking_fix",
        start_timestamps,
      });
      this._otScan = res.scan || this._otScan;
      this._otSelected = new Set(((this._otScan && this._otScan.items) || []).map((i) => String(i.start_ts)));
      this._showToast(
        t.otApplied.replace("{n}", String(res.applied)).replace("{id}", res.backup_id || "")
      );
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderOvertracking(t) {
    const otMin = Number(this._overview?.options?.overtracking_min_kwh ?? 0).toLocaleString(
      this._hass?.language || "en",
      { minimumFractionDigits: 3, maximumFractionDigits: 3 }
    );
    const otScopeLine = t.otScope.replace("{min}", otMin);
    if (!this._otScan) {
      return `
        <div class="card">
          <h3>${t.otTitle}</h3>
          <p class="muted" style="margin:0 0 6px;font-size:13px;max-width:720px">${this._esc(otScopeLine)}</p>
          <p class="muted" style="margin:0 0 14px;max-width:700px">${this._esc(t.otIntro)}</p>
          <button class="btn primary" id="btn-ot-scan" ${this._busy ? "disabled" : ""}>${this._busy ? t.scanning : t.otScanBtn}</button>
        </div>
      `;
    }
    const items = this._otScan.items || [];
    const shiftCount = items.filter((i) => Boolean(i.likely_timing_shift)).length;
    const dupCount = items.length - shiftCount;
    if (this._otFilter === "shift" && shiftCount === 0) this._otFilter = "all";
    if (this._otFilter === "check" && dupCount === 0) this._otFilter = "all";
    const visItems = this._otFilter === "shift"
      ? items.filter((i) => Boolean(i.likely_timing_shift))
      : this._otFilter === "check"
        ? items.filter((i) => !i.likely_timing_shift)
        : items;
    const visSelCount = visItems.filter((i) => this._otSelected.has(String(i.start_ts))).length;
    const scannedAt = this._otScan.scanned_at
      ? new Date(this._otScan.scanned_at).toLocaleString(this._hass?.language || "en")
      : null;
    const fmtKwh = (v) => `${Number(v).toLocaleString(this._hass?.language || "en", { minimumFractionDigits: 3, maximumFractionDigits: 3 })} kWh`;
    return `
      <div class="card">
        <h3 style="margin-bottom:4px">${t.otTitle}</h3>
        <p class="muted" style="margin:0 0 4px;font-size:13px">${this._esc(otScopeLine)}</p>
        <p class="muted" style="margin:0 0 14px">
          ${scannedAt ? `${t.lastScanned}: <strong>${this._esc(scannedAt)}</strong> · ` : ""}${items.length} ${t.otFound} ${this._otScan.device_count || 0} ${t.statsUnit}.
        </p>
        ${items.length === 0 ? `
          <div class="preview-box" style="margin-bottom:12px">${this._esc(t.otAllClean)}</div>
          <button class="btn primary" id="btn-ot-scan" ${this._busy ? "disabled" : ""}>${this._busy ? t.scanning : t.rescanBtn}</button>
        ` : `
          <div class="toolbar">
            <button class="btn" id="btn-ot-scan" ${this._busy ? "disabled" : ""}>${this._busy ? t.scanning : t.rescanBtn}</button>
            <label>${t.otColHint}:
              <select id="ot-filter-select">
                <option value="all" ${this._otFilter === "all" ? "selected" : ""}>${this._esc(t.typeFilterAll)} (${items.length})</option>
                ${shiftCount > 0 ? `<option value="shift" ${this._otFilter === "shift" ? "selected" : ""}>${this._esc(t.otShiftLikely)} (${shiftCount})</option>` : ""}
                ${dupCount > 0 ? `<option value="check" ${this._otFilter === "check" ? "selected" : ""}>${this._esc(t.otCheckDouble)} (${dupCount})</option>` : ""}
              </select>
            </label>
            <button class="btn primary" id="btn-ot-fix" ${this._busy || !this._otSelected.size ? "disabled" : ""}>${t.otApplyBtn} (${this._otSelected.size})</button>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th><input type="checkbox" id="chk-all-ot" ${visItems.length > 0 && visSelCount === visItems.length ? "checked" : ""} title="${t.selectAllTitle}"/></th>
                  <th>${t.colTime}</th>
                  <th>${t.otColGrid}</th>
                  <th>${t.otColDevices}</th>
                  <th>${t.otColOver}</th>
                  <th>${t.otColTopDev}</th>
                  <th>${t.otColHint}</th>
                </tr>
              </thead>
              <tbody>
                ${visItems.map((it) => {
                  const key = String(it.start_ts);
                  const checked = this._otSelected.has(key) ? "checked" : "";
                  return `
                    <tr>
                      <td><input type="checkbox" class="ot-chk" data-key="${this._esc(key)}" ${checked}/></td>
                      <td class="mono">${this._esc(this._fmtTs(it.start_ts))}</td>
                      <td class="mono">${this._esc(fmtKwh(it.grid_kwh))}</td>
                      <td class="mono">${this._esc(fmtKwh(it.devices_kwh))}</td>
                      <td class="mono" style="color:#db4437">-${this._esc(fmtKwh(it.over_kwh))}</td>
                      <td>${it.top_device_id ? `${this._sensorCell(it.top_device_id)} <span class="muted">(${this._esc(fmtKwh(it.top_device_kwh))})</span>` : "—"}</td>
                      <td><span class="badge ${it.likely_timing_shift ? "info" : "warn"}">${this._esc(it.likely_timing_shift ? t.otShiftLikely : t.otCheckDouble)}</span></td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}
      </div>
    `;
  }

  async _loadLastScan() {
    this._scanLoaded = true;
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/spike_last_scan",
      });
      if (res && res.scan) {
        this._scanResult = res.scan;
        this._selected = new Set(
          (this._scanResult.plan || []).map((p) => `${p.statistic_id}|${p.start_ts}`)
        );
      }
      if (res && Array.isArray(res.ignored)) {
        this._ignored = res.ignored;
        this._selectedIgnored = new Set();
      }
    } catch {
      // ignore if unavailable
    }
    this._render();
  }

  async _loadCostProfiles() {
    try {
      const res = await this._hass.callWS({ type: "energy_dashboard_toolbox/cost_backfill_list" });
      this._costProfiles = res.items || [];
      this._costSources = res.available_sources || [];
      this._costAllSources = res.all_energy_sources && res.all_energy_sources.length
        ? res.all_energy_sources
        : this._costSources;
      this._costAllCostStats = res.all_cost_statistics || [];
      this._costCurrency = res.currency || "EUR";
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
    this._render();
  }

  _openCostForm(existing = null) {
    const today = new Date().toISOString().slice(0, 10);
    if (existing) {
      this._costForm = {
        step: 2,
        id: existing.id,
        name: existing.name,
        source_statistic: existing.source_statistic,
        cost_statistic: existing.cost_statistic,
        mode: existing.mode || "backfill",
        range_start: existing.range_start ? String(existing.range_start).slice(0, 10) : "",
        range_cutoff: existing.range_cutoff ? String(existing.range_cutoff).slice(0, 10) : "",
        detected: null,
        periods: (existing.periods || []).map((p) => ({
          start: p.start,
          end: p.end || "",
          price: p.price,
          use_off_peak: p.off_peak_price !== null && p.off_peak_price !== undefined,
          off_peak_price: p.off_peak_price ?? "",
          off_peak_start: p.off_peak_start || "22:00",
          off_peak_end: p.off_peak_end || "06:00",
        })),
      };
      this._detectCostRange();
    } else {
      const firstSrc = (this._costAllSources.length ? this._costAllSources : this._costSources)[0] || { statistic_id: "", cost_statistic_id: "" };
      this._costForm = {
        step: 1,
        id: "",
        name: "",
        source_statistic: firstSrc.statistic_id,
        cost_statistic: firstSrc.cost_statistic_id || (firstSrc.statistic_id ? `${firstSrc.statistic_id}_cost` : ""),
        mode: "backfill",
        range_start: "",
        range_cutoff: "",
        detected: null,
        periods: [{
          start: `${today.slice(0, 7)}-01`,
          end: "",
          price: "",
          use_off_peak: false,
          off_peak_price: "",
          off_peak_start: "22:00",
          off_peak_end: "06:00",
        }],
      };
    }
    this._render();
  }

  async _detectCostRange() {
    if (!this._costForm || !this._costForm.source_statistic) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/cost_backfill_detect",
        source_statistic: this._costForm.source_statistic,
        cost_statistic: this._costForm.cost_statistic || `${this._costForm.source_statistic}_cost`,
      });
      this._costForm.detected = res;
      if (!this._costForm.id) {
        this._costForm.mode = res.recommended_mode || "backfill";
        if (this._costForm.mode === "fix") {
          this._costForm.range_cutoff = "";
        } else if (res.first_cost && !this._costForm.range_cutoff) {
          this._costForm.range_cutoff = String(res.first_cost).slice(0, 10);
        }
        if (res.first_source && !this._costForm.range_start) {
          this._costForm.range_start = String(res.first_source).slice(0, 10);
        }
        if (res.first_source && this._costForm.periods.length === 1 && !this._costForm.periods[0].price) {
          this._costForm.periods[0].start = String(res.first_source).slice(0, 10);
        }
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _computeJsDateGaps(firstStr, lastStr, periods) {
    if (!firstStr || !lastStr || firstStr > lastStr) return [];
    const sorted = (periods || [])
      .filter((p) => p.start)
      .slice()
      .sort((a, b) => a.start.localeCompare(b.start));
    const addDays = (iso, d) => {
      const dt = new Date(`${iso}T12:00:00Z`);
      dt.setUTCDate(dt.getUTCDate() + d);
      return dt.toISOString().slice(0, 10);
    };
    const gaps = [];
    let cursor = firstStr;
    for (const p of sorted) {
      const pEnd = p.end || "9999-12-31";
      if (pEnd < cursor) continue;
      if (p.start > lastStr) break;
      if (p.start > cursor) {
        const gEnd = addDays(p.start, -1);
        gaps.push([cursor, gEnd < lastStr ? gEnd : lastStr]);
      }
      if (pEnd >= lastStr) {
        cursor = "9999-12-31";
        break;
      }
      cursor = addDays(pEnd, 1);
    }
    if (cursor <= lastStr) gaps.push([cursor, lastStr]);
    return gaps;
  }

  _syncCostFormFromDom() {
    if (!this._costForm) return;
    const sr = this.shadowRoot;
    const nameEl = sr.querySelector("#cost-name");
    if (nameEl) this._costForm.name = nameEl.value;
    const srcEl = sr.querySelector("#cost-source");
    if (srcEl) {
      const prevSrc = this._costForm.source_statistic;
      this._costForm.source_statistic = srcEl.value;
      if (srcEl.value !== prevSrc) {
        const found = (this._costAllSources.length ? this._costAllSources : this._costSources).find((s) => s.statistic_id === srcEl.value);
        this._costForm.cost_statistic = (found && found.cost_statistic_id) || `${srcEl.value}_cost`;
      }
    }
    const costStatEl = sr.querySelector("#cost-stat-target");
    if (costStatEl) this._costForm.cost_statistic = costStatEl.value.trim();
    const modeEl = sr.querySelector('input[name="cost-mode"]:checked');
    if (modeEl) this._costForm.mode = modeEl.value;
    const rsEl = sr.querySelector("#cost-range-start");
    if (rsEl) this._costForm.range_start = rsEl.value;
    const rcEl = sr.querySelector("#cost-range-cutoff");
    if (rcEl) this._costForm.range_cutoff = rcEl.value;
    const rows = sr.querySelectorAll(".cost-period-row");
    if (rows.length) {
      this._costForm.periods = Array.from(rows).map((row) => ({
        start: row.querySelector(".cp-start").value,
        end: row.querySelector(".cp-end").value,
        price: row.querySelector(".cp-price").value,
        use_off_peak: Boolean(row.querySelector(".cp-use-nt").checked),
        off_peak_price: row.querySelector(".cp-nt-price")?.value ?? "",
        off_peak_start: row.querySelector(".cp-nt-start")?.value || "22:00",
        off_peak_end: row.querySelector(".cp-nt-end")?.value || "06:00",
      }));
    }
  }

  async _saveCostProfile() {
    const t = this._t();
    this._syncCostFormFromDom();
    const f = this._costForm;
    if (!f) return;
    const hasEmptyPrice = f.periods.some((p) => String(p.price ?? "").trim() === "");
    if (hasEmptyPrice) {
      this._showToast(t.costPriceRequired, true);
      return;
    }
    this._busy = true;
    this._render();
    try {
      const payload = {
        type: "energy_dashboard_toolbox/cost_backfill_save",
        name: f.name.trim(),
        source_statistic: f.source_statistic,
        cost_statistic: f.cost_statistic,
        mode: f.mode || "backfill",
        range_start: f.mode === "fix" && f.range_start ? f.range_start : null,
        range_cutoff: f.range_cutoff ? f.range_cutoff : null,
        periods: f.periods.map((p) => ({
          start: p.start,
          end: p.end ? p.end : null,
          price: Number(String(p.price).replace(",", ".")),
          off_peak_price: p.use_off_peak && String(p.off_peak_price).trim() !== ""
            ? Number(String(p.off_peak_price).replace(",", "."))
            : null,
          off_peak_start: p.use_off_peak ? (p.off_peak_start || "22:00") : null,
          off_peak_end: p.use_off_peak ? (p.off_peak_end || "06:00") : null,
        })),
      };
      if (f.id) payload.profile_id = f.id;
      const savedId = f.id;
      await this._hass.callWS(payload);
      this._costForm = null;
      this._showToast(t.costSaved);
      await this._loadCostProfiles();
      if (savedId && this._costPreviews[savedId]) {
        await this._runCostBackfill(savedId, true);
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _deleteCostProfile(id, name) {
    const t = this._t();
    if (!window.confirm(t.costConfirmDelete.replace("{name}", name))) return;
    this._busy = true;
    this._render();
    try {
      await this._hass.callWS({ type: "energy_dashboard_toolbox/cost_backfill_delete", profile_id: id });
      delete this._costPreviews[id];
      delete this._costSelectedMonths[id];
      this._costExpandedMonths.delete(id);
      await this._loadCostProfiles();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _runCostBackfill(id, dryRun) {
    const t = this._t();
    const selSet = this._costSelectedMonths[id];
    const selected_months = selSet && selSet.size > 0 ? Array.from(selSet).sort() : undefined;
    if (!dryRun) {
      const prev = this._costPreviews[id];
      if (!prev) return;
      const rows = (prev.monthly || []).filter((m) => !selSet || selSet.has(m.month));
      const missing = rows.reduce((acc, m) => acc + Number(m.hours_without_price || 0), 0);
      if (missing > 0) {
        this._showToast(t.costMissingHours.replace("{n}", String(missing)), true);
        return;
      }
      const diffSum = rows.reduce((acc, m) => acc + Number(m.diff || 0), 0);
      const cur = prev.currency || this._costCurrency;
      const lang = this._hass?.language || "en";
      const diffStr = `${diffSum.toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur}`;
      if (!window.confirm(t.costConfirmWrite.replace("{n}", String(rows.length)).replace("{diff}", diffStr))) return;
    }
    this._busy = true;
    this._render();
    try {
      const payload = {
        type: "energy_dashboard_toolbox/cost_backfill_run",
        profile_id: id,
        dry_run: dryRun,
      };
      if (!dryRun && selected_months) payload.selected_months = selected_months;
      const res = await this._hass.callWS(payload);
      if (dryRun) {
        this._costPreviews[id] = res;
        this._costSelectedMonths[id] = new Set((res.monthly || []).map((m) => m.month));
      } else {
        const cur = res.currency || this._costCurrency;
        const lang = this._hass?.language || "en";
        const diffVal = Number(res.adjustment || 0);
        const diffStr = `${diffVal.toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur}`;
        this._showToast(
          t.costWritten
            .replace("{hours}", String(res.hours))
            .replace("{diff}", diffStr)
            .replace("{id}", res.backup_id || "")
        );
        delete this._costPreviews[id];
        delete this._costSelectedMonths[id];
        this._costExpandedMonths.delete(id);
        await this._loadOverview();
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderCostBackfill(t) {
    const lang = this._hass?.language || "en";
    const fmtMoney = (val, cur) => `${Number(val).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur}`;
    const fmtEnergy = (val, unit) => `${Number(val).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}${unit ? " " + unit : ""}`;

    const allSources = this._costAllSources.length ? this._costAllSources : this._costSources;
    const selectedSrcMeta = this._costForm ? allSources.find((s) => s.statistic_id === this._costForm.source_statistic) : null;
    const selectedUnit = (selectedSrcMeta && selectedSrcMeta.unit)
      ? selectedSrcMeta.unit
      : (selectedSrcMeta && (selectedSrcMeta.category === "gas" || selectedSrcMeta.category === "water") ? "m³" : "kWh");
    const priceLabel = `${t.costPriceLabel} (${this._costCurrency}/${selectedUnit})`;
    const offPeakLabel = `${t.costOffPeakPrice} (${this._costCurrency}/${selectedUnit})`;
    const sourceHasCost = selectedSrcMeta ? Boolean(selectedSrcMeta.has_cost_tracking || selectedSrcMeta.cost_statistic_id) : true;
    const costStatOptions = Array.from(new Set([
      ...(this._costForm && this._costForm.cost_statistic ? [this._costForm.cost_statistic] : []),
      ...this._costAllCostStats,
    ])).sort();

    const step = this._costForm ? (this._costForm.step || 1) : 1;
    const det = this._costForm?.detected;
    const fmtDateOnly = (iso) => {
      if (!iso) return t.costNoneFound;
      try {
        return new Date(iso).toLocaleString(lang, { year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" });
      } catch {
        return String(iso).slice(0, 16);
      }
    };
    const gapStart = this._costForm
      ? (this._costForm.mode === "fix" && this._costForm.range_start
        ? this._costForm.range_start
        : (det?.first_source ? String(det.first_source).slice(0, 10) : ""))
      : "";
    const gapEnd = this._costForm
      ? (this._costForm.range_cutoff || new Date().toISOString().slice(0, 10))
      : "";
    const pricedPeriods = this._costForm
      ? this._costForm.periods.filter((p) => p.start && String(p.price ?? "").trim() !== "")
      : [];
    const anyEmptyPrice = this._costForm
      ? this._costForm.periods.some((p) => String(p.price ?? "").trim() === "")
      : false;
    const jsGaps = (this._costForm && gapStart && gapEnd && pricedPeriods.length)
      ? this._computeJsDateGaps(gapStart, gapEnd, pricedPeriods)
      : [];
    const step3Status = anyEmptyPrice
      ? t.costMissingPriceHint
      : jsGaps.length
        ? `${t.costGapsLabel}: ${jsGaps.map(([a, b]) => `${a} – ${b}`).join(", ")}`
        : t.costGapsNone;
    const step3Warn = anyEmptyPrice || jsGaps.length > 0;

    const formHtml = this._costForm ? `
      <div class="card" style="margin-bottom:16px">
        <div class="toolbar" style="gap:16px;margin-bottom:14px;border-bottom:1px solid var(--divider-color);padding-bottom:10px">
          <span class="${step === 1 ? "" : "muted"}" style="${step === 1 ? "color:var(--primary-color);font-weight:600" : ""}">${this._esc(t.costStep1)}</span>
          <span class="${step === 2 ? "" : "muted"}" style="${step === 2 ? "color:var(--primary-color);font-weight:600" : ""}">${this._esc(t.costStep2)}</span>
          <span class="${step === 3 ? "" : "muted"}" style="${step === 3 ? "color:var(--primary-color);font-weight:600" : ""}">${this._esc(t.costStep3)}</span>
        </div>

        ${step === 1 ? `
          <div class="form-grid" style="margin-top:0">
            <label>${t.feeName}<input id="cost-name" type="text" value="${this._esc(this._costForm.name)}" placeholder="${this._esc(t.costNamePlaceholder)}"/></label>
            <label>${t.costSourceLabel}
              <select id="cost-source">
                ${allSources.map((s) => `
                  <option value="${this._esc(s.statistic_id)}" ${this._costForm.source_statistic === s.statistic_id ? "selected" : ""}>
                    ${this._esc(this._sensorName(s.statistic_id))} (${this._esc(t.categories[s.category] || (s.category === "other" ? t.costOtherCategory : s.category))})
                  </option>
                `).join("")}
              </select>
            </label>
            <label>${t.costCostSensorLabel}
              <input id="cost-stat-target" type="text" list="cost-stat-list" value="${this._esc(this._costForm.cost_statistic)}"/>
              <datalist id="cost-stat-list">
                ${costStatOptions.map((cid) => `<option value="${this._esc(cid)}"></option>`).join("")}
              </datalist>
            </label>
          </div>
          ${!sourceHasCost ? `
            <div class="preview-box warn" style="margin-bottom:12px">
              <div>${this._esc(t.costNoCostHint)}</div>
              <div class="header-actions" style="margin-top:8px">
                <button type="button" class="btn" data-open-energy="1">${this._esc(t.openEnergySettingsBtn)}</button>
              </div>
            </div>
          ` : ""}
          <div class="toolbar" style="margin-top:12px;margin-bottom:0">
            <button type="button" class="btn primary" id="btn-cost-next-1" ${this._busy ? "disabled" : ""}>${this._busy ? t.costDetecting : t.costNextBtn}</button>
            <button type="button" class="btn" id="btn-cancel-cost">${t.feeCancelBtn}</button>
          </div>
        ` : step === 2 ? `
          <div class="note-box" style="margin-bottom:14px">
            <div><strong>${this._esc(t.costDetectedSource)}:</strong> ${this._esc(det ? fmtDateOnly(det.first_source) : t.costDetecting)} · <strong>${this._esc(t.costDetectedCost)}:</strong> ${this._esc(det ? fmtDateOnly(det.first_cost) : t.costDetecting)}</div>
            ${det ? `<div style="margin-top:6px">${this._esc(det.recommended_mode === "fix" ? t.costRecFix : t.costRecBackfill)}</div>` : ""}
          </div>
          <div style="margin-bottom:14px">
            <div style="font-size:13px;font-weight:500;margin-bottom:8px">${this._esc(t.costModeLabel)}</div>
            <label class="chk block" style="align-items:flex-start;margin-bottom:10px">
              <input type="radio" name="cost-mode" value="backfill" ${this._costForm.mode !== "fix" ? "checked" : ""}/>
              <span><strong>${this._esc(t.costModeBackfill)}</strong><br/><span class="muted" style="font-size:12px">${this._esc(t.costModeBackfillDesc)}</span></span>
            </label>
            <label class="chk block" style="align-items:flex-start">
              <input type="radio" name="cost-mode" value="fix" ${this._costForm.mode === "fix" ? "checked" : ""}/>
              <span><strong>${this._esc(t.costModeFix)}</strong><br/><span class="muted" style="font-size:12px">${this._esc(t.costModeFixDesc)}</span></span>
            </label>
          </div>
          <div class="form-grid" style="margin-top:0">
            ${this._costForm.mode === "fix" ? `<label>${t.costRangeStart}<input id="cost-range-start" type="date" value="${this._esc(this._costForm.range_start)}"/></label>` : ""}
            <label>${t.costRangeCutoff}<input id="cost-range-cutoff" type="date" value="${this._esc(this._costForm.range_cutoff)}"/></label>
          </div>
          <div class="toolbar" style="margin-top:12px;margin-bottom:0">
            <button type="button" class="btn" id="btn-cost-back-2">${t.costBackBtn}</button>
            <button type="button" class="btn primary" id="btn-cost-next-2">${t.costNextBtn}</button>
            <button type="button" class="btn" id="btn-cancel-cost">${t.feeCancelBtn}</button>
          </div>
        ` : `
          <div class="preview-box ${step3Warn ? "warn" : ""}" style="margin:0 0 12px">
            <strong>${this._esc(t.costDetectedSource)}:</strong> ${this._esc(det ? fmtDateOnly(det.first_source) : "—")} ·
            <strong>${this._esc(t.costRangeCutoff)}:</strong> ${this._esc(gapEnd || "—")} ·
            ${this._esc(step3Status)}
          </div>
          <h4>${t.costPricePeriods}</h4>
          <div class="muted" style="font-size:12px;margin:-6px 0 10px">${this._esc(t.feeEndHint)}</div>
          ${this._costForm.periods.map((p, idx) => `
            <div class="cost-period-row" style="border:1px solid var(--divider-color);border-radius:8px;padding:10px;margin-bottom:10px">
              <div class="form-grid" style="margin:0;grid-template-columns:minmax(140px,1fr) minmax(180px,1.2fr) minmax(160px,1fr) auto;align-items:end">
                <label>${t.feeStart}<input class="cp-start" type="date" value="${this._esc(p.start)}"/></label>
                <label>${t.costEndLabel}<input class="cp-end" type="date" value="${this._esc(p.end)}"/></label>
                <label>${this._esc(priceLabel)}<input class="cp-price" type="number" step="0.0001" min="0" value="${this._esc(p.price)}"/></label>
                <div style="display:flex;align-items:center;gap:8px;padding-bottom:6px">
                  <label class="chk" style="flex-direction:row;white-space:nowrap;gap:6px"><input class="cp-use-nt" type="checkbox" data-cp-nt="${idx}" ${p.use_off_peak ? "checked" : ""}/> ${t.costOffPeakToggle}</label>
                  ${this._costForm.periods.length > 1 ? `<button type="button" class="btn" data-rm-cp="${idx}">✕</button>` : ""}
                </div>
              </div>
              ${p.use_off_peak ? `
                <div class="form-grid" style="margin:10px 0 0;grid-template-columns:repeat(auto-fit,minmax(150px,1fr))">
                  <label>${this._esc(offPeakLabel)}<input class="cp-nt-price" type="number" step="0.0001" min="0" value="${this._esc(p.off_peak_price)}"/></label>
                  <label>${t.costOffPeakFrom}<input class="cp-nt-start" type="time" value="${this._esc(p.off_peak_start || "22:00")}"/></label>
                  <label>${t.costOffPeakUntil}<input class="cp-nt-end" type="time" value="${this._esc(p.off_peak_end || "06:00")}"/></label>
                </div>
              ` : ""}
            </div>
          `).join("")}
          <div class="toolbar" style="margin-top:12px;margin-bottom:0">
            <button type="button" class="btn" id="btn-cost-back-3">${t.costBackBtn}</button>
            <button type="button" class="btn" id="btn-add-cp">+ ${t.feeAddPeriod}</button>
            ${this._baseFees.length ? `<button type="button" class="btn" id="btn-copy-from-fee">${this._esc(t.costCopyFromFeeBtn)}</button>` : ""}
            <button type="button" class="btn primary" id="btn-save-cost" ${this._busy ? "disabled" : ""}>${t.costSaveBtn}</button>
            <button type="button" class="btn" id="btn-cancel-cost">${t.feeCancelBtn}</button>
          </div>
        `}
      </div>
    ` : "";

    return `
      <div class="card" style="margin-bottom:16px">
        <div class="card-header">
          <div>
            <h3>${t.costRoadmapTitle}</h3>
            <p class="muted" style="margin:4px 0 0;font-size:13px;max-width:760px">${this._esc(t.costSubtitle)}</p>
          </div>
          ${this._costForm || !allSources.length ? "" : `<button class="btn primary" id="btn-new-cost">${t.costAddBtn}</button>`}
        </div>
        ${!allSources.length ? `<div class="preview-box warn"><div>${this._esc(t.costNoSources)}</div><div class="header-actions" style="margin-top:8px"><button type="button" class="btn" data-open-energy="1">${this._esc(t.openEnergySettingsBtn)}</button></div></div>` :
          this._costProfiles.length === 0 ? (this._costForm ? "" : `<p class="muted">${t.costEmpty}</p>`) : this._costProfiles.map((c) => {
            const cur = c.currency || this._costCurrency;
            const prev = this._costPreviews[c.id];
            const monthly = prev ? (prev.monthly || []) : [];
            const selSet = this._costSelectedMonths[c.id] || new Set();
            const expanded = this._costExpandedMonths.has(c.id);
            const activeLabel = c.active_price !== null && c.active_price !== undefined
              ? `${Number(c.active_price).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 4 })} ${cur}` +
                (c.active_off_peak_price !== null && c.active_off_peak_price !== undefined
                  ? ` / NT ${Number(c.active_off_peak_price).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 4 })} ${cur}`
                  : "")
              : "—";
            const hasHtNt = (c.periods || []).some((p) => p.off_peak_price !== null && p.off_peak_price !== undefined);
            const selRows = monthly.filter((m) => selSet.has(m.month));
            const selMissing = selRows.reduce((acc, m) => acc + Number(m.hours_without_price || 0), 0);
            const selDiff = selRows.reduce((acc, m) => acc + Number(m.diff || 0), 0);
            return `
              <div class="fee-item">
                <div class="card-header">
                  <div>
                    <strong>${this._esc(c.name)}</strong>
                    <span class="badge muted-b" style="margin-left:6px">${this._esc(c.mode === "fix" ? t.costBadgeFix : t.costBadgeBackfill)}</span>
                    ${hasHtNt ? `<span class="badge info" style="margin-left:4px">${this._esc(t.costHtNtBadge)}</span>` : ""}
                  </div>
                  <div class="header-actions">
                    <button class="btn" data-cost-preview="${this._esc(c.id)}" ${this._busy ? "disabled" : ""}>${t.feePreviewBtn}</button>
                    <button class="btn" data-cost-edit="${this._esc(c.id)}">${t.feeEditBtn}</button>
                    <button class="btn" data-cost-del="${this._esc(c.id)}" data-cost-name="${this._esc(c.name)}" style="color:var(--error-color,#db4437);border-color:rgba(219,68,55,0.4)" ${this._busy ? "disabled" : ""}>${this._esc(t.costDeleteBtn)}</button>
                  </div>
                </div>
                <div class="muted" style="font-size:13px">
                  ${t.costSourceLabel}: <strong>${this._sensorCell(c.source_statistic)}</strong> ·
                  ${t.costActivePrice}: <strong>${this._esc(activeLabel)}</strong> ·
                  ${t.costPricePeriods}: <strong>${(c.periods || []).length}</strong>
                </div>
                <div class="muted mono" style="font-size:12px;margin-top:4px">${t.costCostSensorLabel}: ${this._esc(c.cost_statistic)}</div>
                ${prev ? `
                  <div class="preview-box ${selMissing > 0 ? "warn" : ""}">
                    <div>${this._esc(t.costPreviewSummary
                      .replace("{hours}", Number(selRows.reduce((a, m) => a + m.hours, 0)).toLocaleString(lang))
                      .replace("{energy}", fmtEnergy(selRows.reduce((a, m) => a + m.energy, 0), prev.unit || ""))
                      .replace("{old}", fmtMoney(selRows.reduce((a, m) => a + m.old_cost, 0), cur))
                      .replace("{new}", fmtMoney(selRows.reduce((a, m) => a + m.new_cost, 0), cur))
                      .replace("{diff}", fmtMoney(selDiff, cur))
                    )}</div>
                    ${selMissing > 0 ? `<div style="margin-top:4px"><strong>${this._esc(t.costMissingHours.replace("{n}", String(selMissing)))}</strong></div>` : ""}
                    ${(() => {
                      const srcMeta = this._costSources.find((s) => s.statistic_id === c.source_statistic);
                      const cat = srcMeta ? srcMeta.category : "";
                      const eType = cat === "gas" ? "gas" : cat === "water" ? "water" : cat === "heat" ? "heat" : "electricity";
                      const matchingFee = this._baseFees.find((bf) => bf.energy_type === eType && Array.isArray(bf.periods) && bf.periods.length);
                      if (!matchingFee || !selRows.length) return "";
                      let baseSum = 0;
                      for (const m of selRows) {
                        const [yr, mo] = String(m.month).split("-").map(Number);
                        const mid = `${yr}-${String(mo).padStart(2, "0")}-15`;
                        const p = matchingFee.periods.find((bp) => bp.start <= mid && (!bp.end || mid <= bp.end));
                        if (!p) continue;
                        const feeVal = Number(p.fee || 0);
                        if (p.billing_cycle === "daily") baseSum += feeVal * new Date(yr, mo, 0).getDate();
                        else if (p.billing_cycle === "yearly") baseSum += feeVal / 12;
                        else baseSum += feeVal;
                      }
                      if (baseSum <= 0) return "";
                      const newCostSum = selRows.reduce((a, m) => a + m.new_cost, 0);
                      return `<div class="muted" style="margin-top:4px;font-size:12px">${this._esc(
                        t.costBillCheck
                          .replace("{name}", matchingFee.name)
                          .replace("{base}", fmtMoney(baseSum, cur))
                          .replace("{total}", fmtMoney(newCostSum + baseSum, cur))
                      )}</div>`;
                    })()}
                  </div>
                  ${monthly.length > 0 ? `
                    <div class="toolbar" style="margin-top:10px;margin-bottom:6px">
                      <button type="button" class="btn" data-cost-toggle-months="${this._esc(c.id)}">
                        ${expanded ? "▾" : "▸"} ${this._esc(t.costMonthlyTitle)} (${monthly.length})
                      </button>
                      <button type="button" class="btn primary" data-cost-apply="${this._esc(c.id)}" ${this._busy || !selRows.length || selMissing > 0 ? "disabled" : ""}>
                        ${this._esc(t.costApplySelected)} (${selRows.length})
                      </button>
                    </div>
                    ${expanded ? `
                      <div class="details-box overview-details" style="margin:0;max-height:300px">
                        <table class="details-table">
                          <thead>
                            <tr>
                              <th style="width:32px"><input type="checkbox" class="cost-chk-all" data-cost-id="${this._esc(c.id)}" ${monthly.length > 0 && selSet.size === monthly.length ? "checked" : ""} title="${t.selectAllTitle}"/></th>
                              <th>${t.costColMonth}</th>
                              <th>${t.costColEnergy}</th>
                              <th>${t.costColOld}</th>
                              <th>${t.costColNew}</th>
                              <th>${t.costColDiff}</th>
                            </tr>
                          </thead>
                          <tbody>
                            ${monthly.map((m) => `
                              <tr>
                                <td><input type="checkbox" class="cost-chk-month" data-cost-id="${this._esc(c.id)}" data-month="${this._esc(m.month)}" ${selSet.has(m.month) ? "checked" : ""}/></td>
                                <td class="mono">${this._esc(m.month)}${m.hours_without_price > 0 ? ` <span class="badge warn">!</span>` : ""}</td>
                                <td class="mono">${this._esc(fmtEnergy(m.energy, prev.unit || ""))}</td>
                                <td class="mono">${this._esc(fmtMoney(m.old_cost, cur))}</td>
                                <td class="mono">${this._esc(fmtMoney(m.new_cost, cur))}</td>
                                <td class="mono">${this._esc(fmtMoney(m.diff, cur))}</td>
                              </tr>
                            `).join("")}
                          </tbody>
                        </table>
                      </div>
                    ` : ""}
                  ` : ""}
                ` : ""}
              </div>
            `;
          }).join("")}
      </div>
      ${formHtml}
    `;
  }

  async _loadDeviceCosts() {
    this._busy = true;
    this._render();
    try {
      const payload = {
        type: "energy_dashboard_toolbox/device_costs_report",
        range_key: this._dcRange,
        baseline_days: Number(this._dcBaselineDays || 90),
      };
      if (String(this._dcFlatPrice).trim() !== "") {
        const parsed = Number(String(this._dcFlatPrice).replace(",", "."));
        if (!Number.isNaN(parsed) && parsed >= 0) payload.flat_price = parsed;
      }
      const res = await this._hass.callWS(payload);
      this._dcReport = res;
      if (!res.uses_profile_prices && res.flat_price !== null && res.flat_price !== undefined && this._dcFlatPrice === "") {
        this._dcFlatPrice = String(res.flat_price);
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _loadOverviewCosts() {
    try {
      const [dcRes, bcRes] = await Promise.all([
        this._hass.callWS({ type: "energy_dashboard_toolbox/device_costs_report", range_key: "this_month", baseline_days: 90 }),
        this._hass.callWS({ type: "energy_dashboard_toolbox/bill_check_list" }),
      ]);
      this._ovMonthCost = dcRes || null;
      const elecItems = (bcRes?.items || []).filter((x) => x.energy_type === "electricity" && Number(x.monthly_prepayment || 0) > 0);
      this._ovElecBill = elecItems.length ? elecItems[0] : null;
      this._render();
    } catch {
      // non-fatal for overview
    }
  }

  async _loadBillCheck() {
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/bill_check_list",
      });
      this._bcItems = res.items || [];
      this._bcAvail = res.available_types || { electricity: true, gas: false, water: false, heat: false };
      if (!this._bcSelectedId || !this._bcItems.some((x) => x.entry_id === this._bcSelectedId)) {
        this._bcSelectedId = this._bcItems.length ? this._bcItems[0].entry_id : null;
      }
      this._bcData = this._bcItems.find((x) => x.entry_id === this._bcSelectedId) || null;
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _openBillCheckForm(item = null) {
    const yr = new Date().getFullYear();
    if (item) {
      this._bcEditingId = item.entry_id;
      this._bcType = item.energy_type || "electricity";
      this._bcForm = {
        start: item.start || `${yr}-01-01`,
        end: item.end || `${yr}-12-31`,
        monthly_prepayment: Number(item.monthly_prepayment || 0) > 0 ? String(item.monthly_prepayment) : "",
        invoice_usage: item.invoice_usage !== null && item.invoice_usage !== undefined ? String(item.invoice_usage) : "",
        invoice_total: item.invoice_total !== null && item.invoice_total !== undefined ? String(item.invoice_total) : "",
        invoice_unit_price: item.invoice_unit_price !== null && item.invoice_unit_price !== undefined ? String(item.invoice_unit_price) : "",
        invoice_base_fee_monthly: item.invoice_base_fee_monthly !== null && item.invoice_base_fee_monthly !== undefined ? String(item.invoice_base_fee_monthly) : "",
      };
      this._bcShowInvoice = Boolean(
        item.invoice_usage !== null || item.invoice_total !== null || item.invoice_unit_price !== null || item.invoice_base_fee_monthly !== null
      );
    } else {
      this._bcEditingId = null;
      this._bcType = "electricity";
      this._bcForm = {
        start: `${yr}-01-01`,
        end: `${yr}-12-31`,
        monthly_prepayment: "",
        invoice_usage: "",
        invoice_total: "",
        invoice_unit_price: "",
        invoice_base_fee_monthly: "",
      };
      this._bcShowInvoice = false;
    }
    this._bcFormOpen = true;
    this._render();
  }

  async _deleteBillCheck(entryId) {
    const t = this._t();
    if (!window.confirm(t.bcConfirmDelete)) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/bill_check_delete",
        entry_id: entryId,
      });
      this._bcItems = res.items || [];
      this._bcAvail = res.available_types || this._bcAvail;
      if (this._bcSelectedId === entryId) {
        this._bcSelectedId = this._bcItems.length ? this._bcItems[0].entry_id : null;
      }
      if (this._bcEditingId === entryId) {
        this._bcEditingId = null;
        this._bcFormOpen = false;
      }
      this._bcData = this._bcItems.find((x) => x.entry_id === this._bcSelectedId) || null;
      this._showToast(t.bcDeletedToast);
      this._loadOverviewCosts();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _saveBillCheck() {
    const t = this._t();
    const f = this._bcForm;
    if (!f.start || !f.end) return;
    const parseOpt = (val) => {
      const s = String(val ?? "").trim().replace(",", ".");
      if (s === "") return null;
      const n = Number(s);
      return Number.isNaN(n) ? null : n;
    };
    const prepay = parseOpt(f.monthly_prepayment) ?? 0;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/bill_check_save",
        entry_id: this._bcEditingId || null,
        energy_type: this._bcType,
        start: f.start,
        end: f.end,
        monthly_prepayment: Math.max(0, prepay),
        invoice_usage: parseOpt(f.invoice_usage),
        invoice_total: parseOpt(f.invoice_total),
        invoice_unit_price: parseOpt(f.invoice_unit_price),
        invoice_base_fee_monthly: parseOpt(f.invoice_base_fee_monthly),
      });
      this._bcItems = res.items || [];
      this._bcAvail = res.available_types || this._bcAvail;
      this._bcSelectedId = res.entry_id || (this._bcItems.length ? this._bcItems[0].entry_id : null);
      this._bcData = this._bcItems.find((x) => x.entry_id === this._bcSelectedId) || null;
      this._bcFormOpen = false;
      this._bcEditingId = null;
      this._showToast(t.bcSavedToast);
      this._loadOverviewCosts();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderBillCheck(t) {
    const lang = this._hass?.language || "en";
    const d = this._bcData || this._bcItems.find((x) => x.entry_id === this._bcSelectedId) || null;
    const cur = d?.currency || this._ovMonthCost?.currency || "EUR";
    const formUnit = this._bcType === "electricity" ? "kWh" : "m³";
    const unit = d?.unit || formUnit;
    const fmtMoney = (v, c = cur) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${c}`;
    const fmtUsage = (v, u = unit) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${u}`;
    const fmtPct = (v) => `${v > 0 ? "+" : ""}${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %`;
    const fmtIsoDate = (iso) => {
      if (!iso) return "";
      const parts = String(iso).split("-");
      if (parts.length !== 3) return iso;
      try {
        return new Date(Number(parts[0]), Number(parts[1]) - 1, Number(parts[2])).toLocaleDateString(lang);
      } catch {
        return iso;
      }
    };
    const hasPrepay = Boolean(d && Number(d.monthly_prepayment || 0) > 0);
    const hasBaseFee = Boolean(d && Number(d.ha_base_fee_cost || 0) > 0);
    const isCredit = d && Number(d.balance) >= 0;
    const balanceAbs = d ? Math.abs(Number(d.balance || 0)) : 0;
    const balanceColor = (!d || !hasPrepay) ? "" : isCredit ? "#4caf50" : "#db4437";
    const showInv = Boolean(d && (d.invoice_usage !== null || d.invoice_total !== null));
    const monthsFmt = d ? Number(d.months_count).toLocaleString(lang, { maximumFractionDigits: 1 }) : "";

    return `
      ${d && d.has_sources ? `
        <div class="grid">
          <div class="kpi">
            <div class="kpi-label">${d.is_complete ? (hasBaseFee ? t.bcKpiActualTotal : t.bcKpiActualTotalNoBase) : (hasBaseFee ? t.bcKpiForecast : t.bcKpiForecastNoBase)}</div>
            <div class="kpi-val">${this._esc(fmtMoney(d.projected_total_cost))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.bcKpiRangeSub.replace("{start}", fmtIsoDate(d.start)).replace("{end}", fmtIsoDate(d.end)).replace("{usage}", fmtUsage(d.projected_usage)))}${!d.is_complete ? ` · ${this._esc(d.forecast_method === "seasonal" ? t.bcForecastSeasonal : t.bcForecastLinear)}` : ""}</div>
            ${hasBaseFee
              ? `<div class="muted" style="font-size:12px;margin-top:2px">${this._esc((d.base_fee_source === "ha_native"
                  ? (d.native_fixed_cost_mode === "recorded" ? t.dcKpiBaseSubNativeRecorded : d.native_fixed_cost_mode === "partial" ? t.dcKpiBaseSubNativePartial : d.native_fixed_cost_mode === "estimated" ? t.dcKpiBaseSubNativeEstimated : t.dcKpiBaseSubNative)
                  : t.bcKpiBaseSub).replace("{fee}", fmtMoney(d.ha_base_fee_cost)))}</div>`
              : `<div class="hint-links"><button class="hint-link-btn" data-goto-fees="1">${this._esc(t.dcAddBaseFeeLink)}</button></div>`}
          </div>
          <div class="kpi">
            <div class="kpi-label">${t.bcKpiPrepay}</div>
            <div class="kpi-val">${hasPrepay ? this._esc(fmtMoney(d.prepayment_total)) : `<span class="muted" style="font-size:20px">${this._esc(t.bcKpiPrepayNone)}</span>`}</div>
            ${hasPrepay ? `<div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.bcKpiPrepaySub.replace("{m}", monthsFmt).replace("{v}", fmtMoney(d.monthly_prepayment)))}</div>` : ""}
          </div>
          <div class="kpi">
            <div class="kpi-label">${!hasPrepay ? t.bcKpiResultNeutral : (d.is_complete ? (isCredit ? t.bcKpiCreditActual : t.bcKpiOwedActual) : (isCredit ? t.bcKpiCredit : t.bcKpiOwed))}</div>
            <div class="kpi-val" style="${balanceColor ? `color:${balanceColor}` : ""}">${hasPrepay ? this._esc(fmtMoney(balanceAbs)) : "—"}</div>
            ${Number(d.recommended_monthly) > 0 ? `
              <div class="kpi-untracked">${this._esc(t.bcKpiRecommended.replace("{v}", fmtMoney(d.recommended_monthly)))}</div>
              <div class="muted" style="font-size:12px;margin-top:2px">${this._esc((hasBaseFee ? t.bcKpiRecBasisWithBase : t.bcKpiRecBasisNoBase).replace("{m}", monthsFmt))}</div>
            ` : ""}
          </div>
        </div>
      ` : ""}

      <div class="card">
        ${d && d.native_fixed_cost_overlap ? `<div class="note-box" style="margin:0 0 12px;border-left:4px solid #ff9800;background:rgba(255,152,0,0.08)">${this._esc(t.dcDupBaseFeeWarn)}</div>` : ""}
        <div class="card-header">
          <div>
            <h3>${t.bcTitle}</h3>
            <p class="muted" style="margin:4px 0 0;font-size:13px;max-width:780px">${this._esc(t.bcSubtitle)}</p>
          </div>
          <div class="header-actions">
            <button class="btn primary" id="btn-bc-add" type="button" ${this._busy ? "disabled" : ""}>${this._esc(t.bcAddBtn)}</button>
          </div>
        </div>

        ${this._bcItems.length === 0 ? `
          <div class="note-box" style="margin:0">${this._esc(t.bcEmptyList)}</div>
        ` : `
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>${t.bcColType}</th>
                  <th>${t.bcColPeriod}</th>
                  <th class="num-col">${t.bcColPrepay}</th>
                  <th class="num-col">${t.bcColInvoiceShort}</th>
                  <th style="width:170px;text-align:right">${t.bcColActions}</th>
                </tr>
              </thead>
              <tbody>
                ${this._bcItems.map((it) => {
                  const sel = it.entry_id === this._bcSelectedId;
                  return `
                    <tr data-bc-select="${this._esc(it.entry_id)}" style="cursor:pointer;${sel ? "background:rgba(3,169,244,0.08)" : ""}">
                      <td><strong>${this._esc(t.bcTypes[it.energy_type] || it.energy_type)}</strong></td>
                      <td class="mono">${this._esc(fmtIsoDate(it.start))} – ${this._esc(fmtIsoDate(it.end))}</td>
                      <td class="mono num-col">${Number(it.monthly_prepayment || 0) > 0 ? this._esc(fmtMoney(it.monthly_prepayment, it.currency)) : "—"}</td>
                      <td class="mono num-col">${it.invoice_total !== null ? this._esc(fmtMoney(it.invoice_total, it.currency)) : "—"}</td>
                      <td style="text-align:right;white-space:nowrap">
                        <button class="btn" type="button" data-bc-edit="${this._esc(it.entry_id)}" style="padding:4px 10px;font-size:12px">${this._esc(t.bcEditBtn)}</button>
                        <button class="btn danger" type="button" data-bc-del="${this._esc(it.entry_id)}" style="padding:4px 10px;font-size:12px;margin-left:4px">${this._esc(t.bcDeleteBtn)}</button>
                      </td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}

        <div class="muted" style="font-size:12px;margin-top:10px">${this._esc(t.bcDisclaimer)}</div>

        ${showInv && d ? `
          <h4 style="margin-top:16px">${this._esc(t.bcCompareTitle)}</h4>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>${t.bcColMetric}</th>
                  <th class="num-col">${t.bcColInvoice}</th>
                  <th class="num-col">${t.bcColHa}</th>
                  <th class="num-col">${t.bcColDiff}</th>
                </tr>
              </thead>
              <tbody>
                ${d.invoice_usage !== null ? `
                  <tr>
                    <td>${this._esc(t.bcRowUsage.replace("{unit}", unit))}</td>
                    <td class="mono num-col">${this._esc(fmtUsage(d.invoice_usage))}</td>
                    <td class="mono num-col">${this._esc(fmtUsage(d.ha_usage))}</td>
                    <td class="mono num-col">${this._esc(fmtUsage(d.usage_diff))} (${this._esc(fmtPct(d.usage_diff_pct))})</td>
                  </tr>
                ` : ""}
                ${d.invoice_total !== null ? `
                  <tr>
                    <td>${this._esc(t.bcRowCost.replace("{cur}", cur))}</td>
                    <td class="mono num-col">${this._esc(fmtMoney(d.invoice_total))}</td>
                    <td class="mono num-col">${this._esc(fmtMoney(d.ha_total_cost))}</td>
                    <td class="mono num-col">${this._esc(fmtMoney(d.cost_diff))} (${this._esc(fmtPct(d.cost_diff_pct))})</td>
                  </tr>
                ` : ""}
                ${d.inv_avg_price !== null ? `
                  <tr>
                    <td>${this._esc(t.bcRowAvgPrice.replace("{cur}", cur).replace("{unit}", unit))}</td>
                    <td class="mono num-col">${Number(d.inv_avg_price).toLocaleString(lang, { minimumFractionDigits: 3, maximumFractionDigits: 4 })} ${cur}</td>
                    <td class="mono num-col">${d.ha_avg_price !== null ? `${Number(d.ha_avg_price).toLocaleString(lang, { minimumFractionDigits: 3, maximumFractionDigits: 4 })} ${cur}` : "—"}</td>
                    <td class="mono num-col">—</td>
                  </tr>
                ` : ""}
              </tbody>
            </table>
          </div>
          ${d.hint_code && t.bcHints[d.hint_code] ? `
            <div class="preview-box ${d.hint_code === "aligned" ? "" : "warn"}" style="margin-top:12px">
              <div>${this._esc(t.bcHints[d.hint_code])}</div>
              ${d.hint_code === "missing_base_fee" ? `<div class="header-actions" style="margin-top:8px"><button class="btn" data-goto-fees="1">${this._esc(t.dcAddBaseFeeLink)}</button></div>` : ""}
            </div>
          ` : ""}
          ${d.inv_math_status ? `
            <div class="preview-box ${d.inv_math_status === "ok" ? "" : "warn"}" style="margin-top:10px">
              ${this._esc((d.inv_math_status === "ok" ? t.bcMathOk : t.bcMathDiff)
                .replace("{expected}", fmtMoney(d.inv_expected_total))
                .replace("{total}", fmtMoney(d.invoice_total))
                .replace("{diff}", fmtMoney(d.inv_math_diff)))}
            </div>
          ` : ""}
        ` : ""}
      </div>

      ${this._bcFormOpen ? `
        <div class="card" style="margin-top:16px">
          <h4 style="margin-bottom:12px">${this._esc(this._bcEditingId ? t.bcFormTitleEdit : t.bcFormTitleNew)}</h4>
          <div class="toolbar" style="margin-bottom:10px">
            <label>${t.bcTypeLabel}:
              <select id="bc-type">
                ${["electricity", "gas", "water", "heat"].map((et) => `<option value="${et}" ${this._bcType === et ? "selected" : ""}>${this._esc(t.bcTypes[et])}</option>`).join("")}
              </select>
            </label>
          </div>
          ${this._bcAvail && !this._bcAvail[this._bcType] ? `<div class="preview-box warn" style="margin-bottom:12px">${this._esc(t.bcNotConfigured.replace("{type}", t.bcTypes[this._bcType]))}</div>` : ""}
          <div class="form-grid" style="margin-top:0">
            <label>${t.bcFrom}
              <input id="bc-start" type="date" value="${this._esc(this._bcForm.start)}"/>
            </label>
            <label>${t.bcUntil}
              <input id="bc-end" type="date" value="${this._esc(this._bcForm.end)}"/>
            </label>
            <label>${this._esc(t.bcMonthlyLabel.replace("{cur}", cur))}
              <input id="bc-prepay" type="number" step="0.01" min="0" placeholder="${this._esc(t.bcMonthlyPlaceholder)}" value="${this._esc(this._bcForm.monthly_prepayment)}"/>
            </label>
          </div>
          <div style="margin-top:12px">
            <button class="btn" id="btn-bc-toggle-inv" type="button">${this._bcShowInvoice ? "▾" : "▸"} ${this._esc(t.bcInvoiceToggle)}</button>
          </div>
          ${this._bcShowInvoice ? `
            <div class="form-grid" style="margin-top:10px">
              <label>${this._esc(t.bcInvUsageLabel.replace("{unit}", formUnit))}
                <input id="bc-inv-usage" type="number" step="0.01" min="0" value="${this._esc(this._bcForm.invoice_usage)}"/>
              </label>
              <label>${this._esc(t.bcInvTotalLabel.replace("{cur}", cur))}
                <input id="bc-inv-total" type="number" step="0.01" min="0" value="${this._esc(this._bcForm.invoice_total)}"/>
              </label>
              <label>${this._esc(t.bcInvUnitPriceLabel.replace("{cur}", cur).replace("{unit}", formUnit))}
                <input id="bc-inv-price" type="number" step="0.0001" min="0" value="${this._esc(this._bcForm.invoice_unit_price)}"/>
              </label>
              <label>${this._esc(t.bcInvBaseFeeLabel.replace("{cur}", cur))}
                <input id="bc-inv-base" type="number" step="0.01" min="0" value="${this._esc(this._bcForm.invoice_base_fee_monthly)}"/>
              </label>
            </div>
          ` : ""}
          <div class="toolbar" style="margin-top:14px;margin-bottom:0">
            <button class="btn primary" id="btn-bc-save" type="button" ${this._busy ? "disabled" : ""}>${t.bcSaveBtn}</button>
            <button class="btn" id="btn-bc-cancel" type="button">${t.bcCancelBtn}</button>
          </div>
        </div>
      ` : ""}
    `;
  }

  async _loadTariffSimList(rangeKey = this._tsRange) {
    this._tsRange = rangeKey;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/tariff_sim_list",
        range_key: rangeKey,
      });
      this._tsItems = res.items || [];
      if (!this._tsSelectedId || !this._tsItems.some((x) => x.tariff_id === this._tsSelectedId)) {
        this._tsSelectedId = this._tsItems.length ? this._tsItems[0].tariff_id : null;
      }
      this._tsResult = this._tsItems.find((x) => x.tariff_id === this._tsSelectedId) || null;
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _openTariffForm(item = null) {
    if (item) {
      this._tsEditingId = item.tariff_id;
      this._tsType = item.energy_type || "electricity";
      this._tsForm = {
        name: item.name || "",
        unit_price: item.alt_unit_price !== undefined ? String(item.alt_unit_price) : "",
        base_fee: Number(item.alt_base_fee_monthly || 0) > 0 ? String(item.alt_base_fee_monthly) : "",
        nt_price: item.alt_off_peak_price !== null && item.alt_off_peak_price !== undefined ? String(item.alt_off_peak_price) : "",
        nt_start: item.alt_off_peak_start !== null && item.alt_off_peak_start !== undefined ? String(item.alt_off_peak_start) : "22",
        nt_end: item.alt_off_peak_end !== null && item.alt_off_peak_end !== undefined ? String(item.alt_off_peak_end) : "6",
        is_current: Boolean(item.is_current),
        term_months: item.term_months !== null && item.term_months !== undefined ? String(item.term_months) : "",
        bonus: Number(item.bonus || 0) > 0 ? String(item.bonus) : "",
        valid_from: item.valid_from || "",
        valid_to: item.valid_to || "",
      };
      this._tsShowHtNt = item.alt_off_peak_price !== null && item.alt_off_peak_price !== undefined;
    } else {
      this._tsEditingId = null;
      this._tsType = "electricity";
      this._tsForm = { name: "", unit_price: "", base_fee: "", nt_price: "", nt_start: "22", nt_end: "6", is_current: false, term_months: "", bonus: "", valid_from: "", valid_to: "" };
      this._tsShowHtNt = false;
    }
    this._tsFormOpen = true;
    this._render();
  }

  async _saveTariffSim() {
    const t = this._t();
    const parseOpt = (val) => {
      const s = String(val ?? "").trim().replace(",", ".");
      if (s === "") return null;
      const n = Number(s);
      return Number.isNaN(n) ? null : n;
    };
    const unitPrice = parseOpt(this._tsForm.unit_price);
    if (unitPrice === null || unitPrice < 0) return;
    const baseFee = parseOpt(this._tsForm.base_fee) ?? 0;
    const ntPrice = this._tsShowHtNt ? parseOpt(this._tsForm.nt_price) : null;
    const ntStart = this._tsShowHtNt && ntPrice !== null ? Number(this._tsForm.nt_start || 22) : null;
    const ntEnd = this._tsShowHtNt && ntPrice !== null ? Number(this._tsForm.nt_end || 6) : null;

    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/tariff_sim_save",
        tariff_id: this._tsEditingId || null,
        name: String(this._tsForm.name || "").trim() || "Tariff",
        energy_type: this._tsType,
        range_key: this._tsRange,
        alt_unit_price: unitPrice,
        alt_base_fee_monthly: Math.max(0, baseFee),
        alt_off_peak_price: ntPrice,
        alt_off_peak_start: ntStart,
        alt_off_peak_end: ntEnd,
        is_current: Boolean(this._tsForm.is_current),
        term_months: parseOpt(this._tsForm.term_months) !== null ? Math.max(1, Math.round(parseOpt(this._tsForm.term_months))) : null,
        bonus: parseOpt(this._tsForm.bonus) ?? 0,
        valid_from: String(this._tsForm.valid_from || "").trim() || null,
        valid_to: String(this._tsForm.valid_to || "").trim() || null,
      });
      this._tsItems = res.items || [];
      this._tsSelectedId = res.tariff_id || (this._tsItems.length ? this._tsItems[0].tariff_id : null);
      this._tsResult = this._tsItems.find((x) => x.tariff_id === this._tsSelectedId) || null;
      this._tsFormOpen = false;
      this._tsEditingId = null;
      this._showToast(t.tsSavedToast);
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _deleteTariffSim(tariffId) {
    const t = this._t();
    if (!window.confirm(t.tsConfirmDelete)) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/tariff_sim_delete",
        tariff_id: tariffId,
        range_key: this._tsRange,
      });
      this._tsItems = res.items || [];
      if (this._tsSelectedId === tariffId) {
        this._tsSelectedId = this._tsItems.length ? this._tsItems[0].tariff_id : null;
      }
      if (this._tsEditingId === tariffId) {
        this._tsEditingId = null;
        this._tsFormOpen = false;
      }
      this._tsResult = this._tsItems.find((x) => x.tariff_id === this._tsSelectedId) || null;
      this._showToast(t.tsDeletedToast);
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _loadPayback() {
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({ type: "energy_dashboard_toolbox/payback_overview" });
      this._pbData = res;
      this._pbLoaded = true;
      const pv = res?.pv || {};
      this._pbPvForm = {
        investment_cost: Number(pv.investment_cost || 0) > 0 ? String(pv.investment_cost) : "",
        subsidy: Number(pv.subsidy || 0) > 0 ? String(pv.subsidy) : "",
        feed_in_tariff: pv.feed_in_tariff !== undefined ? String(pv.feed_in_tariff) : "0.08",
        commission_date: pv.commission_date || "",
      };
      const scs = res?.scenarios || [];
      if (!this._pbSelectedId || !scs.some((x) => x.scenario_id === this._pbSelectedId)) {
        this._pbSelectedId = scs.length ? scs[0].scenario_id : null;
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _openPaybackForm(item = null) {
    if (item) {
      this._pbEditingId = item.scenario_id;
      this._pbForm = {
        name: item.name || "",
        statistic_id: item.statistic_id || "",
        purchase_price: item.purchase_price !== undefined ? String(item.purchase_price) : "",
        new_yearly_kwh: item.new_yearly_kwh !== undefined ? String(item.new_yearly_kwh) : "",
        unit_price_override: "",
      };
    } else {
      this._pbEditingId = null;
      this._pbForm = { name: "", statistic_id: "", purchase_price: "", new_yearly_kwh: "", unit_price_override: "" };
    }
    this._pbFormOpen = true;
    this._render();
  }

  async _savePaybackScenario() {
    const t = this._t();
    const parseOpt = (val) => {
      const s = String(val ?? "").trim().replace(",", ".");
      if (s === "") return null;
      const n = Number(s);
      return Number.isNaN(n) ? null : n;
    };
    const sid = this._pbForm.statistic_id;
    const price = parseOpt(this._pbForm.purchase_price);
    const newKwh = parseOpt(this._pbForm.new_yearly_kwh);
    if (!sid || price === null || newKwh === null) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/payback_save_scenario",
        scenario_id: this._pbEditingId || null,
        name: String(this._pbForm.name || "").trim() || this._sensorName(sid),
        statistic_id: sid,
        purchase_price: Math.max(0, price),
        new_yearly_kwh: Math.max(0, newKwh),
        unit_price_override: parseOpt(this._pbForm.unit_price_override),
      });
      this._pbData = res;
      this._pbSelectedId = res.scenario_id || null;
      this._pbFormOpen = false;
      this._pbEditingId = null;
      this._showToast(t.pbSavedToast);
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _deletePaybackScenario(scId) {
    const t = this._t();
    if (!window.confirm(t.pbConfirmDelete)) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/payback_delete_scenario",
        scenario_id: scId,
      });
      this._pbData = res;
      if (this._pbSelectedId === scId) {
        const scs = res.scenarios || [];
        this._pbSelectedId = scs.length ? scs[0].scenario_id : null;
      }
      this._showToast(t.pbDeletedToast);
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _savePaybackPv() {
    const t = this._t();
    const parseOpt = (val) => {
      const s = String(val ?? "").trim().replace(",", ".");
      if (s === "") return 0;
      const n = Number(s);
      return Number.isNaN(n) ? 0 : n;
    };
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/payback_save_pv",
        investment_cost: Math.max(0, parseOpt(this._pbPvForm.investment_cost)),
        subsidy: Math.max(0, parseOpt(this._pbPvForm.subsidy)),
        feed_in_tariff: Math.max(0, parseOpt(this._pbPvForm.feed_in_tariff)),
        commission_date: String(this._pbPvForm.commission_date || "").trim() || null,
      });
      this._pbData = res;
      this._showToast(t.pbPvSavedToast);
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderPayback(t) {
    const lang = this._hass?.language || "en";
    const d = this._pbData;
    const cur = d?.currency || "EUR";
    const money = (v) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur}`;
    const kwhFmt = (v) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 0, maximumFractionDigits: 1 })} kWh`;
    const fmtPayback = (months) => {
      if (months === null || months === undefined) return "—";
      const y = Math.floor(Number(months) / 12);
      const m = Number(months) % 12;
      return t.pbYearsMo.replace("{y}", String(y)).replace("{m}", String(m));
    };
    const verdictBadge = (v) => {
      if (v === "fast") return `<span class="badge ok" style="font-size:10px">${this._esc(t.pbVerdictFast)}</span>`;
      if (v === "reasonable") return `<span class="badge muted-b" style="font-size:10px">${this._esc(t.pbVerdictReasonable)}</span>`;
      if (v === "slow") return `<span class="badge warn" style="font-size:10px">${this._esc(t.pbVerdictSlow)}</span>`;
      return `<span class="badge muted-b" style="font-size:10px">${this._esc(t.pbVerdictNone)}</span>`;
    };

    const scenarios = d?.scenarios || [];
    const devices = d?.devices || [];
    const sel = scenarios.find((x) => x.scenario_id === this._pbSelectedId) || null;
    const selDev = devices.find((x) => x.statistic_id === this._pbForm.statistic_id) || null;
    const canSave = !this._busy && Boolean(this._pbForm.statistic_id) && String(this._pbForm.purchase_price || "").trim() !== "" && String(this._pbForm.new_yearly_kwh || "").trim() !== "";
    const pv = d?.pv || null;
    const pvr = pv?.result || null;

    return `
      ${sel ? `
        <div class="grid">
          <div class="kpi">
            <div class="kpi-label">${this._esc(t.pbKpiSavings)}</div>
            <div class="kpi-val" style="color:${Number(sel.annual_savings) > 0 ? "#4caf50" : "var(--primary-text-color)"}">${this._esc(money(sel.annual_savings))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(kwhFmt(sel.saved_yearly_kwh))}/${lang.startsWith("de") ? "Jahr" : "year"}</div>
          </div>
          <div class="kpi">
            <div class="kpi-label">${this._esc(t.pbKpiPayback)}</div>
            <div class="kpi-val">${this._esc(fmtPayback(sel.payback_months))}</div>
            <div style="margin-top:4px">${verdictBadge(sel.verdict)}</div>
          </div>
          <div class="kpi">
            <div class="kpi-label">${this._esc(t.pbKpi10y)}</div>
            <div class="kpi-val" style="color:${Number(sel.net_10y) >= 0 ? "#4caf50" : "#db4437"}">${Number(sel.net_10y) > 0 ? "+" : ""}${this._esc(money(sel.net_10y))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.pbKpi5ySub.replace("{v}", `${Number(sel.net_5y) > 0 ? "+" : ""}${money(sel.net_5y)}`))}</div>
          </div>
        </div>
      ` : ""}

      <div class="card">
        <div class="card-header">
          <div>
            <h3>${this._esc(t.pbDevTitle)}</h3>
            <p class="muted" style="margin:4px 0 0;font-size:13px;max-width:780px">${this._esc(t.pbDevSubtitle)}</p>
          </div>
          <div class="header-actions">
            <button class="btn primary" id="btn-pb-add" type="button" ${this._busy ? "disabled" : ""}>${this._esc(t.pbAddBtn)}</button>
          </div>
        </div>

        ${!this._pbLoaded ? `<div class="muted">${this._esc(t.mrLoading)}</div>` :
          scenarios.length === 0 ? `<div class="note-box" style="margin:0">${this._esc(t.pbEmptyList)}</div>` : `
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th>${t.pbColName}</th>
                    <th class="num-col">${t.pbColUsage}</th>
                    <th class="num-col">${t.pbColPrice}</th>
                    <th class="num-col">${t.pbColSavings}</th>
                    <th class="num-col">${t.pbColPayback}</th>
                    <th style="width:170px;text-align:right">${t.bcColActions}</th>
                  </tr>
                </thead>
                <tbody>
                  ${scenarios.map((it) => {
                    const isSel = it.scenario_id === this._pbSelectedId;
                    return `
                      <tr data-pb-select="${this._esc(it.scenario_id)}" style="cursor:pointer;${isSel ? "background:rgba(3,169,244,0.08)" : ""}">
                        <td>
                          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px">
                            <strong>${this._esc(it.name)}</strong>
                            ${verdictBadge(it.verdict)}
                          </div>
                        </td>
                        <td class="mono num-col">${this._esc(`${Number(it.current_yearly_kwh).toLocaleString(lang, { maximumFractionDigits: 0 })} → ${Number(it.new_yearly_kwh).toLocaleString(lang, { maximumFractionDigits: 0 })}`)}</td>
                        <td class="mono num-col">${this._esc(money(it.purchase_price))}</td>
                        <td class="mono num-col" style="color:${Number(it.annual_savings) > 0 ? "#4caf50" : ""}">${this._esc(money(it.annual_savings))}</td>
                        <td class="mono num-col">${this._esc(fmtPayback(it.payback_months))}</td>
                        <td style="text-align:right;white-space:nowrap">
                          <button class="btn" type="button" data-pb-edit="${this._esc(it.scenario_id)}" style="padding:4px 10px;font-size:12px">${this._esc(t.bcEditBtn)}</button>
                          <button class="btn danger" type="button" data-pb-del="${this._esc(it.scenario_id)}" style="padding:4px 10px;font-size:12px;margin-left:4px">${this._esc(t.bcDeleteBtn)}</button>
                        </td>
                      </tr>
                    `;
                  }).join("")}
                </tbody>
              </table>
            </div>
          `}
        <div class="muted" style="font-size:12px;margin-top:10px">${this._esc(t.pbDisclaimer)}</div>
      </div>

      ${this._pbFormOpen ? `
        <div class="card" style="margin-top:16px">
          <h4 style="margin-bottom:12px">${this._esc(this._pbEditingId ? t.pbFormTitleEdit : t.pbFormTitleNew)}</h4>
          <div class="form-grid" style="margin-top:0">
            <label style="grid-column:1 / -1">${this._esc(t.pbDeviceLabel)}
              <select id="pb-device">
                <option value="" ${!this._pbForm.statistic_id ? "selected" : ""}>${this._esc(t.pbDevicePlaceholder)}</option>
                ${devices.map((dv) => `<option value="${this._esc(dv.statistic_id)}" ${this._pbForm.statistic_id === dv.statistic_id ? "selected" : ""}>${this._esc(`${dv.name} (~${Number(dv.yearly_kwh).toLocaleString(lang, { maximumFractionDigits: 0 })} kWh/J. · ${money(dv.yearly_cost)})`)}</option>`).join("")}
              </select>
            </label>
            <label>${this._esc(t.pbNameLabel)}
              <input id="pb-name" type="text" placeholder="${this._esc(t.pbNamePlaceholder)}" value="${this._esc(this._pbForm.name)}"/>
            </label>
            <label>${this._esc(t.pbPurchaseLabel.replace("{cur}", cur))}
              <input id="pb-price" type="number" step="1" min="0" placeholder="600" value="${this._esc(this._pbForm.purchase_price)}"/>
            </label>
            <label>${this._esc(t.pbNewKwhLabel)}
              <input id="pb-new-kwh" type="number" step="1" min="0" placeholder="120" value="${this._esc(this._pbForm.new_yearly_kwh)}"/>
            </label>
            <label>${this._esc(t.pbPriceOverrideLabel.replace("{cur}", cur))}
              <input id="pb-unit-price" type="number" step="0.001" min="0" placeholder="${this._esc(String(d?.unit_price ?? 0.30))}" value="${this._esc(this._pbForm.unit_price_override)}"/>
            </label>
          </div>
          ${selDev ? `
            <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:10px">
              <span class="muted" style="font-size:12px">${this._esc(t.pbQuickLabel)}:</span>
              ${[30, 50, 70].map((pct) => `<button class="btn" type="button" data-pb-quick="${pct}" style="padding:3px 10px;font-size:12px">−${pct} % (${Math.round(selDev.yearly_kwh * (1 - pct / 100))} kWh)</button>`).join("")}
            </div>
          ` : ""}
          <div class="toolbar" style="margin-top:14px;margin-bottom:0">
            <button class="btn primary" id="btn-pb-save" type="button" ${canSave ? "" : "disabled"}>${this._esc(t.pbSaveBtn)}</button>
            <button class="btn" id="btn-pb-cancel" type="button">${this._esc(t.bcCancelBtn)}</button>
          </div>
        </div>
      ` : ""}

      <div class="card" style="margin-top:16px">
        <h3 style="margin-bottom:4px">${this._esc(t.pbPvTitle)}</h3>
        <p class="muted" style="margin:0 0 14px;font-size:13px;max-width:780px">${this._esc(t.pbPvSubtitle)}</p>
        ${!pv || !pv.has_solar ? `
          <div class="note-box" style="margin:0">${this._esc(t.pbPvNotConfigured)}</div>
        ` : `
          ${pvr ? `
            <div class="grid">
              <div class="kpi">
                <div class="kpi-label">${this._esc(t.pbPvSelfCons)}</div>
                <div class="kpi-val">${this._esc(Number(pvr.self_consumption_pct).toLocaleString(lang, { maximumFractionDigits: 1 }))} %</div>
                <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(kwhFmt(pvr.self_consumed_kwh))} / ${this._esc(kwhFmt(pvr.solar_kwh))}</div>
              </div>
              <div class="kpi">
                <div class="kpi-label">${this._esc(t.pbPvAutarky)}</div>
                <div class="kpi-val">${this._esc(Number(pvr.autarky_pct).toLocaleString(lang, { maximumFractionDigits: 1 }))} %</div>
                <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.pbPvSaved)}: ${this._esc(money(pvr.total_savings))}</div>
              </div>
              <div class="kpi">
                <div class="kpi-label">${this._esc(t.pbPvAmortized)}</div>
                <div class="kpi-val">${pvr.net_investment > 0 ? `${this._esc(Number(pvr.amortized_pct).toLocaleString(lang, { maximumFractionDigits: 1 }))} %` : "—"}</div>
                <div class="muted" style="font-size:12px;margin-top:4px">${pvr.remaining_years !== null ? this._esc(t.pbPvRemYears.replace("{y}", Number(pvr.remaining_years).toLocaleString(lang, { maximumFractionDigits: 1 }))) : ""}</div>
              </div>
            </div>
            ${pvr.battery_efficiency_pct !== null ? `
              <div class="note-box" style="margin:0 0 14px">${this._esc(t.pbPvBatteryLoss.replace("{kwh}", kwhFmt(pvr.battery_loss_kwh)).replace("{cost}", money(pvr.battery_loss_cost)).replace("{eff}", Number(pvr.battery_efficiency_pct).toLocaleString(lang, { maximumFractionDigits: 1 })))}</div>
            ` : ""}
            ${pv.data_start_date && pv.data_end_date ? (() => {
              const fmtIso = (iso) => {
                if (!iso || !/^\d{4}-\d{2}-\d{2}$/.test(String(iso))) return String(iso || "");
                const [y, m, d] = String(iso).split("-").map(Number);
                return new Date(y, m - 1, d).toLocaleDateString(lang);
              };
              const rangeTxt = t.pbPvDataRange
                .replace("{start}", fmtIso(pv.data_start_date))
                .replace("{end}", fmtIso(pv.data_end_date))
                .replace("{days}", String(pv.data_days || 0));
              return `<div class="muted" style="font-size:12px;margin:2px 0 14px">${this._esc(rangeTxt)}${pvr.net_investment <= 0 ? ` · ${this._esc(t.pbPvDataRangeHint)}` : ""}</div>`;
            })() : ""}
          ` : ""}
          <div class="form-grid" style="margin-top:0">
            <label>${this._esc(t.pbPvInvLabel.replace("{cur}", cur))}
              <input id="pb-pv-inv" type="number" step="100" min="0" placeholder="${this._esc(t.pbPvInvPlaceholder)}" value="${this._esc(this._pbPvForm.investment_cost)}"/>
            </label>
            <label>${this._esc(t.pbPvSubsidyLabel.replace("{cur}", cur))}
              <input id="pb-pv-sub" type="number" step="100" min="0" placeholder="0" value="${this._esc(this._pbPvForm.subsidy)}"/>
            </label>
            <label>${this._esc(t.pbPvFitLabel.replace("{cur}", cur))}
              <input id="pb-pv-fit" type="number" step="0.001" min="0" placeholder="0.08" value="${this._esc(this._pbPvForm.feed_in_tariff)}"/>
            </label>
            <label>${this._esc(t.pbPvCommLabel)}
              <input id="pb-pv-comm" type="date" value="${this._esc(this._pbPvForm.commission_date)}"/>
            </label>
          </div>
          <div class="toolbar" style="margin-top:12px;margin-bottom:0">
            <button class="btn primary" id="btn-pb-pv-save" type="button" ${this._busy ? "disabled" : ""}>${this._esc(t.pbPvSaveBtn)}</button>
          </div>
        `}
      </div>
    `;
  }

  _renderTariffSim(t) {
    const lang = this._hass?.language || "en";
    const r = this._tsResult || this._tsItems.find((x) => x.tariff_id === this._tsSelectedId) || null;
    const cur = r?.currency || this._ovMonthCost?.currency || "EUR";
    const formUnit = this._tsType === "electricity" ? "kWh" : "m³";
    const unit = r?.unit || formUnit;
    const fmtMoney = (v, c = cur) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${c}`;
    const fmtUsage = (v, u = unit) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${u}`;
    const fmtPrice = (v, c = cur) => v === null || v === undefined ? "—" : `${Number(v).toLocaleString(lang, { minimumFractionDigits: 3, maximumFractionDigits: 4 })} ${c}`;
    const isSaving = r && Number(r.diff) <= 0;
    const diffAbs = r ? Math.abs(Number(r.diff || 0)) : 0;
    const yearlyAbs = r ? Math.abs(Number(r.yearly_diff || 0)) : 0;
    const hasCurBaseFee = Boolean(r && Number(r.current_base_fee_cost || 0) > 0);
    const hasCurrentTariffRef = Boolean(r && r.comparison_source === "current_tariff");
    const hasAnyCurrent = this._tsItems.some((x) => Boolean(x.is_current));
    const altEffTotal = r ? Number(r.alt_effective_total_cost ?? r.alt_total_cost ?? 0) : 0;
    const altBonusProrated = r ? Number(r.alt_bonus_prorated || 0) : 0;
    const canSave = !this._busy && String(this._tsForm.unit_price || "").trim() !== "";
    const bestId = this._tsItems.find((x) => x.has_sources)?.tariff_id || null;

    return `
      ${r && r.has_sources ? `
        <div class="grid">
          <div class="kpi">
            <div class="kpi-label">${hasCurrentTariffRef ? this._esc(t.tsKpiCurrentRef.replace("{name}", r.current_tariff_name || "")) : (hasCurBaseFee ? t.tsKpiCurrentWithBase : t.tsKpiCurrentNoBase)}</div>
            <div class="kpi-val">${this._esc(fmtMoney(r.current_total_cost))}</div>
            <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.tsKpiAvgSub.replace("{v}", fmtPrice(r.current_avg_price)).replace("{unit}", unit))}</div>
            ${hasCurBaseFee
              ? `<div class="muted" style="font-size:12px;margin-top:2px">${this._esc((r.base_fee_source === "ha_native"
                  ? (r.native_fixed_cost_mode === "recorded" ? t.dcKpiBaseSubNativeRecorded : r.native_fixed_cost_mode === "partial" ? t.dcKpiBaseSubNativePartial : r.native_fixed_cost_mode === "estimated" ? t.dcKpiBaseSubNativeEstimated : t.dcKpiBaseSubNative)
                  : t.tsKpiBaseSub).replace("{fee}", fmtMoney(r.current_base_fee_cost)))}</div>`
              : (!hasCurrentTariffRef ? `<div class="hint-links"><button class="hint-link-btn" data-goto-fees="1">${this._esc(t.dcAddBaseFeeLink)}</button></div>` : "")}
          </div>
          ${r.is_current && hasCurrentTariffRef ? `
            <div class="kpi">
              <div class="kpi-label">${this._esc(t.tsNoOfferTitle)}</div>
              <div class="kpi-val muted">—</div>
              <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.tsNoOfferSub)}</div>
            </div>
            <div class="kpi">
              <div class="kpi-label">${this._esc(t.tsKpiSavings)}</div>
              <div class="kpi-val muted">—</div>
              <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.tsNoOfferHint)}</div>
            </div>
          ` : `
            <div class="kpi">
              <div class="kpi-label">${this._esc(r.name || t.tsKpiAlt)}</div>
              <div class="kpi-val">${this._esc(fmtMoney(altEffTotal))}</div>
              <div class="muted" style="font-size:12px;margin-top:4px">${this._esc(t.tsKpiAvgSub.replace("{v}", fmtPrice(r.alt_avg_price)).replace("{unit}", unit))} · ${this._esc(t.tsKpiEffMonthly.replace("{v}", fmtMoney(r.alt_effective_monthly ?? (altEffTotal / Math.max(0.01, Number(r.period_months || 1))))))}</div>
              ${Number(r.alt_base_fee_cost) > 0 ? `<div class="muted" style="font-size:12px;margin-top:2px">${this._esc(t.tsKpiBaseSub.replace("{fee}", fmtMoney(r.alt_base_fee_cost)))}</div>` : ""}
              ${altBonusProrated > 0 ? `<div class="muted" style="font-size:12px;margin-top:2px;color:#4caf50">${this._esc(t.tsKpiBonusSub.replace("{v}", fmtMoney(altBonusProrated)))}</div>` : ""}
            </div>
            <div class="kpi">
              <div class="kpi-label">${isSaving ? t.tsKpiSavings : t.tsKpiExtra}</div>
              <div class="kpi-val" style="color:${isSaving ? "#4caf50" : "#db4437"}">${this._esc(fmtMoney(diffAbs))}</div>
              <div class="kpi-untracked">${this._esc((isSaving ? t.tsKpiYearlyCheaper : t.tsKpiYearlyMore).replace("{v}", fmtMoney(yearlyAbs)))}</div>
              ${r.uses_ht_nt ? `<div class="muted" style="font-size:12px;margin-top:2px">${this._esc(t.tsKpiSplitSub.replace("{ht}", fmtUsage(r.peak_usage)).replace("{nt}", fmtUsage(r.off_peak_usage)))}</div>` : ""}
            </div>
          `}
        </div>
      ` : ""}

      <div class="card">
        <div class="card-header">
          <div>
            <h3>${t.tsTitle}</h3>
            <p class="muted" style="margin:4px 0 0;font-size:13px;max-width:780px">${this._esc(t.tsSubtitle)}</p>
          </div>
          <div class="header-actions">
            <button class="btn primary" id="btn-ts-add" type="button" ${this._busy ? "disabled" : ""}>${this._esc(t.tsAddBtn)}</button>
          </div>
        </div>

        <div class="toolbar">
          <label>${t.dcRangeLabel}:
            <select id="ts-range">
              ${["last_12_months", "this_year", "last_year", "last_30_days"].map((rk) => `<option value="${rk}" ${this._tsRange === rk ? "selected" : ""}>${this._esc(t.tsRanges[rk])}</option>`).join("")}
            </select>
          </label>
        </div>

        ${r && r.native_fixed_cost_overlap ? `<div class="note-box" style="margin:0 0 12px;border-left:4px solid #ff9800;background:rgba(255,152,0,0.08)">${this._esc(t.dcDupBaseFeeWarn)}</div>` : ""}
        ${this._tsItems.length === 0 ? `
          <div class="note-box" style="margin:0">${this._esc(t.tsEmptyList)}</div>
        ` : `
          ${!hasAnyCurrent ? `<div class="note-box" style="margin:0 0 12px">${this._esc(t.tsNoCurrentHint)}</div>` : ""}
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>${t.tsColName}</th>
                  <th>${t.bcColType}</th>
                  <th>${t.tsColTariff}</th>
                  <th class="num-col">${t.tsColTotal}</th>
                  <th class="num-col">${t.tsColEffMonthly}</th>
                  <th class="num-col">${t.tsColYearlyDiff}</th>
                  <th style="width:170px;text-align:right">${t.bcColActions}</th>
                </tr>
              </thead>
              <tbody>
                ${this._tsItems.map((it) => {
                  const sel = it.tariff_id === this._tsSelectedId;
                  const isBest = it.tariff_id === bestId && this._tsItems.length > 1;
                  const isCur = Boolean(it.is_current);
                  const u = it.unit || (it.energy_type === "electricity" ? "kWh" : "m³");
                  const termPart = it.term_months ? ` · ${t.tsTermShort.replace("{n}", String(it.term_months))}` : "";
                  const bonusPart = Number(it.bonus || 0) > 0 ? ` · −${fmtMoney(it.bonus, it.currency)} Bonus` : "";
                  const rateDesc = `${fmtPrice(it.alt_unit_price, it.currency)}/${u}${it.alt_off_peak_price !== null && it.alt_off_peak_price !== undefined ? ` (NT: ${fmtPrice(it.alt_off_peak_price, it.currency)})` : ""}${Number(it.alt_base_fee_monthly || 0) > 0 ? ` + ${fmtMoney(it.alt_base_fee_monthly, it.currency)}/${lang.startsWith("de") ? "Mon." : "mo"}` : ""}${termPart}${bonusPart}`;
                  const rangeSub = (it.valid_from || it.valid_to) ? `${it.valid_from || "…"} – ${it.valid_to || "…"}` : "";
                  const effTotal = Number(it.alt_effective_total_cost ?? it.alt_total_cost ?? 0);
                  const effMo = Number(it.alt_effective_monthly ?? (effTotal / Math.max(0.01, Number(it.period_months || 1))));
                  const sav = Number(it.yearly_diff || 0) <= 0;
                  return `
                    <tr data-ts-select="${this._esc(it.tariff_id)}" style="cursor:pointer;${sel ? "background:rgba(3,169,244,0.08)" : ""}">
                      <td>
                        <div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px">
                          <strong>${this._esc(it.name)}</strong>
                          ${isCur ? `<span class="badge muted-b" style="font-size:10px">${this._esc(t.tsCurrentBadge)}</span>` : ""}
                          ${isBest ? `<span class="badge ok" style="font-size:10px">${this._esc(t.tsBestBadge)}</span>` : ""}
                        </div>
                        ${rangeSub ? `<div class="muted" style="font-size:11px;margin-top:2px">${this._esc(rangeSub)}</div>` : ""}
                      </td>
                      <td>${this._esc(t.bcTypes[it.energy_type] || it.energy_type)}</td>
                      <td class="mono" style="font-size:12px">${this._esc(rateDesc)}</td>
                      <td class="mono num-col">${it.has_sources ? this._esc(fmtMoney(effTotal, it.currency)) : "—"}</td>
                      <td class="mono num-col">${it.has_sources ? this._esc(fmtMoney(effMo, it.currency)) : "—"}</td>
                      <td class="mono num-col" style="color:${!it.has_sources || (isCur && it.comparison_source === "current_tariff") ? "" : sav ? "#4caf50" : "#db4437"}">${it.has_sources ? `${Number(it.yearly_diff) > 0 ? "+" : ""}${this._esc(fmtMoney(it.yearly_diff, it.currency))}` : "—"}</td>
                      <td style="text-align:right;white-space:nowrap">
                        <button class="btn" type="button" data-ts-edit="${this._esc(it.tariff_id)}" style="padding:4px 10px;font-size:12px">${this._esc(t.bcEditBtn)}</button>
                        <button class="btn danger" type="button" data-ts-del="${this._esc(it.tariff_id)}" style="padding:4px 10px;font-size:12px;margin-left:4px">${this._esc(t.bcDeleteBtn)}</button>
                      </td>
                    </tr>
                  `;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}

        <div class="muted" style="font-size:12px;margin-top:10px">${this._esc(t.tsDisclaimer)}</div>

        ${r && r.has_sources && Array.isArray(r.monthly) && r.monthly.length > 0 ? `
          <div style="margin-top:14px">
            <button class="btn" id="btn-ts-toggle-monthly" type="button">${this._tsShowMonthly ? "▾" : "▸"} ${this._esc(t.tsMonthlyToggle)} (${r.monthly.length}) — ${this._esc(r.name)}</button>
          </div>
          ${this._tsShowMonthly ? `
            <div class="table-wrap" style="margin-top:10px">
              <table>
                <thead>
                  <tr>
                    <th>${t.costColMonth}</th>
                    <th class="num-col">${t.dcColUsage}</th>
                    <th class="num-col">${t.tsColCurrent}</th>
                    <th class="num-col">${t.tsColAlt}</th>
                    <th class="num-col">${t.tsColDiff}</th>
                  </tr>
                </thead>
                <tbody>
                  ${r.monthly.map((m) => `
                    <tr>
                      <td class="mono">${this._esc(m.month)}</td>
                      <td class="mono num-col">${this._esc(fmtUsage(m.usage))}</td>
                      <td class="mono num-col">${this._esc(fmtMoney(m.current_cost))}</td>
                      <td class="mono num-col">${this._esc(fmtMoney(m.alt_cost))}</td>
                      <td class="mono num-col" style="color:${Number(m.diff) <= 0 ? "#4caf50" : "#db4437"}">${Number(m.diff) > 0 ? "+" : ""}${this._esc(fmtMoney(m.diff))}</td>
                    </tr>
                  `).join("")}
                </tbody>
              </table>
            </div>
          ` : ""}
        ` : ""}
      </div>

      ${this._tsFormOpen ? `
        <div class="card" style="margin-top:16px">
          <h4 style="margin-bottom:10px">${this._esc(this._tsForm.is_current
            ? (this._tsEditingId ? t.tsFormTitleCurrentEdit : t.tsFormTitleCurrentNew)
            : (this._tsEditingId ? t.tsFormTitleEdit : t.tsFormTitleNew)
          )}</h4>
          <label class="chk block" style="margin-bottom:12px">
            <input type="checkbox" id="ts-is-current" ${this._tsForm.is_current ? "checked" : ""}/>
            <span>${this._esc(t.tsIsCurrentLabel)}</span>
          </label>
          <div class="form-grid" style="margin-top:0">
            <label>${t.tsNameLabel}
              <input id="ts-name" type="text" placeholder="${this._esc(this._tsForm.is_current ? t.tsNamePlaceholderCurrent : t.tsNamePlaceholder)}" value="${this._esc(this._tsForm.name)}"/>
            </label>
            <label>${t.bcTypeLabel}
              <select id="ts-type">
                ${["electricity", "gas", "water", "heat"].map((et) => `<option value="${et}" ${this._tsType === et ? "selected" : ""}>${this._esc(t.bcTypes[et])}</option>`).join("")}
              </select>
            </label>
            <label>${this._esc(t.tsUnitPriceLabel.replace("{cur}", cur).replace("{unit}", formUnit))}
              <input id="ts-price" type="number" step="0.0001" min="0" placeholder="${this._tsType === "electricity" ? "0.28" : "0.09"}" value="${this._esc(this._tsForm.unit_price)}"/>
            </label>
            <label>${this._esc(t.tsBaseFeeLabel.replace("{cur}", cur))}
              <input id="ts-base" type="number" step="0.01" min="0" placeholder="12.50" value="${this._esc(this._tsForm.base_fee)}"/>
            </label>
            <label>${this._esc(t.tsTermLabel)}
              <input id="ts-term" type="number" step="1" min="1" max="120" placeholder="12" value="${this._esc(this._tsForm.term_months || "")}"/>
            </label>
            <label>${this._esc(t.tsBonusLabel.replace("{cur}", cur))}
              <input id="ts-bonus" type="number" step="0.01" min="0" placeholder="0.00" value="${this._esc(this._tsForm.bonus || "")}"/>
            </label>
            <label>${this._esc(t.tsValidFromLabel)}
              <input id="ts-valid-from" type="date" value="${this._esc(this._tsForm.valid_from || "")}"/>
            </label>
            <label>${this._esc(t.tsValidToLabel)}
              <input id="ts-valid-to" type="date" value="${this._esc(this._tsForm.valid_to || "")}"/>
            </label>
          </div>
          <div style="margin-top:12px">
            <button class="btn" id="btn-ts-toggle-htnt" type="button">${this._tsShowHtNt ? "▾" : "▸"} ${this._esc(t.tsHtNtToggle)}</button>
          </div>
          ${this._tsShowHtNt ? `
            <div class="form-grid" style="margin-top:10px">
              <label>${this._esc(t.tsOffPeakPriceLabel.replace("{cur}", cur).replace("{unit}", formUnit))}
                <input id="ts-nt-price" type="number" step="0.0001" min="0" placeholder="0.21" value="${this._esc(this._tsForm.nt_price)}"/>
              </label>
              <label>${this._esc(t.tsOffPeakStartLabel)}
                <input id="ts-nt-start" type="number" min="0" max="23" value="${this._esc(this._tsForm.nt_start)}"/>
              </label>
              <label>${this._esc(t.tsOffPeakEndLabel)}
                <input id="ts-nt-end" type="number" min="0" max="23" value="${this._esc(this._tsForm.nt_end)}"/>
              </label>
            </div>
          ` : ""}
          <div class="toolbar" style="margin-top:14px;margin-bottom:0">
            <button class="btn primary" id="btn-ts-run" type="button" ${canSave ? "" : "disabled"}>${this._busy ? t.tsCalculating : t.tsSaveBtn}</button>
            <button class="btn" id="btn-ts-cancel" type="button">${t.bcCancelBtn}</button>
          </div>
        </div>
      ` : ""}
    `;
  }

  async _openPrintableReport() {
    const t = this._t();
    const isDe = (this._hass?.language || "en").startsWith("de");
    const lang = this._hass?.language || "en";
    this._reportBusy = true;
    this._render();
    try {
      const data = await this._hass.callWS({
        type: "energy_dashboard_toolbox/energy_report",
        range_key: this._reportRange,
      });
      const cur = data.currency || "EUR";
      const money = (v) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur}`;
      const num = (v, u) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}${u ? " " + u : ""}`;
      const yoy = (pct) => {
        if (pct === null || pct === undefined) return `<span class="muted">—</span>`;
        const n = Number(pct);
        const arrow = n >= 5 ? "↗" : n <= -5 ? "↘" : "→";
        const cls = n >= 5 ? "yoy-up" : n <= -5 ? "yoy-down" : "yoy-flat";
        return `<span class="${cls}">${esc(`${arrow} ${n > 0 ? "+" : ""}${n.toLocaleString(lang, { maximumFractionDigits: 1 })} %`)}</span>`;
      };
      const esc = (v) => this._esc(String(v ?? ""));
      const etLabel = (k) => (t.bcTypes && t.bcTypes[k]) || k;
      const periodTitle = t.repRanges[data.range_key] || data.period_label;
      const genDate = new Date(data.generated_at || Date.now()).toLocaleString(lang);
      const fmtIso = (iso) => {
        if (!iso || !/^\d{4}-\d{2}-\d{2}$/.test(String(iso))) return String(iso || "");
        const [y, m, d] = String(iso).split("-").map(Number);
        return new Date(y, m - 1, d).toLocaleDateString(lang);
      };
      const yoyNotes = [];

      const energiesRows = (data.energies || []).map((e) => {
        if (e.yoy_incomplete) {
          yoyNotes.push(isDe
            ? `${etLabel(e.energy_type)}: Vorjahresvergleich ausgeblendet – unvollständige Daten (${e.prev_days} Tage${e.prev_first_date ? `, ab ${fmtIso(e.prev_first_date)}` : ""}).`
            : `${etLabel(e.energy_type)}: YoY comparison hidden — incomplete prior-year data (${e.prev_days} days${e.prev_first_date ? `, from ${fmtIso(e.prev_first_date)}` : ""}).`);
        }
        const usageYoyCell = e.yoy_incomplete
          ? `<span class="muted">—</span>`
          : `${yoy(e.usage_yoy_pct)}${e.prev_usage !== null && e.prev_usage !== undefined ? `<div class="muted" style="font-size:10px">${esc(num(e.prev_usage, e.unit))}</div>` : ""}`;
        const costYoyCell = e.yoy_incomplete
          ? `<span class="muted">—</span>`
          : `${yoy(e.cost_yoy_pct)}${e.prev_total_cost !== null && e.prev_total_cost !== undefined ? `<div class="muted" style="font-size:10px">${esc(money(e.prev_total_cost))}</div>` : ""}`;
        return `
        <tr>
          <td><strong>${esc(etLabel(e.energy_type))}</strong></td>
          <td class="num">${esc(num(e.usage, e.unit))}</td>
          <td class="num">${esc(money(e.energy_cost))}</td>
          <td class="num">${esc(money(e.base_fee_cost))}${e.base_fee_source === "ha_native" ? `<div class="muted" style="font-size:10px">${esc(e.native_fixed_cost_mode === "recorded" ? t.nativeModeRecorded : e.native_fixed_cost_mode === "partial" ? t.nativeModePartial : t.nativeModeEstimated)}</div>` : ""}</td>
          <td class="num"><strong>${esc(money(e.total_cost))}</strong></td>
          <td class="num">${usageYoyCell}</td>
          <td class="num">${costYoyCell}</td>
        </tr>
      `;
      }).join("");

      const eb = data.electricity_breakdown || {};
      const devRows = (data.top_devices || []).map((d, idx) => `
        <tr>
          <td class="num muted">${idx + 1}</td>
          <td>${esc(d.name || d.statistic_id)}</td>
          <td class="num">${esc(num(d.kwh, "kWh"))}</td>
          <td class="num">${esc(money(d.cost))}</td>
          <td class="num">${esc(Number(d.share_pct || 0).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }))} %</td>
          <td class="num">${yoy(d.trend_pct)}${d.prev_kwh !== null && d.prev_kwh !== undefined ? `<div class="muted" style="font-size:10px">${esc(num(d.prev_kwh, "kWh"))}</div>` : ""}</td>
        </tr>
      `).join("");

      const areaRows = (data.top_areas || []).map((a) => `
        <tr>
          <td>${esc(a.name)}</td>
          <td class="num">${esc(a.device_count)}</td>
          <td class="num">${esc(num(a.kwh, "kWh"))}</td>
          <td class="num">${esc(money(a.cost))}</td>
          <td class="num">${esc(Number(a.share_pct || 0).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 }))} %</td>
          <td class="num">${yoy(a.trend_pct)}${a.prev_kwh !== null && a.prev_kwh !== undefined ? `<div class="muted" style="font-size:10px">${esc(num(a.prev_kwh, "kWh"))}</div>` : ""}</td>
        </tr>
      `).join("");

      const contractRows = (data.contracts || []).map((c) => `
        <tr>
          <td>${esc(etLabel(c.energy_type))}</td>
          <td><strong>${esc(c.name)}</strong></td>
          <td class="num">${esc(Number(c.alt_unit_price || 0).toLocaleString(lang, { minimumFractionDigits: 3, maximumFractionDigits: 4 }))} ${esc(cur)}/${c.energy_type === "electricity" ? "kWh" : "m³"}</td>
          <td class="num">${esc(money(c.alt_base_fee_monthly))}/${isDe ? "Mon." : "mo"}</td>
          <td class="num">${esc(c.valid_to || "—")}</td>
        </tr>
      `).join("");

      const prepayRows = (data.prepayments || []).map((p) => `
        <tr>
          <td>${esc(etLabel(p.energy_type))}</td>
          <td>${esc(p.start || "—")} – ${esc(p.end || "—")}</td>
          <td class="num">${esc(money(p.monthly_prepayment))}/${isDe ? "Mon." : "mo"}</td>
        </tr>
      `).join("");

      const q = data.quality || {};
      const grandTotal = (data.energies || []).reduce((acc, e) => acc + Number(e.total_cost || 0), 0);

      const html = `<!doctype html>
<html lang="${isDe ? "de" : "en"}">
<head>
<meta charset="utf-8"/>
<title>${esc(isDe ? "Energiebilanz" : "Energy Report")} – ${esc(data.period_label)}</title>
<style>
  @page { size: A4; margin: 14mm; }
  * { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; color: #1c2430; background: #f4f6f8; margin: 0; padding: 20px; line-height: 1.45; }
  .toolbar { max-width: 210mm; margin: 0 auto 14px; display: flex; justify-content: flex-end; gap: 8px; }
  .toolbar button { border: 1px solid #cbd5e1; background: #fff; color: #1c2430; padding: 8px 14px; border-radius: 6px; font-size: 13px; cursor: pointer; font-weight: 500; }
  .toolbar button.primary { background: #03a9f4; border-color: #03a9f4; color: #fff; }
  .page { max-width: 210mm; margin: 0 auto; background: #fff; padding: 24px 28px; border: 1px solid #e2e8f0; border-radius: 8px; }
  header { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 3px solid #0284c7; padding-bottom: 12px; margin-bottom: 18px; }
  header h1 { margin: 0; font-size: 22px; color: #0f172a; }
  header .meta { font-size: 11px; color: #64748b; text-align: right; }
  .kpis { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-bottom: 18px; }
  .kpi { border: 1px solid #e2e8f0; border-top: 3px solid #0284c7; background: #f8fbff; border-radius: 6px; padding: 10px 12px; }
  .kpi:nth-child(2) { border-top-color: #10b981; background: #f4fbf8; }
  .kpi:nth-child(3) { border-top-color: #6366f1; background: #f6f7ff; }
  .kpi .lbl { font-size: 10px; text-transform: uppercase; letter-spacing: 0.05em; color: #475569; }
  .kpi .val { font-size: 19px; font-weight: 600; margin-top: 3px; color: #0f172a; }
  .kpi .sub { font-size: 11px; color: #64748b; margin-top: 2px; }
  h2 { font-size: 13px; text-transform: uppercase; letter-spacing: 0.05em; color: #0369a1; border-bottom: 1px solid #bae6fd; padding-bottom: 4px; margin: 18px 0 8px; }
  table { width: 100%; border-collapse: collapse; font-size: 12px; }
  th, td { padding: 6px 8px; border-bottom: 1px solid #f1f5f9; text-align: left; }
  th { font-size: 10px; text-transform: uppercase; color: #475569; background: #f8fafc; border-bottom: 1px solid #cbd5e1; }
  .num { text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap; }
  .muted { color: #64748b; }
  .yoy-up { color: #dc2626; font-weight: 600; }
  .yoy-down { color: #16a34a; font-weight: 600; }
  .yoy-flat { color: #64748b; font-weight: 500; }
  footer { margin-top: 22px; padding-top: 10px; border-top: 1px solid #e2e8f0; font-size: 10px; color: #64748b; display: flex; justify-content: space-between; }
  @media print {
    body { background: #fff; padding: 0; }
    .toolbar { display: none !important; }
    .page { border: none; border-radius: 0; padding: 0; max-width: none; }
    tr, .kpi { break-inside: avoid; }
  }
</style>
</head>
<body>
  <div class="toolbar">
    <button class="primary" onclick="window.print()">${isDe ? "Als PDF speichern / Drucken" : "Save as PDF / Print"}</button>
    <button onclick="window.close()">${isDe ? "Schließen" : "Close"}</button>
  </div>
  <div class="page">
    <header>
      <div>
        <h1>${isDe ? "Energiebilanz" : "Energy Report"} · ${esc(periodTitle)}</h1>
        <div class="muted" style="font-size:12px;margin-top:3px">${esc(fmtIso(data.start_date))} – ${esc(fmtIso(data.end_date))}</div>
      </div>
      <div class="meta">
        <div>${isDe ? "Erstellt am" : "Generated"}: ${esc(genDate)}</div>
        <div>Energy Dashboard Toolbox v${esc(data.toolbox_version)}</div>
        <div>Home Assistant ${esc(data.ha_version)}</div>
      </div>
    </header>

    <div class="kpis">
      <div class="kpi">
        <div class="lbl">${isDe ? "Gesamtkosten (alle Arten)" : "Total cost (all types)"}</div>
        <div class="val">${esc(money(grandTotal))}</div>
        <div class="sub">${isDe ? "inkl. erfasster Grundgebühren" : "incl. tracked base fees"}</div>
      </div>
      <div class="kpi">
        <div class="lbl">${isDe ? "Strombezug / Geräte" : "Grid / Devices"}</div>
        <div class="val">${esc(num(eb.grid_kwh, "kWh"))}</div>
        <div class="sub">${isDe ? "nicht erfasst" : "untracked"}: ${esc(num(eb.untracked_kwh, "kWh"))} (${esc(money(eb.untracked_cost))})</div>
      </div>
      <div class="kpi">
        <div class="lbl">${isDe ? "Datenqualität" : "Data quality"}</div>
        <div class="val">${esc(q.monitored_sensors || 0)} ${isDe ? "Sensoren" : "sensors"}</div>
        <div class="sub">${esc(q.anomaly_count || 0)} ${isDe ? "Auffälligkeiten" : "anomalies"} · ${esc(q.overtracking_count || 0)} ${isDe ? "Übererfassung" : "over-tracking"} · <span style="white-space:nowrap">${esc(q.backup_count || 0)} Backups</span></div>
      </div>
    </div>

    ${energiesRows ? `
      <h2>${isDe ? "Übersicht nach Energieart" : "Overview by Energy Type"}</h2>
      <table>
        <thead>
          <tr>
            <th>${isDe ? "Energieart" : "Energy"}</th>
            <th class="num">${isDe ? "Verbrauch" : "Usage"}</th>
            <th class="num">${isDe ? "Energiekosten" : "Energy cost"}</th>
            <th class="num">${isDe ? "Grundgebühr" : "Base fee"}</th>
            <th class="num">${isDe ? "Gesamt" : "Total"}</th>
            <th class="num">${isDe ? "Verbrauch vs. Vorjahr" : "Usage YoY"}</th>
            <th class="num">${isDe ? "Kosten vs. Vorjahr" : "Cost YoY"}</th>
          </tr>
        </thead>
        <tbody>${energiesRows}</tbody>
      </table>
      ${yoyNotes.length ? `<div class="muted" style="font-size:10px;margin-top:4px">${yoyNotes.map((n) => esc(n)).join(" ")}</div>` : ""}
    ` : ""}

    ${devRows ? `
      <h2>${isDe ? "Top-10-Verbraucher (Geräte)" : "Top 10 Consumers (Devices)"}</h2>
      <table>
        <thead>
          <tr>
            <th class="num" style="width:28px">#</th>
            <th>${isDe ? "Gerät" : "Device"}</th>
            <th class="num">${isDe ? "Verbrauch" : "Usage"}</th>
            <th class="num">${isDe ? "Kosten (ca.)" : "Cost (est.)"}</th>
            <th class="num">${isDe ? "Anteil" : "Share"}</th>
            <th class="num">${isDe ? "vs. Vorjahr" : "YoY"}</th>
          </tr>
        </thead>
        <tbody>${devRows}</tbody>
      </table>
      <div class="muted" style="font-size:10px;margin-top:4px">${isDe ? "Anteil bezogen auf den gemessenen Geräteverbrauch. Vorjahresvergleich nur bei mindestens 90 % Tagesabdeckung." : "Share relative to measured device usage. Year-over-year comparison shown only with ≥ 90 % prior-year day coverage."}</div>
    ` : ""}

    ${areaRows ? `
      <h2>${isDe ? "Top-5-Bereiche" : "Top 5 Areas"}</h2>
      <table>
        <thead>
          <tr>
            <th>${isDe ? "Bereich" : "Area"}</th>
            <th class="num">${isDe ? "Geräte" : "Devices"}</th>
            <th class="num">${isDe ? "Verbrauch" : "Usage"}</th>
            <th class="num">${isDe ? "Kosten (ca.)" : "Cost (est.)"}</th>
            <th class="num">${isDe ? "Anteil" : "Share"}</th>
            <th class="num">${isDe ? "vs. Vorjahr" : "YoY"}</th>
          </tr>
        </thead>
        <tbody>${areaRows}</tbody>
      </table>
    ` : ""}

    ${contractRows ? `
      <h2>${isDe ? "Aktuelle Verträge" : "Current Contracts"}</h2>
      <table>
        <thead>
          <tr>
            <th>${isDe ? "Art" : "Type"}</th>
            <th>${isDe ? "Tarif" : "Tariff"}</th>
            <th class="num">${isDe ? "Arbeitspreis" : "Unit price"}</th>
            <th class="num">${isDe ? "Grundgebühr" : "Base fee"}</th>
            <th class="num">${isDe ? "Gültig bis" : "Valid until"}</th>
          </tr>
        </thead>
        <tbody>${contractRows}</tbody>
      </table>
    ` : ""}

    ${prepayRows ? `
      <h2>${isDe ? "Hinterlegte Abschläge" : "Saved Prepayments"}</h2>
      <table>
        <thead>
          <tr>
            <th>${isDe ? "Art" : "Type"}</th>
            <th>${isDe ? "Zeitraum" : "Period"}</th>
            <th class="num">${isDe ? "Monatlicher Abschlag" : "Monthly prepayment"}</th>
          </tr>
        </thead>
        <tbody>${prepayRows}</tbody>
      </table>
    ` : ""}

    <footer>
      <span>${isDe ? "Erstellt mit Energy Dashboard Toolbox · Unverbindliche Auswertung auf Basis aufgezeichneter Home-Assistant-Statistiken." : "Generated by Energy Dashboard Toolbox · Non-binding summary based on recorded Home Assistant statistics."}</span>
      <span>${esc(data.period_label)}</span>
    </footer>
  </div>
</body>
</html>`;

      const win = window.open("", "_blank");
      if (win && win.document) {
        win.document.open();
        win.document.write(html);
        win.document.close();
        this._showReport = false;
      } else {
        const blob = new Blob([html], { type: "text/html;charset=utf-8" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `energy-report-${data.period_label}.html`;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        this._showReport = false;
        this._reportBlockedFile = `energy-report-${data.period_label}.html`;
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._reportBusy = false;
      this._render();
    }
  }

  _exportDeviceCostsCsv() {
    const rep = this._dcReport;
    if (!rep) return;
    const isDe = (this._hass?.language || "en").startsWith("de");
    const sep = isDe ? ";" : ",";
    const cur = rep.currency || "EUR";
    const fmtNum = (v, d = 2) => {
      if (v === null || v === undefined || Number.isNaN(Number(v))) return "";
      const s = Number(v).toFixed(d);
      return isDe ? s.replace(".", ",") : s;
    };
    const esc = (v) => {
      const s = String(v ?? "");
      return (s.includes(sep) || s.includes('"') || s.includes("\n"))
        ? `"${s.replace(/"/g, '""')}"`
        : s;
    };
    const rows = [];
    if (this._dcView === "areas") {
      rows.push(isDe
        ? ["Bereich", "Geräte", "Verbrauch (kWh)", `Kosten (${cur})`, "Anteil (%)", "Trend (%)", "Dauerläufer", "Nacht-Standby"]
        : ["Area", "Devices", "Usage (kWh)", `Cost (${cur})`, "Share (%)", "Trend (%)", "Always-on", "Night standby"]);
      const list = Array.isArray(rep.areas) ? rep.areas : [];
      for (const a of list) {
        rows.push([
          a.area_name || "",
          a.device_count ?? "",
          fmtNum(a.kwh, 2),
          fmtNum(a.cost, 2),
          fmtNum(a.share_pct, 1),
          fmtNum(a.trend_pct, 1),
          a.always_on_count ?? 0,
          a.night_standby_count ?? 0,
        ]);
      }
    } else {
      rows.push(isDe
        ? ["Gerät", "Verbrauch (kWh)", `Kosten (${cur})`, "Anteil (%)", "Trend (%)", `Hochrechnung/Jahr (${cur})`, "Muster", "Statistic ID"]
        : ["Device", "Usage (kWh)", `Cost (${cur})`, "Share (%)", "Trend (%)", `Yearly projection (${cur})`, "Pattern", "Statistic ID"]);
      const list = this._dcHideZero
        ? (rep.devices || []).filter((d) => Number(d.kwh) > 0)
        : (rep.devices || []);
      for (const d of list) {
        rows.push([
          this._sensorName(d.statistic_id),
          fmtNum(d.kwh, 2),
          fmtNum(d.cost, 2),
          fmtNum(d.share_pct, 1),
          fmtNum(d.trend_pct, 1),
          fmtNum(d.yearly_projection, 2),
          d.pattern || "",
          d.statistic_id || "",
        ]);
      }
    }
    const csv = "\uFEFF" + rows.map((r) => r.map(esc).join(sep)).join("\r\n");
    const blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    const stamp = new Date().toISOString().slice(0, 10);
    a.href = url;
    a.download = `energy-toolbox-${this._dcView}-${rep.range_key || "report"}-${stamp}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  _renderDeviceCosts(t) {
    const lang = this._hass?.language || "en";
    const rep = this._dcReport;
    const cur = rep?.currency || this._costCurrency || "EUR";
    const fmtMoney = (v) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur}`;
    const fmtKwh = (v) => `${Number(v || 0).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} kWh`;
    const allDevs = rep?.devices || [];
    const baseDevices = this._dcHideZero ? allDevs.filter((d) => Number(d.kwh) > 0) : allDevs;
    const isTrendAlert = (d) => d.trend_pct !== null && d.trend_pct !== undefined && Number(d.trend_pct) >= 25.0;
    const renderTrendBadge = (pct) => {
      if (pct === null || pct === undefined) return "";
      const v = Number(pct);
      if (Number.isNaN(v)) return "";
      const arrow = v >= 15 ? "↗" : v <= -15 ? "↘" : "→";
      const cls = v >= 25 ? "warn" : v <= -15 ? "ok" : "muted-b";
      const txt = `${v > 0 ? "+" : ""}${v.toLocaleString(lang, { maximumFractionDigits: 0 })} %`;
      return `<span class="badge ${cls}" style="font-size:10px">${arrow} ${txt}</span>`;
    };
    const filterCounts = this._dcView === "areas"
      ? (() => {
          const al = Array.isArray(rep?.areas) ? rep.areas : [];
          return {
            all: al.length,
            always_on: al.filter((a) => Number(a.always_on_count || 0) > 0).length,
            night_standby: al.filter((a) => Number(a.night_standby_count || 0) > 0).length,
            trend: al.filter(isTrendAlert).length,
          };
        })()
      : {
          all: baseDevices.length,
          always_on: baseDevices.filter((d) => d.pattern === "always_on").length,
          night_standby: baseDevices.filter((d) => d.pattern === "night_standby").length,
          trend: baseDevices.filter(isTrendAlert).length,
        };
    const filteredDevices = this._dcFilter === "always_on"
      ? baseDevices.filter((d) => d.pattern === "always_on")
      : this._dcFilter === "night_standby"
        ? baseDevices.filter((d) => d.pattern === "night_standby")
        : this._dcFilter === "trend"
          ? baseDevices.filter(isTrendAlert)
          : baseDevices;
    const untrackedKwh = rep ? Math.max(0, Number(rep.grid_kwh || 0) - Number(rep.devices_total_kwh || 0)) : 0;
    const untrackedCost = rep ? Math.max(0, Number(rep.grid_cost || 0) - Number(rep.devices_total_cost || 0)) : 0;
    const totalGridCost = rep ? Math.max(Number(rep.grid_cost || 0), Number(rep.devices_total_cost || 0)) : 0;
    const tableRows = filteredDevices.map((d) => ({ ...d, is_untracked: false }));
    if (this._dcFilter === "all" && rep && (untrackedKwh > 0.005 || untrackedCost > 0.005)) {
      tableRows.push({
        statistic_id: "__untracked__",
        kwh: untrackedKwh,
        cost: untrackedCost,
        share_pct: totalGridCost > 0 ? (untrackedCost / totalGridCost) * 100 : 0,
        monthly: [],
        is_untracked: true,
      });
    }
    if (this._dcSort === "kwh") {
      tableRows.sort((a, b) => Number(b.kwh || 0) - Number(a.kwh || 0));
    } else if (this._dcSort === "trend") {
      tableRows.sort((a, b) => {
        const av = a.trend_pct === null || a.trend_pct === undefined ? -999999 : Number(a.trend_pct);
        const bv = b.trend_pct === null || b.trend_pct === undefined ? -999999 : Number(b.trend_pct);
        return (bv - av) || (Number(b.cost || 0) - Number(a.cost || 0));
      });
    } else if (this._dcSort === "name") {
      tableRows.sort((a, b) => {
        const an = a.is_untracked ? t.dcUntrackedRow : this._sensorName(a.statistic_id);
        const bn = b.is_untracked ? t.dcUntrackedRow : this._sensorName(b.statistic_id);
        return String(an).localeCompare(String(bn));
      });
    } else {
      tableRows.sort((a, b) => (Number(b.cost || 0) - Number(a.cost || 0)) || (Number(b.kwh || 0) - Number(a.kwh || 0)));
    }
    const maxCost = tableRows.length ? Math.max(...tableRows.map((d) => Number(d.cost || 0)), 0.01) : 1;

    return `
      <div class="grid">
        <div class="kpi">
          <div class="kpi-label">${rep && Number(rep.base_fee_cost) > 0 ? t.dcKpiTotal : t.dcKpiTotalNoBase}</div>
          <div class="kpi-val">${rep ? this._esc(fmtMoney(rep.total_cost)) : "—"}</div>
          ${rep && Number(rep.base_fee_cost) > 0
            ? `<div class="muted" style="font-size:12px;margin-top:4px">${this._esc((rep.base_fee_source === "ha_native"
                ? (rep.native_fixed_cost_mode === "recorded" ? t.dcKpiBaseSubNativeRecorded : rep.native_fixed_cost_mode === "partial" ? t.dcKpiBaseSubNativePartial : rep.native_fixed_cost_mode === "estimated" ? t.dcKpiBaseSubNativeEstimated : t.dcKpiBaseSubNative)
                : t.dcKpiBaseSub).replace("{fee}", fmtMoney(rep.base_fee_cost)))}</div>`
            : rep ? `<div class="hint-links"><button class="hint-link-btn" data-goto-fees="1">${this._esc(t.dcAddBaseFeeLink)}</button></div>` : ""}
        </div>
        <div class="kpi">
          <div class="kpi-label">${t.dcKpiDevKwh}</div>
          <div class="kpi-val">${rep ? this._esc(fmtKwh(rep.devices_total_kwh)) : "—"}</div>
          ${rep && untrackedKwh > 0.005 ? `<div class="kpi-untracked">${this._esc(t.dcUntrackedSub.replace("{val}", fmtKwh(untrackedKwh)))}</div>` : ""}
        </div>
        <div class="kpi">
          <div class="kpi-label">${t.dcKpiDevCost}</div>
          <div class="kpi-val">${rep ? this._esc(fmtMoney(rep.devices_total_cost)) : "—"}</div>
          ${rep && untrackedCost > 0.005 ? `<div class="kpi-untracked">${this._esc(t.dcUntrackedSub.replace("{val}", fmtMoney(untrackedCost)))}</div>` : ""}
        </div>
      </div>

      <div class="card">
        <h3 style="margin-bottom:4px">${t.dcTitle}</h3>
        <p class="muted" style="margin:0 0 12px;font-size:13px;max-width:780px">${this._esc(t.dcSubtitle)}</p>

        <div class="toolbar">
          <label>${t.dcRangeLabel}:
            <select id="dc-range">
              ${Object.keys(t.dcRanges).map((k) => `<option value="${k}" ${this._dcRange === k ? "selected" : ""}>${this._esc(t.dcRanges[k])}</option>`).join("")}
            </select>
          </label>
          ${this._dcRange !== "all" ? `
            <label>${t.dcCompareLabel}:
              <select id="dc-baseline">
                ${[30, 90, 180, 365].map((days) => `<option value="${days}" ${Number(this._dcBaselineDays) === days ? "selected" : ""}>${this._esc(t.dcCompareOptions[days])}</option>`).join("")}
              </select>
            </label>
          ` : ""}
          <label>${t.dcFilterLabel}:
            <select id="dc-filter">
              ${["all", "always_on", "night_standby", "trend"].map((fk) => `<option value="${fk}" ${this._dcFilter === fk ? "selected" : ""}>${this._esc(t.dcFilterOptions[fk])} (${filterCounts[fk]})</option>`).join("")}
            </select>
          </label>
          <label>${t.dcViewLabel}:
            <select id="dc-view">
              <option value="devices" ${this._dcView === "devices" ? "selected" : ""}>${this._esc(t.dcViewDevices)}</option>
              <option value="areas" ${this._dcView === "areas" ? "selected" : ""}>${this._esc(t.dcViewAreas)}</option>
            </select>
          </label>
          <label>${t.dcSortLabel}:
            <select id="dc-sort">
              ${["cost", "kwh", "trend", "name"].map((sk) => `<option value="${sk}" ${this._dcSort === sk ? "selected" : ""}>${this._esc(t.dcSortOptions[sk])}</option>`).join("")}
            </select>
          </label>
          ${(!rep || !rep.uses_profile_prices) ? `
            <label>${this._esc(t.dcFlatPriceLabel.replace("{cur}", cur))}:
              <input id="dc-flat-price" type="number" step="0.0001" min="0" value="${this._esc(this._dcFlatPrice)}" style="width:110px"/>
            </label>
          ` : ""}
          <label class="chk"><input id="dc-hide-zero" type="checkbox" ${this._dcHideZero ? "checked" : ""}/> ${t.dcHideZero}</label>
          <button class="btn primary" id="btn-dc-refresh" ${this._busy ? "disabled" : ""}>${this._busy ? t.dcLoading : t.dcRefreshBtn}</button>
          ${rep ? `<button class="btn" id="btn-dc-csv" type="button">${this._esc(t.dcExportCsvBtn)}</button>` : ""}
          <button class="btn" id="btn-open-report-dc" type="button">${this._esc(t.repBtn)}</button>
        </div>

        ${rep && rep.native_fixed_cost_overlap ? `<div class="note-box" style="margin:0 0 12px;border-left:4px solid #ff9800;background:rgba(255,152,0,0.08)">${this._esc(t.dcDupBaseFeeWarn)}</div>` : ""}
        ${rep ? `<div class="muted" style="font-size:12px;margin:-4px 0 12px">${this._esc(
          rep.price_source === "manual" ? t.dcUsingManual
            : rep.price_source === "profile" ? t.dcUsingProfile
            : rep.price_source === "energy_dashboard" ? t.dcUsingEnergyDash
            : rep.price_source === "average" ? t.dcUsingAverage
            : rep.uses_profile_prices ? t.dcUsingProfile
            : t.dcNoPriceHint
        )}</div>` : ""}

        ${(() => {
          const ins = rep?.insights;
          if (!ins) return "";
          const bullets = [];
          if (ins.always_on_count > 0 && ins.always_on_yearly_cost > 0) {
            bullets.push((ins.always_on_count === 1 ? t.dcInsightAlwaysOnOne : t.dcInsightAlwaysOnMany)
              .replace("{n}", String(ins.always_on_count))
              .replace("{v}", fmtMoney(ins.always_on_yearly_cost)));
          }
          if (this._dcView === "areas") {
            const areaAlerts = (Array.isArray(rep?.areas) ? rep.areas : [])
              .filter((a) => a.trend_pct !== null && a.trend_monthly_delta_cost !== null && Number(a.trend_pct) >= 25.0 && Number(a.trend_monthly_delta_cost) >= 1.0)
              .sort((a, b) => Number(b.trend_monthly_delta_cost) - Number(a.trend_monthly_delta_cost))
              .slice(0, 5);
            for (const al of areaAlerts) {
              bullets.push(t.dcInsightTrend
                .replace("{name}", al.area_name || t.dcNoArea)
                .replace("{days}", String(rep?.baseline_days || this._dcBaselineDays || 90))
                .replace("{pct}", Number(al.trend_pct).toLocaleString(lang, { maximumFractionDigits: 0 }))
                .replace("{delta}", fmtMoney(al.trend_monthly_delta_cost)));
            }
          } else {
            for (const al of (ins.trend_alerts || [])) {
              bullets.push(t.dcInsightTrend
                .replace("{name}", this._sensorName(al.statistic_id))
                .replace("{days}", String(rep?.baseline_days || this._dcBaselineDays || 90))
                .replace("{pct}", Number(al.trend_pct).toLocaleString(lang, { maximumFractionDigits: 0 }))
                .replace("{delta}", fmtMoney(al.monthly_delta_cost)));
            }
          }
          if ((ins.night_standby_devices || []).length > 0) {
            const listStr = ins.night_standby_devices
              .map((x) => `${this._sensorName(x.statistic_id)} (~${fmtMoney(x.yearly_cost)}/${lang.startsWith("de") ? "Jahr" : "yr"})`)
              .join(", ");
            bullets.push(t.dcInsightNight.replace("{list}", listStr));
          }
          return `
            <div class="note-box" style="margin:0 0 14px">
              <div style="font-weight:500;margin-bottom:6px">${this._esc(t.dcInsightsTitle)}</div>
              ${bullets.length
                ? `<ul style="margin:0;padding-left:18px;display:flex;flex-direction:column;gap:4px">${bullets.map((b) => `<li>${this._esc(b)}</li>`).join("")}</ul>`
                : `<div class="muted">${this._esc(t.dcInsightNone)}</div>`}
            </div>
          `;
        })()}

        ${!rep ? `<div class="muted">${this._esc(t.dcLoading)}</div>` :
          this._dcView === "areas" ? (() => {
            const rawAreas = Array.isArray(rep.areas) ? rep.areas : [];
            const filteredAreas = this._dcFilter === "always_on"
              ? rawAreas.filter((a) => Number(a.always_on_count || 0) > 0)
              : this._dcFilter === "night_standby"
                ? rawAreas.filter((a) => Number(a.night_standby_count || 0) > 0)
                : this._dcFilter === "trend"
                  ? rawAreas.filter(isTrendAlert)
                  : rawAreas;
            const areaRows = filteredAreas.map((a) => ({ ...a, is_untracked: false }));
            if (this._dcFilter === "all" && (untrackedKwh > 0.005 || untrackedCost > 0.005)) {
              areaRows.push({
                area_key: "__untracked__",
                area_name: t.dcUntrackedRow,
                kwh: untrackedKwh,
                cost: untrackedCost,
                share_pct: totalGridCost > 0 ? (untrackedCost / totalGridCost) * 100 : 0,
                device_count: 0,
                devices: [],
                is_untracked: true,
              });
            }
            if (this._dcSort === "kwh") areaRows.sort((a, b) => Number(b.kwh || 0) - Number(a.kwh || 0));
            else if (this._dcSort === "trend") areaRows.sort((a, b) => {
              const av = a.trend_pct === null || a.trend_pct === undefined ? -999999 : Number(a.trend_pct);
              const bv = b.trend_pct === null || b.trend_pct === undefined ? -999999 : Number(b.trend_pct);
              return (bv - av) || (Number(b.cost || 0) - Number(a.cost || 0));
            });
            else if (this._dcSort === "name") areaRows.sort((a, b) => String(a.area_name || t.dcNoArea).localeCompare(String(b.area_name || t.dcNoArea)));
            else areaRows.sort((a, b) => Number(b.cost || 0) - Number(a.cost || 0));
            const maxAreaCost = areaRows.length ? Math.max(...areaRows.map((a) => Number(a.cost || 0)), 0.01) : 1;
            if (!areaRows.length) return `<div class="preview-box">${this._esc(t.dcEmpty)}</div>`;
            return `
              <div class="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th class="expand-col"></th>
                      <th>${t.dcColArea}</th>
                      <th class="num-col">${t.dcColUsage}</th>
                      <th style="width:220px">${t.dcColCost}</th>
                      <th class="num-col">${t.dcColShare}</th>
                    </tr>
                  </thead>
                  <tbody>
                    ${areaRows.map((a) => {
                      const canExp = !a.is_untracked && Array.isArray(a.devices) && a.devices.length > 0;
                      const exp = canExp && this._dcExpandedAreas.has(a.area_key);
                      const pctBar = Math.max(2, Math.round((Number(a.cost || 0) / maxAreaCost) * 100));
                      const barColor = a.is_untracked ? "#9e9e9e" : "var(--primary-color)";
                      const devLbl = a.device_count === 1 ? t.dcAreaDevicesOne : t.dcAreaDevicesMany.replace("{n}", String(a.device_count));
                      return `
                        <tr class="${a.is_untracked ? "muted" : ""}">
                          <td class="expand-col">
                            ${canExp ? `<button class="expand-btn" data-dc-area-toggle="${this._esc(a.area_key)}" aria-expanded="${exp}" title="Details">${exp ? "▾" : "▸"}</button>` : ""}
                          </td>
                          <td>${a.is_untracked
                            ? `<em>${this._esc(t.dcUntrackedRow)}</em>`
                            : `<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px">
                                <strong>${this._esc(a.area_name || t.dcNoArea)}</strong>
                                <span class="badge muted-b" style="font-size:10px">${this._esc(devLbl)}</span>
                                ${Number(a.always_on_count || 0) > 0 ? `<span class="badge info" style="font-size:10px">${this._esc(t.dcAreaAlwaysOnCount.replace("{n}", String(a.always_on_count)))}</span>` : ""}
                                ${Number(a.night_standby_count || 0) > 0 ? `<span class="badge warn" style="font-size:10px">${this._esc(t.dcAreaStandbyCount.replace("{n}", String(a.night_standby_count)))}</span>` : ""}
                                ${renderTrendBadge(a.trend_pct)}
                                ${a.yearly_est_cost ? `<span class="muted" style="font-size:11px">${this._esc(t.dcYearlyEst.replace("{v}", fmtMoney(a.yearly_est_cost)))}</span>` : ""}
                              </div>`}</td>
                          <td class="mono num-col">${this._esc(fmtKwh(a.kwh))}</td>
                          <td>
                            <div style="display:flex;align-items:center;gap:8px">
                              <span class="mono" style="min-width:78px">${this._esc(fmtMoney(a.cost))}</span>
                              <div style="flex:1;height:8px;background:var(--secondary-background-color);border-radius:4px;overflow:hidden">
                                <div style="width:${pctBar}%;height:100%;background:${barColor};border-radius:4px"></div>
                              </div>
                            </div>
                          </td>
                          <td class="mono num-col">${Number(a.share_pct || 0).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %</td>
                        </tr>
                        ${exp ? `
                          <tr class="details-row">
                            <td colspan="5">
                              <div class="details-box overview-details">
                                <table class="details-table">
                                  <thead>
                                    <tr><th>${t.dcColDevice}</th><th>${t.dcColUsage}</th><th>${t.dcColCost}</th><th>${t.dcColShare}</th></tr>
                                  </thead>
                                  <tbody>
                                    ${a.devices.map((dv) => `
                                      <tr>
                                        <td>
                                          <div style="display:flex;flex-wrap:wrap;align-items:center;gap:5px">
                                            ${this._sensorCell(dv.statistic_id)}
                                            ${dv.pattern === "always_on" ? `<span class="badge info" style="font-size:10px">${this._esc(t.dcPatternAlwaysOn)}</span>` : ""}
                                            ${dv.pattern === "night_standby" ? `<span class="badge warn" style="font-size:10px">${this._esc(t.dcPatternNightStandby)}</span>` : ""}
                                            ${renderTrendBadge(dv.trend_pct)}
                                          </div>
                                        </td>
                                        <td class="mono">${this._esc(fmtKwh(dv.kwh))}</td>
                                        <td class="mono">${this._esc(fmtMoney(dv.cost))}</td>
                                        <td class="mono">${Number(dv.share_pct || 0).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %</td>
                                      </tr>
                                    `).join("")}
                                  </tbody>
                                </table>
                              </div>
                            </td>
                          </tr>
                        ` : ""}
                      `;
                    }).join("")}
                  </tbody>
                </table>
              </div>
            `;
          })() :
          tableRows.length === 0 ? `<div class="preview-box">${this._esc(t.dcEmpty)}</div>` : `
            <div class="muted" style="font-size:12px;margin-bottom:8px">${this._esc(t.dcTableNote)}</div>
            <div class="table-wrap">
              <table>
                <thead>
                  <tr>
                    <th class="expand-col"></th>
                    <th>${t.dcColDevice}</th>
                    <th class="num-col">${t.dcColUsage}</th>
                    <th style="width:220px">${t.dcColCost}</th>
                    <th class="num-col">${t.dcColShare}</th>
                  </tr>
                </thead>
                <tbody>
                  ${tableRows.map((d) => {
                    const canExpand = !d.is_untracked && d.monthly && d.monthly.length > 1;
                    const expanded = canExpand && this._dcExpanded.has(d.statistic_id);
                    const pctBar = Math.max(2, Math.round((Number(d.cost || 0) / maxCost) * 100));
                    const barColor = d.is_untracked ? "#9e9e9e" : "var(--primary-color)";
                    return `
                      <tr class="${d.is_untracked ? "muted" : ""}">
                        <td class="expand-col">
                          ${canExpand ? `<button class="expand-btn" data-dc-toggle="${this._esc(d.statistic_id)}" aria-expanded="${expanded}" title="Details">${expanded ? "▾" : "▸"}</button>` : ""}
                        </td>
                        <td>${d.is_untracked
                          ? `<em>${this._esc(t.dcUntrackedRow)}</em>`
                          : `<div style="display:flex;flex-wrap:wrap;align-items:center;gap:6px">
                              ${this._sensorCell(d.statistic_id)}
                              ${d.pattern === "always_on" ? `<span class="badge info" style="font-size:10px">${this._esc(t.dcPatternAlwaysOn)}</span>` : ""}
                              ${d.pattern === "night_standby" ? `<span class="badge warn" style="font-size:10px">${this._esc(t.dcPatternNightStandby)}</span>` : ""}
                              ${renderTrendBadge(d.trend_pct)}
                              ${d.yearly_est_cost ? `<span class="muted" style="font-size:11px">${this._esc(t.dcYearlyEst.replace("{v}", fmtMoney(d.yearly_est_cost)))}</span>` : ""}
                            </div>`}</td>
                        <td class="mono num-col">${this._esc(fmtKwh(d.kwh))}</td>
                        <td>
                          <div style="display:flex;align-items:center;gap:8px">
                            <span class="mono" style="min-width:78px">${this._esc(fmtMoney(d.cost))}</span>
                            <div style="flex:1;height:8px;background:var(--secondary-background-color);border-radius:4px;overflow:hidden">
                              <div style="width:${pctBar}%;height:100%;background:${barColor};border-radius:4px"></div>
                            </div>
                          </div>
                        </td>
                        <td class="mono num-col">${Number(d.share_pct || 0).toLocaleString(lang, { minimumFractionDigits: 1, maximumFractionDigits: 1 })} %</td>
                      </tr>
                      ${expanded ? `
                        <tr class="details-row">
                          <td colspan="5">
                            <div class="details-box overview-details">
                              <table class="details-table">
                                <thead>
                                  <tr><th>${t.costColMonth}</th><th>${t.dcColUsage}</th><th>${t.dcColCost}</th></tr>
                                </thead>
                                <tbody>
                                  ${(d.monthly || []).map((m) => `
                                    <tr>
                                      <td class="mono">${this._esc(m.month)}</td>
                                      <td class="mono">${this._esc(fmtKwh(m.kwh))}</td>
                                      <td class="mono">${this._esc(fmtMoney(m.cost))}</td>
                                    </tr>
                                  `).join("")}
                                </tbody>
                              </table>
                            </div>
                          </td>
                        </tr>
                      ` : ""}
                    `;
                  }).join("")}
                </tbody>
              </table>
            </div>
          `}
      </div>
    `;
  }

  async _loadBaseFees() {
    try {
      const res = await this._hass.callWS({ type: "energy_dashboard_toolbox/base_fee_list" });
      this._baseFees = res.items || [];
      this._externalBaseFees = res.external_base_fees || [];
      this._baseFeeCurrency = res.currency || "EUR";
    } catch (err) {
      this._showToast(err.message || String(err), true);
    }
    this._render();
  }

  _openFeeForm(existing = null) {
    const today = new Date().toISOString().slice(0, 10);
    if (existing) {
      this._feeForm = {
        id: existing.id,
        name: existing.name,
        energy_type: existing.energy_type,
        gas_unit: existing.gas_unit || "m³",
        booking_mode: existing.booking_mode,
        periods: (existing.periods || []).map((p) => ({
          start: p.start,
          end: p.end || "",
          fee: p.fee,
          billing_cycle: p.billing_cycle || "monthly",
        })),
      };
    } else {
      this._feeForm = {
        id: "",
        name: "",
        energy_type: "electricity",
        gas_unit: "m³",
        booking_mode: "pro_rata",
        periods: [{ start: `${today.slice(0, 7)}-01`, end: "", fee: "", billing_cycle: "monthly" }],
      };
    }
    this._render();
  }

  _syncFeeFormFromDom() {
    if (!this._feeForm) return;
    const sr = this.shadowRoot;
    const nameEl = sr.querySelector("#fee-name");
    if (nameEl) this._feeForm.name = nameEl.value;
    const typeEl = sr.querySelector("#fee-type");
    if (typeEl) this._feeForm.energy_type = typeEl.value;
    const gasUnitEl = sr.querySelector("#fee-gas-unit");
    if (gasUnitEl) this._feeForm.gas_unit = gasUnitEl.value;
    const modeEl = sr.querySelector("#fee-mode");
    if (modeEl) this._feeForm.booking_mode = modeEl.value;
    const rows = sr.querySelectorAll(".fee-period-row");
    if (rows.length) {
      this._feeForm.periods = Array.from(rows).map((row) => ({
        start: row.querySelector(".fp-start").value,
        end: row.querySelector(".fp-end").value,
        fee: row.querySelector(".fp-fee").value,
        billing_cycle: row.querySelector(".fp-cycle").value,
      }));
    }
  }

  async _saveBaseFee() {
    const t = this._t();
    this._syncFeeFormFromDom();
    const f = this._feeForm;
    if (!f) return;
    const hasEmptyFee = f.periods.some((p) => String(p.fee ?? "").trim() === "");
    if (hasEmptyFee) {
      this._showToast(t.feeAmountRequired, true);
      return;
    }
    this._busy = true;
    this._render();
    try {
      const payload = {
        type: "energy_dashboard_toolbox/base_fee_save",
        name: f.name.trim(),
        energy_type: f.energy_type,
        gas_unit: f.energy_type === "gas" ? (f.gas_unit || "m³") : "m³",
        booking_mode: f.booking_mode,
        periods: f.periods.map((p) => ({
          start: p.start,
          end: p.end ? p.end : null,
          fee: Number(String(p.fee).replace(",", ".")),
          billing_cycle: p.billing_cycle,
        })),
      };
      if (f.id) payload.fee_id = f.id;
      const savedId = f.id;
      await this._hass.callWS(payload);
      this._feeForm = null;
      this._showToast(t.feeSaved);
      await this._loadBaseFees();
      await this._loadOverview();
      if (savedId && this._feePreviews[savedId]) {
        const res = await this._hass.callWS({
          type: "energy_dashboard_toolbox/base_fee_backfill",
          fee_id: savedId,
          dry_run: true,
        });
        this._feePreviews[savedId] = res;
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _deleteBaseFee(id, name) {
    const t = this._t();
    if (!window.confirm(t.feeConfirmDelete.replace("{name}", name))) return;
    this._busy = true;
    this._render();
    try {
      await this._hass.callWS({ type: "energy_dashboard_toolbox/base_fee_delete", fee_id: id });
      delete this._feePreviews[id];
      await this._loadBaseFees();
      await this._loadOverview();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _runFeeBackfill(id, dryRun) {
    const t = this._t();
    if (!dryRun) {
      const prev = this._feePreviews[id];
      if (prev && prev.hours_without_fee > 0) {
        this._showToast(t.feeMissingHours.replace("{n}", String(prev.hours_without_fee)), true);
        return;
      }
      const costStr = prev ? `${prev.cost.toFixed(2)} ${prev.unit || this._baseFeeCurrency}` : "—";
      const hrs = prev ? prev.hours : "?";
      if (!window.confirm(t.feeConfirmWrite.replace("{hours}", String(hrs)).replace("{cost}", costStr))) return;
    }
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/base_fee_backfill",
        fee_id: id,
        dry_run: dryRun,
      });
      if (dryRun) {
        this._feePreviews[id] = res;
      } else {
        delete this._feePreviews[id];
        this._showToast(
          t.feeWritten
            .replace("{hours}", String(res.hours))
            .replace("{cost}", `${Number(res.cost).toFixed(2)} ${res.unit || this._baseFeeCurrency}`)
            .replace("{id}", res.backup_id || "")
        );
        await this._loadOverview();
      }
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  _renderBaseFees(t) {
    const formHtml = this._feeForm ? `
      <div class="card" style="margin-bottom:16px">
        <div class="form-grid" style="margin-top:0">
          <label>${t.feeName}<input id="fee-name" type="text" value="${this._esc(this._feeForm.name)}" placeholder="${this._esc(t.feeNamePlaceholder)}"/></label>
          <label>${t.feeType}
            <select id="fee-type">
              <option value="electricity" ${this._feeForm.energy_type === "electricity" ? "selected" : ""}>${t.feeEnergyTypes.electricity}</option>
              <option value="gas" ${this._feeForm.energy_type === "gas" ? "selected" : ""}>${t.feeEnergyTypes.gas}</option>
              <option value="water" ${this._feeForm.energy_type === "water" ? "selected" : ""}>${t.feeEnergyTypes.water}</option>
              <option value="heat" ${this._feeForm.energy_type === "heat" ? "selected" : ""}>${t.feeEnergyTypes.heat}</option>
            </select>
          </label>
          ${this._feeForm.energy_type === "gas" ? `
          <label>${t.feeGasUnit}
            <select id="fee-gas-unit">
              <option value="m³" ${(this._feeForm.gas_unit || "m³") === "m³" ? "selected" : ""}>${t.feeGasUnits["m³"]}</option>
              <option value="kWh" ${this._feeForm.gas_unit === "kWh" ? "selected" : ""}>${t.feeGasUnits["kWh"]}</option>
            </select>
            <span class="muted" style="font-size:11px;font-weight:400">${this._esc(t.feeGasUnitHint)}</span>
          </label>` : ""}
          <label>${t.feeBookingMode}
            <select id="fee-mode">
              <option value="pro_rata" ${this._feeForm.booking_mode === "pro_rata" ? "selected" : ""}>${t.feeBookingModes.pro_rata}</option>
              <option value="lump_sum" ${this._feeForm.booking_mode === "lump_sum" ? "selected" : ""}>${t.feeBookingModes.lump_sum}</option>
            </select>
            <span class="muted" style="font-size:11px;font-weight:400">${this._esc(t.feeBookingHint)}</span>
          </label>
        </div>
        <h4>${t.feePeriods}</h4>
        <div class="muted" style="font-size:12px;margin:-6px 0 10px">${this._esc(t.feeEndHint)}</div>
        <div class="fee-period-header">
          <span>${t.feeStart}</span>
          <span>${t.feeEnd}</span>
          <span>${t.feeAmount} (${this._esc(this._baseFeeCurrency)})</span>
          <span>${t.feeCycle}</span>
          <span></span>
        </div>
        ${this._feeForm.periods.map((p, idx) => `
          <div class="fee-period-row">
            <input class="fp-start" type="date" value="${this._esc(p.start)}" title="${t.feeStart}"/>
            <input class="fp-end" type="date" value="${this._esc(p.end)}" title="${t.feeEnd}"/>
            <input class="fp-fee" type="number" step="0.01" min="0" value="${this._esc(p.fee)}" placeholder="${t.feeAmount} (${this._esc(this._baseFeeCurrency)})"/>
            <select class="fp-cycle">
              <option value="daily" ${p.billing_cycle === "daily" ? "selected" : ""}>${t.feeCycles.daily}</option>
              <option value="monthly" ${p.billing_cycle === "monthly" ? "selected" : ""}>${t.feeCycles.monthly}</option>
              <option value="yearly" ${p.billing_cycle === "yearly" ? "selected" : ""}>${t.feeCycles.yearly}</option>
            </select>
            ${this._feeForm.periods.length > 1 ? `<button type="button" class="btn" data-rm-period="${idx}">✕</button>` : ""}
          </div>
        `).join("")}
        <div class="toolbar" style="margin-top:12px;margin-bottom:0">
          <button type="button" class="btn" id="btn-add-period">+ ${t.feeAddPeriod}</button>
          ${this._costProfiles.length ? `<button type="button" class="btn" id="btn-copy-from-cost">${this._esc(t.feeCopyFromCostBtn)}</button>` : ""}
          <button type="button" class="btn primary" id="btn-save-fee" ${this._busy ? "disabled" : ""}>${t.feeSaveBtn}</button>
          <button type="button" class="btn" id="btn-cancel-fee">${t.feeCancelBtn}</button>
        </div>
      </div>
    ` : "";

    return `
      <div class="note-box">${this._esc(t.feeNativeNote)}</div>
      ${this._externalBaseFees && this._externalBaseFees.length ? `
        <div class="preview-box" style="margin:0 0 16px">${this._esc(t.feeExternalNote.replace("{names}", this._externalBaseFees.map((e) => this._sensorName(e.cost_statistic_id || e.statistic_id)).join(", ")))}</div>
      ` : ""}
      <div class="card" style="margin-bottom:16px">
        <div class="card-header">
          <div>
            <h3>${t.feeTitle}</h3>
            <p class="muted" style="margin:4px 0 0;font-size:13px">${this._esc(t.feeSubtitle)}</p>
          </div>
          ${this._feeForm ? "" : `<button class="btn primary" id="btn-new-fee">${t.feeAddBtn}</button>`}
        </div>
        ${this._baseFees.length === 0 ? `<p class="muted">${t.feeEmpty}</p>` : this._baseFees.map((f) => {
          const prev = this._feePreviews[f.id];
          const cur = f.currency || this._baseFeeCurrency;
          const lang = this._hass?.language || "en";
          const fmtMoney = (val) => `${Number(val).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${prev?.unit || cur}`;
          const activeLabel = f.active_fee !== null && f.active_fee !== undefined
            ? `${Number(f.active_fee).toLocaleString(lang, { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${cur} / ${t.feeCycles[f.active_cycle] || f.active_cycle}`
            : "—";
          let previewText = "";
          if (prev) {
            const startD = new Date(prev.start);
            const endD = new Date(prev.cutoff);
            const rangeStr = `${startD.toLocaleDateString(lang)} – ${endD.toLocaleDateString(lang)}`;
            let durStr = t.feeDurHours.replace("{n}", Number(prev.hours).toLocaleString(lang));
            if (f.booking_mode === "lump_sum") {
              const cycle = f.active_cycle || (f.periods && f.periods[0] && f.periods[0].billing_cycle) || "monthly";
              if (cycle === "daily") {
                const days = Math.max(1, Math.round(prev.hours / 24));
                durStr = days === 1 ? t.feeDurDayOne : t.feeDurDays.replace("{n}", String(days));
              } else if (cycle === "yearly") {
                const years = Math.max(1, endD.getFullYear() - startD.getFullYear() + 1);
                durStr = years === 1 ? t.feeDurYearOne : t.feeDurYears.replace("{n}", String(years));
              } else {
                const months = Math.max(1, (endD.getFullYear() - startD.getFullYear()) * 12 + (endD.getMonth() - startD.getMonth()) + 1);
                durStr = months === 1 ? t.feeDurMonthOne : t.feeDurMonths.replace("{n}", String(months));
              }
            }
            previewText = t.feePreviewRange
              .replace("{range}", rangeStr)
              .replace("{duration}", durStr)
              .replace("{cost}", fmtMoney(prev.cost));
            if (prev.previous_sum_before_cutoff > 0 && Math.abs(prev.adjustment) > 0.005) {
              previewText += t.feePreviewChange.replace("{adj}", fmtMoney(prev.adjustment));
            }
          }
          return `
            <div class="fee-item">
              <div class="card-header">
                <div>
                  <strong>${this._esc(f.name)}</strong>
                  <span class="badge muted-b" style="margin-left:8px">${this._esc(
                    f.energy_type === "gas" && f.gas_unit === "kWh"
                      ? `Gas (kWh)`
                      : (t.feeEnergyTypes[f.energy_type] || f.energy_type)
                  )}</span>
                  <span class="badge ${f.linked ? "ok" : "warn"}" style="margin-left:4px">${f.linked ? t.feeLinked : t.feeNotLinked}</span>
                </div>
                <div class="header-actions">
                  <button class="btn" data-fee-preview="${this._esc(f.id)}" ${this._busy ? "disabled" : ""}>${t.feePreviewBtn}</button>
                  <button class="btn primary" data-fee-write="${this._esc(f.id)}" ${this._busy ? "disabled" : ""}>${t.feeWriteBtn}</button>
                  <button class="btn" data-fee-edit="${this._esc(f.id)}">${t.feeEditBtn}</button>
                  <button class="btn" data-fee-del="${this._esc(f.id)}" data-fee-name="${this._esc(f.name)}" ${this._busy ? "disabled" : ""}>${t.deleteBtn}</button>
                </div>
              </div>
              <div class="muted" style="font-size:13px">
                ${t.feeBookingMode}: <strong>${this._esc(t.feeBookingModes[f.booking_mode] || f.booking_mode)}</strong> ·
                ${t.feeActiveNow}: <strong>${this._esc(activeLabel)}</strong> ·
                ${t.feePeriods}: <strong>${(f.periods || []).length}</strong>
              </div>
              ${f.energy_entity_id || f.cost_entity_id ? `<div class="muted mono" style="font-size:12px;margin-top:4px">${t.feeSensorsLabel}: ${this._esc(f.energy_entity_id || "—")} · ${this._esc(f.cost_entity_id || "—")}</div>` : ""}
              ${!f.linked ? `
                <div class="preview-box warn" style="margin-top:10px">
                  <div>${this._esc(t.feeLinkInstruction)}</div>
                  <div class="header-actions" style="margin-top:8px">
                    <button class="btn" data-open-energy="1">${this._esc(t.openEnergySettingsBtn)}</button>
                  </div>
                </div>
              ` : ""}
              ${prev ? `
                <div class="preview-box ${prev.hours_without_fee > 0 ? "warn" : ""}">
                  ${this._esc(previewText)}
                  ${prev.hours_without_fee > 0 ? `<div style="margin-top:4px"><strong>${this._esc(t.feeMissingHours.replace("{n}", String(prev.hours_without_fee)))}</strong></div>` : ""}
                </div>
              ` : ""}
            </div>
          `;
        }).join("")}
      </div>
      ${formHtml}
    `;
  }

  _renderOverview(t) {
    const health = this._overview?.health || { sources: [], issues: [] };
    const sources = health.sources || [];
    const issues = health.issues || [];
    const scanSummary = this._overview?.last_scan_summary || { anomaly_count: 0, by_statistic: {} };
    const anomalyCount = Number(scanSummary.anomaly_count || 0);
    const byStat = scanSummary.by_statistic || {};
    const unlinkedFees = Array.isArray(this._overview?.unlinked_base_fees)
      ? this._overview.unlinked_base_fees
      : [];
    const overCount = Number(this._overview?.overtracking_summary?.count || 0);
    const dupFees = Array.isArray(this._overview?.duplicate_base_fee_warning)
      ? this._overview.duplicate_base_fee_warning
      : [];
    const driftAlerts = Array.isArray(this._overview?.meter_drift_alerts)
      ? this._overview.meter_drift_alerts
      : [];
    const totalHints = issues.length + anomalyCount + unlinkedFees.length + overCount + dupFees.length + driftAlerts.length;
    const moodColor = totalHints === 0 ? "#4caf50" : totalHints <= 10 ? "#ff9800" : "#db4437";
    const moodMouth = totalHints === 0
      ? `<path d="M8 14s1.5 2 4 2 4-2 4-2" />`
      : totalHints <= 10
        ? `<line x1="8" y1="15" x2="16" y2="15" />`
        : `<path d="M8 16s1.5-2 4-2 4 2 4 2" />`;
    const moodSvg = `<svg class="mood-icon" viewBox="0 0 24 24" fill="none" stroke="${moodColor}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="10" /><circle cx="9" cy="9.5" r="0.8" fill="${moodColor}" stroke="none" /><circle cx="15" cy="9.5" r="0.8" fill="${moodColor}" stroke="none" />${moodMouth}</svg>`;
    const fmtHint = (s) => this._esc(String(s || "").replace(/\s+→$/, "\u00a0→"));
    const hintLinks = [];
    if (anomalyCount > 0) {
      hintLinks.push(
        `<button class="hint-link-btn" data-goto-cleanup="1">${fmtHint(
          anomalyCount === 1
            ? t.hintAnomaliesOne
            : t.hintAnomaliesMany.replace("{n}", String(anomalyCount))
        )}</button>`
      );
    }
    if (unlinkedFees.length > 0) {
      hintLinks.push(
        `<button class="hint-link-btn" data-goto-fees="1">${fmtHint(
          unlinkedFees.length === 1
            ? t.hintFeesOne
            : t.hintFeesMany.replace("{n}", String(unlinkedFees.length))
        )}</button>`
      );
    }
    if (dupFees.length > 0) {
      const dupLabels = dupFees.map((k) => (t.bcTypes && t.bcTypes[k]) || k).join(", ");
      hintLinks.push(
        `<button class="hint-link-btn" data-goto-fees="1">${fmtHint(t.hintDupBaseFee.replace("{types}", dupLabels))}</button>`
      );
    }
    if (driftAlerts.length > 0) {
      hintLinks.push(
        `<button class="hint-link-btn" data-goto-meter-reading="1">${fmtHint(
          driftAlerts.length === 1
            ? t.hintDriftOne
            : t.hintDriftMany.replace("{n}", String(driftAlerts.length))
        )}</button>`
      );
    }
    if (overCount > 0) {
      hintLinks.push(
        `<button class="hint-link-btn" data-goto-ot="1">${fmtHint(
          overCount === 1
            ? t.hintOverOne
            : t.hintOverMany.replace("{n}", String(overCount))
        )}</button>`
      );
    }
    const expiringTariffs = Array.isArray(this._overview?.expiring_tariffs)
      ? this._overview.expiring_tariffs
      : [];
    for (const et of expiringTariffs) {
      const etName = t.bcTypes?.[et.energy_type] || et.energy_type;
      const days = Number(et.days_left);
      const label = days < 0
        ? t.hintContractExpired.replace("{type}", etName).replace("{date}", et.valid_to)
        : days === 0
          ? t.hintContractExpiringToday.replace("{type}", etName)
          : days === 1
            ? t.hintContractExpiringOne.replace("{type}", etName)
            : t.hintContractExpiring.replace("{type}", etName).replace("{d}", String(days));
      hintLinks.push(`<button class="hint-link-btn" data-goto-tariff-sim="1">${fmtHint(label)}</button>`);
    }
    const silentSensors = Array.isArray(this._overview?.silent_sensors)
      ? this._overview.silent_sensors
      : [];
    if (silentSensors.length > 0) {
      hintLinks.push(
        `<a class="hint-link-btn" href="#silent-sensors-box" id="link-silent-sensors" style="text-decoration:none">${fmtHint(
          silentSensors.length === 1
            ? t.silentHintOne
            : t.silentHintMany.replace("{n}", String(silentSensors.length))
        )}</a>`
      );
    }
    const categoryOrder = [
      "grid_from",
      "grid_to",
      "solar",
      "battery",
      "gas",
      "water",
      "heat",
      "device_consumption",
      "device_consumption_gas",
      "device_consumption_water",
      "device_consumption_heat",
    ];
    const grouped = {};
    for (const cat of categoryOrder) grouped[cat] = [];
    for (const s of sources) {
      const cat = categoryOrder.includes(s.category) ? s.category : "grid_from";
      grouped[cat].push(s);
    }

    return `
      <div class="grid">
        <div class="kpi"><div class="kpi-label">${t.kpiSources}</div><div class="kpi-val">${sources.length}</div></div>
        <div class="kpi"><div class="kpi-label">${t.kpiBackups}</div><div class="kpi-val">${this._overview?.backup_count ?? 0}</div></div>
        <div class="kpi">
          <div class="kpi-label">${t.kpiIssues}</div>
          <div class="kpi-val-row">
            <span class="kpi-val" style="color:${moodColor}">${totalHints}</span>
            ${moodSvg}
          </div>
          ${hintLinks.length ? `<div class="hint-links">${hintLinks.join("")}</div>` : ""}
        </div>
        <div class="kpi kpi-clickable" data-tab="device_costs">
          <div class="kpi-label">${t.kpiCostMonth}</div>
          <div class="kpi-val">${this._ovMonthCost ? this._esc(`${Number(this._ovMonthCost.total_cost || 0).toLocaleString(this._hass?.language || "en", { minimumFractionDigits: 2, maximumFractionDigits: 2 })} ${this._ovMonthCost.currency || "EUR"}`) : "—"}</div>
          ${this._ovElecBill ? (() => {
            const bal = Number(this._ovElecBill.balance || 0);
            const fmtB = `${Math.abs(bal).toLocaleString(this._hass?.language || "en", { minimumFractionDigits: 0, maximumFractionDigits: 0 })} ${this._ovElecBill.currency || "EUR"}`;
            const lbl = (bal >= 0 ? t.kpiCostCreditShort : t.kpiCostOwedShort).replace("{v}", fmtB);
            return `<div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin-top:4px"><button class="hint-link-btn" data-goto-bill-check="1" style="font-size:12px;font-weight:500;color:${bal >= 0 ? "#4caf50" : "#db4437"};padding:0">${this._esc(lbl)}</button>${bal < 0 ? `<button class="hint-link-btn" data-goto-tariff-sim="1" style="font-size:12px;padding:0">· ${fmtHint(t.kpiCostCheckTariffsLink)}</button>` : ""}</div>`;
          })() : ""}
          <div class="kpi-link">${fmtHint(t.kpiCostMonthLink)}</div>
        </div>
      </div>
      ${sources.length === 0 ? `
        <div class="card" style="margin-bottom:16px">
          <h3 style="margin:0 0 6px">${this._esc(t.obEmptyTitle)}</h3>
          <p class="muted" style="margin:0 0 12px;font-size:13px;max-width:720px">${this._esc(t.obEmptyText)}</p>
          <button class="btn primary" data-open-energy="1" type="button">${this._esc(t.obStepSourcesBtn)}</button>
        </div>
      ` : (() => {
        const ob = this._overview?.onboarding;
        if (!ob || this._onboardingDismissed) return "";
        const steps = [
          { done: Boolean(ob.has_energy_sources), label: t.obStepSources, action: `<button class="hint-link-btn" data-open-energy="1" type="button">${this._esc(t.obStepSourcesBtn)}</button>` },
          { done: Boolean(ob.has_scan), label: t.obStepScan, action: `<button class="hint-link-btn" data-goto-cleanup="1" type="button">${this._esc(t.obStepScanBtn)}</button>` },
          { done: Boolean(ob.has_base_fee), label: t.obStepBaseFee, action: `<button class="hint-link-btn" data-goto-fees="1" type="button">${this._esc(t.obStepBaseFeeBtn)}</button>` },
          { done: Boolean(ob.has_prepay_or_tariff), label: t.obStepTariff, action: `<span style="display:inline-flex;gap:8px"><button class="hint-link-btn" data-goto-bill-check="1" type="button">${this._esc(t.obStepTariffBtn)}</button><button class="hint-link-btn" data-goto-tariff-sim="1" type="button">${this._esc(t.obStepTariffBtn2)}</button></span>` },
        ];
        const doneCount = steps.filter((s) => s.done).length;
        if (doneCount >= steps.length) return "";
        return `
          <div class="card" style="margin-bottom:16px">
            <div class="card-header" style="margin-bottom:6px">
              <div>
                <h3 style="margin:0">${this._esc(t.obTitle)} <span class="badge muted-b" style="font-size:11px;margin-left:6px">${doneCount} / ${steps.length}</span></h3>
                <p class="muted" style="margin:4px 0 0;font-size:13px">${this._esc(t.obSubtitle)}</p>
              </div>
              <button class="btn" id="btn-ob-dismiss" type="button" style="font-size:12px;padding:5px 10px">${this._esc(t.obDismiss)}</button>
            </div>
            <div style="display:flex;flex-direction:column;gap:8px;margin-top:10px">
              ${steps.map((s) => `
                <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px;padding:6px 10px;border-radius:8px;background:var(--secondary-background-color)">
                  <span style="font-size:13px;${s.done ? "text-decoration:line-through;opacity:0.65" : ""}">${s.done ? "✓" : "○"} ${this._esc(s.label)}</span>
                  ${s.done ? "" : s.action}
                </div>
              `).join("")}
            </div>
          </div>
        `;
      })()}
      ${silentSensors.length > 0 ? `
        <div class="card" id="silent-sensors-box" style="margin-bottom:16px">
          <details open>
            <summary style="cursor:pointer;font-size:14px;font-weight:600;list-style:none;display:flex;align-items:center;justify-content:space-between">
              <span>${this._esc(t.silentTitle)}</span>
              <span class="badge warn" style="font-size:11px">${silentSensors.length}</span>
            </summary>
            <div class="table-wrap" style="margin-top:10px">
              <table>
                <tbody>
                  ${silentSensors.map((ss) => {
                    const isDeUi = (this._hass?.language || "en").startsWith("de");
                    const hTot = Math.max(0, Math.round(Number(ss.hours_stale ?? 0)));
                    let durTxt = isDeUi ? `${hTot} Std.` : `${hTot} h`;
                    if (hTot > 24) {
                      const d = Math.floor(hTot / 24);
                      const remH = hTot % 24;
                      if (isDeUi) {
                        const dTxt = `${d.toLocaleString("de-DE")} ${d === 1 ? "Tag" : "Tagen"}`;
                        durTxt = remH > 0 ? `${dTxt}, ${remH} Std.` : dTxt;
                      } else {
                        const dTxt = `${d.toLocaleString("en-US")} ${d === 1 ? "day" : "days"}`;
                        durTxt = remH > 0 ? `${dTxt}, ${remH} h` : dTxt;
                      }
                    }
                    const reasonTxt = ss.reason === "unavailable" ? t.silentReasonUnavailable
                      : ss.reason === "unknown" ? t.silentReasonUnknown
                      : ss.reason === "price_unavailable" ? t.silentReasonPriceUnavail
                      : ss.reason === "price_zero" ? t.silentReasonPriceZero
                      : t.silentReasonStale.replace("{dur}", durTxt);
                    return `
                      <tr>
                        <td><strong>${this._esc(this._sensorName(ss.statistic_id))}</strong> <span class="muted mono" style="font-size:11px">${this._esc(ss.statistic_id)}</span></td>
                        <td style="text-align:right"><span class="badge warn" style="font-size:11px">${this._esc(reasonTxt)}</span></td>
                      </tr>
                    `;
                  }).join("")}
                </tbody>
              </table>
            </div>
          </details>
        </div>
      ` : ""}
      <div class="card">
        <div class="card-header" style="margin-bottom:8px">
          <h3 style="margin:0">${t.healthTitle}</h3>
          <button class="btn" id="btn-open-report-ov" type="button">${this._esc(t.repBtn)}</button>
        </div>
        <div class="table-wrap">
          <table class="overview-table">
            <thead>
              <tr>
                <th class="expand-col"></th>
                <th>${t.colCategory}</th>
                <th class="num-col">${t.colCount}</th>
                <th class="num-col">${t.colAffected}</th>
                <th class="status-col">${t.colStatus}</th>
              </tr>
            </thead>
            <tbody>
              ${categoryOrder.map((cat) => {
                const items = (grouped[cat] || []).slice().sort((a, b) =>
                  String(a.name || a.statistic_id).localeCompare(String(b.name || b.statistic_id))
                );
                const isExpanded = items.length > 0 && this._expandedCategories.has(cat);
                const showCost = !cat.startsWith("device_consumption");
                const catAnomalies = items.reduce((acc, i) => acc + Number(byStat[i.statistic_id] || 0), 0);
                const affectedCount = items.filter((i) => Number(byStat[i.statistic_id] || 0) > 0).length;
                const hasWarn = items.some((i) => i.status === "warning") || catAnomalies > 0;
                const hasInfo = items.some((i) => i.status === "info");
                const badgeClass = items.length === 0 ? "muted-b" : hasWarn ? "warn" : hasInfo ? "info" : "ok";
                const badgeText = items.length === 0 ? t.notConfigured
                  : catAnomalies === 1 ? t.issuesCountOne
                  : catAnomalies > 1 ? t.issuesCountMany.replace("{n}", String(catAnomalies))
                  : hasWarn ? t.statusWarning
                  : hasInfo ? t.statusInfo
                  : t.statusOk;
                return `
                <tr class="${items.length === 0 ? "row-empty" : ""}">
                  <td class="expand-col">
                    ${items.length > 0 ? `<button class="expand-btn" data-toggle-cat="${this._esc(cat)}" aria-expanded="${isExpanded}" title="Details">${isExpanded ? "▾" : "▸"}</button>` : ""}
                  </td>
                  <td>${this._esc(t.categories[cat] || cat)}</td>
                  <td class="mono num-col">${items.length}</td>
                  <td class="mono num-col" style="${affectedCount > 0 ? "color:#ff9800;font-weight:600" : ""}">${items.length === 0 ? "—" : affectedCount}</td>
                  <td class="status-col">${catAnomalies > 0
                    ? `<button class="badge-btn warn" data-goto-cleanup="1">${this._esc(badgeText)}</button>`
                    : `<span class="badge ${badgeClass}">${this._esc(badgeText)}</span>`}</td>
                </tr>
                ${isExpanded ? `
                <tr class="details-row">
                  <td colspan="5">
                    <div class="details-box overview-details">
                      <table class="details-table overview-subtable">
                        <thead>
                          <tr>
                            <th>${t.colStatistic}</th>
                            <th class="unit-col">${t.colUnit}</th>
                            ${showCost ? `<th class="cost-col">${t.colCost}</th>` : ""}
                            <th class="status-col">${t.colStatus}</th>
                          </tr>
                        </thead>
                        <tbody>
                          ${items.map((s) => {
                            const sCount = Number(byStat[s.statistic_id] || 0);
                            const sLabel = sCount === 1 ? t.issuesCountOne
                              : sCount > 1 ? t.issuesCountMany.replace("{n}", String(sCount))
                              : s.status === "ok" ? t.statusOk
                              : s.status === "warning" ? t.statusWarning
                              : t.statusInfo;
                            return `
                            <tr>
                              <td>${this._sensorCell(s.statistic_id)}</td>
                              <td class="unit-col">${this._esc(s.unit || "—")}</td>
                              ${showCost ? `<td class="cost-col">${s.supports_cost === false ? `<span class="muted">—</span>` : s.has_cost_tracking ? `<span class="badge ok">${t.yes}</span>` : `<span class="badge warn">${t.no}</span>`}</td>` : ""}
                              <td class="status-col">${sCount > 0
                                ? `<button class="badge-btn warn" data-goto-cleanup="1">${this._esc(sLabel)}</button>`
                                : `<span class="badge ${s.status === "ok" ? "ok" : "warn"}">${this._esc(sLabel)}</span>`}</td>
                            </tr>`;
                          }).join("")}
                        </tbody>
                      </table>
                    </div>
                  </td>
                </tr>` : ""}`;
              }).join("")}
              ${(() => {
                const otSummary = this._overview?.overtracking_summary || { scanned_at: null, count: 0, affected_sensors: 0 };
                const otCount = Number(otSummary.count || 0);
                const otScanned = Boolean(otSummary.scanned_at);
                const otExpanded = otCount > 0 && this._otExpandedInOverview;
                const otItems = (this._otScan && Array.isArray(this._otScan.items)) ? this._otScan.items : null;
                const otAffected = otItems !== null
                  ? new Set(otItems.map((it) => it.top_device_id).filter(Boolean)).size
                  : Number(otSummary.affected_sensors || 0);
                const otBadgeClass = !otScanned ? "muted-b" : otCount > 0 ? "warn" : "ok";
                const otBadgeText = !otScanned ? t.otNotScanned
                  : otCount === 1 ? t.issuesCountOne
                  : otCount > 1 ? t.issuesCountMany.replace("{n}", String(otCount))
                  : t.statusOk;
                const fmtKwh = (v) => `${Number(v).toLocaleString(this._hass?.language || "en", { minimumFractionDigits: 3, maximumFractionDigits: 3 })} kWh`;
                return `
                <tr class="${!otScanned ? "row-empty" : ""}">
                  <td class="expand-col">
                    ${otCount > 0 ? `<button class="expand-btn" id="btn-toggle-ot-overview" aria-expanded="${otExpanded}" title="Details">${otExpanded ? "▾" : "▸"}</button>` : ""}
                  </td>
                  <td>${this._esc(t.otOverviewRow)}</td>
                  <td class="mono num-col">—</td>
                  <td class="mono num-col" style="${otAffected > 0 ? "color:#ff9800;font-weight:600" : ""}">${!otScanned ? "—" : otAffected}</td>
                  <td class="status-col">${otCount > 0
                    ? `<button class="badge-btn warn" data-goto-ot="1">${this._esc(otBadgeText)}</button>`
                    : `<span class="badge ${otBadgeClass}">${this._esc(otBadgeText)}</span>`}</td>
                </tr>
                ${otExpanded ? `
                <tr class="details-row">
                  <td colspan="5">
                    <div class="details-box overview-details">
                      ${otItems === null ? `<div class="muted">${t.loadingDetails}</div>` : `
                        <table class="details-table">
                          <thead>
                            <tr>
                              <th>${t.colTime}</th>
                              <th>${t.otColGrid}</th>
                              <th>${t.otColDevices}</th>
                              <th>${t.otColOver}</th>
                              <th>${t.otColTopDev}</th>
                              <th>${t.otColHint}</th>
                            </tr>
                          </thead>
                          <tbody>
                            ${otItems.map((it) => `
                              <tr>
                                <td class="mono">${this._esc(this._fmtTs(it.start_ts))}</td>
                                <td class="mono">${this._esc(fmtKwh(it.grid_kwh))}</td>
                                <td class="mono">${this._esc(fmtKwh(it.devices_kwh))}</td>
                                <td class="mono" style="color:#db4437">-${this._esc(fmtKwh(it.over_kwh))}</td>
                                <td>${it.top_device_id ? `${this._sensorCell(it.top_device_id)} <span class="muted">(${this._esc(fmtKwh(it.top_device_kwh))})</span>` : "—"}</td>
                                <td><span class="badge ${it.likely_timing_shift ? "info" : "warn"}">${this._esc(it.likely_timing_shift ? t.otShiftLikely : t.otCheckDouble)}</span></td>
                              </tr>
                            `).join("")}
                          </tbody>
                        </table>
                      `}
                    </div>
                  </td>
                </tr>` : ""}`;
              })()}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  _renderSpikeCleaner(t) {
    const lang = this._hass?.language || "en";
    const fmtVal = (v, unit) => {
      const n = Number(v);
      const numStr = Number.isFinite(n)
        ? n.toLocaleString(lang, { maximumFractionDigits: 4 })
        : String(v ?? "");
      return `${numStr}${unit ? " " + unit : ""}`;
    };
    const opts = this._overview?.options || {};
    const activeChecks = [];
    if (opts.detect_negative_jumps !== false) activeChecks.push(t.anomalyTypes.negative_jump);
    if (opts.detect_zero_drops !== false) activeChecks.push(t.anomalyTypes.zero_drop);
    if (opts.outlier_enabled !== false) {
      const minDelta = opts.outlier_min_abs_delta ?? 1.0;
      const minStr = Number(minDelta).toLocaleString(this._hass?.language || "en");
      activeChecks.push(`${t.anomalyTypes.outlier} (${t.scanScopeFrom} ${minStr}/h)`);
    }
    const exclCount = Array.isArray(opts.excluded_statistics) ? opts.excluded_statistics.length : 0;
    const scopeLine = activeChecks.length
      ? `${t.scanScopeLabel}: ${activeChecks.join(" · ")}${exclCount > 0 ? ` · ${t.scanScopeExcluded.replace("{n}", String(exclCount))}` : ""}`
      : t.scanScopeNone;

    if (!this._scanResult) {
      return `
        <div class="card">
          <h3>${t.scanTitle}</h3>
          <p class="muted" style="margin:0 0 6px;max-width:720px">${this._esc(t.scanSubtitle)}</p>
          <p class="muted" style="margin:0 0 6px;font-size:13px;max-width:720px">${this._esc(scopeLine)}</p>
          <p class="muted" style="margin:0 0 14px;max-width:720px">${this._esc(t.scanIntro)}</p>
          <button class="btn primary" id="btn-scan" ${this._busy ? "disabled" : ""}>${this._busy ? t.scanning : t.scanBtn}</button>
        </div>
      `;
    }
    const plan = this._scanResult.plan || [];
    const typeCounts = {};
    for (const p of plan) {
      const tp = p.anomaly_type || "unknown";
      typeCounts[tp] = (typeCounts[tp] || 0) + 1;
    }
    if (this._scanTypeFilter !== "all" && !typeCounts[this._scanTypeFilter]) {
      this._scanTypeFilter = "all";
    }
    const visiblePlan = this._scanTypeFilter === "all"
      ? plan
      : plan.filter((p) => (p.anomaly_type || "unknown") === this._scanTypeFilter);
    const visibleSelectedCount = visiblePlan.filter((p) => this._selected.has(`${p.statistic_id}|${p.start_ts}`)).length;
    const staleDays = Number(this._overview?.options?.stale_scan_days ?? 7);
    const scannedAtMs = this._scanResult.scanned_at
      ? new Date(this._scanResult.scanned_at).getTime()
      : null;
    const isScanStale = staleDays > 0 && scannedAtMs !== null && !Number.isNaN(scannedAtMs) && (Date.now() - scannedAtMs) > staleDays * 86400000;
    const scannedAt = scannedAtMs !== null && !Number.isNaN(scannedAtMs)
      ? new Date(scannedAtMs).toLocaleString(this._hass?.language || "en")
      : null;
    return `
      <div class="card">
        <h3 style="margin-bottom:4px">${t.scanTitle}</h3>
        <p class="muted" style="margin:0 0 4px;font-size:13px">${this._esc(t.scanSubtitle)}</p>
        <p class="muted" style="margin:0 0 4px;font-size:13px">${this._esc(scopeLine)}</p>
        <p class="muted" style="margin:0 0 14px">
          ${scannedAt ? `${t.lastScanned}: <strong>${this._esc(scannedAt)}</strong>${isScanStale ? ` <span style="color:#ff9800">${this._esc(t.scanStaleHint.replace("{days}", String(staleDays)))}</span>` : ""} · ` : ""}${this._scanResult.anomaly_count} ${t.foundAnomalies} ${this._scanResult.scanned_statistics} ${t.statsUnit}.
        </p>
        ${plan.length === 0 ? `
          <div class="preview-box" style="margin-bottom:12px">${this._esc(t.allClean)}</div>
          <button class="btn primary" id="btn-scan" ${this._busy ? "disabled" : ""}>${this._busy ? t.scanning : t.rescanBtn}</button>
        ` : `
          <div class="toolbar">
            <button class="btn" id="btn-scan" ${this._busy ? "disabled" : ""}>${this._busy ? t.scanning : t.rescanBtn}</button>
            <label>${t.typeFilterLabel}:
              <select id="type-filter-select">
                <option value="all" ${this._scanTypeFilter === "all" ? "selected" : ""}>${this._esc(t.typeFilterAll)} (${plan.length})</option>
                ${Object.keys(typeCounts).sort().map((tp) => `
                  <option value="${this._esc(tp)}" ${this._scanTypeFilter === tp ? "selected" : ""}>${this._esc(t.anomalyTypes[tp] || tp)} (${typeCounts[tp]})</option>
                `).join("")}
              </select>
            </label>
            <label>${t.strategyLabel}:
              <select id="strategy-select">
                <option value="remove_spike" ${this._strategy === "remove_spike" ? "selected" : ""}>${t.strategies.remove_spike}</option>
                <option value="interpolate" ${this._strategy === "interpolate" ? "selected" : ""}>${t.strategies.interpolate}</option>
                <option value="accept_reset" ${this._strategy === "accept_reset" ? "selected" : ""}>${t.strategies.accept_reset}</option>
              </select>
            </label>
            <label class="chk"><input type="checkbox" id="chk-state" ${this._updateState ? "checked" : ""}/> ${t.updateStateLabel}</label>
          </div>
          <div class="toolbar" style="margin-top:-4px">
            <button class="btn" id="btn-ignore" ${this._busy || !this._selected.size ? "disabled" : ""}>${t.ignoreSelected} (${this._selected.size})</button>
            <button class="btn danger" id="btn-fix" ${this._busy || !this._selected.size ? "disabled" : ""}>${t.applySelected} (${this._selected.size})</button>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th><input type="checkbox" id="chk-all" ${visiblePlan.length > 0 && visibleSelectedCount === visiblePlan.length ? "checked" : ""} title="${t.selectAllTitle}"/></th>
                  <th>${t.colTime}</th><th>${t.colStatistic}</th><th>${t.colModule}</th><th>${t.colDelta}</th><th>${t.colAdjustment}</th>
                </tr>
              </thead>
              <tbody>
                ${visiblePlan.map((p) => {
                  const key = `${p.statistic_id}|${p.start_ts}`;
                  const checked = this._selected.has(key) ? "checked" : "";
                  return `
                    <tr>
                      <td><input type="checkbox" class="row-chk" data-key="${this._esc(key)}" ${checked}/></td>
                      <td class="mono">${this._esc(this._fmtTs(p.start_ts, p.local_time || p.utc_time))}</td>
                      <td>${this._sensorCell(p.statistic_id)}</td>
                      <td><span class="badge warn">${this._esc(t.anomalyTypes[p.anomaly_type] || p.anomaly_type)}</span></td>
                      <td class="mono">${this._esc(fmtVal(p.delta_sum, p.unit_of_measurement || ""))}</td>
                      <td class="mono">${this._esc(fmtVal(p.adjustment, p.unit_of_measurement || ""))}</td>
                    </tr>`;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}
      </div>
      ${this._ignored.length > 0 ? `
        <div class="card" style="margin-top:16px">
          <div class="card-header" style="margin-bottom:${this._showIgnored ? "10px" : "0"}">
            <button class="expand-btn" id="btn-toggle-ignored" aria-expanded="${this._showIgnored}" style="font-size:14px;font-weight:500;color:var(--primary-text-color);padding:0">
              ${this._showIgnored ? "▾" : "▸"} ${t.ignoredTitle} (${this._ignored.length})
            </button>
          </div>
          ${this._showIgnored ? `
            <div class="toolbar" style="margin-bottom:10px">
              <button class="btn" id="btn-unignore-selected" ${this._busy || !this._selectedIgnored.size ? "disabled" : ""}>${t.unignoreSelected} (${this._selectedIgnored.size})</button>
            </div>
            <div class="details-box overview-details" style="margin:0">
              <table class="details-table">
                <thead>
                  <tr>
                    <th style="width:32px"><input type="checkbox" id="chk-all-ignored" ${this._ignored.length > 0 && this._selectedIgnored.size === this._ignored.length ? "checked" : ""} title="${t.selectAllTitle}"/></th>
                    <th>${t.colTime}</th><th>${t.colStatistic}</th><th>${t.colModule}</th><th>${t.colDelta}</th>
                  </tr>
                </thead>
                <tbody>
                  ${this._ignored.map((ig) => {
                    const key = `${ig.statistic_id}|${ig.start_ts}`;
                    const checked = this._selectedIgnored.has(key) ? "checked" : "";
                    return `
                    <tr>
                      <td><input type="checkbox" class="ig-chk" data-key="${this._esc(key)}" ${checked}/></td>
                      <td class="mono">${this._esc(this._fmtTs(ig.start_ts, ig.local_time || ""))}</td>
                      <td>${this._sensorCell(ig.statistic_id)}</td>
                      <td><span class="badge muted-b">${this._esc(t.anomalyTypes[ig.anomaly_type] || ig.anomaly_type || "—")}</span></td>
                      <td class="mono">${ig.delta_sum !== null && ig.delta_sum !== undefined ? this._esc(fmtVal(ig.delta_sum, ig.unit_of_measurement || "")) : "—"}</td>
                    </tr>`;
                  }).join("")}
                </tbody>
              </table>
            </div>
          ` : ""}
        </div>
      ` : ""}
    `;
  }

  _renderBackups(t) {
    const fmtDate = (iso) => {
      try {
        return new Date(iso).toLocaleString(this._hass?.language || "en");
      } catch {
        return iso;
      }
    };
    return `
      <div class="card">
        <div class="card-header">
          <h3>${t.backupsTitle}</h3>
          <div class="header-actions">
            <button class="btn" id="btn-open-ha-backups">${t.openHaBackupsBtn}</button>
            <button class="btn primary" id="btn-create-backup" ${this._busy ? "disabled" : ""}>${this._busy ? t.creatingBackup : t.createBackupBtn}</button>
          </div>
        </div>
        <p class="muted" style="margin-top:0">${t.backupsNote}</p>
        ${this._backups.length === 0 ? `<p class="muted">${t.noBackups}</p>` : `
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th class="expand-col"></th><th>${t.colCreated}</th><th>ID</th><th>${t.colModule}</th><th>${t.colStrategy}</th><th>${t.colEntries}</th><th>${t.colStatus}</th><th></th></tr>
              </thead>
              <tbody>
                ${this._backups.map((b) => {
                  const isManual = b.strategy === "manual_snapshot" || b.module === "manual";
                  const isExpanded = this._expandedBackups.has(b.backup_id);
                  const details = this._backupDetails[b.backup_id];
                  const fmtNum = (v, unit) => v === null || v === undefined ? "—" : `${Number(v).toLocaleString(this._hass?.language || "en", { maximumFractionDigits: 4 })}${unit ? " " + unit : ""}`;
                  return `
                  <tr>
                    <td class="expand-col">
                      <button class="expand-btn" data-toggle="${this._esc(b.backup_id)}" aria-expanded="${isExpanded}" title="Details">${isExpanded ? "▾" : "▸"}</button>
                    </td>
                    <td>${this._esc(fmtDate(b.created_at))}</td>
                    <td class="mono">${this._esc(b.backup_id)}</td>
                    <td>${this._esc(t.modules[b.module] || b.module || t.modules.spike_cleaner)}</td>
                    <td>${this._esc(t.actions[b.strategy] || b.strategy)}</td>
                    <td>${b.entry_count}</td>
                    <td><span class="badge ${b.reverted_at ? "muted-b" : isManual ? "info" : "ok"}">${b.reverted_at ? t.reverted : isManual ? t.snapshotBadge : t.active}</span></td>
                    <td class="actions-cell">
                      ${(!isManual && !b.reverted_at) ? `<button class="btn" data-undo="${this._esc(b.backup_id)}" ${this._busy ? "disabled" : ""}>${t.undoBtn}</button>` : ""}
                      <button class="btn" data-delete="${this._esc(b.backup_id)}" ${this._busy ? "disabled" : ""}>${t.deleteBtn}</button>
                    </td>
                  </tr>
                  ${isExpanded ? `
                  <tr class="details-row">
                    <td colspan="8">
                      ${details === undefined ? `<div class="details-box overview-details muted">${t.loadingDetails}</div>`
                        : details.length === 0 ? `<div class="details-box overview-details muted">${t.noDetails}</div>`
                        : `<div class="details-box overview-details">
                            <table class="details-table overview-subtable">
                              <thead>
                                <tr><th>${t.colStatistic}</th><th style="width:180px">${t.colTime}</th><th style="width:150px">${t.colState}</th><th style="width:150px">${t.colSum}</th>${isManual ? "" : `<th style="width:140px">${t.colAdjustment}</th>`}</tr>
                              </thead>
                              <tbody>
                                ${details.map((d) => {
                                  const stateStr = (!isManual && d.new_state !== null && d.new_state !== d.old_state)
                                    ? `${fmtNum(d.old_state, d.unit_of_measurement)} → ${fmtNum(d.new_state, d.unit_of_measurement)}`
                                    : fmtNum(d.old_state, d.unit_of_measurement);
                                  const timeStr = d.start_ts
                                    ? new Date(Number(d.start_ts) * 1000).toLocaleString(this._hass?.language || "en", { year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" })
                                    : (d.local_time || "");
                                  return `
                                  <tr>
                                    <td>${this._sensorCell(d.statistic_id)}</td>
                                    <td class="mono">${this._esc(this._fmtTs(d.start_ts, d.local_time || ""))}</td>
                                    <td class="mono">${this._esc(stateStr)}</td>
                                    <td class="mono">${this._esc(fmtNum(d.old_sum, d.unit_of_measurement))}</td>
                                    ${isManual ? "" : `<td class="mono">${this._esc(fmtNum(d.applied_adjustment, d.unit_of_measurement))}</td>`}
                                  </tr>`;
                                }).join("")}
                              </tbody>
                            </table>
                          </div>`}
                    </td>
                  </tr>` : ""}`;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}
      </div>
      <div class="card" style="margin-top:16px">
        <div class="card-header">
          <h3>${t.haBackupsTitle}</h3>
          <span class="badge muted-b">${this._haBackups.length}</span>
        </div>
        ${this._haBackups.length === 0 ? `<p class="muted">${t.haBackupsEmpty}</p>` : `
          <div class="table-wrap">
            <table>
              <thead>
                <tr><th>${t.colCreated}</th><th>${t.colName}</th><th>${t.colSource}</th><th>${t.colSize}</th></tr>
              </thead>
              <tbody>
                ${this._haBackups.map((hb) => {
                  const name = String(hb.name || hb.backup_id || "Backup");
                  const isToolbox = /energy\s*(dashboard\s*)?toolbox/i.test(name);
                  const agentSizes = hb.agents && typeof hb.agents === "object"
                    ? Object.values(hb.agents).map((a) => a && a.size).filter((v) => typeof v === "number" && v > 0)
                    : [];
                  const rawSize = (typeof hb.size === "number" && hb.size > 0) ? hb.size
                    : (typeof hb.size_bytes === "number" && hb.size_bytes > 0) ? hb.size_bytes
                    : (agentSizes.length ? agentSizes[0] : null);
                  const sizeLabel = rawSize === null ? "—"
                    : rawSize >= 1073741824 ? `${(rawSize / 1073741824).toFixed(2)} GB`
                    : rawSize >= 1048576 ? `${(rawSize / 1048576).toFixed(1)} MB`
                    : rawSize >= 1024 ? `${Math.round(rawSize / 1024)} KB`
                    : `${rawSize} B`;
                  return `
                  <tr>
                    <td>${this._esc(hb.date ? fmtDate(hb.date) : "—")}</td>
                    <td>${this._esc(name)}</td>
                    <td><span class="badge ${isToolbox ? "info" : "muted-b"}">${isToolbox ? t.srcToolbox : t.srcHa}</span></td>
                    <td class="mono">${this._esc(sizeLabel)}</td>
                  </tr>`;
                }).join("")}
              </tbody>
            </table>
          </div>
        `}
      </div>
    `;
  }

  _renderOrphanedStats(t) {
    const lang = this._hass?.language || "en";
    const fmtInt = (v) => Number(v || 0).toLocaleString(lang);
    const fmtDate = (ts) => {
      if (ts === null || ts === undefined) return "—";
      try {
        return new Date(Number(ts) * 1000).toLocaleDateString(lang, { year: "numeric", month: "2-digit", day: "2-digit" });
      } catch {
        return "—";
      }
    };
    const scan = this._orphScan;
    const items = Array.isArray(scan?.items) ? scan.items : [];
    const selCount = this._orphSelected.size;
    return `
      ${scan ? `
        <div class="grid" style="margin-bottom:16px">
          <div class="kpi"><div class="kpi-label">${this._esc(t.orphKpiCount)}</div><div class="kpi-val">${this._esc(fmtInt(scan.total_count))}</div></div>
          <div class="kpi"><div class="kpi-label">${this._esc(t.orphKpiLtRows)}</div><div class="kpi-val">${this._esc(fmtInt(scan.total_lt_rows))}</div></div>
          <div class="kpi"><div class="kpi-label">${this._esc(t.orphKpiStRows)}</div><div class="kpi-val">${this._esc(fmtInt(scan.total_st_rows))}</div></div>
          <div class="kpi"><div class="kpi-label">${this._esc(t.orphKpiProtected)}</div><div class="kpi-val">${this._esc(fmtInt(scan.protected_count))}</div></div>
        </div>
      ` : ""}
      <div class="card">
        <h3 style="margin-bottom:4px">${this._esc(t.orphTitle)}</h3>
        <p class="muted" style="margin:0 0 10px;font-size:13px;max-width:780px">${this._esc(t.orphSub)}</p>
        <div class="preview-box warn" style="margin-bottom:12px">${this._esc(t.orphWarn)}</div>
        <div class="toolbar">
          <button class="btn primary" id="btn-orph-scan" type="button" ${this._busy ? "disabled" : ""}>${this._esc(t.orphScanBtn)}</button>
          <label class="chk" style="margin:0 6px"><input id="chk-orph-ext" type="checkbox" ${this._orphIncludeExt ? "checked" : ""}/> ${this._esc(t.orphIncludeExt)}</label>
          ${items.length ? `
            <button class="btn" id="btn-orph-all" type="button">${this._esc(t.orphSelectAll)}</button>
            <button class="btn" id="btn-orph-none" type="button">${this._esc(t.orphSelectNone)}</button>
          ` : ""}
        </div>
        ${!scan ? `<div class="muted" style="font-size:13px">${this._esc(t.orphNoneYet)}</div>` :
          !items.length ? `<div class="note-box">${this._esc(t.orphEmpty)}</div>` : `
            <div class="table-wrap" style="margin-bottom:12px">
              <table>
                <thead>
                  <tr>
                    <th style="width:32px"></th>
                    <th>${this._esc(t.orphColId)}</th>
                    <th>${this._esc(t.orphColSource)}</th>
                    <th>${this._esc(t.orphColUnit)}</th>
                    <th class="num-col">${this._esc(t.orphColLt)}</th>
                    <th class="num-col">${this._esc(t.orphColSt)}</th>
                    <th>${this._esc(t.orphColRange)}</th>
                  </tr>
                </thead>
                <tbody>
                  ${items.map((it) => {
                    const sid = String(it.statistic_id);
                    const checked = this._orphSelected.has(sid);
                    const badge = it.orphan_kind === "orphaned_external" ? "warn" : "muted-b";
                    return `
                      <tr>
                        <td><input type="checkbox" data-orph-id="${this._esc(sid)}" ${checked ? "checked" : ""}/></td>
                        <td class="mono" style="font-size:12px">${this._esc(sid)}</td>
                        <td><span class="badge ${badge}">${this._esc(it.source || "—")}</span></td>
                        <td>${this._esc(it.unit_of_measurement || "—")}</td>
                        <td class="mono num-col">${this._esc(fmtInt(it.lt_rows))}</td>
                        <td class="mono num-col">${this._esc(fmtInt(it.st_rows))}</td>
                        <td class="mono" style="font-size:12px">${this._esc(fmtDate(it.oldest_ts))} – ${this._esc(fmtDate(it.newest_ts))}</td>
                      </tr>
                    `;
                  }).join("")}
                </tbody>
              </table>
            </div>
            <label class="chk block" style="margin-bottom:10px"><input id="chk-orph-ack" type="checkbox" ${this._orphAck ? "checked" : ""}/> ${this._esc(t.orphAck)}</label>
            <button class="btn danger" id="btn-orph-del" type="button" ${this._busy || selCount === 0 || !this._orphAck ? "disabled" : ""}>${this._esc(t.orphDeleteBtn.replace("{n}", String(selCount)))}</button>
          `}
      </div>
    `;
  }

  async _scanOrphanedStats() {
    this._busy = true;
    this._orphAck = false;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/orphaned_stats_scan",
        include_external: Boolean(this._orphIncludeExt),
      });
      this._orphScan = res;
      this._orphSelected = new Set();
    } catch (err) {
      this._showToast(err.message || String(err), true);
    } finally {
      this._busy = false;
      this._render();
    }
  }

  async _deleteOrphanedStats() {
    const t = this._t();
    const ids = Array.from(this._orphSelected);
    if (!ids.length || !this._orphAck) return;
    if (!window.confirm(t.orphConfirm.replace("{n}", String(ids.length)))) return;
    this._busy = true;
    this._render();
    try {
      const res = await this._hass.callWS({
        type: "energy_dashboard_toolbox/orphaned_stats_delete",
        statistic_ids: ids,
        confirm: true,
        allow_external: Boolean(this._orphIncludeExt),
      });
      const delCount = Array.isArray(res?.deleted) ? res.deleted.length : 0;
      const skipCount = Array.isArray(res?.skipped_protected) ? res.skipped_protected.length : 0;
      this._showToast(
        t.orphDeletedToast.replace("{n}", String(delCount)).replace("{p}", String(skipCount))
      );
      this._orphAck = false;
      this._orphSelected = new Set();
      await this._scanOrphanedStats();
    } catch (err) {
      this._showToast(err.message || String(err), true);
      this._busy = false;
      this._render();
    }
  }

  _renderSettings(t) {
    const opts = this._overview?.options || {
      lookback_days: 0,
      stale_scan_days: 7,
      detect_negative_jumps: true,
      detect_zero_drops: true,
      outlier_enabled: true,
      outlier_min_abs_delta: 1.0,
      excluded_statistics: [],
      overtracking_min_kwh: 0,
      startup_reminder_enabled: true,
      mood_red_threshold: 11,
      backup_retention_count: 25,
      backup_retention_days: 90,
      show_sensor_ids: false,
    };
    const excluded = new Set(opts.excluded_statistics || []);
    const allSources = (this._overview?.health?.sources || [])
      .slice()
      .sort((a, b) => this._sensorName(a.statistic_id).localeCompare(this._sensorName(b.statistic_id)));
    const bBytes = Number(this._overview?.backup_storage_bytes || 0);
    const bSizeLabel = bBytes >= 1048576
      ? `${(bBytes / 1048576).toFixed(2)} MB`
      : bBytes >= 1024
        ? `${(bBytes / 1024).toFixed(1)} KB`
        : `${bBytes} B`;

    return `
      <form id="settings-form">
        <div class="card" style="margin-bottom:16px">
          <h3>${t.setSecCleanup}</h3>
          <div class="form-grid">
            <label>${t.lookbackDays}<input id="opt-lookback" type="number" min="0" max="3650" value="${opts.lookback_days}"/></label>
            <label>${t.setStaleDays}<input id="opt-stale" type="number" min="0" max="365" value="${opts.stale_scan_days}"/></label>
            <label>${t.setStaleSensorHours}<input id="opt-stale-sensor" type="number" min="0" max="720" value="${opts.stale_sensor_hours ?? 48}"/></label>
            <label>${t.setOutlierMin}<input id="opt-out-min" type="number" step="0.1" min="0" max="10000" value="${opts.outlier_min_abs_delta}"/></label>
          </div>
          <label class="chk block"><input id="opt-det-neg" type="checkbox" ${opts.detect_negative_jumps ? "checked" : ""}/> ${t.setDetectNeg}</label>
          <label class="chk block"><input id="opt-det-zero" type="checkbox" ${opts.detect_zero_drops ? "checked" : ""}/> ${t.setDetectZero}</label>
          <label class="chk block"><input id="opt-det-out" type="checkbox" ${opts.outlier_enabled ? "checked" : ""}/> ${t.setDetectOutlier}</label>
          ${allSources.length ? `
            <details style="margin-top:12px">
              <summary style="cursor:pointer;font-size:13px;font-weight:500;display:flex;align-items:center;justify-content:space-between;padding:8px 12px;border:1px solid var(--divider-color);border-radius:8px;background:var(--secondary-background-color);list-style:none">
                <span>▸ ${this._esc(t.setExcluded)}</span>
                <span class="badge ${excluded.size > 0 ? "warn" : "muted-b"}">${this._esc(excluded.size > 0 ? t.setExcludedCount.replace("{n}", String(excluded.size)) : t.setExcludedNone)}</span>
              </summary>
              <div class="details-box overview-details" style="margin:8px 0 0;max-height:240px">
                ${allSources.map((s) => `
                  <label class="chk block"><input type="checkbox" name="excl_stat" value="${this._esc(s.statistic_id)}" ${excluded.has(s.statistic_id) ? "checked" : ""}/> ${this._esc(this._sensorName(s.statistic_id))}</label>
                `).join("")}
              </div>
            </details>
          ` : ""}
        </div>

        <div class="card" style="margin-bottom:16px">
          <h3>${t.setSecOvertracking}</h3>
          <div class="form-grid" style="margin-bottom:0">
            <label>${t.setOtMin}<input id="opt-ot-min" type="number" step="0.001" min="0" max="100" value="${opts.overtracking_min_kwh}"/></label>
            <label>${t.setDriftPct}<input id="opt-drift-pct" type="number" step="0.1" min="0" max="100" value="${opts.meter_drift_threshold_pct ?? 2}"/></label>
          </div>
        </div>

        <div class="card" style="margin-bottom:16px">
          <h3>${t.setSecHints}</h3>
          <label class="chk block" style="margin-bottom:0"><input id="opt-rem" type="checkbox" ${opts.startup_reminder_enabled ? "checked" : ""}/> ${t.setStartupRem}</label>
        </div>

        <div class="card" style="margin-bottom:16px">
          <h3>${t.setSecBackups}</h3>
          <div class="form-grid">
            <label>${t.retentionCount}<input id="opt-ret-count" type="number" min="0" max="200" value="${opts.backup_retention_count}"/></label>
            <label>${t.retentionDays}<input id="opt-ret-days" type="number" min="0" max="3650" value="${opts.backup_retention_days}"/></label>
          </div>
          <div class="muted" style="font-size:12px">${this._esc(t.setStorageInfo.replace("{size}", bSizeLabel))}</div>
        </div>

        <div class="card" style="margin-bottom:16px">
          <h3>${t.setSecDisplay}</h3>
          <label class="chk block"><input id="opt-show-ids" type="checkbox" ${opts.show_sensor_ids ? "checked" : ""}/> ${t.setShowIds}</label>
          <label class="chk block" style="margin-bottom:0"><input id="opt-show-onboarding" type="checkbox" ${!this._onboardingDismissed ? "checked" : ""}/> ${this._esc(t.obShowToggle)}</label>
        </div>

        <div class="toolbar">
          <button class="btn primary" type="submit">${t.saveBtn}</button>
          <button class="btn" type="button" id="btn-reset-settings">${t.setResetBtn}</button>
        </div>
      </form>
    `;
  }

  _render() {
    if (!this._hass) return;
    const t = this._t();
    let body = "";
    if (this._tab === "overview") body = this._renderOverview(t);
    else if (this._tab === "spike_cleaner") body = this._renderSpikeCleaner(t);
    else if (this._tab === "overtracking") body = this._renderOvertracking(t);
    else if (this._tab === "meter_replace") body = this._renderMeterReplace(t);
    else if (this._tab === "meter_reading") body = this._renderMeterReading(t);
    else if (this._tab === "data_repair" || this._tab === "dr_gaps" || this._tab === "dr_scale" || this._tab === "dr_shift") body = this._renderDataRepair(t);
    else if (this._tab === "cost_backfill") body = this._renderCostBackfill(t);
    else if (this._tab === "device_costs") body = this._renderDeviceCosts(t);
    else if (this._tab === "bill_check") body = this._renderBillCheck(t);
    else if (this._tab === "tariff_sim") body = this._renderTariffSim(t);
    else if (this._tab === "payback") body = this._renderPayback(t);
    else if (this._tab === "base_fee") body = this._renderBaseFees(t);
    else if (this._tab === "backups") body = this._renderBackups(t);
    else if (this._tab === "orphaned_stats") body = this._renderOrphanedStats(t);
    else if (this._tab === "settings") body = this._renderSettings(t);

    this.shadowRoot.innerHTML = `
      <style>
        :host { display: flex; flex-direction: column; height: 100%; padding: 20px; color: var(--primary-text-color); background: var(--primary-background-color); box-sizing: border-box; overflow-y: auto; overflow-x: hidden; -webkit-overflow-scrolling: touch; font-family: var(--paper-font-body1_-_font-family, Roboto, sans-serif); }
        header { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 16px; }
        .header-brand { display: flex; align-items: center; gap: 10px; min-width: 0; }
        .header-icon { display: inline-flex; width: 34px; height: 34px; align-items: center; justify-content: center; flex-shrink: 0; }
        .header-titles { display: flex; flex-wrap: wrap; align-items: center; gap: 10px; min-width: 0; }
        .ha-menu-btn { display: none; align-items: center; justify-content: center; width: 40px; height: 40px; border-radius: 999px; border: none; background: transparent; color: var(--primary-text-color); cursor: pointer; padding: 0; flex-shrink: 0; }
        .ha-menu-btn:hover { background: var(--secondary-background-color); }
        .ha-menu-btn.show-narrow { display: inline-flex; }
        h1 { margin: 0; font-size: 24px; font-weight: 500; }
        .sub { color: var(--secondary-text-color); font-size: 14px; margin: 2px 0 16px; }
        .alpha { font-size: 11px; padding: 2px 8px; border-radius: 999px; background: var(--primary-color); color: var(--text-primary-color, #fff); font-weight: 600; letter-spacing: 0.04em; }
        .tabs { display: flex; flex-wrap: wrap; gap: 6px; border-bottom: 1px solid var(--divider-color); margin-bottom: 18px; }
        .tab { background: none; border: none; color: var(--secondary-text-color); padding: 10px 14px; cursor: pointer; font-size: 14px; border-bottom: 2px solid transparent; }
        .tab.active { color: var(--primary-color); border-bottom-color: var(--primary-color); font-weight: 500; }
        .app-shell { display: flex; align-items: flex-start; gap: 18px; }
        .sidebar { width: 232px; flex-shrink: 0; background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px; padding: 10px; box-sizing: border-box; display: flex; flex-direction: column; gap: 0; position: sticky; top: 16px; }
        .nav-group { display: flex; flex-direction: column; gap: 2px; }
        .nav-group + .nav-group { margin-top: 10px; padding-top: 10px; border-top: 1px solid var(--divider-color); }
        .nav-group-title { display: flex; align-items: center; justify-content: space-between; gap: 6px; width: 100%; background: none; border: none; border-radius: 6px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.08em; color: var(--primary-text-color); opacity: 0.78; padding: 4px 10px 6px 13px; font-weight: 700; cursor: pointer; text-align: left; box-sizing: border-box; font-family: inherit; }
        .nav-group-title:hover { background: var(--secondary-background-color); opacity: 1; }
        .nav-group-meta { display: inline-flex; align-items: center; gap: 6px; }
        .nav-group-chevron { font-size: 11px; opacity: 0.7; }
        .nav-group.collapsed .nav-item { display: none; }
        .nav-item { display: flex; align-items: center; justify-content: space-between; gap: 8px; width: 100%; background: none; border: none; border-left: 3px solid transparent; border-radius: 8px; padding: 7px 10px; cursor: pointer; font-size: 13px; color: var(--primary-text-color); text-align: left; box-sizing: border-box; transition: background 0.12s ease; }
        .nav-group:first-child .nav-item { font-weight: 500; }
        .nav-group-title ~ .nav-item { padding-left: 22px; }
        .nav-item:hover { background: var(--secondary-background-color); }
        .nav-item.active { background: rgba(3,169,244,0.12); color: var(--primary-color); border-left-color: var(--primary-color); font-weight: 500; }
        .nav-badge { font-size: 11px; font-weight: 600; padding: 1px 7px; border-radius: 999px; background: rgba(255,152,0,0.18); color: #ff9800; flex-shrink: 0; }
        .nav-dot { width: 8px; height: 8px; border-radius: 999px; background: var(--primary-color); flex-shrink: 0; }
        .mobile-nav-bar { display: none; width: 100%; box-sizing: border-box; }
        .mobile-nav-bar select { width: 100%; padding: 10px 12px; border-radius: 10px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); font-size: 14px; font-weight: 500; box-sizing: border-box; }
        .main-content { flex: 1; min-width: 0; }
        @media (max-width: 820px) {
          .app-shell { flex-direction: column; gap: 12px; }
          .sidebar { display: none; }
          .mobile-nav-bar { display: block; }
          .main-content { width: 100%; }
        }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 12px; margin-bottom: 16px; }
        .kpi, .card { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 12px; padding: 16px; }
        .kpi-label { font-size: 12px; color: var(--secondary-text-color); text-transform: uppercase; letter-spacing: 0.04em; }
        .kpi-val { font-size: 28px; font-weight: 500; margin-top: 6px; }
        .kpi-val-row { display: flex; align-items: center; gap: 10px; margin-top: 6px; }
        .kpi-val-row .kpi-val { margin-top: 0; }
        .mood-icon { width: 28px; height: 28px; flex-shrink: 0; }
        .kpi-val.kpi-warn { color: #ff9800; }
        .kpi-clickable { cursor: pointer; transition: border-color 0.15s ease; }
        .kpi-clickable:hover { border-color: #ff9800; }
        .kpi-link { font-size: 12px; color: var(--primary-color); margin-top: 4px; font-weight: 500; }
        .hint-links { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; margin-top: 8px; padding-bottom: 2px; line-height: 1.35; }
        .hint-link-btn { background: none; border: none; padding: 0; color: var(--primary-color); font-size: 12px; font-weight: 500; cursor: pointer; text-align: left; }
        .hint-link-btn:hover { text-decoration: underline; }
        .badge-btn { border: none; padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; cursor: pointer; background: rgba(255,152,0,0.18); color: #ff9800; }
        .badge-btn:hover { background: rgba(255,152,0,0.3); }
        h3, h4 { margin: 0 0 12px; font-weight: 500; }
        .muted { color: var(--secondary-text-color); font-size: 14px; }
        .toolbar { display: flex; flex-wrap: wrap; align-items: center; gap: 12px; margin-bottom: 14px; }
        .btn { padding: 8px 14px; border-radius: 8px; border: 1px solid var(--divider-color); background: var(--secondary-background-color); color: var(--primary-text-color); cursor: pointer; font-size: 13px; }
        .btn.primary { background: var(--primary-color); color: var(--text-primary-color, #fff); border-color: transparent; }
        .btn.danger { background: var(--error-color, #db4437); color: #fff; border-color: transparent; }
        .btn:disabled { opacity: 0.5; cursor: not-allowed; }
        select, input[type=number] { padding: 6px 8px; border-radius: 6px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); }
        .table-wrap { overflow-x: auto; }
        table { width: 100%; border-collapse: collapse; font-size: 13px; }
        th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--divider-color); }
        th { color: var(--secondary-text-color); font-weight: 500; }
        .mono { font-family: monospace; font-size: 12px; }
        .badge { padding: 2px 8px; border-radius: 999px; font-size: 11px; font-weight: 600; }
        .badge.ok { background: rgba(76,175,80,0.18); color: #4caf50; }
        .badge.info { background: rgba(3,169,244,0.18); color: #03a9f4; }
        .badge.warn { background: rgba(255,152,0,0.18); color: #ff9800; }
        .badge.muted-b { background: rgba(158,158,158,0.2); color: var(--secondary-text-color); }
        .card-header { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 12px; }
        .card-header h3 { margin: 0; }
        .header-actions { display: flex; flex-wrap: wrap; gap: 8px; }
        .actions-cell { display: flex; gap: 6px; justify-content: flex-end; }
        .expand-col { width: 28px; padding-right: 4px; text-align: center; }
        .expand-btn { background: none; border: none; color: var(--secondary-text-color); cursor: pointer; font-size: 15px; line-height: 1; padding: 4px 6px; border-radius: 6px; }
        .expand-btn:hover { color: var(--primary-text-color); background: var(--secondary-background-color); }
        .details-row td { padding: 0; border-bottom: 1px solid var(--divider-color); }
        .details-box { background: var(--secondary-background-color); padding: 10px 14px 10px 36px; max-height: 360px; overflow: auto; }
        .details-box.overview-details { margin: 6px 12px 10px 36px; padding: 8px 14px; border: 1px solid var(--divider-color); border-radius: 8px; }
        .overview-table { table-layout: fixed; }
        .overview-subtable { table-layout: fixed; }
        .num-col { width: 100px; text-align: right; padding-right: 24px; }
        .unit-col { width: 90px; }
        .cost-col { width: 150px; }
        .status-col { width: 160px; text-align: right; }
        .row-empty td { opacity: 0.6; }
        .details-table { width: 100%; border-collapse: collapse; font-size: 12px; }
        .details-table th, .details-table td { padding: 5px 8px; border-bottom: 1px solid var(--divider-color); }
        .details-table tr:last-child td { border-bottom: none; }
        .chk { display: inline-flex; align-items: center; gap: 6px; font-size: 13px; }
        .chk.block { display: flex; margin-bottom: 8px; }
        .form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin: 14px 0; }
        .form-grid label { display: flex; flex-direction: column; gap: 6px; font-size: 13px; min-width: 0; }
        .form-grid input, .form-grid select { width: 100%; box-sizing: border-box; }
        input[type=text], input[type=date] { padding: 6px 8px; border-radius: 6px; border: 1px solid var(--divider-color); background: var(--card-background-color); color: var(--primary-text-color); box-sizing: border-box; }
        .note-box { background: rgba(3,169,244,0.1); border: 1px solid rgba(3,169,244,0.3); border-radius: 10px; padding: 12px 14px; font-size: 13px; margin-bottom: 16px; color: var(--primary-text-color); }
        .fee-item { border-top: 1px solid var(--divider-color); padding-top: 14px; margin-top: 14px; }
        .fee-period-header, .fee-period-row { display: grid; grid-template-columns: 1fr 1fr 1fr 1fr auto; gap: 8px; margin-bottom: 8px; align-items: center; }
        .fee-period-header { font-size: 12px; color: var(--secondary-text-color); margin-bottom: 4px; }
        .preview-box { margin-top: 10px; padding: 8px 12px; border-radius: 8px; background: rgba(76,175,80,0.12); font-size: 13px; }
        .preview-box.warn { background: rgba(255,152,0,0.16); }
        .preview-box.error { background: rgba(219,68,55,0.12); border: 1px solid rgba(219,68,55,0.35); color: var(--primary-text-color); }
        .preview-box.neutral { background: rgba(128,128,128,0.08); border: 1px solid var(--divider-color, #e0e0e0); }
        .toast { position: fixed; bottom: 20px; right: 20px; padding: 10px 16px; border-radius: 8px; background: var(--primary-color); color: #fff; font-size: 13px; box-shadow: 0 4px 12px rgba(0,0,0,0.25); }
        .toast.err { background: var(--error-color, #db4437); }
        .modal-backdrop { position: fixed; inset: 0; background: rgba(0,0,0,0.48); display: flex; align-items: center; justify-content: center; z-index: 1000; padding: 16px; box-sizing: border-box; }
        .modal-card { background: var(--card-background-color); border: 1px solid var(--divider-color); border-radius: 16px; padding: 22px 24px; max-width: 520px; width: 100%; box-shadow: 0 12px 32px rgba(0,0,0,0.32); }
        .modal-card h2 { margin: 0 0 6px; font-size: 20px; font-weight: 500; }
        .modal-list { margin: 14px 0 20px; padding-left: 20px; display: flex; flex-direction: column; gap: 8px; font-size: 14px; line-height: 1.45; }
        .kpi-untracked { font-size: 14px; font-weight: 500; color: var(--primary-text-color); margin-top: 6px; opacity: 0.85; }
        .mr-picker-row { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 10px; align-items: end; margin-bottom: 14px; }
        .mr-picker-row label { display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: var(--secondary-text-color); min-width: 0; }
        .mr-picker-row select { width: 100%; box-sizing: border-box; }
        .mr-swap-btn { width: 38px; height: 34px; padding: 0; display: inline-flex; align-items: center; justify-content: center; font-size: 16px; line-height: 1; flex-shrink: 0; }
        .modal-actions { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; }
        @media (max-width: 870px) {
          :host { padding: 0 12px 24px; }
          header { position: sticky; top: 0; z-index: 20; margin: 0 -12px 12px; padding: 6px 12px; min-height: 52px; background: var(--app-header-background-color, var(--card-background-color)); border-bottom: 1px solid var(--divider-color); flex-wrap: nowrap; gap: 6px; }
          .ha-menu-btn { display: inline-flex; }
          .header-icon { display: inline-flex; width: 30px; height: 30px; }
          .header-titles { flex-direction: column; align-items: flex-start; gap: 1px; }
          h1 { font-size: 18px; line-height: 1.2; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: calc(100vw - 104px); }
          .alpha { font-size: 11px; padding: 0; background: transparent; color: var(--secondary-text-color); font-weight: 500; letter-spacing: 0.02em; border-radius: 0; }
          .sub { display: none; }
        }
        @media (max-width: 820px) {
          .mr-picker-row { grid-template-columns: minmax(0, 1fr); }
          .mr-swap-btn { justify-self: center; transform: rotate(90deg); }
          .grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
          .overview-table { table-layout: auto; }
          .overview-table th, .overview-table td { padding: 7px 6px; }
          .num-col { width: auto; padding-right: 6px; white-space: nowrap; }
          .status-col { width: auto; white-space: nowrap; }
          .expand-col { width: 22px; padding: 4px 2px; }
        }
      </style>
      <header>
        <button class="ha-menu-btn ${this._narrow ? "show-narrow" : ""}" id="btn-ha-menu" type="button" aria-label="${this._esc(t.openHaMenu)}" title="${this._esc(t.openHaMenu)}">
          <svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M3 6h18v2H3V6zm0 5h18v2H3v-2zm0 5h18v2H3v-2z"/></svg>
        </button>
        <div class="header-brand">
          <span class="header-icon" aria-hidden="true">
            <svg viewBox="0 0 128 128" width="100%" height="100%" aria-hidden="true">
              <defs>
                <linearGradient id="edt-hdr-bg" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="#0F3D8A" />
                  <stop offset="60%" stop-color="#0284C7" />
                  <stop offset="100%" stop-color="#06B6D4" />
                </linearGradient>
                <linearGradient id="edt-hdr-bar" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stop-color="#10B981" />
                  <stop offset="100%" stop-color="#047857" />
                </linearGradient>
              </defs>
              <rect x="4" y="4" width="120" height="120" rx="27" fill="url(#edt-hdr-bg)" />
              <path d="M46 36v-6a5 5 0 0 1 5-5h26a5 5 0 0 1 5 5v6" fill="none" stroke="#FFFFFF" stroke-width="8" stroke-linecap="butt" stroke-linejoin="round" />
              <path d="M26 36h76l7 14H19l7-14z" fill="#FFFFFF" />
              <rect x="20" y="53" width="88" height="46" rx="6" fill="#FFFFFF" />
              <rect x="27" y="99" width="14" height="5" rx="2" fill="#FFFFFF" opacity="0.9" />
              <rect x="87" y="99" width="14" height="5" rx="2" fill="#FFFFFF" opacity="0.9" />
              <rect x="33" y="45" width="10" height="11" rx="2" fill="#0F3D8A" stroke="#FFFFFF" stroke-width="1.8" />
              <rect x="85" y="45" width="10" height="11" rx="2" fill="#0F3D8A" stroke="#FFFFFF" stroke-width="1.8" />
              <polygon points="44,59 29,79 40,79 36,93 52,72 40,72" fill="url(#edt-hdr-bg)" />
              <rect x="55" y="79" width="8" height="13" rx="2.5" fill="#0284C7" opacity="0.72" />
              <rect x="66" y="70" width="8" height="22" rx="2.5" fill="#0284C7" opacity="0.92" />
              <rect x="77" y="59" width="23" height="33" rx="5" fill="url(#edt-hdr-bar)" />
              <line x1="88.5" y1="63" x2="88.5" y2="88" stroke="#FFFFFF" stroke-width="2.9" stroke-linecap="round" />
              <path d="M94 69.8 C94 66 83 66 83 70.5 C83 74.8 94 74.8 94 79.5 C94 84 83 84 83 79.5" fill="none" stroke="#FFFFFF" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" />
            </svg>
          </span>
          <div class="header-titles">
            <h1>${t.title}</h1>
            <span class="alpha">v${this._esc(this._overview?.version || "2.0.0-beta.3")}</span>
          </div>
        </div>
      </header>
      <div class="sub">${t.subtitle}</div>
      ${(() => {
        const anomalyCount = Number(this._overview?.last_scan_summary?.anomaly_count || 0);
        const otCount = Number(this._overview?.overtracking_summary?.count || 0);
        const feeWarnCount = Array.isArray(this._overview?.unlinked_base_fees) ? this._overview.unlinked_base_fees.length : 0;
        const repairTotal = anomalyCount + otCount;
        const wnTitle = ((this._hass?.language || "en").startsWith("de") ? WHATS_NEW.de : WHATS_NEW.en).reopenTitle;
        const isCol = (g) => {
          if (this._navCollapsed && this._navCollapsed[g] !== undefined) {
            return Boolean(this._navCollapsed[g]);
          }
          if (g === "repair") return repairTotal === 0;
          if (g === "costs") return feeWarnCount === 0;
          return true;
        };
        const navBtn = (key, badge = 0) => `<button class="nav-item ${this._tab === key ? "active" : ""}" data-tab="${key}"><span>${this._esc(t.tabs[key])}</span>${badge > 0 ? `<span class="nav-badge">${badge}</span>` : ""}</button>`;
        const grpHead = (key, label, badge = 0, dot = false) => `
          <button class="nav-group-title" type="button" data-nav-group="${key}" aria-expanded="${isCol(key) ? "false" : "true"}">
            <span>${this._esc(label)}</span>
            <span class="nav-group-meta">
              ${isCol(key) && badge > 0 ? `<span class="nav-badge">${badge}</span>` : ""}
              ${isCol(key) && dot ? `<span class="nav-dot" aria-label="Unread"></span>` : ""}
              <span class="nav-group-chevron">${isCol(key) ? "▸" : "▾"}</span>
            </span>
          </button>`;
        const mOpt = (key, badge = 0) => `<option value="${key}" ${this._tab === key ? "selected" : ""}>${this._esc(t.tabs[key])}${badge > 0 ? ` (${badge})` : ""}</option>`;
        return `
          <div class="app-shell">
            <div class="mobile-nav-bar">
              <select id="mobile-nav-select" aria-label="Navigation">
                ${mOpt("overview")}
                <optgroup label="${this._esc(t.navGroupRepair)}">
                  ${mOpt("spike_cleaner", anomalyCount)}
                  ${mOpt("overtracking", otCount)}
                  ${mOpt("meter_replace")}
                  ${mOpt("meter_reading")}
                  ${mOpt("dr_gaps")}
                  ${mOpt("dr_scale")}
                  ${mOpt("dr_shift")}
                </optgroup>
                <optgroup label="${this._esc(t.navGroupCosts)}">
                  ${mOpt("device_costs")}
                  ${mOpt("bill_check")}
                  ${mOpt("tariff_sim")}
                  ${mOpt("cost_backfill")}
                  ${mOpt("base_fee", feeWarnCount)}
                  ${mOpt("payback")}
                </optgroup>
                <optgroup label="${this._esc(t.navGroupSystem)}">
                  ${mOpt("backups")}
                  ${mOpt("orphaned_stats")}
                  ${mOpt("settings")}
                  <option value="__whats_new__">${this._esc(wnTitle)}${this._whatsNewUnread ? " •" : ""}</option>
                  <option value="__feedback__">${this._esc(t.fbMenu)}</option>
                </optgroup>
              </select>
            </div>
            <aside class="sidebar">
              <div class="nav-group">
                ${navBtn("overview")}
              </div>
              <div class="nav-group ${isCol("repair") ? "collapsed" : ""}">
                ${grpHead("repair", t.navGroupRepair, repairTotal, false)}
                ${navBtn("spike_cleaner", anomalyCount)}
                ${navBtn("overtracking", otCount)}
                ${navBtn("meter_replace")}
                ${navBtn("meter_reading")}
                ${navBtn("dr_gaps")}
                ${navBtn("dr_scale")}
                ${navBtn("dr_shift")}
              </div>
              <div class="nav-group ${isCol("costs") ? "collapsed" : ""}">
                ${grpHead("costs", t.navGroupCosts, feeWarnCount, false)}
                ${navBtn("device_costs")}
                ${navBtn("bill_check")}
                ${navBtn("tariff_sim")}
                ${navBtn("cost_backfill")}
                ${navBtn("base_fee", feeWarnCount)}
                ${navBtn("payback")}
              </div>
              <div class="nav-group ${isCol("system") ? "collapsed" : ""}">
                ${grpHead("system", t.navGroupSystem, 0, this._whatsNewUnread)}
                ${navBtn("backups")}
                ${navBtn("orphaned_stats")}
                ${navBtn("settings")}
                <button class="nav-item" id="btn-whats-new-open" type="button"><span>${this._esc(wnTitle)}</span>${this._whatsNewUnread ? `<span class="nav-dot" aria-label="Unread"></span>` : ""}</button>
                <button class="nav-item" id="btn-feedback-open" type="button"><span>${this._esc(t.fbMenu)}</span></button>
              </div>
            </aside>
            <main class="main-content">${body}</main>
          </div>
        `;
      })()}
      ${this._showWhatsNew ? (() => {
        const wn = (this._hass?.language || "en").startsWith("de") ? WHATS_NEW.de : WHATS_NEW.en;
        return `
          <div class="modal-backdrop" id="whats-new-backdrop">
            <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="whats-new-title">
              <h2 id="whats-new-title">✨ ${this._esc(wn.title)}</h2>
              <div class="muted">${this._esc(wn.subtitle)}</div>
              <ul class="modal-list">
                ${wn.items.map((item) => `<li>${this._esc(item)}</li>`).join("")}
              </ul>
              <div class="modal-actions">
                ${wn.ctaTab ? `<button class="btn" id="btn-whats-new-cta" type="button">${this._esc(wn.ctaLabel)}</button>` : ""}
                <button class="btn primary" id="btn-whats-new-close" type="button">${this._esc(wn.closeLabel)}</button>
              </div>
            </div>
          </div>
        `;
      })() : ""}
      ${this._showFeedback ? (() => {
        const ver = encodeURIComponent(`v${this._overview?.version || "2.0.0-beta.3"}`);
        const haVer = encodeURIComponent(String(this._hass?.config?.version || ""));
        const areaMap = {
          overview: "Overview",
          spike_cleaner: "Statistics Cleanup",
          overtracking: "Fix Over-tracking",
          meter_replace: "Meter Replacement",
          meter_reading: "Meter Reading",
          data_repair: "Gap Smooth",
      dr_gaps: "Gap Smooth",
      dr_scale: "Factor Scale",
      dr_shift: "Time Shift",
          device_costs: "Cost Analysis",
          bill_check: "Prepayments & Bills",
          tariff_sim: "Tariff Simulator",
          cost_backfill: "Historic Costs",
          base_fee: "Base Fees",
          payback: "Payback",
          backups: "Backups & Undo",
          orphaned_stats: "Orphaned Stats",
          settings: "Settings",
        };
        const areaParam = areaMap[this._tab] ? `&area=${encodeURIComponent(areaMap[this._tab])}` : "";
        const haParam = haVer ? `&ha_version=${haVer}` : "";
        const bugUrl = `https://github.com/KoLSMS/ha-energy-dashboard-toolbox/issues/new?template=02_bug_report.yml&integration_version=${ver}${haParam}${areaParam}`;
        const featUrl = `https://github.com/KoLSMS/ha-energy-dashboard-toolbox/issues/new?template=03_feature_request.yml`;
        return `
          <div class="modal-backdrop" id="feedback-backdrop">
            <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="feedback-title">
              <h2 id="feedback-title">${this._esc(t.fbTitle)}</h2>
              <div class="muted">${this._esc(t.fbSubtitle)}</div>
              <div style="display:flex;flex-direction:column;gap:8px;margin:16px 0 18px">
                <a class="btn primary" href="${bugUrl}" target="_blank" rel="noopener noreferrer" style="text-align:center;text-decoration:none">${this._esc(t.fbBugBtn)}</a>
                <a class="btn" href="${featUrl}" target="_blank" rel="noopener noreferrer" style="text-align:center;text-decoration:none">${this._esc(t.fbFeatureBtn)}</a>
                <a class="btn" href="${t.fbForumUrl}" target="_blank" rel="noopener noreferrer" style="text-align:center;text-decoration:none">${this._esc(t.fbForumBtn)}</a>
              </div>
              <div class="modal-actions">
                <button class="btn" id="btn-feedback-close" type="button">${this._esc(t.fbCloseBtn)}</button>
              </div>
            </div>
          </div>
        `;
      })() : ""}
      ${this._showReport ? `
        <div class="modal-backdrop" id="report-backdrop">
          <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="report-title">
            <h2 id="report-title">${this._esc(t.repModalTitle)}</h2>
            <div class="muted" style="margin-bottom:14px">${this._esc(t.repModalSubtitle)}</div>
            <label style="display:flex;flex-direction:column;gap:6px;margin-bottom:18px;font-size:13px">
              <span>${this._esc(t.repRangeLabel)}</span>
              <select id="report-range-select">
                ${["this_year", "last_year", "this_month", "last_month", "last_12_months"].map((rk) => `<option value="${rk}" ${this._reportRange === rk ? "selected" : ""}>${this._esc(t.repRanges[rk])}</option>`).join("")}
              </select>
            </label>
            <div class="modal-actions">
              <button class="btn" id="btn-report-close" type="button">${this._esc(t.fbCloseBtn)}</button>
              <button class="btn primary" id="btn-report-generate" type="button" ${this._reportBusy ? "disabled" : ""}>${this._esc(this._reportBusy ? t.repGenerating : t.repOpenBtn)}</button>
            </div>
          </div>
        </div>
      ` : ""}
      ${this._reportBlockedFile ? `
        <div class="modal-backdrop" id="report-blocked-backdrop">
          <div class="modal-card" role="dialog" aria-modal="true" aria-labelledby="report-blocked-title">
            <h2 id="report-blocked-title">${this._esc(t.repBlockedTitle)}</h2>
            <p style="margin:0 0 10px;font-size:13px;line-height:1.5">${this._esc(t.repBlockedBody.replace("{file}", this._reportBlockedFile))}</p>
            <div class="muted" style="font-size:12px;margin-bottom:16px">${this._esc(t.repBlockedTip)}</div>
            <div class="modal-actions">
              <button class="btn primary" id="btn-report-blocked-ok" type="button">${this._esc(t.repBlockedOk)}</button>
            </div>
          </div>
        </div>
      ` : ""}
      ${this._toast ? `<div class="toast ${this._toast.isError ? "err" : ""}">${this._esc(this._toast.message)}</div>` : ""}
    `;

    const dismissWhatsNew = (targetTab = null) => {
      try { window.localStorage.setItem(WHATS_NEW_STORAGE_KEY, WHATS_NEW.id); } catch { /* ignore */ }
      this._whatsNewUnread = false;
      this._showWhatsNew = false;
      if (this._hass) {
        this._hass.callWS({
          type: "energy_dashboard_toolbox/whats_new_ack",
          version_id: WHATS_NEW.id,
        }).catch(() => { /* ignore */ });
      }
      if (targetTab) {
        this._switchTab(targetTab);
      } else {
        this._render();
      }
    };
    const haMenuBtn = this.shadowRoot.querySelector("#btn-ha-menu");
    if (haMenuBtn) haMenuBtn.addEventListener("click", () => {
      this.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true }));
    });
    const wnOpen = this.shadowRoot.querySelector("#btn-whats-new-open");
    if (wnOpen) wnOpen.addEventListener("click", () => {
      this._showWhatsNew = true;
      this._render();
    });
    const wnClose = this.shadowRoot.querySelector("#btn-whats-new-close");
    if (wnClose) wnClose.addEventListener("click", () => dismissWhatsNew());
    const wnCta = this.shadowRoot.querySelector("#btn-whats-new-cta");
    if (wnCta) {
      const wn = (this._hass?.language || "en").startsWith("de") ? WHATS_NEW.de : WHATS_NEW.en;
      wnCta.addEventListener("click", () => dismissWhatsNew(wn.ctaTab));
    }
    const fbOpen = this.shadowRoot.querySelector("#btn-feedback-open");
    if (fbOpen) fbOpen.addEventListener("click", () => { this._showFeedback = true; this._render(); });
    const fbClose = this.shadowRoot.querySelector("#btn-feedback-close");
    if (fbClose) fbClose.addEventListener("click", () => { this._showFeedback = false; this._render(); });
    const fbBackdrop = this.shadowRoot.querySelector("#feedback-backdrop");
    if (fbBackdrop) fbBackdrop.addEventListener("click", (e) => {
      if (e.target === fbBackdrop) { this._showFeedback = false; this._render(); }
    });
    const repOpenOv = this.shadowRoot.querySelector("#btn-open-report-ov");
    if (repOpenOv) repOpenOv.addEventListener("click", () => { this._showReport = true; this._render(); });
    const repOpenDc = this.shadowRoot.querySelector("#btn-open-report-dc");
    if (repOpenDc) repOpenDc.addEventListener("click", () => {
      const supported = ["this_year", "last_year", "this_month", "last_month", "last_30_days", "last_12_months"];
      if (supported.includes(this._dcRange)) {
        this._reportRange = this._dcRange;
        this._openPrintableReport();
      } else {
        this._showReport = true;
        this._render();
      }
    });
    const repClose = this.shadowRoot.querySelector("#btn-report-close");
    if (repClose) repClose.addEventListener("click", () => { this._showReport = false; this._render(); });
    const repBackdrop = this.shadowRoot.querySelector("#report-backdrop");
    if (repBackdrop) repBackdrop.addEventListener("click", (e) => {
      if (e.target === repBackdrop) { this._showReport = false; this._render(); }
    });
    const repRangeSel = this.shadowRoot.querySelector("#report-range-select");
    if (repRangeSel) repRangeSel.addEventListener("change", (e) => { this._reportRange = e.target.value; });
    const repGen = this.shadowRoot.querySelector("#btn-report-generate");
    if (repGen) repGen.addEventListener("click", () => this._openPrintableReport());
    const repBlockedOk = this.shadowRoot.querySelector("#btn-report-blocked-ok");
    if (repBlockedOk) repBlockedOk.addEventListener("click", () => { this._reportBlockedFile = null; this._render(); });
    const repBlockedBackdrop = this.shadowRoot.querySelector("#report-blocked-backdrop");
    if (repBlockedBackdrop) repBlockedBackdrop.addEventListener("click", (e) => {
      if (e.target === repBlockedBackdrop) { this._reportBlockedFile = null; this._render(); }
    });


    this.shadowRoot.querySelectorAll("[data-tab]").forEach((btn) => {
      btn.addEventListener("click", () => this._switchTab(btn.dataset.tab));
    });
    this.shadowRoot.querySelectorAll("[data-nav-group]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const g = btn.dataset.navGroup;
        const currentlyCollapsed = btn.getAttribute("aria-expanded") !== "true";
        this._navCollapsed[g] = !currentlyCollapsed;
        this._saveUiState();
        this._render();
      });
    });
    const mobNav = this.shadowRoot.querySelector("#mobile-nav-select");
    if (mobNav) mobNav.addEventListener("change", (e) => {
      const val = e.target.value;
      if (val === "__whats_new__") {
        this._showWhatsNew = true;
        this._render();
      } else if (val === "__feedback__") {
        this._showFeedback = true;
        this._render();
      } else {
        this._switchTab(val);
      }
    });
    const scanBtn = this.shadowRoot.querySelector("#btn-scan");
    if (scanBtn) scanBtn.addEventListener("click", () => this._runScan());
    const ignoreBtn = this.shadowRoot.querySelector("#btn-ignore");
    if (ignoreBtn) ignoreBtn.addEventListener("click", () => this._ignoreSelected());
    const toggleIgnoredBtn = this.shadowRoot.querySelector("#btn-toggle-ignored");
    if (toggleIgnoredBtn) toggleIgnoredBtn.addEventListener("click", () => {
      this._showIgnored = !this._showIgnored;
      this._render();
    });
    const unignoreSelBtn = this.shadowRoot.querySelector("#btn-unignore-selected");
    if (unignoreSelBtn) unignoreSelBtn.addEventListener("click", () => this._unignoreSelected());
    const chkAllIgnored = this.shadowRoot.querySelector("#chk-all-ignored");
    if (chkAllIgnored) {
      chkAllIgnored.indeterminate = this._selectedIgnored.size > 0 && this._selectedIgnored.size < this._ignored.length;
      chkAllIgnored.addEventListener("change", (e) => {
        if (e.target.checked) {
          this._selectedIgnored = new Set(this._ignored.map((ig) => `${ig.statistic_id}|${ig.start_ts}`));
        } else {
          this._selectedIgnored = new Set();
        }
        this._render();
      });
    }
    this.shadowRoot.querySelectorAll(".ig-chk").forEach((chk) => {
      chk.addEventListener("change", (e) => {
        if (e.target.checked) this._selectedIgnored.add(e.target.dataset.key);
        else this._selectedIgnored.delete(e.target.dataset.key);
        this._render();
      });
    });
    const fixBtn = this.shadowRoot.querySelector("#btn-fix");
    if (fixBtn) fixBtn.addEventListener("click", () => this._applyFix());
    const typeFilter = this.shadowRoot.querySelector("#type-filter-select");
    if (typeFilter) typeFilter.addEventListener("change", (e) => {
      this._scanTypeFilter = e.target.value;
      const allPlan = this._scanResult?.plan || [];
      const vis = this._scanTypeFilter === "all"
        ? allPlan
        : allPlan.filter((p) => (p.anomaly_type || "unknown") === this._scanTypeFilter);
      this._selected = new Set(vis.map((p) => `${p.statistic_id}|${p.start_ts}`));
      this._render();
    });
    const strat = this.shadowRoot.querySelector("#strategy-select");
    if (strat) strat.addEventListener("change", (e) => { this._strategy = e.target.value; });
    const chkState = this.shadowRoot.querySelector("#chk-state");
    if (chkState) chkState.addEventListener("change", (e) => { this._updateState = e.target.checked; });
    const chkAll = this.shadowRoot.querySelector("#chk-all");
    if (chkAll) {
      const allPlan = this._scanResult?.plan || [];
      const plan = this._scanTypeFilter === "all"
        ? allPlan
        : allPlan.filter((p) => (p.anomaly_type || "unknown") === this._scanTypeFilter);
      const visSel = plan.filter((p) => this._selected.has(`${p.statistic_id}|${p.start_ts}`)).length;
      chkAll.indeterminate = visSel > 0 && visSel < plan.length;
      chkAll.addEventListener("change", (e) => {
        if (e.target.checked) {
          this._selected = new Set(plan.map((p) => `${p.statistic_id}|${p.start_ts}`));
        } else {
          this._selected = new Set();
        }
        this._render();
      });
    }
    this.shadowRoot.querySelectorAll(".row-chk").forEach((chk) => {
      chk.addEventListener("change", (e) => {
        if (e.target.checked) this._selected.add(e.target.dataset.key);
        else this._selected.delete(e.target.dataset.key);
        this._render();
      });
    });
    const openHaBackupsBtn = this.shadowRoot.querySelector("#btn-open-ha-backups");
    if (openHaBackupsBtn) openHaBackupsBtn.addEventListener("click", () => {
      window.history.pushState(null, "", "/config/backup");
      window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
    });
    const createBackupBtn = this.shadowRoot.querySelector("#btn-create-backup");
    if (createBackupBtn) createBackupBtn.addEventListener("click", () => this._createBackup());
    const kpiHints = this.shadowRoot.querySelector("#kpi-hints");
    if (kpiHints) kpiHints.addEventListener("click", () => this._switchTab("spike_cleaner"));
    this.shadowRoot.querySelectorAll("[data-goto-cleanup]").forEach((btn) => {
      btn.addEventListener("click", () => this._switchTab("spike_cleaner"));
    });
    const silentLink = this.shadowRoot.querySelector("#link-silent-sensors");
    if (silentLink) silentLink.addEventListener("click", (e) => {
      e.preventDefault();
      const box = this.shadowRoot.querySelector("#silent-sensors-box");
      if (box) {
        const det = box.querySelector("details");
        if (det) det.open = true;
        box.scrollIntoView({ behavior: "smooth", block: "center" });
        box.style.transition = "box-shadow 0.25s ease, border-color 0.25s ease";
        box.style.borderColor = "var(--warning-color, #ff9800)";
        box.style.boxShadow = "0 0 0 3px rgba(255, 152, 0, 0.28)";
        setTimeout(() => {
          box.style.borderColor = "";
          box.style.boxShadow = "";
        }, 1800);
      }
    });
    this.shadowRoot.querySelectorAll("[data-goto-fees]").forEach((btn) => {
      btn.addEventListener("click", () => this._switchTab("base_fee"));
    });
    this.shadowRoot.querySelectorAll("[data-goto-ot]").forEach((btn) => {
      btn.addEventListener("click", () => this._switchTab("overtracking"));
    });
    this.shadowRoot.querySelectorAll("[data-goto-meter-reading]").forEach((btn) => {
      btn.addEventListener("click", () => this._switchTab("meter_reading"));
    });
    this.shadowRoot.querySelectorAll("[data-goto-tariff-sim]").forEach((btn) => {
      btn.addEventListener("click", (e) => { e.stopPropagation(); this._switchTab("tariff_sim"); });
    });
    this.shadowRoot.querySelectorAll("[data-goto-bill-check]").forEach((btn) => {
      btn.addEventListener("click", (e) => { e.stopPropagation(); this._switchTab("bill_check"); });
    });
    const obDismiss = this.shadowRoot.querySelector("#btn-ob-dismiss");
    if (obDismiss) obDismiss.addEventListener("click", () => {
      this._onboardingDismissed = true;
      this._saveUiState({ onboarding_dismissed: true });
      this._render();
    });
    const obRestore = this.shadowRoot.querySelector("#opt-show-onboarding");
    if (obRestore) obRestore.addEventListener("change", (e) => {
      this._onboardingDismissed = !Boolean(e.target.checked);
      this._saveUiState({ onboarding_dismissed: this._onboardingDismissed });
    });
    const toggleOtOv = this.shadowRoot.querySelector("#btn-toggle-ot-overview");
    if (toggleOtOv) toggleOtOv.addEventListener("click", async () => {
      this._otExpandedInOverview = !this._otExpandedInOverview;
      if (this._otExpandedInOverview && !this._otLoaded) {
        await this._loadLastOvertracking();
      } else {
        this._render();
      }
    });
    const mrOld = this.shadowRoot.querySelector("#mr-old");
    if (mrOld) mrOld.addEventListener("change", (e) => {
      this._mrOldId = e.target.value;
      this._mrPreview = null;
      this._mrDoneInfo = null;
      this._mrOverlapAck = false;
      this._mrError = null;
      this._mrErrorCanSwap = false;
      this._render();
    });
    const mrNew = this.shadowRoot.querySelector("#mr-new");
    if (mrNew) mrNew.addEventListener("change", (e) => {
      this._mrNewId = e.target.value;
      this._mrPreview = null;
      this._mrDoneInfo = null;
      this._mrOverlapAck = false;
      this._mrError = null;
      this._mrErrorCanSwap = false;
      this._render();
    });
    const mrSwapBtn = this.shadowRoot.querySelector("#btn-mr-swap");
    if (mrSwapBtn) mrSwapBtn.addEventListener("click", () => this._swapMeterReplaceSensors());
    const mrSwapErrBtn = this.shadowRoot.querySelector("#btn-mr-swap-err");
    if (mrSwapErrBtn) mrSwapErrBtn.addEventListener("click", () => this._swapMeterReplaceSensors());
    const mrOverlapAck = this.shadowRoot.querySelector("#chk-mr-overlap-ack");
    if (mrOverlapAck) mrOverlapAck.addEventListener("change", (e) => {
      this._mrOverlapAck = Boolean(e.target.checked);
      this._render();
    });
    const mrPreviewBtn = this.shadowRoot.querySelector("#btn-mr-preview");
    if (mrPreviewBtn) mrPreviewBtn.addEventListener("click", () => this._runMeterReplacePreview());
    const mrApplyBtn = this.shadowRoot.querySelector("#btn-mr-apply");
    if (mrApplyBtn) mrApplyBtn.addEventListener("click", () => this._executeMeterReplace());
    const mrdSensor = this.shadowRoot.querySelector("#mrd-sensor");
    if (mrdSensor) mrdSensor.addEventListener("change", (e) => { this._mrdSensorId = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; this._mrdError = null; this._render(); });
    const mrdDate = this.shadowRoot.querySelector("#mrd-date");
    if (mrdDate) mrdDate.addEventListener("change", (e) => { this._mrdDate = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; });
    const mrdHour = this.shadowRoot.querySelector("#mrd-hour");
    if (mrdHour) mrdHour.addEventListener("change", (e) => { this._mrdHour = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; });
    const mrdVal = this.shadowRoot.querySelector("#mrd-value");
    if (mrdVal) mrdVal.addEventListener("input", (e) => { this._mrdValue = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; this._mrdError = null; const btn = this.shadowRoot.querySelector("#btn-mrd-preview"); if (btn) btn.disabled = this._busy || !this._mrdSensorId || !this._mrdDate || String(this._mrdValue).trim() === ""; });
    const mrdRef = this.shadowRoot.querySelector("#mrd-ref");
    if (mrdRef) mrdRef.addEventListener("change", (e) => { this._mrdRefMode = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; });
    const mrdMode = this.shadowRoot.querySelector("#mrd-mode");
    if (mrdMode) mrdMode.addEventListener("change", (e) => { this._mrdMode = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; this._render(); });
    const mrdSpread = this.shadowRoot.querySelector("#mrd-spread-start");
    if (mrdSpread) mrdSpread.addEventListener("change", (e) => { this._mrdSpreadStart = e.target.value; this._mrdPreview = null; this._mrdDoneInfo = null; });
    const mrdPreviewBtn = this.shadowRoot.querySelector("#btn-mrd-preview");
    if (mrdPreviewBtn) mrdPreviewBtn.addEventListener("click", () => this._runMeterReadingPreview());
    const mrdSaveRefBtn = this.shadowRoot.querySelector("#btn-mrd-save-ref");
    if (mrdSaveRefBtn) mrdSaveRefBtn.addEventListener("click", () => this._saveMeterRef());
    this.shadowRoot.querySelectorAll("[data-mrd-del-ref]").forEach((btn) => {
      btn.addEventListener("click", () => this._deleteMeterRef(btn.dataset.mrdDelRef));
    });
    const mrdApplyBtn = this.shadowRoot.querySelector("#btn-mrd-apply");
    if (mrdApplyBtn) mrdApplyBtn.addEventListener("click", () => this._applyMeterReading());
    const mrdBackupsBtn = this.shadowRoot.querySelector("#btn-mrd-backups");
    if (mrdBackupsBtn) mrdBackupsBtn.addEventListener("click", () => this._setTab("backups"));
    const drSensor = this.shadowRoot.querySelector("#dr-sensor");
    if (drSensor) drSensor.addEventListener("change", (e) => { this._drSensorId = e.target.value; this._drGaps = null; this._drScalePreview = null; this._drShiftPreview = null; this._drError = null; this._drDoneMsg = null; this._render(); });
    const drStart = this.shadowRoot.querySelector("#dr-start");
    if (drStart) drStart.addEventListener("change", (e) => { this._drStartDate = e.target.value; this._drScalePreview = null; this._drShiftPreview = null; });
    const drEnd = this.shadowRoot.querySelector("#dr-end");
    if (drEnd) drEnd.addEventListener("change", (e) => { this._drEndDate = e.target.value; this._drScalePreview = null; this._drShiftPreview = null; });
    const drMin = this.shadowRoot.querySelector("#dr-min-missing");
    if (drMin) drMin.addEventListener("change", (e) => { this._drMinMissing = e.target.value; });
    const drFactor = this.shadowRoot.querySelector("#dr-factor");
    if (drFactor) drFactor.addEventListener("change", (e) => { this._drFactor = e.target.value; this._drScalePreview = null; this._drScaleAck = false; this._render(); });
    const drScaleAck = this.shadowRoot.querySelector("#chk-dr-scale-ack");
    if (drScaleAck) drScaleAck.addEventListener("change", (e) => { this._drScaleAck = Boolean(e.target.checked); this._render(); });
    const drShift = this.shadowRoot.querySelector("#dr-shift");
    if (drShift) drShift.addEventListener("change", (e) => { this._drShiftHours = e.target.value; this._drShiftPreview = null; this._drShiftAck = false; this._render(); });
    const drShiftAck = this.shadowRoot.querySelector("#chk-dr-shift-ack");
    if (drShiftAck) drShiftAck.addEventListener("change", (e) => { this._drShiftAck = Boolean(e.target.checked); this._render(); });
    this.shadowRoot.querySelectorAll("[data-dr-gap]").forEach((chk) => {
      chk.addEventListener("change", (e) => {
        const key = e.target.dataset.drGap;
        if (e.target.checked) this._drGapSelected.add(key);
        else this._drGapSelected.delete(key);
        this._render();
      });
    });
    const drGapScan = this.shadowRoot.querySelector("#btn-dr-gap-scan");
    if (drGapScan) drGapScan.addEventListener("click", () => this._runDataRepairGapScan());
    const drGapApply = this.shadowRoot.querySelector("#btn-dr-gap-apply");
    if (drGapApply) drGapApply.addEventListener("click", () => this._applyDataRepairGaps());
    const drScalePrev = this.shadowRoot.querySelector("#btn-dr-scale-preview");
    if (drScalePrev) drScalePrev.addEventListener("click", () => this._runDataRepairScale(false));
    const drScaleApply = this.shadowRoot.querySelector("#btn-dr-scale-apply");
    if (drScaleApply) drScaleApply.addEventListener("click", () => this._runDataRepairScale(true));
    const drShiftPrev = this.shadowRoot.querySelector("#btn-dr-shift-preview");
    if (drShiftPrev) drShiftPrev.addEventListener("click", () => this._runDataRepairShift(false));
    const drShiftApply = this.shadowRoot.querySelector("#btn-dr-shift-apply");
    if (drShiftApply) drShiftApply.addEventListener("click", () => this._runDataRepairShift(true));
    const otScanBtn = this.shadowRoot.querySelector("#btn-ot-scan");
    if (otScanBtn) otScanBtn.addEventListener("click", () => this._runOvertrackingScan());
    const otFilter = this.shadowRoot.querySelector("#ot-filter-select");
    if (otFilter) otFilter.addEventListener("change", (e) => {
      this._otFilter = e.target.value;
      const allItems = this._otScan?.items || [];
      const vis = this._otFilter === "shift"
        ? allItems.filter((i) => Boolean(i.likely_timing_shift))
        : this._otFilter === "check"
          ? allItems.filter((i) => !i.likely_timing_shift)
          : allItems;
      this._otSelected = new Set(vis.map((i) => String(i.start_ts)));
      this._render();
    });
    const otFixBtn = this.shadowRoot.querySelector("#btn-ot-fix");
    if (otFixBtn) otFixBtn.addEventListener("click", () => this._applyOvertrackingFix());
    const chkAllOt = this.shadowRoot.querySelector("#chk-all-ot");
    if (chkAllOt) {
      const allItems = this._otScan?.items || [];
      const items = this._otFilter === "shift"
        ? allItems.filter((i) => Boolean(i.likely_timing_shift))
        : this._otFilter === "check"
          ? allItems.filter((i) => !i.likely_timing_shift)
          : allItems;
      const visSel = items.filter((i) => this._otSelected.has(String(i.start_ts))).length;
      chkAllOt.indeterminate = visSel > 0 && visSel < items.length;
      chkAllOt.addEventListener("change", (e) => {
        if (e.target.checked) this._otSelected = new Set(items.map((i) => String(i.start_ts)));
        else this._otSelected = new Set();
        this._render();
      });
    }
    this.shadowRoot.querySelectorAll(".ot-chk").forEach((chk) => {
      chk.addEventListener("change", (e) => {
        if (e.target.checked) this._otSelected.add(e.target.dataset.key);
        else this._otSelected.delete(e.target.dataset.key);
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-open-energy]").forEach((btn) => {
      btn.addEventListener("click", () => {
        window.history.pushState(null, "", "/config/energy");
        window.dispatchEvent(new CustomEvent("location-changed", { detail: { replace: false } }));
      });
    });
    this.shadowRoot.querySelectorAll("[data-toggle-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cat = btn.dataset.toggleCat;
        if (this._expandedCategories.has(cat)) this._expandedCategories.delete(cat);
        else this._expandedCategories.add(cat);
        this._saveUiState();
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => this._toggleBackupDetails(btn.dataset.toggle));
    });
    this.shadowRoot.querySelectorAll("[data-undo]").forEach((btn) => {
      btn.addEventListener("click", () => this._undoBackup(btn.dataset.undo));
    });
    this.shadowRoot.querySelectorAll("[data-delete]").forEach((btn) => {
      btn.addEventListener("click", () => this._deleteBackup(btn.dataset.delete));
    });
    const form = this.shadowRoot.querySelector("#settings-form");
    if (form) form.addEventListener("submit", (e) => { e.preventDefault(); this._saveSettings(form); });
    const resetBtn = this.shadowRoot.querySelector("#btn-reset-settings");
    if (resetBtn) resetBtn.addEventListener("click", () => this._resetSettings());
    const orphScanBtn = this.shadowRoot.querySelector("#btn-orph-scan");
    if (orphScanBtn) orphScanBtn.addEventListener("click", () => this._scanOrphanedStats());
    const orphExtChk = this.shadowRoot.querySelector("#chk-orph-ext");
    if (orphExtChk) orphExtChk.addEventListener("change", (e) => {
      this._orphIncludeExt = Boolean(e.target.checked);
      if (this._orphScan) this._scanOrphanedStats();
    });
    const orphAllBtn = this.shadowRoot.querySelector("#btn-orph-all");
    if (orphAllBtn) orphAllBtn.addEventListener("click", () => {
      this._orphSelected = new Set((this._orphScan?.items || []).map((i) => String(i.statistic_id)));
      this._render();
    });
    const orphNoneBtn = this.shadowRoot.querySelector("#btn-orph-none");
    if (orphNoneBtn) orphNoneBtn.addEventListener("click", () => {
      this._orphSelected = new Set();
      this._orphAck = false;
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-orph-id]").forEach((chk) => {
      chk.addEventListener("change", (e) => {
        const sid = e.target.dataset.orphId;
        if (e.target.checked) this._orphSelected.add(sid);
        else this._orphSelected.delete(sid);
        this._render();
      });
    });
    const orphAckChk = this.shadowRoot.querySelector("#chk-orph-ack");
    if (orphAckChk) orphAckChk.addEventListener("change", (e) => {
      this._orphAck = Boolean(e.target.checked);
      this._render();
    });
    const orphDelBtn = this.shadowRoot.querySelector("#btn-orph-del");
    if (orphDelBtn) orphDelBtn.addEventListener("click", () => this._deleteOrphanedStats());
    const newFeeBtn = this.shadowRoot.querySelector("#btn-new-fee");
    if (newFeeBtn) newFeeBtn.addEventListener("click", () => this._openFeeForm());
    const cancelFeeBtn = this.shadowRoot.querySelector("#btn-cancel-fee");
    if (cancelFeeBtn) cancelFeeBtn.addEventListener("click", () => { this._feeForm = null; this._render(); });
    const saveFeeBtn = this.shadowRoot.querySelector("#btn-save-fee");
    if (saveFeeBtn) saveFeeBtn.addEventListener("click", () => this._saveBaseFee());
    const feeTypeSel = this.shadowRoot.querySelector("#fee-type");
    if (feeTypeSel) feeTypeSel.addEventListener("change", () => {
      this._syncFeeFormFromDom();
      this._render();
    });
    const addPeriodBtn = this.shadowRoot.querySelector("#btn-add-period");
    if (addPeriodBtn) addPeriodBtn.addEventListener("click", () => {
      this._syncFeeFormFromDom();
      this._feeForm.periods.push({ start: "", end: "", fee: "", billing_cycle: "monthly" });
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-rm-period]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._syncFeeFormFromDom();
        this._feeForm.periods.splice(Number(btn.dataset.rmPeriod), 1);
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-fee-edit]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const found = this._baseFees.find((x) => x.id === btn.dataset.feeEdit);
        if (found) this._openFeeForm(found);
      });
    });
    this.shadowRoot.querySelectorAll("[data-fee-del]").forEach((btn) => {
      btn.addEventListener("click", () => this._deleteBaseFee(btn.dataset.feeDel, btn.dataset.feeName));
    });
    this.shadowRoot.querySelectorAll("[data-fee-preview]").forEach((btn) => {
      btn.addEventListener("click", () => this._runFeeBackfill(btn.dataset.feePreview, true));
    });
    this.shadowRoot.querySelectorAll("[data-fee-write]").forEach((btn) => {
      btn.addEventListener("click", () => this._runFeeBackfill(btn.dataset.feeWrite, false));
    });
    const newCostBtn = this.shadowRoot.querySelector("#btn-new-cost");
    if (newCostBtn) newCostBtn.addEventListener("click", () => this._openCostForm());
    const copyFromFeeBtn = this.shadowRoot.querySelector("#btn-copy-from-fee");
    if (copyFromFeeBtn) copyFromFeeBtn.addEventListener("click", () => {
      this._syncCostFormFromDom();
      const srcMeta = this._costSources.find((s) => s.statistic_id === this._costForm.source_statistic);
      const cat = srcMeta ? srcMeta.category : "";
      const eType = cat === "gas" ? "gas" : cat === "water" ? "water" : cat === "heat" ? "heat" : "electricity";
      const bf = this._baseFees.find((b) => b.energy_type === eType && b.periods?.length) || this._baseFees[0];
      if (!bf || !bf.periods?.length) return;
      this._costForm.periods = bf.periods.map((p, idx) => ({
        start: p.start,
        end: p.end || "",
        price: this._costForm.periods[idx]?.price ?? "",
        use_off_peak: this._costForm.periods[idx]?.use_off_peak ?? false,
        off_peak_price: this._costForm.periods[idx]?.off_peak_price ?? "",
        off_peak_start: this._costForm.periods[idx]?.off_peak_start || "22:00",
        off_peak_end: this._costForm.periods[idx]?.off_peak_end || "06:00",
      }));
      this._showToast(t.costCopiedToast.replace("{n}", String(this._costForm.periods.length)));
      this._render();
    });
    const copyFromCostBtn = this.shadowRoot.querySelector("#btn-copy-from-cost");
    if (copyFromCostBtn) copyFromCostBtn.addEventListener("click", () => {
      this._syncFeeFormFromDom();
      const cp = this._costProfiles.find((p) => {
        const meta = this._costSources.find((s) => s.statistic_id === p.source_statistic);
        const cat = meta ? meta.category : "";
        const eType = cat === "gas" ? "gas" : cat === "water" ? "water" : cat === "heat" ? "heat" : "electricity";
        return eType === this._feeForm.energy_type && p.periods?.length;
      }) || this._costProfiles[0];
      if (!cp || !cp.periods?.length) return;
      this._feeForm.periods = cp.periods.map((p, idx) => ({
        start: p.start,
        end: p.end || "",
        fee: this._feeForm.periods[idx]?.fee ?? "",
        billing_cycle: this._feeForm.periods[idx]?.billing_cycle || "monthly",
      }));
      this._showToast(t.costCopiedToast.replace("{n}", String(this._feeForm.periods.length)));
      this._render();
    });
    const cancelCostBtn = this.shadowRoot.querySelector("#btn-cancel-cost");
    if (cancelCostBtn) cancelCostBtn.addEventListener("click", () => { this._costForm = null; this._render(); });
    const saveCostBtn = this.shadowRoot.querySelector("#btn-save-cost");
    if (saveCostBtn) saveCostBtn.addEventListener("click", () => this._saveCostProfile());
    const addCpBtn = this.shadowRoot.querySelector("#btn-add-cp");
    if (addCpBtn) addCpBtn.addEventListener("click", () => {
      this._syncCostFormFromDom();
      this._costForm.periods.push({
        start: "",
        end: "",
        price: "",
        use_off_peak: false,
        off_peak_price: "",
        off_peak_start: "22:00",
        off_peak_end: "06:00",
      });
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-rm-cp]").forEach((btn) => {
      btn.addEventListener("click", () => {
        this._syncCostFormFromDom();
        this._costForm.periods.splice(Number(btn.dataset.rmCp), 1);
        this._render();
      });
    });
    const costNext1 = this.shadowRoot.querySelector("#btn-cost-next-1");
    if (costNext1) costNext1.addEventListener("click", async () => {
      this._syncCostFormFromDom();
      if (!this._costForm.name.trim()) {
        this._costForm.name = this._sensorName(this._costForm.source_statistic);
      }
      this._costForm.step = 2;
      await this._detectCostRange();
    });
    const costBack2 = this.shadowRoot.querySelector("#btn-cost-back-2");
    if (costBack2) costBack2.addEventListener("click", () => {
      this._syncCostFormFromDom();
      this._costForm.step = 1;
      this._render();
    });
    const costNext2 = this.shadowRoot.querySelector("#btn-cost-next-2");
    if (costNext2) costNext2.addEventListener("click", () => {
      this._syncCostFormFromDom();
      this._costForm.step = 3;
      this._render();
    });
    const costBack3 = this.shadowRoot.querySelector("#btn-cost-back-3");
    if (costBack3) costBack3.addEventListener("click", () => {
      this._syncCostFormFromDom();
      this._costForm.step = 2;
      this._render();
    });
    this.shadowRoot.querySelectorAll('input[name="cost-mode"]').forEach((r) => {
      r.addEventListener("change", () => {
        this._syncCostFormFromDom();
        if (this._costForm.mode === "fix" && this._costForm.range_cutoff === this._costForm.range_start) {
          this._costForm.range_cutoff = "";
        }
        this._render();
      });
    });
    const costSourceSelect = this.shadowRoot.querySelector("#cost-source");
    if (costSourceSelect) costSourceSelect.addEventListener("change", () => {
      this._syncCostFormFromDom();
      this._render();
    });
    this.shadowRoot.querySelectorAll(".cp-use-nt").forEach((chk) => {
      chk.addEventListener("change", () => {
        this._syncCostFormFromDom();
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-cost-edit]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const found = this._costProfiles.find((x) => x.id === btn.dataset.costEdit);
        if (found) this._openCostForm(found);
      });
    });
    this.shadowRoot.querySelectorAll("[data-cost-del]").forEach((btn) => {
      btn.addEventListener("click", () => this._deleteCostProfile(btn.dataset.costDel, btn.dataset.costName));
    });
    this.shadowRoot.querySelectorAll("[data-cost-preview]").forEach((btn) => {
      btn.addEventListener("click", () => this._runCostBackfill(btn.dataset.costPreview, true));
    });
    this.shadowRoot.querySelectorAll("[data-cost-apply]").forEach((btn) => {
      btn.addEventListener("click", () => this._runCostBackfill(btn.dataset.costApply, false));
    });
    this.shadowRoot.querySelectorAll("[data-cost-toggle-months]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cid = btn.dataset.costToggleMonths;
        if (this._costExpandedMonths.has(cid)) this._costExpandedMonths.delete(cid);
        else this._costExpandedMonths.add(cid);
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll(".cost-chk-all").forEach((chk) => {
      const cid = chk.dataset.costId;
      const monthly = this._costPreviews[cid]?.monthly || [];
      const selSet = this._costSelectedMonths[cid] || new Set();
      chk.indeterminate = selSet.size > 0 && selSet.size < monthly.length;
      chk.addEventListener("change", (e) => {
        if (e.target.checked) this._costSelectedMonths[cid] = new Set(monthly.map((m) => m.month));
        else this._costSelectedMonths[cid] = new Set();
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll(".cost-chk-month").forEach((chk) => {
      chk.addEventListener("change", (e) => {
        const cid = e.target.dataset.costId;
        if (!this._costSelectedMonths[cid]) this._costSelectedMonths[cid] = new Set();
        if (e.target.checked) this._costSelectedMonths[cid].add(e.target.dataset.month);
        else this._costSelectedMonths[cid].delete(e.target.dataset.month);
        this._render();
      });
    });
    const dcRange = this.shadowRoot.querySelector("#dc-range");
    if (dcRange) dcRange.addEventListener("change", (e) => {
      this._dcRange = e.target.value;
      this._loadDeviceCosts();
    });
    const dcBaseline = this.shadowRoot.querySelector("#dc-baseline");
    if (dcBaseline) dcBaseline.addEventListener("change", (e) => {
      this._dcBaselineDays = Number(e.target.value) || 90;
      this._loadDeviceCosts();
    });
    const dcFilter = this.shadowRoot.querySelector("#dc-filter");
    if (dcFilter) dcFilter.addEventListener("change", (e) => {
      this._dcFilter = e.target.value;
      this._render();
    });
    const dcView = this.shadowRoot.querySelector("#dc-view");
    if (dcView) dcView.addEventListener("change", (e) => {
      this._dcView = e.target.value;
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-dc-area-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.dcAreaToggle;
        if (this._dcExpandedAreas.has(key)) this._dcExpandedAreas.delete(key);
        else this._dcExpandedAreas.add(key);
        this._render();
      });
    });
    const dcSort = this.shadowRoot.querySelector("#dc-sort");
    if (dcSort) dcSort.addEventListener("change", (e) => {
      this._dcSort = e.target.value;
      this._render();
    });
    const bcAdd = this.shadowRoot.querySelector("#btn-bc-add");
    if (bcAdd) bcAdd.addEventListener("click", () => this._openBillCheckForm(null));
    const bcCancel = this.shadowRoot.querySelector("#btn-bc-cancel");
    if (bcCancel) bcCancel.addEventListener("click", () => {
      this._bcFormOpen = false;
      this._bcEditingId = null;
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-bc-select]").forEach((row) => {
      row.addEventListener("click", (e) => {
        if (e.target.closest("[data-bc-edit]") || e.target.closest("[data-bc-del]")) return;
        this._bcSelectedId = row.dataset.bcSelect;
        this._bcData = this._bcItems.find((x) => x.entry_id === this._bcSelectedId) || null;
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-bc-edit]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const it = this._bcItems.find((x) => x.entry_id === btn.dataset.bcEdit);
        if (it) {
          this._bcSelectedId = it.entry_id;
          this._bcData = it;
          this._openBillCheckForm(it);
        }
      });
    });
    this.shadowRoot.querySelectorAll("[data-bc-del]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        this._deleteBillCheck(btn.dataset.bcDel);
      });
    });
    const bcType = this.shadowRoot.querySelector("#bc-type");
    if (bcType) bcType.addEventListener("change", (e) => {
      this._bcType = e.target.value;
      this._render();
    });
    const bindBcField = (sel, key) => {
      const el = this.shadowRoot.querySelector(sel);
      if (el) el.addEventListener("input", (e) => { this._bcForm[key] = e.target.value; });
    };
    bindBcField("#bc-start", "start");
    bindBcField("#bc-end", "end");
    bindBcField("#bc-prepay", "monthly_prepayment");
    bindBcField("#bc-inv-usage", "invoice_usage");
    bindBcField("#bc-inv-total", "invoice_total");
    bindBcField("#bc-inv-price", "invoice_unit_price");
    bindBcField("#bc-inv-base", "invoice_base_fee_monthly");
    const bcSave = this.shadowRoot.querySelector("#btn-bc-save");
    if (bcSave) bcSave.addEventListener("click", () => this._saveBillCheck());
    const bcToggleInv = this.shadowRoot.querySelector("#btn-bc-toggle-inv");
    if (bcToggleInv) bcToggleInv.addEventListener("click", () => {
      this._bcShowInvoice = !this._bcShowInvoice;
      this._render();
    });
    const tsAdd = this.shadowRoot.querySelector("#btn-ts-add");
    if (tsAdd) tsAdd.addEventListener("click", () => this._openTariffForm(null));
    const tsCancel = this.shadowRoot.querySelector("#btn-ts-cancel");
    if (tsCancel) tsCancel.addEventListener("click", () => {
      this._tsFormOpen = false;
      this._tsEditingId = null;
      this._render();
    });
    this.shadowRoot.querySelectorAll("[data-ts-select]").forEach((row) => {
      row.addEventListener("click", (e) => {
        if (e.target.closest("[data-ts-edit]") || e.target.closest("[data-ts-del]")) return;
        this._tsSelectedId = row.dataset.tsSelect;
        this._tsResult = this._tsItems.find((x) => x.tariff_id === this._tsSelectedId) || null;
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-ts-edit]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const it = this._tsItems.find((x) => x.tariff_id === btn.dataset.tsEdit);
        if (it) {
          this._tsSelectedId = it.tariff_id;
          this._tsResult = it;
          this._openTariffForm(it);
        }
      });
    });
    this.shadowRoot.querySelectorAll("[data-ts-del]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        this._deleteTariffSim(btn.dataset.tsDel);
      });
    });
    const tsType = this.shadowRoot.querySelector("#ts-type");
    if (tsType) tsType.addEventListener("change", (e) => {
      this._tsType = e.target.value;
      this._render();
    });
    const tsRange = this.shadowRoot.querySelector("#ts-range");
    if (tsRange) tsRange.addEventListener("change", (e) => {
      this._loadTariffSimList(e.target.value);
    });
    const bindTsField = (sel, key) => {
      const el = this.shadowRoot.querySelector(sel);
      if (el) el.addEventListener("input", (e) => {
        this._tsForm[key] = e.target.value;
        if (key === "unit_price") {
          const btn = this.shadowRoot.querySelector("#btn-ts-run");
          if (btn) btn.disabled = this._busy || String(this._tsForm.unit_price || "").trim() === "";
        }
      });
    };
    bindTsField("#ts-name", "name");
    bindTsField("#ts-price", "unit_price");
    bindTsField("#ts-base", "base_fee");
    bindTsField("#ts-nt-price", "nt_price");
    bindTsField("#ts-nt-start", "nt_start");
    bindTsField("#ts-nt-end", "nt_end");
    bindTsField("#ts-term", "term_months");
    bindTsField("#ts-bonus", "bonus");
    bindTsField("#ts-valid-from", "valid_from");
    bindTsField("#ts-valid-to", "valid_to");
    const tsIsCurrent = this.shadowRoot.querySelector("#ts-is-current");
    if (tsIsCurrent) tsIsCurrent.addEventListener("change", (e) => {
      this._tsForm.is_current = Boolean(e.target.checked);
      this._render();
    });
    const tsToggleHtNt = this.shadowRoot.querySelector("#btn-ts-toggle-htnt");
    if (tsToggleHtNt) tsToggleHtNt.addEventListener("click", () => {
      this._tsShowHtNt = !this._tsShowHtNt;
      this._render();
    });
    const tsToggleMonthly = this.shadowRoot.querySelector("#btn-ts-toggle-monthly");
    if (tsToggleMonthly) tsToggleMonthly.addEventListener("click", () => {
      this._tsShowMonthly = !this._tsShowMonthly;
      this._render();
    });
    const tsRun = this.shadowRoot.querySelector("#btn-ts-run");
    if (tsRun) tsRun.addEventListener("click", () => this._saveTariffSim());
    const pbAdd = this.shadowRoot.querySelector("#btn-pb-add");
    if (pbAdd) pbAdd.addEventListener("click", () => this._openPaybackForm());
    const pbCancel = this.shadowRoot.querySelector("#btn-pb-cancel");
    if (pbCancel) pbCancel.addEventListener("click", () => { this._pbFormOpen = false; this._pbEditingId = null; this._render(); });
    const pbSave = this.shadowRoot.querySelector("#btn-pb-save");
    if (pbSave) pbSave.addEventListener("click", () => this._savePaybackScenario());
    const pbDev = this.shadowRoot.querySelector("#pb-device");
    if (pbDev) pbDev.addEventListener("change", (e) => {
      this._pbForm.statistic_id = e.target.value;
      if (!this._pbForm.name && e.target.value) {
        const dv = (this._pbData?.devices || []).find((x) => x.statistic_id === e.target.value);
        if (dv) this._pbForm.name = dv.name;
      }
      this._render();
    });
    const bindPb = (sel, key) => {
      const el = this.shadowRoot.querySelector(sel);
      if (el) el.addEventListener("input", (e) => {
        this._pbForm[key] = e.target.value;
        const btn = this.shadowRoot.querySelector("#btn-pb-save");
        if (btn) btn.disabled = this._busy || !this._pbForm.statistic_id || String(this._pbForm.purchase_price || "").trim() === "" || String(this._pbForm.new_yearly_kwh || "").trim() === "";
      });
    };
    bindPb("#pb-name", "name");
    bindPb("#pb-price", "purchase_price");
    bindPb("#pb-new-kwh", "new_yearly_kwh");
    bindPb("#pb-unit-price", "unit_price_override");
    this.shadowRoot.querySelectorAll("[data-pb-quick]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pct = Number(btn.dataset.pbQuick);
        const dv = (this._pbData?.devices || []).find((x) => x.statistic_id === this._pbForm.statistic_id);
        if (dv) {
          this._pbForm.new_yearly_kwh = String(Math.round(dv.yearly_kwh * (1 - pct / 100)));
          this._render();
        }
      });
    });
    this.shadowRoot.querySelectorAll("[data-pb-select]").forEach((row) => {
      row.addEventListener("click", (e) => {
        if (e.target.closest("button")) return;
        this._pbSelectedId = row.dataset.pbSelect;
        this._render();
      });
    });
    this.shadowRoot.querySelectorAll("[data-pb-edit]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        const found = (this._pbData?.scenarios || []).find((x) => x.scenario_id === btn.dataset.pbEdit);
        if (found) this._openPaybackForm(found);
      });
    });
    this.shadowRoot.querySelectorAll("[data-pb-del]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        e.stopPropagation();
        this._deletePaybackScenario(btn.dataset.pbDel);
      });
    });
    const bindPbPv = (sel, key) => {
      const el = this.shadowRoot.querySelector(sel);
      if (el) el.addEventListener("input", (e) => { this._pbPvForm[key] = e.target.value; });
    };
    bindPbPv("#pb-pv-inv", "investment_cost");
    bindPbPv("#pb-pv-sub", "subsidy");
    bindPbPv("#pb-pv-fit", "feed_in_tariff");
    bindPbPv("#pb-pv-comm", "commission_date");
    const pbPvSave = this.shadowRoot.querySelector("#btn-pb-pv-save");
    if (pbPvSave) pbPvSave.addEventListener("click", () => this._savePaybackPv());
    const dcFlat = this.shadowRoot.querySelector("#dc-flat-price");
    if (dcFlat) dcFlat.addEventListener("change", (e) => { this._dcFlatPrice = e.target.value; });
    const dcHide = this.shadowRoot.querySelector("#dc-hide-zero");
    if (dcHide) dcHide.addEventListener("change", (e) => {
      this._dcHideZero = e.target.checked;
      this._render();
    });
    const dcRefresh = this.shadowRoot.querySelector("#btn-dc-refresh");
    if (dcRefresh) dcRefresh.addEventListener("click", () => {
      const fp = this.shadowRoot.querySelector("#dc-flat-price");
      if (fp) this._dcFlatPrice = fp.value;
      this._loadDeviceCosts();
    });
    const dcCsv = this.shadowRoot.querySelector("#btn-dc-csv");
    if (dcCsv) dcCsv.addEventListener("click", () => this._exportDeviceCostsCsv());
    this.shadowRoot.querySelectorAll("[data-dc-toggle]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const sid = btn.dataset.dcToggle;
        if (this._dcExpanded.has(sid)) this._dcExpanded.delete(sid);
        else this._dcExpanded.add(sid);
        this._render();
      });
    });
  }
}

customElements.define("energy-dashboard-toolbox-panel", EnergyDashboardToolboxPanel);
