import json
import random
from pathlib import Path
from .config import SYNTHETIC_DIR, TRAIN_PATH


def generate_synthetic_data(num_variations: int = 100):
    SYNTHETIC_DIR.mkdir(parents=True, exist_ok=True)
    print("Generating Synthetic 10-K Reports...")

    companies = ["CyberDyne Systems", "Tyrell Corp", "Wayne Enterprises", "Acme Corp"]

    for company in companies:
        revenue = random.randint(100, 500)
        cost = random.randint(50, revenue - 10)
        profit = revenue - cost
        debt = random.randint(20, 100)

        report_text = f"""
FORM 10-K: {company} (Fiscal Year 2025)

ITEM 7. MANAGEMENT'S ANALYSIS

Financial Performance:
Total Net Revenue for the fiscal year was ${revenue} million.
Cost of Goods Sold (COGS) stood at ${cost} million, resulting in a Gross Profit of ${profit} million.

Liquidity & Capital Resources:
The company holds long-term debt obligations of ${debt} million due in 2027.
Cash reserves have decreased by 15% due to heavy R&D investment in AI agents.

Risk Factors:
1. Supply chain volatility in the semiconductor sector.
2. Increasing regulatory scrutiny on data privacy (Sentinel Act 2026).
"""

        path = SYNTHETIC_DIR / f"{company.replace(' ', '_')}_10k.txt"
        path.write_text(report_text)

    print("Generating CoT Fine-Tuning Dataset...")
    cot_data = []
    prompts = [
        ("Calculate the debt-to-equity ratio.", "First, I will identify total debt. Then, I will find total equity. Finally, I will divide debt by equity."),
        ("Assess the liquidity risk.", "I need to compare current assets to current liabilities. If the ratio is < 1.0, the risk is high."),
        ("Summarize the revenue trend.", "I will locate the revenue figures for the current and prior years. Then I will calculate the percentage change.")
    ]

    for _ in range(num_variations):
        q, logic = random.choice(prompts)
        entry = {
            "instruction": q,
            "input": "",
            "output": f"Thought: {logic}\nAction: Retrieve financial data.\nAnswer: Based on the analysis..."
        }
        cot_data.append(entry)

    TRAIN_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(TRAIN_PATH, 'w') as f:
        for entry in cot_data:
            json.dump(entry, f)
            f.write('\n')

    print("✅ Dataset Generation Complete.")


if __name__ == '__main__':
    generate_synthetic_data(100)
