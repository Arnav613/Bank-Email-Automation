import os
import sys
import json
import asyncio
from datetime import datetime
from typing_extensions import Never

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from agent_framework import WorkflowBuilder, WorkflowContext, executor

from agents.classifier import classify_email_async
from agents.drafter import draft_response_async
from tools.bank_tools import get_crm_record, get_casa_statement


@executor(id="classify_node")
async def classify_node(email_text: str, ctx: WorkflowContext[dict]) -> None:
    """Step 1: classify the incoming email's intent."""
    classification = await classify_email_async(email_text)
    await ctx.send_message({
        "original_email": email_text,
        "classification": classification,
    })


@executor(id="fetch_node")
async def fetch_node(data: dict, ctx: WorkflowContext[dict]) -> None:
    """Step 2: fetch CRM + CASA data if an account number was extracted."""
    account_number = data["classification"].get("account_number")

    if account_number:
        # .func accesses the underlying plain function behind the @ai_function wrapper
        crm_data = get_crm_record.func(account_number)
        casa_data = get_casa_statement.func(account_number)
    else:
        crm_data = {"error": "No account number provided in email"}
        casa_data = {"error": "No account number provided in email"}

    data["crm_data"] = crm_data
    data["casa_data"] = casa_data
    await ctx.send_message(data)


@executor(id="draft_node")
async def draft_node(data: dict, ctx: WorkflowContext[Never, dict]) -> None:
    """Step 3: draft the reply email and yield final output."""
    reply = await draft_response_async(
        original_email=data["original_email"],
        intent=data["classification"]["intent"],
        crm_data=data["crm_data"],
        casa_data=data["casa_data"],
    )
    data["reply"] = reply
    data["timestamp"] = datetime.now().isoformat()
    await ctx.yield_output(data)


def build_workflow():
    return (
        WorkflowBuilder(start_executor=classify_node)
        .add_edge(classify_node, fetch_node)
        .add_edge(fetch_node, draft_node)
        .build()
    )


async def process_email_async(email_text: str, verbose: bool = True) -> dict:
    """Run the full MAF workflow on a single incoming email."""
    if verbose:
        print("→ Running workflow (classify → fetch → draft)...")

    workflow = build_workflow()
    run_result = await workflow.run(email_text)
    outputs = run_result.get_outputs()
    result = outputs[-1] if outputs else None

    if verbose and result:
        print(f"   Intent: {result['classification']['intent']}")
        print(f"   Account: {result['classification']['account_number']}")
        if "error" in result["crm_data"]:
            print(f"   ⚠ {result['crm_data']['error']}")
        else:
            print(f"   Found customer: {result['crm_data']['name']}")
        print("→ Done.\n")

    return result


def process_email(email_text: str, verbose: bool = True) -> dict:
    """Sync wrapper -- keeps main.py unchanged."""
    return asyncio.run(process_email_async(email_text, verbose))


if __name__ == "__main__":
    sample_email = """
    Hi, I haven't received interest on my savings account this month.
    My account number is SB-00412.

    Regards,
    Priya Sharma
    """

    result = process_email(sample_email)

    print("=" * 50)
    print("FINAL REPLY")
    print("=" * 50)
    print(result["reply"])