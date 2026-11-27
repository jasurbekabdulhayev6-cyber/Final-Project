"""
Compute Modules for 9 Questions Analysis
"""
from .returns import (
    compute_daily_returns,
    compute_sector_returns,
    compute_cumulative_returns,
    compute_company_cumulative_returns,
    compute_ranking_changes,
    compute_market_return,
    ReturnConfig,
)
from .sector_stats import (
    compute_sector_dispersion,
    compute_cumulative_spread,
    sectors_accounting_for_gap,
    compute_sector_correlation,
    compute_rolling_sector_correlation,
    correlation_on_extreme_days,
)
from .volume_price import (
    detect_volume_spikes,
    analyze_volume_price_lead_lag,
    volume_spike_return_analysis,
    volume_price_cross_correlation,
)
from .earnings_analysis import (
    compute_earnings_reaction,
    compute_estimate_errors,
    sector_estimate_error_summary,
    analyze_estimate_revisions,
    earnings_reaction_by_beat_miss,
    EarningsConfig,
)
from .financial_ratios import (
    prepare_financial_panel,
    analyze_margin_vs_return,
    analyze_debt_vs_volatility,
    analyze_pbr_under1,
    pbr_under1_deep_dive,
    financial_ratio_cross_section,
    FinancialConfig,
)
from .uncertainty import (
    sensitivity_analysis,
    definition_sensitivity,
    definition_note_template,
    generate_all_definition_notes,
    SensitivityResult,
)

__all__ = [
    # Returns & ranking
    "compute_daily_returns",
    "compute_sector_returns",
    "compute_cumulative_returns",
    "compute_company_cumulative_returns",
    "compute_ranking_changes",
    "compute_market_return",
    "ReturnConfig",
    # Sector stats
    "compute_sector_dispersion",
    "compute_cumulative_spread",
    "sectors_accounting_for_gap",
    "compute_sector_correlation",
    "compute_rolling_sector_correlation",
    "correlation_on_extreme_days",
    # Volume-price
    "detect_volume_spikes",
    "analyze_volume_price_lead_lag",
    "volume_spike_return_analysis",
    "volume_price_cross_correlation",
    # Earnings
    "compute_earnings_reaction",
    "compute_estimate_errors",
    "sector_estimate_error_summary",
    "analyze_estimate_revisions",
    "earnings_reaction_by_beat_miss",
    "EarningsConfig",
    # Financial ratios
    "prepare_financial_panel",
    "analyze_margin_vs_return",
    "analyze_debt_vs_volatility",
    "analyze_pbr_under1",
    "pbr_under1_deep_dive",
    "financial_ratio_cross_section",
    "FinancialConfig",
    # Uncertainty
    "sensitivity_analysis",
    "definition_sensitivity",
    "definition_note_template",
    "generate_all_definition_notes",
    "SensitivityResult",
]