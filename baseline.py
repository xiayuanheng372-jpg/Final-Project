from __future__ import annotations

from quote_analyzer import extract_supplier_quotes


def run_baseline(quote_text: str) -> dict:
    """Price-only baseline: recommend the supplier with the lowest unit price."""
    suppliers = extract_supplier_quotes(quote_text)
    priced_suppliers = [supplier for supplier in suppliers if supplier["unit_price"] is not None]

    if not priced_suppliers:
        return {
            "recommended_supplier": "Unable to determine",
            "reason": "No unit prices were found, so the price-only baseline cannot select a supplier.",
            "comparison": suppliers,
        }

    winner = min(priced_suppliers, key=lambda supplier: supplier["unit_price"])

    return {
        "recommended_supplier": winner["supplier"],
        "reason": (
            f"{winner['supplier']} has the lowest extracted unit price "
            f"(${winner['unit_price']:.2f} per unit)."
        ),
        "comparison": suppliers,
    }
