"""Financial helper functions used by agents.

Provides basic ratio calculators and parsers designed for small, local experiments.
"""
import re
from typing import Dict

NUM_REGEX = re.compile(r"[-+]?[0-9]*\.?[0-9]+(?:e[-+]?[0-9]+)?")


def extract_numbers(text: str):
    found = NUM_REGEX.findall(text.replace('$', ''))
    nums = []
    for f in found:
        try:
            nums.append(float(f))
        except Exception:
            pass
    return nums


def calculate_liquidity_ratios(text: str) -> Dict[str, float]:
    """Compute a few simple liquidity ratios from freeform text.

    Looks for these numeric cues: cash, current_assets, current_liabilities, total_debt, equity.
    If items are missing, best-effort using numbers found in order.
    """
    lc = {}
    nums = extract_numbers(text)

    # Heuristic mappings (best-effort)
    # If the text explicitly contains labels, try to parse them
    def find_label(label):
        m = re.search(label + r"[: ]+\$?([0-9,.eE+-]+)", text, re.IGNORECASE)
        if m:
            try:
                return float(m.group(1).replace(',', ''))
            except Exception:
                return None
        return None

    cash = find_label('cash')
    current_assets = find_label('current assets') or find_label('current_asset')
    current_liabilities = find_label('current liabilities') or find_label('current_liabilities')
    total_debt = find_label('debt') or find_label('total debt')
    equity = find_label('equity')

    # Fallback from numeric list
    if cash is None and len(nums) >= 1:
        cash = nums[0]
    if current_liabilities is None and len(nums) >= 2:
        current_liabilities = nums[1]

    # Compute metrics when possible
    if current_liabilities and current_liabilities != 0:
        lc['current_ratio'] = (current_assets or cash or 0.0) / current_liabilities
    else:
        lc['current_ratio'] = None

    if equity and equity != 0:
        lc['debt_to_equity'] = (total_debt or 0.0) / equity
    else:
        lc['debt_to_equity'] = None

    if cash is not None and total_debt is not None:
        lc['solvency_gap'] = total_debt - cash
    else:
        lc['solvency_gap'] = None

    # Round results for readability
    for k, v in list(lc.items()):
        if isinstance(v, float):
            lc[k] = round(v, 6)

    return lc
