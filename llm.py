from __future__ import annotations

import base64
import json
import os
from typing import Any

from openai import OpenAI


SYSTEM_PROMPT = """
You are a procurement sourcing analyst.

Your job:
1. Read multiple supplier quotations.
2. Extract normalized fields for each supplier:
   - supplier name
   - unit price
   - lead time in days
   - minimum order quantity
   - payment terms
3. Compare suppliers based on the selected sourcing priority.
4. Recommend one supplier or a shortlist when information is incomplete.

Decision priorities:
- Lowest cost: price matters most, but flag risky lead time, MOQ, or payment terms.
- Fastest delivery: lead time matters most, but do not ignore extreme cost or payment risk.
- Balanced option: weigh price, lead time, MOQ, and payment terms together.

Rules:
- Return valid JSON only.
- Use null when a field is missing.
- Flag missing or ambiguous information in risk notes.
- Do not invent terms that are not present in the quote.
- Keep the recommendation rationale concise and business-focused.

Return this exact schema:
{
  "comparison": [
    {
      "supplier": "string",
      "unit_price": 0.0,
      "lead_time_days": 0,
      "moq": 0,
      "payment_terms": "string",
      "risk_notes": "string"
    }
  ],
  "recommended_supplier": "string",
  "reason": "string"
}
""".strip()


IMAGE_TRANSCRIPTION_PROMPT = """
Extract the supplier quote text from this image.

Rules:
- Preserve supplier names, prices, lead times, MOQ values, and payment terms.
- If the image contains a table, convert each supplier row into readable plain text.
- Do not summarize or recommend anything.
- If a field is unclear, write [unclear] next to it.
- Return plain text only.
""".strip()


def run_llm(quote_text: str, priority: str) -> dict[str, Any]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set.")

    model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    client = OpenAI(api_key=api_key)

    response = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"Sourcing priority: {priority}\n\nSupplier quotes:\n{quote_text}",
            },
        ],
    )

    return json.loads(response.output_text.strip())


def transcribe_quote_image(image_bytes: bytes, mime_type: str) -> str:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY is not set.")

    model = os.getenv("OPENAI_VISION_MODEL", os.getenv("OPENAI_MODEL", "gpt-4.1-mini"))
    client = OpenAI(api_key=api_key)
    image_data = base64.b64encode(image_bytes).decode("utf-8")

    response = client.responses.create(
        model=model,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": IMAGE_TRANSCRIPTION_PROMPT},
                    {
                        "type": "input_image",
                        "image_url": f"data:{mime_type};base64,{image_data}",
                    },
                ],
            }
        ],
    )

    return response.output_text.strip()
