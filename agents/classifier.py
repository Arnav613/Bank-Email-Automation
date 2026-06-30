import os
import json
from dotenv import load_dotenv
from agent_framework import Agent
from agent_framework.openai import OpenAIChatCompletionClient

load_dotenv()

_chat_client = OpenAIChatCompletionClient(
    base_url=os.environ["GITHUB_ENDPOINT"],
    api_key=os.environ["GITHUB_TOKEN"],
    model=os.environ["GITHUB_MODEL_ID"],
)

INTENT_CATEGORIES = [
    "balance_enquiry",
    "transaction_dispute",
    "cheque_bounce_status",
    "interest_certificate_request",
    "kyc_update_request",
    "account_freeze_unfreeze",
    "loan_statement_request",
    "emi_dispute",
]

INSTRUCTIONS = f"""You are an intent classification engine for a bank's customer email system.

Given a raw customer email, classify it into EXACTLY ONE of these intents:
{json.dumps(INTENT_CATEGORIES, indent=2)}

Also extract:
- account_number: the account number mentioned in the email (format like SB-00412 or CA-00891). If not mentioned, return null.
- customer_name: the name the customer signs off with, if present. If not mentioned, return null.
- urgency: "low", "medium", or "high" based on tone and content (e.g. fraud/unauthorized debit = high)

Respond with ONLY a raw JSON object. No markdown, no backticks, no explanation. Format:
{{
  "intent": "...",
  "account_number": "..." or null,
  "customer_name": "..." or null,
  "urgency": "..."
}}
"""

classifier_agent = Agent(
    client=_chat_client,
    name="intent_classifier",
    instructions=INSTRUCTIONS,
)


def _parse_json_response(raw_output: str) -> dict:
    raw_output = raw_output.strip()
    if raw_output.startswith("```"):
        raw_output = raw_output.strip("`")
        raw_output = raw_output.replace("json\n", "", 1)

    try:
        result = json.loads(raw_output)
    except json.JSONDecodeError:
        raise ValueError(f"Classifier returned invalid JSON:\n{raw_output}")

    if result.get("intent") not in INTENT_CATEGORIES:
        raise ValueError(f"Unknown intent returned: {result.get('intent')}")

    return result


async def classify_email_async(email_text: str) -> dict:
    """Run the classifier agent on an email and return structured intent data."""
    response = await classifier_agent.run(email_text)
    return _parse_json_response(response.text)


def classify_email(email_text: str) -> dict:
    """Sync wrapper -- keeps the rest of the pipeline (main.py, tests) unchanged."""
    import asyncio
    return asyncio.run(classify_email_async(email_text))


if __name__ == "__main__":
    import asyncio
    sample_email = """
    Hi, I haven't received interest on my savings account this month.
    My account number is SB-00412.

    Regards,
    Priya Sharma
    """
    result = classify_email(sample_email)
    print(json.dumps(result, indent=2))