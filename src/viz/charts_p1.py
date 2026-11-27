"""
Presentation 1 Charts — All 9 Questions Visualizations
"""
from __future__ import annotations

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Optional, List, Dict, Any


def plot_ranking_changes(
    ranking_df: pd.DataFrame,
    top_n: int = 20,
    title: str = "Market Cap Ranking Changes Over 2.5 Years",
) -> go.Figure:
    """
    Plot ranking changes: bump chart showing top-N companies over time.

    Args:
        ranking_df: DataFrame with columns ['date', 'stock_code', 'company_name', 'sector', 'market_cap_100mn', 'rank']
        top_n: Number of top companies to show
        title: Chart title

    Returns:
        Plotly figure
    """
    # Filter top N for each date
    ranking_df = ranking_df.copy()
    ranking_df['rank'] = ranking_df.groupby('date')['market_cap_100mn'].rank(ascending=False, method='first').astype(int)

    top_companies = ranking_df[ranking_df['rank'] <= top_n].copy()

    fig = go.Figure()

    # Get unique companies in top N
    companies = top_companies['stock_code'].unique()
    colors = px.colors.qualitative.Set3 + px.colors.qualitative.Pastel

    for i, code in enumerate(companies):
        company_data = top_companies[top_companies['stock_code'] == code].sort_values('date')
        name = company_data['company_name'].iloc[0]
        sector = company_data['sector'].iloc[0]

        fig.add_trace(go.Scatter(
            x=company_data['date'],
            y=company_data['rank'],
            mode='lines+markers',
            name=f"{name} ({sector})",
            line=dict(color=colors[i % len(colors)], width=2),
            marker=dict(size=6),
            hovertemplate=(
                f"<b>{name}</b><br>"
                "Date: %{x}<br>"
                "Rank: %{y}<br>"
                f"Sector: {sector}<br>"
                "<extra></extra>"
            ),
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Market Cap Rank",
        yaxis=dict(autorange="reversed"),  # Rank 1 at top
        hovermode="x unified",
        template="plotly_white",
        height=700,
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=1.01,
            font=dict(size=9),
        ),
    )

    return fig


def plot_sector_return_gap(
    sector_returns: pd.DataFrame,
    title: str = "Sector Return Gap: Cumulative Spread Over Time",
) -> go.Figure:
    """
    Plot the gap between best and worst performing sectors over time.

    Args:
        sector_returns: DataFrame with columns ['date', 'sector', 'cumulative_return']
        title: Chart title

    Returns:
        Plotly figure
    """
    # Compute daily min/max across sectors
    spread_df = sector_returns.groupby('date').agg(
        max_return=('cumulative_return', 'max'),
        min_return=('cumulative_return', 'min'),
    ).reset_index()
    spread_df['spread'] = spread_df['max_return'] - spread_df['min_return']

    # Also get which sectors are max/min
    max_sectors = sector_returns.loc[sector_returns.groupby('date')['cumulative_return'].idxmax()][['date', 'sector']].rename(columns={'sector': 'best_sector'})
    min_sectors = sector_returns.loc[sector_returns.groupby('date')['cumulative_return'].idxmin()][['date', 'sector']].rename(columns={'sector': 'worst_sector'})
    spread_df = spread_df.merge(max_sectors, on='date').merge(min_sectors, on='date')

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=("Cumulative Returns by Sector", "Spread (Best - Worst Sector)"),
        row_heights=[0.7, 0.3],
    )

    # Sector cumulative returns
    sectors = sector_returns['sector'].unique()
    colors = px.colors.qualitative.Set2

    for i, sector in enumerate(sectors):
        sector_data = sector_returns[sector_returns['sector'] == sector].sort_values('date')
        fig.add_trace(
            go.Scatter(
                x=sector_data['date'],
                y=sector_data['cumulative_return'],
                mode='lines',
                name=sector,
                line=dict(color=colors[i % len(colors)], width=1.5),
                hovertemplate=(
                    f"<b>{sector}</b><br>"
                    "Date: %{x}<br>"
                    "Cumulative Return: %{y:.2%}<br>"
                    "<extra></extra>"
                ),
                showlegend=True,
            ),
            row=1, col=1
        )

    # Spread
    fig.add_trace(
        go.Scatter(
            x=spread_df['date'],
            y=spread_df['spread'],
            mode='lines',
            name='Spread',
            line=dict(color='red', width=2),
            fill='tozeroy',
            fillcolor='rgba(255,0,0,0.1)',
            hovertemplate=(
                "Date: %{x}<br>"
                "Spread: %{y:.2%}<br>"
                "Best: %{customdata[0]}<br>"
                "Worst: %{customdata[1]}<br>"
                "<extra></extra>"
            ),
            customdata=spread_df[['best_sector', 'worst_sector']].values,
            showlegend=False,
        ),
        row=2, col=1
    )

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Cumulative Return",
        yaxis2_title="Spread",
        hovermode="x unified",
        template="plotly_white",
        height=800,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=1.01,
            font=dict(size=9),
        ),
    )

    fig.update_yaxes(tickformat=".0%", row=1, col=1)
    fig.update_yaxes(tickformat=".0%", row=2, col=1)

    return fig


def plot_sector_correlation_heatmap(
    correlation_matrix: pd.DataFrame,
    title: str = "Sector Return Correlation Matrix",
) -> go.Figure:
    """
    Plot sector correlation heatmap.

    Args:
        correlation_matrix: Square DataFrame with sectors as index/columns
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = go.Figure(data=go.Heatmap(
        z=correlation_matrix.values,
        x=correlation_matrix.columns,
        y=correlation_matrix.index,
        colorscale='RdBu',
        zmid=0,
        zmin=-1,
        zmax=1,
        text=np.round(correlation_matrix.values, 2),
        texttemplate="%{text}",
        textfont={"size": 12},
        hovertemplate=(
            "Sector X: %{x}<br>"
            "Sector Y: %{y}<br>"
            "Correlation: %{z:.3f}<br>"
            "<extra></extra>"
        ),
    ))

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=600,
        width=700,
        xaxis=dict(side="bottom", tickangle=45),
        yaxis=dict(autorange="reversed"),
    )

    return fig


def plot_volume_price_lead_lag(
    lead_lag_df: pd.DataFrame,
    title: str = "Volume-Price Lead-Lag Analysis",
) -> go.Figure:
    """
    Plot volume spike followed by future returns.

    Args:
        lead_lag_df: DataFrame with columns ['date', 'stock_code', 'volume_zscore', 'return_t1', 'return_t5', 'return_t10', 'return_t20']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Volume Spike → Next Day Return",
            "Volume Spike → 5-Day Return",
            "Volume Spike → 10-Day Return",
            "Volume Spike → 20-Day Return",
        ),
        shared_yaxes=True,
    )

    horizons = ['return_t1', 'return_t5', 'return_t10', 'return_t20']
    horizon_labels = ['1-Day', '5-Day', '10-Day', '20-Day']

    for idx, (horizon, label) in enumerate(zip(horizons, horizon_labels)):
        row = idx // 2 + 1
        col = idx % 2 + 1

        # Bin by volume z-score
        df = lead_lag_df.dropna(subset=['volume_zscore', horizon]).copy()
        df['vol_bin'] = pd.qcut(df['volume_zscore'], q=10, duplicates='drop')

        bin_stats = df.groupby('vol_bin')[horizon].agg(['mean', 'std', 'count']).reset_index()
        bin_stats['vol_bin_center'] = bin_stats['vol_bin'].apply(lambda x: x.mid if hasattr(x, 'mid') else 0)

        fig.add_trace(
            go.Bar(
                x=bin_stats['vol_bin'].astype(str),
                y=bin_stats['mean'],
                error_y=dict(type='data', array=bin_stats['std'] / np.sqrt(bin_stats['count']), visible=True),
                name=f'{label} Return',
                marker_color=px.colors.qualitative.Set1[idx],
                hovertemplate=(
                    f"Volume Bin: %{{x}}<br>"
                    f"{label} Return: %{{y:.4f}}<br>"
                    "Count: %{customdata}<br>"
                    "<extra></extra>"
                ),
                customdata=bin_stats['count'],
                showlegend=False,
            ),
            row=row, col=col
        )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=700,
    )

    fig.update_xaxes(tickangle=45)
    fig.update_yaxes(tickformat=".1%")

    return fig


def plot_sector_dispersion_over_time(
    dispersion_df: pd.DataFrame,
    title: str = "Sector Return Dispersion Over Time",
) -> go.Figure:
    """
    Plot sector return dispersion (cross-sectional std) over time.

    Args:
        dispersion_df: DataFrame with columns ['date', 'dispersion', 'sector'] or ['date', 'sector_dispersion']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    if 'sector' in dispersion_df.columns:
        # Multiple sectors
        for sector in dispersion_df['sector'].unique():
            sector_data = dispersion_df[dispersion_df['sector'] == sector].sort_values('date')
            fig.add_trace(go.Scatter(
                x=sector_data['date'],
                y=sector_data['dispersion'],
                mode='lines',
                name=sector,
                line=dict(width=1.5),
            ))
    else:
        # Single series
        fig.add_trace(go.Scatter(
            x=dispersion_df['date'],
            y=dispersion_df['dispersion'] if 'dispersion' in dispersion_df.columns else dispersion_df['sector_dispersion'],
            mode='lines',
            name='Sector Dispersion',
            line=dict(color='blue', width=2),
            fill='tozeroy',
            fillcolor='rgba(0,0,255,0.1)',
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Cross-Sectional Std Dev of Returns",
        template="plotly_white",
        height=500,
        hovermode="x unified",
    )

    fig.update_yaxes(tickformat=".2%")

    return fig


def plot_cumulative_spread(
    spread_df: pd.DataFrame,
    title: str = "Cumulative Spread: Top vs Bottom Sectors",
) -> go.Figure:
    """
    Plot cumulative spread between top and bottom performing sectors.

    Args:
        spread_df: DataFrame with columns ['date', 'spread', 'top_sector', 'bottom_sector']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=spread_df['date'],
        y=spread_df['spread'],
        mode='lines',
        name='Cumulative Spread',
        line=dict(color='purple', width=2),
        fill='tozeroy',
        fillcolor='rgba(128,0,128,0.1)',
        hovertemplate=(
            "Date: %{x}<br>"
            "Spread: %{y:.2%}<br>"
            "Top: %{customdata[0]}<br>"
            "Bottom: %{customdata[1]}<br>"
            "<extra></extra>"
        ),
        customdata=spread_df[['top_sector', 'bottom_sector']].values if 'top_sector' in spread_df.columns else None,
    ))

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Cumulative Return Spread",
        template="plotly_white",
        height=500,
        hovermode="x unified",
    )

    fig.update_yaxes(tickformat=".0%")

    return fig


def plot_earnings_reaction_timing(
    reaction_df: pd.DataFrame,
    title: str = "Earnings Reaction: Cumulative Abnormal Return Over Days",
) -> go.Figure:
    """
    Plot earnings announcement reaction over event window.

    Args:
        reaction_df: DataFrame with columns ['days_from_announcement', 'cumulative_abnormal_return', 'sector'] or aggregated
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    if 'sector' in reaction_df.columns:
        for sector in reaction_df['sector'].unique():
            sector_data = reaction_df[reaction_df['sector'] == sector].sort_values('days_from_announcement')
            fig.add_trace(go.Scatter(
                x=sector_data['days_from_announcement'],
                y=sector_data['cumulative_abnormal_return'],
                mode='lines+markers',
                name=sector,
                line=dict(width=2),
            ))
    else:
        fig.add_trace(go.Scatter(
            x=reaction_df['days_from_announcement'],
            y=reaction_df['cumulative_abnormal_return'],
            mode='lines+markers',
            name='Market Average',
            line=dict(color='blue', width=3),
            fill='tozeroy',
            fillcolor='rgba(0,0,255,0.1)',
        ))

    # Add vertical line at announcement day
    fig.add_vline(x=0, line_dash="dash", line_color="red", annotation_text="Announcement")

    fig.update_layout(
        title=title,
        xaxis_title="Days from Earnings Announcement",
        yaxis_title="Cumulative Abnormal Return",
        template="plotly_white",
        height=500,
        hovermode="x unified",
    )

    fig.update_yaxes(tickformat=".1%")

    return fig


def plot_estimate_errors_by_sector(
    error_df: pd.DataFrame,
    title: str = "Estimate Errors by Sector (Beat/Miss/In-line)",
) -> go.Figure:
    """
    Plot distribution of estimate errors by sector.

    Args:
        error_df: DataFrame with columns ['sector', 'estimate_error', 'beat_miss', 'date']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = go.Figure()

    # Box plot by sector
    for sector in error_df['sector'].unique():
        sector_data = error_df[error_df['sector'] == sector]
        fig.add_trace(go.Box(
            y=sector_data['estimate_error'],
            name=sector,
            boxpoints='outliers',
            marker_color=px.colors.qualitative.Set2[list(error_df['sector'].unique()).index(sector) % 8],
        ))

    fig.add_hline(y=0, line_dash="dash", line_color="black")

    fig.update_layout(
        title=title,
        xaxis_title="Sector",
        yaxis_title="Estimate Error (Actual - Estimate) / |Estimate|",
        template="plotly_white",
        height=600,
    )

    fig.update_yaxes(tickformat=".0%")
    fig.update_xaxes(tickangle=45)

    return fig


def plot_debt_vs_volatility(
    debt_vol_df: pd.DataFrame,
    title: str = "Debt Ratio vs Return Volatility by Sector",
) -> go.Figure:
    """
    Scatter plot of debt ratio vs return volatility.

    Args:
        debt_vol_df: DataFrame with columns ['sector', 'debt_ratio', 'return_volatility', 'company_name', 'market_cap_100mn']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = px.scatter(
        debt_vol_df,
        x='debt_ratio',
        y='return_volatility',
        color='sector',
        size='market_cap_100mn',
        hover_name='company_name',
        hover_data={'sector': True, 'debt_ratio': ':.2f', 'return_volatility': ':.2%', 'market_cap_100mn': ':,.0f'},
        title=title,
        labels={
            'debt_ratio': 'Debt Ratio',
            'return_volatility': 'Return Volatility (Annualized)',
            'sector': 'Sector',
            'market_cap_100mn': 'Market Cap (100M KRW)',
        },
        template="plotly_white",
        size_max=30,
    )

    # Add trendline
    from scipy import stats
    if len(debt_vol_df) > 2:
        slope, intercept, r_value, p_value, std_err = stats.linregress(
            debt_vol_df['debt_ratio'].dropna(),
            debt_vol_df['return_volatility'].dropna()
        )
        x_range = np.linspace(debt_vol_df['debt_ratio'].min(), debt_vol_df['debt_ratio'].max(), 100)
        fig.add_trace(go.Scatter(
            x=x_range,
            y=slope * x_range + intercept,
            mode='lines',
            name=f'Trend (R²={r_value**2:.3f})',
            line=dict(color='black', dash='dash', width=1),
        ))

    fig.update_layout(height=600)
    fig.update_yaxes(tickformat=".0%")
    fig.update_xaxes(tickformat=".0%")

    return fig


def plot_pbr_under1_outcomes(
    pbr_df: pd.DataFrame,
    title: str = "PBR < 1 Companies: 2.5 Year Outcomes",
) -> go.Figure:
    """
    Plot outcomes for companies with PBR < 1.

    Args:
        pbr_df: DataFrame with columns ['stock_code', 'company_name', 'sector', 'pbr_start', 'cumulative_return', 'pbr_end', 'survived']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=("Cumulative Return Distribution", "PBR Change: Start vs End"),
        horizontal_spacing=0.12,
    )

    # Return distribution
    colors = {'survived': 'green', 'delisted': 'red'}

    for survived in pbr_df['survived'].unique():
        subset = pbr_df[pbr_df['survived'] == survived]
        fig.add_trace(
            go.Histogram(
                x=subset['cumulative_return'],
                name=f"{'Survived' if survived else 'Delisted'}",
                marker_color=colors.get(survived, 'gray'),
                opacity=0.7,
                nbinsx=30,
            ),
            row=1, col=1
        )

    # PBR start vs end
    fig.add_trace(
        go.Scatter(
            x=pbr_df['pbr_start'],
            y=pbr_df['pbr_end'],
            mode='markers',
            marker=dict(
                size=8,
                color=pbr_df['cumulative_return'],
                colorscale='RdYlGn',
                showscale=True,
                colorbar=dict(title="Cumulative Return"),
            ),
            text=pbr_df['company_name'],
            hovertemplate=(
                "<b>%{text}</b><br>"
                "PBR Start: %{x:.2f}<br>"
                "PBR End: %{y:.2f}<br>"
                "Return: %{marker.color:.1%}<br>"
                "<extra></extra>"
            ),
            showlegend=False,
        ),
        row=1, col=2
    )

    # Diagonal line
    max_pbr = max(pbr_df['pbr_start'].max(), pbr_df['pbr_end'].max())
    fig.add_trace(
        go.Scatter(
            x=[0, max_pbr],
            y=[0, max_pbr],
            mode='lines',
            line=dict(dash='dash', color='gray'),
            showlegend=False,
        ),
        row=1, col=2
    )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=500,
        bargap=0.1,
    )

    fig.update_xaxes(title_text="Cumulative Return", tickformat=".0%", row=1, col=1)
    fig.update_yaxes(title_text="Count", row=1, col=1)
    fig.update_xaxes(title_text="PBR at Start", row=1, col=2)
    fig.update_yaxes(title_text="PBR at End", row=1, col=2)

    return fig


def plot_margin_vs_return(
    margin_return_df: pd.DataFrame,
    title: str = "Operating Margin vs Stock Return by Sector",
) -> go.Figure:
    """
    Scatter plot of operating margin vs cumulative return.

    Args:
        margin_return_df: DataFrame with columns ['sector', 'operating_margin', 'cumulative_return', 'company_name', 'market_cap_100mn']
        title: Chart title

    Returns:
        Plotly figure
    """
    fig = px.scatter(
        margin_return_df,
        x='operating_margin',
        y='cumulative_return',
        color='sector',
        size='market_cap_100mn',
        hover_name='company_name',
        hover_data={'sector': True, 'operating_margin': ':.1%', 'cumulative_return': ':.1%', 'market_cap_100mn': ':,.0f'},
        title=title,
        labels={
            'operating_margin': 'Average Operating Margin',
            'cumulative_return': 'Cumulative Return (2.5 Years)',
            'sector': 'Sector',
            'market_cap_100mn': 'Market Cap (100M KRW)',
        },
        template="plotly_white",
        size_max=30,
    )

    # Add trendline
    from scipy import stats
    if len(margin_return_df) > 2:
        slope, intercept, r_value, p_value, std_err = stats.linregress(
            margin_return_df['operating_margin'].dropna(),
            margin_return_df['cumulative_return'].dropna()
        )
        x_range = np.linspace(margin_return_df['operating_margin'].min(), margin_return_df['operating_margin'].max(), 100)
        fig.add_trace(go.Scatter(
            x=x_range,
            y=slope * x_range + intercept,
            mode='lines',
            name=f'Trend (R²={r_value**2:.3f})',
            line=dict(color='black', dash='dash', width=1),
        ))

    fig.update_layout(height=600)
    fig.update_yaxes(tickformat=".0%")
    fig.update_xaxes(tickformat=".0%")

    return fig


# ============================================================
# Main chart generation function for Presentation 1
# ============================================================

def generate_all_p1_charts(
    processed_data: Dict[str, pd.DataFrame],
    output_dir: str = "slides/presentation1",
) -> Dict[str, go.Figure]:
    """
    Generate all Presentation 1 charts from processed data.

    Args:
        processed_data: Dictionary with keys:
            - 'ranking': ranking changes DataFrame
            - 'sector_returns': sector cumulative returns
            - 'sector_correlation': correlation matrix
            - 'volume_price': volume-price lead-lag DataFrame
            - 'sector_dispersion': dispersion DataFrame
            - 'cumulative_spread': spread DataFrame
            - 'earnings_reaction': earnings reaction DataFrame
            - 'estimate_errors': estimate errors DataFrame
            - 'debt_volatility': debt vs volatility DataFrame
            - 'pbr_under1': PBR < 1 outcomes DataFrame
            - 'margin_return': margin vs return DataFrame
        output_dir: Directory to save charts

    Returns:
        Dictionary of chart names to figures
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    charts = {}

    # Q1: Ranking changes
    if 'ranking' in processed_data:
        charts['q1_ranking'] = plot_ranking_changes(processed_data['ranking'])
        charts['q1_ranking'].write_html(f"{output_dir}/q1_ranking_changes.html")

    # Q2: Sector return gap
    if 'sector_returns' in processed_data:
        charts['q2_gap'] = plot_sector_return_gap(processed_data['sector_returns'])
        charts['q2_gap'].write_html(f"{output_dir}/q2_sector_gap.html")
        # Also dispersion and spread
        if 'sector_dispersion' in processed_data:
            charts['q2_dispersion'] = plot_sector_dispersion_over_time(processed_data['sector_dispersion'])
            charts['q2_dispersion'].write_html(f"{output_dir}/q2_dispersion.html")
        if 'cumulative_spread' in processed_data:
            charts['q2_spread'] = plot_cumulative_spread(processed_data['cumulative_spread'])
            charts['q2_spread'].write_html(f"{output_dir}/q2_spread.html")

    # Q3: Sector correlation
    if 'sector_correlation' in processed_data:
        charts['q3_correlation'] = plot_sector_correlation_heatmap(processed_data['sector_correlation'])
        charts['q3_correlation'].write_html(f"{output_dir}/q3_correlation.html")

    # Q4: Volume-price
    if 'volume_price' in processed_data:
        charts['q4_volume_price'] = plot_volume_price_lead_lag(processed_data['volume_price'])
        charts['q4_volume_price'].write_html(f"{output_dir}/q4_volume_price.html")

    # Q5: Margin vs return
    if 'margin_return' in processed_data:
        charts['q5_margin'] = plot_margin_vs_return(processed_data['margin_return'])
        charts['q5_margin'].write_html(f"{output_dir}/q5_margin_return.html")

    # Q6: Earnings reaction
    if 'earnings_reaction' in processed_data:
        charts['q6_earnings'] = plot_earnings_reaction_timing(processed_data['earnings_reaction'])
        charts['q6_earnings'].write_html(f"{output_dir}/q6_earnings_reaction.html")

    # Q7: Estimate errors
    if 'estimate_errors' in processed_data:
        charts['q7_estimates'] = plot_estimate_errors_by_sector(processed_data['estimate_errors'])
        charts['q7_estimates'].write_html(f"{output_dir}/q7_estimate_errors.html")

    # Q8: Debt vs volatility
    if 'debt_volatility' in processed_data:
        charts['q8_debt'] = plot_debt_vs_volatility(processed_data['debt_volatility'])
        charts['q8_debt'].write_html(f"{output_dir}/q8_debt_volatility.html")

    # Q9: PBR < 1
    if 'pbr_under1' in processed_data:
        charts['q9_pbr'] = plot_pbr_under1_outcomes(processed_data['pbr_under1'])
        charts['q9_pbr'].write_html(f"{output_dir}/q9_pbr_under1.html")

    print(f"Generated {len(charts)} charts in {output_dir}")
    return charts


if __name__ == "__main__":
    # Quick test with dummy data
    import pandas as pd
    import numpy as np

    # Test ranking chart
    dates = pd.date_range('2022-07-01', '2024-12-31', freq='ME')
    companies = ['005930', '000660', '035420', '005380', '051910']
    names = ['Samsung', 'SK Hynix', 'NAVER', 'Hyundai', 'LG Chem']
    sectors = ['Semiconductor', 'Semiconductor', 'Internet', 'Auto', 'Battery']

    rows = []
    for d in dates:
        for c, n, s in zip(companies, names, sectors):
            rows.append({
                'date': d,
                'stock_code': c,
                'company_name': n,
                'sector': s,
                'market_cap_100mn': np.random.uniform(100, 5000),
            })
    df = pd.DataFrame(rows)
    fig = plot_ranking_changes(df)
    fig.show()