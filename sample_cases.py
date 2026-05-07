SAMPLE_CASES = [
    {
        "case_id": "urgent_replenishment",
        "title": "Urgent replenishment",
        "priority": "Fastest delivery",
        "expected_supplier": "Supplier B",
        "notes": "Fast delivery should outweigh a small price difference.",
        "quotes": """Supplier A
Price: $9/unit
Lead time: 30 days
MOQ: 1000
Payment: Net 30

Supplier B
Price: $10/unit
Lead time: 15 days
MOQ: 500
Payment: Prepaid""",
    },
    {
        "case_id": "cost_saving",
        "title": "Cost saving order",
        "priority": "Lowest cost",
        "expected_supplier": "Supplier C",
        "notes": "Lowest price is acceptable because lead time is still reasonable.",
        "quotes": """Supplier A
Unit price: $12.50 per unit
Lead time: 18 days
MOQ: 600
Payment terms: Net 30

Supplier C
Unit price: $10.75 per unit
Lead time: 22 days
MOQ: 800
Payment terms: Net 15""",
    },
    {
        "case_id": "balanced_packaging",
        "title": "Balanced packaging decision",
        "priority": "Balanced option",
        "expected_supplier": "Supplier A",
        "notes": "Good payment terms and moderate MOQ make A more balanced.",
        "quotes": """Supplier A
Price: $4.80/unit
Delivery: 14 days
MOQ: 500
Payment: Net 30

Supplier B
Price: $4.40/unit
Delivery: 28 days
MOQ: 2000
Payment: Prepaid""",
    },
    {
        "case_id": "low_moq_needed",
        "title": "Pilot order with low MOQ",
        "priority": "Balanced option",
        "expected_supplier": "Supplier B",
        "notes": "Lower MOQ reduces inventory risk for a pilot run.",
        "quotes": """Supplier A
Price: $7.20/unit
Lead time: 12 days
MOQ: 3000
Payment terms: Net 30

Supplier B
Price: $7.90/unit
Lead time: 15 days
MOQ: 300
Payment terms: Net 30""",
    },
    {
        "case_id": "payment_risk",
        "title": "Payment risk tradeoff",
        "priority": "Balanced option",
        "expected_supplier": "Supplier A",
        "notes": "Prepaid terms create risk even with a lower price.",
        "quotes": """Supplier A
Unit price: $16.00 per unit
Lead time: 20 days
MOQ: 400
Payment: Net 45

Supplier B
Unit price: $14.90 per unit
Lead time: 19 days
MOQ: 400
Payment: Prepaid""",
    },
    {
        "case_id": "missing_payment_terms",
        "title": "Missing payment terms",
        "priority": "Balanced option",
        "expected_supplier": "Supplier A",
        "notes": "Missing payment terms should be flagged before final selection.",
        "quotes": """Supplier A
Price: $6.25/unit
Lead time: 10 days
MOQ: 1000
Payment: Net 30

Supplier B
Price: $6.05/unit
Lead time: 9 days
MOQ: 1000""",
    },
    {
        "case_id": "fastest_expensive",
        "title": "Fastest supplier is expensive",
        "priority": "Fastest delivery",
        "expected_supplier": "Supplier B",
        "notes": "Urgency justifies the cost premium.",
        "quotes": """Supplier A
Price: $21/unit
Lead time: 24 days
MOQ: 250
Payment: Net 30

Supplier B
Price: $27/unit
Lead time: 6 days
MOQ: 250
Payment: Net 15""",
    },
    {
        "case_id": "hidden_ambiguity",
        "title": "Ambiguous delivery wording",
        "priority": "Balanced option",
        "expected_supplier": "Needs review",
        "notes": "Ambiguous terms should create a human review flag.",
        "quotes": """Supplier A
Price: $11/unit
Delivery may vary depending on production queue
MOQ: 600
Payment: Net 30

Supplier B
Price: $11.80/unit
Lead time: 16 days
MOQ: 600
Payment: Net 30""",
    },
    {
        "case_id": "three_supplier_shortlist",
        "title": "Three supplier shortlist",
        "priority": "Balanced option",
        "expected_supplier": "Supplier B",
        "notes": "B is not cheapest or fastest, but has a strong overall tradeoff.",
        "quotes": """Supplier A
Price: $8.10/unit
Lead time: 35 days
MOQ: 1000
Payment: Net 30

Supplier B
Price: $8.60/unit
Lead time: 18 days
MOQ: 500
Payment: Net 30

Supplier C
Price: $9.20/unit
Lead time: 10 days
MOQ: 1200
Payment: 50% deposit before production""",
    },
    {
        "case_id": "cheapest_slowest",
        "title": "Cheapest supplier is slowest",
        "priority": "Balanced option",
        "expected_supplier": "Supplier B",
        "notes": "This is a clear case where the price-only baseline can fail.",
        "quotes": """Supplier A
Price: $3.95/unit
Lead time: 45 days
MOQ: 5000
Payment: Prepaid

Supplier B
Price: $4.35/unit
Lead time: 14 days
MOQ: 1000
Payment: Net 30""",
    },
]
