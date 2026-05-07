from __future__ import annotations

import re
from typing import Any


PRIORITIES = ["Lowest cost", "Fastest delivery", "Balanced option"]


def _extract_money(text: str) -> float | None:
    patterns = [
        r"\$\s*(\d+(?:\.\d+)?)\s*/?\s*(?:unit|piece|pc|each)?",
        r"(?:price|unit price|cost)\s*[:\-]?\s*\$?\s*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*(?:usd|dollars)\s*(?:per|/)?\s*(?:unit|piece|pc|each)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return float(match.group(1))
    return None


def _extract_days(text: str) -> int | None:
    patterns = [
        r"(?:lead time|delivery|ship|ships|available)\s*[:\-]?\s*(?:in|within)?\s*(\d+)\s*(?:days|day)",
        r"(\d+)\s*(?:days|day)\s*(?:lead time|delivery)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
    return None


def _extract_moq(text: str) -> int | None:
    patterns = [
        r"(?:moq|minimum order quantity|minimum order|min\.?\s*order)\s*[:\-]?\s*(\d[\d,]*)",
        r"minimum\s*(?:order)?\s*(?:of)?\s*(\d[\d,]*)\s*(?:units|pcs|pieces)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1).replace(",", ""))
    return None


def _extract_payment_terms(text: str) -> str:
    patterns = [
        r"(Net\s*\d+)",
        r"(Prepaid|Payment in advance|Advance payment)",
        r"(\d+%\s*deposit[^.\n;]*)",
        r"(COD|Cash on delivery)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip()
    return "Not specified"


def _split_supplier_blocks(quote_text: str) -> list[tuple[str, str]]:
    matches = list(
        re.finditer(
            r"(?im)^\s*(Supplier\s+[A-Z0-9]+|[A-Z][A-Za-z0-9 &.-]{1,40})\s*:?\s*$",
            quote_text,
        )
    )
    if not matches:
        return [("Supplier 1", quote_text.strip())]

    blocks: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        name = match.group(1).strip()
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(quote_text)
        body = quote_text[start:end].strip()
        if body:
            blocks.append((name, body))
    return blocks


def extract_supplier_quotes(quote_text: str) -> list[dict[str, Any]]:
    suppliers = []

    for name, body in _split_supplier_blocks(quote_text):
        suppliers.append(
            {
                "supplier": name,
                "unit_price": _extract_money(body),
                "lead_time_days": _extract_days(body),
                "moq": _extract_moq(body),
                "payment_terms": _extract_payment_terms(body),
                "raw_quote": body,
            }
        )

    return suppliers


def _normalize_lower_better(values: list[float | int | None], value: float | int | None) -> float:
    known = [float(item) for item in values if item is not None]
    if value is None or not known:
        return 0.35
    low = min(known)
    high = max(known)
    if high == low:
        return 1.0
    return 1 - ((float(value) - low) / (high - low))


def _payment_score(payment_terms: str) -> float:
    text = payment_terms.lower()
    if "net" in text:
        return 1.0
    if "deposit" in text:
        return 0.55
    if "prepaid" in text or "advance" in text or "cod" in text:
        return 0.25
    return 0.4


def score_suppliers(suppliers: list[dict[str, Any]], priority: str) -> list[dict[str, Any]]:
    prices = [supplier["unit_price"] for supplier in suppliers]
    lead_times = [supplier["lead_time_days"] for supplier in suppliers]
    moqs = [supplier["moq"] for supplier in suppliers]

    if priority == "Lowest cost":
        weights = {"price": 0.65, "lead_time": 0.15, "moq": 0.10, "payment": 0.10}
    elif priority == "Fastest delivery":
        weights = {"price": 0.20, "lead_time": 0.60, "moq": 0.10, "payment": 0.10}
    else:
        weights = {"price": 0.40, "lead_time": 0.30, "moq": 0.15, "payment": 0.15}

    scored = []
    for supplier in suppliers:
        price_score = _normalize_lower_better(prices, supplier["unit_price"])
        lead_score = _normalize_lower_better(lead_times, supplier["lead_time_days"])
        moq_score = _normalize_lower_better(moqs, supplier["moq"])
        payment_score = _payment_score(supplier["payment_terms"])
        total = (
            price_score * weights["price"]
            + lead_score * weights["lead_time"]
            + moq_score * weights["moq"]
            + payment_score * weights["payment"]
        )

        scored.append(
            {
                **supplier,
                "score": round(total, 3),
                "risk_notes": build_risk_notes(supplier),
            }
        )

    return sorted(scored, key=lambda supplier: supplier["score"], reverse=True)


def build_risk_notes(supplier: dict[str, Any]) -> str:
    notes = []
    raw_quote = supplier.get("raw_quote", "").lower()
    if supplier["unit_price"] is None:
        notes.append("missing unit price")
    if supplier["lead_time_days"] is None:
        notes.append("missing lead time")
    if supplier["moq"] is None:
        notes.append("missing MOQ")
    if supplier["payment_terms"] == "Not specified":
        notes.append("payment terms not specified")
    if supplier["payment_terms"].lower() in {"prepaid", "payment in advance", "advance payment", "cod"}:
        notes.append("less favorable payment terms")
    if any(term in raw_quote for term in ["may vary", "depends", "to be confirmed", "tbd"]):
        notes.append("ambiguous supplier commitment")
    return ", ".join(notes) if notes else "No major extraction risks"


def run_local_recommendation(quote_text: str, priority: str) -> dict[str, Any]:
    suppliers = extract_supplier_quotes(quote_text)
    scored = score_suppliers(suppliers, priority)

    if not scored:
        return {
            "recommended_supplier": "Unable to determine",
            "reason": "No supplier quotes were found.",
            "comparison": [],
        }

    high_risk_notes = [
        supplier
        for supplier in scored
        if "ambiguous supplier commitment" in supplier["risk_notes"]
        or "missing lead time" in supplier["risk_notes"]
    ]
    if high_risk_notes and priority in {"Fastest delivery", "Balanced option"}:
        return {
            "recommended_supplier": "Needs review",
            "reason": (
                "At least one quote has missing or ambiguous delivery information, "
                "so a buyer should confirm terms before awarding the order."
            ),
            "comparison": scored,
        }

    winner = scored[0]
    reason = (
        f"{winner['supplier']} has the strongest {priority.lower()} score after considering "
        "unit price, lead time, MOQ, and payment terms."
    )

    return {
        "recommended_supplier": winner["supplier"],
        "reason": reason,
        "comparison": scored,
    }
