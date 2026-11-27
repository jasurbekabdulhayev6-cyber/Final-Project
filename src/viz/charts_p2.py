"""
Presentation 2 Charts — Single Sector Deep Dive
"""
from __future__ import annotations

import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Optional, List, Dict, Any


def plot_company_ranking_within_sector(
    sector_ranking_df: pd.DataFrame,
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Plot company ranking changes within a single sector (bump chart).

    Args:
        sector_ranking_df: DataFrame with columns ['date', 'stock_code', 'company_name', 'market_cap_100mn', 'rank']
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector: Company Market Cap Ranking Changes"

    # Filter top companies in sector
    sector_ranking_df = sector_ranking_df.copy()
    sector_ranking_df['rank'] = sector_ranking_df.groupby('date')['market_cap_100mn'].rank(ascending=False, method='first').astype(int)

    companies = sector_ranking_df['stock_code'].unique()
    colors = px.colors.qualitative.Set3 + px.colors.qualitative.Pastel + px.colors.qualitative.Dark2

    fig = go.Figure()

    for i, code in enumerate(companies):
        company_data = sector_ranking_df[sector_ranking_df['stock_code'] == code].sort_values('date')
        name = company_data['company_name'].iloc[0]

        fig.add_trace(go.Scatter(
            x=company_data['date'],
            y=company_data['rank'],
            mode='lines+markers',
            name=name,
            line=dict(color=colors[i % len(colors)], width=2.5),
            marker=dict(size=7),
            hovertemplate=(
                f"<b>{name}</b><br>"
                "Date: %{x}<br>"
                "Rank in Sector: %{y}<br>"
                "Market Cap: %{customdata:,.0f} (100M KRW)<br>"
                "<extra></extra>"
            ),
            customdata=company_data['market_cap_100mn'],
        ))

    fig.update_layout(
        title=title,
        xaxis_title="Date",
        yaxis_title="Rank Within Sector",
        yaxis=dict(autorange="reversed"),
        hovermode="x unified",
        template="plotly_white",
        height=700,
        showlegend=True,
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=1.01,
            font=dict(size=10),
        ),
    )

    return fig


def plot_company_returns_distribution(
    sector_returns_df: pd.DataFrame,
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Plot distribution of company returns within a sector.

    Args:
        sector_returns_df: DataFrame with columns ['stock_code', 'company_name', 'cumulative_return', 'annualized_return', 'volatility', 'sector_rank_start', 'sector_rank_end']
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector: Company Cumulative Returns Distribution"

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=(
            "Cumulative Return Distribution",
            "Return vs Volatility (Risk-Return)",
            "Sector Rank Change: Start vs End",
            "Annualized Return by Company",
        ),
        specs=[
            [{"type": "histogram"}, {"type": "scatter"}],
            [{"type": "scatter"}, {"type": "bar"}],
        ],
        horizontal_spacing=0.1,
        vertical_spacing=0.15,
    )

    # 1. Histogram of cumulative returns
    fig.add_trace(
        go.Histogram(
            x=sector_returns_df['cumulative_return'],
            nbinsx=20,
            name='Cumulative Return',
            marker_color='steelblue',
            opacity=0.7,
            hovertemplate="Return: %{x:.1%}<br>Count: %{y}<extra></extra>",
        ),
        row=1, col=1
    )

    # 2. Risk-return scatter
    fig.add_trace(
        go.Scatter(
            x=sector_returns_df['volatility'],
            y=sector_returns_df['cumulative_return'],
            mode='markers+text',
            text=sector_returns_df['company_name'],
            textposition='top center',
            textfont=dict(size=8),
            marker=dict(
                size=12,
                color=sector_returns_df['cumulative_return'],
                colorscale='RdYlGn',
                showscale=True,
                colorbar=dict(title="Cumulative Return", x=0.45),
            ),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Volatility: %{x:.1%}<br>"
                "Return: %{y:.1%}<br>"
                "<extra></extra>"
            ),
            name='Companies',
            showlegend=False,
        ),
        row=1, col=2
    )

    # 3. Rank change
    fig.add_trace(
        go.Scatter(
            x=sector_returns_df['sector_rank_start'],
            y=sector_returns_df['sector_rank_end'],
            mode='markers+text',
            text=sector_returns_df['company_name'],
            textposition='top center',
            textfont=dict(size=8),
            marker=dict(size=12, color='purple'),
            hovertemplate=(
                "<b>%{text}</b><br>"
                "Start Rank: %{x}<br>"
                "End Rank: %{y}<br>"
                "<extra></extra>"
            ),
            name='Rank Change',
            showlegend=False,
        ),
        row=2, col=1
    )

    # Diagonal line for rank change
    max_rank = max(sector_returns_df['sector_rank_start'].max(), sector_returns_df['sector_rank_end'].max())
    fig.add_trace(
        go.Scatter(
            x=[1, max_rank],
            y=[1, max_rank],
            mode='lines',
            line=dict(dash='dash', color='gray', width=1),
            showlegend=False,
        ),
        row=2, col=1
    )

    # 4. Annualized return bar chart
    sorted_df = sector_returns_df.sort_values('annualized_return', ascending=True)
    fig.add_trace(
        go.Bar(
            y=sorted_df['company_name'],
            x=sorted_df['annualized_return'],
            orientation='h',
            marker_color=sorted_df['annualized_return'],
            colorscale='RdYlGn',
            hovertemplate="%{y}: %{x:.1%}<extra></extra>",
            name='Annualized Return',
            showlegend=False,
        ),
        row=2, col=2
    )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=900,
        showlegend=False,
    )

    fig.update_xaxes(tickformat=".0%", row=1, col=1)
    fig.update_xaxes(tickformat=".0%", title="Volatility (Annualized)", row=1, col=2)
    fig.update_yaxes(tickformat=".0%", title="Cumulative Return", row=1, col=2)
    fig.update_xaxes(title="Sector Rank at Start", row=2, col=1)
    fig.update_yaxes(title="Sector Rank at End", row=2, col=1)
    fig.update_xaxes(tickformat=".0%", title="Annualized Return", row=2, col=2)

    return fig


def plot_earnings_reaction_by_company(
    earnings_reaction_df: pd.DataFrame,
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Plot earnings reaction curves for each company in sector.

    Args:
        earnings_reaction_df: DataFrame with columns ['company_name', 'days_from_announcement', 'cumulative_abnormal_return', 'beat_miss']
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector: Earnings Reaction by Company"

    fig = make_subplots(
        rows=1, cols=2,
        subplot_titles=(
            "Cumulative Abnormal Return by Days from Announcement",
            "Beat vs Miss: Reaction Magnitude",
        ),
        horizontal_spacing=0.12,
    )

    companies = earnings_reaction_df['company_name'].unique()
    colors = px.colors.qualitative.Set3 + px.colors.qualitative.Pastel

    # Left: All companies reaction curves
    for i, company in enumerate(companies):
        company_data = earnings_reaction_df[earnings_reaction_df['company_name'] == company].sort_values('days_from_announcement')
        fig.add_trace(
            go.Scatter(
                x=company_data['days_from_announcement'],
                y=company_data['cumulative_abnormal_return'],
                mode='lines+markers',
                name=company,
                line=dict(color=colors[i % len(colors)], width=2),
                marker=dict(size=5),
                hovertemplate=(
                    f"<b>{company}</b><br>"
                    "Days: %{x}<br>"
                    "CAR: %{y:.2%}<br>"
                    "<extra></extra>"
                ),
                showlegend=True,
            ),
            row=1, col=1
        )

    fig.add_vline(x=0, line_dash="dash", line_color="red", row=1, col=1)

    # Right: Beat vs Miss comparison
    if 'beat_miss' in earnings_reaction_df.columns:
        beat_data = earnings_reaction_df[earnings_reaction_df['beat_miss'] == 'beat']
        miss_data = earnings_reaction_df[earnings_reaction_df['beat_miss'] == 'miss']
        inline_data = earnings_reaction_df[earnings_reaction_df['beat_miss'] == 'in_line']

        for label, data, color in [
            ('Beat', beat_data, 'green'),
            ('Miss', miss_data, 'red'),
            ('In-line', inline_data, 'gray'),
        ]:
            if len(data) > 0:
                avg_curve = data.groupby('days_from_announcement')['cumulative_abnormal_return'].mean().reset_index()
                fig.add_trace(
                    go.Scatter(
                        x=avg_curve['days_from_announcement'],
                        y=avg_curve['cumulative_abnormal_return'],
                        mode='lines+markers',
                        name=f'{label} (avg)',
                        line=dict(color=color, width=3),
                        marker=dict(size=8),
                        hovertemplate=(
                            f"{label} Average<br>"
                            "Days: %{x}<br>"
                            "CAR: %{y:.2%}<br>"
                            "<extra></extra>"
                        ),
                        showlegend=True,
                    ),
                    row=1, col=2
                )

    fig.add_vline(x=0, line_dash="dash", line_color="red", row=1, col=2)

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=600,
        hovermode="x unified",
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=1.01,
        ),
    )

    fig.update_xaxes(title="Days from Announcement", row=1, col=1)
    fig.update_yaxes(title="Cumulative Abnormal Return", tickformat=".1%", row=1, col=1)
    fig.update_xaxes(title="Days from Announcement", row=1, col=2)
    fig.update_yaxes(title="Cumulative Abnormal Return", tickformat=".1%", row=1, col=2)

    return fig


def plot_financial_ratios_scatter(
    financial_df: pd.DataFrame,
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Multi-panel scatter plots of financial ratios vs returns.

    Args:
        financial_df: DataFrame with columns ['company_name', 'operating_margin', 'debt_ratio', 'roe', 'pbr', 'cumulative_return', 'market_cap_100mn']
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector: Financial Ratios vs Returns"

    ratios = [
        ('operating_margin', 'Operating Margin', '.1%'),
        ('debt_ratio', 'Debt Ratio', '.1%'),
        ('roe', 'ROE', '.1%'),
        ('pbr', 'PBR', '.2f'),
    ]

    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=[f"{name} vs Cumulative Return" for _, name, _ in ratios],
        horizontal_spacing=0.1,
        vertical_spacing=0.15,
    )

    for idx, (col, name, fmt) in enumerate(ratios):
        row = idx // 2 + 1
        col_idx = idx % 2 + 1

        df_clean = financial_df.dropna(subset=[col, 'cumulative_return'])
        if len(df_clean) == 0:
            continue

        fig.add_trace(
            go.Scatter(
                x=df_clean[col],
                y=df_clean['cumulative_return'],
                mode='markers+text',
                text=df_clean['company_name'],
                textposition='top center',
                textfont=dict(size=8),
                marker=dict(
                    size=12,
                    color=df_clean['cumulative_return'],
                    colorscale='RdYlGn',
                    showscale=(idx == 0),
                    colorbar=dict(title="Cumulative Return", x=1.02) if idx == 0 else None,
                ),
                hovertemplate=(
                    "<b>%{text}</b><br>"
                    f"{name}: %{{x:{fmt}}}<br>"
                    "Return: %{y:.1%}<br>"
                    "<extra></extra>"
                ),
                name=name,
                showlegend=False,
            ),
            row=row, col=col_idx
        )

        # Trendline
        from scipy import stats
        if len(df_clean) > 2:
            slope, intercept, r_value, p_value, std_err = stats.linregress(
                df_clean[col].dropna(),
                df_clean['cumulative_return'].dropna()
            )
            x_range = np.linspace(df_clean[col].min(), df_clean[col].max(), 100)
            fig.add_trace(
                go.Scatter(
                    x=x_range,
                    y=slope * x_range + intercept,
                    mode='lines',
                    name=f'Trend (R²={r_value**2:.3f})',
                    line=dict(color='black', dash='dash', width=1),
                    showlegend=(idx == 0),
                    legendgroup='trend',
                ),
                row=row, col=col_idx
            )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=800,
        showlegend=True,
    )

    # Update axes formats
    fig.update_xaxes(tickformat=".0%", title="Operating Margin", row=1, col=1)
    fig.update_yaxes(tickformat=".0%", title="Cumulative Return", row=1, col=1)
    fig.update_xaxes(tickformat=".0%", title="Debt Ratio", row=1, col=2)
    fig.update_yaxes(tickformat=".0%", row=1, col=2)
    fig.update_xaxes(tickformat=".0%", title="ROE", row=2, col=1)
    fig.update_yaxes(tickformat=".0%", title="Cumulative Return", row=2, col=1)
    fig.update_xaxes(title="PBR", row=2, col=2)
    fig.update_yaxes(tickformat=".0%", row=2, col=2)

    return fig


def plot_sector_vs_market(
    sector_market_df: pd.DataFrame,
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Plot sector cumulative return vs market (KOSPI/KOSDAQ) benchmark.

    Args:
        sector_market_df: DataFrame with columns ['date', 'sector_return', 'market_return', 'excess_return']
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector vs Market Benchmark"

    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        subplot_titles=("Cumulative Returns", "Excess Return (Sector - Market)"),
        row_heights=[0.7, 0.3],
    )

    fig.add_trace(
        go.Scatter(
            x=sector_market_df['date'],
            y=sector_market_df['sector_return'],
            mode='lines',
            name=f'{sector_name} Sector',
            line=dict(color='blue', width=2),
            hovertemplate="Date: %{x}<br>Sector Return: %{y:.1%}<extra></extra>",
        ),
        row=1, col=1
    )

    fig.add_trace(
        go.Scatter(
            x=sector_market_df['date'],
            y=sector_market_df['market_return'],
            mode='lines',
            name='Market (KOSPI)',
            line=dict(color='gray', width=1.5, dash='dot'),
            hovertemplate="Date: %{x}<br>Market Return: %{y:.1%}<extra></extra>",
        ),
        row=1, col=1
    )

    fig.add_trace(
        go.Scatter(
            x=sector_market_df['date'],
            y=sector_market_df['excess_return'],
            mode='lines',
            name='Excess Return',
            line=dict(color='green', width=2),
            fill='tozeroy',
            fillcolor='rgba(0,128,0,0.1)',
            hovertemplate="Date: %{x}<br>Excess: %{y:.1%}<extra></extra>",
        ),
        row=2, col=1
    )

    fig.add_hline(y=0, line_dash="dash", line_color="black", row=2, col=1)

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=700,
        hovermode="x unified",
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="left",
            x=0.01,
        ),
    )

    fig.update_yaxes(tickformat=".0%", row=1, col=1)
    fig.update_yaxes(tickformat=".0%", row=2, col=1)

    return fig


def plot_industry_report_comparison(
    comparison_df: pd.DataFrame,
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Compare data-driven findings vs industry report claims.

    Args:
        comparison_df: DataFrame with columns ['metric', 'data_finding', 'report_claim', 'agreement']
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector: Data vs Industry Reports"

    fig = go.Figure()

    # Create a table-like visualization
    metrics = comparison_df['metric'].tolist()
    data_vals = comparison_df['data_finding'].tolist()
    report_vals = comparison_df['report_claim'].tolist()
    agreements = comparison_df['agreement'].tolist()

    colors = ['green' if a == 'Agree' else 'red' if a == 'Disagree' else 'orange' for a in agreements]

    fig.add_trace(go.Bar(
        y=metrics,
        x=data_vals,
        orientation='h',
        name='Data Finding',
        marker_color='steelblue',
        opacity=0.7,
        hovertemplate="Metric: %{y}<br>Data: %{x}<extra></extra>",
    ))

    fig.add_trace(go.Bar(
        y=metrics,
        x=report_vals,
        orientation='h',
        name='Industry Report',
        marker_color='orange',
        opacity=0.7,
        hovertemplate="Metric: %{y}<br>Report: %{x}<extra></extra>",
    ))

    # Add agreement indicators
    for i, (metric, agree) in enumerate(zip(metrics, agreements)):
        fig.add_annotation(
            x=max(data_vals[i], report_vals[i]) * 1.05,
            y=i,
            text="✓" if agree == 'Agree' else "✗" if agree == 'Disagree' else "~",
            showarrow=False,
            font=dict(size=16, color=colors[i]),
            xref="x",
            yref="y",
        )

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=max(400, len(metrics) * 50),
        barmode='group',
        xaxis_title="Value",
        legend=dict(
            yanchor="top",
            y=0.99,
            xanchor="right",
            x=0.99,
        ),
    )

    return fig


def plot_client_summary_chart(
    summary_data: Dict[str, Any],
    sector_name: str,
    title: str = None,
) -> go.Figure:
    """
    Create a one-page visual summary for the client.

    Args:
        summary_data: Dictionary with key findings
        sector_name: Name of the sector
        title: Chart title

    Returns:
        Plotly figure
    """
    if title is None:
        title = f"{sector_name} Sector: Executive Summary"

    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            "Key Metric: Cumulative Return",
            "Key Metric: Volatility",
            "Key Metric: Earnings Reaction Speed",
            "Key Metric: Estimate Accuracy",
            "Risk-Return Profile",
            "Top/Bottom Performers",
        ),
        specs=[
            [{"type": "indicator"}, {"type": "indicator"}],
            [{"type": "indicator"}, {"type": "indicator"}],
            [{"type": "scatter"}, {"type": "bar"}],
        ],
        vertical_spacing=0.12,
        horizontal_spacing=0.1,
    )

    # Indicators
    fig.add_trace(go.Indicator(
        mode="number+delta",
        value=summary_data.get('cumulative_return', 0),
        number={'valueformat': '.1%'},
        delta={'reference': summary_data.get('market_return', 0), 'valueformat': '.1%'},
        title={'text': "Sector Cumulative Return vs Market"},
        domain={'row': 0, 'column': 0},
    ), row=1, col=1)

    fig.add_trace(go.Indicator(
        mode="number",
        value=summary_data.get('volatility', 0),
        number={'valueformat': '.1%'},
        title={'text': "Sector Volatility (Annualized)"},
        domain={'row': 0, 'column': 1},
    ), row=1, col=2)

    fig.add_trace(go.Indicator(
        mode="number",
        value=summary_data.get('earnings_reaction_days', 0),
        number={'suffix': ' days'},
        title={'text': "Avg Days to Complete Earnings Reaction"},
        domain={'row': 1, 'column': 0},
    ), row=2, col=1)

    fig.add_trace(go.Indicator(
        mode="number",
        value=summary_data.get('estimate_error_rate', 0),
        number={'valueformat': '.1%'},
        title={'text': "Estimate Error Rate (Beat/Miss)"},
        domain={'row': 1, 'column': 1},
    ), row=2, col=2)

    # Risk-return scatter for companies
    if 'company_returns' in summary_data:
        company_df = pd.DataFrame(summary_data['company_returns'])
        fig.add_trace(go.Scatter(
            x=company_df['volatility'],
            y=company_df['cumulative_return'],
            mode='markers+text',
            text=company_df['company_name'],
            textposition='top center',
            textfont=dict(size=8),
            marker=dict(
                size=10,
                color=company_df['cumulative_return'],
                colorscale='RdYlGn',
            ),
            hovertemplate="%{text}: Vol=%{x:.1%}, Ret=%{y:.1%}<extra></extra>",
            showlegend=False,
        ), row=3, col=1)

    # Top/Bottom performers
    if 'top_bottom' in summary_data:
        tb_df = pd.DataFrame(summary_data['top_bottom'])
        fig.add_trace(go.Bar(
            y=tb_df['company_name'],
            x=tb_df['cumulative_return'],
            orientation='h',
            marker_color=['green' if x > 0 else 'red' for x in tb_df['cumulative_return']],
            hovertemplate="%{y}: %{x:.1%}<extra></extra>",
            showlegend=False,
        ), row=3, col=2)

    fig.update_layout(
        title=title,
        template="plotly_white",
        height=900,
    )

    return fig


# ============================================================
# Main chart generation for Presentation 2
# ============================================================

def generate_all_p2_charts(
    sector_data: Dict[str, pd.DataFrame],
    sector_name: str,
    output_dir: str = "slides/presentation2",
) -> Dict[str, go.Figure]:
    """
    Generate all Presentation 2 charts for a single sector.

    Args:
        sector_data: Dictionary with keys:
            - 'ranking': company ranking within sector
            - 'returns': company returns distribution
            - 'earnings_reaction': earnings reaction by company
            - 'financial_ratios': financial ratios vs returns
            - 'sector_vs_market': sector vs market benchmark
            - 'industry_comparison': data vs industry reports
            - 'summary': summary data for client page
        sector_name: Name of the sector
        output_dir: Directory to save charts

    Returns:
        Dictionary of chart names to figures
    """
    import os
    os.makedirs(output_dir, exist_ok=True)

    charts = {}

    if 'ranking' in sector_data:
        charts['p2_ranking'] = plot_company_ranking_within_sector(sector_data['ranking'], sector_name)
        charts['p2_ranking'].write_html(f"{output_dir}/p2_company_ranking.html")

    if 'returns' in sector_data:
        charts['p2_returns'] = plot_company_returns_distribution(sector_data['returns'], sector_name)
        charts['p2_returns'].write_html(f"{output_dir}/p2_returns_distribution.html")

    if 'earnings_reaction' in sector_data:
        charts['p2_earnings'] = plot_earnings_reaction_by_company(sector_data['earnings_reaction'], sector_name)
        charts['p2_earnings'].write_html(f"{output_dir}/p2_earnings_reaction.html")

    if 'financial_ratios' in sector_data:
        charts['p2_financial'] = plot_financial_ratios_scatter(sector_data['financial_ratios'], sector_name)
        charts['p2_financial'].write_html(f"{output_dir}/p2_financial_ratios.html")

    if 'sector_vs_market' in sector_data:
        charts['p2_vs_market'] = plot_sector_vs_market(sector_data['sector_vs_market'], sector_name)
        charts['p2_vs_market'].write_html(f"{output_dir}/p2_sector_vs_market.html")

    if 'industry_comparison' in sector_data:
        charts['p2_industry'] = plot_industry_report_comparison(sector_data['industry_comparison'], sector_name)
        charts['p2_industry'].write_html(f"{output_dir}/p2_industry_comparison.html")

    if 'summary' in sector_data:
        charts['p2_summary'] = plot_client_summary_chart(sector_data['summary'], sector_name)
        charts['p2_summary'].write_html(f"{output_dir}/p2_client_summary.html")

    print(f"Generated {len(charts)} Presentation 2 charts for {sector_name} in {output_dir}")
    return charts


if __name__ == "__main__":
    # Quick test with dummy data
    import pandas as pd
    import numpy as np

    # Test company ranking
    dates = pd.date_range('2022-07-01', '2024-12-31', freq='ME')
    companies = ['005930', '000660', '035420']
    names = ['Samsung', 'SK Hynix', 'NAVER']

    rows = []
    for d in dates:
        for c, n in zip(companies, names):
            rows.append({
                'date': d,
                'stock_code': c,
                'company_name': n,
                'market_cap_100mn': np.random.uniform(100, 5000),
            })
    df = pd.DataFrame(rows)
    fig = plot_company_ranking_within_sector(df, "Semiconductor")
    fig.show()