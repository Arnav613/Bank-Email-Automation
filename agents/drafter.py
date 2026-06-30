import os
import json
import asyncio
from dotenv import load_dotenv
from agent_framework import Agent
from agent_framework.openai import OpenAIChatCompletionClient

load_dotenv()

_chat_client = OpenAIChatCompletionClient(
    base_url=os.environ["GITHUB_ENDPOINT"],
    api_key=os.environ["GITHUB_TOKEN"],
    model=os.environ["GITHUB_MODEL_ID"],
)

INSTRUCTIONS = """You are a professional customer service email drafter for an Indian bank.

You will be given a JSON object containing:
1. original_email -- the raw customer email
2. classified_intent -- the classified intent
3. crm_data -- CRM data for the customer (or an "error" key if not found)
4. casa_data -- CASA statement data for the customer (or an "error" key if not found)

Write a reply email that:
- Addresses the customer by name (if known) in a formal but warm tone
- Directly answers their query using ONLY the data provided -- never invent numbers, dates, or facts
- References specific figures (balances, transaction dates, amounts) from the data when relevant
- Is concise -- 3 to 6 sentences in the body
- Signs off as "Customer Service Team" with the bank name "Sample Bank of India"
- If crm_data or casa_data contains an "error" key, do NOT guess -- politely ask the
  customer to confirm their registered account number and re-send, for verification purposes

Respond with ONLY the email body text. No subject line, no markdown, no explanation.
"""

drafter_agent = Agent(
    client=_chat_client,
    name="response_drafter",
    instructions=INSTRUCTIONS,
)


async def draft_response_async(original_email: str, intent: str, crm_data: dict, casa_data: dict) -> str:
    """Run the drafter agent given the intent classification and fetched data."""
    context = {
        "original_email": original_email,
        "classified_intent": intent,
        "crm_data": crm_data,
        "casa_data": casa_data,
    }
    response = await drafter_agent.run(json.dumps(context, indent=2))
    return response.text.strip()


def draft_response(original_email: str, intent: str, crm_data: dict, casa_data: dict) -> str:
    """Sync wrapper -- keeps the rest of the pipeline (main.py, tests) unchanged."""
    return asyncio.run(draft_response_async(original_email, intent, crm_data, casa_data))


if __name__ == "__main__":
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from tools.bank_tools import get_crm_record, get_casa_statement

    sample_email = """
    Hi, I haven't received interest on my savings account this month.
    My account number is SB-00412.

    Regards,
    Priya Sharma
    """

    crm = get_crm_record.func("SB-00412")
    casa = get_casa_statement.func("SB-00412")

    reply = draft_response(
        original_email=sample_email,
        intent="balance_enquiry",
        crm_data=crm,
        casa_data=casa,
    )

    print("=== DRAFTED REPLY ===\n")
    print(reply)