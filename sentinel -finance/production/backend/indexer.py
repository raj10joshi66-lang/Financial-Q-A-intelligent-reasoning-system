import json
import os
import random
from datetime import datetime

# Generate a mobile-ready knowledge base JSON containing at least 10k tokens

TOKEN_GOAL = 10000

SYNTHETIC_SENTENCES = [
    "Total Net Revenue for the fiscal year was ${rev} million.",
    "Cost of Goods Sold (COGS) stood at ${cost} million, resulting in a Gross Profit of ${profit} million.",
    "The company holds long-term debt obligations of ${debt} million due in 2027.",
    "Cash reserves have decreased by 15% due to heavy R&D investment in AI agents.",
    "Risk Factors: supply chain volatility, regulatory scrutiny, and currency exposure.",
]


def _approx_token_count(text: str) -> int:
    # Very simple whitespace token approximation
    return len(text.split())


def generate_mobile_knowledge_base(output_file: str = "static/sentinel_knowledge_v1.json"):
    os.makedirs(os.path.dirname(output_file), exist_ok=True)

    documents = []
    total_tokens = 0
    doc_id = 0

    print("Generating synthetic documents to reach at least {} tokens".format(TOKEN_GOAL))

    # Keep producing randomized paragraphs until we reach token goal
    while total_tokens < TOKEN_GOAL:
        doc_id += 1
        company = random.choice(["Tyrell Corp", "Wayne Enterprises", "CyberDyne Systems", "Acme Corp", "Techno-Core Inc."])
        revenue = random.randint(50, 2000)
        cost = random.randint(10, revenue - 1)
        profit = revenue - cost
        debt = random.randint(5, 1000)

        # Compose a paragraph with multiple sentences to increase token count
        sentences = []
        for s in SYNTHETIC_SENTENCES:
            sentences.append(s.format(rev=revenue, cost=cost, profit=profit, debt=debt))

        # Add some extra descriptive tokens
        extra = " " + " ".join([f"{company} reported growth in product segment {random.randint(1,10)}." for _ in range(5)])
        content = "\n".join(sentences) + extra

        tcount = _approx_token_count(content)
        total_tokens += tcount

        documents.append({
            "id": f"doc_{doc_id:05d}",
            "entity": company,
            "content": content,
            "tokens": tcount,
            "tags": ["synthetic", "financial"]
        })

    knowledge_base = {
        "version": "1.0",
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "total_tokens": total_tokens,
        "documents": documents
    }

    with open(output_file, "w") as f:
        json.dump(knowledge_base, f, indent=2)

    print(f"✅ Mobile Knowledge Base generated at {output_file} (tokens={total_tokens})")


if __name__ == "__main__":
    generate_mobile_knowledge_base()
