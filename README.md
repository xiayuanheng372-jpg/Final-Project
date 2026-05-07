# Supplier Quote Evaluator

## Context, User, and Problem

This project helps procurement specialists, sourcing analysts, and supply chain coordinators compare supplier quotations.

The workflow starts when a buyer receives two or more supplier quotes for the same material, packaging item, component, or service. Each quote may include different prices, lead times, minimum order quantities, and payment terms. The workflow ends when the buyer has a recommended supplier or a shortlist for review.

This matters because manual quote comparison is slow and inconsistent. Buyers may over-focus on the lowest price while missing important tradeoffs such as long lead time, high MOQ, prepaid terms, or missing information.

## Solution and Design

I built a small Streamlit app that accepts supplier quote text or an uploaded quote image, extracts key purchasing fields, compares suppliers, and recommends a supplier based on a selected sourcing priority.

The app supports three priorities:

- Lowest cost
- Fastest delivery
- Balanced option

For each supplier, the app extracts:

- supplier name
- unit price
- lead time in days
- minimum order quantity
- payment terms
- risk notes

The app compares two approaches:

- Baseline: a deterministic rule that selects the supplier with the lowest unit price.
- Proposed workflow: a multi-factor recommendation that considers price, lead time, MOQ, payment terms, and missing or ambiguous information.

The repository also includes an optional OpenAI LLM workflow in `llm.py`. The LLM prompt asks for structured JSON output with extracted fields, risk notes, and a recommendation rationale. The app can run without an API key using the local multi-factor workflow, which makes the demo easier to grade.

If an image is uploaded, the app uses an OpenAI vision-capable model to transcribe the quote image into editable text first. The buyer can review and correct that text before running the supplier comparison.

GenAI is useful for this task because supplier quotes are often semi-structured. Important terms may appear in short paragraphs, inconsistent bullet lists, or differently labeled fields. A model can normalize the quote information and explain business tradeoffs more naturally than a spreadsheet-only workflow.

## Evaluation and Results

I created 10 synthetic procurement scenarios in `sample_cases.py`. The cases cover common supplier tradeoffs:

- cheapest supplier has the slowest delivery
- fastest supplier is more expensive
- low MOQ is important for a pilot order
- payment terms create risk
- payment terms are missing
- delivery wording is ambiguous
- three suppliers require a balanced shortlist decision

Good output means:

- the key fields are extracted correctly enough to compare suppliers
- the recommendation matches the business priority
- missing or ambiguous information is flagged for human review
- the rationale explains the tradeoff instead of only restating price

I compared the price-only baseline against the proposed multi-factor workflow:

```text
Baseline correct: 1/10
Proposed correct: 7/10
```

The proposed workflow performed better when price was not the only important factor, especially urgent replenishment, balanced packaging decisions, and cases where the cheapest supplier had a long lead time. It also correctly flagged one ambiguous delivery case as needing review.

The project still failed on some nuanced cases. For example, the local scoring method did not always give enough weight to low MOQ or payment risk. A human buyer should stay involved when quote fields are missing, supplier commitments are ambiguous, prepaid terms create cash-flow risk, or the purchase is high-value or strategic.

## Artifact Snapshot

App screenshot:

![Supplier Quote Evaluator app screenshot](app_screenshot.png)

Example input:

```text
Supplier A
Price: $9/unit
Lead time: 30 days
MOQ: 1000
Payment: Net 30

Supplier B
Price: $10/unit
Lead time: 15 days
MOQ: 500
Payment: Prepaid
```

Selected priority:

```text
Fastest delivery
```

Example output:

```text
Baseline recommendation: Supplier A
Baseline reason: Supplier A has the lowest extracted unit price ($9.00 per unit).

Proposed recommendation: Supplier B
Proposed reason: Supplier B has the strongest fastest delivery score after considering unit price, lead time, MOQ, and payment terms.
```

The Streamlit app displays the baseline recommendation, proposed recommendation, structured comparison table, risk notes, and the evaluation set.

## Setup and Usage

Install dependencies:

```bash
python3 -m pip install -r requirements.txt
```

Run the Streamlit app:

```bash
streamlit run app.py
```

Run the evaluation script:

```bash
python3 evaluate.py
```

Optional OpenAI usage:

```bash
export OPENAI_API_KEY="your_api_key_here"
export OPENAI_MODEL="gpt-4.1-mini"
export OPENAI_VISION_MODEL="gpt-4.1-mini"
streamlit run app.py
```

Image upload requires `OPENAI_API_KEY`. Text-only examples can still run without an API key.

Do not commit API keys or confidential supplier data. The included examples are synthetic.

## Repository Files

- `app.py`: Streamlit user interface
- `quote_analyzer.py`: local extraction, scoring, risk notes, and recommendation logic
- `llm.py`: optional OpenAI structured-output and image transcription workflow
- `baseline.py`: price-only baseline
- `sample_cases.py`: 10 synthetic evaluation cases
- `evaluate.py`: baseline vs proposed evaluation script
- `requirements.txt`: Python dependencies
