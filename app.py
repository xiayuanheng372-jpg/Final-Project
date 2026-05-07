from __future__ import annotations

import pandas as pd
import streamlit as st

from baseline import run_baseline
from llm import run_llm, transcribe_quote_image
from quote_analyzer import PRIORITIES, run_local_recommendation
from sample_cases import SAMPLE_CASES


st.set_page_config(page_title="Supplier Quote Evaluator", page_icon="🧾", layout="wide")

st.title("Supplier Quote Evaluator")
st.caption("Compare supplier quotations against a price-only baseline and a multi-factor GenAI-style workflow.")


def _case_label(case: dict) -> str:
    return f"{case['title']} ({case['priority']})"


sample_options = ["Custom input"] + [_case_label(case) for case in SAMPLE_CASES]
selected_label = st.selectbox("Example scenario", sample_options)

selected_case = None
if selected_label != "Custom input":
    selected_case = SAMPLE_CASES[sample_options.index(selected_label) - 1]

default_priority = selected_case["priority"] if selected_case else "Balanced option"
priority = st.selectbox(
    "Sourcing priority",
    PRIORITIES,
    index=PRIORITIES.index(default_priority),
)

default_quotes = selected_case["quotes"] if selected_case else ""

uploaded_image = st.file_uploader(
    "Upload quote image",
    type=["png", "jpg", "jpeg", "webp"],
    help="Optional. Requires OPENAI_API_KEY to convert the image into editable quote text.",
)

if uploaded_image is not None:
    st.image(uploaded_image, caption="Uploaded quote image", use_container_width=True)
    if st.button("Extract text from image"):
        try:
            extracted_text = transcribe_quote_image(uploaded_image.getvalue(), uploaded_image.type)
            st.session_state["image_quote_text"] = extracted_text
            st.success("Text extracted from image. Review it before evaluating.")
        except Exception as exc:
            st.error(f"Image extraction failed: {exc}")

if "image_quote_text" in st.session_state and selected_case is None:
    default_quotes = st.session_state["image_quote_text"]

quote_text = st.text_area(
    "Supplier quotes",
    value=default_quotes,
    height=280,
    placeholder=(
        "Supplier A\n"
        "Price: $9/unit\n"
        "Lead time: 30 days\n"
        "MOQ: 1000\n"
        "Payment: Net 30\n\n"
        "Supplier B\n"
        "Price: $10/unit\n"
        "Lead time: 15 days\n"
        "MOQ: 500\n"
        "Payment: Prepaid"
    ),
)

use_llm = st.toggle(
    "Use OpenAI for extraction and recommendation",
    value=False,
    help="Requires OPENAI_API_KEY. Leave off for the local deterministic demo.",
)

run_clicked = st.button("Evaluate quotes", type="primary")

if run_clicked:
    if not quote_text.strip():
        st.warning("Enter at least two supplier quotes first.")
    else:
        baseline_result = run_baseline(quote_text)

        if use_llm:
            try:
                proposed_result = run_llm(quote_text, priority)
                proposed_label = "LLM recommendation"
            except Exception as exc:
                st.error(f"LLM call failed: {exc}")
                st.info("Showing the local multi-factor recommendation instead.")
                proposed_result = run_local_recommendation(quote_text, priority)
                proposed_label = "Local multi-factor recommendation"
        else:
            proposed_result = run_local_recommendation(quote_text, priority)
            proposed_label = "Local multi-factor recommendation"

        left, right = st.columns(2)

        with left:
            st.subheader("Baseline: lowest unit price")
            st.metric("Recommended supplier", baseline_result["recommended_supplier"])
            st.write(baseline_result["reason"])

        with right:
            st.subheader(proposed_label)
            st.metric("Recommended supplier", proposed_result["recommended_supplier"])
            st.write(proposed_result["reason"])

        st.divider()
        st.subheader("Structured comparison")
        comparison = pd.DataFrame(proposed_result["comparison"])
        visible_columns = [
            column
            for column in [
                "supplier",
                "unit_price",
                "lead_time_days",
                "moq",
                "payment_terms",
                "score",
                "risk_notes",
            ]
            if column in comparison.columns
        ]
        st.dataframe(comparison[visible_columns], use_container_width=True, hide_index=True)

        if selected_case:
            st.caption(
                f"Expected outcome for this test case: {selected_case['expected_supplier']}. "
                f"{selected_case['notes']}"
            )

st.divider()
st.subheader("Evaluation set")
eval_rows = [
    {
        "case_id": case["case_id"],
        "title": case["title"],
        "priority": case["priority"],
        "expected_supplier": case["expected_supplier"],
        "notes": case["notes"],
    }
    for case in SAMPLE_CASES
]
st.dataframe(eval_rows, use_container_width=True, hide_index=True)
