"""
Interactive Visualization for GitHub Pages Bonus (+5%)
"""
from __future__ import annotations

import json
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import Dict, List, Any, Optional
import os


def create_interactive_dashboard(
    data: Dict[str, pd.DataFrame],
    output_dir: str = "docs",
) -> str:
    """
    Create a comprehensive interactive dashboard for GitHub Pages.

    Args:
        data: Dictionary containing all processed data
        output_dir: Output directory (default: docs for GitHub Pages)

    Returns:
        Path to index.html
    """
    os.makedirs(output_dir, exist_ok=True)

    # Create the main dashboard HTML
    html_content = generate_dashboard_html(data)

    output_path = os.path.join(output_dir, "index.html")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    # Also save data as JSON for dynamic loading
    save_dashboard_data(data, output_dir)

    print(f"Interactive dashboard saved to {output_path}")
    return output_path


def generate_dashboard_html(data: Dict[str, pd.DataFrame]) -> str:
    """Generate the complete HTML for the interactive dashboard."""

    # Prepare data summaries for embedding
    sectors = []
    companies = []

    if 'sector_returns' in data:
        sectors = sorted(data['sector_returns']['sector'].unique().tolist())

    if 'company_returns' in data:
        companies = data['company_returns']['company_name'].unique().tolist()[:100]  # Limit for performance

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Korea Stock Market Analysis - Interactive Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-2.32.0.min.js"></script>
    <style>
        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background-color: #f8f9fa;
            color: #212529;
            line-height: 1.6;
        }}
        .header {{
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            color: white;
            padding: 2rem;
            text-align: center;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }}
        .header h1 {{
            font-size: 2.5rem;
            font-weight: 700;
            margin-bottom: 0.5rem;
        }}
        .header p {{
            font-size: 1.1rem;
            opacity: 0.9;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 2rem;
        }}
        .tabs {{
            display: flex;
            background: white;
            border-radius: 8px 8px 0 0;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            overflow-x: auto;
        }}
        .tab {{
            padding: 1rem 1.5rem;
            cursor: pointer;
            border: none;
            background: transparent;
            font-size: 0.95rem;
            font-weight: 500;
            color: #6b7280;
            transition: all 0.2s;
            white-space: nowrap;
            border-bottom: 3px solid transparent;
        }}
        .tab:hover {{
            color: #3b82f6;
            background: #f8fafc;
        }}
        .tab.active {{
            color: #3b82f6;
            border-bottom-color: #3b82f6;
            background: #f8fafc;
        }}
        .tab-content {{
            display: none;
            background: white;
            border-radius: 0 0 8px 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            min-height: 600px;
        }}
        .tab-content.active {{
            display: block;
            animation: fadeIn 0.3s ease;
        }}
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: translateY(10px); }}
            to {{ opacity: 1; transform: translateY(0); }}
        }}
        .panel {{
            padding: 1.5rem;
        }}
        .panel h2 {{
            font-size: 1.5rem;
            margin-bottom: 1rem;
            color: #1f2937;
        }}
        .controls {{
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
            flex-wrap: wrap;
            align-items: center;
        }}
        .control-group {{
            display: flex;
            flex-direction: column;
            gap: 0.25rem;
        }}
        .control-group label {{
            font-size: 0.85rem;
            font-weight: 500;
            color: #6b7280;
        }}
        select, input[type="range"] {{
            padding: 0.5rem;
            border: 1px solid #d1d5db;
            border-radius: 6px;
            font-size: 0.9rem;
            background: white;
        }}
        select:focus, input:focus {{
            outline: none;
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }}
        .chart-container {{
            width: 100%;
            height: 600px;
        }}
        .chart-container.small {{
            height: 400px;
        }}
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-bottom: 1.5rem;
        }}
        .metric-card {{
            background: #f8fafc;
            border: 1px solid #e5e7eb;
            border-radius: 8px;
            padding: 1.25rem;
        }}
        .metric-label {{
            font-size: 0.85rem;
            color: #6b7280;
            margin-bottom: 0.25rem;
        }}
        .metric-value {{
            font-size: 1.75rem;
            font-weight: 700;
            color: #1f2937;
        }}
        .metric-value.positive {{ color: #059669; }}
        .metric-value.negative {{ color: #dc2626; }}
        .footer {{
            text-align: center;
            padding: 2rem;
            color: #6b7280;
            font-size: 0.9rem;
        }}
        .defect-badge {{
            display: inline-block;
            background: #fef3c7;
            color: #92400e;
            padding: 0.25rem 0.75rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-left: 0.5rem;
        }}
    </style>
</head>
<body>
    <div class="header">
        <h1>🇰🇷 South Korea Stock Market Analysis</h1>
        <p>Statistical Consulting Final Project — 2.5 Years (2022-07 to 2024-12) | ~1.5M HTML Files | 600 Trading Days × ~2,600 Companies</p>
        <span class="defect-badge">Defect Log: Transparent Tracking</span>
    </div>

    <div class="container">
        <div class="tabs" id="tabs">
            <button class="tab active" data-tab="overview">📊 Overview</button>
            <button class="tab" data-tab="q1">Q1: Ranking Changes</button>
            <button class="tab" data-tab="q2">Q2: Sector Return Gap</button>
            <button class="tab" data-tab="q3">Q3: Sector Correlation</button>
            <button class="tab" data-tab="q4">Q4: Volume-Price Lead-Lag</button>
            <button class="tab" data-tab="q5">Q5: Margin vs Return</button>
            <button class="tab" data-tab="q6">Q6: Earnings Reaction</button>
            <button class="tab" data-tab="q7">Q7: Estimate Errors</button>
            <button class="tab" data-tab="q8">Q8: Debt vs Volatility</button>
            <button class="tab" data-tab="q9">Q9: PBR < 1 Outcomes</button>
            <button class="tab" data-tab="defects">🐛 Defect Log</button>
            <button class="tab" data-tab="definitions">📝 Definition Notes</button>
        </div>

        <!-- Overview Tab -->
        <div class="tab-content active" id="overview">
            <div class="panel">
                <h2>Project Overview</h2>
                <div class="metrics-grid" id="overview-metrics"></div>
                <div class="chart-container" id="overview-chart"></div>
            </div>
        </div>

        <!-- Q1 Tab -->
        <div class="tab-content" id="q1">
            <div class="panel">
                <h2>Q1: Market Cap Ranking Changes Over 2.5 Years</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Top N Companies</label>
                        <input type="range" id="q1-top-n" min="10" max="50" value="20" step="5">
                        <span id="q1-top-n-value">20</span>
                    </div>
                    <div class="control-group">
                        <label>Sector Filter</label>
                        <select id="q1-sector">
                            <option value="all">All Sectors</option>
                            {''.join(f'<option value="{s}">{s}</option>' for s in sectors)}
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q1-chart"></div>
            </div>
        </div>

        <!-- Q2 Tab -->
        <div class="tab-content" id="q2">
            <div class="panel">
                <h2>Q2: Sector Return Gap - Did It Widen or Narrow?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Weighting Method</label>
                        <select id="q2-weighting">
                            <option value="cap_weighted">Cap-Weighted (KOSPI Methodology)</option>
                            <option value="equal_weighted">Equal-Weighted</option>
                        </select>
                    </div>
                    <div class="control-group">
                        <label>View</label>
                        <select id="q2-view">
                            <option value="spread">Cumulative Spread (Best - Worst)</option>
                            <option value="dispersion">Cross-Sectional Dispersion</option>
                            <option value="all">All Sectors</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q2-chart"></div>
            </div>
        </div>

        <!-- Q3 Tab -->
        <div class="tab-content" id="q3">
            <div class="panel">
                <h2>Q3: Do Sectors Move Together or Separately?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Correlation Window</label>
                        <select id="q3-window">
                            <option value="full">Full Period (Static)</option>
                            <option value="rolling_60">Rolling 60-Day</option>
                            <option value="rolling_120">Rolling 120-Day</option>
                        </select>
                    </div>
                    <div class="control-group">
                        <label>Extreme Days Only</label>
                        <select id="q3-extreme">
                            <option value="false">All Days</option>
                            <option value="true">Top/Bottom 5% Market Days</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q3-chart"></div>
            </div>
        </div>

        <!-- Q4 Tab -->
        <div class="tab-content" id="q4">
            <div class="panel">
                <h2>Q4: Does Trading Volume Lead Price or Follow It?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Volume Spike Threshold (Z-score)</label>
                        <input type="range" id="q4-zscore" min="1" max="5" value="3" step="0.5">
                        <span id="q4-zscore-value">3.0</span>
                    </div>
                    <div class="control-group">
                        <label>Forward Horizon</label>
                        <select id="q4-horizon">
                            <option value="1">1 Day</option>
                            <option value="5">5 Days</option>
                            <option value="10">10 Days</option>
                            <option value="20">20 Days</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q4-chart"></div>
            </div>
        </div>

        <!-- Q5 Tab -->
        <div class="tab-content" id="q5">
            <div class="panel">
                <h2>Q5: Higher Operating Margin → Higher Stock Returns?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Sector Filter</label>
                        <select id="q5-sector">
                            <option value="all">All Sectors</option>
                            {''.join(f'<option value="{s}">{s}</option>' for s in sectors)}
                        </select>
                    </div>
                    <div class="control-group">
                        <label>Min Companies per Sector</label>
                        <input type="range" id="q5-min-companies" min="3" max="20" value="3" step="1">
                        <span id="q5-min-companies-value">3</span>
                    </div>
                </div>
                <div class="chart-container" id="q5-chart"></div>
            </div>
        </div>

        <!-- Q6 Tab -->
        <div class="tab-content" id="q6">
            <div class="panel">
                <h2>Q6: Earnings Reaction - How Many Days to Complete?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Group By</label>
                        <select id="q6-group">
                            <option value="sector">Sector</option>
                            <option value="beat_miss">Beat/Miss/In-line</option>
                            <option value="market_cap">Market Cap Quartile</option>
                        </select>
                    </div>
                    <div class="control-group">
                        <label>Event Window (Days)</label>
                        <input type="range" id="q6-window" min="5" max="30" value="20" step="5">
                        <span id="q6-window-value">20</span>
                    </div>
                </div>
                <div class="chart-container" id="q6-chart"></div>
            </div>
        </div>

        <!-- Q7 Tab -->
        <div class="tab-content" id="q7">
            <div class="panel">
                <h2>Q7: In Which Sector Were Estimates Most Wrong?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Error Metric</label>
                        <select id="q7-metric">
                            <option value="mae">Mean Absolute Error</option>
                            <option value="rmse">RMSE</option>
                            <option value="beat_rate">Beat Rate</option>
                            <option value="miss_rate">Miss Rate</option>
                        </select>
                    </div>
                    <div class="control-group">
                        <label>Estimate Vintage</label>
                        <select id="q7-vintage">
                            <option value="latest">Latest (90-day lookback)</option>
                            <option value="initial">Initial (at fiscal year start)</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q7-chart"></div>
            </div>
        </div>

        <!-- Q8 Tab -->
        <div class="tab-content" id="q8">
            <div class="panel">
                <h2>Q8: Higher Debt Ratio → More Volatile?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>Sector Filter</label>
                        <select id="q8-sector">
                            <option value="all">All Sectors</option>
                            {''.join(f'<option value="{s}">{s}</option>' for s in sectors)}
                        </select>
                    </div>
                    <div class="control-group">
                        <label>Volatility Window</label>
                        <select id="q8-vol-window">
                            <option value="252">Annualized (252 days)</option>
                            <option value="63">Quarterly (63 days)</option>
                            <option value="21">Monthly (21 days)</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q8-chart"></div>
            </div>
        </div>

        <!-- Q9 Tab -->
        <div class="tab-content" id="q9">
            <div class="panel">
                <h2>Q9: PBR < 1 Companies - What Happened Over 2.5 Years?</h2>
                <div class="controls">
                    <div class="control-group">
                        <label>PBR Threshold</label>
                        <input type="range" id="q9-pbr" min="0.5" max="1.5" value="1.0" step="0.1">
                        <span id="q9-pbr-value">1.0</span>
                    </div>
                    <div class="control-group">
                        <label>Show</label>
                        <select id="q9-show">
                            <option value="survived">Survived Companies</option>
                            <option value="delisted">Delisted Companies</option>
                            <option value="both">Both</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="q9-chart"></div>
            </div>
        </div>

        <!-- Defects Tab -->
        <div class="tab-content" id="defects">
            <div class="panel">
                <h2>🐛 Defect Log - Transparent Tracking</h2>
                <p style="margin-bottom: 1rem; color: #6b7280;">All data issues detected during parsing, cleaning, and computation are logged here for reproducibility.</p>
                <div class="controls">
                    <div class="control-group">
                        <label>Defect Type</label>
                        <select id="defect-type">
                            <option value="all">All Types</option>
                            <option value="parse_error">Parse Error</option>
                            <option value="stock_split">Stock Split</option>
                            <option value="delisted">Delisted Company</option>
                            <option value="sector_change">Sector Reclassification</option>
                            <option value="missing_earnings">Missing Earnings</option>
                            <option value="volume_anomaly">Volume Anomaly</option>
                        </select>
                    </div>
                    <div class="control-group">
                        <label>Severity</label>
                        <select id="defect-severity">
                            <option value="all">All</option>
                            <option value="high">High</option>
                            <option value="medium">Medium</option>
                            <option value="low">Low</option>
                        </select>
                    </div>
                </div>
                <div class="chart-container" id="defects-chart"></div>
            </div>
        </div>

        <!-- Definitions Tab -->
        <div class="tab-content" id="definitions">
            <div class="panel">
                <h2>📝 Definition Notes - All 9 Questions</h2>
                <p style="margin-bottom: 1rem; color: #6b7280;">Each question follows the Definition Note framework: Client words → Key quantity → Computation options → Exclusions → Sensitivity → One-line conclusion → Trust level.</p>
                <div id="definitions-content"></div>
            </div>
        </div>
    </div>

    <div class="footer">
        <p>Statistical Consulting Final Project | Data: Naver Finance Archive | Server: /mnt/data/stock/</p>
        <p>Built with Plotly.js | Defect log tracked for reproducibility | GitHub Pages deployment</p>
    </div>

    <script>
        // Tab switching
        document.querySelectorAll('.tab').forEach(tab => {{
            tab.addEventListener('click', () => {{
                document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
                tab.classList.add('active');
                document.getElementById(tab.dataset.tab).classList.add('active');
            }});
        }});

        // Initialize charts when tabs are shown
        let chartsInitialized = {{}};

        function initChart(tabId) {{
            if (chartsInitialized[tabId]) return;
            chartsInitialized[tabId] = true;

            switch(tabId) {{
                case 'overview':
                    loadOverviewChart();
                    break;
                case 'q1':
                    loadQ1Chart();
                    break;
                case 'q2':
                    loadQ2Chart();
                    break;
                case 'q3':
                    loadQ3Chart();
                    break;
                case 'q4':
                    loadQ4Chart();
                    break;
                case 'q5':
                    loadQ5Chart();
                    break;
                case 'q6':
                    loadQ6Chart();
                    break;
                case 'q7':
                    loadQ7Chart();
                    break;
                case 'q8':
                    loadQ8Chart();
                    break;
                case 'q9':
                    loadQ9Chart();
                    break;
                case 'defects':
                    loadDefectsChart();
                    break;
                case 'definitions':
                    loadDefinitions();
                    break;
            }}
        }}

        // Load data from JSON files
        async function loadJSON(filename) {{
            try {{
                const response = await fetch(filename);
                return await response.json();
            }} catch (e) {{
                console.warn('Could not load', filename, e);
                return null;
            }}
        }}

        async function loadOverviewChart() {{
            const data = await loadJSON('data/overview.json');
            if (!data) return;

            // Metrics
            const metricsHtml = `
                <div class="metric-card">
                    <div class="metric-label">Total Companies</div>
                    <div class="metric-value">${{data.total_companies || 'N/A'}}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Total Trading Days</div>
                    <div class="metric-value">${{data.total_days || 'N/A'}}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Sectors Covered</div>
                    <div class="metric-value">${{data.sectors || 'N/A'}}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Date Range</div>
                    <div class="metric-value">${{data.start_date || ''}} to ${{data.end_date || ''}}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Defects Logged</div>
                    <div class="metric-value">${{data.total_defects || 'N/A'}}</div>
                </div>
                <div class="metric-card">
                    <div class="metric-label">Data Coverage</div>
                    <div class="metric-value">${{data.coverage_pct || 'N/A'}}%</div>
                </div>
            `;
            document.getElementById('overview-metrics').innerHTML = metricsHtml;

            // Sector returns chart
            if (data.sector_returns) {{
                const df = data.sector_returns;
                const traces = [];
                const sectors = [...new Set(df.map(d => d.sector))];
                const colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f'];

                sectors.forEach((sector, i) => {{
                    const sectorData = df.filter(d => d.sector === sector).sort((a,b) => a.date.localeCompare(b.date));
                    traces.push({{
                        x: sectorData.map(d => d.date),
                        y: sectorData.map(d => d.cumulative_return * 100),
                        mode: 'lines',
                        name: sector,
                        line: {{color: colors[i % colors.length], width: 2}},
                        hovertemplate: '%{x}<br>%{y:.1f}%<extra>' + sector + '</extra>',
                    }});
                }});

                Plotly.newPlot('overview-chart', traces, {{
                    title: 'Sector Cumulative Returns (Overview)',
                    xaxis: {{title: 'Date'}},
                    yaxis: {{title: 'Cumulative Return (%)'}},
                    template: 'plotly_white',
                    height: 500,
                    hovermode: 'x unified',
                    legend: {{orientation: 'h', y: -0.2}},
                }});
            }}
        }}

        async function loadQ1Chart() {{
            const data = await loadJSON('data/q1_ranking.json');
            if (!data) return;

            const topN = parseInt(document.getElementById('q1-top-n').value);
            const sectorFilter = document.getElementById('q1-sector').value;

            let filtered = data;
            if (sectorFilter !== 'all') {{
                filtered = filtered.filter(d => d.sector === sectorFilter);
            }}

            // Get top N by average market cap
            const avgCap = {{}};
            filtered.forEach(d => {{
                if (!avgCap[d.stock_code] || d.market_cap_100mn > avgCap[d.stock_code].cap) {{
                    avgCap[d.stock_code] = {{cap: d.market_cap_100mn, name: d.company_name, sector: d.sector}};
                }}
            }});
            const topCodes = Object.entries(avgCap).sort((a,b) => b[1].cap - a[1].cap).slice(0, topN).map(e => e[0]);

            const traces = [];
            const colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'];

            topCodes.forEach((code, i) => {{
                const companyData = filtered.filter(d => d.stock_code === code).sort((a,b) => a.date.localeCompare(b.date));
                const name = avgCap[code].name;
                const sector = avgCap[code].sector;

                // Compute rank per date
                const dates = [...new Set(filtered.map(d => d.date))].sort();
                const ranks = dates.map(date => {{
                    const dayData = filtered.filter(d => d.date === date).sort((a,b) => b.market_cap_100mn - a.market_cap_100mn);
                    return dayData.findIndex(d => d.stock_code === code) + 1;
                }});

                traces.push({{
                    x: dates,
                    y: ranks,
                    mode: 'lines+markers',
                    name: `${{name}} (${{sector}})`,
                    line: {{color: colors[i % colors.length], width: 2}},
                    marker: {{size: 5}},
                    hovertemplate: '%{x}<br>Rank: %{y}<br>Cap: %{customdata:,.0f}<extra>' + name + '</extra>',
                    customdata: companyData.map(d => d.market_cap_100mn),
                }});
            }});

            Plotly.newPlot('q1-chart', traces, {{
                title: `Market Cap Ranking Changes (Top ${{topN}})`,
                xaxis: {{title: 'Date'}},
                yaxis: {{title: 'Rank', autorange: 'reversed'}},
                template: 'plotly_white',
                height: 600,
                hovermode: 'x unified',
                legend: {{orientation: 'h', y: -0.15}},
            }});
        }}

        // Add event listeners for controls
        document.getElementById('q1-top-n').addEventListener('input', (e) => {{
            document.getElementById('q1-top-n-value').textContent = e.target.value;
            loadQ1Chart();
        }});
        document.getElementById('q1-sector').addEventListener('change', loadQ1Chart);

        // Initialize overview on load
        document.addEventListener('DOMContentLoaded', () => {{
            loadOverviewChart();
            loadDefinitions();
        }});

        // Placeholder functions for other tabs
        async function loadQ2Chart() {{
            const container = document.getElementById('q2-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q2 data...<br><small>Run pipeline to generate data/q2_sector_gap.json</small></div>';
            const data = await loadJSON('data/q2_sector_gap.json');
            if (!data) return;
            // Implementation similar to overview
        }}

        async function loadQ3Chart() {{
            const container = document.getElementById('q3-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q3 data...<br><small>Run pipeline to generate data/q3_correlation.json</small></div>';
        }}

        async function loadQ4Chart() {{
            const container = document.getElementById('q4-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q4 data...<br><small>Run pipeline to generate data/q4_volume_price.json</small></div>';
        }}

        async function loadQ5Chart() {{
            const container = document.getElementById('q5-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q5 data...<br><small>Run pipeline to generate data/q5_margin_return.json</small></div>';
        }}

        async function loadQ6Chart() {{
            const container = document.getElementById('q6-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q6 data...<br><small>Run pipeline to generate data/q6_earnings_reaction.json</small></div>';
        }}

        async function loadQ7Chart() {{
            const container = document.getElementById('q7-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q7 data...<br><small>Run pipeline to generate data/q7_estimate_errors.json</small></div>';
        }}

        async function loadQ8Chart() {{
            const container = document.getElementById('q8-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q8 data...<br><small>Run pipeline to generate data/q8_debt_volatility.json</small></div>';
        }}

        async function loadQ9Chart() {{
            const container = document.getElementById('q9-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading Q9 data...<br><small>Run pipeline to generate data/q9_pbr_under1.json</small></div>';
        }}

        async function loadDefectsChart() {{
            const container = document.getElementById('defects-chart');
            container.innerHTML = '<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#6b7280;">Loading defects data...<br><small>Run pipeline to generate data/defects_summary.json</small></div>';
        }}

        async function loadDefinitions() {{
            const container = document.getElementById('definitions-content');
            container.innerHTML = '<div style="color:#6b7280;">Loading definition notes...<br><small>Generate from definition_notes/ directory</small></div>';
        }}
    </script>
</body>
</html>"""

    return html


def save_dashboard_data(data: Dict[str, pd.DataFrame], output_dir: str):
    """Save processed data as JSON files for the dashboard."""
    data_dir = os.path.join(output_dir, "data")
    os.makedirs(data_dir, exist_ok=True)

    # Overview data
    if 'sector_returns' in data:
        overview = {
            'total_companies': int(data['sector_returns']['stock_code'].nunique()) if 'stock_code' in data['sector_returns'].columns else 'N/A',
            'total_days': int(data['sector_returns']['date'].nunique()) if 'date' in data['sector_returns'].columns else 'N/A',
            'sectors': int(data['sector_returns']['sector'].nunique()) if 'sector' in data['sector_returns'].columns else 'N/A',
            'start_date': str(data['sector_returns']['date'].min()) if 'date' in data['sector_returns'].columns else '',
            'end_date': str(data['sector_returns']['date'].max()) if 'date' in data['sector_returns'].columns else '',
            'sector_returns': data['sector_returns'].to_dict('records'),
        }
        with open(os.path.join(data_dir, "overview.json"), 'w') as f:
            json.dump(overview, f, default=str)

    # Q1: Ranking
    if 'ranking' in data:
        with open(os.path.join(data_dir, "q1_ranking.json"), 'w') as f:
            json.dump(data['ranking'].to_dict('records'), f, default=str)

    # Q2: Sector gap
    if 'sector_gap' in data:
        with open(os.path.join(data_dir, "q2_sector_gap.json"), 'w') as f:
            json.dump(data['sector_gap'].to_dict('records'), f, default=str)

    # Q3: Correlation
    if 'sector_correlation' in data:
        with open(os.path.join(data_dir, "q3_correlation.json"), 'w') as f:
            json.dump(data['sector_correlation'].to_dict('records'), f, default=str)

    # Q4: Volume-price
    if 'volume_price' in data:
        with open(os.path.join(data_dir, "q4_volume_price.json"), 'w') as f:
            json.dump(data['volume_price'].to_dict('records'), f, default=str)

    # Q5: Margin vs return
    if 'margin_return' in data:
        with open(os.path.join(data_dir, "q5_margin_return.json"), 'w') as f:
            json.dump(data['margin_return'].to_dict('records'), f, default=str)

    # Q6: Earnings reaction
    if 'earnings_reaction' in data:
        with open(os.path.join(data_dir, "q6_earnings_reaction.json"), 'w') as f:
            json.dump(data['earnings_reaction'].to_dict('records'), f, default=str)

    # Q7: Estimate errors
    if 'estimate_errors' in data:
        with open(os.path.join(data_dir, "q7_estimate_errors.json"), 'w') as f:
            json.dump(data['estimate_errors'].to_dict('records'), f, default=str)

    # Q8: Debt vs volatility
    if 'debt_volatility' in data:
        with open(os.path.join(data_dir, "q8_debt_volatility.json"), 'w') as f:
            json.dump(data['debt_volatility'].to_dict('records'), f, default=str)

    # Q9: PBR < 1
    if 'pbr_under1' in data:
        with open(os.path.join(data_dir, "q9_pbr_under1.json"), 'w') as f:
            json.dump(data['pbr_under1'].to_dict('records'), f, default=str)

    # Defects summary
    if 'defects_summary' in data:
        with open(os.path.join(data_dir, "defects_summary.json"), 'w') as f:
            json.dump(data['defects_summary'], f, default=str)

    print(f"Dashboard data saved to {data_dir}")


def deploy_to_github_pages(
    repo_path: str = ".",
    branch: str = "gh-pages",
    commit_message: str = "Deploy interactive dashboard",
) -> bool:
    """
    Deploy the interactive dashboard to GitHub Pages.

    Args:
        repo_path: Path to git repository
        branch: Branch to deploy to (default: gh-pages)
        commit_message: Commit message

    Returns:
        True if successful
    """
    import subprocess

    try:
        # Check if docs folder exists
        docs_path = os.path.join(repo_path, "docs")
        if not os.path.exists(docs_path):
            print("docs/ folder not found. Run create_interactive_dashboard() first.")
            return False

        # Git commands
        subprocess.run(["git", "add", "docs/"], cwd=repo_path, check=True)
        subprocess.run(["git", "commit", "-m", commit_message], cwd=repo_path, check=True)
        subprocess.run(["git", "push", "origin", f"HEAD:{branch}"], cwd=repo_path, check=True)

        print(f"Successfully deployed to GitHub Pages ({branch} branch)")
        return True

    except subprocess.CalledProcessError as e:
        print(f"Deployment failed: {e}")
        return False


if __name__ == "__main__":
    # Test with dummy data
    import pandas as pd
    import numpy as np

    dates = pd.date_range('2022-07-01', '2024-12-31', freq='ME')
    sectors = ['Semiconductor', 'Auto', 'Battery', 'Finance', 'Internet', 'Chemical', 'Bio', 'Machinery']

    rows = []
    for d in dates:
        for s in sectors:
            rows.append({
                'date': d.strftime('%Y-%m-%d'),
                'sector': s,
                'cumulative_return': np.random.uniform(-0.3, 0.8),
                'stock_code': f'{np.random.randint(100000, 999999):06d}',
                'company_name': f'Company {np.random.randint(1, 100)}',
                'market_cap_100mn': np.random.uniform(10, 5000),
            })

    test_data = {
        'sector_returns': pd.DataFrame(rows),
    }

    create_interactive_dashboard(test_data, "docs_test")
    print("Test dashboard created in docs_test/")