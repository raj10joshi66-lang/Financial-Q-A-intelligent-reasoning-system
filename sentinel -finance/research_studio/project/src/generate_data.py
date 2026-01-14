import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
RAW_DIR = BASE / "data" / "raw_pdfs"
TUNE_PATH = BASE / "data" / "tuning_dataset.jsonl"


def setup_phase1_data():
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    (BASE / "data").mkdir(parents=True, exist_ok=True)

    # 1. RAG Document (Context)
    report_text = """
    TECHNO-CORE INC. - Q3 2025 LIQUIDITY CRISIS REPORT

    Executive Summary:
    Techno-Core is facing severe liquidity constraints due to the failure of the 'Project Omega' chip launch. 
    Cash reserves have depleted to $12M, down from $450M YoY. 
    Immediate debt obligations of $85M are due on Nov 15, 2025.

    Covenant Breaches:
    The debt-to-equity ratio has exceeded the 2.5x threshold agreed with creditors (JP Morgan).
    Current Ratio stands at 0.6, indicating inability to cover short-term liabilities.

    Strategic Options:
    1. Asset Sale: Selling the Patent Portfolio (Valued at $60M).
    2. Dilution: Issuing Class B shares to raise $100M (High risk of stock collapse).
    """

    with open(RAW_DIR / "technocore_report.txt", "w") as f:
        f.write(report_text)

    # 2. Fine-Tuning Dataset (Reasoning Logic)
    ft_data = [
        {
            "instruction": "Analyze the liquidity risk.",
            "input": "Cash: $12M, Debt Due: $85M.",
            "output": "CRITICAL RISK. The company cannot meet its $85M obligation with only $12M cash. Immediate restructuring or default is imminent."
        },
        {
            "instruction": "Calculate the solvency gap.",
            "input": "Obligations: $85M, Available Cash: $12M.",
            "output": "The solvency gap is $73M ($85M - $12M). External financing or asset liquidation is required immediately."
        }
    ] * 50  # duplicated for a small synthetic dataset

    with open(TUNE_PATH, "w") as f:
        for entry in ft_data:
            json.dump(entry, f)
            f.write("\n")

    print("✅ Phase 1 Data Ready: RAG Context & Tuning Dataset generated.")


if __name__ == "__main__":
    setup_phase1_data()
