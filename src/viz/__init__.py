"""
Visualization Modules for Presentation Charts
"""
from .charts_p1 import (
    plot_ranking_changes,
    plot_sector_return_gap,
    plot_sector_correlation_heatmap,
    plot_volume_price_lead_lag,
    plot_sector_dispersion_over_time,
    plot_cumulative_spread,
)
from .charts_p2 import (
    plot_company_ranking_within_sector,
    plot_company_returns_distribution,
    plot_earnings_reaction_by_company,
    plot_financial_ratios_scatter,
)
from .interactive import (
    create_interactive_dashboard,
    deploy_to_github_pages,
)

__all__ = [
    # P1 charts
    "plot_ranking_changes",
    "plot_sector_return_gap",
    "plot_sector_correlation_heatmap",
    "plot_volume_price_lead_lag",
    "plot_sector_dispersion_over_time",
    "plot_cumulative_spread",
    # P2 charts
    "plot_company_ranking_within_sector",
    "plot_company_returns_distribution",
    "plot_earnings_reaction_by_company",
    "plot_financial_ratios_scatter",
    # Interactive
    "create_interactive_dashboard",
    "deploy_to_github_pages",
]