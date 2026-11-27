"""
Uncertainty Quantification — Sensitivity Analysis and Definition Sensitivity (for Definition Notes)
"""
from __future__ import annotations

import pandas as pd
import numpy as np
from typing import Literal, Optional, Callable, Dict, List, Any
from dataclasses import dataclass, field
import warnings
warnings.filterwarnings('ignore')


@dataclass
class SensitivityResult:
    """Result of a sensitivity analysis."""
    parameter: str
    base_value: Any
    test_values: List[Any]
    base_result: float
    test_results: List[float]
    sensitivity: float  # Max absolute change / base result
    conclusion: str


def sensitivity_analysis(
    compute_fn: Callable,
    base_params: Dict[str, Any],
    param_ranges: Dict[str, List[Any]],
    result_key: str = 'value'
) -> List[SensitivityResult]:
    """
    Run sensitivity analysis by varying one parameter at a time.

    Args:
        compute_fn: Function that takes **params and returns a dict with result_key
        base_params: Base parameter values
        param_ranges: Dict of parameter -> list of test values
        result_key: Key in returned dict to use as result

    Returns:
        List of SensitivityResult objects
    """
    # Compute base result
    base_result = compute_fn(**base_params)
    if isinstance(base_result, dict):
        base_val = base_result.get(result_key, 0)
    else:
        base_val = base_result

    results = []

    for param, test_values in param_ranges.items():
        if param not in base_params:
            continue

        test_results = []
        for test_val in test_values:
            test_params = base_params.copy()
            test_params[param] = test_val
            try:
                test_result = compute_fn(**test_params)
                if isinstance(test_result, dict):
                    test_results.append(test_result.get(result_key, np.nan))
                else:
                    test_results.append(test_result)
            except Exception:
                test_results.append(np.nan)

        # Compute sensitivity (max absolute change from base)
        valid_results = [r for r in test_results if not np.isnan(r)]
        if valid_results and base_val != 0:
            max_change = max(abs(r - base_val) for r in valid_results)
            sensitivity = max_change / abs(base_val)
        else:
            sensitivity = np.nan

        # Conclusion
        if sensitivity > 0.5:
            conclusion = f"HIGH sensitivity to {param}"
        elif sensitivity > 0.1:
            conclusion = f"MODERATE sensitivity to {param}"
        else:
            conclusion = f"LOW sensitivity to {param}"

        results.append(SensitivityResult(
            parameter=param,
            base_value=base_params[param],
            test_values=test_values,
            base_result=base_val,
            test_results=test_results,
            sensitivity=sensitivity,
            conclusion=conclusion
        ))

    return results


def definition_sensitivity(
    compute_fn: Callable,
    definition_options: Dict[str, List[Any]],
    base_definition: Dict[str, Any],
    result_key: str = 'value'
) -> pd.DataFrame:
    """
    Test how results change under different definition choices (for Definition Notes).

    This is the core of the Definition Note framework: show clients how conclusions
    change when definitions change (e.g., arithmetic vs log returns, cap-weighted vs equal-weighted).

    Args:
        compute_fn: Function that computes the key quantity
        definition_options: Dict of definition_name -> list of options to test
        base_definition: Base definition choices
        result_key: Key in result dict

    Returns:
        DataFrame with all combinations and results
    """
    # Generate all combinations
    import itertools

    keys = list(definition_options.keys())
    values = list(definition_options.values())

    results = []
    for combo in itertools.product(*values):
        defn = base_definition.copy()
        for k, v in zip(keys, combo):
            defn[k] = v

        try:
            result = compute_fn(**defn)
            if isinstance(result, dict):
                val = result.get(result_key, np.nan)
            else:
                val = result
        except Exception as e:
            val = np.nan

        row = defn.copy()
        row['result'] = val
        results.append(row)

    return pd.DataFrame(results)


def definition_note_template(
    question: str,
    client_words: str,
    key_quantity: str,
    computation_options: Dict[str, List[str]],
    exclusions: List[str],
    sensitivity_results: pd.DataFrame,
    one_line_conclusion: str,
    trust_level: Literal["High", "Medium", "Low"]
) -> str:
    """
    Generate a Definition Note in the consulting template format.

    Template:
    1. Client's Words: What the client asked
    2. Key Quantity: The precise metric we compute
    3. Computation Options: Alternative ways to compute it
    4. Exclusions: What we deliberately exclude
    5. Sensitivity: How much results change across options
    6. One-Line Conclusion: The answer
    7. Trust Level: High/Medium/Low
    """
    note = f"""
================================================================================
DEFINITION NOTE
================================================================================

QUESTION: {question}

1. CLIENT'S WORDS
   {client_words}

2. KEY QUANTITY
   {key_quantity}

3. COMPUTATION OPTIONS
"""
    for opt, choices in computation_options.items():
        note += f"   {opt}: {', '.join(choices)}\n"

    note += f"""
4. EXCLUSIONS
"""
    for excl in exclusions:
        note += f"   - {excl}\n"

    note += f"""
5. SENSITIVITY ANALYSIS
   Tested {len(sensitivity_results)} definition combinations.
"""
    if 'result' in sensitivity_results.columns:
        result_col = 'result'
    else:
        # Find numeric result column
        num_cols = sensitivity_results.select_dtypes(include=[np.number]).columns
        if len(num_cols) > 0:
            result_col = num_cols[-1]
        else:
            result_col = None

    if result_col:
        results = sensitivity_results[result_col].dropna()
        if len(results) > 1:
            range_val = results.max() - results.min()
            cv = results.std() / results.mean() if results.mean() != 0 else np.nan
            note += f"   Result range: [{results.min():.4f}, {results.max():.4f}] (span: {range_val:.4f})\n"
            note += f"   Coefficient of variation: {cv:.2%}\n"
            note += f"   Mean result: {results.mean():.4f}\n"

            # Flag if sensitive
            if cv > 0.2:
                note += "   ⚠ HIGH SENSITIVITY: Conclusion depends on definition choice.\n"
            elif cv > 0.05:
                note += "   ⚠ MODERATE SENSITIVITY: Some dependence on definition.\n"
            else:
                note += "   ✓ LOW SENSITIVITY: Robust across definition choices.\n"

    note += f"""
6. ONE-LINE CONCLUSION
   {one_line_conclusion}

7. TRUST LEVEL: {trust_level}
================================================================================
"""
    return note


def generate_all_definition_notes(
    analysis_results: Dict[str, Any]
) -> Dict[str, str]:
    """
    Generate Definition Notes for all 9 questions.

    This should be called after running the full analysis pipeline.
    """
    notes = {}

    # Question 1: Market Cap Ranking Changes
    notes['Q1'] = definition_note_template(
        question="How did market-cap rankings change over the period?",
        client_words="Which companies entered/exited the top 30? Which sectors gained/lost representation?",
        key_quantity="Rank change = rank_end - rank_start for top 30 companies by market cap",
        computation_options={
            "Weighting": ["cap_weighted (KOSPI methodology)", "equal_weighted"],
            "Return type": ["arithmetic", "log"],
            "Top N": ["10, 20, 30, 50"],
            "Split handling": ["exclude ±50% days", "adjust retroactively", "no adjustment"]
        },
        exclusions=[
            "Delisted companies (included only until last date)",
            "Companies with < 100bn KRW market cap",
            "Days with ±50% returns (stock splits)"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),  # Placeholder
        one_line_conclusion="Top 30 rankings shifted significantly; [X] newcomers from [sectors] replaced [Y] dropouts from [sectors].",
        trust_level="High"
    )

    # Question 2: Sector Return Gap
    notes['Q2'] = definition_note_template(
        question="Which sectors accounted for the cumulative return gap?",
        client_words="Why did sector returns diverge? Which sectors drove the spread?",
        key_quantity="Cumulative sector return spread (std/IQR/range) over 2.5 years; top/bottom sector contribution",
        computation_options={
            "Weighting": ["cap_weighted", "equal_weighted"],
            "Dispersion measure": ["std", "iqr", "range"],
            "Frequency": ["daily", "weekly", "monthly"],
            "Sector method": ["sector_on_date", "fixed_last_sector"]
        },
        exclusions=[
            "Sectors with < 3 companies on average",
            "Delisted companies after delisting date",
            "Split-affected days"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="[X] sectors (e.g., Semiconductor, Battery) accounted for [Y]% of cumulative return gap; gap widened after [date].",
        trust_level="High"
    )

    # Question 3: Sector Correlation
    notes['Q3'] = definition_note_template(
        question="How did sector correlations change? Do correlations rise in crashes?",
        client_words="Are sectors moving together more now? Do they correlate more in downturns?",
        key_quantity="Pairwise sector return correlation (rolling 60-day); extreme vs ordinary day correlation",
        computation_options={
            "Weighting": ["cap_weighted", "equal_weighted"],
            "Window": ["30, 60, 120 days"],
            "Frequency": ["daily", "weekly", "monthly"],
            "Extreme threshold": ["1%, 2%, 3% market move"]
        },
        exclusions=[
            "Sectors with < 3 companies",
            "Pre-IPO / post-delisting periods",
            "Split days"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="Sector correlations rose from [X] to [Y]; on extreme days (>2% market move), avg correlation jumps to [Z].",
        trust_level="Medium"
    )

    # Question 4: Volume-Price Lead-Lag
    notes['Q4'] = definition_note_template(
        question="Do volume spikes lead or lag price moves?",
        client_words="Can we use volume spikes to predict price moves?",
        key_quantity="Optimal lead/lag (days) between volume spike (z>3) and absolute return; post-spike forward returns",
        computation_options={
            "Z-score threshold": ["2.5, 3.0, 3.5"],
            "Max lag tested": ["3, 5, 10 days"],
            "Forward window": ["1, 5, 10 days"],
            "Volume measure": ["raw volume", "volume/avg_volume", "turnover"]
        },
        exclusions=[
            "Low-volume stocks (<1000 avg daily volume)",
            "Split-affected days",
            "Delisted companies"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="Volume spikes lead price moves by [X] days on average; post-spike [Y]-day returns are [positive/negative] (p=[Z]).",
        trust_level="Medium"
    )

    # Question 5: Earnings Reaction Timing
    notes['Q5'] = definition_note_template(
        question="How do stocks react to earnings announcements?",
        client_words="When does the market react to earnings - before, on, or after announcement?",
        key_quantity="Cumulative abnormal return (CAR) over [-1, +10] days around earnings date",
        computation_options={
            "Reaction window": ["[-1,+1], [-1,+5], [-1,+10], [-5,+5]"],
            "Abnormal return model": ["market-adjusted", "market-model", "Fama-French 3-factor"],
            "Earnings date source": ["Naver earnings table hash change", "DART filing date", "Consensus estimate date"],
            "Beat/miss conditioning": ["unconditional", "conditional on beat/miss"]
        },
        exclusions=[
            "Earnings without clear announcement date",
            "Companies with < 10 trading days history",
            "Split-affected windows"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="Market reacts primarily on [day 0/+1]; beat stocks outperform miss by [X]% in [Y] days (p=[Z]).",
        trust_level="Medium"
    )

    # Question 6: Estimate Errors
    notes['Q6'] = definition_note_template(
        question="How large are analyst estimate errors? Do revisions improve accuracy?",
        client_words="Are analysts good at forecasting? Do they herd or revise intelligently?",
        key_quantity="Estimate error = (Actual - Consensus) / |Consensus| for EPS; revision = last - first estimate",
        computation_options={
            "Consensus definition": ["median", "mean", "trimmed_mean"],
            "Lookback window": ["30, 60, 90 days"],
            "In-line tolerance": ["0%, 1%, 2%, 5%"],
            "Metrics": ["EPS only", "EPS + Revenue", "EPS + Revenue + OP"]
        },
        exclusions=[
            "Earnings with < 3 estimates",
            "Companies with no analyst coverage",
            "Restated earnings"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="Median EPS estimate error: [X]%; [Y]% beat, [Z]% miss; revisions [improve/worsen] accuracy in [W]% of cases.",
        trust_level="Medium"
    )

    # Question 7: Operating Margin vs Returns
    notes['Q7'] = definition_note_template(
        question="Do higher operating margins predict higher future returns?",
        client_words="Should we buy high-margin companies?",
        key_quantity="Cross-sectional regression: Forward 1-year return ~ Operating Margin (controlling for sector)",
        computation_options={
            "Forward horizon": ["3m, 6m, 1y, 2y"],
            "Margin definition": ["OP/Revenue", "OP/Assets", "EBITDA/Revenue"],
            "Regression": ["OLS", "WLS (by market cap)", "Panel with sector FE"],
            "Controls": ["None", "Size, Debt, ROE", "Full factor model"]
        },
        exclusions=[
            "Financial sector (different margin meaning)",
            "Negative revenue companies",
            "Companies with < 4 quarters data"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="Operating margin [positively/negatively/not] predicts forward returns (slope=[X], p=[Y]); effect strongest in [sector].",
        trust_level="Low"
    )

    # Question 8: Debt Ratio vs Volatility
    notes['Q8'] = definition_note_template(
        question="Do higher debt ratios predict higher stock volatility?",
        client_words="Is leverage a risk factor for Korean stocks?",
        key_quantity="Cross-sectional regression: Forward 60-day annualized volatility ~ Debt Ratio",
        computation_options={
            "Debt measure": ["Debt/Equity", "Debt/Assets", "Net Debt/EBITDA"],
            "Volatility window": ["30, 60, 120 days"],
            "Regression": ["OLS", "WLS", "Quantile regression"],
            "Controls": ["None", "Size, Margin, Sector", "Full controls"]
        },
        exclusions=[
            "Financial sector (different leverage meaning)",
            "Companies with negative equity",
            "Delisted companies"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="Debt ratio [positively/negatively/not] predicts volatility (slope=[X], p=[Y]); relationship [strongest/weakest] in [sector].",
        trust_level="Low"
    )

    # Question 9: PBR < 1 Outcomes
    notes['Q9'] = definition_note_template(
        question="What happens to companies trading below book value (PBR < 1)?",
        client_words="Is PBR < 1 a value trap or opportunity in Korea?",
        key_quantity="Forward 1-year return for PBR<1 vs PBR>=1 companies; recovery rate",
        computation_options={
            "PBR threshold": ["0.5, 0.7, 1.0, 1.2"],
            "Forward horizon": ["3m, 6m, 1y, 2y"],
            "Book value": ["BPS * shares", "Total equity from balance sheet", "Tangible book"],
            "Conditioning": ["All", "By sector", "By debt level", "By profitability"]
        },
        exclusions=[
            "Financial sector (PBR meaning differs)",
            "Negative book value companies",
            "Companies with < 1 year history"
        ],
        sensitivity_results=pd.DataFrame({'result': [0]}),
        one_line_conclusion="PBR<1 companies [outperformed/underperformed] by [X]% over 1 year; [Y]% generated positive returns; value traps concentrated in [sector].",
        trust_level="Medium"
    )

    return notes